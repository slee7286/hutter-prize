"""Accounting must count physical spans once, including both copies."""

import unittest

from research.tools.donor_accounting import ledger
from research.tools.donor_layout import by_receipt


class DonorAccounting(unittest.TestCase):
    def test_totals_exclude_nested_ranges_and_unpriced_options(self):
        def pair(code, weights):
            sizes = {"code": code, "dictionary": 9, "order": 4, "payload": 99, "weights": weights}
            result = {}
            for name in ("cmix", "archive9"):
                spans = by_receipt(sizes, name == "archive9")
                result[name] = {"bytes": spans["footer"][1], "spans": spans,
                                "inside_payload": {"settled": [0, 3]}}
            return result

        maps = {"repaired": pair(50, 12), "packed11": pair(52, 8)}
        account = ledger(maps, 200)
        self.assertEqual(account["saving_by_role"]["code"], -4)
        self.assertEqual(account["saving_by_role"]["weights"], 8)
        self.assertEqual(account["saving_by_role"]["order"], 0)
        self.assertEqual(account["pair_saving"], 4)
        self.assertEqual(account["packed11"]["machinery"], 174)
        self.assertEqual(account["packed11"]["total"], 273)
        self.assertEqual(account["gap_before_options"], 73)
        self.assertIsNone(account["option_bytes"])
        maps["repaired"]["cmix"]["bytes"] += 1
        with self.assertRaises(ValueError):
            ledger(maps, 200)
