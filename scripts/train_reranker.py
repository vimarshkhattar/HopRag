"""Fine-tune the cross-encoder reranker on HotpotQA supporting-fact labels.

Usage:
  ./.venv/bin/python scripts/train_reranker.py --smoke        # 50-batch sanity run
  ./.venv/bin/python scripts/train_reranker.py --epochs 2
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from hoprag.config import get_settings
from hoprag.rerank_train import train

DATA = Path("data/reranker")
OUT = Path("models/reranker-finetuned")


def main() -> int:
    s = get_settings()
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--max-length", type=int, default=256)
    ap.add_argument("--smoke", action="store_true", help="tiny run to prove the loop works")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()

    limit = 1600 if args.smoke else None
    out = Path("models/reranker-smoke") if args.smoke else args.out

    print(f"base   : {s.reranker_model}")
    print(f"device : {s.embedding_device}")
    print(f"data   : {DATA}  (limit={limit})")
    print(f"out    : {out}\n")

    rep = train(DATA / "train.jsonl", DATA / "val.jsonl", out,
                base_model=s.reranker_model, device=s.embedding_device,
                epochs=1 if args.smoke else args.epochs,
                batch_size=args.batch_size, lr=args.lr,
                max_length=args.max_length, seed=s.random_seed, limit=limit)

    print(f"\nbest epoch {rep.best_epoch}  val_loss={rep.best_val_loss:.4f}  "
          f"{rep.train_seconds/60:.1f} min"
          + ("  (early stopped)" if rep.stopped_early else ""))
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
