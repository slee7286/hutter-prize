# Can two later windows be checked against the original donor?

## Before measurement · 20 December 2026 UTC

`continuous-donor-extension-gate:f570ee553b879262d5e9f7b9a026027cbbee545f4fa04d66246732c75cace393`

Baseline `ea4e881ca78d924b9fb37f406047a5bed57e4548`; trial `build/wt-integration/continuous-donor-extension-gate-4RyTqmWW` with keyed preflight. Exploratory acquisition, not a prediction or compression comparison. The [evidence audit](fx2-intermediate-evidence-readiness-gate.md) found zero usable later windows. Expect an early extension to be feasible given the observed prefix time, but neither sustained throughput nor memory is known. No tuning or repeats.

- Freeze the [identity pins](fx2-intermediate-evidence-readiness-gate-identity.json), [alignment](fx2-intermediate-evidence-readiness-gate-alignment.json), [original encoder](encoder-control-result.json) and [logging capture](packed-eleven-confidence-screen-capture.json). Require the same patched transformer source, Clang 17 profile, seed 923, update limit 3000, complete dictionary pretraining, weights, 205 symbols and original 37-byte header declaring 586,459,020 bytes. Retain packed11 at 3,358,588 + 96,939,482 = 100,298,070 B versus repaired 100,299,932 B and target 99,420,424 B. Both 2,903,278 B models, both 100,096 B dictionaries, one 187,694 B order and all 93,768,588 donor payload bytes stay fixed. No framing, option or program saving.
- Verify identities and emission/lookahead semantics (6 minutes). Prepare one instrumented diagnostic build, independent position/grid and donor checks (6 minutes). Require rejection of one shifted bit, an altered reference and a changed donor byte on disposable controls. Require both directions to check the native first 65,536 bytes and archived 524,288 grid values at that boundary before continuing. Use one continuous history, no resets or terminal flush.
- Once each, decode then re-encode through byte count 200,704 in fresh isolated sandboxes (8 minutes total, 240 s maximum per phase). The encoder gets only the intermediate data, header, common build/assets and historical prefix controls, not decoder predictions or donor body. The outside grader owns comparisons. Keep `[65536,131072)` and `[131072,196608)` separate; the last 4,096 bytes are a fixed guard, not a third sample. Record decoder logical input consumption including lookahead and pre-update bit positions, grids and labels. Compare all settled bytes from donor body offset zero, covering the dependencies through 196,608; mutate a settled byte past the prefix dependency as a check. Retain separate CPU, wall, peak memory, swap, scratch and exit evidence.
- Compare and report (10 minutes). Pass only with valid controls, both complete windows, all 1,048,576 later bits aligned, independent donor coverage and resource compliance. Fail on a demonstrated later divergence, record its first offset and quarantine. Stop on invalid controls, missing provenance or accounting, insufficient settled output or a limit. No extension or retry. No full replay or candidate; a pass permits consideration of an early diagnostic only.

Time starts after registration. One CPU (0), 8,500 MiB RAM, no swap, 5 GB added allocated scratch and 30 minutes total. Use separate `systemd-run --quiet --user --scope -p MemoryMax=8500M -p MemorySwapMax=0 taskset -c 0` scopes, offline Bubblewrap for build and codecs. One integrator, no optional workers, no scheduling or publication to judges.

## Can the original byte stream adjudicate a bounded replay?

[Verified inputs](continuous-donor-extension-gate-inputs.json). Both programs, donor and embedded payload, 121 source files, build inputs, replay invocation, native bytes and old grid agree with the retained pins. The [public implementation](https://github.com/kaitz/fx2-cmix/tree/04c5806f99b9b0fa8572be8c8063b4324ec405de/src/coder) has the same normalization pattern and prediction/update order. Its runner is not the transformer driver. Use only the pinned local source for execution.

`src/coder/encoder.cpp:6–8,14–42` appends the common high byte of the two endpoints during normalization. Later bits cannot change that byte. The vector is normally written to the file only by `Flush`, which appends a terminator. Expose the vector instead, without calling `Flush`. `decoder.cpp:3–13,20–38` loads four bytes initially and consumes one byte per matching normalization. Count successful logical reads, including the preload and the normalization after the last bit, exclusive of the 37 B header. Cross-check against the stream's logical position and the encoder's vector length plus four at each boundary. Reject EOF instead of accepting the stock zero fill. The guard must settle at least those four lookahead bytes beyond the second window; a final flush cannot serve as evidence.

## What the original archive confirms

[Capture and checks](continuous-donor-extension-gate-capture.json) · [instrumentation](../tools/donor-extension.patch) · [isolated driver](../tools/continuous_replay.py) · [independent arithmetic](../tools/donor_extension.py) · [outside comparison](../tools/verify_extension.py)

Before either codec, the outside arithmetic calculation reconstructed all 5,830 settled prefix bytes from the historical grid and native labels. It detected a one-prediction grid shift, an altered reference and a changed donor byte at body offset 5,829. The new diagnostic kept the original header in both directions. Each process checked the independent prefix and old grid before crossing byte 65,536. Only the decoder received the original payload. The fresh encoder received its 37-byte header and the decoded intermediate, **not** the donor body or the decoder's trace. Both used the same 454,984 B diagnostic executable, weights and 411,996 B expanded pretraining dictionary. This executable is not a release component. The two embedded dictionaries are still 100,096 B each.

| Intermediate end (exclusive) | Purpose | Bit records in span | Decoder body bytes read | Encoder body bytes settled |
|---:|---|---:|---:|---:|
| 65,536 | Native identity control | 524,288 | 5,834 | 5,830 |
| 131,072 | First window | 524,288 | 11,116 | 11,112 |
| 196,608 | Second window | 524,288 | 15,794 | 15,790 |
| 200,704 | Guard only | 32,768 | 16,122 | 16,118 |

All absolute positions, final integer probabilities and MSB-first labels agreed. The outside calculation also reproduced the four settled counts from each trace and the exact unflushed body. With no guard the second window would be four bytes short. With the fixed guard **all 16,118 bytes matched** the published `build/late/t-fixed/archive9` at `[3225621,3241739)`, 324 bytes past the dependency for the second window. Flipping the last required donor byte was caught at offset 15,793. Dropping one prediction at the first window was caught at bit 524,288, even though the two adjacent values and labels were identical. The final four bytes needed to check the entire guard are not settled; the guard is not an evaluation window.

## Resource receipts

| Direction | Wall s | CPU s | Scope peak B | Swap peak B | Sampled scratch peak B | Child / wrapper exit |
|---|---:|---:|---:|---:|---:|---|
| Decode | 49.137 | 49.131252 | 5,836,800,000 | 0 | 15,478,784 | 0 / 0 |
| Encode | 48.331 | 48.346761 | 5,748,932,608 | 0 | 15,294,464 | 0 / 0 |

Each processed 200,704 bytes once on CPU 0 in a fresh offline namespace and separate 8,500 MiB scope. Wall time is the wrapper interval. CPU is the scope's `cpu.stat` delta around supervision, including the sandbox probe, setup and extraction. The build's waited-child counter missed descendant CPU; a 0.3 CPU-second synthetic control reproduced the issue. The corrected counter measured 0.357029 s including supervision **before either codec ran**. No build CPU estimate or repeat. A sparse-file probe succeeded and an exit-7 probe was rejected.

Scratch samples are allocated blocks on private filesystems, not the PPMd mapping length or a hard peak. The retained trial occupied 452,202,496 B after receipts. Even adding both private filesystem capacities (512 + 16 MiB) gives 1,005,850,624 B. These short diagnostics do not establish full-run resource limits.

For a read-only check from the repository root, use `python3 -B -m research.tools.verify_extension build/wt-integration/continuous-donor-extension-gate-4RyTqmWW` under the same scope as the capture. Check the local receipt hashes against the public record first. `decode/restored` holds the continuous intermediate; `decode/records` and `encode/records` contain seven-byte little-endian tuples (absolute bit u32, grid u16, label u8). The grid denominator is 65,536. Keep history from byte zero. The capture records exact commands, pins and separate slice boundaries; raw material stays local.

## Decision

**[Pass: acquisition only](continuous-donor-extension-gate-result.json).** Both later windows are now available for a bounded test of how much loss remains where the [causal weighted vote](causal-multimatch-novelty-gate.md) differs from the latest continuation. Use the prefix for identity and history only. Keep the two windows separate and exclude the guard. These are adjacent early windows, not representative samples. Neither the vote nor a changed codec was tested. There is no measured saving: the pair remains 100,298,070 B, 877,646 B above target before options.
