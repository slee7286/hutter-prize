# A lower bound with every sign supplied free

25 December 2026 UTC · [Registration](joint-leaf-magnitude-floor.md) · [Arithmetic](../tools/magnitude_floor.py) · [Carry proof](joint-leaf-magnitude-floor-carry.md) · [Counts](joint-leaf-magnitude-floor-counts.tsv)

**Exclusion fails.** Even the oracle has to return at least **4,486,732 B** across both packed11 copies. It could therefore save **at most 1,319,824 B** of the [5,806,556 B envelope](packed11-sign-stream-removal-ceiling-evidence.md). The current gap is 877,646 B. That leaves **at most 442,178 B** for the looseness of the bound, real sign information and all other costs together. It is not evidence of a saving or a working decoder.

## What is fixed

Keep the [100,298,070 B pair](packed11-release.json) before options, except for the affected union. Its complement is 94,491,514 B. The target 99,420,424 B allows 4,928,910 B inside the union and in extra charges. No savings on code, options or donor. Give unproved costs **inside** the union (tables, padding, tag and length words) zero lower bounds; the tensor count is outside. If both copies stay identical, at most 221,089 B per copy remain above the floor, less than 0.302 bits per INT4 value **including zeros**, before paying those costs. The fixed 93,768,588 B donor alone misses the conditional 91,454,110 B target by 2,314,478 B.

Keep tensor order, actual signed values, model state, unrelated decisions and one continuous range stream per program. The [writer](../tools/weight_tables/transcode.hpp#L9-L63) walks `q+7` MSB first. In the [pinned release](packed-eleven-release-data-ownership-inputs.json), `src/cpp_infer/src/weights_io_compressed.cpp:222–257,260–296,298–405` gives the inverse. At 330–352 each split uses a **temporary** copy of the matrix probability. No hypothetical update can affect a later node or the next value. Node 15 forces zero. The [old tensor bound](packed-eleven-exact-tensor-reuse-census.md) charged the full signed paths; those paths are exactly what changes here.

For each of the 15 leaves multiply the numerators `p` on the left and `2048−p` on the right. Use 2048 for the forced branch of +7. Denominator `D = 2048⁴ = 2⁴⁴`. Group opposite signs by absolute value, counting zero once. The eight masses sum to D. In order 0 through 7 let C be their prefix sums starting at 0. At normalized range R, use the half-open interval with endpoints `floor(R C[i]/D)` and `floor(R C[i+1]/D)`, using exact products (128 bits suffice). Add the lower endpoint to low; take the difference as width. The inverse chooses the first i with `(code+1) D ≤ R C[i+1]` and subtracts the lower endpoint. Normalize in radix 256. Supply the actual sign free before continuing; preserve the complete actual-value history. This is a relaxation, not a causal predictor. It does not cover different magnitude probabilities, changed adaptive models or general recoding.

## Contraction of the whole stream

Let `M = 2²⁴`. The initial width `R₀ = 2³²−1` and every normalized width satisfy `M ≤ R ≤ R₀`. A positive width below M can shift left eight bits without overflow. The smallest folded numerator is 513,852,993,500, so even `floor(M mass/D)` is at least 490,048. Use widening factor `w=1` for the proof and `w=2` for a weaker stress check.

1. The fraction of range retained by a magnitude is at most `min(1, mass/D + w/M)` because subtracting the rounded endpoints introduces less than one unit of width error. For the original split `(R >> 11) p`, the left fraction lies in `[p/2048 − wp/M, p/2048]`; the right lies in `[(2048−p)/2048, (2048−p)/2048 + wp/M]`. Multiply the appropriate bounds along each signed path. They hold even when successive splits have different normalized widths.
2. Express contraction (negative binary log of retained fraction) in `U=1024` units per bit. For a fraction upper bound `m/2ᵇ`, the greatest integer k satisfying `mᵁ 2ᵏ ≤ 2^(bU)` bounds contraction from below. For a fraction lower bound take the least k with the reverse inequality. Only integer powers and shifts are needed. Sum by matrix and count to obtain folded lower bound A and original signed interval [L,H].
3. The remaining `J=1,520,440` binary splits have the same bit and adaptive p in both models, **not** necessarily the same R. The updates `p + ((2048−p) >> 5)` and `p − (p >> 5)` keep 1024-initialized probabilities in [31,2017] (checked for every integer). The ratio of rival to original retained fractions is at most `8192/(8192−w)` for zero and `1 + w·2017/(31·8192)` for one. The latter dominates. E is the least integer such that this larger ratio to power U is at most `2ᴱ`. Thus the unrelated events lose at most JE units of contraction.
4. With N normalization shifts and retained fractions f, `Rfinal = R₀ × 256ᴺ × product(f)`. Since `M ≤ Rfinal ≤ R₀`, total contraction in bits is in `[8N,8N+8)`. The original stream has `N=2,901,120`. Subtract the **upper** signed cost H from its lower bound, then allow JE. This leaves `B = max(0, 8NU − H − JE)` mandatory unrelated units in the rival. Its normalization count is at least `floor((A+B)/(8U))`. Round once for the whole stream, not by tensor.
5. Settled plus pending starts at one and increases by one per shift, even through a carry chain. Four final shifts clear low and the fifth drains, leaving one unwritten byte. The [Lean check](joint-leaf-magnitude-floor-carry.md) proves the count for arbitrary prior drain decisions; replacing +5 with +4 failed. Add five once per stream. For stress only, waive all five bytes and allow one more byte pending. Neither calculation counts the reader preload twice.

| Per copy unless marked | Primary | Widened, extra pending |
|---|---:|---:|
| A | 17,357,684,272 | 17,357,676,843 |
| L | 22,717,592,893 | 22,715,451,926 |
| H | 22,727,794,939 | 22,730,128,733 |
| E | 12 | 24 |
| B | 1,019,934,821 | 999,355,747 |
| A+B | 18,377,619,093 | 18,357,032,590 |
| Required normalizations | 2,243,361 | 2,240,848 |
| Settled floor, B | 2,243,366 | 2,240,847 |
| Pair floor, B | 4,486,732 | 4,481,694 |
| Pair gross ceiling, B | 1,319,824 | 1,324,862 |
| Pair room above gap, B | 442,178 | 447,216 |

## Authentication and falsification

* Rechecked 54 distinct local length and SHA-256 pins across the [census](packed-eleven-exact-tensor-reuse-census-inputs.json), [context inputs](packed-eleven-causal-weight-context-screen-inputs.json), release and linked control evidence. Parsed each program's little-endian `(Dct,Order,P,W)` footer. Both `[size−16−P−W, size−16−P)` slices equal their saved models and `packed.bin`. The historical writer output `fresh_table` equals `static.bin` (`FX2TFT01`). Its suffix from 3,124 equals both `FX2TFT11` suffixes from 2,153 through termination, all 2,901,125 B each. [Repacking](../tools/packed11.py#L54-L72) does not recode that suffix.
* Used the [previous strict reader records](packed-eleven-causal-weight-context-screen-control.json), not a new inverse. All eight wrapper and final child exits were zero. Both independent load checks detected the mutation. Both canonical dumps equal the original 39,617,261 B byte for byte. The [strict check](../tools/weight_context.py#L11-L32) forbids silent EOF fill, checks final code and reconciles pending counts with reader offsets less five. Both wire traces equal the writer's 434 boundaries. Matched the [name-sorted dump](../tools/weight_tables/main.cpp#L33-L42) to wire order by name and rechecked the ordered manifest digest. For each tensor, count eight splits per name byte, four metadata bytes and four bytes per dimension, plus eight per body byte for encodings 0, 2, 3. Derived rotary tables contribute no body splits. INT4 adds 23,218,749 signed splits over 5,868,864 values separately.
* After freezing the numbers, opened the reserved archive reader trace and dump for validation (pins checked earlier). Rebuilt counts bottom-up from its values, matching all 1,554 splits in both table formats, plus two zero padding bits. A separate breadth-first rational tree agreed on the extremes (222 paths); duplicating zero violated total mass for all 111 matrices. The inverse recovered all 5,328 endpoint cases (first and last code for each magnitude at M, M+2047 and 2³²−1). Checked signed cuts against the reader at those widths. Independent tree propagation and reciprocal integer division reproduced both columns exactly.
* Original, unfolded control: for each [wire row](packed-eleven-exact-tensor-reuse-census-classes.tsv), range endpoints contribute strictly less than eight bits of uncertainty in either direction and each unrelated split costs less than seven bits by the split bounds. All observed shift counts lie between `floor(Lrow/(8U))` and `ceil((Hrow+7U Jrow)/(8U))`. Whole-stream primary interval 2,773,143–4,104,775 contains 2,901,120. This sanity check is not a claim that the oracle emits a measured length.

## Recheck without the private build tree

From checkout root, run `python3 -B -m unittest discover -s tests -p test_magnitude_floor.py` and the following block with `python3 -B -`. It reproduces the arithmetic from published aggregate counts, not the original file identities. Local `build/joint-leaf-magnitude-floor/commands.json` retains the exact scoped invocations, Python bodies and checks; `floor.json` is the frozen calculation. No codec, predictor, new trace or external acquisition was used.

```python
from csv import DictReader
from pathlib import Path
from research.tools import magnitude_floor as f

def rows(stem):
    path = Path('research/experiments', stem + '.tsv')
    return list(DictReader(path.read_text().splitlines(), delimiter='\t'))

counts = rows('joint-leaf-magnitude-floor-counts')
control = rows('packed-eleven-exact-tensor-reuse-census-classes')
assert len(counts) == len(control) == 434
for w in (1, 2):
    A = L = H = J = N = values = decisions = matrices = 0
    smallest = f.D
    for i, (c, row) in enumerate(zip(counts, control, strict=True)):
        assert int(c['ordinal']) == int(row['ordinal']) == i
        j, n = int(c['other_splits']), int(row['normalization_bytes'])
        a = lo = hi = 0
        text = c['counts_minus7_to_7']
        assert (text != '-') == (row['encoding'] == '1')
        if text != '-':
            h = list(map(int, text.split(',')))
            assert sum(h) == int(row['canonical_bytes'])
            t = [0]*16 + h + [0]
            for k in range(15, 0, -1):
                t[k] = t[2*k] + t[2*k+1]
            p = [max(1, min(2047, (2048*t[2*k]+t[k]//2)//t[k]))
                 if t[k] else 1024 for k in range(1, 15)]
            cuts = f.endpoints(p)
            smallest = min(smallest, min(y-x for x,y in zip(cuts, cuts[1:])))
            a, lo, hi = f.matrix(h, p, w)
            values += sum(h)
            decisions += 4*sum(h) - h[-1]
            matrices += 1
        assert lo//8192 <= n <= (hi + 7*f.U*j + 8191)//8192
        A += a; L += lo; H += hi; J += j; N += n
    assert (matrices, values, decisions, J, N) == (111,5868864,23218749,1520440,2901120)
    E = f.slack(w)
    B = max(0, 8*N*f.U - H - J*E)
    shifts = (A+B)//(8*f.U)
    pair = 2*(shifts + (5 if w == 1 else -1))
    print(w, A, L, H, E, B, shifts, pair, 5806556-pair, 4928910-pair)
    assert smallest == 513852993500 and smallest*f.M//f.D == 490048
    assert pair == (4486732 if w == 1 else 4481694)
```
