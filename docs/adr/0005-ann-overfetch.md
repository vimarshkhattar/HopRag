# ADR-0005: Over-fetch from the HNSW index instead of querying it for top-k

- **Status:** Accepted
- **Date:** 2026-12-26

## Context

The Phase 1 baseline queried Neo4j's vector index for exactly `top_k = 5`
neighbours. HNSW is an **approximate** nearest-neighbour structure, and the
number of candidates requested governs how much of the graph it explores. At
k=5 it explores too little.

This is not tie-break jitter. On *"did Robert Wise have more award nominations
than Zoltan Korda?"* the index's best result scored 0.677 while the true nearest
neighbour (`Zoltan Korda`) scored 0.744 — it never reached that region of the
graph and returned unrelated tennis results instead.

Measured over all 150 eval questions, retrieval only:

| Strategy | sf_recall | bridge | comparison | perfect | latency |
| --- | --- | --- | --- | --- | --- |
| ANN k=5 | 0.680 | 0.674 | 0.707 | 68/150 | 2.2ms |
| **ANN over-fetch 50 → top5** | **0.740** | 0.707 | 0.879 | 79/150 | 2.7ms |
| ANN over-fetch 200 → top5 | 0.740 | 0.707 | 0.879 | 79/150 | 2.7ms |
| Exact brute force | 0.740 | 0.707 | 0.879 | 79/150 | 30.7ms |

19 questions lost gold paragraphs that exact search finds; 2 went the other way
(the approximation accidentally surfaced a chunk ranked 6th exactly), net +17.

## Decision

Query the index for `ann_overfetch = 50` candidates and truncate to `top_k`.

## Why not the alternatives

- **Exact brute force** reaches the same recall and is deterministic by
  construction, but costs 30.7ms/query against 2.7ms and stops scaling. It is
  kept as `index.exact_search()` — used only as the oracle that the over-fetch
  is tested against, not in the pipeline.
- **Over-fetch 200** buys nothing: identical on every metric. 50 is already
  saturated for a 1,491-chunk corpus, and the right value is a function of
  corpus size, so it is a config knob rather than a constant.
- **Leaving k=5 and documenting it** would mean every later phase is compared
  against a baseline 6 points worse than plain vector RAG actually achieves,
  overstating GraphRAG's contribution.

## Consequences

- **The 2026-12-22 baseline is superseded.** Numbers measured against the old
  retrieval path are not comparable to anything after this ADR.
- **Over-fetch is not bit-identical to exact.** HNSW's internal precision
  differs from `vector.similarity.cosine` by roughly 1e-3, so near-tied chunks
  can swap rank. `test_overfetch_loses_no_chunk_by_a_real_margin` asserts the
  contract that matters — nothing is missed by a margin larger than that noise —
  rather than asserting identical ordering, which would be a flaky test.
- **Revisit `ann_overfetch` when the corpus grows.** 50 is tuned for ~1.5k
  chunks. The honest interview answer is "I measured it at this corpus size and
  it is a config knob", not "50 is correct".

## Interview note

The useful part is the diagnosis method: the symptom was a 6-point recall
difference, and the way to find it was to build an exact oracle and compare
against it, rather than to reason about HNSW's parameters. Having a slow,
obviously-correct implementation to test the fast one against is worth more
than the fast one.
