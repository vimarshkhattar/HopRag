# HopRAG — GraphRAG for multi-hop question answering

A retrieval-augmented QA system over HotpotQA that combines vector search, a knowledge
graph, cross-encoder reranking and LLM-extracted relation triples. Runs entirely on local
models — **zero paid API spend**.

The interesting result is not that it works. It is **which part made it work**, which turned
out not to be the part the design assumed.

---

## Results

150 HotpotQA validation questions (seed 42), top-k = 5, `qwen3:8b` for answering,
`all-MiniLM-L6-v2` embeddings, 1,491-chunk corpus. Every figure traces to a committed CSV
in [`results/`](results/).

| configuration | EM | F1 | supporting-fact recall | bridge EM | bridge F1 |
| --- | --- | --- | --- | --- | --- |
| A — vector only *(baseline)* | 0.300 | 0.378 | 0.740 | 0.265 | 0.359 |
| B — + cross-encoder rerank | 0.360 | 0.458 | 0.823 | 0.339 | 0.453 |
| C — + entity co-mention | 0.380 | 0.479 | 0.833 | 0.355 | 0.469 |
| D — + relation edges (1 hop) | 0.380 | 0.484 | 0.843 | 0.355 | 0.476 |
| **E — + relation triples** ← shipped | **0.427** | **0.515** | **0.843** | **0.413** | **0.518** |

**Exact match 0.300 → 0.427 (+42% relative). Bridge-question F1 0.359 → 0.518 (+44%).**

### Where the gain actually came from

Each arm isolates one component, so improvements can be attributed rather than assumed:

| step | questions gained | lost | net | component |
| --- | --- | --- | --- | --- |
| A→B | 16 | 7 | **+9** | cross-encoder reranker |
| B→C | 6 | 3 | **+3** | entity co-mention |
| C→D | 0 | 0 | **0** | **relation edges** |
| D→E | 14 | 7 | **+7** | **relation triples in the prompt** |

Three things this says:

1. **The largest single win is an off-the-shelf reranker, not the graph.**
2. **Graph traversal contributed nothing.** Relation edges changed zero answers. An earlier
   measurement had already shown they add only 1.7% retrieval reach over "two chunks mention
   the same entity."
3. **Relation triples contributed +7 with byte-identical retrieval on 150/150 questions** —
   so that gain is entirely generation-side. The triples mostly fix span selection:
   `Bill Dudman` → `Dudman`, `child actress` → `child actor`, `unknown` → `drifting`.

The knowledge graph earns its place as **structured context for the generator**, not as a
retrieval index. That is a different claim from the one GraphRAG usually makes.

---

## Architecture

```mermaid
flowchart LR
    Q[Question] --> V[Vector search<br/>top-20, HNSW over-fetch 50]
    Q --> L[Entity linking<br/>n-gram match, 0.0ms]
    L --> G[Graph expansion<br/>1 hop, generics excluded]
    V --> M[Merge candidates]
    G --> M
    M --> R[Cross-encoder rerank<br/>ms-marco-MiniLM-L-6-v2]
    R --> T[Top 5 chunks]
    T --> P[Prompt: chunks + relation triples]
    P --> A[qwen3:8b → answer + citations]

    subgraph Neo4j
        C[":Chunk<br/>1,491 · embeddings"]
        E[":Entity<br/>10,907 · 18 generic"]
        C -- MENTIONS --> E
        E -- "REL {type}" --> E
    end
    V -.-> C
    G -.-> E
```

**Offline pipeline:** chunk → extract entities & relations (LangChain structured output) →
resolve aliases → load graph.

| stage | output | cost |
| --- | --- | --- |
| Chunking + embedding | 1,491 paragraph chunks | ~5s |
| Extraction (`qwen3:8b`, 4 workers) | 15,282 entities · 8,524 relations | **~4.0h** |
| Entity resolution | 10,907 canonical entities | ~30s |
| Graph load | 15,222 MENTIONS · 8,501 REL | 7.9s |

**One-time indexing cost is ~4 hours of local GPU time**, almost all of it extraction. Worth
stating plainly: that is the price of the triples that bought +7 questions.

---

## Stack

| layer | choice | why |
| --- | --- | --- |
| Graph + vectors | Neo4j 5.26 (built-in vector index) | one store removes dual-write consistency |
| Extraction | LangChain `with_structured_output` + Pydantic | closed enums stop invented types |
| Reranking | `cross-encoder/ms-marco-MiniLM-L-6-v2` | biggest single accuracy win |
| LLM | Ollama `qwen3:8b`, local | zero paid spend |
| API / tests | FastAPI · pytest (115 tests) | |

Design decisions are recorded as ADRs in [`docs/adr/`](docs/adr/) — including the ones that
were **wrong and later reversed**.

---

## Quick start

Requires Docker, [Ollama](https://ollama.com), and Python 3.14.

```bash
git clone https://github.com/vimarshkhattar/hoprag && cd hoprag
/Library/Frameworks/Python.framework/Versions/3.14/bin/python3 -m venv .venv
make install
ollama pull qwen3:8b
make ollama       # starts Ollama with flash attention + 4 parallel slots
make up           # starts Neo4j, waits until it accepts queries
make ingest       # build corpus + embeddings      (~10s)
make extract      # entity/relation extraction     (~4h, resumable)
make test         # 115 tests
```

Then reproduce the results table:

```bash
./.venv/bin/python scripts/resolve_entities.py --write
./.venv/bin/python scripts/load_graph.py --rebuild
./.venv/bin/python scripts/run_ablation.py --n 150 --arms A,B,C,D,E
```

---

## Limitations

Stated plainly, because most of these shape how far the numbers can be trusted.

- **Relation precision is ~64.7%, and it is an estimate.** Judged by an LLM
  (`qwen3:8b`), never verified by a human. Roughly one edge in three is wrong. Triples still
  net +7 questions, but they also *cost* 7 — some actively mislead.
- **The LLM judge grades output from the same model family that produced it.** Both
  alternatives failed on test (`qwen3:4b` ignores `reasoning=False` and narrates;
  `llama3.2:3b` answers UNCLEAR 82% of the time). The bias is bounded rather than assumed
  away: on the 28 relations `llama3.2:3b` would commit to, it agreed with the judge 27 times.
- **Entity resolution has a ~11% false-merge rate** on multi-member clusters, all family-name
  collisions — the Maysles brothers, Schmeichel father and son. Separating relatives who share
  a surname and a given name needs evidence this pipeline does not have.
- **n = 150.** A 4.7-point EM difference is 7 questions. Directions are consistent across EM,
  F1 and per-question tallies, but these are not tight confidence intervals.
- **Per-arm latency in the ablation is not comparable.** Arms B/C/D retrieved identical chunks
  on most questions, so identical prompts hit Ollama's KV cache and later arms ran
  artificially fast. A fair latency comparison needs separate cold runs.
- **16 of 1,491 chunks (1.1%) never extracted**, even after two retry passes at a raised
  output cap.
- **Comparison questions barely benefit from the graph** (17% bridgeable vs 85% for bridge
  questions) — correctly so: they name both entities up front, so their gold paragraphs share
  nothing by design.
- **Local-only inference** means every quality figure is bounded by an 8B model. Frontier APIs
  would likely extract cleaner relations.

---

## Things that went wrong, and what they taught

Kept because the debugging is the engineering.

| problem | cause | lesson |
| --- | --- | --- |
| Package unimportable after passing the day before | Python 3.14's `site.py` silently skips `.pth` files flagged `UF_HIDDEN`; iCloud sets that flag | never keep a venv in a cloud-synced folder ([ADR-0004](docs/adr/0004-project-location.md)) |
| Retrieval missing gold paragraphs | HNSW is approximate; querying it for exactly top-k explores too little of the graph | over-fetch and truncate ([ADR-0005](docs/adr/0005-ann-overfetch.md)) |
| Chose a model that scored 100% validity but extracted nothing from 41% of the corpus | the bake-off sampled only gold chunks, and counted an empty extraction as valid | **precision over a subset the model selected for itself is meaningless** ([ADR-0006](docs/adr/0006-extraction-schema-and-model.md)) |
| One chunk ran 38 minutes while neighbours took 29s | `num_predict` unset — unbounded generation | bound every batch LLM call |
| 57 chunks failed identically on every retry | the bound was then too tight; JSON truncated mid-object | a retry policy only helps against *transient* failures |
| Entity resolution merged `ipswich` with `ipswich town` | `token_set_ratio` scores every subset 100 | type-aware rules, not a similarity threshold ([ADR-0007](docs/adr/0007-entity-resolution.md)) |

---

## Repository

```
src/hoprag/      config · db · schema · chunking · embed · index · resolution
                 extraction · constraints · judge · graph · hybrid · rag · metrics
scripts/         ingest_baseline · extract_all · resolve_entities · load_graph
                 bakeoff · judge_sample · run_eval · run_ablation
docs/adr/        9 architecture decision records
results/         eval CSVs + run metadata (every number above traces here)
tests/           115 tests
```
