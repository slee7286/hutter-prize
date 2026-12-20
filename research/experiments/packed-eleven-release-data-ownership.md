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

## Reader view: which input is available when?

[Reader ranges and dependency record](packed-eleven-release-data-ownership-readers.json) · [footer and model reader](../tools/release_readers.py). These are static observations, not executions. The reader phase had neither the writer ledger nor the donor maps mounted. Line numbers refer to the pinned local source trees. `makefile:68–100` links the optimized model and both loaders.

**Compressor.** With only `cmix` and the corpus, `src/runner.cpp:1046–1072` enters `-e`. `src/readalike_prepr/self_extract.h:151–205` opens `cmix` by name, reads the final `HeaderInfo`, subtracts dictionary, order, weights and footer lengths, and writes the core and the three assets. It overwrites `.tfweights` locally. Only **after** prediction and coding does `runner.cpp:1082–1097` copy `.decomp_bin`, `.dict.comp` and `.tfweights` into `archive9`, then append the stream and updated header. A future output cannot supply those inputs.

**Self-extractor.** With only `archive9`, `runner.cpp:1001–1028` takes the no-argument branch. `self_extract.h:217–252` opens that archive and subtracts dictionary, weights, payload and footer lengths. It writes its own `.tfweights` and `.ready4cmix_decomp`. It neither opens `cmix` nor reuses the encoder's working directory. The stream's nonzero transformed length selects the predictive path, not the stored-file shortcut (`runner.cpp:873–922`).

**Both models.** `runner.cpp:836–852,904–922` passes the extracted path into `Predictor`. Default options (`96–115,149–192`) select neither supplied distributions nor PPMd-only mode. `src/predictor.cpp:211–255,381–383` requires 205 symbols and creates `TransformerOpt`, not an LSTM. In `cpp_infer/src/opt`, `model_opt.cpp:270–271,549–562` loads the path, and `arena_build.cpp:42–85` dispatches on its magic, checks configuration and requests tensors. `cpp_infer/src/weights_io_compressed.cpp:281–290,330–352,400–426` reads the model, uses `FX2TFT01` in the control and `FX2TFT11` in packed11, and consumes the table and range stream. The raw loader (`weights_io.cpp:65–80`) also requires a file at that path. It is not a missing-weight fallback.

`src/coder/encoder.cpp:14–23` and `decoder.cpp:20–31` both predict before observing the bit. `Predictor::Perceive` updates the byte distribution; `TransformerByteUpdate` steps the model except at piece boundaries. The PPMd distribution at a reset does not replace the transformer for the rest of the piece. The mixer receives these probabilities and feeds the next predictions (`predictor.cpp:479–501,546–587,690–713`). `--transformer` is rejected in these native modes. `--load-transformer-probs` can bypass inference only with separate supplied distributions; it does not remove native extraction. Diagnostic-only modes are not the measured release paths (`runner.cpp:201–301,1075–1080`).

**Both dictionaries.** Each process removes any stale `.dict`, runs its own executable in `-d` mode on the extracted dictionary, checks subprocess success and verifies the recovered size and hash (`self_extract.h:58–96,174–205,236–245`). The helper uses the ordinary decode branch, not recursive native startup (`runner.cpp:940–995,1124–1127`). The verified file feeds predictive pretraining and text handling (`src/preprocess/preprocessor.cpp:18–47,108–122,151–155,245–271`). FXCM also looks up `.dict` by name (`src/models/fxcmv1.cpp:419–432,4806,4819–4821`). Its conditional file lookup does not bypass the mandatory verification.

**Order.** Only `cmix` decodes `.order_labels` and reconstructs `.new_article_order` (`self_extract.h:128–148,190–201`). `src/readalike_prepr/article_reorder.h:92–154` remaps positions, appending any unused IDs, before `phda9_preprocess.h:851` consumes the reordered file. Filling omitted IDs does not reconstruct the chosen permutation without labels. The inverse instead reads page IDs from restored data and sorts them (`phda9_preprocess.h:867`, `article_reorder.h:34–40,68–79,166–176`). The archive's order-size field is metadata, not an order stream. The fixed footer still occupies 16 bytes; shortening it would require a format change.

## Cross-check

[Cross-check receipt](packed-eleven-release-data-ownership-check.json) · [checker](../tools/release_ownership.py). The reader and writer agreed on every physical range in all four files. All 18 nonpayload ranges matched their expected hashes. The inherited payload uses the previous audit's verified spans within the reauthenticated archives; no donor comparison was repeated.

On one in-memory copy of the packed11 archive map, moving the dictionary/model boundary from 267,600 to 267,601 preserved coverage and total length but failed the dictionary boundary check. Removing the archive model entry on another copy failed the component-set check. Neither mutation touched a release file.

The four offline processes took 0.7059 s combined wall time, excluding source review and lab operations. Peak scoped memory was 20,086,784 B. The local trial, including `commands.json`, occupied 86,016 B on disk at measurement. Host: Ryzen 7 5700X3D, Linux 7.0.0-44-generic x86_64. Each receipt records its scope and termination checks.

## Decision

[Pass: ownership resolved; reject simple deletion](packed-eleven-release-data-ownership-result.json). The compressor needs its model before it creates the archive. The standalone archive cannot depend on the compressor. Both need their own verified dictionary, and the compressor alone needs the order stream. These five ranges total 6,194,442 B in packed11. No existing standalone path supplies a missing object.

| Charged bytes across the pair | Repaired | Packed11 | Saving |
|---|---:|---:|---:|
| Packed code | 334,928 | 335,008 | −80 |
| Dictionaries | 200,192 | 200,192 | 0 |
| Order | 187,694 | 187,694 | 0 |
| Models | 5,808,498 | 5,806,556 | 1,942 |
| Footers | 32 | 32 | 0 |
| Inherited payload | 93,768,588 | 93,768,588 | 0 |
| **Total** | **100,299,932** | **100,298,070** | **1,862** |

Packed11's 6,529,482 nonpayload bytes include 722,926 B outside the models. The ceiling for evidenced whole-copy deletion under the unchanged entry points is **0 B**. This is not a proof of byte-level minimality. Internal packed-code use and possible replacements remain unresolved. No unpriced replacement receives credit. Test a different representation or the feasibility of regeneration instead.

The existing pair remains 877,646 B above target before options. This static study made no new pair, ran no codec and demonstrated no new saving. Option charges, regeneration costs and payload changes, licensing, eligibility and full restoration remain unknown.
