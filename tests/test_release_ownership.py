"""Independent missing-copy and contiguous-shift controls on small fixtures."""

import copy
import hashlib
import io
import unittest

from research.tools.release_assembly import forward
from research.tools.release_ownership import check, controls, inspect_model


class CrossCheck(unittest.TestCase):
    def test_displacement_can_preserve_all_totals_and_still_be_wrong(self):
        items = {role: {"bytes": n, "sha256": role} for role, n in
                 [("code", 10), ("dictionary", 4), ("order", 3), ("weights", 30), ("payload", 42)]}
        expected = forward(items, True, 102)
        spans = {k: [v["start"], v["end"]] for k, v in expected["regions"].items()}
        original = copy.deepcopy(spans)
        check(expected, spans, True)
        results = controls(expected, spans)
        self.assertEqual(results["boundary"], "reader/writer boundary: dictionary")
        self.assertEqual(results["missing_copy"], "wrong component set")
        self.assertEqual(original, spans)
        expected["nonpayload"] += 1
        with self.assertRaisesRegex(ValueError, "nonpayload"):
            check(expected, spans, True)

    def test_reject_nonzero_unused_high_bits(self):
        model = {"tables": [2, 3], "range_stream": [3, 7], "padding_bits": 2}
        inspect_model(io.BytesIO(b"aa\x3fdata"), model, hashlib.sha256(b"data").hexdigest())
        with self.assertRaisesRegex(ValueError, "padding"):
            inspect_model(io.BytesIO(b"aa\x40data"), model, "")
