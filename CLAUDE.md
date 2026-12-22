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
