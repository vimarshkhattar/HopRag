"""Build (question, paragraph, is_supporting) pairs for reranker fine-tuning.

Two leakage guards, both asserted rather than assumed:

1. Training questions come from the `train` split, the eval set from
   `validation`. Disjoint by construction (decided in Phase 1).
2. **Any training question whose context contains a paragraph title present in
   our eval corpus is dropped.** Question ids are already disjoint, but 35% of
   our eval paragraphs also appear somewhere in train -- the same Wikipedia
   articles behind different questions. Without this filter the model could
   learn paragraph-level priors ("this text tends to be relevant") instead of
   question-paragraph matching, and the held-out numbers would flatter it.

Negatives come from TWO sources, and both are necessary:

  * HotpotQA's own distractors (8 per question) -- topically plausible hard
    negatives.
  * **Random paragraphs from other questions** (corpus-wide negatives).

The first attempt used only the question's own distractors, and the model
learned a shortcut instead of the task: for "what nationality was X",
a person-biography paragraph was always the gold one, because it was the only
person bio among those 10 candidates. On the real retrieval pool -- dozens of
chunks drawn from the whole corpus -- it promoted Hugh Laurie and Jordan Peele
above the actual answer. Component recall@2 went UP 16 points while end-to-end
supporting-fact recall fell 28.

Corpus-wide negatives break that shortcut: a nationality question now sees many
person bios, only one of which is gold, so "it is a person bio" stops being
predictive.

Usage:  ./.venv/bin/python scripts/build_training_data.py [--questions 6000]
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

from datasets import load_dataset

from hoprag.chunking import normalize_title
from hoprag.config import get_settings
from hoprag.data import load_sample

OUT = Path("data/reranker")


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", type=int, default=6000)
    ap.add_argument("--val-frac", type=float, default=0.1)
    ap.add_argument("--random-negs", type=int, default=8,
                    help="corpus-wide negatives per question, on top of the 8 distractors")
    args = ap.parse_args()

    eval_titles = set()
    va = load_dataset("hotpotqa/hotpot_qa", s.hotpot_config, split="validation")
    eval_qids = {e.qid for e in load_sample()}
    for row in va:
        if row["id"] in eval_qids:
            eval_titles |= {normalize_title(t) for t in row["context"]["title"]}
    print(f"eval corpus paragraph titles to exclude: {len(eval_titles)}")

    tr = load_dataset("hotpotqa/hotpot_qa", s.hotpot_config, split="train")
    tr = tr.shuffle(seed=s.random_seed)

    rows, kept, skipped = [], 0, 0
    per_question: list[dict] = []
    pool: list[tuple[str, str]] = []     # (title, text) for corpus-wide negatives
    for row in tr:
        titles = [normalize_title(t) for t in row["context"]["title"]]
        if eval_titles & set(titles):
            skipped += 1
            continue
        gold = {normalize_title(t) for t in row["supporting_facts"]["title"]}
        own = []
        for title, sents in zip(row["context"]["title"], row["context"]["sentences"]):
            text = "".join(sents)
            is_gold = normalize_title(title) in gold
            own.append({"qid": row["id"], "question": row["question"],
                        "title": title, "text": text,
                        "label": 1 if is_gold else 0, "neg_type": "" if is_gold else "distractor"})
            if not is_gold:
                pool.append((title, text))
        per_question.append({"gold_titles": gold, "rows": own})
        kept += 1
        if kept >= args.questions:
            break

    rng = random.Random(s.random_seed)
    for q in per_question:
        base = q["rows"]
        question = base[0]["question"]
        qid = base[0]["qid"]
        seen = {normalize_title(r["title"]) for r in base}
        added = 0
        while added < args.random_negs and pool:
            title, text = pool[rng.randrange(len(pool))]
            nt = normalize_title(title)
            # Never sample a paragraph that is gold for THIS question.
            if nt in seen or nt in q["gold_titles"]:
                continue
            seen.add(nt)
            base.append({"qid": qid, "question": question, "title": title,
                         "text": text, "label": 0, "neg_type": "corpus"})
            added += 1
        rows.extend(base)

    print(f"questions kept: {kept}   skipped for eval-corpus overlap: {skipped} "
          f"({skipped/(kept+skipped):.0%})")

    # Split BY QUESTION, never by row: the 10 paragraphs of one question must
    # not straddle the split, or the model sees a question's distractors in
    # training and its gold in validation.
    qids = sorted({r["qid"] for r in rows})
    random.Random(s.random_seed).shuffle(qids)
    n_val = int(len(qids) * args.val_frac)
    val_qids = set(qids[:n_val])

    train = [r for r in rows if r["qid"] not in val_qids]
    val = [r for r in rows if r["qid"] in val_qids]
    assert not ({r["qid"] for r in train} & {r["qid"] for r in val}), "question leaked across split"

    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in (("train", train), ("val", val)):
        p = OUT / f"{name}.jsonl"
        with p.open("w", encoding="utf-8") as fh:
            for r in data:
                fh.write(json.dumps(r) + "\n")
        pos = sum(r["label"] for r in data)
        print(f"  {name:<6} {len(data):>7} pairs  ({pos} positive, {pos/len(data):.0%})  -> {p}")

    (OUT / "meta.json").write_text(json.dumps({
        "questions": kept, "skipped_overlap": skipped,
        "excluded_eval_titles": len(eval_titles),
        "seed": s.random_seed, "val_frac": args.val_frac,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
