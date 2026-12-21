"""Full-container matches, including overlapping starts and false suffixes."""

import unittest

from research.tools import container_spans as spans


class ContainerSpans(unittest.TestCase):
    def test_each_method_counts_overlaps_and_checks_the_entire_blob(self):
        blob = b".\x00(\n" * 10
        bad = b"?" + blob[1:]
        for search in (spans.direct, spans.by_suffix):
            with self.subTest(method=search.__name__):
                self.assertEqual(search(blob + blob[:4], blob), [(0, 40), (4, 44)])
                self.assertEqual(search(bad + b"!" + blob, blob), [(41, 81)])
                self.assertEqual(search(blob[1:], blob), [])
                self.assertEqual(search(b"\x00.?\x00.?", b".?"), [(1, 3), (4, 6)])
                with self.assertRaises(ValueError):
                    search(blob, b"")

    def test_physical_charge_requires_agreement_and_disjoint_full_objects(self):
        blobs = {"a": b"abc", "b": b"cd"}
        found = {"a": [(0, 3)], "b": [(3, 5)]}
        self.assertEqual(spans.verified_bytes(b"abccd", blobs, found), 5)
        for data, wrong in [
            (b"abccd", {"a": [], "b": [(3, 5)]}),
            (b"abccd", {"a": [(0, 3)]}),
            (b"abcd", {"a": [(0, 3)], "b": [(2, 4)]}),
            (b"abccd", {"a": [(1, 4)], "b": [(3, 5)]}),
        ]:
            with self.assertRaises(ValueError):
                spans.verified_bytes(data, blobs, wrong)
