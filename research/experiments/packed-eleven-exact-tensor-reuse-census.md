# Can exact whole-tensor reuse close the gap?

## Before measurement · 20 December 2026 UTC

`packed-eleven-exact-tensor-reuse-census:f24e8924c1d32b5c01b0b54480dbe917e7ab557bef7a74f70982c87d78e37a47`

Baseline `78d08a57a972dbbf65a2af9ee41eb4693c824abc`. Local trial `build/wt-integration/packed-eleven-exact-tensor-reuse-census-sqQysw0w`. Confirmatory static screen, not an implementation or release measurement. The [checkpoint audit](packed-eleven-checkpoint-replay-gate.md) authenticated an ordered digest of the original 434 entries. The [matched adaptive trial](packed-eleven-causal-weight-context-screen.md) measured their normalization costs, not their independent removability.

- **Question.** Can references to earlier tensors or a repeated scalar remove 877,646 B across two independent 2,903,278 B model ranges? Hold packed11 at 3,358,588 + 96,939,482 = 100,298,070 B versus repaired 100,299,932 B and target 99,420,424 B. Keep code, both 100,096 B dictionaries, the single 187,694 B order stream, footers, predictions and 93,768,588 B donor payload including its 37 B header fixed. No cross-program sharing, checkpoint replay, new tables for retained matrices or rotary-table credit. Expect much less than the required 438,823 B per copy; the unknown is whether large identical matrices exist.
- **Fixture (5 min).** Recheck prior ledger and fixture pins. Match the canonical original and both independent loader dumps, wire order, per-tensor representation, shape, length and digest. Reconcile every measured interval, table, padding bit and shared byte. Do not repeat the ownership audit.
- **Census (8 min).** One pass in load order. Exclude implicit sine/cosine. Classify an exact repetition of at least two stored scalar bit patterns as a fill first. For other values, including singletons, keep the first representative and require matching type, encoding, shape, length, digest and direct bytes before backward references. No numeric tolerances. Use the actual loader lifetime.
- **Independent check (6 min).** Reconstruct from retained earlier originals or explicit literals using a separate reader. Check all entries against original evidence in wire order. Require rejection of an altered element and an invalid forward reference, with a synthetic compatible pair if needed. Count a 55-byte bitmap per file, one byte per operation, two bytes per copy ordinal or the exact stored scalar per fill.
- **Bound (7 min).** Pending carries span boundaries. The [liblzma lead](https://chromium.googlesource.com/external/github.com/Kitware/CMake/+/master/Utilities/cmliblzma/liblzma/rangecoder/range_encoder.h) at lines 128–156 illustrates a cache and delayed output, not packed11 costs. Use the local `research/tools/weight_tables/transcode.hpp:9–31,39–64` and `main.cpp:21–30`. Bound the minimum output needed by the retained INT4 matrices from their fixed binary probabilities, integer rounding and range normalization. Give all other events, tables, metadata and finalization away in this optimistic bound. Never price a deletion from interval length alone.
- **Decision (4 min).** Reject whole-tensor reuse as a standalone solution if no entries qualify or the justified optimistic ceiling misses the gap. A failure of only the illustrative format rejects only that format. Pass only with established independent net removal at least the gap and both controls passing. Block on a pin, coverage, lifetime, control or resource failure, or if shared state leaves the decision unresolved. Do not convert unknowns into measured zeroes.
- **Execution.** One integrator, no optional workers. Retain the exact invocations locally and publish compact receipts. Offline unprivileged Bubblewrap, CPU 0, 8,500 MiB RAM, no swap, 5 GB scratch, 240 seconds per process, 30 minutes total. No training, codec execution, release build or corpus replay. Git and proposal selection are separate lab operations.

## Control

[Fixture checks](packed-eleven-exact-tensor-reuse-census-inputs.json). The independently produced canonical dumps of both program slices matched the original dump byte for byte. The name-sorted dump was joined to the original v2 traversal, not assumed to be in loader order. All 434 entries matched the frozen ordered manifest and all 434 intervals matched both prior reader traces. Each model has a 16 B header, 2,137 B of tables (including two zero padding bits), 2,901,120 normalization bytes and five final shifts. Both physical slices matched the same pinned object with no residual bytes.

## What repeats

[Scan receipt](packed-eleven-exact-tensor-reuse-census-scan.json) · [every ordinal](packed-eleven-exact-tensor-reuse-census-classes.tsv) · [classifier](../tools/tensor_reuse.py). The model bytes and loader are identical in the two programs. The following counts are **per copy**:

| Class | Tensors | Materialized bytes | Attributed normalization bytes |
|---|---:|---:|---:|
| Retain | 389 | 6,034,288 | 2,900,494 |
| Already implicit | 2 | 33,554,432 | 30 |
| Backward copy | 43 | 86 | 596 |
| Repeated scalar fill | 0 | 0 | 0 |

All 43 matches are individual two-byte BF16 scales referencing 22 earlier retained entries. None of the 111 quantized matrices qualifies. The reader materializes a signed byte per quantized value, not two nibbles per byte; the packed bits belong to the probability tables and the range stream. Singletons can be copies, not repetitions within one tensor.

`cpp_infer/src/weights_io_compressed.cpp:298–300,310–350,373–405` in the pinned release tree creates one map before traversal, materializes each value, and inserts it before processing the next. It already reads an earlier entry to generate rotary tables. No entry is evicted. A copy can therefore read its representative at insertion time in that same program. The ordinal lookup and altered decoder are not priced by this observation. Names, shape fields and adaptive state are not duplicated merely because two values match.

## Independent reconstruction

[Two isolated checks](packed-eleven-exact-tensor-reuse-census-inverse.json). A second parser joined each program's earlier dump to the wire trace, skipping the 43 marked values. Its reader received only the specifications, the 391 unmarked values (including two unchanged rotary controls) and the 184-byte instruction string. It consumed a low-bit-first bitmap with zero padding, then `C` and a little-endian 16-bit zero-based ordinal for each copy. No fill literals were needed. It required a retained, strictly earlier source of matching type, encoding, shape and length.

Only then did the grader load the original. In each program all 434 values matched byte for byte, the ordered digest matched the prior receipt, and all source ordinals agreed with the census. Changing one bit of the sole BF16 element at ordinal 16 on a private comparison copy produced exactly one mismatch, at 16. Replacing its source 12 with 20, an in-range compatible retained value, failed specifically because 20 is not earlier. This checks the proposed instructions, not a modified executable.
