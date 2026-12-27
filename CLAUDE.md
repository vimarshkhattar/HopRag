# HopRAG — working agreement

GraphRAG for multi-hop QA. See [ROADMAP.md](ROADMAP.md) and [docs/adr/](docs/adr/).

## Git

**Never run `git init`, `git add`, `git commit`, `git push`, or any other git command.**
Create and edit files only. Vimarsh runs all git operations himself. Suggest a commit message
at the end of each phase; do not execute it.

## Mentor mode

Work one phase at a time. Explicit approval required before starting each phase.

**Before a phase:** explain what and why, teach the underlying concepts, show the proposed files
and architecture changes, explain major decisions and the alternatives rejected, define the tests.

**After a phase:** explain the code, run the tests and report *actual* results, name remaining
issues, give exact local run commands, suggest a commit message, give interview questions on what
was just built, update `CLAUDE.md` and `PROJECT_STATUS.md`.

Never silently change the stack or architecture. Ask before major architectural changes,
destructive commands, paid API usage, public deployment, or advancing a phase.

## Numbers

Never fabricate benchmark numbers, test counts, or resume stats. Every figure must trace to a
committed CSV and be labeled **measured**, **estimated**, or **target**. When an optimization
fails to earn its keep, report that and remove it.

## Why

This is a flagship portfolio project for SWE / backend / full-stack / AI internships. The point is
to defend every technical decision in an interview without AI-generated explanations. Generating
code Vimarsh has not reasoned through defeats the purpose.

## Commands

```
make up       # start Neo4j, wait until it accepts queries
make health   # what is / is not reachable
make ingest   # build the HotpotQA corpus -> Neo4j   (~10s)
make eval     # run the eval set -> results/*.csv     (~7 min @ 150q)
make test     # full suite (needs Neo4j + Ollama)
make test-unit# fast subset, no services
```

Always `./.venv/bin/python`, never bare `python3` — Homebrew's python@3.15 is first
on PATH and violates langchain-neo4j's `<3.15` cap (ADR-0003).

## Gotchas learned the hard way

- **Never put this project in an iCloud-synced folder** (ADR-0004). Python 3.14's `site.py`
  silently skips `.pth` files flagged `UF_HIDDEN`, which iCloud sets.
- **Neo4j properties cannot hold nested collections.** Sentence offsets are stored as two
  parallel arrays, not a list of pairs.
- **qwen3 is a thinking model.** `reasoning=False` is set in config: measured 0.25s vs 6.17s
  per call warm, identical answers. Reasoning traces would also wreck EM.
- **The venv has no system CA store.** `hoprag/__init__.py` sets `SSL_CERT_FILE` from certifi.
- **Neo4j's vector index is approximate.** Querying it for exactly top-k loses real recall
  (0.680 vs 0.740 sf_recall). Always over-fetch and truncate — ADR-0005. `index.exact_search()`
  is the slow oracle the fast path is tested against; never use it in the pipeline.
- **Every eval run records a corpus fingerprint.** If two runs disagree, check the fingerprints
  in `results/*.meta.json` before blaming the code.
- **Ollama needs perf flags, and they do not survive a reboot.** `make ollama` sets
  OLLAMA_FLASH_ATTENTION / KV_CACHE_TYPE / NUM_PARALLEL. Without them extraction is 4x slower.
- **Always bound `num_predict` on any batch LLM call.** One unbounded chunk ran away for 38
  minutes during Phase 2 while its neighbours averaged 29s.
- **Extraction model (qwen3:4b) != QA model (qwen3:8b) != judge (qwen3:8b).** Changing the QA
  model invalidates every number in `results/baseline_*.csv`. See ADR-0006.
- **Relation precision is ~73%, ESTIMATED by an LLM judge, never measured by a human.**
  Roughly a quarter of graph edges are wrong. Say so in the README.

## Stack

| Layer | Choice | Confined to |
| --- | --- | --- |
| Graph + vectors | Neo4j (built-in vector index) | — |
| Extraction | LangChain `with_structured_output` + Pydantic | ingestion only |
| Query orchestration | LangGraph | query time only |
| Training | PyTorch (cross-encoder fine-tune, MPS) | training only |
| LLM | Local Ollama, zero paid spend | — |
| API | FastAPI | — |
| Tests | pytest | — |
