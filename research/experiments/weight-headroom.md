# Can more static tables plausibly close the gap?

## Decision rule written before computing the histograms

This is an **exploratory screen**, not a new codec trial or a time-stamped preregistration. After [the midpoint rejection](split11.md), decide whether to spend another release build on finer static partitions. Control: [packed11](packed11-release.json), with [2,903,278 B per full model](packed11-asset.json) shipped twice. Leave the payload and all non-model components fixed. To reach the [snapshot target](../protocol.md) the pair needs at least 877,646 B, or 438,823 B per copy, before option charges.

Read only the digest-checked [canonical dump](../tools/weight_tables/main.cpp) from the previous whole-model comparison. Require the recorded tensor, quantized matrix and symbol counts. Use the stored matrix shape, not a fitted permutation. For each matrix compare four predefined partitions: one group, two contiguous equal halves (floor split), individual contiguous rows, and strided columns. Report the ideal in-sample cost of each: sum `n log2(n) − Σ count log2(count)` over groups, in bits, ignoring zero counts. Also show the cost of 14 × 11 bits per group, packed continuously with one final byte rounding, as in [the incumbent](../tools/packed11.py).

Give the idea every advantage for the stop decision: take the lowest ideal bit cost **per matrix**, no selector, no tables, no non-quantized tensors or framing, and no extra code. Compare this hypothetical two-copy cost with the **entire** two current model files. If even this falls short, park this family as a standalone route to the target. Otherwise require a separate priced test before integration. Block if any input, count or shape fails validation. No tuning, new packages, external binaries or corpus run.

This is an oracle for the stated static categorical log-loss models, not a lower bound for all lossless encodings. In-sample histograms overfit; even random data can appear cheaper in smaller groups. Never count these numbers as realized byte savings. A joint row/column model, dependencies between weights, retraining and a changed prediction stream are different hypotheses.

## Finding: park this family as a standalone route

The [calculation](weight-headroom-result.json) covered all 5,868,864 quantized values in 111 matrices in the 434-tensor dump. Each row below is a model of one copy. Only the symbol costs are idealized; the table column charges the incumbent representation. Other tensors, metadata, range-coder overhead and loader costs are excluded throughout this table.

| Grouping | Groups | Ideal symbol bytes (rounded) | Table bytes | Change vs one table per matrix, including tables |
|---|---:|---:|---:|---:|
| Matrix | 111 | 2,773,771 | 2,137 | — |
| Halves | 222 | 2,773,480 | 4,274 | +1,846 B |
| Rows | 25,946 | 2,734,466 | 499,461 | +458,019 B |
| Columns | 25,933 | 2,733,453 | 499,211 | +456,756 B |

The model estimates a 291 B symbol saving for halves, consistent with the **already known** [291 B range-stream saving](split11-result.json). This is a retrospective check, not an independent forecast. Rows and columns spend far more on tables than they save on symbols.

Even taking the best grouping separately for every matrix for free gives 21,763,764.745 ideal bits per copy. Compared with both **complete** incumbent model files, that hypothetical saving is about **365,615 B**, leaving **512,031 B** to find elsewhere. This is deliberately more generous than a realizable table budget, not a measured codec improvement. No archive or model was rebuilt.

Reproduce with `python3 -m research.tools.weight_headroom` at the repo root. It rechecks the [retained dump](transformer-weight-tables-result.md) at `build/weight-tables/original.dump` and prints JSON; an absent dump is not a zero result. `make check` compares against the saved result when the dump is present. Keep this screen separate from any future test of a different model family.
