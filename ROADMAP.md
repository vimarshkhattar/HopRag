# HopRAG — Phase Roadmap

GraphRAG for multi-hop question answering. Built from `RAG_Build_Guides.pdf` Project 3,
extended with a trained PyTorch reranker and a LangGraph multi-hop agent.

**Working agreement:** one phase at a time, explicit approval before each. See `CLAUDE.md`.

## Locked decisions

| # | Decision | ADR |
| --- | --- | --- |
| 1 | LangChain = extraction only. LangGraph = query orchestration only. PyTorch = training only. | [0001](docs/adr/0001-orchestration-langchain-langgraph.md) |
| 2 | Neo4j built-in vector index. No Qdrant. | [0002](docs/adr/0002-single-store-neo4j.md) |
| 3 | Python pinned to 3.14, venv built by absolute path. | [0003](docs/adr/0003-python-pin.md) |
| 4 | Project lives outside iCloud-synced folders. | [0004](docs/adr/0004-project-location.md) |
| 5 | Over-fetch 50 from HNSW, truncate to top-k. | [0005](docs/adr/0005-ann-overfetch.md) |
| 6 | Extraction schema shaped by measurement; qwen3:4b extracts, qwen3:8b judges. | [0006](docs/adr/0006-extraction-schema-and-model.md) |
| 7 | Type-aware entity resolution; generic entities flagged not deleted. | [0007](docs/adr/0007-entity-resolution.md) |
| 8 | Graph shape; REL type as property; 1-hop default. | [0008](docs/adr/0008-graph-shape-and-the-value-of-relations.md) |
| 9 | Hybrid retrieval = vector + rerank + 1-hop + triples (arm E). | [0009](docs/adr/0009-hybrid-retrieval-ablation.md) |
| 10 | Fine-tuned reranker shipped; corpus-wide negatives required. | [0010](docs/adr/0010-reranker-finetuning.md) |
| 11 | Decomposition agent built, measured, NOT shipped (18x cost, worse on bridge). | [0011](docs/adr/0011-decomposition-agent-not-shipped.md) |
| 12 | Local Ollama only, zero paid API spend. Carried over from VaultRAG. | (no ADR — never revisited) |
| 13 | Checkpoint shipped; v1.0 tagged after Phase 8. | — |

Decision 12 carries a new risk under this scope: see ADR-0001 Consequences. Extraction quality
gates the whole graph, and small local models adhere to JSON schemas less reliably than frontier
APIs. Phase 2 measures this before we commit to it.

## Phases

### Phase 0 — Scaffolding
Repo layout, `docker-compose.yml` (Neo4j + Ollama bridge), pinned `requirements.txt`, `Makefile`,
config module, pytest harness, CI skeleton.
**Tests:** `make up` brings Neo4j healthy; a smoke test writes and reads one node; a smoke test
reaches Ollama at `host.docker.internal:11434` and gets a completion.
**Measure:** nothing yet.
**Est:** 4–6 hrs

### Phase 1 — Data and the vector-only baseline
Load a 100–200 question sample of HotpotQA, build the corpus from its paragraphs, chunk, embed,
store in Neo4j's vector index, retrieve top-k, generate with citations. Build the eval script.
**Tests:** eval script runs end to end and writes a CSV; chunk-count and embedding-dimension
assertions; citation `chunk_id`s all resolve to real chunks.
**Measure:** exact match, F1, supporting-fact recall — **split by multi-hop vs single-hop**.
This is the before-number for every later claim.
**Est:** 12–16 hrs

### Phase 2 — Entity and relation extraction (LangChain)
Fixed Pydantic schema, small closed set of entity and relation types. `with_structured_output`
with a schema-validation retry loop and a raw-JSON-mode fallback.
**Tests:** schema-validity rate on a 30-chunk hand-checked sample; every relation's `chunk_id`
evidence resolves; no entity type outside the enum.
**Measure:** schema-validity rate, extraction wall-clock per chunk, entities/relations per chunk.
**Gate:** if validity rate is poor, we stop and revisit decision 3 before building on bad data.
**Est:** 14–18 hrs

### Phase 3 — Entity resolution
Name normalization, then merge same-type entities with near-identical names using string rules
plus embedding similarity. The guide calls this the most underrated step, and it is: a graph full
of duplicates cannot connect anything.
**Tests:** a hand-labeled set of ~50 should-merge and ~50 must-not-merge pairs; assert precision
and recall against it.
**Measure:** entity count before/after, graph connectivity (component count, mean degree),
merge precision/recall.
**Est:** 10–14 hrs

### Phase 4 — Load the graph
`(:Entity)-[:REL {type}]->(:Entity)` and `(:Chunk)-[:MENTIONS]->(:Entity)`, chunk embeddings in
the vector index, `chunk_id` preserved everywhere so every answer can cite source text.
**Tests:** no orphan chunks; no entity without a `MENTIONS` edge; the Cypher expansion query
returns results for a known bridge question.
**Measure:** node/edge counts, index build time, one-time indexing cost.
**Est:** 8–10 hrs

### Phase 5 — Hybrid retrieval
Vector search, plus question-entity linking and 1–2 hop graph expansion, merged and reranked with
an **off-the-shelf** cross-encoder. Feed the LLM top chunks plus the relevant relation triples.
**Tests:** retrieval regression suite on fixed questions; assert hybrid supporting-fact recall
beats Phase 1 on multi-hop without regressing single-hop.
**Measure:** EM, F1, supporting-fact recall vs. Phase 1, split by hop count. Retrieval latency.
**Est:** 12–16 hrs

> ### ⛳ Hard checkpoint — ship v0.1
> README with architecture diagram, results table, limitations section, one-command setup.
> Tag v0.1. **Do not continue to Phase 6 before this exists.** At this point you already have a
> defensible resume line; Phases 6–8 make it stronger, not valid.
> **Est:** 8–10 hrs

### Phase 6 — Fine-tune the reranker (PyTorch)
Build `(question, chunk, is_supporting)` triples from HotpotQA supporting-fact labels. Explicit
`Dataset`/`DataLoader`, fine-tune `cross-encoder/ms-marco-MiniLM-L-6-v2` on MPS, ranking loss,
early stopping on a held-out split.
**Tests:** no question overlap between train and eval splits (leakage check — assert this, do not
assume it); deterministic seed; a training-loop smoke test on 50 examples.
**Measure:** supporting-fact recall@k and nDCG, off-the-shelf vs. fine-tuned. End-to-end EM/F1
delta. Training wall-clock.
**If it fails to beat off-the-shelf, report that and keep the off-the-shelf model.**
**Est:** 16–22 hrs

### Phase 7 — Multi-hop decomposition agent (LangGraph)
State graph: `original_question`, `sub_questions`, `facts_so_far`, `hop_count`. Conditional edge
after each hop — answer now, or decompose and retrieve again using the previous answer. Hard hop
cap.
**Tests:** hop cap is enforced under an adversarial unanswerable question; state transitions
asserted on a fixed bridge question; agent never exceeds a token/latency budget.
**Measure:** EM/F1 vs. the one-shot Phase 5 approach, mean hops per question, latency and
estimated cost per question. **Keep whichever scores better** — the guide's instruction, and the
honest one.
**Est:** 16–20 hrs

### Phase 8 — Honest evaluation and final README
Full comparison table across all configurations, multi-hop and single-hop separately, one-time
indexing cost, limitations. Demo GIF. Tag v1.0.
**Est:** 10–14 hrs

## Total: ~100–135 hrs

The guide estimates 6–8 hrs for Project 3. That assumes paid APIs, no fine-tuning loop, no
agentic decomposition, and no requirement that you can defend each decision. Phases 6 and 7 are
entirely additional to the guide, and local inference makes Phase 2 much slower than the
guide's estimate assumes.

## Resume line — MEASURED 2026-12-28

> Built a GraphRAG multi-hop QA system (LangChain, LangGraph, Neo4j, PyTorch) over HotpotQA;
> fine-tuned a cross-encoder reranker on supporting-fact labels and ablated 7 configurations,
> raising exact match from 0.300 to 0.460 and bridge-question F1 from 0.359 to 0.575 on a
> 150-question eval set — and showing the gain came from reranking and LLM-supplied relation
> triples rather than graph traversal.

Shorter variant:

> GraphRAG multi-hop QA over HotpotQA (Neo4j, LangChain, PyTorch): exact match 0.300 → 0.460,
> bridge F1 0.359 → 0.575; ablation showed graph traversal contributed 0 of the gain, and an
> agentic decomposition loop cost 18x without beating one-shot retrieval.

The original line claimed "knowledge-graph traversal" as the mechanism. The ablation disproved
that, so the claim changed. Every figure traces to a committed CSV in `results/`.
