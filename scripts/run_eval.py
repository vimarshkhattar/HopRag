"""Run the baseline eval set and write results/*.csv + *.meta.json.

Usage:  ./.venv/bin/python scripts/run_eval.py [--n 150] [--name baseline]
"""

from __future__ import annotations

import argparse
import json
import sys

from hoprag.config import get_settings
from hoprag.data import load_sample
from hoprag.evaluate import evaluate
from hoprag.index import count_chunks


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=s.eval_sample_size)
    ap.add_argument("--seed", type=int, default=s.random_seed)
    ap.add_argument("--name", default="baseline")
    ap.add_argument("--k", type=int, default=s.top_k)
    args = ap.parse_args()

    if count_chunks() == 0:
        print("No chunks in Neo4j. Run scripts/ingest_baseline.py first.")
        return 1

    examples = load_sample(n=args.n, seed=args.seed)
    print(f"Evaluating {len(examples)} questions (k={args.k}, "
          f"model={s.ollama_model}, reasoning={s.ollama_reasoning})")
    meta = evaluate(examples, run_name=args.name, k=args.k)

    print("\n--- summary ---")
    print(json.dumps(meta["summary"], indent=2))
    print(f"\nwall clock: {meta['wall_clock_s']}s -> results/{meta['csv']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
