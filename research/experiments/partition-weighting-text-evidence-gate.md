# Does partition tree weighting reduce actual coded text size?

## Before measurement · 20 December 2026 UTC

`partition-weighting-text-evidence-gate:e5ab4415d72932eea1eb39022fd2f2f1386542a0e591820cba90d640c3a7b4d7`

Baseline `9830dd4687238a365a6c8d8ed6049c130e89ae8b`. Keyed preflight and private trial: `build/wt-integration/partition-weighting-text-evidence-gate-xpDPHQuo`. One paper, arXiv:1211.0587, with duplicate copies counted once. The question is whether adapting to changes in the stream by weighting time partitions beats the same predictor without that mechanism. The [rounding study](persistent-mixer-rounding-witness.md) stays blocked. I expect the distinction between predictive loss and actual output lengths to matter; a matched reduction in emitted bytes could justify a later feasibility test. No forecast of packed11 savings.

Freeze [source and build pins](persistent-mixer-rounding-witness-schema.json) (`1aab4e7a687cb1be16f6858a2b0787afcbd6667719392a5d0886063bea8b736f`) and the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`) including invocation, weights, dictionary pretraining, preprocessed history and original 37 B header. The native 65,536 B intermediate prefix and both traces are provenance only. Preserve packed11 at 3,358,588 + 96,939,482 = 100,298,070 B with the inherited payload, 1,862 B below repaired control and 877,646 B above 99,420,424 B before options. No change to the byte ledger or historical results.

1. **5 min:** obtain and identify the primary PDF, experiments, algorithm and resource discussion. Check the full experimental section, not the search snippet.
2. **9 min:** enumerate every real-text comparison. Require identical bytes and order, one continuous stream, same base, initialization, transform and coding convention. Record resets, parameters, horizon, side information and termination. Exclude synthetic, classification and unmatched results.
3. **5 min if eligible:** independently check all nonoverlapping coded-size differences including documented padding. No converting rounded rates or ideal losses to file sizes.
4. **7 min if eligible:** check the pinned predictor, state lifetime, restarts and decoder symmetry for the same mechanism. Price concurrent states, partition metadata and work; do not assume a free copy.
5. **4 min:** pass only for strictly positive aggregate savings on at least one eligible comparison, a distinct causal mechanism and plausible resources. Reject a nonpositive matched aggregate, an existing equivalent or unavoidable excess memory. Otherwise block at the first missing prerequisite; do not substitute another study.

One integrator, no optional workers. One CPU (Ryzen 7 5700X3D, CPU 0), 8,500 MiB, no swap, 5 GB additional scratch, 30 min maximum. Public document retrieval only; offline read-only source checks. No codec, instrumentation, scoring or full replay. Git checkpoints and post-grade search are separate administrative steps.

## Evidence

The [checked table](partition-weighting-text-evidence-gate-paper.md) and [extraction record](partition-weighting-text-evidence-gate-evidence.json) distinguish printed rates from file sizes. I checked the PDF layout against an independent ordering of word coordinates and the rendered table using Poppler. The trial retains retrieval, extraction, verification and parsing commands in `analysis.json`.

## Decision

**[Blocked at step 2](partition-weighting-text-evidence-gate-result.json).** PTW-KT had a lower displayed rate than KT on 10 of 14 text files and tied on four. The paper does not establish an uninterrupted stream with matched initial state or report exact emitted lengths. No comparison qualified. This is not evidence that partition weighting failed. We skipped byte arithmetic and the transfer check (steps 3–4), ran no codec and made no savings or feasibility claim.

Before changing the predictor, look for a primary study of bounded-memory adaptation on changing text that reports actual sizes or supplies a reproducible encoder and settings. Discounting old counts is worth checking because it need not retain a bank of predictor copies.
