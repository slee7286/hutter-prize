# Can we test a continuation vote with evidence already on disk?

## Before inspection · 20 December 2026 UTC

`fx2-intermediate-evidence-readiness-gate:e9c64303a87898e4a3571a7a42a0a7d8fdc57616bf51d6512bdbfb8e995be95c`

Baseline `3318aa4872bd0b93fdaccab7f1163d9608670e5e`. Trial `build/wt-integration/fx2-intermediate-evidence-readiness-gate-zljWxPZE` (keyed preflight saved). One read-only readiness audit, no codec, new trace, predictor, corpus scan, external job or release change. The [previous review](causal-multimatch-novelty-gate.md) established neither useful coverage nor incremental loss. I expect the [known trace](packed-eleven-confidence-screen.md) to cover only the prefix. Finding authenticated later observations and comparable resources would reverse the decision to wait. No savings forecast.

1. **Identity · 5 minutes.** Revalidate the [source and component pins](causal-multimatch-novelty-gate-inputs.json), [encoder control](encoder-control-result.json), [qualified repeat](packed-eleven-exit-requalification-capture.json), [hosted native reference](hosted-reference/receipt.json) and [trace manifest](packed-eleven-confidence-screen-capture.json) against this baseline, original build and invocation. The [public lead](https://github.com/kaitz/fx2-cmix/tree/04c5806f99b9b0fa8572be8c8063b4324ec405de) still has the previously reviewed HEAD (`git ls-remote`, 20 December), not the retained transformer derivative `83f2603f3f7751da5f429fd32669807eb8510494` plus patch. It cannot authenticate a trace.
2. **Inventory · 7 minutes.** Enumerate the baseline lab's experiment receipts and the local retained artifact roots (`build`, `data`, `research`) by metadata, including hidden outputs but not Git internals, caches or this trial. Follow receipt references, not arbitrary symlinks. Check independent pins and provenance of any relevant capture. Distinguish normal no-argument `.cmix.temp` from explicit-mode differences, the borrowed compressed payload, raw XML and synthetic fixtures. Neither a filename nor a phase marker proves an output. Report gaps and bound absence claims to this inventory.
3. **Alignment · 8 minutes.** Inspect at most three distinct 65,536-byte windows with bounded corresponding traces. The qualified [native bytes](hosted-reference/prefix.bin) at offset zero are a control only. Verify exact overlapping bytes, seed, dictionary pretraining, full length, vocabulary, weights, no reset, MSB-first payload bit coordinates and final probability before update. Independently check the archived trace against the two recorded half losses. On disposable copies require rejection of a one-bit displacement and a changed reference byte; stop on the first failed control. No tuning, scoring a candidate or regenerating missing inputs.
4. **Resources and decision · 5 minutes.** Compare same-build and same-workload encoder and inverse receipts for whole-process memory, swap and elapsed time; separate partial measurements and unknown incremental costs. Pass only with two nonoverlapping, independently authenticated non-prefix regions of 65,536 bytes each, reconstructible prior history, all 524,288 bit records per region and positive comparable margins. Fail immediate readiness on established absence or nonpositive margin. Block on incomplete inventory, ambiguous provenance, invalid identity, alignment, state, verification or cap. Do not reject voting based on missing evidence.

Use read-only offline checks under `systemd-run --user --scope -p MemoryMax=8500M -p MemorySwapMax=0 taskset -c 0`, 5 GB scratch, 25 minutes total after registration. Zero optional workers, no repeats to fill evidence gaps. Keep packed11 fixed: 3,358,588 + 96,939,482 = 100,298,070 B versus repaired 100,299,932 B and target 99,420,424 B. Two 2,903,278 B models, two 100,096 B dictionaries, one 187,694 B compressor order and the 93,768,588 B payload including 37 B header. No change to framing or options. No full run.

## Identity

[Identity receipt](fx2-intermediate-evidence-readiness-gate-identity.json). The read-only check used `research.tools.packed11_requalify.authenticate()` for the original repeat and inverse, then checked archived grades, historical supervisor, raw waits, child events, commands, mounts and outputs independently for the requalification and instrumented run. The registered release, hosted archive, payload, dictionary and reference agree with their separate pins. The retained source manifest covers 121 files. The predictor saw the same full length (586,459,020 bytes), 205-symbol vocabulary, dictionary and weights. The inverse limits output to the prefix but initializes the predictor with the full length.

The two diagnostic executables are both 454,952 B but have **different digests** as expected: one logs the final prediction. Do not pair the instrumented run with the uninstrumented inverse for resource claims. Both encodes match 5,830 settled donor bytes and the 5,831-byte flushed control. This checks the trace producer, not the trace contents. The unconfirmed first encoder exit remains excluded.

Two audit setup errors were resolved before proceeding: the archive reader requires an absolute path, and the public capture appends `events` and `wait` to the raw report. Reconstructing those fields from the original child and wrapper files matched exactly. No identity or control was waived. Local command receipts use a read-only repository mount, private scratch, loopback only and CPU 0.

## What was retained?

[Inventory and source pins](fx2-intermediate-evidence-readiness-gate-inventory.json). The local scan covered 20,877 regular files by path and size. It did not follow 208 symlinks or read the 10 FIFOs. The baseline experiment tree was checked against Git (104 artifacts including 62 JSON files, plus the separately pinned ledger and native fixture). A second search across 605 build metadata files looked for the program, payload, fixture, build and trace digests. The path/size index agreed across scans. This covers the lab's authenticated inventory, not external storage or unidentifiable bytes without receipts.

| Apparent evidence | What it establishes |
|---|---|
| Eleven 65,536 B build files | Hosted capture and copies of startup, alias, explicit and replay results. All refer to offset zero. The [explicit control](transformer-donor-prefix-result.json) without `.dict` is a different invocation. Empty mount points are not additional captures. |
| Three files named `trace` | One final-grid prefix trace. The [other two](transformer-integration-predictive.json) contain 10,245 transformer rows on a synthetic 10,240 B fixture, not final probabilities for this stream. The [weight traces](packed-eleven-causal-weight-context-screen.md) describe tensor symbols, not payload bits. |
| Four `.ready4cmix_decomp` files and one regular `payload.cmix.temp` | The former hold the compressed stream. The 585,808,988 B temporary file belongs to [STARLIT](starlit-order.md), not this transform. No regular file had the declared 586,459,020 B length. The raw corpus is not an intermediate. |
| Upstream interior and prefix reports | In the local `build/reference-research` checkout, revision `2af3e5baaa5b043d578ea4e417f2d75de3a3adb0`, `research/typed-field-copy-20261122/results/interior1-v26.json` describes 1,048,576 B at offset 293,232,482. `prefix8-v26.json` describes 8,388,608 B from zero. Both explicitly say the prepared, trace and coded binaries were **not published**. Those named files are absent. Separate preparation and training receipts do not supply the missing bytes, predictor state or final grid. No assumption of build equivalence. |

No authenticated later window with reconstructible history and a corresponding bit trace was retained. In particular, two receipt paths containing the trace digest refer to the same encoder run.

## Alignment control

[Independent check](fx2-intermediate-evidence-readiness-gate-alignment.json). One distinct window inspected: intermediate bytes `[0,65536)`, including framing. The hosted reference, packed11 startup capture, trace input and standalone inverse were identical. The [diagnostic runner](../tools/encoder-control.patch) seeds once (923), pretrains on `.dict` and supplies the first payload bit without discarding history. At `src/runner.cpp:708–712,947–971` in the logging build, byte `b` supplies bits 7 down to 0. `src/coder/encoder.cpp:15–30` writes the [grid value](../tools/confidence-trace.patch) after `Predict` and discretization, before the split and `Perceive`; `decoder.cpp:16–30` uses the same order. These are final **encoder** probabilities; no decoder probability trace was inferred.

All 524,288 records were present and legal. The independent check grouped the numerator assigned to each observed bit (`i` for one, `65536−i` for zero) and summed `count × (16 − log2(numerator))` without importing the [original scorer](../tools/confidence_score.py). First and second half losses were 25,049.975131 and 21,595.804562 bits; both and the pooled 46,645.779693 agreed with the [sealed result](packed-eleven-confidence-screen-result.json) within 10⁻⁸ bits. This is an alignment check, not an estimate of available savings.

The original metadata passed. Moving only the trace origin by one bit failed the coordinate check with the same record count. Flipping the low bit of reference byte 6 in memory and updating its local digest still failed the independent identity check. The untouched control passed again. No non-prefix loss was calculated.

## Which resource measurements match?

[Resource comparison](fx2-intermediate-evidence-readiness-gate-resources.json). These are retained values, not timings from this audit. Both limits are diagnostic: 8,912,896,000 B per scope, 240 s per codec phase. Each scope enforced a zero swap limit. No separate peak swap counter or per-process peak RSS was retained in these records.

| 65,536 B workload | Elapsed (s) | Time left (s) | Scope peak through phase (B) | Scope margin (B) |
|---|---:|---:|---:|---:|
| Control repeat encode | 25.751 | 214.249 | 5,516,836,864 | 3,396,059,136 |
| Control inverse | 25.657 | 214.343 | 5,709,877,248 | 3,203,018,752 |
| Separate qualified control encode | 25.535 | 214.465 | 5,608,226,816 | 3,304,669,184 |
| Logging build, encode only | 25.486 | 214.514 | 6,099,324,928 | 2,813,571,072 |

Only the first two rows form the original matched pair. They used the same program and prefix, and shared a cgroup. The second peak is cumulative, not an isolated decoder RSS. See [repeat supervision](../tools/encoder_replay.py) and [later supervision](../tools/supervised_encode.py). The last row includes the build in its scope and has no matching logged inverse. Subtracting the two encoder peaks would not measure instrumentation cost. No matched whole-workload resource receipt or non-prefix timing was found. Neither full-run margin nor the incremental cost of a vote is known.

## Decision

[Fail immediate readiness](fx2-intermediate-evidence-readiness-gate-result.json). The inventory resolved the question: the first missing prerequisite is actual intermediate history beyond the prefix. The archive containing the bytes in compressed form is not a retained history. The absence of eligible observations is a result about the evidence, not a negative result about the predictor.

| Requirement | Result |
|---|---|
| Original program, source, invocation and fixture identities | Pass |
| Prefix labels and aligned final probabilities | Pass, 524,288 of 524,288; both negative controls detected |
| Independent 65,536 B regions outside the prefix with prior state | Fail, 0 of 2 |
| Complete incumbent loss or prediction records for those regions | Fail, 0 of 2; loss unknown |
| Comparable memory and time margins | Positive for the control prefix only; not established for later regions or the complete workload |

Do not repeat this inventory without new artifacts. The useful next step is a separately authorized, capped acquisition test: can the unchanged baseline preserve continuous state beyond the known boundary and supply independently checkable bytes and aligned probabilities? Keep the prefix for verification, require an independent check beyond it and measure each direction separately. A longer early sample would still not be a representative corpus benchmark. Another literature review cannot supply the missing observations.

No codec ran. The pair remains 100,298,070 B, 877,646 B over target before options. Savings are unmeasured. The largest recorded successful audit scope peak was 306,659,328 B with zero swap. `du -sB1` measured 200,704 B of retained trial allocation, not continuous peak space. The local JSON receipts retain commands and outputs; setup included condensing overly long inventory output and separating a Python warning from JSON. Only metadata was re-enumerated. No evidence was generated to fill a missing window. Parent usage and overall audit peak are unknown.
