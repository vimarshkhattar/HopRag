"""Run the eval set and write results that a resume number can be traced to.

Every run writes two files: a per-question CSV and a metadata JSON recording
the models, settings, seed and git SHA. A number with no run behind it does
not go on a resume.
"""

from __future__ import annotations

import csv
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from .config import get_settings
from .data import QAExample
from .index import corpus_fingerprint
from .metrics import exact_match, f1, supporting_fact_recall
from .rag import answer

RESULTS_DIR = Path("results")

FIELDS = [
    "qid", "qtype", "level", "question", "gold_answer", "prediction",
    "em", "f1", "precision", "recall",
    "gold_titles", "retrieved_titles", "sf_recall",
    "retrieval_s", "generation_s", "total_s",
]


def _git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def evaluate(
    examples: list[QAExample], run_name: str = "baseline", k: int | None = None
) -> dict:
    s = get_settings()
    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    csv_path = RESULTS_DIR / f"{run_name}_{stamp}.csv"
    meta_path = RESULTS_DIR / f"{run_name}_{stamp}.meta.json"

    rows: list[dict] = []
    started = time.perf_counter()

    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for i, ex in enumerate(examples, 1):
            res = answer(ex.question, k=k)
            f1_score, precision, recall = f1(res.answer, ex.answer)
            row = {
                "qid": ex.qid,
                "qtype": ex.qtype,
                "level": ex.level,
                "question": ex.question,
                "gold_answer": ex.answer,
                "prediction": res.answer,
                "em": exact_match(res.answer, ex.answer),
                "f1": round(f1_score, 4),
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "gold_titles": "|".join(ex.gold_titles),
                "retrieved_titles": "|".join(res.retrieved_titles),
                "sf_recall": round(
                    supporting_fact_recall(res.retrieved_titles, list(ex.gold_titles)), 4
                ),
                "retrieval_s": round(res.retrieval_s, 4),
                "generation_s": round(res.generation_s, 4),
                "total_s": round(res.total_s, 4),
            }
            writer.writerow(row)
            rows.append(row)
            if i % 10 == 0 or i == len(examples):
                print(f"  {i}/{len(examples)}  "
                      f"EM={mean(r['em'] for r in rows):.3f} "
                      f"F1={mean(r['f1'] for r in rows):.3f} "
                      f"SF={mean(r['sf_recall'] for r in rows):.3f}", flush=True)

    elapsed = time.perf_counter() - started
    summary = summarize(rows)
    meta = {
        "run_name": run_name,
        "timestamp_utc": stamp,
        "git_sha": _git_sha(),
        "n_examples": len(rows),
        "top_k": k if k is not None else s.top_k,
        "ann_overfetch": s.ann_overfetch,
        "corpus": corpus_fingerprint(),
        "llm_model": s.ollama_model,
        "llm_reasoning": s.ollama_reasoning,
        "embedding_model": s.embedding_model,
        "hotpot_config": s.hotpot_config,
        "hotpot_split": s.hotpot_split,
        "seed": s.random_seed,
        "wall_clock_s": round(elapsed, 1),
        "summary": summary,
        "csv": csv_path.name,
    }
    meta_path.write_text(json.dumps(meta, indent=2))
    return meta


def summarize(rows: list[dict]) -> dict:
    """Overall plus a bridge/comparison split.

    HotpotQA validation has no single-hop questions -- every row is `level:
    hard` -- so bridge vs comparison stands in for hard vs easy. Bridge
    questions need hop 2's query to depend on hop 1's answer; comparison
    questions name both entities up front. Reporting only the overall number
    would hide exactly the effect later phases are meant to produce.
    """
    def agg(subset: list[dict]) -> dict:
        if not subset:
            return {"n": 0}
        return {
            "n": len(subset),
            "em": round(mean(r["em"] for r in subset), 4),
            "f1": round(mean(r["f1"] for r in subset), 4),
            "sf_recall": round(mean(r["sf_recall"] for r in subset), 4),
            "median_total_s": round(
                sorted(r["total_s"] for r in subset)[len(subset) // 2], 3
            ),
        }

    return {
        "overall": agg(rows),
        "bridge": agg([r for r in rows if r["qtype"] == "bridge"]),
        "comparison": agg([r for r in rows if r["qtype"] == "comparison"]),
    }
