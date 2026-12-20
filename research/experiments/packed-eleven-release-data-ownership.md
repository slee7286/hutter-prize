# Who needs the two packed11 model copies?

## Before measurement · 20 December 2026 UTC

Frozen key: `packed-eleven-release-data-ownership:feeab1f3f433552f76df7ed3e8784d4cf778236be0d6a78895497e740cfcabee`. Baseline `22a7a05dcecd9cc4253100099bae9c2f1ea9f08f`. Trial `build/wt-integration/packed-eleven-release-data-ownership-nd0bBCwd`.

- The [previous audit](packed-eleven-donor-boundary-audit-result.json) established physical equality, not which inputs each program must supply. Can the native compressor or self-extractor omit its own model, dictionary or order stream without assuming the other program or pre-existing files? Inspect both normal entry points in separate fresh directories. A distinct, already usable input path without that range would change the decision. An alternative CLI, a different predictor or a possible rewrite is not such a path. Do not infer necessity for individual bytes within opaque code.
- Authenticate the [input receipts](packed-eleven-donor-boundary-audit-inputs.json), [maps](packed-eleven-donor-boundary-audit-ranges.json), [hashes](packed-eleven-donor-boundary-audit-comparison.json), retained repaired and packed11 pairs, exact local source and release changes. Use only pinned local evidence, not the unverified T2 lead. Do not rerun the donor comparison. Freeze a forward ledger from writer order and receipts before deriving reader spans from startup and actual footer fields. Check asset identities independently at the end. Account once for the 93,768,588 B inherited payload including framing. Neither the 65,536 B fixture nor the 5,831 B short body adds a charge.
- Confirm 3,358,588 + 96,939,482 = 100,298,070 B against the repaired 100,299,932 B and target 99,420,424 B before options. Require 6,529,482 nonpayload bytes, 5,806,556 of them model data and 722,926 other bytes, with 1,942 B less model data and 80 B more packed code. Withhold the ownership verdict through exact coverage and hash checks. Displace one boundary by one byte and drop one model entry on separate in-memory copies. Both must be detected. No other arms or repetitions.
- Pass only with complete accounting and source-backed consumers for every model, dictionary and stored order range. Reject simple deletion if each copy has an independent mandatory consumer. Count only evidenced removable ranges net of known costs; unknown costs remain unknown. A reproducible reader/writer conflict or wrong total fails the ledger. Block on failed authentication, unclear source correspondence, dynamic access, framing, a missed control or any exceeded limit. No new savings claim.
- Start epoch 1797730068. Phase limits 5/7/10/5/3 minutes for authentication, physical ledger, reader trace, cross-checks and report; 30 minutes total. One CPU (0), 8,500 MiB memory, zero swap, 5 GB scratch, offline read-only inputs under unprivileged Bubblewrap. No codec, build, full replay, artifact changes, external experiment actions or workers. Record exact commands and resource receipts; versioning and automatic handoff are separate lab steps.

## Inputs

[Authentication and file pins](packed-eleven-release-data-ownership-inputs.json). Both trees are based on `83f2603f3f7751da5f429fd32669807eb8510494`. Unchanged readers matched Git blobs. The complete packed11 diff matched the previous pin. Three retained label builds had the same diff and core identity; the receipt selects one. The [repaired loader patch](../tools/weight_tables/release-loader.patch) reverse-checks there, order restoration is identical in both trees, and applying the [11-bit loader transformation](../tools/packed11.py) and dispatch substitution in memory gives the exact packed11 reader files. Both repaired identities agree with the original repair and native recheck, not their equal-size predecessors. The independently pinned program and component receipts and prior maps agree. This is source correspondence through retained build evidence, not a fresh reproducible build.

## Writer view, frozen before tracing the readers

The [forward ledger](packed-eleven-release-data-ownership-assembly.json) records absolute half-open spans, sizes and expected identities. Its [calculator](../tools/release_assembly.py) received component receipts, not the binaries, reader source or earlier maps. [Label integration](../tools/label_integration.py) stores order only in the compressor. [Repair](../tools/repaired_pair.py) replaces the dictionary. [Packed11](../tools/packed11_release.py) replaces code and weights. [Assembly](../tools/weight_integration.py) concatenates components without alignment, then appends four little-endian 32-bit counts. Both footers carry the order size. The archive alone contains the framed payload, charged once. Packed code is an opaque whole, including internal headers and any internal alignment.

| Packed11 region | cmix | archive9 |
|---|---:|---:|
| Packed code | [0, 167504) | [0, 167504) |
| Dictionary | [167504, 267600) | [167504, 267600) |
| Order | [267600, 455294) | absent |
| Model | [455294, 3358572) | [267600, 3170878) |
| Inherited stream | absent | [3170878, 96939466) |
| Footer | [3358572, 3358588) | [96939466, 96939482) |

Each model includes a 16-byte header and a 2,901,125-byte range stream. Between them, the 1,554 table values occupy 3,108 B in the repaired control and 2,137 B in packed11. The two high padding bits of the final packed table byte are not two removable bytes. The model subdivisions and 37-byte payload header are not additional charges.
