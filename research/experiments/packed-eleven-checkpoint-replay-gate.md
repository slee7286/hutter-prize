# Can the final training checkpoint replace both packed models?

## Before measurement · 20 December 2026 UTC

`packed-eleven-checkpoint-replay-gate:a0a6af7c8350269f8a5f63e8cae72f2bad289d82b7b8b529590f2b1b9227cbc8`

Baseline `07415401cc91d926d04e0eccf6ffe2bcba162348`. Trial `build/wt-integration/packed-eleven-checkpoint-replay-gate-MXpPfgnb`. Local source `build/weight-research-src` at `83f2603f3f7751da5f429fd32669807eb8510494`. The [previous whole-model comparison](packed-eleven-causal-weight-context-screen.md) saved at most 1,610 B gross across both copies. The pinned source includes checkpoint files and an export path, so an offline provenance check can decide whether a replay study is warranted. The search snippet is not lineage.

- **Control.** Verify the [ownership ledger](packed-eleven-release-data-ownership-result.json), [donor ledger](packed-eleven-donor-boundary-audit-result.json) and [original tensor evidence](packed-eleven-causal-weight-context-screen-control.json) against pinned receipts, without rerunning them. Packed11 costs 3,358,588 + 96,939,482 = 100,298,070 B (repaired: 100,299,932 B). No change to the inherited 93,768,588 B payload including its 37 B header, code baseline, two 100,096 B dictionaries, one 187,694 B order stream, framing or predictions.
- **Hypothesis.** Replay only the final documented transition and export at each program's first model use. Displacing both 2,903,278 B model ranges leaves at most 4,928,910 B of combined replacement budget at the 99,420,424 B target. Deduct retained bytes and charge checkpoint, training inputs, bootstrap, metadata, residuals and options separately per program. Expect no supported saving; a file's current length is not a lower bound on a different encoding.
- **First stop.** In five minutes authenticate the pinned source, original 434-tensor reference and order, identify the final checkpoint, recipe and exporter from documented producer/consumer links and verify what connects them to the release. No loading serialized objects or running upstream code. Block immediately on missing lineage, ambiguity or missing independent references. A filename match, nominal recipe or numerical tolerance cannot establish byte identity.
- **Only if that passes.** Allow eight minutes for separate startup dependency traces. The incumbent loader must succeed and the test must reject compressor-only order at extraction and future decoded data as a prerequisite. Allow ten minutes to trace updates, seeds, state, arithmetic, quantization and serialization and compare all 434 entries with the independent reference. Allow seven minutes to bound costs and resources. Stop on failed controls or unresolved decision-critical evidence. Reject on a demonstrated circularity without a charged substitute, documented mandatory resource excess, independent contradiction or unavoidable excess cost. Advance only to a bounded exactness check if both paths close, structure matches and conservative charges fit with credible CPU bounds. No credit for already regenerated rotary tables.
- **Execution.** One static pass per stage, one CPU, 8,500 MiB RAM, swap off, 5 GB scratch, 240 seconds per isolated process and 30 minutes total. Check local Git identities and use a read-only Bubblewrap scope for file validation. Keep commands and compact receipts. No network inside the audit, optional workers, builds, codecs, training, replay, full run or submission. Git checkpoints and automatic proposal selection are separate lab operations.

## Which model and which update?

[Input receipt](packed-eleven-checkpoint-replay-gate-inputs.json). The clean, shallow checkout is [fx2-cmix-transformer-v1 at the pinned revision](https://github.com/astOwOlfo/fx2-cmix-transformer-v1/tree/83f2603f3f7751da5f429fd32669807eb8510494), not the T2 search lead. It has no tracked `pilot.py`. Of 75 checked inputs, 22 upstream files were also matched to Git blobs. These are the producer and consumer links in that revision:

1. `README.md:40–57` ends training with quantization and cooldown. `training_recipes/quantize.py:191–195` writes `models/6m-q4.tch`. `training_recipes/cooldown.py:118,188–192` loads that state, trains and writes `models/6m-q4-fp32.tch`. The former is the last update's input; the latter is the final export checkpoint. Starting from the latter would still require supplying it.
2. `pysrc/export_weights.py:28–29,157–161,392–402` loads the latter and exports `cpp_infer/data/weights.bin`. `pysrc/weights_compress.py:695–703` provides the v2 conversion. `build_and_construct_comp.sh:112–115` explicitly identifies the source of the appended v2 file. The committed `models/6m-q4-fp32.tfwc2` matched the July reference by length and digest, not just by basename.
3. The independent canonical dump and original wire-order trace matched their pins. All 434 names reconciled: 111 INT8 storage tensors, 230 BF16, 91 FP32 and two INT32. The input receipt freezes a digest over their ordered names, types, shapes and individual value digests. Prior receipts tie them to both reauthenticated packed objects. This establishes the documented route and its reference, **not** a new proof that rerunning training produces those bytes.

## Before the first prediction

[Dependency graph, checked source locations and controls](packed-eleven-checkpoint-replay-gate-dependencies.json). Starting with each program's own physical ranges, add an output only when every required input is available. This tests availability, not the speed or exactness of any hypothetical computation.

- **Incumbent positive control:** both programs can reach the predictor. `src/runner.cpp:836–852,904–922` constructs it before coding. `src/predictor.cpp:224–231` loads the transformer through `cpp_infer/src/opt/model_opt.cpp:270–271` and `arena_build.cpp:42–61`. The latter recognizes the actual packed magic. Although PPMd supplies a reset distribution, `predictor.cpp:546–577,692–710` needs the transformer within a piece. The decoder uses its prediction before observing each bit (`src/coder/decoder.cpp:20–31`).
- **Compressor:** besides its own code, dictionary, order, model and footer, it receives the corpus. `src/runner.cpp:1046–1079,789–852` can preprocess and run a PPMd-only pass without transformer inference. Grant a modified bootstrap, a supplied pre-cooldown state and exact matching preprocessing for this availability test only. It could then derive training inputs. The existing extraction code still reads the embedded model; this is not a free implementation.
- **Extractor:** only its own code, dictionary, weights, payload and footer are present. The 37 B header gives the dictionary flag, length and vocabulary, not tokens. Model-dependent decoding precedes restoration (`runner.cpp:878–931,1001–1028`). The order length in the footer supplies no order bytes. Both negative controls passed: order is absent, and even granting it and the checkpoint leaves a cycle. The predictor needs the updated model, which needs training examples, which need the decoded stream. Supplying independent examples breaks that cycle in the graph but incurs a charge. No such substitute exists in the specified path.

`make_training_data.sh:7` requests tokens, PPMd priors and boundaries. `training_recipes/cooldown.py:128–141` consumes all three. The mapped prior file has one FP16 row per token (`pysrc/data.py:70–101`, `src/predictor.cpp:508–513`). For this header's 586,459,020 transformed tokens and 205 symbols, that representation alone takes 240,448,198,200 B. This is a calculation for the documented file format, not a measurement of training or a lower bound on another representation.

## What the last update and export require

[Storage and export comparison](packed-eleven-checkpoint-replay-gate-export.json). The final update is 16 epochs, not a single optimizer step. `training_recipes/cooldown.py:18–44,96–142,148–192` uses CUDA, NCCL, distributed training, FP32 arithmetic, BF16-rounded scales, a cosine learning rate schedule and one accumulation step. It sets the per-rank microbatch from the world size. `pysrc/data.py:139–143` seeds article permutations with zero. That is not a guarantee of deterministic device arithmetic. No explicit Torch seed was found in the cooldown entry point. `pysrc/train.py:33–79,90–99` makes fresh optimizers, skips scale initialization with this configuration, and backpropagates on token and prior batches. Muon and fused AdamW come from `pysrc/optimizer.py:84–157`. The saved state is the model, not a resumed optimizer.

The static check inspected ZIP directories and tensor descriptors with `pickletools.genops`, never unpickling or invoking upstream code. Both checkpoints have the same 429 ordered FP32 storage layouts. Starting from the final descriptors, apply the naming and shape rules in `pysrc/export_weights.py:231–357`:

| Expected export class | Entries | Representation |
|---|---:|---|
| Quantized matrices | 111 | Signed −7…7 in INT8, INT4 path |
| Row and activation scales | 111 + 119 | BF16 bit patterns |
| Unquantized state | 88 | FP32 |
| Inverse frequency and two rotary tables | 3 | FP32 |
| Configuration vectors | 2 | INT32 |

The source rounds each row scale to BF16, divides in FP32, rounds ties to even and clamps (`export_weights.py:165–187`). Its writer stores names, types and shapes in entry order; `pysrc/weights_compress.py:465–540,638–644` preserves order, selecting the counted encoding for each entry. All 434 names, positions, types, shapes and encoding classes agree with the independent loader evidence. Both configuration vectors agree with the documented constants. All 88 directly copied FP32 storage digests equal the corresponding original value digests. This does not test recomputed weights or new training outputs. Both rotary tables already have implicit values; they provide no new credit.

`cpp_infer/REPORT.md:27–33` reports export versus quantizer equality and a prediction replay, not a repeated cooldown. No independent final-update equality receipt was identified in the pinned sources or prior experiment receipts. Neither the README's GPU scaling advice nor this structural match demonstrates CPU equivalence. Unknown arithmetic equivalence is not the basis for rejection.

## Replacement and resource bounds

[Separate program ledgers](packed-eleven-checkpoint-replay-gate-costs.json). Give the proposed route the most generous displacement assumption: both entire model ranges disappear and non-model bytes stay fixed. This leaves 94,491,514 B and a combined replacement budget of 4,928,910 B. Every retained model byte reduces that budget by one.

| Conditional bytes | Compressor | Self-extractor | Combined |
|---|---:|---:|---:|
| Fixed non-model bytes | 455,310 | 94,036,204 | 94,491,514 |
| Literal pre-cooldown checkpoint | 23,849,151 | 23,849,151 | 47,698,302 |
| Subtotal before other charges | 24,304,461 | 117,885,355 | 142,189,816 |

Those checkpoint copies alone exceed the budget by 42,769,392 B. Even skipping updates and starting directly at export would need two 23,868,862 B final files in their supplied format, or 47,737,724 B together. These are alternative starting points, not additive costs. The figures are floors for literal files only. Bootstrap code, inputs, metadata, residuals and options have no supported combined upper bound. No lower bound on a different checkpoint representation follows from file sizes.

The documented cooldown requires CUDA and NCCL, and the exporter explicitly requires CUDA (`pysrc/export_weights.py:392–398`). The input files for the retained stream require at least 241,034,657,228 B if materialized as specified, counting only two INT32 boundaries. That alone exceeds the 5 GB scratch cap. Memory mapping does not eliminate the files; neither peak training RAM nor a CPU time bound is established. This is not a proof against streaming or a different CPU implementation.

Five successful read-only processes used 1.03641 s total wall time and peaked at 212,140,032 B scoped memory on a Ryzen 7 5700X3D. The trial occupied 61,440 B (`du -sB1`), with at most one transient 256 MiB tmpfs. The first ledger output failed because a subtotal shadowed the isolation record. Its request is retained separately and excluded from those metrics. The reported ledger was calculated from frozen receipts without repeating measurements. `commands.json` in the trial records the isolated invocations. Review and lab operations are separate; parent model usage is unknown.

## Decision

[Reject the documented final-update replay](packed-eleven-checkpoint-replay-gate-result.json). The self-extractor cannot obtain the training examples before it needs the model, and the supplied recipe does not fit the CPU or scratch limits. Even the unmodified checkpoint files alone exceed the replacement budget. The evidence does not rule out other representations. Reopen only with a specific independent source of examples, a charged compact starting state and a bounded CPU implementation. No training, codec or release build ran. No change to the retained pair or prize claim.

The next useful screen is an exact census of repeated and constant tensors inside one model. Use the authenticated order and per-tensor normalization costs; account for any required references, metadata and code, and give no credit for implicit rotary tables or cross-program sharing.
