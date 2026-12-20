# Does a fixed continuation vote improve the incumbent on both early windows?

## Before measurement · 20 December 2026 UTC

`postprefix-vote-residual-screen:1366271d55e07edecc081003e6e4e9865720d056257a50beea839ce8a9674396`

Baseline `e6762463751c6315f31f917bde6a8ac7a9d3b3a6`. Keyed preflight retained under `build/wt-integration/postprefix-vote-residual-screen-E9EsSmVK`. Exploratory, single arm, no retries. The [acquisition](continuous-donor-extension-gate.md) makes this a cheap way to falsify an idea that [source review](causal-multimatch-novelty-gate.md) could not resolve. A different decision is not necessarily a better prediction. I expect substantial redundancy and possible harm from shifting a confident incumbent. No savings forecast from two adjacent windows.

- **Identity (5 min).** Bind the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`) to its archived decision, local receipts, assets, original header, invocation, pretraining and both directional records. Run `research.tools.verify_extension` read-only. Require the native 65,536 B and 524,288 prefix records, 1,048,576 later records, 16,118 original settled bytes covering 15,794 required, and rejection of donor, reference and grid changes. No codec run or reacquisition.
- **Semantics (5 min).** Check the frozen vote against the [paper controls](causal-multimatch-novelty-gate.md#paper-test-does-order-matter) and source. The full eight-byte suffix selects one slot by its final two bytes. Weight up to four newest completed followers 8:4:2:1. Filter by the observed bit prefix without reranking. Insert only after byte completion; replace a colliding key. Use p = recorded grid / 65,536 and q = eligible one mass / eligible mass; r = 0.99p + 0.01q, or p exactly on abstention. No clipping, rounding or tuning. Withhold scored outcomes until fixed.
- **Replay (12 min).** One continuous pass from empty state at byte zero, MSB first. Score `[65536,131072)` and `[131072,196608)` separately; neither warm-up nor guard contributes. At each window start + 128 + 256j for j = 0…255 independently scan only completed occurrences, stopping at slot replacement. Compare followers and eligible masses for each bit. Require synthetic collision, future-label and prior paper controls.
- **Report (5 min).** Disagreement means p and q lie strictly on opposite sides of 0.5. Count eligible bytes and bits, vote corrections and spoils versus p, and incumbent loss on those disagreements. Measure the sum of log2 observed-label probability ratios r/p on **all** bits per window and per contiguous 16,384 B quarter. Cross-check by differencing losses. Positive is better; division by eight gives ideal local bytes only. With valid controls and at least 256 disagreements per window, pass only if each window gains at least eight bits with three or more positive quarters. Otherwise fail advancement. Block on fewer disagreements, failed control, nonfinite result, missing evidence or budget limit. Stop on first failed check. No corpus scaling or implementation.
- **Receipts (3 min).** Check identities and accounting. Total 30 min after registration, including preparation and checkpoints through measurement. AMD Ryzen 7 5700X3D, CPU 0, 8,500 MiB RAM, swap disabled, 5 GB added scratch. Use offline Bubblewrap under separate capped user scopes, read-only inputs. Parent handles Git and closeout outside measurement. One integrator, zero optional workers.

Keep packed11 at 3,358,588 + 96,939,482 = 100,298,070 B versus repaired 100,299,932 B and target 99,420,424 B. Two 2,903,278 B models, two 100,096 B dictionaries, compressor-only 187,694 B order, 93,768,588 B donor payload including 37 B header, framing and options unchanged. No release change or claim against the 877,646 B gap before options. A pass justifies pricing the design, not shipping it.

## Input checks

The [pinned receipts](postprefix-vote-residual-screen-inputs.json) matched the archived acquisition and its local files. The read-only verifier reproduced all four spans, 1,048,576 aligned later bits and 16,118 settled bytes against 15,794 required. It caught the donor change at offset 15,793. The prefix grader rejected a flipped last native byte and a one-bit grid rotation (first mismatch at bit zero). No codec ran. Only the continuous intermediate and the aligned pre-update grid are scoring inputs.

## Frozen interpretation before scoring

The [prior design](causal-multimatch-novelty-gate.md#paper-test-does-order-matter) fixes age weights *before* filtering. Keep duplicates and overlapping occurrences. At byte t require a completed follower strictly before t and the same eight preceding bytes. When reconstructing the slot backwards, stop at the first other full key with the same last two bytes. Empty is neutral in the earlier mixer specification, but the prescribed offline diagnostic **abstains**, so the log ratio is exactly zero. A hit at bit zero defines an eligible byte. For each bit, q uses only the followers matching all higher bits observed so far. Corrections and spoils refer to the vote q against p, not whether the tiny blend r changes the hard decision. Ties do not count; they still contribute to loss. Log probability always refers to the observed label (use complements for zero).

The [public FXCM source](https://github.com/kaitz/fx2-cmix/blob/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/models/fxcmv1.cpp#L3544-L3560) and retained `src/models/fxcmv1.cpp:3466,3555–3571` choose **one** best candidate. Both sparse routes cancel prefix mismatches (public line 1727, retained line 1738). Neither is the rank vote. The [public encoder](https://github.com/kaitz/fx2-cmix/blob/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/coder/encoder.cpp#L10-L23) matches the retained encoder byte for byte. Both retained coders split on the 16-bit grid before `Perceive`, consistent with `confidence_score.py:23–30`. This confirms the probability convention, not independence from other mixer inputs.

[Vote and independent scan](../tools/vote_screen.py) · [synthetic controls](../../tests/test_vote_screen.py). The two paper histories give final-bit one masses 4/15 and 1/15. A same-slot collision removes the old votes. Changing the last bit and later bytes cannot change the prediction for that bit or any earlier one. The scanner receives only completed bytes and uses string prefixes to reconstruct each eligible mass independently.

## One replay, two losses

[Window and quarter receipts](postprefix-vote-residual-screen-scores.json). The blend needed to save at least 8 bits in each window. It instead **cost 6.301 and 7.875 bits**. Every quarter got worse. The vote was often available, but on the bits where it took the opposite side it usually contradicted a correct incumbent.

| Intermediate bytes | `[65536,131072)` | `[131072,196608)` |
|---|---:|---:|
| Eligible bytes / 65,536 | 11,472 | 11,437 |
| Eligible bits / 524,288 | 89,967 | 89,428 |
| Strict p vs q disagreements | 734 | 828 |
| Incumbent errors corrected by q | 54 | 60 |
| Correct incumbent decisions spoiled by q | 680 | 768 |
| Incumbent loss on disagreements (bits) | 155.182121 | 166.009939 |
| Incumbent loss on all bits | 42,251.659938 | 37,423.982146 |
| Blended loss on all bits | 42,257.960934 | 37,431.856665 |
| Gain (bits, positive is better) | −6.300996 | −7.874519 |
| Ideal byte equivalent | −0.787625 | −0.984315 |

| Gain in bits per 16,384 B | Q1 | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| First window | −1.750196 | −1.192129 | −1.351143 | −2.007528 |
| Second window | −2.224058 | −2.224913 | −1.941872 | −1.483675 |

One continuous state, no guard scoring. The independent scan matched the table at all 256 sampled positions in each window, including all 2,048 bit-mass checks per window. Integer-mass log ratios and separately summed losses agreed within 1e−8 bits per quarter and window. All nine synthetic tests passed. A separate constant-stream control correctly blocked for lack of strict disagreements despite positive log gain. No scoring retry or alternate blend.

The isolated scoring command took 1.714 s wall and 1.713 s scope CPU, peaking at 45,494,272 B. The largest measured scope was input verification at 410,247,168 B. All scopes exited zero with zero swap. Local commands and outputs are pinned in the receipts. The trial used 69,632 B allocated on disk plus private temporary storage capped at 32 MiB per sequential command. These are diagnostic costs, not compressor costs.

## Decision

**[Fail the fixed blend](postprefix-vote-residual-screen-result.json).** Both windows cleared the disagreement floor but neither improved. Park this formulation. The vote alone lost 1,448 of 1,562 strict disagreements; that is not a count of decisions flipped by the blend. The all-bit log score is the deciding evidence. These are ideal costs on adjacent early data, not measured archive bytes or a rejection of every match model. The pair and gap are unchanged.

Read primary papers before spending more runs. Look for evidence that a decoder can tell **before the next bit** when a second predictor adds information beyond a strong context mixer. Require an actual comparison against a strong baseline, a source-level distinction from existing fx2 inputs, and a cheap way to falsify the mechanism on fresh data. A different fixed weight on these same windows would not resolve that question.
