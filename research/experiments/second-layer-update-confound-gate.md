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

## Sources

[1] https://arxiv.org/pdf/1108.3298v1
[2] https://www.mattmahoney.net/dc/paq.html
[3] https://arxiv.org/pdf/1108.3298
[4] https://www.mattmahoney.net/dc/paq8l.zip
[5] https://mattmahoney.net/dc/paq8l.zip
