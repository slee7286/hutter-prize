# Packed11: a signed value is not a sign stream

25 December 2026 UTC · [Registered scope](packed11-sign-stream-removal-ceiling.md) · static accounting, not a recode.

**Blocked for the current target.** Both copies contain the same 2,901,125 B range stream. It carries other decisions too. Giving away that entire stream twice already exceeds the 877,646 B gap, but does not tell us how many bytes would have to come back to preserve magnitudes, zeros and other tensors. The denominator is measured; a sign-only saving is not.

## What the writer and reader share

* The [recoder hook](../tools/weight_tables.py#L88-L105) forwards the original pre-update probabilities and bits except for the replaced INT4 branch. [The replacement](../tools/weight_tables/transcode.hpp#L36-L63) counts and walks **joint** leaves `q + 7`, MSB first. For example, −1 and +1 give `0110` and `1000`; zero is `0111`. The root splits nonpositive from positive. Changing the sign can change the entire path, not just the first decision. For +7 (`1110`), node 15 implies the last zero because `1111` is invalid. No separately terminated sign events appear.
* Fourteen prefix probabilities per matrix come from these signed counts. [Packing](../tools/packed11.py#L13-L34) takes 111 × 14 × 11 = 17,094 bits continuously, with two high zero pad bits at the end. The [format conversion](../tools/packed11.py#L54-L72) replaces the tag and side section of `FX2TFT01`, not the range suffix. All matrix tables are included even though not all entries need change. A new probability need not change the storage width.
* [One encoder](../tools/weight_tables/transcode.hpp#L9-L38) retains low, range, cache and pending run across tensors. The split is `(range >> 11) * p`. Normalization below 2²⁴ shifts, but a later carry can still change cached bytes. A table boundary does not flush them. [Five final shifts](../tools/weight_tables/main.cpp#L21-L30) occur once, after all tensors. Include the whole stream, even its preload and any unaffected prefix. Never add finalization again or allocate output by where a byte happened to settle.
* In the [pinned release tree](packed-eleven-release-data-ownership-inputs.json) under `src/cpp_infer/src/`, `opt/arena_build.cpp:42–52` and `weights_io_compressed.cpp:410–426` dispatch `FX2TFT11`. The latter at 222–257, 281–296 skips the initial cache byte and preloads four bytes once after the side section. Metadata and tensor decisions use the same decoder. At 326–352 the matrix reader gets 14 values, discards each temporary probability update, follows that tree and subtracts seven. Lines 391–405 include raw bytes on the same state and check table exhaustion. A reader can zero-fill at EOF; successful loading alone would not prove the byte boundary.
* Instead, the [existing control](packed-eleven-causal-weight-context-screen-control.json) reproduces the asset and both embeddings. All eight recorded wrapper and final child exits are zero. Both independent verifications report exact order, boundaries and canonical dump, and detect the mutation. They reconcile 434 tensors, 111 INT4 matrices, 5,868,864 matrix values and **2,901,120 normalizations + 5 shifts** per stream. This is reused evidence, not another execution. The [previous context comparison](packed-eleven-causal-weight-context-screen.md) did not price signs either.

## Two derivations, one pair

[Assembly](../tools/weight_integration.py#L41-L51) concatenates components. [UPX packs only the core](../tools/packed11_release.py#L55-L94) before assembly. No alignment or outer compression mixes the model with the donor. From offset zero, accumulate the [writer lengths](packed-eleven-release-data-ownership-assembly.json) in that order, then split weights using 16 header bytes and the rounded table length. Freeze this map before the EOF calculation. Half-open physical offsets in bytes:

| Region | cmix | archive9 |
|---|---:|---:|
| Packed code | 0–167504 | 0–167504 |
| Dictionary | 167504–267600 | 167504–267600 |
| Order | 267600–455294 | absent |
| Tag, tensor count, side length (8/4/4) | 455294–455310 | 267600–267616 |
| Packed tables including padding | 455310–457447 | 267616–269753 |
| Shared range through termination | 457447–3358572 | 269753–3170878 |
| Donor | absent | 3170878–96939466 |
| First three footer words | 3358572–3358584 | 96939466–96939478 |
| Weights length | 3358584–3358588 | 96939478–96939482 |

Independently read four little-endian int32s at EOF−16: `(D,O,P,W)` was `(100096,187694,0,2903278)` and `(100096,187694,93768588,2903278)` respectively. In `src/src/readalike_prepr/self_extract.h:99–110,151–205,217–252`, weights end at `N−16−P`, begin W earlier, and only the compressor subtracts O before D to reach the end of code. `src/src/runner.cpp:1085–1097` carries the order field forward without appending order data. A shorter model would move the payload, not save its bytes. Read `<8sII` at each start: `FX2TFT11`, 434, 2137. Use that length to find the suffix, not the writer's formula.

Both reconstructed layouts match the [extraction records](packed-eleven-release-data-ownership-readers.json) and each other at every shared boundary. All component lengths and SHA-256 values matched, including the donor. No gaps or overlaps. Both model slices equal `packed.bin` byte for byte; both suffixes match the [asset digest](packed11-asset.json). The two cores equal `candidate.core`. [File totals](packed11-release.json): 3,358,588 + 96,939,482 = 100,298,070 B before options.

## What the ceiling buys

Per file, merge overlapping intervals and sum the union lengths; add the two file totals, not the union of their coordinates. Independently, let `F = core + D + stored order + P` in bytes. Subtract the stated complement from each file length. Both methods agree for every row. The last columns are arithmetic **after deleting the entire indicated union** with a free inverse and zero baseline option cost. Neither is an observed effect.

| Scope | Complement per file | Pair union B | Current headroom B | Conditional shortfall B |
|---|---|---:|---:|---:|
| Range alone | F + 16 + 16 + 2137 | 5,802,250 | 4,924,604 | 3,041,710 |
| Plus tables | F + 16 + 16 | 5,806,524 | 4,928,878 | 3,037,436 |
| Plus possible tag, side length and weights word | F + 4 + 12 | 5,806,556 | 4,928,910 | 3,037,404 |
| Whole models plus weights words | F + 12 | 5,806,564 | 4,928,918 | 3,037,396 |
| Whole models plus whole footers | F | 5,806,588 | 4,928,942 | 3,037,372 |
| Stress only: also erase both packed cores | F − core | 6,141,596 | 5,263,950 | 2,702,364 |

The **5,806,556 B** field envelope excludes the fixed four-byte tensor count per copy but includes the four-byte weights length outside each model. Thus it happens to equal two model sizes. Complement: 455,310 + 94,036,204 = 94,491,514 B. Even the tag and length words are fixed-width in this layout: if retained they must be paid back. Under this envelope at most **4,928,910 B** may return as mandatory content, replacement and incremental costs combined before options. Equivalently, with no other net change, identical copies must each shrink by 438,823 B. No separately removable sign code was identified in the shared packed loader. No code or option saving credited; the stress row is not a permitted intervention. A new inverse or options could cost more.

All 12 file/row unions were invariant to duplicating the intervals and nesting another range interval. Extending weights one byte into the donor was rejected in all six archive cases. At 877,646 B of free removal the pair equals 99,420,424 B, leaving **zero** headroom; one byte less misses and one more clears. Even the narrow range row is too broad to exclude closure; expansion cannot fix that. This is B for physical coverage only, not a pass for signs. The mandatory residual is unknown. For the conditional 91,454,110 B target, erasing **all** 6,529,482 nonpayload bytes still leaves the donor **2,314,478 B over**. This is not an award update.

## Reproduction and limits

Read-only static checks on 25 December. The [input pins](packed-eleven-causal-weight-context-screen-inputs.json) and [control digest](packed-eleven-causal-weight-context-screen-result.json) anchor the two prior receipts; the ownership inputs also pin the release sources. Checked 27 distinct files by length and SHA-256, including the selected sources, receipts, executables, packed core and asset. `git -C build/weight-research-src rev-parse HEAD` returned `83f2603f3f7751da5f429fd32669807eb8510494`. The public search lead did not establish any local fact. No foreign producer search, codec, build, tensor decode or evaluation window.

Local trial directory: `build/packed11-sign-stream-removal-ceiling/`. `accounting.json` retains the inline Python bodies (`identity`, `trace`, `front`, `reverse`, `decision`) and numeric outputs. Invocation from checkout root for each body: `systemd-run --user --quiet --scope -p MemoryMax=8500M -p MemorySwapMax=0 -p CPUQuota=100% taskset -c 0 bash -c 'python3 -B -c …'` with the body shell-quoted. `front.json` stores the first output line of `front`. The reverse check reads it only after reconstructing both layouts. To reproduce the arithmetic without local build data, take each interval above, sort by start per file and add `max(0, end − max(start, prior_max_end))` with initial end zero. Compare to the EOF complements. Subtract 877,646 from the pair union for headroom or subtract the union from 8,843,960 for the conditional shortfall. Arithmetic alone does not authenticate the files.
