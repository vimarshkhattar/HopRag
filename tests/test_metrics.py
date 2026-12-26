"""The metrics are the measuring instrument. If they are wrong, every number
this project reports afterwards is wrong, so they get tested hardest."""

import pytest

from hoprag.metrics import exact_match, f1, normalize_answer, supporting_fact_recall


@pytest.mark.parametrize("raw,expected", [
    ("The Quick, Brown Fox!", "quick brown fox"),
    ("  a  dog   ", "dog"),
    ("An Apple", "apple"),
    ("Paris.", "paris"),
    ("YES", "yes"),
])
def test_normalize_answer(raw, expected):
    assert normalize_answer(raw) == expected


@pytest.mark.parametrize("pred,gold,score", [
    ("Paris", "paris.", 1.0),
    ("The Paris", "Paris", 1.0),      # article stripped
    ("Tim Burton", "Tim Burton", 1.0),
    ("Tim Burton film", "Tim Burton", 0.0),
    ("yes", "yes", 1.0),
    ("yes", "no", 0.0),
])
def test_exact_match(pred, gold, score):
    assert exact_match(pred, gold) == score


def test_f1_partial_overlap():
    score, precision, recall = f1("Tim Burton film", "Tim Burton")
    assert recall == 1.0                  # both gold tokens found
    assert precision == pytest.approx(2 / 3)
    assert score == pytest.approx(0.8)


def test_f1_no_overlap_is_zero():
    assert f1("Steven Spielberg", "Tim Burton")[0] == 0.0


@pytest.mark.parametrize("pred,gold", [("yes", "no"), ("no", "yes"), ("yes", "Paris")])
def test_f1_yes_no_guard(pred, gold):
    """Partial credit on a boolean is meaningless: it is the right boolean or
    it is not. HotpotQA's official scorer special-cases this and so do we."""
    assert f1(pred, gold) == (0.0, 0.0, 0.0)


def test_f1_yes_matches_yes():
    assert f1("yes", "yes")[0] == 1.0


def test_sf_recall_is_case_insensitive():
    """Titles reach us from two different fields whose casing need not agree."""
    assert supporting_fact_recall(["Ed Wood", "Noise"], ["ed wood"]) == 1.0


def test_sf_recall_partial_and_empty():
    assert supporting_fact_recall(["A"], ["A", "B"]) == 0.5
    assert supporting_fact_recall([], ["A"]) == 0.0
    assert supporting_fact_recall(["A"], []) == 0.0
