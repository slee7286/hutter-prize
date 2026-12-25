# Which writer produced the Brainfreeze sign stream?

25 December 2026 UTC · [Registered input check](packed11-causal-sign-transfer-gate.md) · Existing local sources only.

**The reader is pinned. The matching writer is not established.** The checkout has the expected identity of an export script, not its contents. That is insufficient to compare the original writer and reader independently. Stop before deriving a mapping. This does not imply that the implementation is absent upstream or that the rule cannot transfer.

## Why the file name does not decide it

- Brainfreeze v1.0 `README.md:66–75,230` describes separate magnitude and sign streams, a seven-weight predictor and links `train/export_np2.py` alongside the reader and model.[1]
- `CHANGES.md:90–94` calls the shipped 3,223,848-byte container **BFSGA002**.[2]
  Lines 96–100 describe a bounded-carry **FX2TFWP5** export in the training pipeline.[2]
  The two labels could refer to different stages. Neither spelling proves that the listed script emits the shipped stream or proves that it does not.
- `src/tf1/weights_io_compressed.cpp:645–653,806–807` separates the magnitude and sign decoders and points to parameters after their streams.[3]
  In `DecodeBfsgaInt4` (486,598–601), the predictor selects a context; the decoder reads a positive/negative bit in that context and applies the sign to the magnitude.[3]
  This distinguishes probability selection from an explicit XOR residual. Inverting the reader by hand would supply a hypothetical writer, not independent evidence of how this exporter handles the signs.
- The release tree supplies an entrant-only export entry and the older NP2 sources listed below.[4]
  The two NP2 helper blobs and `weights_compress_v3.py` match the parent exactly, but the reader changed.[4][5]
  Shared helpers alone would not identify which route ran. These are two related trees and one entrant's documents, not independent replications.

## Reproducible local check

Use the [frozen input inventory](brainfreeze-model-dependency-gate-sources.json) (`b728b7739ad920f3f0fa7ee94c23217b1e910cdec59e6f71d20c68468bcc682f`). Verify `etree.json` and `ptree.json` under `build/brainfreeze-weight-charge-reconciliation/` against the recorded SHA-256 and revision for each. Both complete tree responses passed. No network lookups. The table gives pinned entrant blob IDs, **not** hashes of downloaded files for the missing rows.[4]

| Path at `dd24b26ba10332d250e56eb5234a1ffb2b9bf900` | Bytes | Git blob | Local check |
|---|---:|---|---|
| `README.md` | 21,095 | `d2a821abc3f2dd796837ef9448405189095a121f` | matched |
| `CHANGES.md` | 19,356 | `6bcbb6a041c904ed52a2d6b1b7cc0a3d6b2714ac` | matched |
| `src/tf1/weights_io_compressed.cpp` | 36,974 | `a0828b4fcd9239189a9f2ab2ca1cb3a5558a364f` | matched |
| `train/export_np2.py` | 2,475 | `947b9a1c0f71cd4260fa426013bdb0d8c9836b1e` | not found |
| `TRAINING.md` | 16,860 | `04dbab7331f3b3261fb019d34b900611445697fa` | not found |
| `training/tf/3_train/export/np2/np2_container.py` | 30,845 | `f71b6379fc3a68ce06a6c7c756db00e3ef15d23c` | not found |
| `training/tf/3_train/export/np2/tf1_np_codec.cpp` | 42,703 | `92d8854e64680595c1c42fae79a6797e168f2547` | not found |
| `training/tf/3_train/export/export4/weights_compress_v3.py` | 63,573 | `cee3afc7a726dff0d8ff31570be1fe9ea2f6e2eb` | not found |

1. Match `entrant.md`, `e-changes.md` in the reconciliation cache and the reader in `build/brainfreeze-model-dependency-gate/e/` by size, `git hash-object --no-filters FILE` and independently hashing the Git blob header and bytes. Rechecked all 46 entrant inventory paths. The reader was a positive control independent of filename matching.
2. Look for renamed copies by length and exact Git identity under the checkout, including ignored builds. Filter non-hidden regular files to C/C++ sources and headers (`c`, `cpp`, `cc`, `cxx`, `h`, `hpp`, `hh`, `inc`), `cu`, `py`, `sh`, `rs`, `md`, `txt`, `patch`, `diff`, `ipynb`; skip symlinks, dependencies (`node_modules`), Python caches and sensitive names. Also check all filenames by size in the three Brainfreeze trial caches. None had even the expected sizes for the five missing rows. No archive extraction, model or program reads.
3. Query the same 528 distinct source/document IDs and entrant revision with `git --no-lazy-fetch -C DIR cat-file --batch-check='%(objectname) %(objecttype)'`, one ID per input line. The first enumeration hit a stale vendor libdwarf `.git` pointer. Its target directory was absent. Exclude that pointer, not an object store; 17 usable stores remained. None had the entrant commit or the five missing IDs. Of 206 distinct matching source/document blobs on disk, 161 were also available in Git; Git added no new matches.
4. In the matched text, a case-insensitive search for `bfsga|export_np2|np2_container|tf1_np_codec|sign_dec[.]|sign_enc[.]|sign predictor|sign.cod(er|ing)` identified only the three matched documents in the table. Token absence is not a proof of nonexistence. The stop condition is lack of an authenticated producer in the authorized evidence, not a claim about all possible caches.

**Reopen with** a release-pinned writer and its dispatch to BFSGA002, including the actual magnitude/sign streams, parameter serialization and traversal order. A later, separately scoped source review could start with the named export script and training notes, following only verified producer dependencies. If those stop at another format, require the missing conversion or an independently authenticated encoder record. Do not substitute a reader-derived inverse for the producer.

## Sources

[1] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/README.md
[2] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/CHANGES.md
[3] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/tf1/weights_io_compressed.cpp
[4] https://api.github.com/repos/RileyLeff/cmix-neif-brainfreeze/git/trees/dd24b26ba10332d250e56eb5234a1ffb2b9bf900?recursive=1
[5] https://api.github.com/repos/marwoelk/cmix-neif-2.0/git/trees/35d1957a5074db802fc134126afc77b76d931761?recursive=1
