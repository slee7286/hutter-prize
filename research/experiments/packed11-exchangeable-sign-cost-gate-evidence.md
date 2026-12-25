# Why the signs exceed the budget

25 December 2026 UTC · [Registration](packed11-exchangeable-sign-cost-gate.md) · [Published counts](joint-leaf-magnitude-floor-counts.tsv) · [Factorial calculation](../tools/sign_cost.py) · [Independent recurrence](../tools/verify_sign_cost.py)

**Reject for closing the current gap.** Given matrix and absolute magnitude, fitting a different fixed sign probability to every cell saves less than 727 bits over fair signs per copy, even with free parameters. We would need to save at least 3,468,337 bits. Estimation overhead is not the main obstacle: the two signs have nearly equal counts within these cells. This is a bound on a coding contract, not a measurement of compressed files.

## Observations per copy

Of 5,868,864 signed values, 631,815 are zero. The other 5,237,049 comprise 2,612,937 positive and 2,624,112 negative values. All 777 matrix/magnitude cells contain both signs. In the [actual alphabet](../tools/weight_tables/transcode.hpp#L43-L61), `q+7` ranges from 0 through 14. Node 15's forced last branch rules out an unused leaf, **not** the negative sign of magnitude 7. Both ±7 are legal. Only zero is skipped.

The bit columns enclose negative log probability, rounded outwards. The last two columns are **necessary** tag lengths, not achieved lengths. Round once per copy, not once per context.

| Partition | Estimator | Lower bits | Upper bits | Required bits | Required B |
|---|---|---:|---:|---:|---:|
| Matrix and magnitude | KT | 5,241,219.974589 | 5,241,219.974590 | 5,241,220 | 655,153 |
| Matrix and magnitude | Best fixed | 5,236,322.405992 | 5,236,322.405993 | 5,236,323 | 654,541 |
| Magnitude only | KT | 5,237,100.519450 | 5,237,100.519451 | 5,237,101 | 654,638 |
| Magnitude only | Best fixed | 5,237,030.379259 | 5,237,030.379260 | 5,237,031 | 654,629 |

Pooling versus splitting matters less than the remaining gap. Splitting gains about 707.97 fitted bits, but KT pays about 4,897.57 bits above fitted with the split versus 70.14 pooled. Consequently matrix conditioning **increases** KT cost by about 4,119.46 bits; its necessary tag is 515 B larger. The fitted model needs over 0.99986 bits per nonzero, versus at most 0.33774 available before any other charges. This does not say that signs are independent given their full history.

## How the bound composes

Use the [two-copy field envelope](packed11-sign-stream-removal-ceiling-evidence.md) of 5,806,556 B. All other bytes remain fixed. Closing the 877,646 B gap permits 4,928,910 B to return. Preserve the [earlier marginal rule](joint-leaf-magnitude-floor-evidence.md): use the exact sum of the two signed leaf probabilities for each magnitude (zero once), with the same integer endpoints, width updates, tensor traversal, actual values, other decisions, adaptation and [single final flush](joint-leaf-magnitude-floor-carry.md) in each main stream. A disjoint sign tag supplies the actual sign at the point where the oracle did. It neither alters that stream's state nor shares its pending or termination bytes. Its cells depend only on the current matrix and decoded magnitude, or just the magnitude in the pooled control. Neither tag is shared across programs. No saving on the donor, code, options or other fixed bytes; unproved framing and implementation costs get zero lower bounds.

Add the two tag minima to 4,486,732 B (primary) or 4,481,694 B (weaker rounding and carry allowance). Subtract the sum from the envelope for a gross savings ceiling, or subtract 4,928,910 B from the sum for the shortfall. Both copies are charged below. The figures bound the required return from below; nothing was recoded.

| Partition / estimator | Tags B | Primary return B | Primary gross ceiling B | Primary shortfall B | Weaker shortfall B |
|---|---:|---:|---:|---:|---:|
| Matrix / KT | 1,310,306 | 5,797,038 | 9,518 | 868,128 | 863,090 |
| Matrix / best fixed | 1,309,082 | 5,795,814 | 10,742 | 866,904 | 861,866 |
| Pooled / KT | 1,309,276 | 5,796,008 | 10,548 | 867,098 | 862,060 |
| Pooled / best fixed | 1,309,258 | 5,795,990 | 10,566 | 867,080 | 862,042 |

## Why a probability gives a necessary length here

For a cell with a positive and b negative occurrences, write `n=a+b`. Start each sign at one half. On the j-th event (zero-based), the probability of the observed sign is `(2s+1)/(2j+2)` for s previous occurrences of that sign. Update only afterward. The numerator therefore visits the odd integers through `2a−1` and `2b−1` once each, the denominator the even integers through `2n`. Their product ratio is `(2a)! (2b)! / (4ⁿ a! b! n!)`. It is the mass of **one ordered sequence**, with no binomial factor. Interleaving cells cannot change this product. Reset all counts per copy, never initialize from future data.

For any fixed within-cell Bernoulli parameter p, `pᵃ(1−p)ᵇ` is maximized at `a/n` (log derivative `a/p − b/(1−p)`, endpoints for one-sided cells; empty cells have mass one). Thus `n log₂ n − a log₂ a − b log₂ b`, with zero terms omitted, bounds the bit cost **from below** even if the best parameters are free. This is an in-sample upper bound on likelihood, not a proposed causal initialization.

For either model let P be the product over cells. The contract requires the complete dyadic interval of the separate t-bit tag to lie inside the final arithmetic interval. Thus `2^(−t) ≤ P`. Necessarily `t ≥ ceil(−log₂ P)` and a separately stored tag needs at least `ceil(t/8)` bytes. Alignment within the final interval can require more. For fixed Bernoulli models use the maximum possible P above. This argument would not follow from entropy alone for an arbitrary compressor, a tag that need only identify a point, or a changed joint stream.

## Checks and provenance

* Verified the [prior grade](joint-leaf-magnitude-floor-result.json), archived successor, its evidence pins, the [physical layout](packed11-sign-stream-removal-ceiling-result.json), [reproduced export and both reader checks](packed-eleven-causal-weight-context-screen-control.json) and [wire rows](packed-eleven-exact-tensor-reuse-census-classes.tsv) from retained receipts. An initial input probe compared the headerless body with the whole export and stopped before scoring. The published spans show 2,903,262 B of body **plus 16 B of header** per export; checking each full span and the header separately reconciled both copies at 2,903,278 B. No change to the envelope. Matched all 434 ordinals, 111 matrix sizes, 23,218,749 original signed splits, 1,520,440 other splits and 2,901,120 normalizations. No ordered sign stream, donor or challenger asset was opened.
* Primary: enclose log₂ of each integer product in units of 2⁻⁵⁶ bit. Normalize to [1,2), then square and divide by two when the square is at least two. That comparison gives the next binary logarithm digit since squaring doubles the log. Round the two mantissa bounds outwards at 160 fractional bits and stop with the entire remaining prefix interval on a straddle. Sum log factorials in blocks of up to 512 factors. For subtraction use opposite endpoints. Exact powers of two stay exact. Both endpoints must give the same required whole bit count.
* Independent: parse by signed key and traverse magnitude first. Use the positive-then-negative recurrence above in blocks of 256, not factorials. Compare fitted inverse probabilities via `count × (ln n − ln count)` per observed sign. Each integer log argument is at most `2^(24×256)`. Python 3.14.9 `Decimal.ln` correctly rounds at 48 significant digits. With log below 10,000, scaling by 10³⁰ and truncating costs less than two scaled units including rounding. Accumulate this error with multiplicities and divide by the oppositely bounded ln 2 using rational arithmetic. All four resulting intervals lie inside the primary intervals and give identical bit and byte ceilings.
* Swapping the signs preserved both costs in both partitions. [Synthetic controls](../../tests/test_sign_cost.py) distinguish opposed one-sided matrices from pooling, preserve extreme magnitudes and skip zeros. Malformed counts and ambiguous rounding were rejected. [Recurrence checks](../../tests/test_verify_sign_cost.py) include empty, singleton and known likelihoods. No held-out prediction, arbitrary adaptive-history or Brainfreeze claim.

## Replay

From the repository root run `python3 -B -m unittest discover -s tests -p 'test*sign_cost.py'` and the following block with `python3 -B -`. No private build data required. Local scope, exact commands, pin checks, primary JSON, independent intervals and decision outputs are retained under `build/packed11-exchangeable-sign-cost-gate/`.

```python
import csv, json
from pathlib import Path
from research.tools import sign_cost as s

path = Path('research/experiments/joint-leaf-magnitude-floor-counts.tsv')
records = csv.DictReader(path.read_text().splitlines(), delimiter='\t')
hist = [list(map(int, text.split(','))) for row in records
        if (text := row['counts_minus7_to_7']) != '-']
assert len(hist) == 111 and sum(map(sum, hist)) == 5868864
result = dict(zeros=sum(row[7] for row in hist), unit=s.UNIT)
for label, cells in zip(('matrix', 'pooled'), s.partitions(hist), strict=True):
    totals = list(map(sum, zip(*cells)))
    assert result['zeros'] + sum(totals) == 5868864
    branch = dict(cells=len(cells), positive=totals[0], negative=totals[1],
                  mixed=sum(min(a, b) > 0 for a, b in cells))
    costs = s.bounds(cells)
    assert costs == s.bounds((b, a) for a, b in cells)
    for method, interval in zip(('kt', 'fitted'), costs, strict=True):
        bits, size = s.tag(interval)
        branch[method] = dict(interval=interval, bits=bits, bytes=size)
    result[label] = branch
print(json.dumps(result))

from fractions import Fraction
from math import ceil
from research.tools import verify_sign_cost as verifier

lines = path.read_text().splitlines()
assert lines.pop(0).split('\t') == ['ordinal', 'other_splits', 'counts_minus7_to_7']
assert len(lines) == 434
matrices = []
for i, line in enumerate(lines):
    ordinal, _, counts_text = line.split('\t')
    assert i == int(ordinal)
    if counts_text != '-':
        values = dict(zip(range(-7, 8), map(int, counts_text.split(',')), strict=True))
        assert min(values.values()) >= 0
        matrices.append(values)
assert len(matrices) == 111
by_magnitude = [[(v[k], v[-k]) for v in matrices] for k in range(1, 8)]
zeros = sum(v[0] for v in matrices)
checks = {}
for label in ('matrix', 'pooled'):
    if label == 'pooled':
        pairs = [(sum(x), sum(y)) for x, y in (zip(*group) for group in by_magnitude)]
    else:
        pairs = [pair for group in by_magnitude for pair in group]
    positive = sum(a for a, b in pairs)
    negative = sum(b for a, b in pairs)
    assert positive + negative + zeros == 5868864
    kt, fit = verifier.verify(pairs)
    checks[label] = dict(positive=positive, negative=negative, cells=len(pairs),
                         mixed=sum(a > 0 and b > 0 for a, b in pairs), kt=kt, fitted=fit)
# Compare only after forming both independent intervals.
assert zeros == result['zeros']
for label, values in checks.items():
    for key in ('positive', 'negative', 'cells', 'mixed'):
        assert values[key] == result[label][key]
    for key in ('kt', 'fitted'):
        reference = result[label][key]
        x, y = [Fraction(n, result['unit']) for n in reference['interval']]
        low, high = values[key]
        assert x <= low <= high <= y
        assert ceil(low) == ceil(high) == reference['bits']
        assert ceil(low/8) == ceil(high/8) == reference['bytes']
        print(label, key, str(low), str(high), ceil(low), ceil(low/8))
```

## Formal length check

Run the following block through `elan run leanprover/lean4:v4.37.1 lean -DwarningAsError=true --stdin`. The two theorems check the containment implication for rational intervals, then the weakest pair exclusion using the fitted cost strictly above 5,236,322 bits. These are conditional on the calculations above; Lean does not certify the input counts or logarithms. Both reported only `propext`, `Classical.choice`, `Quot.sound`. Raising the guaranteed excess by one byte made the second proof fail.

```lean
import Std

-- The normalized sign interval is [l/d, h/d), containing
-- [t/2^bits, (t+1)/2^bits). Its mass is strictly below 2^(-k).
theorem required (l h d t bits k bytes : Nat)
    (left : l * 2^bits ≤ t * d)
    (right : (t + 1) * d ≤ h * 2^bits)
    (mass : (h - l) * 2^k < d)
    (capacity : bits ≤ 8 * bytes) : k < 8 * bytes := by
  apply Nat.lt_of_not_ge
  intro bad
  have p : 2^bits ≤ (2:Nat)^k := Nat.pow_le_pow_right (by decide) (by omega)
  have q := Nat.mul_le_mul_left (h - l) p
  rw [Nat.sub_mul] at q
  rw [Nat.add_mul, Nat.one_mul] at right
  omega

-- Even the best fixed cell likelihood and the weaker non-sign floor miss.
theorem excluded (bytes other : Nat)
    (tag : 5236322 < 8 * bytes) (floor : 4481694 ≤ other) :
    4928910 + 861866 ≤ other + 2 * bytes := by omega

#print axioms required
#print axioms excluded
```
