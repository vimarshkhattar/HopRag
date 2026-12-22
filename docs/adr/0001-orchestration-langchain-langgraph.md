# ADR-0001: LangChain for extraction, LangGraph for multi-hop orchestration

- **Status:** Accepted
- **Date:** 2026-12-19
- **Supersedes:** VaultRAG ADR-0003, "Reject LangChain and LangGraph" (2026-11-27, never committed — no code was written under it)

## Context

The previous project (VaultRAG) was Project 2 from `RAG_Build_Guides.pdf`: permission-aware
multi-tenant RAG. Under that scope, ADR-0003 rejected LangChain and LangGraph. That reasoning
was correct **for that project**:

- The ACL pre-filter inside the vector search was the entire differentiator.
- LangChain's `Retriever` abstraction sits exactly on top of that filter, so adopting it meant
  subclassing back to the hand-written code anyway.
- Retrieval was a single filtered lookup. There was nothing cyclic to orchestrate, so LangGraph
  would have been a three-node state machine with no edges worth drawing.

The project scope has changed to Project 3: GraphRAG for multi-hop questions. The calculus
flips, because the shape of the retrieval problem is different.

## Decision

Adopt all three libraries, each confined to the layer where it earns its place:

| Library | Role | Confined to |
| --- | --- | --- |
| **LangChain** | Constrained entity/relation extraction (`with_structured_output` + Pydantic), Neo4j graph and vector-index plumbing | Ingestion and extraction only |
| **LangGraph** | Cyclic multi-hop retrieval: decompose, retrieve, answer sub-question, feed the answer into the next hop's retrieval, decide whether to loop or finalize | Query-time orchestration only |
| **PyTorch** | Fine-tune a cross-encoder reranker on HotpotQA supporting-fact labels; entity-resolution similarity scoring | Model training and reranking only |

**LangChain does not own query-time retrieval orchestration.** That is LangGraph's layer. Mixing
the two there is how these codebases become unreadable.

## Why LangGraph is justified here but was not in VaultRAG

Bridge questions ("Where was the director of film X born?") cannot be answered by a pipeline.
Hop 2's retrieval query *depends on hop 1's answer* — you must resolve "the director of film X"
to a name before you can retrieve that person's birthplace. That is a genuine cycle with
accumulating state and a termination condition:

- **State:** `original_question`, `sub_questions`, `facts_so_far`, `hop_count`
- **Conditional edge:** after each hop — enough supporting facts to answer, or decompose again?
- **Loop bound:** hard cap on `hop_count` to prevent runaway cost on local inference

This is the use case LangGraph exists for, not a wrapper around a linear flow.

## Why PyTorch is justified (trained, not called)

Loading `sentence-transformers` is calling a model, not using PyTorch, and an interviewer will
say so. The real use is a training loop:

HotpotQA ships ground-truth **supporting facts**, which hands over labeled ranking data for
free. We build `(question, chunk, is_supporting)` triples straight from the dataset and
fine-tune `cross-encoder/ms-marco-MiniLM-L-6-v2` (~22M params, fits on MPS within 18 GB) with an
explicit `Dataset`/`DataLoader`, a ranking loss, and early stopping on a held-out split. The
deliverable is a **measured** supporting-fact recall@k delta, off-the-shelf vs. fine-tuned.

## Consequences

- **Accepted:** LangChain's structured-output support varies by backend, and reliability on
  small local models is materially worse than on frontier APIs. Extraction quality gates the
  entire graph, so Phase 2 must measure schema-validity rate and carry a validation-retry loop
  with a raw-JSON-mode fallback. This is the single largest technical risk in the project.
- **Accepted:** three libraries means three sets of version-pinning and breaking-change risk.
  Pin exact versions in `requirements.txt`; do not float.
- **Rejected alternative — hand-roll everything again.** Would have produced a cleaner codebase,
  but the stated goal of this project is demonstrable LangChain/LangGraph/PyTorch experience.
  Hand-rolling a multi-hop state machine also reimplements LangGraph badly.
- **Rejected alternative — LangChain only, no LangGraph.** LangChain's own multi-hop chains
  hide the loop, which is the exact part worth being able to explain in an interview.
- **Rejected alternative — PyTorch for embedding fine-tuning instead of reranking.** Weaker
  payoff: embedding fine-tuning needs far more data to beat a strong off-the-shelf model,
  whereas a cross-encoder fine-tuned on supporting-fact labels is a short, high-signal win.
