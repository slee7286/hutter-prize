import unittest

from research.tools.packed11 import pack_values, unpack_values


class Packed11(unittest.TestCase):
    def test_alignment(self):
        vals = [2047, 1]
        self.assertEqual(pack_values(vals), bytes.fromhex("ff0f00"))
        self.assertEqual(unpack_values(pack_values(vals), len(vals)), vals)

    def test_invalid(self):
        for value in (0, 2048):
            with self.assertRaises(ValueError):
                pack_values([value])
        with self.assertRaises(ValueError):
            unpack_values(bytes.fromhex("0178"), 1)
