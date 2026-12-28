"""Compare the LangGraph decomposition agent against one-shot hybrid retrieval.

The guide's instruction, and the honest one: keep whichever scores better.
The agent costs ~4-7 LLM calls per question against the one-shot path's 1, so
it has to earn that.

Usage:  ./.venv/bin/python scripts/run_agent_eval.py [--n 150] [--max-hops 3]
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from hoprag.agent import build_agent, run_agent
from hoprag.config import get_settings
from hoprag.data import load_sample
from hoprag.evaluate import _git_sha
from hoprag.index import corpus_fingerprint
from hoprag.metrics import exact_match, f1, supporting_fact_recall

RESULTS = Path("results")


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=s.eval_sample_size)
    ap.add_argument("--k", type=int, default=s.top_k)
    ap.add_argument("--max-hops", type=int, default=s.agent_max_hops)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    examples = load_sample(n=args.n)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    RESULTS.mkdir(exist_ok=True)

    def one(ex):
        agent = build_agent(mode="rel1", k=args.k, max_hops=args.max_hops)
        r = run_agent(ex.question, agent=agent)
        f1s, _, _ = f1(r.answer, ex.answer)
        return {
            "qid": ex.qid, "qtype": ex.qtype, "question": ex.question,
            "gold_answer": ex.answer, "prediction": r.answer,
            "em": exact_match(r.answer, ex.answer), "f1": round(f1s, 4),
            "gold_titles": "|".join(ex.gold_titles),
            "retrieved_titles": "|".join(r.titles),
            "sf_recall": round(supporting_fact_recall(r.titles, list(ex.gold_titles)), 4),
            "hops": r.hops, "llm_calls": r.llm_calls,
            "sub_questions": " || ".join(r.sub_questions),
            "total_s": round(r.total_s, 2),
        }

    print(f"agent eval: {len(examples)} questions, max_hops={args.max_hops}", flush=True)
    t = time.perf_counter()
    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(one, examples))
    elapsed = time.perf_counter() - t

    path = RESULTS / f"agent_{stamp}.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

    def agg(sub):
        if not sub:
            return {"n": 0}
        return {"n": len(sub), "em": round(mean(r["em"] for r in sub), 4),
                "f1": round(mean(r["f1"] for r in sub), 4),
                "sf": round(mean(r["sf_recall"] for r in sub), 4),
                "mean_hops": round(mean(r["hops"] for r in sub), 2),
                "mean_llm_calls": round(mean(r["llm_calls"] for r in sub), 2),
                "median_s": round(sorted(r["total_s"] for r in sub)[len(sub)//2], 2)}

    summary = {"overall": agg(rows),
               "bridge": agg([r for r in rows if r["qtype"] == "bridge"]),
               "comparison": agg([r for r in rows if r["qtype"] == "comparison"])}
    meta = {"timestamp_utc": stamp, "git_sha": _git_sha(), "max_hops": args.max_hops,
            "corpus": corpus_fingerprint(), "reranker": s.reranker_model,
            "wall_clock_s": round(elapsed, 1), "csv": path.name, "summary": summary}
    (RESULTS / f"agent_{stamp}.json").write_text(json.dumps(meta, indent=2))

    print(json.dumps(summary, indent=2))
    print(f"\nwall clock {elapsed/60:.1f} min -> results/{path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
