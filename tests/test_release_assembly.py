"""Check the forward ledger without reading a release file or its footer."""

import hashlib
import struct
import unittest

from research.tools.release_assembly import forward, model_layout


class Assembly(unittest.TestCase):
    def test_only_compressor_stores_order_but_both_footers_declare_it(self):
        sizes = {"code": 5, "dictionary": 2, "order": 3, "weights": 7, "payload": 41}
        pins = {name: {"bytes": n, "sha256": str(n)} for name, n in sizes.items()}
        for archive, total in [(False, 33), (True, 71)]:
            entry = forward(pins, archive, total)
            self.assertEqual(entry["nonpayload"], 30 if archive else 33)
            rows = entry["regions"]
            self.assertEqual("order" in rows, not archive)
            self.assertEqual("payload" in rows, archive)
            self.assertEqual(rows["weights"]["start"], 7 if archive else 10)
            self.assertEqual(rows["footer"]["end"], total)
            footer = struct.pack("<4I", 2, 3, 41 if archive else 0, 7)
            self.assertEqual(rows["footer"]["sha256"], hashlib.sha256(footer).hexdigest())
        with self.assertRaises(ValueError):
            forward(pins, False, 34)

    def test_model_packing_bits_do_not_add_an_extra_byte(self):
        model = model_layout(7, 33, 4, 11, 11)
        self.assertEqual(model["header"], [7, 23])
        self.assertEqual(model["tables"], [23, 29])
        self.assertEqual(model["padding_bits"], 4)
        self.assertEqual(model["range_stream"], [29, 40])
        with self.assertRaises(ValueError):
            model_layout(7, 31, 4, 11, 11)
