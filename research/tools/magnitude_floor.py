"""Integer certificates for the fixed packed11 magnitude marginal. No codec."""

from itertools import accumulate

M = 1 << 24  # minimum normalized range
D = 2048 ** 4  # denominator of signed leaf masses
U = 1024  # contraction units per bit


def _paths(table):
    if len(table) != 14 or any(not 0 < p < 2048 for p in table):
        raise ValueError("expected 14 valid split probabilities")
    for symbol in range(15):
        node = 1
        path = []
        for shift in (3, 2, 1, 0):
            bit = (symbol >> shift) & 1
            if node != 15:  # +7 has a forced final zero
                path.append((table[node - 1], bit))
            node = 2 * node + bit
        yield path


def endpoints(table):
    """Exact cuts for magnitudes 0..7, before rounding at the current range."""
    masses = [0] * 8
    for q, path in enumerate(_paths(table), -7):
        mass = 2048 ** (4 - len(path))
        for p, bit in path:
            mass *= 2048 - p if bit else p
        masses[abs(q)] += mass
    if sum(masses) != D or min(masses) * M < D:
        raise ValueError("invalid or possibly empty magnitude interval")
    return tuple(accumulate(masses, initial=0))


def _lower(m, bits):
    # Greatest k with m**U * 2**k <= (2**bits)**U.
    return bits * U - (m ** U - 1).bit_length()


def _upper(m, bits):
    return bits * U - (m ** U).bit_length() + 1


def matrix(hist, table, widen=1):
    """Return folded minimum and original [min, max] in U units per bit."""
    if len(hist) != 15 or any(n < 0 for n in hist) or widen not in (1, 2):
        raise ValueError("invalid signed histogram or rounding allowance")
    cuts = endpoints(table)
    folded = lo = hi = 0
    for q, (count, path) in enumerate(zip(hist, _paths(table), strict=True), -7):
        # Taking the difference of two rounded endpoints adds less than 1/R.
        mass = cuts[abs(q) + 1] - cuts[abs(q)]
        folded += count * _lower(min(D, mass + widen * (D // M)), 44)
        # Each original split has its own normalized input width. Multiply
        # uniform fraction bounds, not integer intervals at one common width.
        low = high = 1
        for p, bit in path:
            exact = (2048 - p if bit else p) * (M // 2048)
            low *= exact if bit else exact - widen * p
            high *= exact + widen * p if bit else exact
        lo += count * _lower(high, 24 * len(path))
        hi += count * _upper(low, 24 * len(path))
    return folded, lo, hi


def slack(widen=1):
    """Upper bound on contraction lost per unchanged adaptive split."""
    if widen not in (1, 2):
        raise ValueError("invalid rounding allowance")
    # For 31 <= p <= 2017, a one gains at most p/M over (2048-p)/2048.
    # The zero ratio is at most 8192/(8192-widen), smaller than this ratio.
    den = 31 * (M // 2048)
    num = den + widen * 2017
    return ((num ** U - 1) // den ** U).bit_length()
