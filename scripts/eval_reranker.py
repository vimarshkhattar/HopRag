"""Compare rerankers on held-out HotpotQA questions.

**The pool must match production.** An earlier version scored each question
against only its own 10 HotpotQA paragraphs. That structure is identical to
the training data's, so it rewarded a model that had learned a shortcut
("nationality question -> the person-biography paragraph is gold") rather than
the task: recall@2 rose 16 points while end-to-end supporting-fact recall fell
28. The real retrieval pool holds ~26-40 chunks drawn from the whole corpus,
including many other person biographies.

The val set now carries corpus-wide negatives for exactly this reason, and
results are broken down by negative type so a model that only handles its own
distractors cannot hide.

Usage:  ./.venv/bin/python scripts/eval_reranker.py [--models a,b] [--questions 400]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

VAL = Path("data/reranker/val.jsonl")


def score_all(model_path: str, rows: list[dict], device: str, batch: int = 64,
              max_length: int = 256) -> np.ndarray:
    tok = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_path, num_labels=1).to(device).eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(rows), batch):
            chunk = rows[i:i + batch]
            enc = tok([r["question"] for r in chunk], [r["text"] for r in chunk],
                      padding=True, truncation=True, max_length=max_length,
                      return_tensors="pt").to(device)
            out.append(model(**enc).logits.squeeze(-1).float().cpu().numpy())
    return np.concatenate(out)


def metrics_by_negtype(rows: list[dict], scores: np.ndarray) -> dict:
    """Pairwise accuracy split by where the negative came from.

    A model that scores well against its own distractors but poorly against
    corpus-wide negatives has learned the dataset's structure, not relevance.
    """
    out = {}
    for kind in ("distractor", "corpus"):
        by_q = defaultdict(lambda: ([], []))
        for r, s in zip(rows, scores):
            if r["label"] == 1:
                by_q[r["qid"]][0].append(float(s))
            elif r.get("neg_type", "distractor") == kind:
                by_q[r["qid"]][1].append(float(s))
        ok = tot = 0
        for pos, neg in by_q.values():
            for p in pos:
                for n in neg:
                    tot += 1
                    ok += p > n
        out[kind] = round(ok / tot, 4) if tot else float("nan")
    return out


def metrics(rows: list[dict], scores: np.ndarray) -> dict:
    by_q = defaultdict(list)
    for r, s in zip(rows, scores):
        by_q[r["qid"]].append((float(s), r["label"]))

    rec1 = rec2 = rec3 = 0.0
    pair_correct = pair_total = 0
    for items in by_q.values():
        items.sort(key=lambda x: -x[0])
        labels = [l for _, l in items]
        n_gold = sum(labels) or 1
        rec1 += sum(labels[:1]) / n_gold
        rec2 += sum(labels[:2]) / n_gold
        rec3 += sum(labels[:3]) / n_gold
        pos = [s for s, l in items if l == 1]
        neg = [s for s, l in items if l == 0]
        for p in pos:
            for n in neg:
                pair_total += 1
                pair_correct += p > n
    q = len(by_q)
    return {"questions": q,
            "recall@1": round(rec1 / q, 4), "recall@2": round(rec2 / q, 4),
            "recall@3": round(rec3 / q, 4),
            "pairwise_acc": round(pair_correct / max(pair_total, 1), 4)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="cross-encoder/ms-marco-MiniLM-L-6-v2,models/reranker-finetuned")
    ap.add_argument("--questions", type=int, default=400)
    ap.add_argument("--device", default="mps")
    args = ap.parse_args()

    rows = [json.loads(l) for l in VAL.open(encoding="utf-8")]
    qids = sorted({r["qid"] for r in rows})[:args.questions]
    keep = set(qids)
    rows = [r for r in rows if r["qid"] in keep]
    print(f"held-out: {len(qids)} questions, {len(rows)} paragraphs\n")

    print(f"{'model':<46}{'R@1':>8}{'R@2':>8}{'R@3':>8}{'pairwise':>10}"
          f"{'vs distract':>12}{'vs corpus':>10}")
    print("-" * 102)
    results = {}
    for m in args.models.split(","):
        m = m.strip()
        if m.startswith("models/") and not Path(m).exists():
            print(f"{m:<46}  (not trained yet, skipped)")
            continue
        sc = score_all(m, rows, args.device)
        r = metrics(rows, sc)
        r.update({f"pairwise_vs_{k}": v for k, v in metrics_by_negtype(rows, sc).items()})
        results[m] = r
        print(f"{m:<46}{r['recall@1']:>8.4f}{r['recall@2']:>8.4f}"
              f"{r['recall@3']:>8.4f}{r['pairwise_acc']:>10.4f}"
              f"{r['pairwise_vs_distractor']:>12.4f}{r['pairwise_vs_corpus']:>10.4f}")

    if len(results) == 2:
        a, b = results.values()
        print(f"\n  delta: R@2 {b['recall@2']-a['recall@2']:+.4f}   "
              f"pairwise {b['pairwise_acc']-a['pairwise_acc']:+.4f}")
    Path("results").mkdir(exist_ok=True)
    Path("results/reranker_eval.json").write_text(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
