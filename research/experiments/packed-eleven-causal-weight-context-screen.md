# Does a previous zero help compress the next weight?

## Before measurement · 20 December 2026 UTC

Frozen key: `packed-eleven-causal-weight-context-screen:45838b29f63e1a2e55ef71fb205411293e9fd87f9c909afe67747de356f7a568`. Baseline `1e367013d5521dc0764a47bf3a435f9dcf41773f`. Trial `build/wt-integration/packed-eleven-causal-weight-context-screen-LJjl7gt1`.

- **Why test it?** [Static groupings](weight-headroom.md) missed the target; they did not condition on the preceding decoded value. A bit of context is available for free at both ends. The [existing recoder](../tools/weight_tables/transcode.hpp) and an independent upstream range decoder can test it on the whole object without a release build. The bar is high: over 438,823 B per copy before overhead. Expect neither arm to clear it, but the matched lengths decide whether this dependence helps even in isolation.
- **Literature check.** The HHI URL failed certificate verification. The authors' [longer preprint, pp. 7–8](https://arxiv.org/pdf/1907.11900) codes the current quantized value's significance, sign and magnitude with adaptive models. The [short paper, §3](https://arxiv.org/pdf/1905.08318) also optimizes quantization. Neither establishes a gain for this particular previous-zero split on fixed packed11 values. No quantization changes or borrowed savings.
- **Control.** Authenticate the [ownership ledger](packed-eleven-release-data-ownership-result.json), physical model spans, [packed11 identities](packed11-asset.json), [original whole-model and canonical tensor receipts](transformer-weight-tables-result.json), source revision `83f2603f3f7751da5f429fd32669807eb8510494` and lab sources. Require byte-exact regeneration of packed11 from the retained v2 tensors, both packaged instances decoded separately and all 434 names, types, shapes and values matched to the independent original dump. The canonical dump is name-sorted: check physical order separately against the original v2 traversal. Require a changed quantized symbol to fail. Stop on the first missing prerequisite or failed check.
- **Test.** Change only the INT4 path (111 matrices, 5,868,864 values). In original order encode all four bits of weight + 7, MSB first, including the final bit of prefix 111. At each tensor reset both counts to one at each prefix node. Map zero frequency to the existing 11-bit scale by nearest rounding, ties upward, clamped to 1…2047. Increment after the bit; at total 32,768 halve each count rounding upward. B uses one tree. C alone selects a second tree when the previous weight was zero (initially false). Fixed bound: two trees of 15 active binary nodes. No sweep or fitted data. Use distinct eight-byte format tags, a four-byte count, one continuous range stream and the same five final shifts. Retain v2 coding of metadata, names, non-INT4 tensors and deterministic rotary table reconstruction. No side tables. Count per-tensor normalization bytes, attribution of the fixed framing separately.
- **Verification.** Encode and decode once for each arm. Fresh offline decoder sees only its own model and reader, never the encoder's reference or dump. Check strict consumption, decoded order, boundaries, canonical bytes and deliberate single-symbol corruption with a separate grader. Authentication, reproduction, configuration, matched pair, and reporting have 4/5/6/8/5 minutes respectively, plus two minutes cleanup, 30 minutes total. Unprivileged Bubblewrap, CPU 0 only, 8,500 MiB RAM, no swap, 5 GB scratch, 240 seconds per isolated phase. Preserve invocation, exit and resource receipts. Block on any exceeded limit, ambiguous mapping, untrusted input, malformed stream, missed mutation or inconclusive comparison. No optional workers, release integration, training, predictor change or corpus replay.
- **Decision.** Against 2,903,278 B per complete model, report twice the difference as optimistic gross pair savings. Subtract the 877,646 B gap to 99,420,424 B for incremental overhead headroom. Keep the 93,768,588 B inherited payload, two dictionaries, single order, code and footers fixed for this calculation. Pass only if C beats B and is strictly below 2,464,455 B. Reject the split if it does not beat B; if it wins but misses that bar, reject it as a standalone route. Consider B alone only if it clears the bar. Otherwise prioritize regeneration dependencies. Do not infer release costs or eligibility.

## Inputs

[Authentication and independent extractions](packed-eleven-causal-weight-context-screen-inputs.json). All 25 file pins passed. The original July v2 file supplies the ordering and tensor values, not a new measurement of the donor stream. Its independent sorted dump is the byte reference. The two 2,903,278 B model slices matched the separately retained asset. `cpp_infer/src/weights_io_compressed.cpp:222–257,330–340` in the pinned upstream tree supplies the binary decoder and inverse mapping; `pysrc/weights_compress.py:347–391,512–570` and the local recoder establish the forward bit order. The retained packed reader matched the lab transformation of the pinned source.

## Control before the new arms

[Control receipt](packed-eleven-causal-weight-context-screen-control.json) · [strict reader and grader](../tools/weight_context.py). Transcoding the July file regenerated the 2,904,249 B static object exactly. Repacking its tables matched both embedded 2,903,278 B objects byte for byte. Each separate reader produced the original 39,617,261 B canonical dump. The 434 wire-order entries and all tensor-end counters matched the writer independently of the canonical sort. Both comparisons detected one legal weight substitution at offset 3,348. These are model checks, not a corpus decode.

The lab reader rejects missing input instead of synthesizing zeroes at EOF and requires an initial zero cache byte, complete consumption and zero residual code. Each tensor's cost is the increase in range normalization bytes, including its metadata. The writer counts pending carries; the reader deducts its five-byte preload. Both must give the same partition. The control has 2,901,120 normalization bytes, five final shifts and 2,153 B of framing and tables.

## Frozen comparison

[Configuration and four isolated builds](packed-eleven-causal-weight-context-screen-configuration.json) · [adapter](../tools/weight_adaptive.py) · [count model](../tools/weight_tables/weight_context.hpp). The two encoders read the same v2 input. They reuse its non-weight bit probabilities and replace only INT4 events. Each reader needs just its own model. The fixed counter array occupies 256 B at most, including unused slots at index zero. Compile-time tests exercise the first previous-zero transition, both extreme rescalings and the original offset mapping. File tags identify B and C; neither carries a learned table. The four standalone research builds are not release-size measurements.

## Measured objects and inverses

[Process receipts](packed-eleven-causal-weight-context-screen-runs.json) · [all tensor costs in wire order](packed-eleven-causal-weight-context-screen-tensors.tsv). One setup command passed the static writer's `tables` argument to B. The frozen argument guard returned 2 before opening the model. The recorded `main.cpp` identity confirms the guard precedes `load_compressed`. No model was emitted. The corrected invocations used B and C respectively, with no rebuild or retuning. Each arm encoded once and decoded once. Both readers recovered the exact original dump, matched the writer's boundaries and original order, consumed the complete stream and passed the single-symbol mutation check.

| Bytes per complete object | Packed11 | B: no previous weight | C: previous zero |
|---|---:|---:|---:|
| Header and tables | 2,153 | 12 | 12 |
| Normalization | 2,901,120 | 2,902,456 | 2,903,250 |
| Final shifts | 5 | 5 | 5 |
| **Total** | **2,903,278** | **2,902,473** | **2,903,267** |

C cost more than B on 110 of the 111 INT4 tensors. Those intervals grew by 795 B in total. The other 323 intervals shrank by 1 B in aggregate. The arithmetic range carries across tensor boundaries; a byte assigned to the next interval is not evidence that its values changed.

For reproduction, see the trial's `commands.json` for the exact sandbox invocations, input checks and exit evidence. Starting with the [original model preparation](transformer-weight-tables-result.md), use `weight_tables.variant(src, "recode")` for each writer. For B and C apply `writer_main` to `main.cpp`, `writer_header` to `transcode.hpp` and `reader` to the untouched upstream decoder. Use `instrument` on each translation unit before compiling with the recorded flags. Keep the context header beside the generated units. Run the writer on `v2.bin` with its arm letter and the corresponding standalone reader on only the resulting object, each in a fresh sandbox. Compare their stderr counters via `trace` (excluding the writer's last summary line), then compare the reader's stdout via `compare_dump` against `original.dump`.

## Decision

[Reject the previous-zero split](packed-eleven-causal-weight-context-screen-result.json). C is **794 B larger** than B per model. Both missed the strict 2,464,455 B cutoff as forecast. The small improvement over packed11 is not evidence for the split: B already removed the static tables and did better without it.

| Against packed11 | B | C |
|---|---:|---:|
| Measured saving per model | 805 B | 11 B |
| Gross saving for two copies | 1,610 B | 22 B |
| Headroom for extra code, bootstrap and options at target | −876,036 B | −877,624 B |

Neither arm reaches the target even with free integration. These projections hold every non-model byte fixed, including the inherited payload. No incremental program or option costs were measured. Keep the existing pair and its 877,646 B gap. Test whether any **specific** self-contained regeneration path exists before pricing it. Do not generalize to all adaptive models or count a shared external checkpoint as free.

The 21 successful isolated processes took 14.4793 s in total, including builds and checks, excluding the argument rejection, setup, review and lab operations. Peak scoped memory among those processes was 210,145,280 B. The trial occupied 176,488,448 B at reporting, plus at most one transient 256 MiB scratch filesystem while running. One CPU, no swap, no full run or release change. No optional workers; parent inference usage unknown.
