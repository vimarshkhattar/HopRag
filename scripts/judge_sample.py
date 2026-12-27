"""Judge every relation in the hand-check sample, and emit a calibration set.

Writes:
  results/judged.json          every verdict with its evidence
  results/calibrate.md         20 verdicts for a human to confirm or overturn

Usage:  ./.venv/bin/python scripts/judge_sample.py [--n 30] [--workers 4]
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import random
import sys
from dataclasses import asdict
from pathlib import Path

from hoprag.config import get_settings
from hoprag.extraction import extract_chunk, get_extractor
from hoprag.judge import get_judge, judge_relation, summarize

sys.path.insert(0, str(Path(__file__).parent))
from bakeoff import sample_chunks  # noqa: E402


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--workers", type=int, default=s.extraction_workers)
    ap.add_argument("--calibrate", type=int, default=20)
    args = ap.parse_args()

    chunks = sample_chunks(args.n)
    print(f"extracting {len(chunks)} chunks with {s.extraction_model} ...")
    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(
            lambda c: (c, extract_chunk(c, extractor=get_extractor())), chunks))

    jobs = [(c, r) for c, rel_r in results if rel_r.ok
            for r in rel_r.extraction.relations
            for c, r in [(c, r)]]
    print(f"judging {len(jobs)} relations with {s.judge_model} ...")

    def do(job):
        chunk, rel = job
        return judge_relation(get_judge(), chunk.text, chunk.title,
                              rel.source, rel.type.value, rel.target)

    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        verdicts = list(pool.map(do, jobs))

    stats = summarize(verdicts)
    Path("results").mkdir(exist_ok=True)
    Path("results/judged.json").write_text(json.dumps(
        {"extraction_model": s.extraction_model, "judge_model": s.judge_model,
         "summary": stats, "verdicts": [asdict(v) for v in verdicts]}, indent=2))

    print("\n--- judged ---")
    for k, v in stats.items():
        print(f"  {k:<30} {v}")

    # Calibration sample: stratified so the human sees disagreement-prone cases,
    # not 20 easy CORRECTs that would inflate apparent agreement.
    rng = random.Random(s.random_seed)
    by = {k: [v for v in verdicts if v.verdict == k]
          for k in ("CORRECT", "WRONG", "UNCLEAR")}
    picks: list = []
    for k, share in (("CORRECT", 0.5), ("WRONG", 0.3), ("UNCLEAR", 0.2)):
        want = int(args.calibrate * share)
        picks += rng.sample(by[k], min(want, len(by[k])))
    picks = picks[: args.calibrate]

    lines = ["# Judge calibration", "",
             f"The judge ({s.judge_model}) graded relations extracted by "
             f"{s.extraction_model}.", "",
             "For each, mark **A** if you agree with the judge, **D** if you disagree.",
             "This gives judge-vs-human agreement so the headline precision can be "
             "reported honestly.", ""]
    for i, v in enumerate(picks, 1):
        lines += [f"### {i}. judge says **{v.verdict}**",
                  f"- relation: `{v.source}` --{v.relation}--> `{v.target}`",
                  f"- from: _{v.title}_",
                  "- your call (A/D): ", ""]
    Path("results/calibrate.md").write_text("\n".join(lines))
    print(f"\n-> results/judged.json")
    print(f"-> results/calibrate.md  ({len(picks)} items to confirm)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
