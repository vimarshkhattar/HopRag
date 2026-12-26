"""Build the Phase 1 corpus and load it into Neo4j.

Usage:  ./.venv/bin/python scripts/ingest_baseline.py [--n 150]
"""

from __future__ import annotations

import argparse
import sys
import time

from hoprag.config import get_settings
from hoprag.data import build_corpus, load_sample, missing_gold_titles
from hoprag.embed import encode
from hoprag.index import count_chunks, create_schema, drop_all_chunks, upsert_chunks


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=s.eval_sample_size)
    ap.add_argument("--seed", type=int, default=s.random_seed)
    args = ap.parse_args()

    print(f"Loading {args.n} HotpotQA {s.hotpot_split} questions (seed={args.seed})")
    examples = load_sample(n=args.n, seed=args.seed)
    corpus = build_corpus(examples)
    print(f"  questions : {len(examples)}")
    print(f"  chunks    : {len(corpus)}")
    if corpus.title_conflicts:
        print(f"  WARNING: {len(corpus.title_conflicts)} title conflicts "
              f"(same title, different text); first kept")

    missing = missing_gold_titles(examples, corpus)
    if missing:
        # Hard stop. Missing gold paragraphs cap supporting-fact recall below
        # 1.0 for reasons unrelated to retrieval, invalidating the baseline.
        print(f"  FATAL: {len(missing)} gold titles absent from corpus: {missing[:5]}")
        return 1
    print("  gold check: all gold titles present")

    print("Embedding...")
    t = time.perf_counter()
    chunks = list(corpus.chunks.values())
    vecs = encode([c.text for c in chunks], show_progress=True)
    print(f"  {vecs.shape} in {time.perf_counter() - t:.1f}s")

    print("Writing to Neo4j...")
    create_schema()
    drop_all_chunks()
    n = upsert_chunks(chunks, vecs)
    print(f"  upserted {n}; chunks in db: {count_chunks()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
