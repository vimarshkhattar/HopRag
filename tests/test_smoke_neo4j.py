"""Phase 0 acceptance: Neo4j accepts a write, a read, and a delete."""

import pytest

from hoprag.db import run, verify_connectivity

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module", autouse=True)
def _require_neo4j():
    if not verify_connectivity():
        pytest.skip("Neo4j unreachable -- run `make up`")


def test_round_trip_a_node():
    run("MATCH (n:SmokeTest) DETACH DELETE n")
    run("CREATE (n:SmokeTest {name: $name, value: $value})", name="phase0", value=42)

    rows = run("MATCH (n:SmokeTest {name: $name}) RETURN n.value AS value", name="phase0")
    assert rows == [{"value": 42}]

    run("MATCH (n:SmokeTest) DETACH DELETE n")
    assert run("MATCH (n:SmokeTest) RETURN count(n) AS c") == [{"c": 0}]


def test_vector_index_is_supported():
    """The whole project depends on Neo4j's vector index existing.

    Fail here in Phase 0 rather than in Phase 4 with a half-built graph.
    """
    run(
        """
        CREATE VECTOR INDEX smoke_vec IF NOT EXISTS
        FOR (c:SmokeVec) ON (c.embedding)
        OPTIONS {indexConfig: {
            `vector.dimensions`: 4,
            `vector.similarity_function`: 'cosine'
        }}
        """
    )
    names = [r["name"] for r in run("SHOW INDEXES YIELD name RETURN name")]
    assert "smoke_vec" in names
    run("DROP INDEX smoke_vec IF EXISTS")
