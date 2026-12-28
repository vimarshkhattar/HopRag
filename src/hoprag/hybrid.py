"""Hybrid retrieval: vector search + graph expansion + cross-encoder rerank.

The guide's step 5. Built so every component can be switched off, because
ADR-0008 measured that relation edges add only 1.7% reach over plain entity
co-mention -- so each part has to prove itself on end-to-end numbers rather
than be assumed to help.

Retrieval modes:
  vector  - vector search only (the Phase 1 baseline)
  shared  - vector + chunks sharing a linked entity (0 graph hops)
  rel1    - vector + chunks reached by one REL hop
  rel2    - vector + two REL hops (expected to be worse; measured, not assumed)
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from functools import lru_cache

from sentence_transformers import CrossEncoder

from .config import get_settings
from .db import run
from .embed import encode_one
from .index import vector_search
from .resolution import normalize_name

MODES = ("vector", "shared", "rel1", "rel2")


@lru_cache
def get_reranker() -> CrossEncoder:
    s = get_settings()
    return CrossEncoder(s.reranker_model, device=s.embedding_device)


@lru_cache
def _entity_index() -> dict[int, frozenset[str]]:
    """Canonical entity names grouped by token count, for n-gram lookup.

    Linking by n-gram match rather than by running the extraction LLM over the
    question: measured at 0.0ms against ~3s per question, and it finds at
    least one entity in 85% of bridge questions. An LLM pass would cost more
    than the retrieval it feeds.
    """
    rows = run("MATCH (e:Entity) WHERE coalesce(e.generic, false) = false "
               "RETURN e.canonical AS c")
    by_len: dict[int, set[str]] = {}
    for r in rows:
        by_len.setdefault(len(r["c"].split()), set()).add(r["c"])
    return {k: frozenset(v) for k, v in by_len.items()}


def link_entities(question: str, min_tokens: int = 2, max_tokens: int = 6) -> list[str]:
    """Longest-first n-gram match of the question against entity names.

    Generic entities are excluded at index time: linking "american" would drag
    in 45 unrelated chunks.
    """
    index = _entity_index()
    toks = normalize_name(question).split()
    found: list[str] = []
    for n in range(min(max_tokens, max(index) if index else 0), min_tokens - 1, -1):
        bucket = index.get(n)
        if not bucket:
            continue
        for i in range(len(toks) - n + 1):
            gram = " ".join(toks[i:i + n])
            if gram in bucket:
                found.append(gram)
    return sorted(set(found), key=len, reverse=True)


SHARED_CY = """
MATCH (e:Entity) WHERE e.canonical IN $names
MATCH (c:Chunk)-[:MENTIONS]->(e)
RETURN c.chunk_id AS chunk_id, c.title AS title, c.text AS text, count(*) AS paths
ORDER BY paths DESC LIMIT $limit"""

REL_CY = """
MATCH (e:Entity) WHERE e.canonical IN $names
MATCH (e)-[:REL*1..%d]-(n:Entity)
WHERE coalesce(n.generic, false) = false
MATCH (c:Chunk)-[:MENTIONS]->(n)
RETURN c.chunk_id AS chunk_id, c.title AS title, c.text AS text, count(*) AS paths
ORDER BY paths DESC LIMIT $limit"""


def graph_candidates(names: list[str], mode: str, limit: int = 20) -> list[dict]:
    if not names or mode == "vector":
        return []
    if mode == "shared":
        return run(SHARED_CY, names=names, limit=limit)
    hops = 1 if mode == "rel1" else 2
    out = run(SHARED_CY, names=names, limit=limit)
    seen = {h["chunk_id"] for h in out}
    for h in run(REL_CY % hops, names=names, limit=limit):
        if h["chunk_id"] not in seen:
            out.append(h)
    return out


def relevant_triples(chunk_ids: list[str], limit: int = 15) -> list[str]:
    """Relation triples drawn from the retrieved chunks themselves.

    The guide's step 5(e). Restricted to edges extracted from the chunks the
    LLM is being shown, so a triple is always supported by text in context
    rather than asserted from elsewhere in the graph.
    """
    rows = run("""
        MATCH (a:Entity)-[r:REL]->(b:Entity)
        WHERE r.chunk_id IN $cids
        RETURN DISTINCT a.canonical AS s, r.type AS t, b.canonical AS o
        LIMIT $limit""", cids=chunk_ids, limit=limit)
    return [f"{r['s']} --{r['t']}--> {r['o']}" for r in rows]


@dataclass
class HybridResult:
    chunks: list[dict]
    linked_entities: list[str]
    triples: list[str] = field(default_factory=list)
    n_vector: int = 0
    n_graph: int = 0
    retrieval_s: float = 0.0

    @property
    def titles(self) -> list[str]:
        return [c["title"] for c in self.chunks]


def retrieve(question: str, mode: str = "rel1", k: int | None = None,
             vector_k: int = 20, graph_k: int = 20,
             with_triples: bool = False) -> HybridResult:
    s = get_settings()
    k = k if k is not None else s.top_k
    t0 = time.perf_counter()

    vec = vector_search(encode_one(question), k=vector_k)
    names = link_entities(question) if mode != "vector" else []
    graph = graph_candidates(names, mode, limit=graph_k)

    pool: dict[str, dict] = {c["chunk_id"]: c for c in vec}
    n_new = 0
    for c in graph:
        if c["chunk_id"] not in pool:
            pool[c["chunk_id"]] = c
            n_new += 1

    candidates = list(pool.values())
    if len(candidates) > k:
        scores = get_reranker().predict([(question, c["text"]) for c in candidates])
        for c, sc in zip(candidates, scores):
            c["rerank_score"] = float(sc)
        candidates.sort(key=lambda c: -c["rerank_score"])
    top = candidates[:k]

    return HybridResult(
        chunks=top,
        linked_entities=names,
        triples=relevant_triples([c["chunk_id"] for c in top]) if with_triples else [],
        n_vector=len(vec), n_graph=n_new,
        retrieval_s=time.perf_counter() - t0,
    )
