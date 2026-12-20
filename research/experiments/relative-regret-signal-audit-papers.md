# What would count as evidence for relative loss?

[Study and source trace](relative-regret-signal-audit.md) · [Queries, PDF identities and local receipts](relative-regret-signal-audit-papers.json) · 20 December 2026 UTC

The test is not whether mixing works. It is whether giving a strong existing mixer **the difference in its experts’ losses over the preceding 256 bits** helps, with the same experts, training, available capacity and coding method. None of the nine primary works examined reports that comparison. This is not a negative measurement of the proposed signal.

## The closest mathematical match changes the weights directly

Nacrith v2, §3.6, equations 8–9, uses a linear blend and adds the observed token’s scaled log probability to each model’s log weight before renormalizing.[1]
Subtract the two updates: their common normalization cancels, leaving a change in log weight ratio proportional to their difference in loss. That gives a useful intuition for the proposed feature. But it accumulates token evidence into the weights themselves; it does not expire the oldest bit or condition an existing mixer on the difference.

On the first 1 MB of enwik8, Table 7 moves from 1.285 to 0.897 bits per byte when the n-gram model **and** confidence skip enter together; the final row is 0.896.[1]
Section 5.6 attributes the n-gram benefit to bypassing the language model and reports that the mixer rapidly concentrates on the language model.[1]
The large change cannot be credited to comparative error history, and the last small increment is not a test of the proposed context either.

Mattern’s *Mixing Strategies in Data Compression*, §4.1 equation 24, updates each weight by the ratio of its model likelihood to the mixture likelihood.[2]
In §5 and Table 1 the weights are selected by previous symbol and match length; Calgary averages are 2.187, 2.231 and 2.265 bits per character for geometric, linear and beta weighting respectively.[2]
The dissertation’s §4.7 studies online gradient methods against comparison bounds, while §5.5 and Table 5.4 vary the mixer and elementary models in context trees.[3]
These are comparisons of estimators. Replacing the mixing rule is not adding one information source to the same rule.

## The closest controlled PAQ result changes the optimizer

Mahoney, §§4.3 and 5, describes PAQ4 weight sets selected by previous-byte bits and PAQ5 adding both another mixer and more predictors; Table 1 compares releases.[4]
Knoll and de Freitas, Algorithm 1, use byte history, matches and bit position to choose active nodes.[5]
Their §3.2.3 and Table 4 compare second-layer updates: the Calgary average is 1.72698 for paq8l-8, 1.7248 with tuned initialization and 1.72328 with an extended Kalman filter.[5]
Both modified versions used manual tuning on `bib`; the filter operated on seven weights, and the `geo` row worsens from 3.42596 tuned to 3.43444 with the filter.[5]
This is a reason to study update rules separately, with initialization controlled. It does not identify the benefit of a loss-history selector, nor establish a gain or affordable update cost in fx2.

## Other apparent matches

- Veness et al., §2.3 equation 4, explain how side information selects a weight row; §6.3 evaluates image-specific gating on binarized MNIST.[6]
  The structure is applicable, but that experiment does not test this context on text.
- Ribeiro et al., §2.9.6, describe G9-V1 using byte histories, partial bytes and feedback of global prediction error; Table 3 ranks complete compressors.[7]
  A global error is not a comparison of the two experts.
- StateSMix, Table 5, reports 840,095 B for SSM plus counts versus 805,926 B for the full system on 3 MB; §8 lists adaptive n-gram weighting as future work.[8]
  That contrast adds predictors, not just a selector.
- Micro-Diffusion, §3.3.5 equation 7 and Table 4, reports 772,613 B before and 751,174 B after the Tweedie correction on 3 MB.[9]
  That is calibration by prediction bins, not a contest between predictors.

## Search boundary

Twelve targeted queries returned 57 entries (45 distinct URLs; four queries were empty). We inspected the relevant methods and results of nine works, not every search hit. Alternate URLs and paper versions are not independent replication. Search snippets and repository rankings were not counted. Values above are reported by the authors, not reproduced. The search was bounded, not a claim of absence from the literature. A matched positive **or negative** comparison would change the decision; another benchmark ranking would not.

## Sources

[1] https://arxiv.org/pdf/2602.19626v2
[2] https://arxiv.org/pdf/1302.2839v1
[3] https://www.db-thueringen.de/servlets/MCRFileNodeServlet/dbt_derivate_00033093/ilm1-2016000010.pdf
[4] https://mattmahoney.net/dc/cs200516.pdf
[5] https://arxiv.org/pdf/1108.3298v1
[6] https://arxiv.org/pdf/1712.01897v1
[7] https://arxiv.org/pdf/2606.17712v1
[8] https://arxiv.org/pdf/2605.02904v1
[9] https://arxiv.org/pdf/2603.08771v3
