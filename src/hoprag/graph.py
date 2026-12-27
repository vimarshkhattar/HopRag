"""Load the resolved entities and relations into Neo4j as a traversable graph.

Shape (the guide's):

    (:Chunk)-[:MENTIONS]->(:Entity)-[:REL {type}]->(:Entity)

`REL` carries its relation type as a property rather than as a Neo4j
relationship label. Labels cannot be parameterised in plain Cypher without
APOC, and at 8.5k edges the cost of filtering on a property is irrelevant.

Every edge keeps the `chunk_id` it was extracted from, so a traversal result
can always cite the source text -- the same reason chunk_ids are threaded
through every earlier phase.
"""

from __future__ import annotations

import hashlib

from .config import get_settings
from .db import run


def entity_id(canonical: str, etype: str) -> str:
    """Stable id from (type, canonical name).

    Type is part of the key because the same string legitimately denotes
    different things: "Flashman" the novel and "Flashman" the character are
    two nodes, and conflating them would invent a bridge between them.
    """
    return hashlib.sha1(f"{etype}|{canonical}".encode("utf-8")).hexdigest()[:16]


def create_graph_schema() -> None:
    run("CREATE CONSTRAINT entity_id_unique IF NOT EXISTS "
        "FOR (e:Entity) REQUIRE e.entity_id IS UNIQUE")
    # Traversal starts by looking entities up by name, so that lookup must not
    # be a full scan.
    run("CREATE INDEX entity_name_idx IF NOT EXISTS FOR (e:Entity) ON (e.canonical)")
    run("CREATE INDEX entity_generic_idx IF NOT EXISTS FOR (e:Entity) ON (e.generic)")


def drop_graph() -> None:
    """Remove entities and their edges, leaving :Chunk nodes and the vector
    index intact -- those belong to Phase 1 and cost 4 hours to rebuild."""
    run("MATCH (e:Entity) DETACH DELETE e")


def upsert_entities(entities: list[dict], batch: int = 1000) -> int:
    for i in range(0, len(entities), batch):
        run("""
            UNWIND $rows AS row
            MERGE (e:Entity {entity_id: row.entity_id})
            SET e.canonical = row.canonical,
                e.type      = row.type,
                e.generic   = row.generic,
                e.n_chunks  = row.n_chunks,
                e.aliases   = row.aliases
            """, rows=entities[i:i + batch])
    return len(entities)


def upsert_mentions(mentions: list[dict], batch: int = 2000) -> int:
    """(:Chunk)-[:MENTIONS]->(:Entity). MATCH, not MERGE, on the chunk: a
    mention of a chunk we never ingested would silently create an empty node
    with no text and no embedding, which retrieval would later return."""
    created = 0
    for i in range(0, len(mentions), batch):
        rows = mentions[i:i + batch]
        res = run("""
            UNWIND $rows AS row
            MATCH (c:Chunk {chunk_id: row.chunk_id})
            MATCH (e:Entity {entity_id: row.entity_id})
            MERGE (c)-[:MENTIONS]->(e)
            RETURN count(*) AS n
            """, rows=rows)
        created += res[0]["n"] if res else 0
    return created


def upsert_relations(relations: list[dict], batch: int = 1000) -> int:
    created = 0
    for i in range(0, len(relations), batch):
        rows = relations[i:i + batch]
        res = run("""
            UNWIND $rows AS row
            MATCH (a:Entity {entity_id: row.source_id})
            MATCH (b:Entity {entity_id: row.target_id})
            MERGE (a)-[r:REL {type: row.type, chunk_id: row.chunk_id}]->(b)
            RETURN count(*) AS n
            """, rows=rows)
        created += res[0]["n"] if res else 0
    return created


def graph_stats() -> dict:
    q = {
        "entities": "MATCH (e:Entity) RETURN count(e) AS n",
        "generic_entities": "MATCH (e:Entity {generic: true}) RETURN count(e) AS n",
        "chunks": "MATCH (c:Chunk) RETURN count(c) AS n",
        "mentions": "MATCH ()-[m:MENTIONS]->() RETURN count(m) AS n",
        "relations": "MATCH ()-[r:REL]->() RETURN count(r) AS n",
        "orphan_entities": "MATCH (e:Entity) WHERE NOT (:Chunk)-[:MENTIONS]->(e) RETURN count(e) AS n",
        "chunks_without_entities":
            "MATCH (c:Chunk) WHERE NOT (c)-[:MENTIONS]->(:Entity) RETURN count(c) AS n",
    }
    return {k: run(v)[0]["n"] for k, v in q.items()}


def expand_from_entities(names: list[str], hops: int = 2, limit: int = 20,
                         exclude_generic: bool = True) -> list[dict]:
    """The guide's graph expansion: question entities -> neighbours -> chunks.

    Chunks are ranked by how many distinct paths reach them, so a chunk
    connected through several question entities outranks one reached by a
    single incidental hop.
    """
    s = get_settings()
    generic_clause = "AND coalesce(n.generic, false) = false" if exclude_generic else ""
    return run(f"""
        MATCH (e:Entity) WHERE e.canonical IN $names
        MATCH (e)-[:REL*0..{hops}]-(n:Entity)
        WHERE true {generic_clause}
        MATCH (c:Chunk)-[:MENTIONS]->(n)
        RETURN c.chunk_id AS chunk_id, c.title AS title, c.text AS text,
               count(*) AS paths
        ORDER BY paths DESC
        LIMIT $limit
        """, names=names, limit=limit)
