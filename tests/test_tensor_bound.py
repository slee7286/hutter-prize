"""Static range bounds, not a simulation of the encoder."""

import unittest

from research.tools import tensor_bound as bound


class BoundTest(unittest.TestCase):
    def test_round_down_even_after_integer_split(self):
        self.assertEqual(bound.branch_units(1024), (256, 255))
        for p in (1, 2, 511, 1024, 2047):
            for r in (1 << 24, (1 << 24) + 2047, (1 << 32) - 1):
                cut = (r >> 11) * p
                for child, k in zip((cut, r - cut), bound.branch_units(p), strict=True):
                    self.assertGreaterEqual(k, 0)
                    self.assertLessEqual((child ** 256) << k, r ** 256)

    def test_signed_weights_and_deterministic_final_branch(self):
        table = [1024] * 14
        # -7 maps to 0000, +7 to 1110 (last zero costs nothing).
        self.assertEqual(bound.matrix_units(b"\xf9", table), 4 * 256)
        self.assertEqual(bound.matrix_units(b"\x07" * 3, table), 3 * 3 * 255)
        table[1] = 512
        self.assertEqual(bound.matrix_units(b"\xf9\x07", table), 5 * 256 + 3 * 255)

    def test_only_one_initial_range_allowance(self):
        self.assertEqual(bound.minimum_shifts(0), 0)
        self.assertEqual(bound.minimum_shifts(2047), 0)
        self.assertEqual(bound.minimum_shifts(2048), 1)
        self.assertEqual(bound.minimum_shifts(4096), 2)

    def test_bad_table_or_invalid_weight(self):
        for p in (0, 2048):
            with self.assertRaises(ValueError):
                bound.branch_units(p)
        with self.assertRaises(ValueError):
            bound.matrix_units(b"\x08", [1] * 14)
        with self.assertRaises(ValueError):
            bound.matrix_units(b"\x00", [1] * 15)
