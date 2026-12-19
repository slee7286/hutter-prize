"""Independent arithmetic checks; no codec, measurements or hosted data required."""

import math
import struct
import unittest
from fractions import Fraction

from research.tools import confidence_score as screen


class ConfidenceScore(unittest.TestCase):
    def test_exact_nearest_grid_and_complement(self):
        for i in range(1, 65536):
            p = Fraction(i, 65536)
            target = 65536 * (p + p * (1 - p) * (2 * p - 1) / 32)
            lo = math.floor(target)
            best = min((lo, lo + 1), key=lambda n: (abs(target - n), abs(i - n)))
            self.assertEqual(screen.sharpen(i), min(65535, max(1, best)))
            self.assertEqual(screen.sharpen(65536 - i), 65536 - screen.sharpen(i))

    def test_hand_cases_and_msb_first(self):
        screen.self_check()
        trace = [49152] + [16384] * 7
        row = screen.costs(b"\x80", trace)
        self.assertAlmostEqual(row["identity_bits"], 8 * math.log2(4 / 3))
        self.assertAlmostEqual(row["sharpened_bits"], 8 * math.log2(65536 / 49344))
        self.assertGreater(row["saving_ideal_bytes"], 0)
        self.assertLess(screen.costs(b"\x7f", trace)["saving_ideal_bytes"], 0)
        self.assertEqual(screen.costs(b"\x81", [32768] * 8)["identity_bits"], 8)

    def test_reject_wrong_lengths_or_illegal_probability_before_costs(self):
        fixture = bytes(65536)
        raw = struct.pack("<H", 32768) * 524288
        for data, trace in [(fixture[:-1], raw), (fixture, raw[:-2]), (fixture, raw + b"x"),
                            (fixture, raw[:-2] + b"\0\0")]:
            with self.assertRaises(ValueError):
                screen.score(data, trace)

    def test_keep_separate_halves_and_require_both_to_win(self):
        report = screen.score(b"\xff" * 32768 + bytes(32768), b"\x00\xc0" * 524288)
        first, second = report["halves"]
        self.assertGreater(first["saving_ideal_bytes"], 52)
        self.assertLess(second["saving_ideal_bytes"], 0)
        self.assertEqual(report["identity_checked"], 524288)
        self.assertEqual(report["overall"]["bits"], 524288)
        self.assertFalse(report["pass"])
        self.assertTrue(screen.passes(52, 1, 51))
        self.assertFalse(screen.passes(51.99, 1, 50.99))
        self.assertFalse(screen.passes(52, 0, 52))
        self.assertFalse(screen.passes(53, 54, -1))
