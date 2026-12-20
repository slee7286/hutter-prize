# Which evidence transfers to an online byte predictor?

[Causal multi-match review](causal-multimatch-novelty-gate.md) · 20 December 2026 · two papers, one implementation lead. The numbers below are the authors’ results, not estimates for the retained compressor.

## Combining predictions is different from retrieving examples

Mahoney, technical report CS-2005-16, §§2–3, pp. 2–3: each bit model supplies evidence for zero and one. The mixer adds weighted evidence with a positive floor and updates nonnegative weights along the coding-cost gradient **after** observing the bit.[2]
In the semi-stationary rule a disagreement reduces the opposing count if it exceeds two; this remembers frequency and recent outcomes without storing a queue of continuations.[2]
PAQ1 uses the last match of at least eight bytes; PAQ4 adapts weights of 18 contexts using eight sets selected by the high three bits of the preceding byte. PAQ6 also has four long-match models, run models and other changes (§§4.1, 4.3, pp. 3–4).[2]

On the 14-file Calgary corpus, PAQ2 produced 702,382 B in 93 s, PAQ4 672,134 B in 222 s and PAQ6 648,892 B in 635 s. These unstarred entries used a 750 MHz Duron with 256 MB installed (§5 and Table 1, pp. 4–5), not a measured RAM requirement for each model.[2]
These are whole versions. They motivate exposing an expert to an adaptive mixer, not a forecast for the additional value of four continuations over one. Four models need not mean four occurrences of one key.

## The nearest baseline uses earlier text, not a training index

Khandelwal et al., ICLR 2020, §§2–3, Eqs. 1–3: the key is a learned context vector and the value the next word. At inference the authors sum distance-weighted neighbor mass by target, then interpolate with a pretrained language model using a tuned coefficient.[5]
For WikiText-103 they index 1,024-dimensional keys with FAISS, search 32 of 4,096 clusters for 1,024 neighbors and use full-precision keys for squared-distance scoring. They report about two hours on one CPU to build the 103M-entry cache and roughly 25 minutes for validation (pp. 3–4).[5]
At the paper’s 64 bytes per quantized key, 103M entries alone imply about 6.59 GB, before labels, index overhead, full-precision scoring and the model.[5]

Table 1 and §4.1, pp. 4–5, compare the same 247M-parameter model on WikiText-103: test perplexity 18.65 alone, 16.12 with training-set retrieval, 18.27 with a continuous cache from earlier in the test document, and 15.79 with both.[5]
The comparison isolates an added retrieval system much better than a change of compressor version. The continuous cache is the closer causal comparison. Neither comparison isolates an exact eight-byte key, rank rather than distance, four retained bytes, or a gain conditional on fx2’s other inputs. No external datastore is assumed available to the decoder. Word perplexity cannot be converted to charged intermediate-stream savings from these results.

## Why check the local code?

The public `kaitz/fx2-cmix` README describes sparse matches with gaps of one or two bytes and minima of three to six, mainly for escaped UTF-8.[4]
The page reported `04c5806f99b9b0fa8572be8c8063b4324ec405de`. An attempt to fetch the local revision from that project returned 404. The retained `README.md:1–5` identifies the transformer derivative. Use the public description only as a lead; execution paths must come from the authenticated local tree. A gap in the key is a different question from retaining several continuations of the same key.

## Sources

[2] https://mattmahoney.net/dc/cs200516.pdf — Mahoney — Adaptive Weighing of Context Models for Lossless Data Compression
[4] https://github.com/kaitz/fx2-cmix — kaitz/fx2-cmix — public implementation lead (not the pinned release)
[5] https://arxiv.org/pdf/1911.00172v2 — Khandelwal et al. — Generalization through Memorization: Nearest Neighbor Language Models (v2)
