# Audit the portable donor boundaries and both weighed pairs

## Before measurement · 19 December 2026

Frozen key: `packed-eleven-donor-boundary-audit:47187ff68409a6c13896a02dfd60c564e401629a458278558a1dcdca080802c6`. Use the tracked receipts and assembly sources at `051908aa450dbfad8d56ccff9097d863e274ec8a`. Trial: `build/wt-integration/packed-eleven-donor-boundary-audit-gmLQYnFI`. Withhold byte comparisons until the independent range maps are recorded.

- Can we still attribute the entire payload to the independently retained portable donor, and the 1,862 B difference only to release machinery? The [previous diagnostic](packed-eleven-confidence-screen.md) checked a prefix, not all compressed bytes. This is an accounting audit with no new compression arm, no predictions about corpus regeneration or prize eligibility and no forecast of additional savings.
- Authenticate both `t-fixed` programs against the [asset manifest](../tools/late-artifacts.tsv), not the July award, an explicit-mode capture or bytes extracted from a new release. Pin both repaired files against the [original repair](dictionary-repaired-pair-result.json) and [native recheck](native-gate-baseline.json); pin both [packed11 files](packed11-release.json) separately. Control identities matter even at equal length. Require the independent [hosted fixture](hosted-reference/receipt.json) and the [qualified repeat](packed-eleven-exit-requalification-result.json); exclude the lost exit and never compare the short flush byte to the continued stream.
- Derive half-open ranges from the local portable source `83f2603f3f7751da5f429fd32669807eb8510494`, applied release diff and [assembly](../tools/weight_integration.py), reading the actual footer and framing. Separately derive ranges from the frozen component lengths and prior header evidence without reading footer fields or searching for matches. Require agreement before comparison. The [search lead](https://github.com/blahem/cmix-lex/blob/370e698f7ea62168cc64326ff97950c3dc212691/build_and_construct_comp.sh) appends dictionary and order without the transformer weights; do not use its layout.
- Compare the full declared inherited ranges of both archives to the independent donor in a read-only, streaming implementation that does not call the release builder. Check the 5,830 settled coding bytes after framing against the authenticated repeat. On separate bounded copies of the donor payload flip its last settled bit and remove its final byte, respectively. Demand the exact first mismatches, including EOF. No other mutations or repeats. Reconcile every component including order, dictionary, models, code and framing without gaps or double counting.
- Pass only if all checks hold, the pairs sum to 100,299,932 B and 100,298,070 B, and the 1,862 B difference and 877,646 B gap to 99,420,424 B follow before options. Unknown option charges stay unknown. Quarantine a verified attribution failure or incorrect total. Block on missing or conflicting evidence, ambiguous offset, failed negative control, unavailable isolation or any breached limit.
- Start epoch 1797687305. At most 5 min for authentication, 8 for maps, 7 for comparisons and 5 for accounting; 25 min total. Run only offline audit scripts in unprivileged Bubblewrap with read-only inputs, capped scratch under 5 GB, CPU 0, 8,500 MiB memory, no swap and a 240 s ceiling per invocation. Record the exact commands with the evidence. No codec execution, builds, replay, optional workers or coefficient tuning.

## Input authentication

The [input pins and isolation receipt](packed-eleven-donor-boundary-audit-inputs.json) cover six distinct program files, original and rechecked repair receipts, packed11 core files, source, component manifests, qualified repeat and inverse, and independent fixture. Both repaired files match the repair and recheck hashes, not their equal-length predecessors. The independent `t-fixed` files match the portable release manifest. The source revision agrees in both local trees. The full release diff matches the previously recorded pin; the change in `self_extract.h` restores order labels without changing the archive layout. No codec ran.

## Ranges frozen before comparison

[Half-open maps for all six files](packed-eleven-donor-boundary-audit-ranges.json) · [independent parser](../tools/donor_layout.py). Both derivations agree. Offsets are absolute, zero-based bytes.

1. From EOF: at the pinned revision, `src/readalike_prepr/self_extract.h:99–110,126–174,191–226` reads four little-endian 32-bit integers on x86-64: dictionary, compressor order, payload and weights. The archive stores **no order bytes** despite its nonzero order field. `build_and_construct_comp.sh` places order before weights in the compressor. `src/runner.cpp:1082–1097` appends the archive payload after the weights, then the 16-byte footer. The [repair](../tools/repaired_pair.py) and [packed11 assembly](../tools/packed11_release.py) preserve this layout. `runner.cpp:32,358–382,728–731,873–922,1001–1013` and `src/coder/decoder.cpp:3–8` put the first coded byte after a five-byte dictionary flag and big-endian length, then a 32-byte vocabulary. Here the flag is set, the length is 586,459,020 and the mask has 205 symbols.
2. From the front: sum code, dictionary, order (compressor only), weights, payload (archive only), footer. Use the [label core and order](label-integration-result.json), [model lengths](packed11-asset.json), original repair and [release](packed11-release.json). For the donor, subtract the [shipped dictionary and order](transformer-integration-packages.json), [shipped weights](transformer-donor-prefix-result.json) and 16-byte footer from its separately pinned compressor length. This gives 194,836 B of donor code, not the rebuilt baseline. Use the hosted payload length and [previous framing evidence](encoder-control-result.json) without reading any footer or locating matching bytes.

| Archive | Payload including framing | Settled coding span |
|---|---:|---:|
| Portable donor | [3,225,584, 96,994,172) | [3,225,621, 3,231,451) |
| Repaired | [3,171,809, 96,940,397) | [3,171,846, 3,177,676) |
| Packed11 | [3,170,878, 96,939,466) | [3,170,915, 3,176,745) |

## Streaming comparison

The [comparator](../tools/donor_compare.py) used 1 MiB reads, not hash equality as a substitute for comparing the inherited stream. On two separate scratch copies, the flipped bit first differed at payload offset 5,866 (185 → 184), and the final-byte deletion first differed at 93,768,587 (248 → EOF). Each copy occupied 93,769,728 allocated bytes; only one was live at a time.

The [comparison receipt](packed-eleven-donor-boundary-audit-comparison.json) records 93,768,588 matching bytes in **each** research archive versus the donor, without a first difference. All three settled spans matched the same 5,830-byte prefix of the qualified repeat. Its short flush byte was excluded. Code, dictionary and model matched between the two programs within each pair, and all available component hashes matched their receipts. The donor core lacks a separate published digest; its evidence is the two authenticated files, their agreeing maps and direct comparison of that span.

## Accounting and decision

[Pass](packed-eleven-donor-boundary-audit-result.json). The [accounting script](../tools/donor_accounting.py) counted each physical span once. The 37-byte header and settled prefix are part of the payload, not extra components. The two 16-byte footers are outside it.

| Bytes across both programs | Repaired | Packed11 | Saving |
|---|---:|---:|---:|
| Inherited framed stream | 93,768,588 | 93,768,588 | 0 |
| Packed code | 334,928 | 335,008 | −80 |
| Compressed dictionaries | 200,192 | 200,192 | 0 |
| Order (compressor only) | 187,694 | 187,694 | 0 |
| Compressed weights | 5,808,498 | 5,806,556 | 1,942 |
| Footers | 32 | 32 | 0 |
| Total before options | 100,299,932 | 100,298,070 | 1,862 |

This confirms the previous advantage; it adds no new saving. Packed11 consists of 3,358,588 B for the compressor and 96,939,482 B for the self-extractor. Excluding the inherited payload leaves 6,529,482 B of machinery, versus 6,531,344 B in the repaired control. The provisional gap remains 877,646 B. Option charges and any change from regenerating the stream remain unknown. The comparison supports a release-data inventory, not regeneration, restoration, generalization or eligibility.

## Execution record

`commands.json` in the trial directory retains the exact scope command, phase inputs, deadlines, gate and raw results. The measured Python entry points were `research.tools.donor_layout.ranges()`, `research.tools.donor_compare.audit()` and `research.tools.donor_accounting.reconcile()` in that order, after verifying the input pins. The originals were mounted read-only under `/r` with no home and loopback only. The supervisor used `systemd-run --quiet --user --scope -p MemoryMax=8500M -p MemorySwapMax=0 taskset -c 0 python3` to launch each unprivileged Bubblewrap phase; the only scratch volume was a fresh 256 MiB tmpfs. Both exits were zero in every phase; no memory events. Scope peak was 116,793,344 B. All four measured invocations together took 1.3509 s including sandbox setup, excluding development, tests and planning. Trial allocation was 77,824 B after saving commands. No optional workers; parent model usage unknown. Check the archived decision separately for planner usage.
