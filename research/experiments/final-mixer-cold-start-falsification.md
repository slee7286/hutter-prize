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
