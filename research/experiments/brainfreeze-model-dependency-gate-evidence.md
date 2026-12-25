# Which model reaches the first prediction?

**25 December 2026 · Source review, not a run.** Both no-argument programs in both releases require their own embedded `.c5` on the main stream. The file read by the model is a temporary extraction, not a separate input. There is a real way to turn the transformer off, but it handles auxiliary streams. A neutral first prediction is not evidence of an unloaded model.

P = cmix-neif-2.0, E = Brainfreeze v1.0. See the [registration and retrieval log](brainfreeze-model-dependency-gate.md) and [revision and blob inventory](brainfreeze-model-dependency-gate-sources.json). Line numbers are one-based; paired locators are P / E. The releases share code; this is one comparison, not two independent demonstrations. Assume the named release builds, successful I/O, an ordinary Linux self path, fresh writable directories and intact `./comp9` → `./archive9` output, not arbitrary flags, edited streams or pre-placed files. The published commands and sizes identify the cases; they do not attest the binary control flow.[90][92]

## Four decisions

The [measured intervals](transformer-container-verbatim-gate-spans.json) are zero-based, end exclusive, in bytes. F is the release's `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`. In each row the initializer reads F before the main coder starts. The reverse trace ends at the same interval. No unresolved choice of source in these four paths.

| Release and main entry | Embedded interval | Length | Producer → initializer | Classification |
|---|---:|---:|---|---|
| P `comp9` | 297,923–4,042,552 | 3,744,629 | build appends P file → `-e` extracts F → P reader | required |
| P `archive9` | 183,885–3,928,514 | 3,744,629 | P compressor copies F after cut stub → no-arg decoder extracts F → P reader | required |
| E `comp9` | 287,643–3,511,491 | 3,223,848 | build appends E file → `-e` extracts F → E reader | required |
| E `archive9` | 174,535–3,398,383 | 3,223,848 | E compressor copies F after cut stub → no-arg decoder extracts F → E reader | required |

## Forward: which program and which file?

1. **Select the release.** `build.sh:44–57` runs assembly in a cleared environment and exports `run/cmix` as `comp9`.[89][91]
   `build_and_construct_comp.sh:6–27,52–74,119–163,193–251` fixes clang 18, seed 923, update limit 3000 and F.[1][2]
   It packs the profile-use image and saves `cmix_orig` before using the auxiliary builder.[1][2]
   The order is saved image, compressed hints, compressed order, mandatory nonempty F, then three little-endian 32-bit sizes (hints, order, F).[1][2]
   `makefile:35–45,59–91,147–154,180–186` selects 64-bit, the split linker script and TF1 objects; E builds the engine at `-Os` instead of `-O3`.[7][8]
   Only `cmix_aux` adds `-DAUX_BUILD=1`.[7][8]
2. **Select the entry.** The volatile marker reads the initial dash in the vector `-e enwik9 archive9` (`no_args.h:27–39`).[9][10]
   This vector is in the encoder-only tail (`encoder_split.lds:21,129,220–224`).[27][28]
   The packer takes the last file-backed LOAD start ND and image length NF, checks the cut, and ships the regular stub, not the probe (`build_packer.sh:45–63,159–175,195–222`).[29][30]
   Six fields at offset 120 include K, the compressed length needed to recover ND (`pack_tool.c:44–48,82–98`).[65][66]
   `self_extract.h:84–104,135–145` changes the archive prefix to stub plus K with decoded length ND, not NF.[21][22]
   The invalid-header branch that retains the full image would retain the encoder marker, not implement another working standalone decoder.[21][22]
   `stub.c:126–182` zero-fills the remainder of the inner image, so the dash survives in the compressor only.[39][40]
   The stub appends the outer path, length and marker to the inner memfd and preserves argv.[39][40]
3. **Extract locally.** `self_extract.h:18–57,111–184,192–242` gets the outer path from the `/proc/self/exe` trailer.[21][22]
   If unavailable it tries `cmix` or `archive9`, not another weight provider; `fx_open` exits on failure.[21][22]
   `selfextract_comp` subtracts the final 12 bytes and the three component lengths from the image size, then advances over hints and order to write F with `wb`.[21][22]
   `selfextract_decomp` reads two 32-bit integers (coded length, weight length); there is no separate dictionary block.[21][22]
   It copies F first, then `.ready4cmix_decomp`.[21][22]
   The latter path uses `BlockAusAbbild`, which checks both reads and writes (`helper_process.h:34–48`).[43][44]
   Both paths overwrite the temporary file for positive lengths. A zero length is not produced by this assembly and would not provide F in a clean directory.
4. **Follow the parent process.** `runner.cpp:917–969 / 920–972` expands empty arguments only for the full image.[3][4]
   The `-e` branch extracts before `RunCompression` (1079–1096,1134–1140 / 1082–1099,1137–1143).[3][4]
   After coding it concatenates `.decomp_bin`, F and the coded file, appends the coded and weight sizes and renames the result `archive9` (1152–1165 / 1155–1168).[3][4]
   `cat` writes the parts then the footer (`phda9_preprocess.h:917–931`).[55][56]
   With the dash gone, `argc == 1` selects `selfextract_decomp` before `RunDecompression` (1008–1027 / 1011–1030).[3][4]
   Explicit helper decoding goes through a different branch (1169–1179 / 1172–1182).[3][4]
   Main cleanup removes F after use (`selfx_clean.h:19–49`).[31][32]

### Challenge: can either main stream skip initialization?

- `Running()` and `Active()` require both `BlobForm` and `AuxStream` to be false (`transformer.h:143–165`): for flags 00, 01, 10, 11 the modeled enable bits are 1, 0, 0, 0.[15][16]
  `self_extract.h:65–72,167,176` launches separate `-D` commands for article order and hints.[21][22]
  Only uppercase `-D` sets blob mode in the release dispatch.[3][4]
  The child cannot set that flag in the parent. The auxiliary build can force the auxiliary flag but the release defaults `AUX_BUILD` to zero (`runner.cpp:102–104,958–969,811–815 / 102–104,961–972,814–818`).[3][4]
- `g_aux` starts false (`vocab_frozen.h:11–14`).[53][54]
  The five-byte length header uses the high byte's `0x80` for dictionary and `0x40` for auxiliary.[3][4]
  The writer clears only `0x80` before ORing flags; the reader masks both.[3][4]
  Therefore this inference requires a valid main length below 2^38, not just a false initial flag (`runner.cpp:170–199,207–211,793–815 / 170–199,207–211,796–818`).[3][4]
- Cross-check: the last active `text_start::Pack` holds the original vector and three slots. Outside slots it copies at most the input plus a marker per disjoint line.[69][70]
  It writes each final slot once plus six delimiter bytes (`text_start_pack.h:152–232`).[69][70]
  The vectors are populated by whole-file reads (`ip_pack.h:82–90`).[75][76]
  Even allowing 10 GiB of simultaneously resident dense data and slots without swap, twice that plus six is 21,474,836,486 B, below 274,877,906,944 B. This is a consistency check against the reported release scale, not a header measurement or memory qualification (P README:51–60,121; E README:188–200).[90][92]
- Missing F is not a request to regenerate or use a default. The selected reader opens F with `rb`, requests its full size, hashes the bytes read, checks a different literal per revision, skips eight bytes and invokes `LoadId` (`weights_io_compressed.cpp:737–756 / 932–951`).[5][6]
  Open failure calls `msg_stop(206)` and a fingerprint mismatch `msg_stop(207)`.[5][6]
  Both exit via `meld.h:6–8`.[59][60]
  P checks `0xaec368ac6a568632`, E `0xd9a7e2cfa83ce2c0`, matching their declarations (`transformer.h:154–157`).[15][16]
  These are source constants, not independent hashes of the downloads or proof against all corruption.

## Reverse: start at the first model-dependent output

- For normal coded bits, `Encoder::Encode:32–66` obtains the prediction before `Perceive`.[47][48]
  `Decoder::Decode:27–67` mirrors that order.[49][50]
  The first bit need not depend numerically on learned weights. Follow the first **evaluated** transformer row instead: the mixer input reads `tf1_slot_output` set from the slot prediction.[11][12]
  The byte update selects a live row from `Step` or neutral/off state (`predictor.cpp:554–555,1716–1796 / 514–515,2206–2286`).[11][12]
  `ObserveTfOnlyByte` also calls the same engine.[11][12]
  `Tf1Slot::SetProbs` maps the live row to legal bytes; neutral and off are distinct (`byte-mixer.cpp:3–24`).[81][82]
- `Tf1Engine::Step` can reuse cached probabilities, take prior rows, feed inserted tokens or feed a stream token.[13][14]
  For a computed row, follow `tf_out` back through `Feed` and its four-argument `opt->step` (`tf1_engine.cpp:317–326,422–465,572–719`).[13][14]
  Neither skipping nor `begin_article` selects a new model.[13][14]
  The optimized step can queue a token when `gelesen` is false.[23][24]
  Actual output uses `M.unembed.m` for logits and `M.plm_w` in the mixed softmax (`model_opt.cpp:1176–1207,1234–1238 / 1236–1268,1295–1299`).[23][24]
- Both fields come from the decoded tensor table `wf.T` in `OptModel::load` (`arena_build.cpp:86–98,118–138,230–239`), not from a generated replacement.[35][36]
  P's `LoadId` parses the main stream and carried data; E also partitions magnitude, sign and parameter inputs from that same buffer (`weights_io_compressed.cpp:477–502,726 / 645–679,921`).[5][6]
  `TransformerOptImpl` calls `M.load(path)` at construction (`model_opt.cpp:498–501,1212–1213 / 505–508,1273–1274`).[23][24]
  `Tf1Engine` sets a uniform initial row but unconditionally constructs that KVI8 engine before returning (`tf1_engine.cpp:354–408`); the reference path is not selected.[13][14]
  E's first-article hook resets fast weights, not the file selection (`predictor.cpp:613–617`, `tf1_engine.cpp:766–769`).[12][14]
- `Predictor` calls `AddMixers` and, under the resolved `Running()` gate, constructs `Tf1Engine` with `WeightsPath()` (24–49,170–193 / 24–51,149–172).[11][12]
  That path is F.[15][16]
  In the encoder, `Predictor` precedes `Compress` (820–824 / 823–827); in the decoder the header and vocabulary precede `Predictor`, which precedes `Decompress` (845–859 / 848–862).[3][4]
  The postprocessing dictionary is recovered later (872–880 / 875–883).[3][4]
  No call to pretrain on original text intervenes.[3][4]
  The decoder already has its own file and header; no original text, future decoded symbol or persistent encoder directory is needed for this initialization.

## Reconciliation and falsifier

Use the [file lengths](brainfreeze-weight-charge-reconciliation-files.json), tree blob sizes W and previous span receipt, without reopening the binaries. For compressor length C, interval = `(C − 12 − W, C − 12)` in start/end notation. For archive length A, the writer places F at cut prefix size D, so end = D + W; the reader starts at A − 8 − coded length − W. P's reported D = 183,885 B independently agrees (README:1060–1068).[90] For E, 174,535 B is the frozen start, **not** an independent build measurement. The implied coded lengths 85,417,870 and 85,467,995 B are the measured suffixes less eight, not independently read footer values. Both fit the signed fields. No conflicting extent; this equality does not authenticate the generated headers.

The reverse check started at consumption rather than embedding. A separate read checked 64 line anchors across 17 reauthenticated files per revision, including the coder calls, slot, logits, tensor loads, filename, both constructors and both writers. This checks the manual trace, not an independent build. For each row compare `(start, end, tree blob ID)` with the frozen same-release match. All four intact tuples matched. Moving both ends by +1, decreasing just the end by 1, or replacing just the blob ID with the other release's each rejected all four. These are ledger controls, not loader tests.

A reachable, successful main entry that selects another provider or reaches coding without the load reverses this decision. A conflicting generated layout would suspend it pending an authenticated assembly manifest or authorized pre-prediction read trace. The result says nothing about the exact first nonuniform row, whether every stored byte is necessary, or how much a different encoding could save.

## Sources

[1] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/build_and_construct_comp.sh
[2] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/build_and_construct_comp.sh
[3] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/runner.cpp
[4] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/runner.cpp
[5] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/tf1/weights_io_compressed.cpp
[6] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/tf1/weights_io_compressed.cpp
[7] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/makefile
[8] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/makefile
[9] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/no_args.h
[10] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/no_args.h
[11] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/predictor.cpp
[12] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/predictor.cpp
[13] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/tf1/tf1_engine.cpp
[14] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/tf1/tf1_engine.cpp
[15] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/transformer.h
[16] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/transformer.h
[21] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/readalike_prepr/self_extract.h
[22] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/readalike_prepr/self_extract.h
[23] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/tf1/opt/model_opt.cpp
[24] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/tf1/opt/model_opt.cpp
[27] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/encoder_split.lds
[28] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/encoder_split.lds
[29] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/tools_src/packer/build_packer.sh
[30] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/tools_src/packer/build_packer.sh
[31] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/selfx_clean.h
[32] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/selfx_clean.h
[35] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/tf1/opt/arena_build.cpp
[36] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/tf1/opt/arena_build.cpp
[39] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/tools_src/packer/stub.c
[40] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/tools_src/packer/stub.c
[43] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/helper_process.h
[44] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/helper_process.h
[47] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/coder/encoder.cpp
[48] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/coder/encoder.cpp
[49] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/coder/decoder.cpp
[50] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/coder/decoder.cpp
[53] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/vocab_frozen.h
[54] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/vocab_frozen.h
[55] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/readalike_prepr/phda9_preprocess.h
[56] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/readalike_prepr/phda9_preprocess.h
[59] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/meld.h
[60] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/meld.h
[65] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/tools_src/packer/pack_tool.c
[66] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/tools_src/packer/pack_tool.c
[69] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/text_start_pack.h
[70] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/text_start_pack.h
[75] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/ip_pack.h
[76] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/ip_pack.h
[81] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/src/mixer/byte-mixer.cpp
[82] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/src/mixer/byte-mixer.cpp
[89] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/build.sh
[90] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/README.md
[91] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/build.sh
[92] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/README.md
