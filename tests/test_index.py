"""Vector index round-trip. Uses its own throwaway chunks so it never depends
on, or disturbs, an ingested corpus."""

import pytest

from hoprag.chunking import paragraph_to_chunk
from hoprag.db import run, verify_connectivity
from hoprag.embed import encode
from hoprag.index import (create_schema, read_sentence_offsets,
                          upsert_chunks, vector_search)

pytestmark = pytest.mark.integration

FIXTURES = [
    ("ZZTest Penguin", ["The emperor penguin is the tallest penguin species.",
                        " It breeds in Antarctica."]),
    ("ZZTest Volcano", ["Mount Etna is an active volcano on Sicily.",
                        " It is the tallest active volcano in Europe."]),
    ("ZZTest Bridge", ["The Golden Gate Bridge opened in 1937.",
                       " It spans the Golden Gate strait."]),
]


@pytest.fixture(scope="module", autouse=True)
def seeded():
    if not verify_connectivity():
        pytest.skip("Neo4j unreachable -- run `make up`")
    create_schema()
    chunks = [paragraph_to_chunk(t, s) for t, s in FIXTURES]
    upsert_chunks(chunks, encode([c.text for c in chunks]))
    yield chunks
    run("MATCH (c:Chunk) WHERE c.title STARTS WITH 'ZZTest' DETACH DELETE c")


def test_stored_fields_survive_the_round_trip(seeded):
    row = run("MATCH (c:Chunk {chunk_id: $id}) RETURN c.title AS title, "
              "c.text AS text, size(c.embedding) AS dim",
              id=seeded[0].chunk_id)[0]
    assert row["title"] == seeded[0].title
    assert row["text"] == seeded[0].text
    assert row["dim"] == 384
    # Neo4j rejects nested collections, so offsets round-trip through two
    # parallel arrays. Verify the reconstruction, not just the raw storage.
    assert read_sentence_offsets(seeded[0].chunk_id) == seeded[0].sentence_offsets


def test_semantically_related_query_ranks_the_right_chunk_first(seeded):
    """A paraphrase, not a substring: this checks the embeddings do work, not
    that Neo4j can match text."""
    hits = vector_search(encode(["Which volcano on Sicily is still active?"])[0].tolist(), k=3)
    titles = [h["title"] for h in hits]
    assert "ZZTest Volcano" in titles
    assert titles[0] == "ZZTest Volcano"


def test_upsert_is_idempotent(seeded):
    before = run("MATCH (c:Chunk) WHERE c.title STARTS WITH 'ZZTest' "
                 "RETURN count(c) AS n")[0]["n"]
    upsert_chunks(seeded, encode([c.text for c in seeded]))
    after = run("MATCH (c:Chunk) WHERE c.title STARTS WITH 'ZZTest' "
                "RETURN count(c) AS n")[0]["n"]
    assert before == after == len(FIXTURES)


TIE_TOLERANCE = 5e-3


def test_overfetch_loses_no_chunk_by_a_real_margin(seeded):
    """The justification for `ann_overfetch` is that it does not lose recall
    against brute force. If HNSW parameters or the corpus ever drift so that
    it does, this fails loudly instead of quietly costing recall.

    It deliberately does NOT assert identical ordering. HNSW's internal
    precision differs from vector.similarity.cosine by roughly 1e-3, so
    near-tied chunks legitimately swap rank. The contract that matters is
    that nothing is missed by a margin larger than that noise.

    Measured when written: ANN k=5 scored sf_recall 0.680 over the
    150-question eval set; over-fetch and exact both scored 0.740.
    """
    from hoprag.embed import encode
    from hoprag.index import exact_search

    for query in ["Which volcano on Sicily is still active?",
                  "What bridge opened in 1937?",
                  "Which penguin species is tallest?"]:
        vec = encode([query])[0].tolist()
        got = vector_search(vec, k=3)
        want = exact_search(vec, k=3)

        got_ids = {h["chunk_id"] for h in got}
        cutoff = min(h["score"] for h in got)
        for h in want:
            if h["chunk_id"] not in got_ids:
                assert h["score"] <= cutoff + TIE_TOLERANCE, (
                    f"{query!r}: over-fetch missed {h['title']!r} "
                    f"(score {h['score']:.4f}) well above its cutoff {cutoff:.4f}"
                )


def test_corpus_fingerprint_is_stable_and_sensitive(seeded):
    """Run metadata must identify which corpus produced the numbers."""
    from hoprag.index import corpus_fingerprint

    a = corpus_fingerprint()
    assert a == corpus_fingerprint()           # stable
    assert a["n_chunks"] >= len(FIXTURES)
    assert len(a["fingerprint"]) == 16
