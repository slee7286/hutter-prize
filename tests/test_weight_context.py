import struct
import unittest

from research.tools import weight_context as wc


class WeightContext(unittest.TestCase):
    def test_dump_and_deliberate_legal_corruption(self):
        raw = struct.pack("<IIcB4I", 1, 1, b"q", 0, 2, 1, 3, 3) + bytes([249, 0, 7])
        checked = wc.compare_dump(raw, raw, ["q"], (1, 1, 3))
        self.assertEqual(checked["mutation_offset"], len(raw) - 3)
        for bad in [raw[:-1], raw + b"x", raw[:-1] + b"\x06"]:
            with self.assertRaises(ValueError):
                wc.compare_dump(raw, bad, ["q"], (1, 1, 3))
        with self.assertRaises(ValueError):
            wc.compare_dump(raw, raw, ["x"], (1, 1, 3))

    def test_strict_tensor_boundaries(self):
        rows = b"q\t1\t8\nh\t2\t12\n"
        self.assertEqual(wc.trace(rows, 12, 2), [("q", 1, 8), ("h", 2, 4)])
        for bad in [rows[:-5], rows + rows, rows.replace(b"8", b"15"), rows.replace(b"h", b"q")]:
            with self.assertRaises(ValueError):
                wc.trace(bad, 12, 2)
        with self.assertRaises(ValueError):
            wc.trace(rows, 13, 2)

    def test_repack_preserves_suffix_and_count(self):
        raw = struct.pack("<8sII2H", b"FX2TFT01", 2, 4, 1024, 1) + b"hello"
        self.assertEqual(wc.repack(raw), struct.pack("<8sII", b"FX2TFT11", 2, 3) + b"\x00\x0c\x00hello")
        with self.assertRaises(ValueError):
            wc.repack(raw[:17])

    def test_instrument_only_the_binary_reader(self):
        with self.assertRaises(ValueError):
            wc.instrument("unrecognized input", False)
