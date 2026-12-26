"""Evaluation metrics.

These are the measuring instrument. If they are wrong, every number produced
by this project afterwards is wrong, so `normalize_answer`, `exact_match` and
`f1` reproduce HotpotQA's official evaluation script rather than inventing a
scheme of our own. That is what makes our numbers comparable to published
results instead of merely internally consistent.
"""

from __future__ import annotations

import re
import string
from collections import Counter


def normalize_answer(s: str) -> str:
    """Lowercase, strip punctuation, articles and extra whitespace."""

    def remove_articles(text: str) -> str:
        return re.sub(r"\b(a|an|the)\b", " ", text)

    def white_space_fix(text: str) -> str:
        return " ".join(text.split())

    def remove_punc(text: str) -> str:
        exclude = set(string.punctuation)
        return "".join(ch for ch in text if ch not in exclude)

    return white_space_fix(remove_articles(remove_punc(s.lower())))


def exact_match(prediction: str, ground_truth: str) -> float:
    return float(normalize_answer(prediction) == normalize_answer(ground_truth))


def f1(prediction: str, ground_truth: str) -> tuple[float, float, float]:
    """Token-level F1, precision, recall.

    The yes/no guard is HotpotQA's, and it matters: without it, predicting
    "yes" against a gold of "yes and no" would score partial credit on token
    overlap. For a boolean answer, partial credit is meaningless -- it is
    either the right boolean or it is not.
    """
    norm_pred = normalize_answer(prediction)
    norm_gold = normalize_answer(ground_truth)

    zero = (0.0, 0.0, 0.0)
    if norm_pred in {"yes", "no", "noanswer"} and norm_pred != norm_gold:
        return zero
    if norm_gold in {"yes", "no", "noanswer"} and norm_pred != norm_gold:
        return zero

    pred_tokens = norm_pred.split()
    gold_tokens = norm_gold.split()
    common = Counter(pred_tokens) & Counter(gold_tokens)
    num_same = sum(common.values())
    if num_same == 0:
        return zero

    precision = num_same / len(pred_tokens)
    recall = num_same / len(gold_tokens)
    return 2 * precision * recall / (precision + recall), precision, recall


def supporting_fact_recall(
    retrieved_titles: list[str], gold_titles: list[str]
) -> float:
    """Fraction of gold paragraphs that retrieval actually returned.

    This is the metric the whole project turns on. A generator cannot answer a
    bridge question from paragraphs it was never given, so this is the ceiling
    on end-to-end accuracy -- and the number GraphRAG is supposed to move.

    Compared case-insensitively because titles arrive from two paths (the
    supporting_facts field and the context field) and casing is not guaranteed
    to agree between them.
    """
    gold = {t.strip().lower() for t in gold_titles}
    if not gold:
        return 0.0
    got = {t.strip().lower() for t in retrieved_titles}
    return len(gold & got) / len(gold)
