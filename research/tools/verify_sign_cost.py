"""Independent half-count recurrence. No factorials, binary logs or codec."""

from decimal import Decimal, localcontext
from fractions import Fraction
from math import prod


def _ln(x):
    # At most 256 factors of at most 2^24, so ln(x) < 10^4. Correct rounding
    # at precision 48 and truncation after scaling together cost < 2 units.
    return int(Decimal(x).ln().scaleb(30))


def _bits(center, error):
    base = _ln(2)
    return (Fraction(max(0, center - error), base + 2),
            Fraction(center + error, base - 2))


def verify(cells):
    """Enclose negative log probabilities in bits by exact rational endpoints."""
    with localcontext() as ctx:
        ctx.prec = 48
        kt = fit = kt_error = fit_error = 0
        for a, b in cells:
            n = a + b
            if not (0 <= a <= n <= 1 << 23):
                raise ValueError("outside verified count range")
            # Canonical order: all positives then all negatives. The divisor
            # grows across both runs, but each odd numerator restarts at 1.
            for factors, sign in ((range(2, 2*n+1, 2), 1),
                                  (range(1, 2*a, 2), -1),
                                  (range(1, 2*b, 2), -1)):
                for start in range(0, len(factors), 256):
                    kt += sign * _ln(prod(factors[start:start+256]))
                    kt_error += 2
            for count in (a, b):
                if count:
                    fit += count * (_ln(n) - _ln(count))
                    fit_error += 4 * count
        return _bits(kt, kt_error), _bits(fit, fit_error)
