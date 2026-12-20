"""Small exact-pattern tests, independent of retained weight files."""

import unittest

from research.tools import tensor_reuse as reuse


class ReuseTest(unittest.TestCase):
    def test_fill_precedes_copy_and_preserves_scalar_boundaries(self):
        values = [b"\x00\x80" * 3, b"\x00\x80" * 3, b"\x80\x00" * 3,
                  b"\x00\x80\x00\x00", b"\x00\x80", b"\x00\x80"]
        rows = [(str(i), 1, (len(v) // 2,), v, 2, 0) for i, v in enumerate(values)]
        self.assertEqual(reuse.classify(rows), [
            ("fill", b"\x00\x80"), ("fill", b"\x00\x80"), ("fill", b"\x80\x00"),
            ("retain", None), ("retain", None), ("copy", 4),
        ])

    def test_first_compatible_source_and_literal_cost(self):
        v = bytes(range(8))
        rows = [("matrix", 0, (2, 4), v, 1, 4), ("flat", 0, (8,), v, 1, 5),
                ("other", 1, (4,), v, 2, 2), ("rope.sin", 2, (2,), v, 4, 0),
                ("same", 0, (2, 4), v, 1, 5), ("again", 0, (2, 4), v, 1, 6),
                ("constant", 3, (2,), b"abcdabcd", 3, 1)]
        actions = reuse.classify(rows)
        self.assertEqual(actions[3], ("implicit", None))
        self.assertEqual(actions[4:6], [("copy", 0), ("copy", 0)])
        self.assertEqual(reuse.instructions(actions), b"\x70C\0\0C\0\0Fabcd")
        with self.assertRaises(ValueError):
            reuse.instructions([("copy", 0)])

    def test_exclude_malformed_or_out_of_range_storage(self):
        for row in [("a", 0, (1,), b"\x08", 1, 0), ("b", 2, (1,), b"a", 3, 0),
                    ("c", 1, (1,), b"xx", 1, 0), ("d", -1, (1,), b"abcd", 3, 0)]:
            with self.assertRaises(ValueError):
                reuse.classify([row])
