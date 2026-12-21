# Why the BITLSTM column is not a byte range

21 December 2026 UTC · [Registered diagnostic](brainfreeze-physical-weight-ledger.md) · [Public file identities](brainfreeze-weight-charge-reconciliation-files.json)

**A cost measured by repacking is not an inventory of bytes in the shipped file.** The parent paper trail provides a useful cost comparison, but it cannot support an exact weight-only ledger. This blocker is independent of which pair was used in benchmark test 108.

## Trace to the first missing boundary

The parent README (lines 62–66, 156–165, 342–346, 950–968) distinguishes two kinds of weights.[1]
The transformer comes from a separate appended container that each program extracts at startup and checks before use.[1]
The BITLSTM bit predictor instead uses three frozen sets compiled into the program, unpacked with it before coding starts.[1]
The sets total 24,579 BF16 values, or 49,158 B **before** packing, and are used by both programs.[1]
This is evidence about the design, not a verified decode.

Section 4.9, lines 1060–1103, looks like a physical split until footnote (5): “program is the packed size with these 49,158 B set to zero, weights is the packed size minus program.”[1]
The ablation preserves the layout of the uncompressed image, not a documented weight-only segment in the output.[1]

| Parent program, B | Packed image | Packed with table zeroed | Difference |
|---|---:|---:|---:|
| Compressor excluding fixed blocks | 211,438 | 188,741 | 22,697 |
| Decompressor at front of self-extractor | 183,885 | 161,189 | 22,696 |

I recovered the first size from the checked 4,042,564 B download minus the documented 3,831,126 B fixed blocks, not by adding the alleged split.[1]
The second is the decompressor size in the first table, not the whole archive.[1]
Subtracting the two zeroed sizes reproduces the second table exactly. The combined packed size also agrees both ways: 4,226,449 − 3,831,126 = 395,323 B, equal to the four cells of the split summed together. This checks the reporting, not the repacking experiment.

A one-byte transfer between the two columns of either row preserves its total. Thus exact addition alone cannot reject a misplaced boundary. With context-dependent packing, changing an input table can also change the cost of other bytes. The two differences are neither observed offsets nor bounds on independent spans. Even the same raw table has different reported costs in the two programs.[1]

Nor can we assume that this contribution cancels. Brainfreeze describes both a BITLSTM refit and a changed executable packer (README lines 77–86 and 139–152; CHANGES lines 23–29 and 75–82).[2][3]
The release trees give distinct blobs for both `src/bit_head_weights.h` and `tools_src/packer/cm_core.h`.[4][5]
This does not quantify the change or prove that every bit differs. The identical build wrappers hand off assembly to `build_and_construct_comp.sh` at line 53; they do not give weight-only output boundaries.[6][7]

**Stop at dependency tracing.** The parent alone defeats the requirement for complete coverage: compiled weights share a packed image and the retained evidence does not isolate them. Reopen only with release-specific packing records demonstrating independently delimited BITLSTM streams in each charged program, with exact lengths and a second way to recover the boundaries. If those streams do not exist, this definition of total physical weight cost is not applicable. Do not call the cost zero or use raw parameters, marginal sizes or a source container as the missing interval.

## What can be asked separately

The source trees also identify an entire `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` object in each release.[4][5]

| Release | Source bytes | Git blob, not a program offset |
|---|---:|---|
| cmix-neif-2.0 | 3,744,629 | `88048ac847cb69aef3874c3a4f50bb28ddd72701` |
| Brainfreeze v1.0 | 3,223,848 | `c2a250118a510b8d4b7ed97af17f70b4d10cdd81` |

A separate diagnostic could ask whether those **entire serialized files**, including their own framing, survive verbatim in both public programs for each release. A full blob match would test a much narrower claim than attributing all trained weights. A failure to find one would not establish absence of transformed copies. No binary placement or weight totals were evaluated here.

## Reproduction and limits

Only cached evidence from `build/brainfreeze-weight-charge-reconciliation/` was used. No new retrieval, builds, unpacking or execution. For `p` (parent) and `e` (entrant), compare `stat -c %s` and `sha256sum` for `.comp`, `.arch` and `.args` against the linked receipt. Independently check `Path.stat().st_size` and `hashlib.file_digest` with SHA-256. All six matched, including both empty records. Both corresponding READMEs list the full program digests.[1][2]

Check the recursive tree responses `ptree.json` and `etree.json` against the receipt revisions and require `truncated: false`.[4][5]
Compare the blob IDs from `git hash-object FILE` and independently from the Git blob prefix, decimal byte length, NUL and exact file contents. The following cached files matched their tree paths. The entrant tag in the source list resolved to the commit below; use that commit, not a floating tag, when checking the tree.

| Revision | Cached release text → path | Git blob |
|---|---|---|
| `35d1957a5074db802fc134126afc77b76d931761` | `parent.md` → `README.md` | `3f9e925f455dc79bcbe60e317185176628e27ea8` |
| `dd24b26ba10332d250e56eb5234a1ffb2b9bf900` | `entrant.md` → `README.md` | `d2a821abc3f2dd796837ef9448405189095a121f` |
| Entrant | `e-changes.md` → `CHANGES.md` | `6bcbb6a041c904ed52a2d6b1b7cc0a3d6b2714ac` |
| Both | `pbuild.sh` / `ebuild.sh` → `build.sh` | `990e275c57c8e336f6fd950040d287fbaa8e3e71` |

For each tree, the previous trial directory contained no files matching the blob size and ID of the full assembly script, `src/runner.cpp`, `src/bit_head_weights.h` or `tools_src/packer/cm_core.h`. The tree metadata identifies source objects, not how an output stream allocates its bytes. No claim of absence outside the examined records.

## Sources

[1] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/README.md
[2] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/README.md
[3] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/CHANGES.md
[4] https://api.github.com/repos/marwoelk/cmix-neif-2.0/git/trees/35d1957a5074db802fc134126afc77b76d931761?recursive=1
[5] https://api.github.com/repos/RileyLeff/cmix-neif-brainfreeze/git/trees/v1.0?recursive=1
[6] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/build.sh
[7] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/build.sh
