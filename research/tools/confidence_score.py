"""Offline cost screen. Accept only the intermediate fixture and a grid trace."""

import math
import struct

from .weight_integration import need

SCALE = 1 << 16
BITS = 524288


def sharpen(i):
    # In grid units, round the magnitude of the displacement, not the
    # absolute coordinate. An exact half-step therefore stays closer to i.
    numerator = i * (SCALE - i) * (2 * i - SCALE)
    denominator = 32 * SCALE**2
    steps, rem = divmod(abs(numerator), denominator)
    steps += 2 * rem > denominator
    shifted = i + steps if numerator >= 0 else i - steps
    return min(SCALE - 1, max(1, shifted))


def costs(data, values):
    def losses(grid):
        for pos, i in enumerate(grid):
            bit = (data[pos // 8] >> (7 - pos % 8)) & 1
            yield -math.log2((i if bit else SCALE - i) / SCALE)

    need(len(data) * 8 == len(values), "unaligned observations")
    before = math.fsum(losses(values))
    after = math.fsum(losses(map(sharpen, values)))
    return row(len(values), before, after)


def row(n, before, after):
    return {"bits": n, "identity_bits": before, "sharpened_bits": after,
            "saving_ideal_bytes": (before - after) / 8}


def self_check():
    need(costs(b"\xaa", [32768] * 8) == row(8, 8.0, 8.0), "half-probability case")
    values = [49152] + [16384] * 7
    correct = costs(b"\x80", values)
    wrong = costs(b"\x7f", values)
    need(sharpen(49152) == 49344 and sharpen(16384) == 16192, "quarter grid")
    need(correct == costs(b"\x7f", [SCALE - i for i in values]), "complement")
    need(math.isclose(correct["identity_bits"], 8 * math.log2(4 / 3))
         and math.isclose(correct["sharpened_bits"], 8 * math.log2(SCALE / 49344))
         and wrong["identity_bits"] == 16 and wrong["saving_ideal_bytes"] < 0,
         "bit order or log cost")


def passes(total, first, second):
    return total >= 52 and min(first, second) > 0


def score(fixture, trace):
    need(len(fixture) == BITS // 8 and len(trace) == 2 * BITS, "wrong observation count")
    values = struct.unpack(f"<{BITS}H", trace)
    need(all(0 < i < SCALE and round((i / SCALE) * SCALE) == i for i in values),
         "illegal grid or identity drift")
    self_check()
    halves = [costs(fixture[k // 8:(k + BITS // 2) // 8], values[k:k + BITS // 2])
              for k in (0, BITS // 2)]
    overall = row(BITS, math.fsum(h["identity_bits"] for h in halves),
                  math.fsum(h["sharpened_bits"] for h in halves))
    return {
        "identity_checked": len(values), "hand_checks": ["half", "complement", "MSB first"],
        "grid_min": min(values), "grid_max": max(values), "halves": halves, "overall": overall,
        "pass": passes(overall["saving_ideal_bytes"], *(h["saving_ideal_bytes"] for h in halves)),
    }
