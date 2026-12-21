# Does each release carry its transformer container twice?

## Before measurement · 21 December 2026 UTC

`transformer-container-verbatim-gate:9a38f9fc5bdacfdb7bcb3907ac5fa946a1e07a41feb6b102c127022ad0fd9300`

**Pilot 3/6 · Advance / Diagnose, no override.** Keep the [selected decision](archive/brainfreeze-physical-weight-ledger/decision.json). The all-weight audit needed BITLSTM boundaries that a zero-and-repack table cannot supply. No new witness makes that instrument preferable. The donor-only lower bound is [already known](adaptive-ctw-discount-evidence-gate-evidence.md). Complete serialized transformer objects, including framing, have independent identities and could explain the scale of the public difference. Check just those objects.

**Inputs.** Baseline `8d3be1f8ea5245da4583b04f2ab1e2b6c0fc392d`. Freeze the [program receipt](brainfreeze-weight-charge-reconciliation-files.json) (`d4336ebd7ddc7089e7b0aaf5ee1ba22cfed5912e1aa0e1e7fa13f6917a961963`) and [source tree evidence](brainfreeze-physical-weight-ledger-evidence.md) (`ab88dbf438a9fac3bf4e38bde2e2aeaff5d5ed75a3a9cb01a5b540151cfdb164`). Recheck all four files and both empty argument records. Require the exact `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` entries in the cached trees: parent 3,744,629 B `88048ac847cb69aef3874c3a4f50bb28ddd72701`, Brainfreeze 3,223,848 B `c2a250118a510b8d4b7ed97af17f70b4d10cdd81`.

**Retrieval rule.** Use the local Git object store or complete bytes already in the release cache. If no loose copy is available, try the exact-length spans preceding 0–4,096 trailing bytes of each cached compressor, accepting only the full precommitted Git object ID (including the Git blob header) confirmed by `git hash-object`. No marker, inferred length, reconstruction or download. No match at this gate means **blocked**, not absent. Freeze the complete references before counting. Compressor retrieval would establish existence, not multiplicity; disclose this selection and reserve both self-extractors for the full searches. No cross-program offsets or count hints to the independent method.

**Checks.** Test both search methods on scratch data: exact at nonzero offset, two copies, mutated first framing byte, truncated copy. Require exact starts, including overlaps. Then scan all four programs for both references with an overlapping full-byte search. Independently enumerate suffix candidates by regex and compare the entire candidate at every possible matching start. Require equal half-open spans, full byte and Git identity verification and no overlaps. A validated zero or multiple corresponding hits or any other-release hit rejects the uniform one-copy claim. Block on missing evidence, failed controls, ambiguity, disagreement or cap. No retries or substitutions.

**Forecast and decision.** Exactly one corresponding hit per program and no cross-release hits would imply 520,781 B less per file, 1,041,562 B gross across the pair. Parent minus entrant totals of 531,061 B and 480,006 B would leave +10,280 B and −40,775 B respectively outside these containers. Reconcile each program and total independently. Pass advances a separate decoder-use and transfer assessment; fail requires packing evidence before considering transformations. Neither branch identifies payload, all weights, test 108, runtime use or local savings.

**Limits.** One integrator, no workers. Offline, static, read-only inputs in `build/brainfreeze-weight-charge-reconciliation/`; preflight and scratch under `build/transformer-container-verbatim-gate/`. One CPU (`taskset -c 0`, 100% quota), 8,500 MiB memory, no swap, 5 GB extra disk. Up to 20 minutes: 4 retrieval, 3 controls, 7 primary search, 4 verification, 2 accounting. No builds, codec runs, submitted program execution, network retrieval, contact or publication of binaries. No corpus, trace or packed11 access. Git checkpoints and post-grade planning separate.

## Measurements

The [span receipt](transformer-container-verbatim-gate-spans.json) records the inputs, full references, controls, both searches' agreed offsets and separate charges. `p` is cmix-neif-2.0; `e` is Brainfreeze v1.0. `stat -c %s` and `sha256sum` agreed with Python sizes and digests and the frozen receipt for all four programs and both empty `.args` files.

**Reference selection.** Neither object was available separately in the local Git store (`git --no-lazy-fetch cat-file --batch-check`). In each `.comp` the first exact Git identity occurred with 12 trailing bytes. For length `L` and trailer `t` in ascending order, hash the last `L` bytes before `t` with SHA-1 over `b"blob " + str(L).encode() + b"\0"` followed by the bytes. Confirm with `git hash-object --stdin` and `git hash-object --no-filters` on the saved copy. The expected identities came from the pinned trees, not the programs. This selected for compressor presence, **not** for one copy. Neither self-extractor supplied reference bytes or offsets.

**Controls.** For each complete reference `b`, use prefix `b'\xff\x00\n'`. With one copy both searches found start 3. With two separated by `b'!?'` they found 3 and `5 + len(b)`. Flipping bit 0 of the first byte or dropping the final byte of the single copy gave no hits. Both methods passed all eight fixtures. [Small tests](../../tests/test_container_spans.py) cover overlaps and disagreement separately.

**Search.** The [search helper](../tools/container_spans.py) scanned for both objects in each file, allowing overlapping starts. The independent pass read files in reverse order and tested whole slices at every literal suffix occurrence without using primary offsets. Each method made eight comparisons. All four corresponding hits agreed, no opposite-release hits appeared, and there were no overlapping charges. `cmp` against the saved reference and `git hash-object --stdin` confirmed every span.

| Program | Whole file (B) | Zero-based span [start, end) | Container (B) | All other bytes |
|---|---:|---:|---:|---:|
| p.comp | 4,042,564 | [297923, 4042552) | 3,744,629 | 297,935 |
| p.arch | 89,346,392 | [183885, 3928514) | 3,744,629 | 85,601,763 |
| e.comp | 3,511,503 | [287643, 3511491) | 3,223,848 | 287,655 |
| e.arch | 88,866,386 | [174535, 3398383) | 3,223,848 | 85,642,538 |

The parent pair is 7,489,258 + 85,899,698 = 93,388,956 B. Brainfreeze is 6,447,696 + 85,930,193 = 92,377,889 B. Subtracting entrant from parent gives 520,781 + 10,280 = 531,061 B for the compressor and 520,781 − 40,775 = 480,006 B for the self-extractor. In the latter, the prefix shrank by 9,350 B and the suffix grew by 50,125 B. The suffix is not an identified payload.

### Reproduction with the pinned cache

Retain `p.c5`, `e.c5`, `primary.json`, `verification.json` and `accounting.json` in ignored trial scratch only. After authenticating both references as above, the following checks the spans and charges from the repository root with `python3 -B`:

```python
import json, subprocess
from pathlib import Path
from research.tools.container_spans import direct, verified_bytes

trial = Path('build/transformer-container-verbatim-gate')
inputs = Path('build/brainfreeze-weight-charge-reconciliation')
receipt = json.loads(Path('research/experiments/transformer-container-verbatim-gate-spans.json').read_text())
blobs = {k: (trial / (k + '.c5')).read_bytes() for k in ('p', 'e')}
for name, row in receipt['search'].items():
    data = (inputs / name).read_bytes()
    hits = {k: direct(data, b) for k, b in blobs.items()}
    assert verified_bytes(data, blobs, hits) == receipt['charged_bytes'][name]['container']
    assert json.loads(json.dumps(hits)) == row['agreed_spans']
    for k, spans in hits.items():
        for start, end in spans:
            part = data[start:end]
            subprocess.run(['cmp', '-', trial / (k + '.c5')], input=part, check=True)
            oid = subprocess.check_output(['git', 'hash-object', '--stdin'], input=part)
            assert oid.decode().strip() == receipt['references'][k]['git_blob']
```

## Decision · pass (measured)

The forecast held exactly. The two serialized transformer copies, including framing, shrank by **1,041,562 B**. Everything outside them grew by **30,495 B**, leaving **1,011,067 B** less in the public pair. Neither release omitted a copy or packed it only in transformed form. A missing, additional or opposite-release full match on these same inputs would overturn the finding; disagreement between methods would suspend it.

This is a physical partition, not a controlled change of predictor. An embedded file could be unused, and changes in packing, code and payload could offset one another. We did not isolate all weights, measure prediction, identify the test 108 files or qualify a local saving. Advance only to a separate assessment of how each standalone program obtains the model before prediction. Presence does not mean either copy is removable.

**Routing pilot 3/6.** One decision resolved, no override, repeated blocker or failed verification. From lab entry to accounting: 4.95 minutes (13:12:19–13:17:16 UTC); the five steps took about 11, 102, 22, 17 and 16 seconds respectively, including helper development and checks. CPU 0, 100% quota, 8,500 MiB ceiling, swap disabled. Largest recorded search-process RSS 125,540 KiB; trial disk allocation sampled at 6,995,968 B, not a peak. No builds, codec phases, optional workers or new source downloads. Parent usage and eventual local net savings unknown. Post-grade planner usage is separate in the archived decision.
