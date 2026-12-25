# The donor already has the shorter predictor lists

[Locked review](donor-predictor-pruning-attribution.md) · 25 December 2026 UTC

**Reject repeating the fx-cmix → fx2-cmix deletion on packed11.** All six removed outer matches and the seven dropped double-indirect configurations are already absent [3] [5] [8]. The donor has the child's ordered mixer registrations. This is a source finding, not a measured zero-byte result. We cannot tell whether the historical deletion alone helped compression.

## What the claim identifies

James Bowery's 3 September 2024 announcement, “cmix changes”, describes reducing compression time to allow a slower FXCM [1]. The public thread showed no correction. It links the author's fx2-cmix, which names fx-cmix as its predecessor [4]. The README also lists changes to mixer contexts and updates, article order, text processing and FXCM itself [4]. The announcement, README and kaitz's 30 August post describe the same submission, not three independent experiments [1] [4] [11].

Use the latest published parent and child source trees at the announcement: `kaitz/fx-cmix@2af9836` (10 February 2024) and `kaitz/fx2-cmix@f9a92da` (25 August 2024); full pins below [2] [4]. These are source endpoints, not a claim of common Git ancestry or byte-identical winning builds. The child's `src/predictor.cpp` history shows the bulk v1 import `3f8ac97` and `130dfbc` moving `ex` to the byte mixer, not a pruning-only patch [5]. From `213ebd6` (Final) through `04c5806` only README changed in the net diff. Both repositories and the retained tree carry GPLv3.

## Which inputs disappeared?

Compare `src/predictor.cpp` parent lines 56–119, child 46–122 and retained 292–368. Enumerate both sites constructing `match_models_`; a context shared with a different family does not count as a match. The child and local lists agree in order, not just size. [3] [5]

| Registration | Parent → child = local | Missing parent keys |
|---|---:|---|
| Word match (`model_params2`) | 6 → 5 | `(7)` only; `(7,2)` remains |
| Rolling match (order, shift) | 10 → 5 | `(2,8) (15,2) (17,2) (20,1) (25,1)` |
| Double indirect (key order, shift, value order, shift) | 11 → 4 | `(1,8,1,8) (2,8,1,8) (1,8,2,8) (2,8,2,8) (1,8,3,8) (1,8,4,8) (6,4,6,4)` |
| Word nonstationary (separate change) | 18 → 10 | `(7,2) (7) (1,2,3) (1,4) (1,5) (1,2,3,4) (1,2,3,4,5) (1,2,3,4,5,6)` |

To identify the four survivors, follow `contexts/indirect-hash.cpp:3–17` rather than guessing from names. On a completed byte, update the value at the old key, advance the key, then read its value. Each shift-and-add retains order × shift low bits. In `context-manager.cpp:60–64,73–74,134–148`, the masks and strides give `ind1=(3,8,1,8)`, `ind2=(4,6,4,8)`, `ind3=(5,5,5,5)` and `ind5=(1,8,5,6)`; assigning the byte directly is a one-byte key. `ind4` storage is not a registration. These are recurrence identities, not equality of learned probabilities or shared-table offsets. With the bracket input, nonstationary registrations total 30 → 15, not just seven fewer. [3] [5] [8]

The description says three mixers removed [1]. Expanding the six-entry parent loop gives **25 → 23** first-layer mixers (one loop call site and 19 other registrations versus 23 straight calls); one final mixer in each [3] [5]. There is no unique list of three pure deletions in this rewrite. In particular the child adds different selectors such as `mxx` [8]. Don't remove three more by count. The unambiguous match deletions alone rule out applying the specified bundle again.

The primary widths, in order bracket, FXCM, direct, match, nonstationary, run, PPMd, byte mixer, are `(1,439,1,16,30,1,1,1)` → `(1,431,1,10,15,1,1,1)` = 490 → 461 [3] [5]. See `GetNumModels`, `models/fxcmv1.cpp:53–56,3044–3046` vs `:93–94,4816–4818` [9] [10] and the independent [local registration census](causal-multimatch-novelty-gate-registration.json). Sequential mixers also see earlier outputs. The last layer takes 27 → 25 inputs including two pass-throughs (`predictor.h` initializes `auxiliary_size_` to two) [3] [5]. Local code keeps the child layout, not its LSTM. The transformer changes what feeds the byte mixer.

## Causality and cross-check

The same `src/coder` tree (`0a0a2b7c`) is present at all three pins. `encoder.cpp:14–42` and `decoder.cpp:20–39` predict before narrowing the range and perceive the bit only afterwards. On the ordinary coding path, history and the known partial byte select probabilities. `models/match.cpp:17–60` tracks the expected bit and length; `models/indirect.h:33–64` updates a shared state map and per-state estimates. The match and indirect models and mixers learn from the observed bit, then completed bytes update contexts and the model lookups for the next byte. Compare parent `predictor.cpp:253–375`, child `:177–313`, retained `:436–502,643–687` and child `context-manager.cpp:170–218`. No future input is needed for this selection. Removing models can also shift `rand()` draws for map offsets; holding just the seed fixed need not hold surviving initialization fixed. [3] [5] [8]

Recheck from the project root with `S=build/wt-integration/packed11-release-dco5pu5p/src` per the [input receipt](causal-multimatch-novelty-gate-inputs.json). `git -C "$S" rev-parse HEAD` and `git -C "$S" -c color.ui=never diff --no-ext-diff --no-textconv --no-renames --binary --full-index HEAD -- | sha256sum` match the frozen revision and patch. The three changed paths concern arena construction, weights and self-extraction, not these registrations. `git -C "$S" diff --exit-code HEAD -- src/predictor.cpp src/predictor.h src/coder src/context-manager.cpp src/models/match.cpp src/mixer/mixer.cpp` was clean. The retained predictor matches the [earlier file hash](packed-eleven-release-data-ownership-inputs.json). [3] [5]

For each public pin, inspect `gh api repos/kaitz/REPO/git/trees/REV?recursive=1` and `gh api -H 'Accept: application/vnd.github.raw+json' 'repos/kaitz/REPO/contents/src/predictor.cpp?ref=REV'` (substitute pin and repository; quote the tree URL too). Compare to `git -C "$S" show HEAD:src/predictor.cpp`. SHA-256 over raw bytes, including final newlines: [3] [5]

| Object | SHA-256 |
|---|---|
| Parent | `cda72910fac629deb66c28a1534e5e1fbc89c99b019dba28e1d6da63f510d239` |
| Child | `7ff963003e654d0ed15062531f5868c6f7e50bdd75bd47dc7f58de753d7c0d22` |
| Local | `0b79f43644daee942c9cb6da18fa464f0eb0185b6fc7ffc43cde703808fe537e` |

Independent check: after parsing initializer lists, re-read the raw blobs under a one-CPU, 8,500 MiB, swap-disabled scope. Extract match tuples again by pattern; compare half-open byte slices using the first occurrence of the literal markers below. Both equalities passed. This avoids relying on whitespace-trimmed terminal displays for whole-file identity. The child and local `context-manager.cpp` also share blob `f75b3cac`. [5] [8]

| Child and local: start included → end excluded | B | SHA-256 |
|---|---:|---|
| `void Predictor::AddWord` → `unsigned int Discretize` | 2,282 | `e936aa704353ee15fc3415d80278274b9e6466dfa27761ac7fdb0ca0837ce0d1` |
| `AddMixer(0, manager_.mx9` → start of the `layers_` token on the `SetExtraInputSize` line | 1,056 | `f19384280fb2730015cf5359f9ca8031228bb4851d2570cf8db3e784dc98f095` |

## Why the size improvement is not an ablation

* The prize table's February and September totals differ by 112,578,322 − 110,793,128 = **1,785,194 B** for complete submissions. The group post prints inconsistent totals; its component sum is 441,463 + 110,351,665 = 110,793,128 B. [1] [6]
* README tables (parent lines 23–38, child 100–115) instead give compressor 436,707 → 441,463 B and self-extractor 112,148,343 → 110,351,665 B. This saves 1,796,678 B on the latter but costs 4,756 B on the former. Their parent sum is 6,728 B above the prize row. Reported decompression is 306,000 vs 234,000 s, peak 9,350.71 vs 9,300.45 MiB on different processors. These are neither isolated speedups nor evidence of fit under the local limits. [2] [4] [6]
* Mahoney's table (fx-cmix and fx2-cmix, note 97) compares self-extractors 112,142,259 → 110,351,665 B, a 1,790,594 B difference. His prose compressor figure 441,468 B overshoots his stated child sum by 5 B. Neither archive size is a bare terminated prediction stream. [7]
* Strongest contrary lead: kaitz, reply 13, 15 December 2024, attributes about 0.75% to the model and 0.84% to order. That still bundles FXCM, mixer changes and pruning. No conversion of rounded percentages into bytes. The time-for-complexity explanation remains possible, not proven. [11]

**Missing contrast.** The inspected accounts give no matched parent/pruning-only lengths through `Encoder::Flush`, zero-difference unchanged control or separately enabled replacement arm [4] [7] [11]. Isolated program, model, metadata, option, time and peak memory deltas are unknown. Historical attribution would require independent matched outputs or a synchronized paired coder holding transformed bytes, asset state, surviving initialization, warm-up, update order and termination fixed. This would not restore missing predictors locally. A local test would need a different, still registered target, an unchanged byte-exact control, fresh encode/decode and charged costs within the [trial limits](donor-predictor-pruning-attribution.md). No local effect inferred.

## Search boundary

Two targeted queries on 25 December 2026, in addition to direct inspection of the named records, their history, linked source and benchmark:

1. `"fx2-cmix" "fx-cmix" Kaido Orav predictor removal ablation bytes Hutter 2024 changes`
2. `"fx2-cmix" "mixers" removed "match" compression experiments Orav nonstationary ablation enwik9 site:encode.su OR site:groups.google.com`

Kept the release records and original discussion. The live encode.su page challenged the browser; the Wayback capture of 25 December 2025 rendered the public thread after an initial navigation timeout. Excluded duplicate descriptions, lineage summaries, different successors, preprocessors and scaling discussions as non-comparators. Stopped at verified absence; not an exhaustive search. No codec acquired or run, no evaluation windows opened. [1] [4] [11]

## Sources

[1] https://groups.google.com/g/Hutter-Prize/c/NcFEFMNMsd8/m/c1ICyF7ZAAAJ — Begin 30 Day Comment Period On Kaido Orav's fx2-cmix
[2] https://github.com/kaitz/fx-cmix/blob/2af9836d17c24134a6c8c8ea9b99d6c13c34b720/README.md — kaitz/fx-cmix — README.md
[3] https://github.com/kaitz/fx-cmix/blob/2af9836d17c24134a6c8c8ea9b99d6c13c34b720/src/predictor.cpp — kaitz/fx-cmix — src/predictor.cpp
[4] https://github.com/kaitz/fx2-cmix/blob/f9a92da793ae4555396b5b43a6f998210269ac76/README.md — kaitz/fx2-cmix — README.md
[5] https://github.com/kaitz/fx2-cmix/blob/f9a92da793ae4555396b5b43a6f998210269ac76/src/predictor.cpp — kaitz/fx2-cmix — src/predictor.cpp
[6] https://www.hutter1.net/prize — 500'000€ Prize for Compressing Human Knowledge — Previous Winners
[7] https://mattmahoney.net/dc/text.html — Large Text Compression Benchmark — Matt Mahoney
[8] https://github.com/kaitz/fx2-cmix/blob/f9a92da793ae4555396b5b43a6f998210269ac76/src/context-manager.cpp — kaitz/fx2-cmix — src/context-manager.cpp
[9] https://github.com/kaitz/fx-cmix/blob/2af9836d17c24134a6c8c8ea9b99d6c13c34b720/src/models/fxcmv1.cpp — kaitz/fx-cmix — src/models/fxcmv1.cpp
[10] https://github.com/kaitz/fx2-cmix/blob/f9a92da793ae4555396b5b43a6f998210269ac76/src/models/fxcmv1.cpp — kaitz/fx2-cmix — src/models/fxcmv1.cpp
[11] https://web.archive.org/web/20251225064917/https://encode.su/threads/4308-fx2-cmix-%28HP%29 — fx2-cmix (HP) — kaitz, 30 Aug 2024, archived 25 Dec 2025
