"""Plain vector RAG -- the Phase 1 baseline.

This is the system every later phase is measured against, so it is kept
deliberately simple: embed the question, take top-k by cosine, answer from
those chunks only.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from langchain_ollama import ChatOllama

from .config import get_settings
from .embed import encode_one
from .index import vector_search

# Short span or yes/no, nothing else. HotpotQA golds are spans, so a model that
# answers "The director was born in Paris, France" scores EM 0 against "Paris".
# Constraining output is not cosmetic -- it is the difference between measuring
# retrieval quality and measuring the model's willingness to pad.
PROMPT = """Answer the question using ONLY the context below.

Rules:
- Reply with the shortest possible answer span copied from the context.
- For yes/no questions reply exactly "yes" or "no".
- If the context does not contain the answer, reply exactly "unknown".
- No explanation, no punctuation, no full sentences.

Context:
{context}

Question: {question}
Answer:"""

# Same contract as PROMPT, with graph triples added. Triples come FIRST so a
# model that truncates its attention still sees them, and they are labelled as
# extracted facts rather than source text -- ~1/3 of them are wrong
# (ADR-0006), and the chunks remain the authority.
PROMPT_WITH_TRIPLES = """Answer the question using ONLY the context below.

Known facts extracted from the context (may be incomplete or imperfect):
{triples}

Rules:
- Reply with the shortest possible answer span copied from the context.
- For yes/no questions reply exactly "yes" or "no".
- If the context does not contain the answer, reply exactly "unknown".
- No explanation, no punctuation, no full sentences.

Context:
{context}

Question: {question}
Answer:"""

_THINK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)


@dataclass
class RagResult:
    question: str
    answer: str
    chunks: list[dict]
    retrieval_s: float
    generation_s: float
    linked_entities: list[str] = field(default_factory=list)
    n_triples: int = 0
    n_graph: int = 0

    @property
    def retrieved_titles(self) -> list[str]:
        return [c["title"] for c in self.chunks]

    @property
    def total_s(self) -> float:
        return self.retrieval_s + self.generation_s


def get_chat_model() -> ChatOllama:
    s = get_settings()
    return ChatOllama(
        model=s.ollama_model,
        base_url=s.ollama_base_url,
        temperature=0.0,          # eval numbers must be reproducible
        seed=s.random_seed,
        reasoning=s.ollama_reasoning,
        num_predict=s.ollama_num_predict,
    )


def clean_answer(raw: str) -> str:
    """Belt and braces against reasoning traces.

    `reasoning=False` already suppresses them, but a model or client upgrade
    could reintroduce them, and the failure mode is a silently collapsing EM
    rather than an error. Stripping here means that regression shows up in the
    test suite instead of in the results table.
    """
    text = _THINK.sub("", raw).strip()
    text = text.split("\n")[0].strip()
    return text.strip().strip('"').strip()


def format_context(chunks: list[dict]) -> str:
    return "\n\n".join(f"[{c['title']}] {c['text']}" for c in chunks)


def answer_hybrid(question: str, mode: str = "rel1", k: int | None = None,
                  with_triples: bool = False) -> "RagResult":
    """Phase 5 answering: hybrid retrieval, optionally with graph triples.

    `mode` and `with_triples` are independent switches so the ablation can
    attribute any gain to the right component. ADR-0008 found relation edges
    add only 1.7% retrieval reach, so triples have to earn their place on
    end-to-end numbers here or be dropped.
    """
    from .hybrid import retrieve

    res = retrieve(question, mode=mode, k=k, with_triples=with_triples)
    t1 = time.perf_counter()
    if with_triples and res.triples:
        prompt = PROMPT_WITH_TRIPLES.format(
            triples="\n".join(f"- {x}" for x in res.triples),
            context=format_context(res.chunks), question=question)
    else:
        prompt = PROMPT.format(context=format_context(res.chunks), question=question)
    reply = get_chat_model().invoke(prompt)

    out = RagResult(question=question, answer=clean_answer(reply.content),
                    chunks=res.chunks, retrieval_s=res.retrieval_s,
                    generation_s=time.perf_counter() - t1)
    out.linked_entities = res.linked_entities
    out.n_triples = len(res.triples)
    out.n_graph = res.n_graph
    return out


def answer(question: str, k: int | None = None) -> RagResult:
    t0 = time.perf_counter()
    hits = vector_search(encode_one(question), k=k)
    t1 = time.perf_counter()

    reply = get_chat_model().invoke(
        PROMPT.format(context=format_context(hits), question=question)
    )
    t2 = time.perf_counter()

    return RagResult(
        question=question,
        answer=clean_answer(reply.content),
        chunks=hits,
        retrieval_s=t1 - t0,
        generation_s=t2 - t1,
    )
