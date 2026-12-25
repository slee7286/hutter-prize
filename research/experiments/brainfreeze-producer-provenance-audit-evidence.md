# Brainfreeze: the training export stops before the shipped format

25 December 2026 UTC · [Locked review](brainfreeze-producer-provenance-audit.md) · one release, not a replay.

**Reject direct export. Park replication.** The selected writer starts with `FX2TFWP5`, and the caller independently requires those eight bytes.[6][8]
The release describes `BFSGA002`, and its reader needs two extra lengths and different coding events.[2][3]
There are **zero** format conversions visible between that export and the documented copy/build step. Producing the described file from this export requires at least one other transformation; the actual count, implementation and even use of this intermediate for the released artifact are unknown. This supports B as a requirement, not a verified conversion. No pass and no claim that a converter does not exist.

## Why the instructions are not enough

The README associates the two-stream method with this exporter and reader (64–75), and the wrapper says the decoder is unchanged (3–8).[1][4]
But the change log distinguishes the shipped file from the training export (90–100).[2]
The guide describes the complete pipeline (3, 28–29) yet reports 3,292,874 B and FNV `0xb306a58a7e657f47` at the polished U8 export (180–185) versus 3,223,848 B and `0xd9a7e2cfa83ce2c0` at release (238).[5]
That 69,026 B difference is between **reported objects**, not an isolated sign effect: even the low-bit widths below differ. No weight or payload was opened. No transfer or local saving follows.

## Forward trace: what the selected writer would produce

1. Fix the documented 16-layer stage 4b, S8 model and QAT row input, `--u8-mlp-down --u8-halve-init-scale --epochs 4 --lr 3e-4 --export-np2` (guide 161–170, 189–199).[5]
   The main polish process passes its saved model and row file to the CPU export function (35, 361–371), which runs the v4 and v5 stages before the final writer (82, 869–880, 939–964).[7][8]
   Start the wire comparison at that writer's accepted v5 input, not at training. Its actual argument pattern is `PYTHON -B train/export_np2.py np v5.c5 weights.np2.c5.partial k fw np2 dead` (paths abbreviated), not the wrapper's `-I` usage example.[8][4]
2. The wrapper loads the adjacent training tree's Python module, changes one carry check to bound `K` by `min(capacity, len(B) − 2)`, calls the module's main, and optionally writes JSON (23–68).[4]
   The replacement target occurs exactly once in `encode_np` (589–591); it does not edit the return or write.[6]
   `np` dispatches a write, `np2` selects P5 rather than N5; `read` does not select another compressed writer (80–83, 683–747).[6]
   Input `FX2TFWC5` must reproduce under plain re-encoding; `k` forces the high-byte counting variant for eligible rounded floats (536–542, 703–723; helper 779, 974–986).[6][9]
3. Preserve v5 dictionary iteration order; apply dead-dimension handling and group permutations, including fast-weight layers and KDA groups sorted by key index and row start (91–119, 406–532).[6]
   A is the prefix ending at the last touched tensor, B the suffix. Simulate original A, reset INT4, zero-row, per-name scale and NP2 float models but not the template, then encode B; use its first K post-cache bytes as a little-endian number selecting permutations, and recode permuted A with fresh state (361–375, 559–618).[6]
   Each range encoder finishes with five shifts (444–506).[9]
4. `encode_np` returns magic `4658325446575035`, then four little-endian 32-bit fields at byte offsets 8, 12, 16, 20: tensor count, A count, stored A length and K; then A minus its cache byte and B minus cache and carry (619–620).[6]
   The file write, NP2 readback against permuted tensors and removal on mismatch/trivial permutation are at 723–740; the caller checks the log, renames and asserts `FX2TFWP5` (965–972).[6][8]
   These are source checks, not observed exits. Dropping `np2` would select `FX2TFWN5` if successful, not the target.[6]
5. The guide's remaining fingerprint edit, copy and build (199) cannot supply the missing streams.[5]
   `build.sh:43–56` calls `build_and_construct_comp.sh`, whose lines 12 and 232–250 copy the named weight file and concatenate it unchanged before a separate three-int32 package footer.[10][11]

## Independent consumer trace and discrepancies

Read from the C++ entry point, not the producer comments. All indices below are zero based; widths of entropy-coded symbols are tree depths, not physical byte charges.

- **Framing.** `load_compressed` (932–951) checks a whole-buffer FNV against the release value, then skips eight bytes; it does not test a magic literal.[3]
  `4246534741303032` is the ASCII spelling of the release's documented `BFSGA002`, not a measured prefix.[2]
  `Reader::u32` and `LoadId` (157–175, 645–659) read six native 32-bit words (little-endian target): the four roles above, **then** magnitude and sign lengths at 24 and 28, where the training writer already starts A at 24.[3][6]
  A instead starts at 32, followed by M, S, signed parameter bytes and B tail; each decoder skips a cache position then loads four bytes, with A backed up one byte (346–356, 650–653, 698–705).[3]
- **Traversal.** Both use name/template and metadata reuse flags; explicit metadata is one byte each for dtype and rank, four per dimension, one encoding byte with key mask `0x60` (producer 145–181; reader 672–794).[6][3]
  The reader folds key orders after tensor decoding and reconstructs B with K carried bytes at tensor `nA`, refreshing value models, not the whole metadata state (446–475, 694–706, 907).[3]
  For INT4W in B, row flags and width-conditioned four-bit `q + 7` trees agree structurally with the Python path (810–838 versus 187–207, 294–315); this does not verify byte identity.[3][6]
- **A diverges.** Python uses that same joint value code in A and B, with one flag immediately before each row, skipping empty rows but coding individual zeros as 7; 24 causal width buckets use prior absolute sums, MSB first, count limits 1023 for rows and 4095 for values (helper 487–501, 807–851, 929–935, 979–980).[6][9]
  The C++ A branch instead assigns role by name, consumes *all* row flags from M, then three decisions per live-row element, including zeros, in row order; role, width and oddness choose the tree, limit 2047, magnitude `2 × (symbol mod 4) + floor(symbol / 4)` (486–524, 796–809).[3]
  Even outside INT4W, non-key A values use 5 low bits for F32HC or 7 for BF16C versus the writer's 8; key or B uses 8 (840–875 versus 213–227).[3][6]
- **Sign state.** Each A INT4W consumes seven signed one-byte coefficients in order from the parameter region; the Python joint code emits no such array (564–566 versus 184–207, 619–620).[3][6]
  After magnitudes, transpose wide matrices, visit 32-row bands, 8-column tiles, rows then columns, skipping zeros (549–586).[3]
  For each nonzero the reader has the magnitude, coefficients, prior signed columns in that row, Gram and column sums from completed bands, row sums from finished tiles, the corresponding peer products and a constant 16 (568–629).[3]
  Down uses transposed up, key uses query and value uses key only if a same-block peer is present with compatible dimensions; otherwise the peer contribution is zero (526–562).[3]
  The code can compute these inputs before consuming the bit; producer agreement on peer availability, tensor order and coefficient selection is **unverified**.
  At 595–601, the clipped prediction indexes `33 × magnitude + prediction + 16`; the count decoder returns the **actual positive bit**, not an XOR residual.[3]
  Counts start at one each per file and adapt across tensors, halving above 4095 for signs; Gram and column history reset per tensor, row accumulators per band (331–333, 383–406, 564–576, 645–658).[3]

## Paper controls and stopping point

For a fresh, peerless 2×2 A INT4W example with rows `(0,+1)` and `(0,0)`, the joint path has decisions `0 | 0111 | 1000 | 1`; the B reader's subtract-seven rule recovers both live-row values.[6][3]
The A reader instead needs M decisions 0–1 `01` (row flags), 2–4 `000`, 5–7 `100`, then S event 0 at coordinate `(0,1)` with bit 1.[3]
With all coefficients zero the context is 49; changing just the intercept coefficient to 48 gives 50, not a different sign. These are illustrative stream-local indices, not offsets observed in the model. A separate list comparison rejected moving that sole sign to `(0,0)` despite an unchanged count. Swapping `lenM` and `lenS` against the order extracted from the six `r.u32()` assignments also failed at offsets 24 and 28. No codec ran.

A `.c5` suffix, comments, a decoder branch, an assumed XOR rule or even a fingerprint edit cannot demonstrate a compatible writer. **Stop blocked** on the second occurrence of [the missing writer](packed11-causal-sign-transfer-gate.md). Reopen only with an authenticated BFSGA002 write path or producer trace tying header, parameters, order, resets and events to this reader. No inference about independent local sign models.

## Source and verification record

One entrant and revision `dd24b26ba10332d250e56eb5234a1ffb2b9bf900`. Used the [frozen inventory](brainfreeze-model-dependency-gate-sources.json) and complete cached entrant tree (SHA-256 `13d59ee8c31a104c3f5cc52bb6b17d63efee1792dc4fc86390dba6fbb5ec5279`). Rows 1–3 were cached; rows 4–11 are the exact public GETs (199,802 B). Followed only the named invocation, selected writer, helper and documented package path. No additional candidate search or claim of repository-wide absence. No training inputs, alternative codec implementation, executable or model retrieved.

For each new row, `curl -q -fsS --max-time 18 --max-filesize 1000000 -o FILE URL` into the ignored trial directory. For every row, compare length and `git hash-object --no-filters FILE` with the tree, separately recompute Git blob identity with the length-prefixed blob header, then inspect the cited lines. All matched. Checked Python literals and patch occurrence by static parsing without importing the sources. Independent here means two directions of tracing by one reviewer, not independent witnesses or independent replications.

| Source | Path | Bytes | Git blob |
|---:|---|---:|---|
| 1 | `README.md` | 21095 | `d2a821abc3f2dd796837ef9448405189095a121f` |
| 2 | `CHANGES.md` | 19356 | `6bcbb6a041c904ed52a2d6b1b7cc0a3d6b2714ac` |
| 3 | `src/tf1/weights_io_compressed.cpp` | 36974 | `a0828b4fcd9239189a9f2ab2ca1cb3a5558a364f` |
| 4 | `train/export_np2.py` | 2475 | `947b9a1c0f71cd4260fa426013bdb0d8c9836b1e` |
| 5 | `TRAINING.md` | 16860 | `04dbab7331f3b3261fb019d34b900611445697fa` |
| 6 | `training/tf/3_train/export/np2/np2_container.py` | 30845 | `f71b6379fc3a68ce06a6c7c756db00e3ef15d23c` |
| 7 | `train/polish_frozen_q.py` | 15819 | `2f7b9f2ea9fe2c3c7c1c7f7c9d55c0fc4a45854e` |
| 8 | `train/train_qat.py` | 55865 | `5868e005a1f0cd1bba62b53edbebb8278c1b7177` |
| 9 | `training/tf/3_train/export/export4/weights_compress_v3.py` | 63573 | `cee3afc7a726dff0d8ff31570be1fe9ea2f6e2eb` |
| 10 | `build.sh` | 2578 | `990e275c57c8e336f6fd950040d287fbaa8e3e71` |
| 11 | `build_and_construct_comp.sh` | 11787 | `aca19b8dd284cbbc9765f18b8171dea1af428b0e` |

## Sources

[1] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/README.md
[2] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/CHANGES.md
[3] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/tf1/weights_io_compressed.cpp
[4] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/train/export_np2.py
[5] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/TRAINING.md
[6] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/training/tf/3_train/export/np2/np2_container.py
[7] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/train/polish_frozen_q.py
[8] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/train/train_qat.py
[9] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/training/tf/3_train/export/export4/weights_compress_v3.py
[10] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/build.sh
[11] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/build_and_construct_comp.sh
