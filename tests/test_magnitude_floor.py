"""Analytic checks only: no packed11 execution or data dependency."""

import unittest

from research.tools import magnitude_floor as floor


class MagnitudeTest(unittest.TestCase):
    def test_marginal_cdf_counts_zero_once_and_last_leaf_twice_as_wide(self):
        unit = floor.D // 16
        self.assertEqual(floor.endpoints([1024] * 14),
                         tuple(x * unit for x in (0, 1, 3, 5, 7, 9, 11, 13, 16)))
        with self.assertRaises(ValueError):
            floor.endpoints([1] + [2047] * 13)  # zero has four rare branches

    def test_cumulative_rounding_for_every_magnitude(self):
        table = [512, 1536] + [1024] * 12
        cuts = floor.endpoints(table)
        for q in range(-7, 8):
            h = [int(i == q) for i in range(-7, 8)]
            k, lo, hi = floor.matrix(h, table)
            self.assertTrue(0 < lo <= hi)
            for r in (floor.M, floor.M + 2047, (1 << 32) - 1):
                a, b = cuts[abs(q):abs(q) + 2]
                width = (r * b) // floor.D - (r * a) // floor.D
                self.assertGreater(width, 0)
                self.assertLessEqual((width ** floor.U) << k, r ** floor.U)

    def test_both_extreme_paths_and_unrelated_slack(self):
        table = [1024] * 14
        for q, depth in ((-7, 4), (7, 3), (0, 4)):
            h = [int(i == q) for i in range(-7, 8)]
            _, lo, hi = floor.matrix(h, table)
            self.assertLessEqual(lo, depth * floor.U)
            self.assertGreaterEqual(hi, depth * floor.U)
        for p in (31, 1024, 2017):
            r, s = floor.M, floor.M + 2047
            for old, new in (((r >> 11) * p, (s >> 11) * p),
                             (r - (r >> 11) * p, s - (s >> 11) * p)):
                self.assertLessEqual((new * r) ** floor.U,
                                     ((old * s) ** floor.U) << floor.slack())
        self.assertGreater(floor.slack(2), floor.slack())
