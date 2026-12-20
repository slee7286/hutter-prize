# Can recent relative loss tell fx2 which expert to trust?

## Before measurement · 20 December 2026 UTC

`relative-regret-signal-audit:579e658258f4bc9f3bef1e76ae8b1ab4b529696242605961411eecd283161922`

Exploratory, read-only. Baseline `232c4376726809dbd4ce1d57e05183196b053e6a`. Keyed preflight and local evidence: `build/wt-integration/relative-regret-signal-audit-KZBNnpDv`. One integrator, no optional workers. The [fixed vote](postprefix-vote-residual-screen.md) lost in every quarter. Instead of changing the weight, ask whether two existing expert outputs (PPMd and the transformer, if available separately) can select a mixer context using only their relative performance on the last 256 completed bits. Shared inputs do not imply independent errors. I expect adaptation to overlap this idea and direct experimental evidence to be scarce.

Freeze the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`) and [inputs](continuous-donor-extension-gate-inputs.json), including donor, original header, preprocessing, pretraining, weights, invocation and source manifest. Retain the 3,358,588 B + 96,939,482 B packed11 pair (100,298,070 B), repaired comparator 100,299,932 B and target 99,420,424 B before options. No estimate against the 877,646 B gap. Prefix and scored intermediate bytes through offset 196,607 are historical; exclude the guard ending at 200,704 exclusive. No implementation, build, codec, acquisition, scoring, retuning or full replay.

Time limits from registration: 30 minutes total on Ryzen 7 5700X3D. Bind local analysis commands to CPU 0 under a user scope with 8,500 MiB, no swap, 5 GB additional scratch maximum. Keep public retrieval, repository checks and closeout separate from codec work; zero codec phases. Stop at a failed prerequisite; do not proceed to evaluation.

1. **8 min:** rehash against the pinned inputs, compare the public lead, trace expert outputs forward to final prediction and backward from each coder. Identify prior-error signals, updates and prediction order.
2. **10 min:** inspect primary methods and results, including the Nacrith lead. At most 12 targeted search queries. Seek a strong-mixer comparison isolating the rolling signed loss difference as context. Reject rankings, snippets, extra experts, capacity changes and recalibration as substitutes. Record missing evidence and inaccessible leads.
3. **7 min:** check for equivalent conditioning and bound a deterministic design on paper, separating history, counters, mixer state and duplicated program costs. Unknown binary costs stay unknown.
4. **5 min:** record the decision and a prospective three-arm test on fresh windows only. A pass needs a positive matched primary comparison, distinct decoder-available causal inputs with no extra inference, at most 1 MiB added state per direction and no history transmission. Reject on existing equivalent conditioning, required future information or a directly matched nonpositive result. Otherwise block on missing evidence, unverifiable pins or ordering, or an unbounded design. Even a pass only admits a separate feasibility decision.

## Two predictions, but not two independent models

The [source checks](relative-regret-signal-audit-source.json) matched the release revision, binary diff, profile, tools, 121-file manifest, both programs, donor archive and payload, original 37-byte header (586,459,020 intermediate bytes, 205 symbols), dictionary and model. Reproduce with `research.tools.encoder_control.inputs()` and the sorted JSON digest of the tracked C++ path-to-size-and-digest map in the [prior source check](causal-multimatch-novelty-gate-inputs.json). The first comparison conflated two stages. The release runner is 44,074 B. Reconstructing `encoder-control.patch` in memory produces the pinned 45,831 B runner; the inputs' `harness` identifies that patch, not the separate `donor-extension.patch`. Both patches and all other capture tools matched. No source was changed.

The public lead is **not** the predictor we run: its `predictor.cpp:131–132` constructs an LSTM.[1]
Both uninstrumented coder files do match the public revision byte for byte.[2][3]
Locations below refer to the retained derivative under `src/`, not the upstream predictor.

### Independent paths to the same observation

- **Encoder:** `runner.cpp:1046–1072,789–795,838–852,704–710` selects `-e`, reorders, applies phda9 and cmix preprocessing, supplies `.dict` and `.tfweights`, pretrains, then consumes each intermediate byte high bit first. `coder/encoder.cpp:10–23` calls `Predict` without a label, maps to unsigned `1 + 65534p`, splits the range, takes the supplied branch and only then calls `Perceive`.
- **Decoder:** `runner.cpp:1001–1014,904–922,732–740` takes the no-argument archive path with the same assets and dictionary training. `coder/decoder.cpp:3–7,16–38` preloads four bytes, gets the same grid prediction, reconstructs the bit by comparing its code register to the split and only then supplies the label. Renormalization follows. The predictor never reads that register.
- **Capture cross-check:** independently inspected both retained command tails (`./codec encode`, `./codec decode`), mount digests and the two coder call sequences. `research/tools/encoder-control.patch` supplies dictionary training; `research/tools/donor-extension.patch` preserves the full header and inserts observations immediately before `Perceive` on both paths. The encoder consumes the intermediate history instead of preprocessing again. Prior matching final grids do not prove equality of the two hidden expert traces; no new records were obtained.

### Forward trace and feedback inventory

1. `predictor.cpp:224–258,301–303,377–383,717–772` selects order-25 PPMd and the transformer with an LSTM-free byte mixer. Dictionary pretraining updates the other models, not these two, the outer mixers or the proposed history. Exclude external probability playback and single-model modes.
2. **A** is the current PPMd bit probability (`predictor.cpp:479–480`). **B** is the cached `byte_mixer_output` (`:426–427,482–486,710–713`). At startup B is literally zero, not an inferred prediction. Thereafter it is prepared *after the previous bit*, not from the current label. `models/byte-model.cpp:5–44` divides high-half mass by remaining mass (neutral on empty), tracks the most probable byte, and narrows on observation. Capture the two raw scalars before stretching; no extra inference.
3. On a completed byte, `models/ppmd.cpp:1381–1390` updates counts and prepares the next distribution. `predictor.cpp:546–588,690–714` feeds its half-rounded prior and the completed token into the transformer. Across a piece boundary the rounded prior itself is used instead. Outputs are floored and installed by `mixer/byte-mixer.cpp:22–33`. Shared prior and fallback can make the two forecasts redundant. `predictor.cpp:590–618,673` logs cumulative normalized **byte** loss in nats for B alone; it prints an average, not a mixer context.
4. `predictor.cpp:263–290,385–425,436–506` and the [port census](causal-multimatch-novelty-gate-registration.json) put A and B last among 461 inputs. `mixer/mixer-input.cpp:11–30` clips and stretches. Each of 23 sequential first-layer mixers also sees the earlier mixer outputs. Selectors use byte, prefix, structural and match history (`context-manager.cpp:73–156,170–219`) or the current mean of the last FXCM port and B, **not** A versus B. The single constant-context second layer sees the 23 outputs plus those same two auxiliary ports. Logistic conversion and secondary estimation follow; exact B = 0 or 1 overrides the return value.
5. `predictor.cpp:640–715` first updates constituent models and bit ranges, then outer mixers and secondary estimation before moving the context manager. `mixer/mixer.cpp:18–83` learns context-specific weights from each mixer's own probability minus the bit, using a step-dependent rate, a small-update skip and fallback for unseen contexts at the map cap. `mixer/sse.cpp:53–62,172–178,245–327` adapts two probability maps and two interpolation weights using labels and residuals of the local mixtures; selectors use confidence, prefix and character history. Even an override passes through the learning path.
6. `models/fxcmv1.cpp:4671–4686,4690–4765,4812–4834` consumes the discretized B and most likely remaining byte via `lstmpr` and `lstmex`. Its twelve internal mixers train on clipped, thresholded errors (`:548–555`). The low bits of `fails` help choose a mixer context, change update thresholds and route probability adjustments. `failcount` counts recent threshold crossings; `failz` uses a separate threshold of 848. These track the previous **FXCM** prediction against the observed bit, not the two expert losses. State maps learn from local outcomes (`:619–661`); failed matches also alter candidate priority (`:3409–3464`).
7. The other adaptive inputs learn bracket outcomes by distance, direct and indirect bit residuals, or match correctness by length (`models/bracket.cpp:13–59`, `direct.cpp:20–28`, `indirect.h:47–64`, `match.cpp:23–45`). None receives both A and B as loss histories. This is a static data-flow finding, not a claim that adaptive weights cannot approximate the same decisions.

## What the papers isolate

The [primary evidence review](relative-regret-signal-audit-papers.md) found a close mathematical analogue in cumulative likelihood weighting and a strong PAQ comparison of second-layer optimizers. Neither tests the extra context. No matched comparison in either direction was identified in the bounded search. This is a missing prerequisite, not a zero effect. Stop short of any new data or evaluation.

## Is the signal already there? What would it cost?

The distinction is **which expert was more surprised**, not whether the mixture was surprised. Holding a mixture probability fixed while swapping A and B can reverse their relative losses. A single mixture error cannot distinguish those cases. The outer gradient does contain each input multiplied by an error, so it can learn related behavior. But neither its update nor the FXCM flags subtract the contribution exactly 256 bits old. Tracing all outer selectors back to their writers and the transformer loss counter forward to its print site found no explicit equivalent. This does not establish new predictive information.

One bounded design, on paper only:

- Define D before bit t as the sum of A's base-two losses minus B's on the preceding 256 completed **coded** bits. Use the sign of D as a three-way context. Map each raw forecast separately with `coder/encoder.cpp:10–12` (not the 4094 multiplier at `predictor.cpp:369–371`). Require finite values in the unit interval. For grid g, the observed integer mass is g for one and 65536 − g for zero. Include startup's literal cached B and piece fallbacks; use the tie context until 256 labels, then slide continuously. Neither pretraining nor future labels enter the history.
- No floating log or lookup table is necessary for this context. D equals log2(product of B masses / product of A masses); the denominators cancel. Compare the two positive integer products exactly. Start each at one. Save the current grids, select and **latch** the row before the split. Train that row on the revealed label before replacing it for the next prediction. When full, divide out the oldest factors exactly (require zero remainder), then multiply in the new ones. Never multiply first at full capacity. Each product is below 2^4096. With 32-bit limbs, a carry or long-division remainder below 65,535 makes the widest intermediate at most 281,470,681,743,359, safe in unsigned 64 bits.
- Leave all existing expert and mixer inputs in place. Add one two-input correction to the second-layer logit before the sigmoid (`predictor.cpp:497–502`). Use the existing stretched A and B ports and zero-initialized weights. Train only the selected pair by subtracting 0.0003 times the combined pre-SSE probability error times the corresponding input; retain incumbent learner updates, SSE and override rules. Use the same pinned floating arithmetic and operation order in both directions; require trace equality, not a portability assumption. This is a context, not a hard switch to the last winner.

| Extra fixed storage per direction | Bytes |
|---|---:|
| 256 pairs of unsigned 16-bit observed masses | 1,024 |
| Two products, each 128 unsigned 32-bit limbs | 1,024 |
| Four 32-bit words for cursor, fill, latched row and packed pending grids | 16 |
| Three rows of two 32-bit weights, no hash map | 24 |
| Allowance for scalar temporaries and saved update values | 64 |
| **Specified working storage** | **2,152** |

This is below 1 MiB, not a compiled memory or throughput result. The ring reconstructs identically from the stream; no predictor history or new model needs transmission. The straightforward fixed-width version would visit 512 limbs per full update plus up to 128 for comparison. At the header's 4,691,672,160 bits that could mean 1,201,068,007,424 limb division steps after warm-up. A small buffer does **not** make this cheap. No speed claim or full replay follows. Reprice packed compressor and self-extractor separately: both must carry the logic. Their compressed program deltas, any options, stack overhead, actual payload change and net saving are unknown. Do not charge runtime state as archive bytes or count unknown code as free.

## Decision and a test only if reopened

**[Blocked](relative-regret-signal-audit-result.json), not refuted.** Both forecasts are available before the bit. No equivalent selector was found, and the state fits on paper. But none of the nine works isolates what the context adds to a strong mixer. That was a required condition, not an invitation to substitute a new run. Keep packed11 unchanged. Require a matched primary comparison and a credible per-bit time budget to reconsider. For a different direction, review second-layer adaptation with initialization held fixed before paying for new data.

If separately justified and authorized, compare (i) unchanged packed11, (ii) the correction above with all three rows allocated, the same history arithmetic and a constant tie selector, and (iii) the identical correction selected by the sign of D. Only routing differs between ii and iii. Report row occupancy: equal allocated capacity need not mean equal use. Freeze the build, options, header, dictionary training, preprocessing, arithmetic grid and initial state. Maintain continuous history from byte zero. No tuning.

Reserve intermediate windows `[200704,266240)` and `[266240,331776)` prospectively; require proof of non-use or stop. Before scoring, require an independent native donor reference through both windows and an unchanged control matching settled donor bytes through decoder lookahead. For each arm, encode without the donor body and decode separately from a fresh start. Both paths must match the reference bytes and agree exactly with each other on bit positions, labels, expert grids, selected rows where present and that arm’s pre-update final grid. Block on drift, leakage, failed alignment or resource limits. Require lower total base-two log loss against **both** controls in each window and in the same six or more of the eight contiguous 16,384 B quarters. This would screen predictive value, not establish a smaller release.

The identity and direction checks peaked at 207,745,024 B and 203,677,696 B respectively, both with zero swap. The local trial occupied 29,552,640 B. Overall peak and parent and search costs are unknown. No optional workers, acquisition, implementation, scoring or codec runs. Planner usage is recorded separately.

## Sources

[1] https://raw.githubusercontent.com/kaitz/fx2-cmix/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/predictor.cpp
[2] https://raw.githubusercontent.com/kaitz/fx2-cmix/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/coder/encoder.cpp
[3] https://raw.githubusercontent.com/kaitz/fx2-cmix/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/coder/decoder.cpp
