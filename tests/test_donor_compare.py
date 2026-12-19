"""Use short stand-ins for bounded streaming, EOF and mutation checks."""

import io
import unittest

from research.tools.donor_compare import compare, negatives, region_hash


class Comparator(unittest.TestCase):
    def test_compares_only_the_two_requested_spans(self):
        a = io.BytesIO(b"xyz12345678donor")
        b = io.BytesIO(b"_12345678other")
        self.assertEqual(compare(a, 3, b, 1, 8, chunk=3), {"matched": 8, "first_difference": None})
        self.assertEqual((a.tell(), b.tell()), (11, 9))
        self.assertEqual(region_hash(a, 3, 8), region_hash(b, 1, 8))
        with self.assertRaises(ValueError):
            region_hash(a, 3, 20)

    def test_first_difference_even_before_an_eof_in_same_chunk(self):
        for other, offset in [(b"xbc", 0), (b"abcx", 3), (b"abcde", 5), (b"abcdefX", 6)]:
            result = compare(io.BytesIO(b"abcdefg"), 0, io.BytesIO(b"!" + other), 1, 7, chunk=3)
            self.assertEqual(result["matched"], offset)
            self.assertEqual(result["first_difference"]["relative"], offset)
            self.assertEqual(result["first_difference"]["right_offset"], 1 + offset)
            self.assertEqual(result["first_difference"]["right"],
                             other[offset] if offset < len(other) else None)
        with self.assertRaises(ValueError):
            compare(io.BytesIO(b"a"), 0, io.BytesIO(b"a"), 0, 2)

    def test_mutations_are_relative_to_payload_and_leave_original_untouched(self):
        raw = b"outside123456789trailer"
        original = io.BytesIO(raw)
        result = negatives(original, 7, 9, 4)
        self.assertEqual(result["flip"]["first_difference"]["relative"], 4)
        self.assertEqual(result["truncate"]["first_difference"]["relative"], 8)
        self.assertIsNone(result["truncate"]["first_difference"]["right"])
        self.assertEqual(original.getvalue(), raw)

    def test_invalid_arguments_do_not_report_vacuous_matches(self):
        for n, chunk in [(0, 1), (5, 0), (-1, 1)]:
            with self.assertRaises(ValueError):
                compare(io.BytesIO(), 0, io.BytesIO(), 0, n, chunk=chunk)
