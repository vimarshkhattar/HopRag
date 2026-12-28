# Project status

**Project:** HopRAG — GraphRAG for multi-hop QA
**Current phase:** Phase 7 (LangGraph agent) — ✅ **COMPLETE, not shipped** · Phase 8 (final eval + README) — next
**Last updated:** 2026-12-27 (Phase 2 complete)

## Done

- Pivoted from VaultRAG (Project 2) to Project 3 (GraphRAG). Nothing had been built under the
  old scope, so no sunk cost.
- ADR-0001 LangChain/LangGraph/PyTorch, each confined to one layer.
- ADR-0002 Neo4j built-in vector index, no Qdrant.
- ADR-0003 Python pinned to 3.14, venv built by absolute path.
- Phase 0 scaffolding written: docker-compose, Makefile, pinned deps, config/db/llm/schema/health
  modules, 9 tests.

## Phase 7 decomposition agent — MEASURED 2026-12-28, NOT SHIPPED

| split | metric | one-shot | agent |
| --- | --- | --- | --- |
| all | EM | 0.4600 | 0.4733 |
| all | F1 | 0.5719 | 0.5870 |
| **bridge** | **EM** | **0.4463** | **0.4380** ⬇ |
| comparison | EM | 0.5172 | 0.6207 ⬆ |

**Worse on the bridge questions it was built for** (net −1); the whole gain is
on comparison questions (net +3). Costs 5.88 LLM calls and 44s median vs 1 call
and ~2.5s — **18x** for +2 net questions at n=150.

Decomposition compounds retrieval errors: on the 15 bridge questions it lost,
SF recall also fell (0.933 → 0.867). A wrong sub-question sends retrieval where
the answer is not. It only wins at 3 hops (0.500 vs 0.441). See ADR-0011.

## Phase 6 reranker fine-tune — MEASURED 2026-12-28

96,915 pairs, 2 epochs, **41.9 min on MPS**. Explicit PyTorch loop.

| | off-the-shelf | fine-tuned v2 |
| --- | --- | --- |
| recall@2 | 0.7475 | **0.8812** |
| pairwise vs own distractors | 0.8749 | **0.9741** |
| pairwise vs corpus negatives | 0.9981 | 0.9980 |
| **end-to-end EM** | 0.427 | **0.460** |
| **end-to-end F1** | 0.515 | **0.572** |
| end-to-end SF recall | 0.843 | **0.900** |
| bridge F1 | 0.518 | **0.576** |

**Attempt 1 failed instructively:** trained on only the question's own
distractors, it beat the baseline by 16 points on recall@2 and made the system
**12 points worse** on EM (0.427 → 0.307). It had learned "nationality question
→ person-biography paragraph is gold" and ranked Hugh Laurie above the answer.
The held-out eval could not see it because it used the same 2-gold-among-10
structure as training. Corpus-wide negatives fixed it. See ADR-0010.

## Phase 5 hybrid retrieval — MEASURED 2026-12-28

150 questions, k=5, seed 42. Arm A reproduced the Phase 1 baseline exactly.

| arm | EM | F1 | SF | bridge EM | bridge F1 |
| --- | --- | --- | --- | --- | --- |
| A vector (baseline) | 0.300 | 0.378 | 0.740 | 0.265 | 0.359 |
| B + rerank | 0.360 | 0.458 | 0.823 | 0.339 | 0.453 |
| C + entity co-mention | 0.380 | 0.479 | 0.833 | 0.355 | 0.469 |
| D + relation edges | 0.380 | 0.484 | 0.843 | 0.355 | 0.476 |
| **E + triples (shipped)** | **0.427** | **0.515** | **0.843** | **0.413** | **0.518** |

**End-to-end: EM 0.300 → 0.427 (+42% rel), F1 0.378 → 0.515 (+36% rel).
Bridge questions: EM 0.265 → 0.413 (+56% rel).**

Attribution — reranker +9 net questions, entity co-mention +3, **relation edges
0**, **relation triples +7** (with byte-identical retrieval, so purely
generation-side). The graph's value is as context for the generator, not as a
retrieval index. See ADR-0009.

## Phase 4 graph — MEASURED 2026-12-28

10,907 entities (18 generic) · 1,491 chunks · 15,222 MENTIONS · 8,501 REL ·
0 orphans · load 7.9s.

### Traversal reaches the partner gold chunk (119 bridge questions)

| path | top-10 | top-20 |
| --- | --- | --- |
| shared entity only (0 hops) | 79% | **82%** |
| REL 1 hop only | 77% | 79% |
| REL 0..2 hops | 73% | 82% |

**⚠️ Relation edges add 2 of 119 questions (1.7%) over plain entity
co-mention.** Nearly all bridging comes from two chunks mentioning the same
entity — which needed only entity extraction, not the relation extraction that
dominated Phase 2's compute. Two hops are *worse* than one at top-10.

This measures reachability, not answer quality. Phase 5 must run an ablation
(triples vs no triples) to decide whether relations earn their keep at all.
See ADR-0008.

## Phase 3 entity resolution — MEASURED 2026-12-27

`data/entities_resolved.json`. Type-aware rules, no embeddings needed (ADR-0007).

Source extraction sha `19f8405b887b48ab` (1,491 rows, 1,475 ok) — recorded in
the artifact so a stale resolution announces itself.

| | before | after |
| --- | --- | --- |
| **bridge questions bridgeable** | 88/119 (74%) | **101/119 (85%)** |
| comparison questions | 4/29 (14%) | 5/29 (17%) |
| all questions | 92/148 (62%) | 106/148 (72%) |
| distinct entities | 10,993 | 10,907 |
| multi-member clusters | — | 71 |
| generic flagged (>25 chunks) | — | 18 |

The denominator is 119, not 112: earlier runs silently excluded questions whose
gold chunks failed extraction, which inflated the rate. After recovering those
chunks the rate held at 85%.

**False-merge rate ~11%** (7/66 clusters) — ESTIMATED, Claude-verified, not
human-verified. All are family-name collisions (Maysles brothers, Schmeichel
father/son, Møller and FitzGeorge families) or a plural (Rolling Stone /
Rolling Stones). Documented as a limitation, not hacked around.

Generic suppression costs 1 bridge question (85% → 84%), so the flag stays
advisory and Phase 5 decides whether to honour it.

## Phase 2 extraction — MEASURED 2026-12-27

`data/extractions.jsonl` (gitignored, 4.02h to rebuild). qwen3:8b, 4 workers,
14 relation types, 9.7s/chunk.

| | value |
| --- | --- |
| Chunks | 1,491 (**16 failed, 1.1%**) |
| Non-empty | 1,464 (**98.2%**) |
| Entities | 15,282 |
| Relations | 8,524 (5.7/chunk) |
| Direction-repaired | 848 |
| Drop rate (domain/range) | 27% |
| Relation precision | **64.7% — ESTIMATED by LLM judge, never human-verified** |

Two retry passes were needed. The first left 57 failures (3.8%); all were the
`num_predict=1024` cap truncating JSON mid-object on long, entity-dense chunks
(median 810 chars vs 462 for successful ones). Every retry truncated at the
same point, so retrying could never help. Raising the cap to 2048 recovered 41
of 57. See ADR-0006.

### Gold-pair bridging — the GraphRAG precondition

| | qwen3:4b (superseded) | qwen3:8b |
| --- | --- | --- |
| gold pairs sharing an entity | 34/150 (23%) | **89/150 (59%)** |
| empty gold chunk | 97 | 4 |
| **bridge questions bridgeable** | — | **85/112 (76%)** |
| comparison questions bridgeable | — | 4/28 (14%) |

The comparison figure is correct behaviour, not a defect: those questions name
both entities up front, so their gold paragraphs share nothing by design.
Vector retrieval already handles them (0.879 sf_recall at baseline). Traversal
is for bridge questions, and 76% of those now have a path.

**The first extraction run (qwen3:4b) would have made Phases 4-7 meaningless** —
only 23% of gold pairs were connectable. See ADR-0006 for how the bake-off
missed it.

## Phase 1 baseline — MEASURED 2026-12-26 (corrected)

Source: `results/baseline_20261226-071946.csv` (+ `.meta.json`). 150 HotpotQA validation
questions, seed 42, k=5, `ann_overfetch=50`, qwen3:8b reasoning disabled,
all-MiniLM-L6-v2. Corpus 1,491 chunks, fingerprint `79d6e030fbacbadb`.
Wall clock 404.6s.

| Split | n | EM | F1 | SF recall | median latency |
| --- | --- | --- | --- | --- | --- |
| **Overall** | 150 | **0.300** | **0.378** | **0.740** | 2.55s |
| Bridge | 121 | 0.265 | 0.360 | 0.707 | 2.65s |
| Comparison | 29 | 0.448 | 0.453 | 0.879 | 2.38s |

### Supersedes the 2026-12-22 run — that baseline was contaminated

The first baseline (EM 0.293 / F1 0.366 / SF 0.680) was measured with the HNSW
index queried for exactly top-5. HNSW is **approximate**: at k=5 it explores too
little of the graph and misses true nearest neighbours. 19 of 150 questions lost
gold paragraphs that exact brute force finds. Over-fetching 50 candidates and
truncating to 5 recovers them (ADR-0005).

| Strategy | sf_recall | bridge | comparison | perfect | latency |
| --- | --- | --- | --- | --- | --- |
| ANN k=5 (old baseline) | 0.680 | 0.674 | 0.707 | 68/150 | 2.2ms |
| **ANN over-fetch 50 → top5** | **0.740** | 0.707 | 0.879 | 79/150 | 2.7ms |
| ANN over-fetch 200 → top5 | 0.740 | 0.707 | 0.879 | 79/150 | 2.7ms |
| Exact brute force | 0.740 | 0.707 | 0.879 | 79/150 | 30.7ms |

### Retrieval improved 6 points; end-to-end EM moved 0.7

| Gold paragraphs retrieved | n (old → new) | EM (old → new) |
| --- | --- | --- |
| Both | 68 → 79 | 0.471 → 0.456 |
| One of two | 68 → 64 | 0.176 → 0.141 |
| Neither | 14 → 7 | 0.000 → 0.000 |

`unknown` answers fell 56 → 47. Questions with zero gold context halved, 14 → 7.

But **per-bucket EM fell slightly while overall EM rose**. The 11 questions
promoted into the full-context bucket are disproportionately hard — they were
hard to retrieve *and* are hard to answer — so they dilute the bucket average.

This is the most important result of Phase 1: fixing retrieval by 6 points moved
end-to-end EM by 0.7. For bridge questions the remaining gap is **not** purely a
retrieval problem, which is the argument for Phase 7 (decomposition) rather than
for better retrieval alone. Phase 5 should be expected to move sf_recall far more
than it moves EM.

## Phase 0 measurements (2026-12-19)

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

0. **Run-to-run retrieval drift, observed but NOT explained.** The 2026-12-22 and
   2026-12-26 runs differed on 24/150 retrievals with identical seed and git SHA.
   Could not be reproduced: re-ingesting rebuilds the HNSW graph and all strategies
   returned 0/150 changed rows afterwards; embeddings are bitwise identical across
   re-ingest. Nothing recorded which corpus each run saw, so it cannot be
   reconstructed. Run metadata now records chunk count + corpus fingerprint, so a
   recurrence is diagnosable. **Treat small sf_recall differences as possible noise
   until a repeat run with matching fingerprints confirms otherwise.**
1. **Neo4j driver DeprecationWarning** (30x): `asyncio.iscoroutinefunction` deprecated, slated
   for removal in Python 3.16. Harmless on 3.14. Will need a driver upgrade before 3.16.
2. Homebrew's `python@3.15` is still first on PATH. The venv is immune, but bare `python3` in a
   terminal is the wrong interpreter. Always use `./.venv/bin/python`.
3. The project is no longer backed up by iCloud (ADR-0004), so **git is the only backup.**
4. The venv's OpenSSL has no system CA store (`ssl.get_default_verify_paths().cafile` is None),
   so stdlib `urllib` HTTPS fails. `hoprag/__init__.py` sets `SSL_CERT_FILE` from certifi to
   compensate. requests/huggingface_hub were never affected, which is what made it a trap.
   The driver DeprecationWarning is now filtered in `pyproject.toml` so it cannot bury a
   real warning; it still blocks a Python 3.16 upgrade.
5. Neo4j properties cannot store nested collections, so sentence offsets round-trip as two
   parallel arrays (`sent_starts`/`sent_ends`) rather than a list of pairs.

## Open risks

1. **Extraction quality under local Ollama** (highest). Phase 2 measures schema-validity rate as
   a gate before building the graph on it.
2. **Entity resolution** (Phase 3) gates whether traversal connects anything. Needs a
   hand-labeled merge/no-merge set.
3. **Train/eval leakage** in Phase 6 — must be asserted, not assumed.
4. **Phases 6 and 7 may not pay off.** If the fine-tuned reranker or the decomposition agent
   loses to the simpler baseline, report it and keep the simpler one.

## Next

Phase 2 — entity and relation extraction with LangChain structured output.
Phase 2 is a **gate**: measure schema-validity rate on a hand-checked sample before
building the graph on it.
