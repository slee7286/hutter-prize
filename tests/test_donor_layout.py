"""Layout checks use invented lengths, not any of the retained binaries."""

import io
import struct
import unittest

from research.tools.donor_layout import by_footer, by_receipt, check_map, framing


class Layout(unittest.TestCase):
    def test_order_is_metadata_only_in_archive(self):
        sizes = {"code": 13, "dictionary": 2, "order": 7, "weights": 3, "payload": 41}
        for archive in (False, True):
            length = 41 if archive else 0
            footer = struct.pack("<4i", 2, 7, length, 3)
            n = 13 + 2 + (0 if archive else 7) + 3 + length + 16
            actual, fields = by_footer(io.BytesIO(bytes(n - 16) + footer), n, archive)
            expected = by_receipt(sizes, archive)
            self.assertEqual(fields, [2, 7, length, 3])
            self.assertEqual(actual, expected)
            self.assertEqual("order" in actual, not archive)
            self.assertEqual("payload" in actual, archive)
            check_map(actual, n, archive)

    def test_refuse_overshoot_negative_missing_or_wrong_mode(self):
        for fields in [(1, 2, 3, 0), (1, 2, -3, 1), (4, 5, 9, 2), (2, 2, 0, 3)]:
            with self.assertRaises(ValueError):
                by_footer(io.BytesIO(bytes(12) + struct.pack("<4i", *fields)), 28, True)
        with self.assertRaises(ValueError):
            by_footer(io.BytesIO(bytes(24)), 28, False)

    def test_no_gaps_overlaps_or_extra_bytes(self):
        sizes = {"code": 13, "dictionary": 2, "order": 7, "weights": 3, "payload": 41}
        original = by_receipt(sizes, False)
        for span in [[12, 15], [14, 15], [13, 13], [15, 13]]:
            with self.assertRaises(ValueError):
                check_map({**original, "dictionary": span}, 41, False)
        with self.assertRaises(ValueError):
            check_map(original, 42, False)

    def test_parse_flag_big_endian_length_and_vocab_without_consuming_body(self):
        prefix = (2**39 + 10000).to_bytes(5, "big") + bytes([3]) * 32
        stream = io.BytesIO(b"skip" + prefix + b"body")
        self.assertEqual(framing(stream, 4), (prefix, 10000, 64))
        self.assertEqual(stream.read(), b"body")
        for bad in [bytes(37), prefix[:-1], (10000).to_bytes(5, "big") + prefix[5:]]:
            with self.assertRaises(ValueError):
                framing(io.BytesIO(bad), 0)
