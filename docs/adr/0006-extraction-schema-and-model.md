# ADR-0006: Extraction schema shaped by measurement, qwen3:4b as extractor

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

Phase 2 was designed as a gate: a full extraction pass is hours of compute, so
the model and schema had to be decided on a 30-chunk sample first. Quality was
measured two ways — domain/range violations (automatic) and relation precision
(an LLM judge, calibrated).

## Decisions

### 1. Extraction model is qwen3:8b

**This decision was originally made the other way, and was wrong. The first
bake-off measured the wrong thing twice:**

1. It sampled **only gold chunks** — the most content-rich paragraphs in the
   corpus. A model can look perfect on those and fail on ordinary ones.
2. Its "validity rate" counted an **empty extraction as valid**. A model
   returning `{entities: [], relations: []}` scored 100%.

Under those metrics qwen3:4b scored 100% validity and 4x the speed, and was
chosen. It had in fact returned nothing at all on 41% of the corpus — which
only surfaced in Phase 3, when 65% of gold pairs turned out to have a chunk
with no entities.

Re-measured on **40 random chunks** with a non-empty rate:

| model | non-empty | ents/chunk | rels/chunk | precision | **correct rels/chunk** | s/chunk | full run |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3:4b | 55% | 4.5 | 2.5 | 73.3% | 1.8 | 3.0 | 1.2h |
| **qwen3:8b** | **98%** | **10.1** | **5.5** | 64.7% | **3.6** | 9.3 | 3.8h |

The 4B had *higher precision on a smaller, easier subset*. Judged on correct
relations per chunk — the quantity that actually determines graph density —
the 8B yields 2x more. llama3.2:3b remains eliminated: no native structured
output, 76.5h projected.

**Lesson: a coverage metric is not optional.** Precision over a subset the
model chose for itself is meaningless.

**qwen3:8b remains the QA model.** Swapping it would invalidate every number in
`results/baseline_*.csv`.

### 2. The judge is not the extractor

qwen3:4b extracts; qwen3:8b judges. A model grading its own output shares its
own blind spots. Verdicts are written to `results/judged.json` with evidence so
the judge itself can be audited — and it was: a 17-item stratified check found
88% agreement, with both disagreements being the judge too *lenient*. So judged
precision is an optimistic ceiling, not a floor. Every precision figure in this
project is therefore labelled **estimated**, never measured.

### 3. Relation types are added and removed on evidence, never taste

Started at 10. Ended at 14.

| change | evidence |
| --- | --- |
| +BORN_ON, +DIED_ON | model emitted `PERSON BORN_IN <a date>`; the schema had no date slot |
| +ACTED_IN, +BASED_ON, +NATIONALITY, +AFFILIATED_WITH | 44% of dropped relations were the model reaching for a slot that did not exist; PART_OF was absorbing "actor in film" (24 drops) |
| −SPOUSE_OF | judged 5/5 wrong; used for collaborators (`Brecht SPOUSE_OF Weill`) |
| −PART_OF | judged 18/22 wrong after MEMBER_OF was tightened — the junk simply migrated here, proving it was a catch-all, not a relation |

**A relation that is almost always wrong is worse than a missing one**: it
produces confident false edges that traversal follows.

Precision across the iterations, all judged on the same 30 chunks:

| version | precision | relations | types |
| --- | --- | --- | --- |
| v1 baseline | 64.5% | 139 | 16 |
| v2 −SPOUSE_OF, tightened MEMBER_OF/CREATED/BORN_IN | 68.6% | 102 | 15 |
| **v3 −PART_OF** | **73.3%** | 91 | 14 |

Gate threshold was 70%. Passed at v3 — but on qwen3:4b output. Re-measured on
qwen3:8b output over 40 random chunks, precision is **64.7%** with 2x the
correct relations per chunk. The schema decisions above still hold; only the
headline precision changed, because the 8B attempts the hard chunks the 4B
skipped.

### 4. Three correctness fixes that were not about the schema

- **Bounded output, then bounded less tightly.** `num_predict` was unset, so
  one chunk ran away for ~38 minutes while its neighbours averaged 29s.
  Unbounded generation inside a batch job is indistinguishable from a hang.
  Capped at 1024 — which then proved too tight: 57 of 1,491 chunks (3.8%)
  failed with the JSON truncated mid-object. Failing chunks had median text
  length 810 chars against 462 for successful ones. Measured on 5 of them:
  1024 parsed 0/5, 2048 parsed 3/5, 3072 parsed 3/5. Raised to 2048, which
  recovered 41 of the 57. Final failure rate 1.1%.

  Both halves of this are worth keeping: an unbounded cap hangs, and a tight
  one fails silently and *deterministically* — every retry truncated at the
  same token, so the retry loop could never recover them. A retry policy only
  helps against transient failures.
- **Direction repair.** ~15% of invalid relations were simply backwards. Where
  the reverse type-checks and the forward does not, the edge is reversed rather
  than dropped — unambiguous because the type system decides it. Repairs are
  counted separately so the model's raw direction accuracy stays visible.
- **Multi-type endpoints.** "Flashman" is both a novel and its protagonist. The
  original lookup kept one type and silently failed valid relations against the
  other reading.

## Consequences

- **Precision is ~73%, not ~95%.** Roughly a quarter of graph edges will be
  wrong. Phase 3 entity resolution and Phase 5 reranking have to be robust to
  that, and the Phase 8 limitations section must say so.
- **Parallel extraction is not bit-reproducible.** Relations/chunk shifted
  slightly between worker counts on identical inputs. Acceptable because output
  is persisted to JSONL and everything downstream reads that file — but
  re-running extraction will not reproduce byte-identically.
- **Ollama needs its perf flags** (`OLLAMA_FLASH_ATTENTION=1`,
  `OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_NUM_PARALLEL=4`). They are per-process,
  so a reboot silently returns extraction to being 4x slower. `make ollama`.
- **Projections overestimate.** Removing PART_OF was projected to give 82.5% by
  re-scoring old verdicts; a fresh run gave 73.3%, because the model
  redistributes junk into the remaining types rather than simply emitting less.
  Re-measure, never extrapolate.
