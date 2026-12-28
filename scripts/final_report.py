"""Consolidate every measured configuration into one table.

Reads the committed result CSVs rather than restating numbers, so the final
table cannot drift from the runs that produced it. Every row names its source
file.

Usage:  ./.venv/bin/python scripts/final_report.py
"""

from __future__ import annotations

import csv
import glob
import json
import sys
from pathlib import Path
from statistics import mean

RESULTS = Path("results")

# label -> (glob, note). Order is the order of the narrative.
CONFIGS = [
    ("vector only (Phase 1 baseline)", "ablation_A_20261227-191658.csv", "no rerank"),
    ("+ cross-encoder rerank",         "ablation_B_20261227-191658.csv", "off-the-shelf"),
    ("+ entity co-mention",            "ablation_C_20261227-191658.csv", "0 graph hops"),
    ("+ relation edges (1 hop)",       "ablation_D_20261227-191658.csv", "graph traversal"),
    ("+ relation triples in prompt",   "ablation_E_20261227-191658.csv", "off-the-shelf reranker"),
    ("+ fine-tuned reranker  ← SHIPPED", "ablation_E_20261228-0751*.csv", "PyTorch, 42 min MPS"),
    ("decomposition agent (not shipped)", "agent_2026*.csv", "18x cost"),
]


def load(pattern: str) -> list[dict] | None:
    hits = sorted(glob.glob(str(RESULTS / pattern)))
    if not hits:
        return None
    return list(csv.DictReader(open(hits[-1]))), Path(hits[-1]).name


def agg(rows: list[dict], qtype: str | None = None) -> dict:
    sel = [r for r in rows if qtype is None or r["qtype"] == qtype]
    if not sel:
        return {}
    return {"n": len(sel),
            "em": mean(float(r["em"]) for r in sel),
            "f1": mean(float(r["f1"]) for r in sel),
            "sf": mean(float(r["sf_recall"]) for r in sel)}


def main() -> int:
    table, sources = [], {}
    for label, pattern, note in CONFIGS:
        got = load(pattern)
        if got is None:
            print(f"  MISSING: {pattern}", file=sys.stderr)
            continue
        rows, fname = got
        table.append({"label": label, "note": note, "csv": fname,
                      "all": agg(rows), "bridge": agg(rows, "bridge"),
                      "comparison": agg(rows, "comparison")})
        sources[label] = fname

    w = 36
    print(f"{'configuration':<{w}}{'EM':>7}{'F1':>7}{'SF':>7}   "
          f"{'bEM':>6}{'bF1':>7}{'bSF':>7}   {'cEM':>6}{'cF1':>7}")
    print("-" * (w + 52))
    for t in table:
        a, b, c = t["all"], t["bridge"], t["comparison"]
        print(f"{t['label']:<{w}}{a['em']:>7.3f}{a['f1']:>7.3f}{a['sf']:>7.3f}   "
              f"{b['em']:>6.3f}{b['f1']:>7.3f}{b['sf']:>7.3f}   "
              f"{c['em']:>6.3f}{c['f1']:>7.3f}")

    base, ship = table[0]["all"], table[5]["all"]
    bb, bs = table[0]["bridge"], table[5]["bridge"]
    print(f"\nbaseline -> shipped")
    print(f"  overall EM {base['em']:.3f} -> {ship['em']:.3f}  "
          f"({(ship['em']-base['em'])/base['em']:+.0%} relative)")
    print(f"  overall F1 {base['f1']:.3f} -> {ship['f1']:.3f}  "
          f"({(ship['f1']-base['f1'])/base['f1']:+.0%} relative)")
    print(f"  bridge  F1 {bb['f1']:.3f} -> {bs['f1']:.3f}  "
          f"({(bs['f1']-bb['f1'])/bb['f1']:+.0%} relative)")
    print(f"  SF recall  {base['sf']:.3f} -> {ship['sf']:.3f}")

    (RESULTS / "final_report.json").write_text(json.dumps(
        {"configs": table, "sources": sources}, indent=2))
    print(f"\n-> results/final_report.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
