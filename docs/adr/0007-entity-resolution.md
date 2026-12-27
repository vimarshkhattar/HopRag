# ADR-0007: Type-aware entity resolution, not string similarity

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

The guide calls entity resolution "the most underrated step — a graph full of
duplicates cannot connect anything," and the Phase 2 data agreed: of the 23
bridge questions whose gold chunks both had entities but shared none, 18 were
alias mismatches (`bing crosby` vs `harry lillis bing crosby jr`).

The obvious approach — fuzzy string matching — does not work here. The reason
is visible in a single statistic: `rapidfuzz.token_set_ratio` scores **100** for
all of these, because a subset always scores 100.

| pair | truth |
| --- | --- |
| `bing crosby` ~ `harry lillis bing crosby jr` | same person |
| `ipswich` ~ `ipswich town` | town vs football club |
| `tenerife` ~ `tenerife airport disaster` | place vs event |
| `american` ~ `american power boat association` | unrelated |

Merging on that signal fuses a town with its football club and manufactures
false bridges throughout the graph.

## Decision

Resolution is **type-aware** and rule-based, not threshold-based.

- **PERSON** tolerates name expansion, anchored on a shared surname: middle
  names, nicknames and honorifics may differ. A bare surname only merges into
  a full name when it is distinctive (8+ characters), so `King James I` does
  not absorb Kevin James and LeBron James.
- **LOCATION / ORGANIZATION / EVENT / WORK** use `ratio`, never
  `token_set_ratio`, and reject proper subsets outright. `ratio("ipswich",
  "ipswich town")` is ~70 and is correctly refused.
- **DATE** merges only on exact equality. `february 2 2013` and `february
  2002` score highly on every string metric and are different dates.

Five guards were added, each from an observed false merge:

| guard | caught |
| --- | --- |
| numeric/alphanumeric mismatch | `Interstate 35`~`75`, `Progress 70`~`70P`, `Gasherbrum I`~`III` |
| distinguisher mismatch | biathlon `...Men`~`...Women`, Auburn `Football`~`Softball Team` |
| generational mismatch | `George Wilson Jr`~`George Wilson Sr` |
| role-noise exclusion | `Town Marshal Morgan Earp`~`Deputy Marshal Virgil Earp` |
| no single-letter abbreviation expansion | `U.S.` was becoming `u south` |

Blocking is by type plus surname (PERSON) or first token (others), reducing
10,235 names from ~52M pairwise comparisons to a tractable set. Blocking keys
are tested to never hide a merge the rules would have made.

Generic entities (>25 chunks: `american`, `united states`, bare years) are
**flagged, not deleted**. They create false traversal paths, so Phase 5 needs
to know about them; deleting them would also destroy real relations.

## Results

| | before | after |
| --- | --- | --- |
| **bridge questions bridgeable** | 85/112 (76%) | **95/112 (85%)** |
| comparison questions bridgeable | 4/29 (14%) | 5/29 (17%) |
| all questions | 89/141 (63%) | 100/141 (71%) |
| distinct entities | 10,235 | 10,154 |
| multi-member clusters | — | 66 |

Suppressing generic entities costs 1 bridge question (85% → 84%), so the flag
stays advisory and Phase 5 decides.

## Consequences

- **False-merge rate is ~11%** (7 of 66 multi-member clusters), Claude-verified,
  not human-verified. Every one is a family-name collision — the Maysles
  brothers, Schmeichel father and son, the Møller and FitzGeorge families — or
  a plural (`Rolling Stone` the magazine with `Rolling Stones` the band).
  Distinguishing relatives who share a surname and a given name requires
  evidence this pipeline does not have.
- **A bare name merges with its `Jr` form.** `John D Rockefeller` ~ `John D
  Rockefeller Jr` is wrong, but refusing it would also lose `Bing Crosby` ~
  `Harry Lillis Bing Crosby Jr`, where the short form genuinely refers to the
  junior. Kept permissive deliberately.
- **Only 81 entities merged away out of 10,235.** The win is concentrated
  exactly where it matters — on gold-pair bridges — rather than spread across
  the corpus. Entity-count reduction is not the metric; bridgeability is.
- **Embedding similarity was not needed.** The rules reach 85% on their own;
  adding a second noisy signal would have made the failures harder to explain
  without evidence it helps.
