"""Model bake-off for extraction.

Phase 2 is a gate: a full extraction pass is an ~8-hour commitment, so the
model choice has to be made on a small sample first. All candidates see the
same chunks, the same prompt and the same seed.

Usage:  ./.venv/bin/python scripts/bakeoff.py [--n 30] [--models qwen3:8b,qwen3:4b]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

from hoprag.config import get_settings
from hoprag.data import build_corpus, load_sample
from hoprag.extraction import extract_chunk, get_extractor

OUT = Path("results")


def sample_chunks(n: int, gold_only: bool = False):
    """RANDOM chunks by default, deterministically seeded.

    An earlier version sampled gold paragraphs only. That was wrong: gold
    paragraphs are the most content-rich in the corpus, so a model can look
    perfect on them while silently returning nothing on ordinary chunks --
    which is exactly what qwen3:4b did on 41% of the corpus. A model is
    chosen for the whole corpus, so it must be measured on the whole corpus.
    """
    import random

    examples = load_sample()
    corpus = build_corpus(examples)
    if gold_only:
        seen, chunks = set(), []
        for title in (t for e in examples for t in e.gold_titles):
            c = corpus.by_title(title)
            if c and c.chunk_id not in seen:
                seen.add(c.chunk_id)
                chunks.append(c)
            if len(chunks) >= n:
                break
        return chunks
    chunks = list(corpus.chunks.values())
    random.Random(get_settings().random_seed).shuffle(chunks)
    return chunks[:n]


def run_model(model: str, chunks: list) -> dict:
    extractor = get_extractor(model=model)
    results = []
    for i, c in enumerate(chunks, 1):
        r = extract_chunk(c, extractor=extractor)
        results.append(r)
        print(f"    {i:3d}/{len(chunks)}  {r.elapsed_s:5.1f}s  "
              f"{'ok ' if r.ok else 'FAIL'}  "
              f"ents={len(r.extraction.entities) if r.ok else 0:2d} "
              f"rels={len(r.extraction.relations) if r.ok else 0:2d} "
              f"dropped={len(r.dropped):2d}  {c.title[:38]}", flush=True)

    ok = [r for r in results if r.ok]
    # An extraction that parses but contains nothing is not a success. Counting
    # it as one is what hid qwen3:4b's 41% silent-empty rate.
    non_empty = [r for r in ok if r.extraction.entities]
    total_rel = sum(len(r.extraction.relations) for r in ok)
    total_drop = sum(len(r.dropped) for r in ok)
    reasons = Counter(why for r in ok for *_, why in r.dropped)

    return {
        "model": model,
        "n_chunks": len(chunks),
        "validity_rate": round(len(ok) / len(chunks), 4),
        "non_empty_rate": round(len(non_empty) / len(chunks), 4),
        "retry_rate": round(mean(r.attempts > 1 for r in results), 4),
        "mean_s_per_chunk": round(mean(r.elapsed_s for r in results), 2),
        "projected_1491_hours": round(mean(r.elapsed_s for r in results) * 1491 / 3600, 2),
        "mean_entities": round(mean(len(r.extraction.entities) for r in ok), 2) if ok else 0,
        "mean_relations_kept": round(mean(len(r.extraction.relations) for r in ok), 2) if ok else 0,
        "drop_rate": round(total_drop / (total_rel + total_drop), 4) if (total_rel + total_drop) else 0.0,
        "repaired_total": sum(r.repaired for r in ok),
        "top_drop_reasons": reasons.most_common(4),
        "results": [r.to_record() for r in results],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--models", default="qwen3:4b,qwen3:8b")
    args = ap.parse_args()

    chunks = sample_chunks(args.n)
    print(f"Bake-off on {len(chunks)} gold chunks\n")

    summaries = []
    for model in args.models.split(","):
        print(f"  === {model} ===")
        try:
            s = run_model(model.strip(), chunks)
        except Exception as exc:  # noqa: BLE001
            print(f"    model unusable: {type(exc).__name__}: {exc}")
            continue
        summaries.append(s)
        OUT.mkdir(exist_ok=True)
        path = OUT / f"bakeoff_{model.replace(':', '-')}.json"
        path.write_text(json.dumps(s, indent=2))
        print(f"    -> {path}\n")

    print("\n" + "=" * 102)
    print(f"{'model':<16}{'valid':>7}{'nonEmpty':>10}{'retry':>7}{'s/chunk':>9}{'est hrs':>9}"
          f"{'ents':>7}{'rels':>7}{'drop%':>8}")
    print("=" * 102)
    for s in summaries:
        print(f"{s['model']:<16}{s['validity_rate']:>7.1%}{s['non_empty_rate']:>10.1%}{s['retry_rate']:>7.1%}"
              f"{s['mean_s_per_chunk']:>9.1f}{s['projected_1491_hours']:>9.1f}"
              f"{s['mean_entities']:>7.1f}{s['mean_relations_kept']:>7.1f}{s['drop_rate']:>8.1%}")
    print()
    for s in summaries:
        if s["top_drop_reasons"]:
            print(f"  {s['model']} drop reasons: {s['top_drop_reasons']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
