"""End-to-end baseline behaviour, on a tiny private corpus."""

import pytest

from hoprag.chunking import paragraph_to_chunk
from hoprag.db import run, verify_connectivity
from hoprag.embed import encode
from hoprag.index import create_schema, upsert_chunks
from hoprag.llm import ollama_is_up
from hoprag.rag import answer, clean_answer

pytestmark = pytest.mark.integration

FIXTURES = [
    ("ZZRag Etna", ["Mount Etna is an active volcano located on the island of Sicily.",
                    " Its summit elevation is about 3,357 metres."]),
    ("ZZRag Sicily", ["Sicily is the largest island in the Mediterranean Sea.",
                      " It is an autonomous region of Italy."]),
]


@pytest.fixture(scope="module", autouse=True)
def seeded():
    if not verify_connectivity():
        pytest.skip("Neo4j unreachable -- run `make up`")
    if not ollama_is_up():
        pytest.skip("Ollama unreachable -- run `brew services start ollama`")
    create_schema()
    chunks = [paragraph_to_chunk(t, s) for t, s in FIXTURES]
    upsert_chunks(chunks, encode([c.text for c in chunks]))
    yield
    run("MATCH (c:Chunk) WHERE c.title STARTS WITH 'ZZRag' DETACH DELETE c")


def test_answers_from_retrieved_context():
    res = answer("On which island is Mount Etna located?", k=2)
    assert "sicily" in res.answer.lower()
    assert res.chunks and res.retrieval_s > 0 and res.generation_s > 0


def test_no_reasoning_traces_leak_into_the_answer():
    """qwen3 is a thinking model. Reasoning text in the answer string would
    collapse EM silently rather than raise -- so it is asserted, not assumed."""
    res = answer("On which island is Mount Etna located?", k=2)
    lowered = res.answer.lower()
    assert "<think>" not in lowered and "</think>" not in lowered


def test_answer_is_short():
    """EM against a span gold is destroyed by a chatty answer."""
    res = answer("On which island is Mount Etna located?", k=2)
    assert len(res.answer.split()) <= 10, f"too verbose: {res.answer!r}"


def test_deterministic_at_temperature_zero():
    q = "What is the largest island in the Mediterranean Sea?"
    assert answer(q, k=2).answer == answer(q, k=2).answer


@pytest.mark.parametrize("raw,expected", [
    ("<think>hmm let me see</think>Paris", "Paris"),
    ("Paris\nbecause it is the capital", "Paris"),
    ('  "Paris"  ', "Paris"),
])
def test_clean_answer_strips_noise(raw, expected):
    assert clean_answer(raw) == expected
