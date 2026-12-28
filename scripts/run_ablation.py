"""Phase 5 ablation: attribute any gain to the component that produced it.

ADR-0008 measured that relation edges add only 1.7% retrieval reach over
plain entity co-mention. So this does not ask "does GraphRAG help" -- it asks
which part helps, with an arm per component:

  A vector            vector k=5, no rerank          (the Phase 1 baseline)
  B vector+rerank     vector k=20 -> rerank -> 5     (isolates the reranker)
  C +shared           B + chunks sharing an entity   (0 graph hops)
  D +rel1             C + one REL hop                (isolates relation edges)
  E +rel1+triples     D with triples in the prompt   (the guide's step 5e)

Usage:  ./.venv/bin/python scripts/run_ablation.py [--n 150] [--arms A,B,C,D,E]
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

from hoprag.config import get_settings
from hoprag.data import load_sample
from hoprag.evaluate import _git_sha
from hoprag.index import corpus_fingerprint
from hoprag.metrics import exact_match, f1, supporting_fact_recall
from hoprag.rag import answer, answer_hybrid

ARMS = {
    "A": ("vector",          dict(kind="baseline")),
    "B": ("vector+rerank",   dict(kind="hybrid", mode="vector", triples=False)),
    "C": ("+shared",         dict(kind="hybrid", mode="shared", triples=False)),
    "D": ("+rel1",           dict(kind="hybrid", mode="rel1",   triples=False)),
    "E": ("+rel1+triples",   dict(kind="hybrid", mode="rel1",   triples=True)),
}
RESULTS = Path("results")


def run_one(ex, cfg, k):
    if cfg["kind"] == "baseline":
        r = answer(ex.question, k=k)
    else:
        r = answer_hybrid(ex.question, mode=cfg["mode"], k=k,
                          with_triples=cfg["triples"])
    f1s, _, _ = f1(r.answer, ex.answer)
    return {
        "qid": ex.qid, "qtype": ex.qtype, "question": ex.question,
        "gold_answer": ex.answer, "prediction": r.answer,
        "em": exact_match(r.answer, ex.answer), "f1": round(f1s, 4),
        "gold_titles": "|".join(ex.gold_titles),
        "retrieved_titles": "|".join(c["title"] for c in r.chunks),
        "sf_recall": round(supporting_fact_recall(
            [c["title"] for c in r.chunks], list(ex.gold_titles)), 4),
        "n_graph": getattr(r, "n_graph", 0),
        "n_triples": getattr(r, "n_triples", 0),
        "retrieval_s": round(r.retrieval_s, 4),
        "total_s": round(r.total_s, 4),
    }


def summarize(rows):
    def agg(sub):
        if not sub:
            return {"n": 0}
        return {"n": len(sub),
                "em": round(mean(r["em"] for r in sub), 4),
                "f1": round(mean(r["f1"] for r in sub), 4),
                "sf": round(mean(r["sf_recall"] for r in sub), 4)}
    return {"overall": agg(rows),
            "bridge": agg([r for r in rows if r["qtype"] == "bridge"]),
            "comparison": agg([r for r in rows if r["qtype"] == "comparison"])}


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=s.eval_sample_size)
    ap.add_argument("--k", type=int, default=s.top_k)
    ap.add_argument("--arms", default="A,B,C,D,E")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    examples = load_sample(n=args.n)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    RESULTS.mkdir(exist_ok=True)
    report = {"timestamp_utc": stamp, "git_sha": _git_sha(), "n": len(examples),
              "k": args.k, "corpus": corpus_fingerprint(), "arms": {}}

    for code in args.arms.split(","):
        label, cfg = ARMS[code.strip()]
        print(f"\n=== {code}  {label} ===", flush=True)
        t = time.perf_counter()
        with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
            rows = list(pool.map(lambda ex: run_one(ex, cfg, args.k), examples))
        elapsed = time.perf_counter() - t

        path = RESULTS / f"ablation_{code}_{stamp}.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

        summ = summarize(rows)
        report["arms"][code] = {"label": label, "csv": path.name,
                                "wall_clock_s": round(elapsed, 1), **summ}
        o, b = summ["overall"], summ["bridge"]
        print(f"  overall EM={o['em']:.3f} F1={o['f1']:.3f} SF={o['sf']:.3f}  "
              f"| bridge EM={b['em']:.3f} F1={b['f1']:.3f} SF={b['sf']:.3f}  "
              f"| {elapsed:.0f}s", flush=True)

    (RESULTS / f"ablation_{stamp}.json").write_text(json.dumps(report, indent=2))

    print(f"\n{'arm':<18}{'EM':>8}{'F1':>8}{'SF':>8}   {'bridge EM':>10}{'bridge F1':>11}{'bridge SF':>11}")
    print("-" * 76)
    for code, a in report["arms"].items():
        o, b = a["overall"], a["bridge"]
        print(f"{code} {a['label']:<16}{o['em']:>8.3f}{o['f1']:>8.3f}{o['sf']:>8.3f}"
              f"   {b['em']:>10.3f}{b['f1']:>11.3f}{b['sf']:>11.3f}")
    print(f"\n-> results/ablation_{stamp}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
