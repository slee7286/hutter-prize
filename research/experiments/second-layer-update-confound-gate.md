# Did a different update or different starting weights help PAQ8?

## Before measurement · 20 December 2026 UTC

`second-layer-update-confound-gate:d1df8f9b4c111ba13d3adef1757662c66ece716d86928a08332568f5b81d13fa`

One read-only audit, baseline `67863cd83c733f4a49854e8c0a4267b140eb9a08`. Preflight and local evidence: `build/wt-integration/second-layer-update-confound-gate-1WlGs9cK`. The [previous review](relative-regret-signal-audit-papers.md) found a comparison of learning rules, not a new predictor. Does changing just the second-layer update reduce aggregate compressed bytes on data not used for tuning? I expect initialization to be a confound. A result with identical effective starting weights would change that assessment.

Freeze the [capture](continuous-donor-extension-gate-capture.json) (`99b9f831c5edf2736c8b17c89fb3401e92953d8253157a7855f4df0b81c7b965`) and its [inputs](continuous-donor-extension-gate-inputs.json), including original 37 B header, donor, invocation, preprocessing, pretraining, weights and source. Keep packed11 (3,358,588 + 96,939,482 = 100,298,070 B), repaired comparator 100,299,932 B and target 99,420,424 B before options. No forecast against the 877,646 B gap. Prefix and both former windows through byte 196,607 are provenance only; exclude the guard ending at 200,704 exclusive. No builds, acquisition of records, scoring, codecs, implementation or full replay.

1. **4 min:** match the v1 paper to its [prior digest](relative-regret-signal-audit-papers.json), trace the named baseline to its public release and verify local fx2 against the [source record](relative-regret-signal-audit-source.json) and capture. Inspect public code as text only. No substitution of a similar release.
2. **10 min:** if identities hold, check §3.2.3, Table 4 and available source. Separate starting weights, update, tuning and evaluation sets, preprocessing, first layer, reset and scoring convention. Exclude tuning data. Independently sum exact byte differences where reported; do not invert rounded rates into alleged byte counts. Seek missing controls only in directly related primary material (at most four targeted discovery queries). No retuning.
3. **9 + 5 min, conditional:** only for a matched optimizer gain, check both fx2 directions, shared state and reset, causal order, numeric synchronization, per-bit operations and storage (including symmetric versus full covariance). Compare with independent timing and memory evidence for this fixture. Require a defensible conservative bound and itemize the two program deltas and options without guessing compiled sizes.
4. **2 min:** classify and record. Pass only for a strict matched held-out byte gain and feasible deterministic transfer; even then only consider a separately authorized test. Reject on a matched nonpositive result or demonstrated infeasibility. Block at the first missing prerequisite; a confound is not a loss. Treat an initialization-only gain separately.

Ryzen 7 5700X3D, CPU 0, 8,500 MiB, no swap, 5 GB extra scratch, 30 minutes total. Use capped local scopes, one integrator, no optional workers. Zero codec phases (240 s limit per phase). Repository checks and automatic handoff are separate from measurement.

## Which versions are we comparing?

The [identity receipt](second-layer-update-confound-gate-identity.json) covers the paper, the named public baseline and the retained fx2 derivative. The unversioned search lead and pinned PDF matched the earlier v1 digest exactly. The first page carries the 16 August 2011 v1 stamp despite a 2024 typesetting date.[1][3]

Knoll and de Freitas identify the March 2007 Matt Mahoney release `paq8l` and use level 8 for the comparison.[1]
Mahoney’s index links `paq8l.zip` under March 7 and notes the addition of DMC.[2]
Both hostnames returned identical archives, not independent replications. The member `paq8l.cpp:1–2,551–563` names the March 8 release, confirms the DMC change and documents the April 15 v.2 Linux syntax fix with no change to `paq8l.exe`.[4][5]
This identifies the public baseline to inspect, not the authors’ exact executables. Only `paq8l.cpp` and `readme.txt` were extracted with `unzip -p`. No downloaded program ran.

`research.tools.encoder_control.inputs()` and a sorted digest of the 121 tracked C++ files agreed with the capture, the earlier source record and 14 linked receipts. We checked the retained runner separately from the version after applying `encoder-control.patch` in memory, and rehashed the capture tools including `donor-extension.patch`. The original archive, payload, header, dictionary and weights matched. Both `./codec` invocation tails and input mounts matched the local command and measurement receipts. These are identity checks, not a new replay.

## What Table 4 actually compares

The [comparison receipt](second-layer-update-confound-gate-comparison.json) preserves every row, file length, contrast and search disposition. The paper describes both modified arms as manually tuned on `bib`; that file is included in the published averages.[1]
The table below uses the original names and the paper’s initialization values, not estimates from the reported rates.[1]

| Calgary arm | Second-layer update | Stated start | Tuning | Published mean, all 14 | Compressed bytes outside `bib` |
|---|---|---:|---|---:|---|
| `paq8l-8` | First order | 32,767 | Stock, no study tuning reported | 1.72698 | Not reported |
| `paq8-8-tuned` | First order | 128 | `bib` | 1.7248 | Not reported |
| `paq8-8-ekf` | Extended Kalman filter | 150 | `bib` | 1.72328 | Not reported |

**Source cross-check.** In `paq8l.cpp:2581` the 128 in the outer constructor initializes the **first** layer. The constructor at `:1229–1238` fills its own weights, then creates the second mixer with `0x7fff` (32,767), not 128.[4]
Its first update has no previous contexts. In the normal path seven stretched predictions enter a padded eight-slot row; the spare input is zero (`:1180–1187,1206–1219,2659–2674`).[4]
In the C++ `NOASM` path each pair of products is shifted right eight bits, then the second-layer sum another eight before `squash` (`:1075–1091,1134–1144,1218`).[4]
So for inputs and output expressed on the same logit scale the nominal coefficient is the stored value divided by 65,536, before integer rounding. The stock model is not starting with a logit multiplier of 32,767. Also, changing the nested constructor globally could affect the separate JPEG mixer at `:2361,2420–2426`.[4]

The paper specifies seven initial Kalman weights of **150**, not the covariance diagonal of 60 (§3.2.3, pp. 13–14).[1]
Neither 128 nor 32,767 has a reported Kalman counterpart at the same setting, and there is no first-order arm at 150. The variant code would be needed to compare numerical scales, preprocessing, first-layer behavior and resets. There is **no verified equal-start contrast**, even if we grant identical settings everywhere else. Changing compression level is not such a control.

**Checks on the rates.** We compared `pdftotext -layout` and `-raw` for Table 4, checked the weight equation visually and matched the entries to Table 3.1 of Knoll’s June 2011 thesis.[1][10]
The thesis repeats the result; it is not an independent experiment. All five arithmetic column means reproduce the displayed averages to five decimal places. Excluding `bib` leaves 13 files (3,030,361 input bytes from Table 2). That exclusion removes the declared tuning file, not necessarily all influences of tuning. We calculated both the mean of per-file differences and the difference of means using exact fractions as a cross-check.

| Comparison, control minus candidate | Lower rates outside `bib` | Mean drop | Drop weighted by input size |
|---|---:|---:|---:|
| Stock → tuned first order | 13/13 | 0.002234615 | 0.000706710 |
| Tuned first order → Kalman, **also changing the start** | 11/13 | 0.001417692 | 0.002736254 |

The initialization-only change as described by the authors is the more consistent lead. The second comparison worsens on `geo` and `obj1`. Neither column of differences is an archive saving. Table 2 gives **input** sizes; Table 4 gives rates, not compressed lengths or a byte-accounting convention.[1]
For example, `obj1` has 21,504 input bytes and its stock rate is 2.77407.[1]
If that rate were `8 × integer bytes / 21504` rounded to five places, `277407 × 21504` would lie within 10,752 of a multiple of 800,000. The nearest distance is 239,872. All three `obj1` rates fail this check. No matched byte difference can be computed from these tables.

**Search boundary.** Four targeted queries returned 26 hits at 15 distinct URLs. The university thesis link returned HTTP 403; the author-hosted copy was accessible.[10]
The author’s `PAQclass.cpp` is a classification variant that still initializes the nested mixer with `0x7fff`, not a source for the two experimental arms.[20]
An independent mirror matches the public baseline source byte for byte.[21]
We found no variant source or missing paired measurements in the material checked. This was not an exhaustive search.

## Decision

**[Blocked](second-layer-update-confound-gate-result.json), not a negative optimizer result.** The expected confound is real in the reported design. There is no independently verified comparison that changes only the update rule and measures compressed bytes outside the tuning set. Reopen only for paired first-order and Kalman arms at the same effective start with fixed source, preprocessing, first layer, resets, scoring and held-out lengths. Do not implement the filter on this evidence. We stopped at the comparison, before the conditional fx2 transfer and timing work.

The more useful question now is whether fx2 even has the large initial second-layer contributions that the PAQ8 change reduced. Check the actual starting logits and reset frequency in the pinned source first. A single cold start could matter much less on a continuous stream than across short files. If the premise is absent, abandon direct transfer rather than importing the number 128, trying the opposite direction or searching for the same table again.

The two identity scopes peaked at 205,918,208 and 201,875,456 B; the table check peaked at 7,168,000 B. No swap in those scopes. The trial occupied 20,660,224 B by `du -sB1`. Overall peak, parent usage and search fees are unknown; the closing decision records planner usage separately. No codec phases or measured release change. Packed11 stays at 100,298,070 B before options.

## Sources

[1] https://arxiv.org/pdf/1108.3298v1
[2] https://www.mattmahoney.net/dc/paq.html
[3] https://arxiv.org/pdf/1108.3298
[4] https://www.mattmahoney.net/dc/paq8l.zip
[5] https://mattmahoney.net/dc/paq8l.zip
[10] https://www.byronknoll.com/thesis.pdf
[20] https://raw.githubusercontent.com/byronknoll/paqclass/master/PAQclass.cpp
[21] https://raw.githubusercontent.com/JohannesBuchner/paq/master/paq8l/paq8l.cpp
