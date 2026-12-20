"""Small synthetic checks; no retained data or codec needed."""

import unittest
from struct import pack

from research.tools.encoder_control import HEADER
from research.tools.donor_extension import check_body, replay


class Extension(unittest.TestCase):
    def test_pair_reports_first_divergent_bit_and_checks_guard(self):
        from research.tools.verify_extension import compare

        rows = b"".join(pack("<IHB", i, 32768, 0) for i in range(32))
        ends = (1, 2, 3, 4)
        windows = compare(rows, rows, bytes(4), ends)
        self.assertEqual([w["records"] for w in windows], [8] * 4)
        for index, field in [(9, 4), (16, 0), (31, 6)]:
            changed = bytearray(rows)
            changed[index * 7 + field] ^= 1
            with self.assertRaisesRegex(ValueError, f"bit {index}"):
                compare(rows, changed, bytes(4), ends)
        with self.assertRaises(ValueError):
            compare(rows, rows[:-7], bytes(4), ends)

    def test_decoder_counts_include_lookahead_at_each_boundary(self):
        from research.tools.continuous_replay import check_counts

        marks = [5, 13, 20, 24]
        lines = b"65536 9\n131072 17\n196608 24\n200704 28\n"
        self.assertEqual(check_counts(lines, marks, "decode"), [9, 17, 24, 28])
        for bad in (lines[:-3], lines.replace(b"24", b"23"), lines.replace(b"131072", b"131071")):
            with self.assertRaises(ValueError):
                check_counts(bad, marks, "decode")
        with self.assertRaises(ValueError):
            check_counts(lines, marks, "encode")

    def test_grid_position_label_and_reference(self):
        raw = b"\x80"
        grid = pack("<8H", 32768, *([32769] * 7))
        rows = b"".join(pack("<IHB", i, 32769 - (i == 0), int(i == 0)) for i in range(8))
        body, marks = replay(rows, raw, raw, grid, [1])
        self.assertEqual((body, marks), (b"\x7f", [1]))
        for records, ref, prior in [(rows[7:] + rows[:7], raw, grid),
                                    (rows, b"\x01", grid), (rows, raw, grid[2:] + grid[:2]),
                                    (rows[:-1] + b"\x01", raw, grid), (rows[:-7], raw, grid)]:
            with self.assertRaises(ValueError):
                replay(records, raw, ref, prior, [1])

    def test_require_settled_coverage_and_compare_past_dependency(self):
        donor = HEADER + b"abcde"
        check_body(donor, b"abcd", 3)
        with self.assertRaisesRegex(ValueError, "guard"):
            check_body(donor, b"ab", 3)
        with self.assertRaisesRegex(ValueError, "offset 3"):
            check_body(donor, b"abcx", 3)
        with self.assertRaises(ValueError):
            check_body(donor[1:], b"abcd", 3)
