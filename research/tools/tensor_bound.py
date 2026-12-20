"""Lower-bound normalization in one packed11 stream from unchanged INT4 events."""

from collections import Counter

UNITS = 256  # units per bit


def _contraction(numerator):
    # Round -log2(numerator / 2**24) down, using only integer operations.
    power = numerator ** UNITS
    return 24 * UNITS - (power - 1).bit_length()


def branch_units(p):
    """Minimum contraction for each outcome of (range >> 11) * p."""
    if not 1 <= p < 2048:
        raise ValueError("invalid split probability")
    # The zero interval can only shrink under truncation. The one interval
    # gains less than p, and the incoming range is at least 2**24.
    return _contraction(p << 13), _contraction(((2048 - p) << 13) + p)


def matrix_units(data, probabilities):
    """Count fixed binary branches from a histogram of signed byte weights."""
    if len(probabilities) != 14:
        raise ValueError("expected 14 splits")
    counts = [0] * 32
    for x, count in Counter(data).items():
        signed = x if x < 128 else x - 256
        if not -7 <= signed <= 7:
            raise ValueError("invalid weight")
        counts[16 + signed + 7] = count
    # Node 15 has only a left child. The loader makes no split there.
    counts[15] = counts[30]
    units = 0
    for node in range(14, 0, -1):
        left, right = counts[2 * node], counts[2 * node + 1]
        counts[node] = left + right
        zero, one = branch_units(probabilities[node - 1])
        units += left * zero + right * one
    return units


def minimum_shifts(units):
    """Apply once to the stream total, allowing all other events for free."""
    # Final range >= 2**24, initial < 2**32, each shift multiplies by 256.
    # Thus shifts > units / (8 * UNITS) - 1, including exact multiples.
    return units // (8 * UNITS)
