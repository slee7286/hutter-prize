"""Exact small references for the exchangeable sign bound."""

import unittest
from fractions import Fraction
from itertools import product

from research.tools import sign_cost as cost


class SignCostTest(unittest.TestCase):
    def test_small_products(self):
        # Inverse KT probabilities are dyadic or rational; compare directed
        # bounds to exact powers after reducing precision to 1/64 bit.
        def check(bounds, inverse):
            lo, hi = bounds
            self.assertLessEqual(lo, hi)
            self.assertLess(hi - lo, cost.UNIT // 10**9)
            lower = lo * 64 // cost.UNIT
            upper = -(-hi * 64 // cost.UNIT)
            self.assertLessEqual(1 << lower, inverse**64)
            self.assertLessEqual(inverse**64, 1 << upper)

        for a, b in product(range(6), repeat=2):
            kt, fitted = cost.bounds([(a, b)])
            odds = Fraction(1)
            for j, seen in enumerate([*range(a), *range(b)]):
                odds *= Fraction(2*j + 2, 2*seen + 1)
            check(kt, odds)
            check(fitted, Fraction((a+b)**(a+b), a**a * b**b))
            self.assertEqual((kt, fitted), cost.bounds([(b, a)]))
        self.assertEqual(cost.bounds([(1, 0)])[0], (cost.UNIT, cost.UNIT))
        self.assertEqual(cost.bounds([(0, 0)]), ((0, 0), (0, 0)))
        with self.assertRaises(ValueError):
            cost.bounds([(2, -1)])

    def test_partition_and_legal_signs(self):
        # Extreme magnitudes are eligible even if one sign never appears.
        row = [0]*15
        row[0], row[7], row[8] = 1024, 500, 9
        split, pooled = cost.partitions([row, row[::-1]])
        self.assertEqual(split[:7], [(9, 0)] + [(0, 0)]*5 + [(0, 1024)])
        self.assertEqual(pooled, [(9, 9)] + [(0, 0)]*5 + [(1024, 1024)])
        self.assertEqual(cost.bounds(split)[1], (0, 0))
        self.assertLess(cost.bounds(split)[0][1], cost.bounds(pooled)[0][0])
        self.assertEqual(cost.tag(cost.bounds(pooled)[1]), (2066, 259))
        for bad in (row[1:], row + [1], [-1] + row[1:]):
            with self.assertRaises(ValueError):
                cost.partitions([bad])

    def test_round_once_and_fail_closed(self):
        u = cost.UNIT
        self.assertEqual(cost.tag(cost.bounds([(0, 1)]*8)[0]), (8, 1))
        self.assertEqual(cost.tag((8*u+1, 9*u)), (9, 2))
        with self.assertRaises(ValueError):
            cost.tag((8*u, 8*u+1))
        with self.assertRaises(ValueError):
            cost.tag((u, 0))
