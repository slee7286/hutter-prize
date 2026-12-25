# Experiment ledger

[Current decision and gap](../README.md) · [Next test](../next.md) · [Completed plans and search decisions](archive/README.md) · [Start a trial](../examples/trial.md)

Positive savings mean fewer bytes. **Asset** means a complete object before integration. **Pair** means two weighed programs with the same borrowed compressed corpus stream. **Replay** requires actual execution on the named corpus. These columns are not interchangeable.

## How the current pair was assembled

| Change and evidence | Measured pair (B) | Saving vs preceding row (B) | What passed |
|---|---:|---:|---|
| [Initial matched rebuild](transformer-integration-packages.json) | 100,402,174 | — | Control, not the July award binary or the August portable release |
| [Static weights](transformer-weight-tables-result.md) → [integrated loader](transformer-weight-integration-result.md) | 100,350,152 | 52,022 | Whole model and synthetic predictor; includes both copies of the loader |
| [LZMA executable packing](packing-and-order.md) | 100,312,800 | 37,352 | Same unpacked core; short round trip |
| [Descending-run order labels](label-integration-result.json) | 100,299,932 | 12,868 | Order exact; native startup **blocked** on dictionary |
| [Fresh dictionary](dictionary-repair.md) → [native recheck](native-gate-baseline.json) | 100,299,932 | 0 | Different bytes at equal length; compatibility repair, not savings |
| [11-bit side tables](packed11.md) | **100,298,070** | **1,862** | Matched control, whole-model equivalence and bounded native checks |

The on-disk difference from the first row is 104,104 B. This is not a saving against a fully verified codec. Do not add the 52,806 B raw model saving to the 52,022 B integrated saving or count the difference from the published award as another experiment.

**Which 100,299,932 B pair?** The label-only pair and the repaired pair have identical file lengths but different contents in both programs. Identify the repaired files by `cmix` and `archive9` in the [original repair receipt](dictionary-repaired-pair-result.json). Use the [later verification](native-gate-baseline.json) for their native verdict. Neither a matching total nor the packed core alone identifies the repaired programs.

**Why the native reference changed.** [Explicit-mode comparisons](transformer-donor-prefix.md) agreed with each other. [Adding a `.dict` alias](dictionary-repair.md) changed the result at offset 6. The [initial search](native-prefix-reference.md) did not resolve which was right. An [independently qualified host](hosted-native-prefix.md) then captured the unmodified donor's normal startup before local comparison. Its bytes matched native, not the explicit control. Keep both histories; only the qualified reference grades normal startup.

## Predictor diagnostics

[Encoder control](encoder-control.md) · [receipt](encoder-control-result.json) — **blocked**. Both fresh encodes matched 5,830 settled donor bytes, both negative controls behaved as expected and the inverse was exact. The first encoder's exit was not recorded. Do not qualify the fixture or tune on this evidence alone.

[Exit requalification](packed-eleven-exit-requalification.md) · [receipt](packed-eleven-exit-requalification-result.json) — **pass on this prefix only**. The retained repeat and one new encode had confirmed zero exits and identical 5,831-byte bodies. Both matched all 5,830 settled donor bytes. The retained inverse reproduced the 65,536 intermediate bytes. No new package or saving was measured.

[Confidence screen](packed-eleven-confidence-screen.md) · [grade](packed-eleven-confidence-screen-result.json) — **reject this sharpening**. Both byte controls passed. Signed ideal savings were +0.132 B then −0.842 B, or −0.710 B overall, not the required +52 B. No changed stream or charged saving.

[Donor boundary audit](packed-eleven-donor-boundary-audit.md) · [grade](packed-eleven-donor-boundary-audit-result.json) — **pass**. Both research archives inherited all 93,768,588 donor payload bytes. Two independent maps agree. The existing 1,862 B advantage comes from 1,942 B less model data minus 80 B more code, not better corpus compression.

[Release-data ownership](packed-eleven-release-data-ownership.md) · [grade](packed-eleven-release-data-ownership-result.json) — **pass**. Independent readers and assembly agree. Both programs require their own model and dictionary; the compressor alone needs the order stream. Reject simple deletion. No new saving.

[Causal weight context](packed-eleven-causal-weight-context-screen.md) · [grade](packed-eleven-causal-weight-context-screen-result.json) — **reject**. Both models restored all 434 tensors. Conditioning on a previous zero added 794 B per copy versus the simpler adaptive control. The control saved 805 B per copy versus packed11 before integration, far below the target.

[Checkpoint replay](packed-eleven-checkpoint-replay-gate.md) · [grade](packed-eleven-checkpoint-replay-gate-result.json) — **reject**. The extractor needs the model before it can recover the training data. All 434 export entries match structurally, but the documented update needs GPUs and the two literal starting files cost 47,698,302 B against a 4,928,910 B budget.

[Exact tensor reuse](packed-eleven-exact-tensor-reuse-census.md) · [grade](packed-eleven-exact-tensor-reuse-census-result.json) — **reject**. Both readers recovered 434 entries and detected both controls. Only 43 BF16 scales repeat per model. The unchanged matrices alone limit combined savings to at most 271,056 B with free references, against 877,646 B needed. No release saving measured.

[Causal multi-match review](causal-multimatch-novelty-gate.md) · [grade](causal-multimatch-novelty-gate-result.json) — **blocked**. FXCM selects one of up to four candidates. Voting differed on matched histories and passed both paper controls, but the literature does not establish useful coverage, incremental gain over fx2 or full resource headroom. No codec run.

[Intermediate evidence audit](fx2-intermediate-evidence-readiness-gate.md) · [grade](fx2-intermediate-evidence-readiness-gate-result.json) — **not ready**. All 524,288 prefix probabilities checked out and both negative controls were detected. Neither of the two required later windows was retained. Prefix resource margins do not establish whole-workload headroom. No codec run.

[Continuous donor extension](continuous-donor-extension-gate.md) · [grade](continuous-donor-extension-gate-result.json) — **pass for acquisition**. Both later windows aligned on 1,048,576 bits. The isolated encoder matched 16,118 original body bytes without flushing, covering all 15,794 required. Early diagnostic only; no compression gain measured.

[Post-prefix vote screen](postprefix-vote-residual-screen.md) · [grade](postprefix-vote-residual-screen-result.json) — **fail**. The fixed 1% blend cost 6.301 and 7.875 ideal bits on the two checked windows. No quarter improved. Both disagreement floors and all controls passed. No codec run or release change.

[Relative loss as a mixer context](relative-regret-signal-audit.md) · [grade](relative-regret-signal-audit-result.json) · [nine primary works](relative-regret-signal-audit-papers.md) — **blocked**. Both forecasts are causal, but no matched comparison isolated the benefit of their recent loss difference. No codec run.

[Second-layer update versus initialization](second-layer-update-confound-gate.md) · [grade](second-layer-update-confound-gate-result.json) · [comparison](second-layer-update-confound-gate-comparison.json) — **blocked**. The Kalman arm changed the starting weights too. The reported initialization-only change lowered rates on 13/13 files outside tuning, not a measured byte saving. No fx2 run.

[Final-mixer cold start](final-mixer-cold-start-falsification.md) · [grade](final-mixer-cold-start-falsification-result.json) · [trace](final-mixer-cold-start-falsification-trace.json) — **fail**. All 25 weights start at zero. Dictionary pretraining leaves them alone and the single row never resets within a stream. Both prefix controls agree; no codec run.

[Final-mixer rounding](persistent-mixer-rounding-witness.md) · [grade](persistent-mixer-rounding-witness-result.json) · [schema](persistent-mixer-rounding-witness-schema.json) — **blocked**. Both archived directions record index, grid and label before learning. Neither records the operands or stored weights. No codec run.

[Partition tree weighting on text](partition-weighting-text-evidence-gate.md) — [blocked](partition-weighting-text-evidence-gate-result.json). The [Calgary table](partition-weighting-text-evidence-gate-paper.md) reports rounded rates, not exact sizes or a verified continuous stream.

[Adaptive CTW priority check](adaptive-ctw-discount-evidence-gate.md) — **parked, review not run**. The [tested but pending pair](adaptive-ctw-discount-evidence-gate-evidence.md) is 1,390,699 B smaller than our reused payload alone. No discounting result.

[Brainfreeze vs cmix-neif-2.0](brainfreeze-weight-charge-reconciliation.md) — **blocked at test identity**. [Public files](brainfreeze-weight-charge-reconciliation-files.json) differ by 1,011,067 B. The [later parent test](brainfreeze-weight-charge-reconciliation-evidence.md) is 16 B higher without a breakdown. No weight or prediction attribution.

[Public weight inventory](brainfreeze-physical-weight-ledger.md) — **blocked at BITLSTM separation**. The [parent's table](brainfreeze-physical-weight-ledger-evidence.md) gives the cost of repacking after zeroing weights, not stored intervals. The majority claim remains open.

[Transformer container duplication](transformer-container-verbatim-gate.md) — **pass**. [One complete matching file per program](transformer-container-verbatim-gate-spans.json). Brainfreeze saves 1,041,562 B across both copies but adds 30,495 B elsewhere. Static storage only; runtime use and local savings unknown.

[Transformer initialization paths](brainfreeze-model-dependency-gate.md) — **pass at source level**. [All four main entries](brainfreeze-model-dependency-gate-evidence.md) load their own embedded file before coding. The bypass serves auxiliary streams. Keep both copies in the budget; runtime behavior and local savings unmeasured.

[Sign prediction on packed11](packed11-causal-sign-transfer-gate.md) — **blocked at writer identity**. [The reader selects a sign context](packed11-causal-sign-transfer-gate-evidence.md), but the offline evidence lacks a verified BFSGA002 producer. A training export labeled FX2TFWP5 is not enough. No transfer test or local savings measurement.

[Brainfreeze producer provenance](brainfreeze-producer-provenance-audit.md) — **blocked on the required writer again**. [The selected exporter writes FX2TFWP5](brainfreeze-producer-provenance-audit-evidence.md), not BFSGA002. No conversion verified. Park direct replication; no local score change. [Six-cycle routing comparison](brainfreeze-producer-provenance-audit-pilot.md).

[Packed11 sign-only ceiling](packed11-sign-stream-removal-ceiling.md) — **blocked**. [Both layouts agree](packed11-sign-stream-removal-ceiling-evidence.md), but signed INT4 values share a stream with other data. The 5,806,556 B envelope including fields is not sign savings. Need a bound on mandatory non-sign bytes; no change to the control.

[Joint-leaf magnitude floor](joint-leaf-magnitude-floor.md) — **fail to exclude**. [Even with free signs](joint-leaf-magnitude-floor-evidence.md), both copies require at least 4,486,732 B. At most 442,178 B remain for real signs and all other costs above the floor. No measured saving.

[Matrix and magnitude sign bound](packed11-exchangeable-sign-cost-gate.md) — **fail**. [Best fixed probabilities](packed11-exchangeable-sign-cost-gate-evidence.md) still require 654,541 B per copy against 221,089 B available. The causal half-count estimator needs at least 655,153 B. Excludes closing the gap under the separate-tag contract, not history-dependent prediction.

[Donor predictor pruning](donor-predictor-pruning-attribution.md) — **fail for transfer**. [Source comparison](donor-predictor-pruning-attribution-evidence.md) places the donor on the already-pruned side. The 1,785,194 B historical package difference includes other changes; the pruning-only effect is unknown. [Grade](donor-predictor-pruning-attribution-result.json).

[One surviving match input](surviving-match-neutralization-gate.md) — **park**. Muting word key `{0}` changed 81,884 coding probabilities but the [control](surviving-match-neutralization-gate-control.json) and [candidate](surviving-match-neutralization-gate-capture.json) both terminated at 5,831 B. Both restored all 65,536 bytes. [Grade](surviving-match-neutralization-gate-result.json).

## What not to repeat without new evidence

| Hypothesis | Outcome | What would change the decision? |
|---|---|---|
| [Mute outer match 433](surviving-match-neutralization-gate.md) | Distinct streams but no resolved byte benefit on the used prefix | Independent evidence predicting a resolvable effect on a different authorized extent, not a slot sweep |
| [Repeat fx2-cmix pruning](donor-predictor-pruning-attribution-evidence.md) | All six removed outer matches and seven dropped double-indirect keys are already absent | Show a target on the active donor path and isolate its effect with surviving state fixed; no count-based deletions |
| [Direct sign-stream replication](brainfreeze-producer-provenance-audit.md) | The training export and release reader disagree on fields and coding events | An authenticated BFSGA002 writer or producer trace at the pinned revision, not another inventory or a decoder-derived guess |
| [Final-mixer updates lost to rounding](persistent-mixer-rounding-witness.md) | The archive cannot distinguish a lost addition from a zero update | Synchronized old/new weight bits, attempted operands and update identities under known arithmetic; not another grid audit |
| [Fixed continuation vote](postprefix-vote-residual-screen-scores.json) | Higher loss in all eight quarters; the vote was right on only 114 of 1,562 strict disagreements | A distinct causal signal supported by primary evidence and fresh evaluation, not a weight search on the same windows |
| [Adjacent order deltas](order-deltas-result.json) | Reject: 8,329 B larger, one order copy | A lower **compressed** cost, not a shorter intermediate representation |
| [Dictionary front coding](dictionary-front-coding.md) | Reject: 13,935 B larger per copy | A different mechanism with evidence after dictionary compression |
| [Midpoint split](split11.md) | Reject: extra tables cost 2,137 B to save 291 B per copy | Show gain after pricing both tables and framing; no split-point fishing |
| [More static partitions](weight-headroom.md) | Park as the main route: optimistic log-loss screen still misses the gap | A different source of predictability or an explicit smaller margin objective |

None of these rows produced a new measured release pair. For failures retain the losing receipt; for a blocked result name the missing prerequisite rather than claiming zero improvement.

## Winner replays are a different question

[All eleven awards and replay definitions](all-winner-replays.md) · [enwik8 results](legacy-replay.md) · [STARLIT ordering](starlit-order.md) · [awards 6–8](mid-replay.md) · [awards 9–11](late-replay.md).

The four retained enwik8 outputs matched. Only two included encoding, both with variants. STARLIT's slices are not a full result. Stored-stream smoke tests do not exercise the predictor. Keep historical work off the main compute path unless it can change a named decision.

## Adding evidence

Keep one stable study name. Link the plan, result, receipts and controls here or from the linked study. Preserve prior outcomes, including superseded gates. Put large raw files and run logs in a new `build/` directory; retain small result JSON and rerun instructions here. On promotion change the [handoff](../README.md), control-specific checks and tests together. `make check` checks local links and discovery of experiment notes, receipts and the binary fixture; it does not check the truth of prose or remote links.

For the active plan, [finish the study](../agent-lab.md#finish-the-active-study-not-just-its-last-command) before reporting completion. The result starts the next search; don't overwrite `next.md` manually or replace it with a list of ideas.
