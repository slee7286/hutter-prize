# Do the last four continuations add anything to fx2?

## Before review · 20 December 2026 UTC

`causal-multimatch-novelty-gate:f38e3507b2e8768b53feb997252254f1dd1376712b8bc01e90dd8b22ff480596`

Baseline `27fa9ed74df0a89a96560911a28d304c00044a54`. Local review `build/wt-integration/causal-multimatch-novelty-gate-ph75s6RW`. Exploratory source and literature review only. No implementation, codec, corpus scan, training, scheduling or external submission. One integrator, zero optional workers. One CPU, 8,500 MiB, no swap, 5 GB scratch, 30 minutes total. Keep the review independent of automated handoff operations.

1. **Identity (4 min).** Freeze the [ownership inputs](packed-eleven-release-data-ownership-inputs.json), [donor boundaries](packed-eleven-donor-boundary-audit-ranges.json), [encoder manifest](encoder-control-result.json) and [qualified capture](packed-eleven-exit-requalification-capture.json) at the baseline. Verify the retained patched tree against revision `83f2603f3f7751da5f429fd32669807eb8510494` and the independent pins. Locate both prediction and update paths. Hold the intermediate history, preprocessing, pretraining and byte position identical between arms. The 65,536-byte prefix is an identity check, not a sample for scoring.
2. **Evidence (8 min).** Read only *Adaptive Weighing of Context Models for Lossless Data Compression* and *Generalization through Memorization: Nearest Neighbor Language Models*. Compare their conditioning, baselines, resources and confounds. The only public implementation lead is `kaitz/fx2-cmix`; the local release is the control.
3. **Equivalence (9 min).** Trace long and sparse matches, counts, secondary models and all registered mixer inputs through to the decoder. Check the actual state and current prediction, not just names. Expect substantial overlap; only a distinct signal can justify another test.
4. **On paper (5 min).** One design, no variants: for an exact eight-byte suffix use the four most recent observed continuations, newest first with weights 8, 4, 2, 1, normalized over available votes. Use one 16-byte slot per final byte pair, checking the full key and replacing on collision only after observing a continuation. Start empty at the first payload prediction. Compare matched histories with the same most recent continuation but different older votes. Require single-match agreement and exclusion of future data. A different vote alone does not show incremental information or gain.
5. **Decision (4 min).** Freeze 3,358,588 + 96,939,482 = 100,298,070 B versus repaired 100,299,932 B and target 99,420,424 B. Keep two 2,903,278 B models, two 100,096 B dictionaries, compressor-only order 187,694 B and 93,768,588 B donor payload including 37 B header. Price the ideal reduction needed at hypothetical coverage levels, including both executable changes and options. Pass only for a distinct causal vote, valid controls, credible evidence to clear 877,646 B plus charges and bounded whole-process resources; this would support considering a separate benchmark only. Reject on equivalence, indistinguishable histories, noncausality or a decisive shortfall bound. Block on missing or inconsistent evidence, controls, coverage, resource headroom or any cap. No extrapolation from external retrieval gains.

## Identity and common clock

[Input check](causal-multimatch-novelty-gate-inputs.json). `research.tools.encoder_control.inputs()` matched the encoder receipt, including both binaries, source revision, full tracked diff, profile, build tools and prefix. The requalification pins and 19 retained source-file digests matched. There were no untracked additions reported under `src` or `cpp_infer`; the three patched files are listed in the receipt. The two independent span maps agreed. The authenticated header specifies 586,459,020 **intermediate bytes** and a vocabulary of 205. This is the denominator for hypothetical coverage, not the compressed payload length or the raw Wikipedia length.

In the retained source, `src/runner.cpp:839–852,904–922` creates the predictors and mirrors dictionary pretraining on the normal path. `:692–709,728–738` processes each intermediate byte most significant bit first. Both `src/coder/encoder.cpp:14–23` and `src/coder/decoder.cpp:20–31` call `Predict`, discretize, select a subinterval and then call `Perceive(bit)`. The decoder's lookahead into coded bytes is not predictor history. A vote must be fixed before the first bit of its predicted byte and may be conditioned only on the prefix decoded so far.

## Literature

[Two primary papers and the implementation lead](causal-multimatch-novelty-gate-papers.md). The useful comparison is a cache of earlier text added to an existing predictor, not a free index of the training corpus. Neither paper establishes how often several continuations disagree in this intermediate stream or whether fx2 already captures their information. That is the distinction to trace in source.

## What fx2 already does

[Source trace](causal-multimatch-novelty-gate-trace.md) · [registration cross-check](causal-multimatch-novelty-gate-registration.json). FXCM already tracks up to four match candidates but selects one winner per bit. Other inputs include order-eight bit histories, PPMd suffix frequencies and even four packed follower bytes under a shorter key. The proposed combination of exact key and rank-weighted votes is not an explicit mixer input. Whether it adds useful information beyond the existing mixture remains open.

## Paper test: does order matter?

**One frozen design.** Start with all counts zero after dictionary pretraining. Do not reset at article separators. Before byte `t`, the key is the previous eight complete intermediate bytes; abstain until available. Index by `256 × penultimate + last`. Store the full eight bytes, four followers, one valid count and three padding bytes per slot. A key mismatch or empty slot gives a neutral 0.5 bit input. On a hit, sum weights 8, 4, 2, 1 from newest to oldest for each follower. At each bit discard voters incompatible with the decoded prefix and divide the remaining one-bit mass by all remaining mass; use 0.5 if none remain. This is one ordinary clipped mixer input, never an override of the coder.

Only **after** the eighth bit, append the completed byte to the list for the saved pre-byte key, dropping the oldest on overflow. On a full-key collision replace the old slot with a singleton. Then advance the suffix. No speculative insertion, lookup by unseen continuation, RNG or search of future positions. Both programs can do this at the same boundary. This is a specification, not an implementation.

**Matched histories.** Let `K` denote the eight literal bytes `abcdefgh`. Spaces below only separate groups; the bar is the prediction boundary. All symbols are in the pinned vocabulary. Only `K` ends in `gh` in these histories. Use the same cold start and identical prior text for the baseline and proposed input within each row.

| History | Followers, newest first | Mass for x | Mass for y |
|---|---|---:|---:|
| `Kx Kx Ky Kx K` then boundary | x, y, x, x | 11/15 | 4/15 |
| `Ky Kx Kx Kx K` then boundary | x, x, x, y | 14/15 | 1/15 |

Both have three x, one y and the same last follower x. The seven shared bits of x (`01111000`) and y (`01111001`) give the same prediction. At the final bit the proposed probability of one differs by 1/5. Independently, the only y moved from second-newest to oldest: its weight fell from 4 to 1 while total mass stayed 15. This distinguishes the vote from both an unweighted histogram and the last follower, **not** from every fx2 prediction.

- **Single occurrence:** `Kx K` has one earlier start with an observed follower. Its entire mass is on x, just as for a last-follower rule. No disagreement signal. If a decoded prefix rules out x, the vote abstains.
- **Future exclusion:** `K | x Ky` and `K | y Kx` have the same empty set of completed followers before the bar. A start `s` is eligible only when `s + 8 < t`; the current start has equality and every later start fails. Both inputs are neutral. Neither the current target nor the later match can break the tie.

**Countercheck against existing information.** In the clean rows `ind2` can already hold `xxyx` versus `yxxx` in its four-byte state. An order-sensitive input is therefore not by itself evidence of novelty. Conversely, insert four `Dx` groups before the final `K` in both rows, where `D` is `abcdefh(`. The last four bytes `efgh` and `efh(` give the same `ind2` key, 10,123,816: the penultimate byte increased by one and the last decreased by 64 in a base-64 rolling code modulo 2²⁴. The `h` inside D follows `f`, not `g`. The four D followers leave `xxxx` for that shorter key in both rows. Their full-key slots are different (`gh` = 26,472; `h(` = 26,664), so the proposed votes above survive. This refutes exact equivalence to that one stored history. Other states, including PPMd and the learned mixer, can still distinguish the rows. No live probabilities were read.

## How large would the effect have to be?

[Requirements and capture receipts](causal-multimatch-novelty-gate-requirements.json). Let C be incremental charged bytes: changes to **both** executables plus required options and any extra assets or framing, counted once. The ideal screening threshold is `8 × (100,298,070 − 99,420,424 + C) = 7,021,168 + 8C` bits saved. With a fixed header the donor body is 93,768,551 B. Saving the required ideal bits would not itself prove the final coded length.

Suppose all net benefit comes from N affected intermediate bytes and no loss occurs elsewhere. Divide the threshold by N for the required mean reduction in summed bit loss per affected byte. The second column rounds down hypothetical coverage times the **number of decoded symbols specified by the header** (586,459,020). The extra 8,192 B example is a sensitivity check, not a size forecast.

| Hypothetical coverage | Affected bytes | Bits per affected byte, C = 0 | C = 8,192 B |
|---:|---:|---:|---:|
| 100% | 586,459,020 | 0.01197 | 0.01208 |
| 10% | 58,645,902 | 0.11972 | 0.12084 |
| 1% | 5,864,590 | 1.19721 | 1.20839 |
| 0.1% | 586,459 | 11.97214 | 12.08389 |

At one decisive bit per affected byte these are also bits per such bit prediction. A wrong, confident baseline can lose more than one bit per prediction. None of these rows is a measured frequency or an impossibility proof. A key hit is not necessarily a disagreement, much less a correct improvement over fx2. Adaptive weights can also change predictions elsewhere; those losses must be charged.

**Memory per running program.** The fixed table is 65,536 × 16 = 1,048,576 B. One more first-layer float weight in each of 23 mixers, up to 10,000 contexts plus one fallback apiece (`src/mixer/mixer.cpp:18–38`, `mixer.h:10–16`), adds up to 920,092 B of weight data at four bytes per float. The 1,968,668 B subtotal excludes allocation rounding, temporary vectors, input buffers and other bookkeeping. No table needs to ship. The [qualified prefix scope](packed-eleven-exit-requalification-capture.json) peaked at 5,608,226,816 B; even adding the subtotal only describes a 5,610,195,484 B **prefix scenario**, not a full bound. The incumbent maps a 14,000 MiB PPMd area (`src/predictor.cpp:301–303`, `src/models/ppmd.cpp:33,140–167,1381–1403`); logical length is not residency or allocated disk. Neither full peak under 8,500 MiB nor 5 GB of scratch is established.

## Decision

[Blocked, not rejected](causal-multimatch-novelty-gate-result.json). The expected overlap is real, but there is a specific difference and both paper controls hold. Nothing establishes that the gain is impossible. Conversely neither paper supplies the missing conditional gain or coverage on this transformed stream, and the prefix cannot settle resource compliance. Do not advance to implementation. The retained pair is unchanged, 877,646 B over target before options. No savings were measured.

The next useful question is local: is there an authenticated, sufficiently broad intermediate history with aligned baseline losses and credible resource evidence? Distinguish a repeated suffix, multiple retained followers, actual disagreement after collisions and eviction, and residual loss on those bits. A small fixture can check bookkeeping but not represent the corpus. Do not treat the borrowed compressed payload as decoded symbols. Keep tuning and evaluation separate if a later diagnostic is authorized.

The read-only identity and registration checks peaked at 207,589,376 B and 11,550,720 B respectively on CPU 0. Exact commands and the discarded capacity assertion are retained locally. Poppler extracted the six- and thirteen-page PDFs when the optional Python PDF dependency was unavailable; the cited passages were checked against the text. The local trial occupied 1,032,192 B (`du -sB1`). These figures describe this review, not the compressor. Parent usage and whole-review peak memory are unknown.
