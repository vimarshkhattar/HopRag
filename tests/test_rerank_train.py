"""Reranker fine-tuning.

The first fine-tune beat the baseline by 16 points on recall@2 and made the
system 12 points worse. These tests encode what went wrong so it cannot
recur silently.
"""

import json
from pathlib import Path

import pytest
import torch

from hoprag.rerank_train import PairDataset, make_collate, set_seed


@pytest.fixture
def tiny(tmp_path):
    rows = [
        {"qid": "q1", "question": "who directed Ed Wood?",
         "title": "Ed Wood", "text": "Ed Wood is a 1994 film directed by Tim Burton.",
         "label": 1, "neg_type": ""},
        {"qid": "q1", "question": "who directed Ed Wood?",
         "title": "Penguin", "text": "The emperor penguin breeds in Antarctica.",
         "label": 0, "neg_type": "distractor"},
        {"qid": "q2", "question": "where is Etna?",
         "title": "Etna", "text": "Mount Etna is on Sicily.", "label": 1, "neg_type": ""},
        {"qid": "q2", "question": "where is Etna?",
         "title": "Laurie", "text": "Hugh Laurie is an English actor.",
         "label": 0, "neg_type": "corpus"},
    ]
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return p


def test_dataset_and_collate_shapes(tiny):
    from transformers import AutoTokenizer
    ds = PairDataset(tiny)
    assert len(ds) == 4
    batch = make_collate(AutoTokenizer.from_pretrained(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"), max_length=64)([ds[i] for i in range(4)])
    assert batch["input_ids"].shape[0] == 4
    assert batch["labels"].tolist() == [1.0, 0.0, 1.0, 0.0]


def test_set_seed_is_deterministic():
    set_seed(42); a = torch.randn(8)
    set_seed(42); b = torch.randn(8)
    assert torch.equal(a, b)


def test_training_data_has_corpus_wide_negatives():
    """Training only on a question's own distractors taught the model a
    shortcut -- "nationality question -> person bio is gold" -- that collapsed
    on the real retrieval pool. Corpus-wide negatives are what fixed it."""
    p = Path("data/reranker/train.jsonl")
    if not p.exists():
        pytest.skip("training data not built")
    kinds = set()
    for i, line in enumerate(p.open()):
        kinds.add(json.loads(line).get("neg_type", ""))
        if i > 5000:
            break
    assert "corpus" in kinds, "no corpus-wide negatives — the shortcut can return"
    assert "distractor" in kinds, "hard negatives missing"


def test_train_and_val_questions_are_disjoint():
    """Splitting by row rather than by question would put a question's
    distractors in training and its gold in validation."""
    tr, va = Path("data/reranker/train.jsonl"), Path("data/reranker/val.jsonl")
    if not (tr.exists() and va.exists()):
        pytest.skip("training data not built")
    tq = {json.loads(l)["qid"] for l in tr.open()}
    vq = {json.loads(l)["qid"] for l in va.open()}
    assert not (tq & vq)


def test_eval_corpus_paragraphs_excluded_from_training():
    """35% of our eval paragraphs also appear in HotpotQA's train split under
    different questions. Training on them risks paragraph-level priors."""
    tr = Path("data/reranker/train.jsonl")
    meta = Path("data/reranker/meta.json")
    if not (tr.exists() and meta.exists()):
        pytest.skip("training data not built")
    assert json.loads(meta.read_text())["skipped_overlap"] > 0

    from hoprag.chunking import normalize_title
    from hoprag.data import build_corpus, load_sample
    eval_titles = {normalize_title(c.title) for c in build_corpus(load_sample()).chunks.values()}
    seen = set()
    for i, line in enumerate(tr.open()):
        seen.add(normalize_title(json.loads(line)["title"]))
        if i > 20000:
            break
    assert not (seen & eval_titles), "eval paragraph leaked into reranker training"


@pytest.mark.integration
def test_training_loop_runs_and_saves(tmp_path, tiny):
    """Smoke test: the loop must complete and leave a loadable checkpoint."""
    from hoprag.rerank_train import train
    out = tmp_path / "ckpt"
    rep = train(tiny, tiny, out, device="cpu", epochs=1,
                batch_size=2, max_length=64, limit=4)
    assert rep.epochs_run == 1
    assert (out / "config.json").exists()
    assert rep.history and rep.history[0]["train_loss"] > 0
