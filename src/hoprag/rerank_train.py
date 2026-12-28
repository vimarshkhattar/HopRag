"""Fine-tune the cross-encoder reranker. Explicit PyTorch, not a .fit() wrapper.

The ablation (ADR-0009) found the off-the-shelf reranker is the single largest
accuracy win in the whole system, so it is the highest-value component to
improve. It also has a specific, diagnosed weakness: it scores second-hop
paragraphs poorly because they do not lexically match the question. Asked
"Where was the director of Ed Wood born?", it ranked "Tim Burton was born in
Burbank" at -6.7 -- below an irrelevant chunk.

HotpotQA's supporting-fact labels are exactly the supervision for that: a gold
paragraph is labelled relevant whether or not it shares words with the
question.
"""

from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from transformers import AutoModelForSequenceClassification, AutoTokenizer


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.mps.manual_seed(seed) if torch.backends.mps.is_available() else None


class PairDataset(Dataset):
    """(question, paragraph) -> relevance in {0, 1}.

    Tokenisation happens in the collate function, not here: batching variable
    lengths and padding once per batch is far cheaper than padding every
    example to a global maximum.
    """

    def __init__(self, path: Path):
        self.rows = [json.loads(l) for l in path.open(encoding="utf-8")]

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, i: int) -> dict:
        r = self.rows[i]
        return {"question": r["question"], "text": r["text"],
                "label": float(r["label"]), "qid": r["qid"]}


def make_collate(tokenizer, max_length: int = 256):
    def collate(batch: list[dict]) -> dict:
        enc = tokenizer([b["question"] for b in batch], [b["text"] for b in batch],
                        padding=True, truncation=True, max_length=max_length,
                        return_tensors="pt")
        enc["labels"] = torch.tensor([b["label"] for b in batch], dtype=torch.float)
        return enc
    return collate


@dataclass
class TrainReport:
    epochs_run: int = 0
    best_epoch: int = 0
    best_val_loss: float = float("inf")
    history: list[dict] = field(default_factory=list)
    train_seconds: float = 0.0
    stopped_early: bool = False


@torch.no_grad()
def evaluate(model, loader, device, loss_fn) -> dict:
    model.eval()
    total, n = 0.0, 0
    logits_all, labels_all = [], []
    for batch in loader:
        labels = batch.pop("labels").to(device)
        batch = {k: v.to(device) for k, v in batch.items()}
        logits = model(**batch).logits.squeeze(-1)
        total += loss_fn(logits, labels).item() * labels.size(0)
        n += labels.size(0)
        logits_all.append(logits.float().cpu())
        labels_all.append(labels.float().cpu())
    logits = torch.cat(logits_all)
    labels = torch.cat(labels_all)
    # Rank-based accuracy: fraction of (positive, negative) pairs ordered
    # correctly. Insensitive to the threshold, which is what matters for a
    # reranker -- we never threshold its score, only sort by it.
    pos, neg = logits[labels == 1], logits[labels == 0]
    if len(pos) and len(neg):
        sample = min(len(pos), len(neg), 2000)
        auc = (pos[:sample].unsqueeze(1) > neg[:sample].unsqueeze(0)).float().mean().item()
    else:
        auc = float("nan")
    return {"loss": total / max(n, 1), "pairwise_acc": auc}


def train(
    train_path: Path, val_path: Path, out_dir: Path,
    base_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    device: str = "mps", epochs: int = 3, batch_size: int = 32,
    lr: float = 2e-5, max_length: int = 256, patience: int = 1,
    seed: int = 42, limit: int | None = None, log_every: int = 200,
) -> TrainReport:
    set_seed(seed)
    tok = AutoTokenizer.from_pretrained(base_model)
    model = AutoModelForSequenceClassification.from_pretrained(
        base_model, num_labels=1).to(device)

    tr_ds, va_ds = PairDataset(train_path), PairDataset(val_path)
    if limit:
        tr_ds.rows = tr_ds.rows[:limit]
        va_ds.rows = va_ds.rows[:max(limit // 10, 50)]

    collate = make_collate(tok, max_length)
    g = torch.Generator().manual_seed(seed)
    tr_dl = DataLoader(tr_ds, batch_size=batch_size, shuffle=True,
                       collate_fn=collate, generator=g)
    va_dl = DataLoader(va_ds, batch_size=batch_size * 2, shuffle=False,
                       collate_fn=collate)

    # Positives are 20% of pairs (2 gold of 10 paragraphs). Weighting them up
    # stops the model from scoring everything negative and still looking good
    # on loss.
    pos = sum(r["label"] for r in tr_ds.rows)
    pos_weight = torch.tensor([(len(tr_ds.rows) - pos) / max(pos, 1)], device=device)
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    eval_loss_fn = nn.BCEWithLogitsLoss()
    opt = torch.optim.AdamW(model.parameters(), lr=lr)

    report = TrainReport()
    out_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    bad_epochs = 0

    for epoch in range(1, epochs + 1):
        model.train()
        running, seen = 0.0, 0
        for step, batch in enumerate(tr_dl, 1):
            labels = batch.pop("labels").to(device)
            batch = {k: v.to(device) for k, v in batch.items()}
            logits = model(**batch).logits.squeeze(-1)
            loss = loss_fn(logits, labels)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            opt.zero_grad(set_to_none=True)
            running += loss.item() * labels.size(0)
            seen += labels.size(0)
            if step % log_every == 0:
                print(f"    epoch {epoch} step {step}/{len(tr_dl)} "
                      f"train_loss={running/seen:.4f}", flush=True)

        val = evaluate(model, va_dl, device, eval_loss_fn)
        rec = {"epoch": epoch, "train_loss": running / max(seen, 1), **val}
        report.history.append(rec)
        report.epochs_run = epoch
        print(f"  epoch {epoch}: train_loss={rec['train_loss']:.4f} "
              f"val_loss={val['loss']:.4f} pairwise_acc={val['pairwise_acc']:.4f}", flush=True)

        if val["loss"] < report.best_val_loss:
            report.best_val_loss, report.best_epoch = val["loss"], epoch
            model.save_pretrained(out_dir)
            tok.save_pretrained(out_dir)
            bad_epochs = 0
        else:
            bad_epochs += 1
            if bad_epochs > patience:
                # Keep the checkpoint from the best epoch, not the last one.
                report.stopped_early = True
                print(f"  early stop: val loss did not improve for "
                      f"{bad_epochs} epoch(s)", flush=True)
                break

    report.train_seconds = time.perf_counter() - started
    (out_dir / "train_report.json").write_text(json.dumps({
        "base_model": base_model, "epochs_run": report.epochs_run,
        "best_epoch": report.best_epoch, "best_val_loss": report.best_val_loss,
        "stopped_early": report.stopped_early,
        "train_seconds": round(report.train_seconds, 1),
        "n_train_pairs": len(tr_ds.rows), "n_val_pairs": len(va_ds.rows),
        "batch_size": batch_size, "lr": lr, "max_length": max_length, "seed": seed,
        "history": report.history,
    }, indent=2))
    return report
