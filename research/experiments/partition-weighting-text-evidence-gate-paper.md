# What the Calgary comparison establishes

The two downloads of *Partition Tree Weighting* were byte-identical and count as one study.[1][2]
The paper by Joel Veness, Martha White, Michael Bowling and András György is arXiv:1211.0587v2, dated 21 November 2012.[2]
Downloaded 20 December 2026 UTC. [Study](partition-weighting-text-evidence-gate.md) · [All rows, hashes and exclusions](partition-weighting-text-evidence-gate-evidence.json)

## The comparison that matters

Table 1 uses Context Tree Switching (CTS) at depth 48 bits.[2]
The authors change the memoryless estimator inside CTS, not the complete compressor (section 4, page 9).[2]
The relevant control is the ordinary KT estimator in the same CTS framework.[2]
The candidate wraps KT in partition tree weighting (PTW), which combines histories starting at different times.[2]
The separate DEC-KT, LAD and VCW(5) rows are not the unchanged base.[2]
Figure 3 measures redundancy on synthetic binary sources, not text (pages 8–9).[2]

Of 18 columns, the authors identify geo, obj1, obj2 and pic as non-text; the table below retains all 14 others, including source code.[2]
On those 14 columns PTW-KT has a lower reported rate than KT on 10, ties on four and is higher on none.[2]
Values are **average bits per byte**, not file sizes (Table 1, page 9).[2]

| Calgary file | CTS + KT | CTS + PTW-KT | At printed precision |
|---|---:|---:|---|
| bib | 1.79 | 1.77 | lower |
| book1 | 2.17 | 2.17 | tie |
| book2 | 1.89 | 1.87 | lower |
| news | 2.32 | 2.31 | lower |
| paper1 | 2.25 | 2.25 | tie |
| paper2 | 2.20 | 2.20 | tie |
| paper3 | 2.45 | 2.45 | tie |
| paper4 | 2.76 | 2.75 | lower |
| paper5 | 2.89 | 2.88 | lower |
| paper6 | 2.34 | 2.33 | lower |
| progc | 2.30 | 2.29 | lower |
| progl | 1.61 | 1.59 | lower |
| progp | 1.64 | 1.61 | lower |
| trans | 1.37 | 1.35 | lower |

The lower rates on geo and obj2 (4.38 to 4.20 and 2.39 to 2.25) are outside the text comparison.[2]
The claim immediately below the table that PTW-KT consistently matches or beats the other methods needs qualification.[2]
DEC-KT is lower on paper5 (2.87 versus 2.88) and progc (2.28 versus 2.29).[2]
That does not reverse the result against the prespecified KT control.

## Why no byte total follows

Section 3.2, equation 2 (page 4), assigns half the weight to an unsplit model and half to a recursive split into two temporal halves.[2]
Algorithm 1 (page 5) retains three buffers indexed by depth and gives O(nd) time and O(d) space for depth d; page 7 also describes increasing depth when the horizon is unknown.[2]
The CTS context depth of 48 is not evidence for a temporal depth of 48. These asymptotics do not price copies of the packed11 predictor.

The paper defines ideal code length in terms of negative log probability (page 3).[2]
Table 1 does not establish whether its rates came from emitted streams or predictive loss.[2]
It gives per-file values to two decimals, but no exact input lengths, sequence order, reset policy, matched initial state, preprocessing, chosen temporal horizon, output coder, termination, padding, side-information accounting or exact emitted lengths for that experiment.[2]
A displayed tie need not be an exact tie. Even a lower rate cannot prove a smaller standalone file without knowing which costs it includes. We therefore counted printed comparisons only; no file lengths were inferred and no rates were averaged across files.

## Sources

[1] https://arxiv.org/pdf/1211.0587 — Partition Tree Weighting
[2] https://arxiv.org/pdf/1211.0587v2 — Veness, White, Bowling and György, Partition Tree Weighting (v2, 21 November 2012)
