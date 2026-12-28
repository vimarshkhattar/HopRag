# ADR-0009: Hybrid retrieval — where the gain actually comes from

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

ADR-0008 found that relation edges add only 1.7% retrieval reach over plain
entity co-mention. Phase 5 therefore did not ask "does GraphRAG help" but
**which component helps**, with one arm per component over the same 150
questions, same seed, same corpus.

Arm A reproduced the Phase 1 baseline exactly (EM 0.300 / F1 0.378 / SF
0.740), which validates the harness before anything is attributed to it.

## Results (150 questions, k=5)

| arm | EM | F1 | SF | bridge EM | bridge F1 |
| --- | --- | --- | --- | --- | --- |
| A vector (baseline) | 0.300 | 0.378 | 0.740 | 0.265 | 0.359 |
| B + cross-encoder rerank | 0.360 | 0.458 | 0.823 | 0.339 | 0.453 |
| C + entity co-mention | 0.380 | 0.479 | 0.833 | 0.355 | 0.469 |
| D + relation edges (1 hop) | 0.380 | 0.484 | 0.843 | 0.355 | 0.476 |
| **E + relation triples in prompt** | **0.427** | **0.515** | 0.843 | **0.413** | **0.518** |

Per-question attribution:

| step | gained | lost | net | component |
| --- | --- | --- | --- | --- |
| A→B | 16 | 7 | **+9** | cross-encoder reranker |
| B→C | 6 | 3 | **+3** | entity co-mention |
| C→D | 0 | 0 | **0** | **relation edges** |
| D→E | 14 | 7 | **+7** | **relation triples** |

## Findings

**1. The cross-encoder reranker is the single largest win (+9 net questions),
and it is not GraphRAG.** An off-the-shelf `ms-marco-MiniLM-L-6-v2` over a
20-chunk vector pool beats the graph contribution. Any honest write-up leads
with this.

**2. Relation edges contribute nothing to end-to-end accuracy.** C→D changed
zero questions on EM, confirming ADR-0008's reachability measurement at the
answer level. Graph *traversal* is not what makes this system work; two chunks
mentioning the same entity is.

**3. Relation triples in the prompt contribute +7 net questions, with
identical retrieval on 150/150.** The retrieved chunks are byte-identical
between D and E, so the entire gain is generation-side. Inspecting the wins,
triples mostly fix *span selection*: `Bill Dudman` → `Dudman`, `child actress`
→ `child actor`, `unknown` → `drifting`. The triples tell the model which
entity the question is actually about.

So the ~6 hours of relation extraction **did** earn its keep — through a
different mechanism than the guide implies. The value is as structured context
for the generator, not as a retrieval index.

**4. Triples also cost 7 questions.** Net +7 is 14 gained against 7 lost. With
~1/3 of edges wrong (ADR-0006), some triples actively mislead. The prompt
labels them "may be incomplete or imperfect" and puts chunks as the authority,
which is why the net is positive rather than negative.

## Decisions

- Default retrieval is **arm E**: vector k=20 → graph expansion (1 hop) →
  cross-encoder rerank → top 5, with triples in the prompt.
- Relation edges stay despite contributing nothing to retrieval, because the
  triples that *do* help are derived from them.
- Two hops remain rejected (ADR-0008 measured them worse at top-10).

## Caveats

- **Per-arm latency is not comparable.** B/C/D retrieved identical chunks on
  122/150 and 146/150 of questions respectively, so identical prompts hit
  Ollama's KV cache and later arms ran artificially fast (D at 0.51s/question
  against A's 2.42s). Arm E is genuinely slower — longer prompts — but the
  measured 7.6x is inflated by cache effects. A fair latency comparison needs
  separate cold runs.
- **n=150.** A 4.7pp EM difference is 7 questions. The direction is consistent
  across EM, F1 and the per-question tally, but these are not tight intervals.
- Precision of the triples themselves is **estimated at 64.7% by an LLM judge**,
  never human-verified (ADR-0006).
