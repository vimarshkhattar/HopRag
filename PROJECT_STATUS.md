# Project status

**Project:** HopRAG — GraphRAG for multi-hop QA
**Current phase:** Phase 0 (Scaffolding) — ✅ **COMPLETE, all tests passing**
**Last updated:** 2026-12-22

## Done

- Pivoted from VaultRAG (Project 2) to Project 3 (GraphRAG). Nothing had been built under the
  old scope, so no sunk cost.
- ADR-0001 LangChain/LangGraph/PyTorch, each confined to one layer.
- ADR-0002 Neo4j built-in vector index, no Qdrant.
- ADR-0003 Python pinned to 3.14, venv built by absolute path.
- Phase 0 scaffolding written: docker-compose, Makefile, pinned deps, config/db/llm/schema/health
  modules, 9 tests.

## Measured (2026-12-19)

| Check | Result |
| --- | --- |
| venv interpreter | Python 3.14.2 ✅ |
| Dependency install | all 10 pins resolved, no conflicts ✅ |
| torch MPS available | True ✅ |
| torch MPS matmul | OK ✅ |
| Ollama service | 0.40.24, reachable ✅ |
| `qwen3:8b` pulled | 5.2 GB ✅ |
| Ollama completion round-trip | PASSED ✅ |
| Neo4j container (5.26.35) | pulled, healthy, accepts queries ✅ |
| Neo4j round-trip | PASSED ✅ |
| Neo4j vector index (create/verify/drop) | PASSED ✅ |
| Project relocated to `~/Projects/hoprag` | 116 files, verified ✅ |
| Hidden `.pth` files at new location | 0, after an 8s wait ✅ |

**Test suite: 9 passed, 0 skipped, 0 failed** (25.95s), run 2026-12-22 at the new location. Exact installed versions in
`results/pinned-versions.txt`.

Phase 0 acceptance criteria met: all 9 tests pass, Neo4j and Ollama both exercised for real.

## Known issues

1. **Neo4j driver DeprecationWarning** (30x): `asyncio.iscoroutinefunction` deprecated, slated
   for removal in Python 3.16. Harmless on 3.14. Will need a driver upgrade before 3.16.
2. Homebrew's `python@3.15` is still first on PATH. The venv is immune, but bare `python3` in a
   terminal is the wrong interpreter. Always use `./.venv/bin/python`.
3. The old `~/Desktop/My Projects/RAG Project` copy still exists, pending deletion. The project
   is no longer backed up by iCloud (ADR-0004), so **pushing to a git remote is now the only
   backup.**

## Open risks

1. **Extraction quality under local Ollama** (highest). Phase 2 measures schema-validity rate as
   a gate before building the graph on it.
2. **Entity resolution** (Phase 3) gates whether traversal connects anything. Needs a
   hand-labeled merge/no-merge set.
3. **Train/eval leakage** in Phase 6 — must be asserted, not assumed.
4. **Phases 6 and 7 may not pay off.** If the fine-tuned reranker or the decomposition agent
   loses to the simpler baseline, report it and keep the simpler one.

## Next

Delete the stale Desktop copy, connect the git remote, then Phase 1 (data + vector baseline).
