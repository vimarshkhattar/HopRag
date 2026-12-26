"""HotpotQA loading and corpus construction.

Sampling is deterministic: the same seed must produce the same eval set, or
two runs are not comparable and no reported delta means anything.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from datasets import load_dataset

from .chunking import normalize_title, paragraph_to_chunk
from .config import get_settings
from .schema import Chunk


@dataclass(frozen=True)
class QAExample:
    qid: str
    question: str
    answer: str
    qtype: str   # "bridge" | "comparison"
    level: str   # validation is uniformly "hard"
    gold_titles: tuple[str, ...]
    gold_sent_ids: tuple[tuple[str, int], ...]


@dataclass
class Corpus:
    chunks: dict[str, Chunk] = field(default_factory=dict)  # chunk_id -> Chunk
    title_conflicts: list[str] = field(default_factory=list)

    def by_title(self, title: str) -> Chunk | None:
        from .chunking import chunk_id_for

        return self.chunks.get(chunk_id_for(title))

    def __len__(self) -> int:
        return len(self.chunks)


def load_sample(
    n: int | None = None, seed: int | None = None
) -> list[QAExample]:
    """Deterministic sample of HotpotQA.

    `datasets.shuffle(seed=...)` then `select(range(n))` rather than reservoir
    sampling: it is reproducible and does not depend on iteration order.
    """
    s = get_settings()
    n = n if n is not None else s.eval_sample_size
    seed = seed if seed is not None else s.random_seed

    ds = load_dataset("hotpotqa/hotpot_qa", s.hotpot_config, split=s.hotpot_split)
    ds = ds.shuffle(seed=seed).select(range(n))

    out: list[QAExample] = []
    for row in ds:
        sf = row["supporting_facts"]
        pairs = tuple(zip(sf["title"], sf["sent_id"]))
        # dict.fromkeys preserves order while de-duplicating: a question's two
        # gold paragraphs often contribute several supporting sentences each.
        titles = tuple(dict.fromkeys(sf["title"]))
        out.append(
            QAExample(
                qid=row["id"],
                question=row["question"],
                answer=row["answer"],
                qtype=row["type"],
                level=row["level"],
                gold_titles=titles,
                gold_sent_ids=pairs,
            )
        )
    return out


def build_corpus(examples: list[QAExample]) -> Corpus:
    """Every paragraph from every sampled question, de-duplicated by title.

    Questions share distractor paragraphs, so the corpus is far smaller than
    `10 * len(examples)`. Where the same title appears with different text,
    the first is kept and the conflict is recorded rather than silently
    overwritten -- a silently changing corpus would make runs incomparable.
    """
    s = get_settings()
    ds = load_dataset("hotpotqa/hotpot_qa", s.hotpot_config, split=s.hotpot_split)
    wanted = {e.qid for e in examples}
    corpus = Corpus()

    for row in ds:
        if row["id"] not in wanted:
            continue
        ctx = row["context"]
        for title, sentences in zip(ctx["title"], ctx["sentences"]):
            chunk = paragraph_to_chunk(title, sentences)
            existing = corpus.chunks.get(chunk.chunk_id)
            if existing is None:
                corpus.chunks[chunk.chunk_id] = chunk
            elif existing.text != chunk.text:
                corpus.title_conflicts.append(normalize_title(title))
    return corpus


def missing_gold_titles(examples: list[QAExample], corpus: Corpus) -> list[str]:
    """Gold paragraphs absent from the corpus.

    Must be empty. Any missing gold title caps supporting-fact recall below
    1.0 for reasons that have nothing to do with retrieval quality, which
    would quietly invalidate every comparison built on top of it.
    """
    missing: list[str] = []
    for ex in examples:
        for title in ex.gold_titles:
            if corpus.by_title(title) is None:
                missing.append(title)
    return missing
