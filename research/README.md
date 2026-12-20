# Research handoff · 20 December 2026

**[Current proposal](next.md)** · [Completed plans and search decisions](experiments/archive/README.md) · [How to finish a study](agent-lab.md#finish-the-active-study-not-just-its-last-command)

The [continuous replay](experiments/continuous-donor-extension-gate.md) supplied **two checked windows beyond the native prefix**. The isolated encoder reproduced 16,118 original compressed bytes, covering all 15,794 needed through intermediate byte count 196,608. Both directions agreed on 1,048,576 predictions and labels across the two windows. Use the [retained capture](experiments/continuous-donor-extension-gate-capture.json) to test whether the [weighted vote](experiments/causal-multimatch-novelty-gate.md) addresses errors the incumbent still makes. Keep history from zero, score each window separately, and exclude the prefix and guard. These early windows establish neither a corpus-wide gain nor full-run resource headroom. The pair is unchanged.

## What we have

| Comparison | Bytes | Meaning |
|---|---:|---|
| [Award 11 in the 22 November snapshot](site/index.htm.txt) | 100,424,672 | Historical reference, not our control build |
| [Conservative target](protocol.md) | 99,420,424 | Satisfies both the integer award calculation and strict table row |
| [Repaired control](experiments/native-gate-baseline.json) | 100,299,932 | Revalidated on the independent native prefix |
| [Kept packed11 pair](experiments/packed11-release.json) | **100,298,070** | Compressor 3,358,588 + self-extractor 96,939,482; 1,862 B smaller than that control |
| **Remaining gap** | **877,646** | Before required option bytes and any change to the reused payload |

Both files and their components were rehashed locally. [Packed11](experiments/packed11.md) preserved all 434 tensors, both dictionaries, the complete order, the short predictive round trip and the [65,536-byte native reference](experiments/hosted-native-prefix.md). The old byte-6 discrepancy was a different invocation, not a remaining blocker. The prefix is **intermediate data**, not the first bytes of Wikipedia. The release copies the portable donor's stream. We have neither generated that stream from enwik9 with this pair nor restored the whole corpus with it. Resource, option and licensing checks are still open.

## Where the bytes are

Run `make status` at the repo root. The donor payload is 93,768,588 B. The two model copies cost 5,806,556 B. Everything else together is 722,926 B. Even deleting all other bytes would leave **154,720 B** to save. Packaging is useful for margin, but cannot finish the job by itself with these models and payload fixed.

With all other charges held fixed, the payload alone must shrink by about **0.936%** or the two model copies by **15.115%**. The [whole-model screen](experiments/weight-headroom.md) found that even a free choice of four static groupings falls well short on its idealized assumptions. Focus on the much larger stream. This is a research priority, not a prediction of success.

## Where to look

- [Experiment ledger](experiments/README.md): what changed, which ideas failed, how the native check was resolved, and which of the eleven winner replays have full outputs.
- [Next task](next.md) · [lab procedure and milestones](agent-lab.md) · [trial template](examples/trial.md) · [delegation and spend](delegation.md).
- [Prize protocol](protocol.md) · [organizer site inventory](site-guide.md) · [compression methods](compression.md) · [award history](winners.md) · [public discussions](discussions.md). These chapters are dated background, not a live leaderboard or execution log. Recheck the [live table](https://www.hutter1.net/prize/#prev) and [rules](https://www.hutter1.net/prize/hrules.htm) before committing major compute or making a claim.
