# Can the retained stream match a tested enwik9 package?

21 December 2026 UTC · [Registered priority check](adaptive-ctw-discount-evidence-gate.md). The Adaptive CTW review was **not run**. Only the title and submission history of *Adaptive Context Tree Weighting* (arXiv:1201.2056v1, 10 January 2012) were checked [1].

## What changed in the decision set

The report predates the [previous ranking](archive/partition-weighting-text-evidence-gate/decision.json). To check whether that ranking addressed it, restore `research/README.md` and `research/experiments/README.md` with `git show 9c3c23a:PATH`. Rebuild `research.tools.handoff.packet` with those texts, the archived PTW plan, history up to but excluding PTW, and its result. Both the source and context digests match the decision. Neither `brainfreeze` nor `neif` occurs (case-insensitive) in the 7,088-byte packet, recorded queries or proposal. That establishes a gap in the recorded comparison, not what the model knew. The 21 December handoff now names the challenger.

## Public checks

Direct retrieval only, all six sources accessed 21 December 2026. No discovery queries, paper result extraction, binary downloads or local codec runs.

- Matt Mahoney's 19 December message lists cmix-neif-brainfreeze at **92,377,889 B** among submissions that passed testing and are open for comment [2]. The Large Text Compression Benchmark defines the enwik9 input in its introduction. Section .0888 identifies the pending v1.0 submission, reports both program sizes and marks test 122 (James Bowery) as passed [3]. These reports need not be independent runs.
- The v1.0 README, “Verified Results” and bare invocation steps 3–4, specifies enwik9, a **3,511,503 B** compressor, **88,866,386 B** self-extractor and **0 B** argument file [4]. The sum agrees with both reports. The README still labels decompression in progress; it is not the evidence for the later pass. No release identity or eligibility was verified locally. The parent is reported as 93,388,956 B [4] versus 93,388,972 B [2]. The 16 B mismatch matters for attribution, not for this absolute comparison.
- The award table still lists Ivanov at **100,424,672 B** on 24 July 2026 and a strict next row below 99,420,425 B [5]. The rules specify enwik9, both program lengths, required option charges and a minimum 1% award [6]. Use **99,420,424 B** for the dated target. The pending submission is not an award.

## Lower bound, not a saving

Run `make status`. From the [release receipt](packed11-release.json), `checks.cmix.bytes + checks.archive9.bytes` gives S = 3,358,588 + 96,939,482 = **100,298,070 B** before options. `checks.unchanged_corpus_payload.bytes` gives P = **93,768,588 B**. Even making every other byte free removes only S − P = **6,529,482 B**. This deliberately impossible assumption favors keeping the stream unchanged.

| Reference R (B) | S − R | P − R | (S − R) − 6,529,482 | Minimum payload cut to match (B) |
|---|---:|---:|---:|---:|
| Dated target 99,420,424 | 877,646 | −5,651,836 | −5,651,836 | 0 |
| Pending pair 92,377,889 | 7,920,181 | 1,390,699 | 1,390,699 | 1,390,699 |
| Conditional floor(99 × 92,377,889 / 100) = 91,454,110 | 8,843,960 | 2,314,478 | 2,314,478 | 2,314,478 |

The sign reverses even **without** the hypothetical 1% margin. Comparing against the archive alone would exaggerate the required cut by 3,511,503 B. Matching the pending total requires removing at least 1.4831% of the retained payload even with zero overhead. This rules out keeping that payload intact, not a contribution from packaging or discounting. Different systems' totals do not isolate a predictor effect. The local control has bounded checks only, not a full replay.

## Sources

[1] https://arxiv.org/abs/1201.2056
[2] https://groups.google.com/g/hutter-prize/c/cgyR49zT6sk
[3] https://www.mattmahoney.net/dc/text.html
[4] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/v1.0/README.md
[5] https://www.hutter1.net/prize
[6] https://www.hutter1.net/prize/hrules.htm
