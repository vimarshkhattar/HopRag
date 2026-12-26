"""Neo4j storage and vector search for chunks.

ADR-0002: chunks, embeddings and (from Phase 4) the graph all live in Neo4j,
so hybrid retrieval resolves both paths in one query engine instead of joining
two stores in Python.
"""

from __future__ import annotations

from .config import get_settings
from .db import run
from .schema import Chunk


def create_schema() -> None:
    s = get_settings()
    run("CREATE CONSTRAINT chunk_id_unique IF NOT EXISTS "
        "FOR (c:Chunk) REQUIRE c.chunk_id IS UNIQUE")
    run(f"""
        CREATE VECTOR INDEX {s.vector_index_name} IF NOT EXISTS
        FOR (c:Chunk) ON (c.embedding)
        OPTIONS {{indexConfig: {{
            `vector.dimensions`: {s.embedding_dim},
            `vector.similarity_function`: 'cosine'
        }}}}
        """)


def drop_all_chunks() -> None:
    """Full re-ingest. Chunk ids are content-derived, so a stale chunk whose
    source text changed would otherwise linger under a different id."""
    run("MATCH (c:Chunk) DETACH DELETE c")


def upsert_chunks(chunks: list[Chunk], embeddings) -> int:
    """MERGE on chunk_id so re-ingesting is idempotent."""
    rows = [
        {
            "chunk_id": c.chunk_id,
            "text": c.text,
            "title": c.title,
            # Neo4j properties cannot hold nested collections ("Collections
            # containing collections can not be stored in properties"), so the
            # (start, end) pairs are split into two parallel flat arrays.
            "sent_starts": [int(a) for a, _ in c.sentence_offsets],
            "sent_ends": [int(b) for _, b in c.sentence_offsets],
            "embedding": [float(x) for x in vec],
        }
        for c, vec in zip(chunks, embeddings)
    ]
    run("""
        UNWIND $rows AS row
        MERGE (c:Chunk {chunk_id: row.chunk_id})
        SET c.text = row.text,
            c.title = row.title,
            c.sent_starts = row.sent_starts,
            c.sent_ends = row.sent_ends,
            c.embedding = row.embedding
        """, rows=rows)
    return len(rows)


def read_sentence_offsets(chunk_id: str) -> list[tuple[int, int]]:
    """Rebuild (start, end) pairs from the two stored parallel arrays."""
    rows = run("MATCH (c:Chunk {chunk_id: $id}) "
               "RETURN c.sent_starts AS s, c.sent_ends AS e", id=chunk_id)
    if not rows or rows[0]["s"] is None:
        return []
    return list(zip(rows[0]["s"], rows[0]["e"]))


def count_chunks() -> int:
    return run("MATCH (c:Chunk) RETURN count(c) AS n")[0]["n"]


def vector_search(query_embedding: list[float], k: int | None = None) -> list[dict]:
    """Approximate search, over-fetched then truncated.

    Asking HNSW for exactly k explores too little of the graph. We ask for
    `ann_overfetch` candidates and keep the best k, which measured identical
    to exact brute force on the whole eval set at a tenth of the cost.
    """
    s = get_settings()
    k = k if k is not None else s.top_k
    fetch = max(k, s.ann_overfetch)
    return run(f"""
        CALL db.index.vector.queryNodes('{s.vector_index_name}', $fetch, $vec)
        YIELD node, score
        RETURN node.chunk_id AS chunk_id, node.title AS title,
               node.text AS text, score
        ORDER BY score DESC
        LIMIT $k
        """, fetch=fetch, k=k, vec=query_embedding)


def exact_search(query_embedding: list[float], k: int | None = None) -> list[dict]:
    """Brute-force cosine over every chunk. Ground truth for testing that the
    over-fetch above is actually equivalent -- not used in the pipeline,
    because it is ~11x slower and stops scaling."""
    s = get_settings()
    k = k if k is not None else s.top_k
    return run("""
        MATCH (c:Chunk)
        RETURN c.chunk_id AS chunk_id, c.title AS title, c.text AS text,
               vector.similarity.cosine(c.embedding, $vec) AS score
        ORDER BY score DESC
        LIMIT $k
        """, vec=query_embedding, k=k)


def corpus_fingerprint() -> dict:
    """Identify exactly which corpus a run saw.

    Two runs with the same seed produced different retrievals four days apart
    and the cause could not be reconstructed, because nothing recorded what was
    in the database. Now it does."""
    import hashlib

    ids = [r["id"] for r in run("MATCH (c:Chunk) RETURN c.chunk_id AS id ORDER BY c.chunk_id")]
    digest = hashlib.md5("".join(ids).encode()).hexdigest()[:16]
    return {"n_chunks": len(ids), "fingerprint": digest}
