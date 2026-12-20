# Do the saved traces show final-mixer updates lost to rounding?

## Before measurement · 20 December 2026 UTC

`persistent-mixer-rounding-witness:7132eade1f668b73ae01b04d2c742e3de789107b21deb546d122921455ddf6cd`

Baseline `6ad308eda7b23d507fc19716f9bab62908ead434`. Keyed preflight and local analysis: `build/wt-integration/persistent-mixer-rounding-witness-VnlSmLPf`. Freeze the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`), [inputs](continuous-donor-extension-gate-inputs.json) and [source and build identity](final-mixer-cold-start-falsification-identity.json). Preserve packed11 at 3,358,588 + 96,939,482 = 100,298,070 B, versus repaired control 100,299,932 B and target 99,420,424 B. Donor payload unchanged; 877,646 B gap before options. Diagnostic only, no savings forecast.

The [initialization audit](final-mixer-cold-start-falsification.md) established one persistent row. A nonzero addition could round back to the previous float. The previous audit used grid and label traces, not weight trajectories. I expect missing operands unless there is an additional synchronized record. A step schedule or skip condition cannot count unchanged stores.

1. **5 min, stop first:** check the pinned active mixer against the cached public lead. Bind both directions to the source, build, header, dictionary pretraining, weights and invocation. Compare the actual writer, reader and saved file inventory. Require ordered layer, step and coefficient identities, old and stored weight bits and enough operands to reproduce each attempted addition. Block on missing evidence, drift or ambiguity; do not generate replacement data.
2. **5 + 5 min, only if present:** establish precision, contraction, rounding and flush semantics; verify zero start, continuity, both directions and independent native intermediate prefix (65,536 B). No historical evaluation windows or guard.
3. **12 + 3 min, only if verified:** check exact binary rational arithmetic at each deployed boundary on the same states, including both signs of zero-update, below, above and at half spacing. Require exact stored bits on four 1,024 B ranges at 0, 16384, 32768, 49152. Separate upstream zeroing, skips and schedule changes. Require at least 10,000 eligible additions each. Pass only with at least 1% unchanged nonzero additions and 0.1% of attempted absolute mass lost in at least three ranges including the last. Fail below threshold only with complete controls, otherwise block.

One integrator, no workers, 30 min maximum. Read-only Bubblewrap analysis, offline, Ryzen 7 5700X3D CPU 0, 8,500 MiB RAM, zero swap, 5 GB scratch. No codec execution, new capture, builds, scoring or changes to either program. Registration, Git and the required post-grade planner are separate from the analysis.

## What the archive contains

The [schema check](persistent-mixer-rounding-witness-schema.json) matched the retained pair and inputs using `research.tools.encoder_control.inputs()`, both original command tails and receipts, build files and modified sources. Of 121 tracked C++ files and headers, only the runner and the two coder source/header pairs differ between the retained and diagnostic trees. The captured `src/runner.cpp:973–1004` reads the original header, loads `.tfweights` and pretrains on `.dict` before dispatch. Encoding consumes existing preprocessed `history`; the decoder starts from `stream`. The transformer file is an input, not a log of the online mixer.

The cached [upstream update](https://github.com/kaitz/fx2-cmix/blob/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/mixer/mixer.cpp#L61-L89) and header match the captured mixer byte for byte. The small-update return at line 75 requires extra inputs. The sole final mixer receives the layer size before insertion, zero (`src/predictor.cpp:286–288,421` in the capture). It reaches the float vector subtraction at `src/mixer/mixer.cpp:82`. Reaching it does not tell us the stored result.

In both `src/coder/encoder.cpp:23–25` and `src/coder/decoder.cpp:33–35`, `Observe` runs **before** `Perceive`, which calls the final update at `src/predictor.cpp:662–664`. The writer (`src/runner.cpp:951–970`) and [outside reader](../tools/donor_extension.py#L8) agree on all seven bytes: four for bit index, two for final probability grid and one for the observed label. The two prefix digests matched the original 524,288 rows (3,670,016 B per direction). Full record files were checked by length only. No windows or guard were scored.

The complete output inventories match their receipts. `counts` holds byte boundaries, `body` or `restored` the stream, and the phase logs contain isolation, pretraining progress and model information. No side file supplies weight bits or attempted updates. The index locates an event, not its operands. A repeated grid is compatible with different weight vectors, and even an unchanged weight could have received an exact zero rather than a lost nonzero update. Neither inference identifies rounding.

## Decision

**[Blocked at step 1](persistent-mixer-rounding-witness-result.json), not a negative result on precision.** Neither direction records the old and new coefficient bits, the operands of the actual update, or a per-coefficient layer and step record. No arithmetic reconstruction, continuity check, synthetic cases or range diagnostics followed. Eligible updates, lost mass and byte savings are unknown, not zero. The preliminary metadata inspection treated `source_files` as a sequence; it is a count. The completed check compared the tracked file count to that integer and the source differences to the pinned list.

The stop decision took 122 s of the 300 s gate. The local trial used 28,672 allocated bytes, including `check.py`, `command.json` and `preflight.json`. The schema receipt gives the final verifier's scope reading, not a combined peak. No codec ran. Reopen only with synchronized operand records and pinned arithmetic. First look for a distinct causal mechanism with controlled compression evidence on a continuous stream; do not infer a gain from possible rounding.
