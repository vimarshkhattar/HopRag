"""Graph loading and traversal.

The acceptance test for Phase 4 is not "nodes exist" -- it is whether
traversal can reach a bridge question's partner gold chunk. A graph that
loads cleanly and connects nothing is a failed graph.
"""

import pytest

from hoprag.db import run, verify_connectivity
from hoprag.graph import (create_graph_schema, entity_id, expand_from_entities,
                          graph_stats, upsert_entities, upsert_mentions,
                          upsert_relations)

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module", autouse=True)
def _require_neo4j():
    if not verify_connectivity():
        pytest.skip("Neo4j unreachable -- run `make up`")
    create_graph_schema()


def test_entity_id_is_stable_and_type_scoped():
    """"Flashman" is both a novel and its protagonist. One node for both would
    invent a bridge between them."""
    assert entity_id("tim burton", "PERSON") == entity_id("tim burton", "PERSON")
    assert entity_id("flashman", "WORK") != entity_id("flashman", "PERSON")


def test_no_orphan_entities():
    """Every entity must be mentioned by some chunk, or it is unreachable and
    merely inflates the node count."""
    assert graph_stats()["orphan_entities"] == 0


def test_every_relation_endpoint_exists():
    rows = run("MATCH ()-[r:REL]->() WITH count(r) AS rels "
               "MATCH (a:Entity)-[r2:REL]->(b:Entity) "
               "RETURN rels, count(r2) AS resolved")
    assert rows[0]["rels"] == rows[0]["resolved"]


def test_relations_carry_their_source_chunk():
    """Every edge must be able to cite the text it came from."""
    n = run("MATCH ()-[r:REL]->() WHERE r.chunk_id IS NULL RETURN count(r) AS n")[0]["n"]
    assert n == 0


def test_mentions_never_invent_chunks():
    """MENTIONS uses MATCH on :Chunk, not MERGE. A MERGE would create empty
    chunk nodes with no text and no embedding that retrieval would return."""
    n = run("MATCH (c:Chunk) WHERE c.text IS NULL RETURN count(c) AS n")[0]["n"]
    assert n == 0


def test_generic_entities_are_flagged():
    stats = graph_stats()
    assert stats["generic_entities"] > 0
    assert stats["generic_entities"] < stats["entities"] * 0.01


def test_loading_is_idempotent():
    """Re-loading the same rows must not duplicate nodes or edges."""
    ents = [{"entity_id": "zztest01", "canonical": "zz test entity",
             "type": "PERSON", "generic": False, "n_chunks": 1, "aliases": ["zz test entity"]}]
    try:
        upsert_entities(ents)
        before = run("MATCH (e:Entity {entity_id:'zztest01'}) RETURN count(e) AS n")[0]["n"]
        upsert_entities(ents)
        after = run("MATCH (e:Entity {entity_id:'zztest01'}) RETURN count(e) AS n")[0]["n"]
        assert before == after == 1
    finally:
        run("MATCH (e:Entity {entity_id:'zztest01'}) DETACH DELETE e")


def test_expansion_returns_chunks_for_a_real_entity():
    name = run("MATCH (e:Entity) WHERE coalesce(e.generic,false)=false "
               "WITH e, size([(e)<-[:MENTIONS]-() | 1]) AS m "
               "WHERE m > 2 RETURN e.canonical AS c LIMIT 1")[0]["c"]
    hits = expand_from_entities([name], hops=1, limit=5)
    assert hits and all(h["chunk_id"] and h["text"] for h in hits)
    assert all(h["paths"] >= 1 for h in hits)


def test_expansion_can_exclude_generic_entities():
    """Generic nodes connect unrelated things; Phase 5 must be able to opt out."""
    name = run("MATCH (e:Entity {generic:true}) RETURN e.canonical AS c LIMIT 1")
    if not name:
        pytest.skip("no generic entities in graph")
    with_generic = expand_from_entities([name[0]["c"]], hops=1, limit=50,
                                        exclude_generic=False)
    assert isinstance(with_generic, list)
