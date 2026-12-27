# ADR-0008: Graph shape, and a negative result about relation edges

- **Status:** Accepted
- **Date:** 2026-12-28

## Decisions

**Shape** is the guide's: `(:Chunk)-[:MENTIONS]->(:Entity)-[:REL {type}]->(:Entity)`.

- `REL` carries its relation type as a **property, not a Neo4j label**. Labels
  cannot be parameterised in plain Cypher without APOC, and at 8.5k edges the
  property filter costs nothing measurable.
- Every `REL` carries the `chunk_id` it was extracted from, so a traversal
  result can always cite source text. A test asserts no edge lacks one.
- `entity_id = sha1(type|canonical)`. Type is part of the key: "Flashman" is
  both a novel and its protagonist, and one node for both would invent a
  bridge between them.
- `MENTIONS` uses `MATCH` on `:Chunk`, never `MERGE`. A `MERGE` would silently
  create chunk nodes with no text and no embedding, which retrieval would
  then return as empty results.
- `drop_graph()` deletes only `:Entity` nodes. `:Chunk` nodes and the vector
  index belong to Phase 1 and cost hours to rebuild.
- DATE entities become nodes but inherit the `generic` flag (ADR-0007): they
  anchor real `RELEASED_IN` / `BORN_ON` edges, but traversing through "2008"
  connects unrelated things.

## Loaded graph

| | |
| --- | --- |
| entities | 10,907 (18 generic) |
| chunks | 1,491 |
| MENTIONS | 15,222 |
| REL | 8,501 |
| orphan entities | 0 |
| chunks with no entities | 27 |
| load time | 7.9s |

## The negative result

Phase 4's acceptance test is whether traversal reaches a bridge question's
**partner gold chunk**, measured over 119 bridge questions:

| path | top-10 | top-20 |
| --- | --- | --- |
| shared entity only (0 hops) | 79% | **82%** |
| REL 1 hop only | 77% | 79% |
| REL 0..1 hops | 76% | 82% |
| REL 0..2 hops | 73% | 82% |

**Pairs reachable only through a REL edge: 2 of 119 (1.7%).**

Two conclusions, both uncomfortable:

1. **Relation edges add almost nothing to retrieval reach.** Nearly all
   bridging comes from two chunks mentioning the same entity — which required
   only *entity* extraction, not the relation extraction that dominated Phase
   2's ~6 hours of compute.
2. **Two hops are worse than one at top-10** (73% vs 76%). The extra expansion
   adds candidates faster than it adds correct ones, pushing the true partner
   out of the ranking. More graph is not more signal.

## What this does not yet settle

This measures *reachability*, not answer quality. Relations may still earn
their place in Phase 5 through the other route the guide describes: giving the
LLM a short list of relevant relation triples alongside the retrieved chunks.
A triple like `Royal Flash --DIRECTED_BY--> Richard Lester` may help the
generator even when it did not help retrieval find the chunk.

That has to be measured separately in Phase 5, as an ablation: hybrid
retrieval with triples versus without. **If triples do not move end-to-end F1
either, relation extraction has not earned its keep and the honest move is to
say so in the README rather than present GraphRAG as though it worked.**

## Consequences

- Phase 5 defaults to **1 hop, not 2**, and must justify any deeper expansion
  with measurements.
- Phase 5's ablation table must include a *shared-entity-only* arm, because
  that is the real baseline for the graph — not vector retrieval alone.
- The project's headline claim cannot be "GraphRAG improves multi-hop
  retrieval" without separating which part of the graph did the work. On the
  evidence so far, that part is entity co-mention.
