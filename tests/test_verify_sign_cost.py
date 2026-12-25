import unittest
from decimal import Decimal, localcontext
from fractions import Fraction

from research.tools import verify_sign_cost as check


class RecurrenceTest(unittest.TestCase):
    def test_half_counts_and_fitted_reference(self):
        with localcontext() as ctx:
            ctx.prec = 65
            # The first sign is fair; ++- has mass 1/2 * 3/4 * 1/6.
            for cells, kt, best in [([], 1, 1), ([(0, 0)], 1, 1),
                                    ([(1, 0)], 2, 1), ([(0, 1)], 2, 1),
                                    ([(2, 1)], 16, Decimal(27)/4),
                                    ([(1, 1), (0, 2)], Decimal(64)/3, 4)]:
                for (lo, hi), inverse in zip(check.verify(cells), (kt, best), strict=True):
                    reference = Fraction(Decimal(inverse).ln() / Decimal(2).ln())
                    self.assertLessEqual(lo, reference)
                    self.assertLessEqual(reference, hi)
                    self.assertLess(hi - lo, Fraction(1, 10**20))

    def test_second_sign_run_crosses_block_boundary(self):
        cells = [(2, 517), (777, 1)]
        self.assertEqual(check.verify(cells), check.verify([(517, 2), (1, 777)]))
