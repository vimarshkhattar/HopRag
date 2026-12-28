# ADR-0010: Fine-tuning the reranker, and the eval that nearly certified a broken one

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

The Phase 5 ablation found the off-the-shelf cross-encoder was the single
largest accuracy win in the system (+9 net questions), making it the
highest-value component to improve. It also had a diagnosed weakness: asked
"Where was the director of Ed Wood born?", it scored "Tim Burton was born in
Burbank" at **-6.7** — below an irrelevant chunk — because second-hop
paragraphs do not lexically match the question.

HotpotQA's supporting-fact labels supervise exactly that case.

## Two leakage guards, asserted not assumed

1. Training from `train`, eval from `validation` — disjoint question ids
   (verified: 0 overlap).
2. **35% of our eval paragraphs (518 of 1,491) also appear in `train`** under
   different questions. Any training question whose context touches our eval
   corpus is dropped (3% of questions). Without this the model could learn
   paragraph-level priors rather than question-paragraph matching.

Splitting is **by question, never by row**: a row split would put a question's
distractors in training and its gold in validation.

## Attempt 1 — a better component, a worse system

Trained on 53,715 pairs: 2 gold + 8 of HotpotQA's own distractors per question.

| | off-the-shelf | fine-tuned v1 |
| --- | --- | --- |
| recall@2 (component) | 0.7475 | **0.9062** ⬆ |
| end-to-end EM | 0.427 | **0.307** ⬇ |
| end-to-end SF recall | 0.843 | **0.567** ⬇ |

The component metric improved 16 points while the system lost 28 points of
supporting-fact recall.

**Cause.** The model learned a *question-type shortcut*: "nationality question
→ the person-biography paragraph is gold." In training that was always true,
because the only person bio among a question's 10 candidates *was* its gold
one. On the real pool of ~26–40 chunks drawn from the whole corpus, it ranked
`Hugh Laurie`, `Jordan Peele` and `Tom Vaughan` above the actual answer. It
also acquired a length bias (score↔length correlation −0.42 vs −0.22 for the
base model).

**Why the held-out eval missed it.** The eval scored each question against
only *its own* 10 paragraphs — the same structure as training. A shortcut that
works within that structure scores perfectly, and the eval had no way to
expose it. Not a bad model: a bad measurement.

## Attempt 2 — corpus-wide negatives

Added 8 random paragraphs from other questions to each question's candidates
(96,915 pairs, 11% positive). A nationality question now sees many person bios
with only one gold, so "it is a person bio" stops being predictive.

The eval was also rebuilt to report pairwise accuracy **split by negative
type** — the column that would have caught attempt 1:

| model | R@2 | pairwise | vs own distractors | vs corpus |
| --- | --- | --- | --- | --- |
| off-the-shelf | 0.7475 | 0.9367 | 0.8749 | 0.9981 |
| **fine-tuned v2** | **0.8812** | **0.9861** | **0.9741** | 0.9980 |

Corpus negatives are easy for both (0.998). The real discriminator is the
question's own distractors, where the fine-tune gains ~10 points **without
degrading on corpus negatives** — which is precisely where v1 broke.

End-to-end, arm E of the Phase 5 ablation:

| | off-the-shelf | fine-tuned v2 |
| --- | --- | --- |
| EM | 0.427 | **0.460** |
| F1 | 0.515 | **0.572** |
| SF recall | 0.843 | **0.900** |
| bridge EM | 0.413 | **0.446** |
| bridge F1 | 0.518 | **0.576** |

Per question: 17 gained, 12 lost, net +5 on EM; supporting-fact recall improved
on 25 questions and worsened on 8.

## Decision

Ship fine-tuned v2. `config.reranker_model` points at the checkpoint and falls
back to the base model when it is absent, so a fresh clone works before
training has been run.

Training: 96,915 pairs, 2 epochs, 41.9 min on MPS, batch 32, AdamW lr 2e-5,
`BCEWithLogitsLoss` with `pos_weight` (positives are 11% of pairs), gradient
clipping, early stopping that keeps the best epoch's checkpoint rather than
the last.

## Consequences

- **The transferable lesson is about evaluation, not training.** A component
  measured on the training distribution's structure is not evidence about
  production. The fix was to make the eval pool resemble the real one and to
  report negatives by origin.
- **Net +5 questions at n=150.** Directionally consistent across EM, F1 and SF,
  but not a tight interval.
- Reproducing requires `make train-reranker` (~42 min on MPS). The checkpoint
  is gitignored; the fallback keeps the system runnable without it.
