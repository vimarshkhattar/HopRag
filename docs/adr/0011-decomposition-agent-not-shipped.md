# ADR-0011: The LangGraph decomposition agent is built, measured, and not shipped

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

Phase 7 built the multi-hop decomposition agent the guide describes: split the
question, answer the first part, use that answer to steer the next retrieval.
ADR-0001 justified LangGraph on exactly this basis — it is the only part of
the project with a genuine cycle, because hop 2's query does not exist until
hop 1 resolves it.

    decompose -> retrieve -> answer_hop -> decide --(continue)--> decompose
                                              +----(finish)-----> finalize

Three independent stops: `max_hops`, a no-progress guard (the decomposer
re-emits the previous sub-question instead of signalling DONE), and
LangGraph's `recursion_limit` as a backstop. Phase 2's unbounded generation
made the case for defence in depth: an agent loop that never returns does not
error, it hangs.

## Results (150 questions)

| split | metric | one-shot | agent | delta |
| --- | --- | --- | --- | --- |
| all | EM | 0.4600 | 0.4733 | +0.013 |
| all | F1 | 0.5719 | 0.5870 | +0.015 |
| all | SF recall | 0.9000 | 0.9233 | +0.023 |
| **bridge** | **EM** | **0.4463** | **0.4380** | **−0.008** |
| **bridge** | **F1** | **0.5755** | **0.5672** | **−0.008** |
| comparison | EM | 0.5172 | 0.6207 | +0.104 |

Per question: bridge **net −1**, comparison **net +3**. Cost: 5.88 LLM calls
and 44s median against 1 call and ~2.5s — **18x**.

## Decision

**One-shot hybrid retrieval ships.** The agent stays in the repository with
its evaluation harness and tests.

The overall EM is marginally higher for the agent, but:

1. **It is worse on bridge questions — the ones it was built for.** The entire
   gain comes from comparison questions, which were never the target and which
   vector retrieval already handled well.
2. **+2 net questions at n = 150 is noise**, not a result.
3. **18x cost** for that.

## Why it degrades on bridge questions

Decomposition trades retrieval *breadth* for *precision*, and compounds its own
errors. On the 15 bridge questions the agent lost, supporting-fact recall also
fell (0.933 → 0.867): a wrong sub-question sends retrieval somewhere the answer
is not, and nothing downstream can recover.

- gold `138,535` → asked "What is the estimated population of Adelaide?" (wrong
  city) → `unknown`
- gold `Oldham County` → asked about "Lake Louisvilla neighborhood" → `unknown`

One-shot retrieval has no equivalent failure mode: it retrieves broadly and
lets the reranker and generator choose.

Split by hop count, the picture is consistent:

| hops | n | one-shot EM | agent EM |
| --- | --- | --- | --- |
| 1 | 27 | 0.407 | 0.407 |
| 2 | 60 | **0.467** | 0.417 |
| 3 | 34 | 0.441 | **0.500** |

Decomposition helps only when the question genuinely needs three hops. At two
hops — HotpotQA's design — it adds error without adding reach.

## Rejected alternative: route by question type

Sending comparison questions to the agent and bridge questions to one-shot
would score best. It was rejected because the routing rule would be chosen on
the same 150 questions it is evaluated on, with no held-out validation — the
identical mistake that produced the Phase 2 model bake-off failure and the
Phase 6 reranker shortcut. Twice is enough.

## Consequences

- Default path is unchanged: vector → graph → rerank → triples, ~2.5s.
- `make agent-eval` reproduces the comparison; `src/hoprag/agent.py` and its
  6 tests remain maintained.
- **The LangGraph work is not wasted.** A measured decision not to ship is a
  result. The failure mode it exposed — decomposition compounding retrieval
  errors — is a property of agentic RAG worth knowing, and it is the second
  negative result in this project after relation edges (ADR-0008).
