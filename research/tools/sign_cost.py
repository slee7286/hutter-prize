"""Certified costs for one binary arithmetic tag across exchangeable cells."""

from math import prod

DIGITS = 56
UNIT = 1 << DIGITS  # units per bit


def partitions(histograms):
    """Return (+, −) counts per matrix/magnitude and pooled by magnitude."""
    split = []
    pooled = [(0, 0)] * 7
    for row in histograms:
        if len(row) != 15 or any(type(n) is not int or n < 0 for n in row):
            raise ValueError("expected counts for -7 through +7")
        for m in range(1, 8):  # only zero has no sign in this alphabet
            a, b = row[7 + m], row[7 - m]
            split.append((a, b))
            x, y = pooled[m - 1]
            pooled[m - 1] = x + a, y + b
    return split, pooled


def tag(interval):
    """Necessary bits and whole bytes, rounded once for a separate tag."""
    lo, hi = interval
    bits = -(-lo // UNIT)
    if not 0 <= lo <= hi <= bits * UNIT:
        raise ValueError("invalid interval or unresolved bit boundary")
    return bits, (bits + 7) // 8


def _log(x):
    """Enclose UNIT * log2(x) by extracting fractional bits, no floats."""
    exponent = x.bit_length() - 1
    if x == 1 << exponent:
        return exponent * UNIT, exponent * UNIT
    # Mantissa in [1,2). Bound it from both sides at every squaring.
    scale = 1 << 160
    lo = x * scale >> exponent
    hi = -((-x * scale) >> exponent)
    prefix = exponent
    for remaining in range(DIGITS, 0, -1):
        lo = lo * lo // scale
        hi = -(-hi * hi // scale)
        if lo < 2 * scale <= hi:
            # No certified next bit: return the entire remaining prefix bin.
            return prefix << remaining, (prefix + 1) << remaining
        bit = int(lo >= 2 * scale)
        prefix = 2 * prefix + bit
        if bit:
            lo //= 2
            hi = (hi + 1) // 2
    return prefix, prefix + 1


def _factorials(stops):
    """Accumulate log factorial bounds only at needed counts."""
    table = {}
    lo = hi = start = 0
    for end in sorted(stops):
        while start < end:
            stop = min(end, start + 512)
            a, b = _log(prod(range(start + 1, stop + 1)))
            lo += a
            hi += b
            start = stop
        table[end] = lo, hi
    return table


def bounds(cells):
    """Bit costs in UNITs: KT mixture and best fixed Bernoulli per cell."""
    cells = list(cells)
    if any(type(n) is not int or n < 0 for a, b in cells for n in (a, b)):
        raise ValueError("expected nonnegative integer counts")
    fact = _factorials({k for a, b in cells for k in (a, b, a+b, 2*a, 2*b)})
    kl = kh = fl = fh = 0
    for a, b in cells:
        n = a + b
        # Inverse KT mass = 4^n a! b! n! / ((2a)! (2b)!).
        kl += 2*n*UNIT + fact[a][0] + fact[b][0] + fact[n][0] - fact[2*a][1] - fact[2*b][1]
        kh += 2*n*UNIT + fact[a][1] + fact[b][1] + fact[n][1] - fact[2*a][0] - fact[2*b][0]
        if not a or not b:
            continue  # fitted cost zero, but KT still pays for a one-sided cell
        if a == b:
            fl += n * UNIT
            fh += n * UNIT
            continue
        x, y, z = _log(n), _log(a), _log(b)
        fl += n*x[0] - a*y[1] - b*z[1]
        fh += n*x[1] - a*y[0] - b*z[0]
    return (max(0, kl), kh), (max(0, fl), fh)
