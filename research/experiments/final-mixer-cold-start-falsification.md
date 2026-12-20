# Does the final mixer have a cold start worth shrinking?

## Before measurement · 20 December 2026 UTC

`final-mixer-cold-start-falsification:ea99c57290eb97e4154eda4789321b82228905e6f8867d88773ccd32bf4de560`

Baseline `943963d9ec71fdc2be2756cee3780eda01b9b5c4`. Keyed preflight and local receipts: `build/wt-integration/final-mixer-cold-start-falsification-WNu1Tea6`. The [PAQ8 comparison](second-layer-update-confound-gate.md) motivates a reduction in existing initial logit contributions, not copying a stored integer or changing the update. I expect at most one start on this stream. A recurring, demonstrably non-neutral contribution reaching the coder would change that view. No byte forecast.

Freeze the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`) and [input pins](continuous-donor-extension-gate-inputs.json) including build, donor, original 37 B header, invocation, preprocessing, dictionary pretraining and weights. Keep packed11 at 3,358,588 + 96,939,482 = 100,298,070 B before options, repaired control 100,299,932 B and target 99,420,424 B. Preserve all components. The native 65,536 B intermediate prefix and 200,704 B capture are provenance only. Do not score old windows or use the guard.

One offline source audit, one integrator, no optional workers. Ryzen 7 5700X3D, CPU 0, 8,500 MiB, zero swap, 5 GB extra scratch. Use a read-only Bubblewrap checkout with a private network namespace for analysis commands; use only local pins for the public lead. No source edits, builds, acquisition, codec phases, scoring or full run. Registration, Git checkpoints and the required post-grade search are administrative steps outside the offline analysis.

1. **4 min:** authenticate the retained build, source manifest and donor invocation against independent records. Stop on drift.
2. **8 min:** trace the active prediction backward, accounting for each of 25 inputs, effective scale, bias, weight storage, arithmetic and output conversions.
3. **8 min:** trace state forward from construction through pretraining, first use and reuse in both directions. Count fresh entries on a continuous stream, not across processes or windows.
4. **6 min:** cross-check from the other endpoint and native provenance. Compare with a zero-contribution reference, fixing all other inputs, bias, state and conversions. Use reachable values or a proof covering all admissible inputs, not invented traces.
5. **4 min:** pass only if both directions agree, a reachable difference survives quantization and there are at least two fresh entries per continuous stream. Reject a neutral or overwritten start. If there is just one start, reject recurrence, not the possibility of a persistent learned effect. Block at unresolved identities, build paths, state, provenance, reachability or limits. Do not test the opposite intervention.

## Control identity

The [offline checks](final-mixer-cold-start-falsification-identity.json) matched `research.tools.encoder_control.inputs()`, 14 linked receipts and the [previous source pins](relative-regret-signal-audit-source.json). We checked the original runner, reconstructed the first diagnostic patch in memory, then matched the retained capture tree to the second-stage source hashes and build log. Of 121 tracked C++ sources and headers, only `runner.cpp` and the two coder source/header pairs differ between the release and capture. **No mixer or predictor file differs.** The cached upstream coder sources match the release, but the upstream predictor does not. Use the derivative, not the search lead.

The retained compile line uses Clang 17, C++17, `prof_use`, seed 923, update limit 3000, x86-64-v3, fast floating point and `-mrecip=none` for the mixer and predictor. The donor, payload and 37 B header match. Both archived command tails (`./codec encode`, `./codec decode`) and input mounts agree with their original receipts, including dictionary, weights and native prefix. No observations were acquired. Locations below are relative to the retained `src/`, except where explicitly marked as capture code.

## Backward trace: which weights reach the split?

`coder/encoder.cpp:10–23` truncates `1 + 65534*p` to unsigned before splitting the range at 16-bit precision. In the full path `predictor.cpp:482–505`, an exact 0 or 1 in the **raw** byte-mixer cache overrides the result after logistic and secondary symbol estimation (SSE). Otherwise the coder gets SSE's result. The final mixer here is `mixer_1_[0]`, not either of the two subsequent calibration mixers.

Read `predictor.cpp:193,263–290,385–423,436–500`, `predictor.h:150–157` and `mixer/mixer-input.cpp:3–31` together. The 461 primary predictions comprise bracket, FXCM, direct, match, indirect nonstationary, indirect run, PPMd and byte mixer in widths 1, 431, 1, 10, 15, 1, 1, 1 (cross-check: [port census](causal-multimatch-novelty-gate-registration.json)). For a probability, clip to `[1e-4,1−1e-4]`, then apply T: truncate `p*100001`, clamp the index to 0…100000 and look up `ln(t/(1−t))` at `t=(index+0.5)/100001` with float operands. C clips an already stretched value to `[T(0),T(1)]` without a second logit (`mixer/sigmoid.cpp:5–29`). Both endpoints are finite.

| Final index | Input in order | Fresh logit coefficient per unit of that input |
|---|---|---:|
| 0–5 | C of outputs for mx9, mx10, mx11, mx12, mx13, mxx | 0 each |
| 6–11 | `recent_bytes_[2]`, `line_break_`, `longest_match_`, mx19cxt, `auxiliary_context_`, mx18 (same C) | 0 each |
| 12–17 | mx7, wordscxt, b2streamcxt, mx5, mx6, b3streamcxt (same C) | 0 each |
| 18–22 | mx8, mx17, mx16, mx14, mx15 (same C) | 0 each |
| 23 | C of the last FXCM primary logit, not the average | 0 |
| 24 | C of the cached byte-mixer primary logit, not PPMd | 0 |

Layer-zero mixer i also gets the first i clipped outputs as extra inputs. The final mixer gets **no** extras: `AddMixer` passes that layer's size before insertion. The auxiliary average chooses one first-layer context. Neither that average nor the 0.5 input resize fill is a bias; all 25 slots are written.

`mixer/mixer.h:9–17,29–38` constructs both `std::valarray<float>` vectors by size, hence value-initialized floats (zero, C++17 [valarray.cons]). Local corroboration only, not a historical header pin: `/usr/include/c++/15/valarray:629–631` calls `bits/valarray_array.h:67–77`, zeroing trivial elements. `mixer/mixer.cpp:9–59` uses the same constructor on insertion and for the fallback. `Mix` starts two float sums at zero, **overwrites** the constructor's `p_=0.5` with the main sum, then adds the extra sum. No intercept, shift, fixed-point weight conversion or final-logit rounding step. The coefficient of each stretched input is its stored float weight at scale 1, not the [PAQ8L NOASM](second-layer-update-confound-gate.md) nominal 1/65536. The 0.0003 is for later learning. For every legal finite vector, all fresh products and their sum are exactly zero, even with contraction or reassociation. This argument does not model invalid NaNs or infinities.

Logistic uses `1/(1+exp(−z))`, not `FastLogistic`. `mixer/sse.cpp:312–324` takes integer `1+(1−logistic(z))*32766`, hence 16384 at z=0, then returns float `1−(M_Estimate(code)−1)/32766.0`. Keep that same stateful map on both sides: the two table interpolations shift by 15, extrapolations by 13, and mix corrections round signed magnitudes before shifting by 15; the latter two operations clamp to 1…32767 (`:21–51,109–142,154–169,224–235,243–289`). Its nonzero initial weights (`:157–159,195,202`) are not among the 25 coefficients. Equal inputs and state mean equal results through each lookup, clip and rounding, not necessarily an emitted 50% probability.
