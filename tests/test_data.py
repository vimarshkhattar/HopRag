"""Dataset invariants. These are slow (they touch the HF cache) but they guard
the two assumptions the entire baseline rests on."""

import pytest

from hoprag.data import build_corpus, load_sample, missing_gold_titles

pytestmark = pytest.mark.integration

N = 20  # keep the suite fast; the full run uses 150


@pytest.fixture(scope="module")
def sample():
    return load_sample(n=N, seed=42)


def test_sampling_is_deterministic(sample):
    """Two runs must produce the same eval set, or no reported delta means
    anything."""
    assert [e.qid for e in load_sample(n=N, seed=42)] == [e.qid for e in sample]


def test_different_seed_gives_different_sample(sample):
    assert [e.qid for e in load_sample(n=N, seed=7)] != [e.qid for e in sample]


def test_every_gold_title_is_in_the_corpus(sample):
    """The critical one. A missing gold paragraph caps supporting-fact recall
    below 1.0 for reasons unrelated to retrieval quality, silently
    invalidating every comparison built on this baseline."""
    assert missing_gold_titles(sample, build_corpus(sample)) == []


def test_examples_are_well_formed(sample):
    assert len(sample) == N
    for e in sample:
        assert e.qtype in {"bridge", "comparison"}
        assert e.question and e.answer
        assert len(e.gold_titles) >= 1
        assert len(set(e.gold_titles)) == len(e.gold_titles)  # de-duplicated


def test_corpus_has_no_title_conflicts(sample):
    assert build_corpus(sample).title_conflicts == []
