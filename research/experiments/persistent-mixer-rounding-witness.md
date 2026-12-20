# Do the saved traces show final-mixer updates lost to rounding?

## Before measurement · 20 December 2026 UTC

`persistent-mixer-rounding-witness:7132eade1f668b73ae01b04d2c742e3de789107b21deb546d122921455ddf6cd`

Baseline `6ad308eda7b23d507fc19716f9bab62908ead434`. Keyed preflight and local analysis: `build/wt-integration/persistent-mixer-rounding-witness-VnlSmLPf`. Freeze the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`), [inputs](continuous-donor-extension-gate-inputs.json) and [source and build identity](final-mixer-cold-start-falsification-identity.json). Preserve packed11 at 3,358,588 + 96,939,482 = 100,298,070 B, versus repaired control 100,299,932 B and target 99,420,424 B. Donor payload unchanged; 877,646 B gap before options. Diagnostic only, no savings forecast.

The [initialization audit](final-mixer-cold-start-falsification.md) established one persistent row. A nonzero addition could round back to the previous float. The previous audit used grid and label traces, not weight trajectories. I expect missing operands unless there is an additional synchronized record. A step schedule or skip condition cannot count unchanged stores.

1. **5 min, stop first:** check the pinned active mixer against the cached public lead. Bind both directions to the source, build, header, dictionary pretraining, weights and invocation. Compare the actual writer, reader and saved file inventory. Require ordered layer, step and coefficient identities, old and stored weight bits and enough operands to reproduce each attempted addition. Block on missing evidence, drift or ambiguity; do not generate replacement data.
2. **5 + 5 min, only if present:** establish precision, contraction, rounding and flush semantics; verify zero start, continuity, both directions and independent native intermediate prefix (65,536 B). No historical evaluation windows or guard.
3. **12 + 3 min, only if verified:** check exact binary rational arithmetic at each deployed boundary on the same states, including both signs of zero-update, below, above and at half spacing. Require exact stored bits on four 1,024 B ranges at 0, 16384, 32768, 49152. Separate upstream zeroing, skips and schedule changes. Require at least 10,000 eligible additions each. Pass only with at least 1% unchanged nonzero additions and 0.1% of attempted absolute mass lost in at least three ranges including the last. Fail below threshold only with complete controls, otherwise block.

One integrator, no workers, 30 min maximum. Read-only Bubblewrap analysis, offline, Ryzen 7 5700X3D CPU 0, 8,500 MiB RAM, zero swap, 5 GB scratch. No codec execution, new capture, builds, scoring or changes to either program. Registration, Git and the required post-grade planner are separate from the analysis.
