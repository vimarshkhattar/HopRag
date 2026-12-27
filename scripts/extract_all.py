"""Full extraction pass over the corpus. Resumable.

Measured at ~20s/chunk for qwen3:8b, so a full pass over 1,491 chunks is a
multi-hour, unattended commitment. Two consequences shape this script:

  * It appends to JSONL and skips chunk_ids already present, so an interrupted
    run resumes instead of restarting. Losing six hours to a laptop sleeping
    is not an acceptable failure mode.
  * It never raises on a single bad chunk. `extract_chunk` returns a failure
    record after exhausting retries; those are written too, so the failure rate
    is measurable afterwards rather than invisible.

Usage:  ./.venv/bin/python scripts/extract_all.py [--model qwen3:8b] [--limit N]
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
import time
import threading
from pathlib import Path

from hoprag.config import get_settings
from hoprag.data import build_corpus, load_sample
from hoprag.extraction import extract_chunk, get_extractor

OUT = Path("data/extractions.jsonl")


def already_done(path: Path) -> set[str]:
    if not path.exists():
        return set()
    done = set()
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                done.add(json.loads(line)["chunk_id"])
            except (json.JSONDecodeError, KeyError):
                continue  # a partial final line from a hard kill
    return done


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=s.extraction_model)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--workers", type=int, default=s.extraction_workers)
    args = ap.parse_args()

    corpus = build_corpus(load_sample())
    chunks = list(corpus.chunks.values())
    if args.limit:
        chunks = chunks[: args.limit]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = already_done(args.out)
    todo = [c for c in chunks if c.chunk_id not in done]

    print(f"model      : {args.model}")
    print(f"corpus     : {len(chunks)} chunks")
    print(f"already done: {len(done)}")
    print(f"to extract : {len(todo)}")
    if not todo:
        print("nothing to do")
        return 0

    print(f"workers    : {args.workers}")
    started = time.perf_counter()
    state = {"done": 0, "failures": 0}
    lock = threading.Lock()

    def work(chunk):
        # One extractor per worker: ChatOllama is cheap to construct and this
        # avoids sharing one client across threads.
        return extract_chunk(chunk, extractor=get_extractor(model=args.model))

    with args.out.open("a", encoding="utf-8") as fh:
        with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
            for res in pool.map(work, todo):
                with lock:
                    fh.write(json.dumps(res.to_record()) + "\n")
                    fh.flush()  # survive a kill; the point of resumability
                    state["done"] += 1
                    if not res.ok:
                        state["failures"] += 1
                    i = state["done"]
                    if i % 20 == 0 or i == len(todo):
                        elapsed = time.perf_counter() - started
                        rate = elapsed / i
                        eta = rate * (len(todo) - i) / 3600
                        print(f"  {i:4d}/{len(todo)}  {rate:5.2f}s/chunk  "
                              f"fail={state['failures']:3d}  ETA {eta:5.2f}h", flush=True)
    failures = state["failures"]

    total = time.perf_counter() - started
    print(f"\ndone: {len(todo)} chunks in {total/3600:.2f}h "
          f"({total/len(todo):.1f}s/chunk), {failures} failures")
    print(f"-> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
