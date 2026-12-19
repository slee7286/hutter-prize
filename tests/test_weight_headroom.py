import struct
import unittest
from unittest.mock import patch

from research.tools import weight_headroom as screen
from research.tools.dictionary_repair import receipt
from research.tools.weight_integration import meta


class WeightHeadroom(unittest.TestCase):
    def test_groups_follow_storage_order(self):
        # Every row is constant, every column perfectly balanced.
        costs = screen.costs(bytes([1, 1, 1, 255, 255, 255]), 2, 3)
        self.assertEqual(costs["tensor"], (6, 1))
        self.assertEqual(costs["halves"], (0, 2))
        self.assertEqual(costs["rows"], (0, 2))
        self.assertEqual(costs["columns"], (6, 3))

    def test_invalid_matrix(self):
        for data in (b"\x00\x08", b"\xf8\x00", b"\x00"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                screen.costs(data, 1, 2)

    def test_free_choice_is_per_matrix_and_tables_are_packed_once(self):
        # Two matrices prefer opposite axes. The third tensor isn't int8.
        def tensor(name, data, dtype=0):
            return struct.pack("<I1sB4I", 1, name, dtype, 2, 2, 2, len(data)) + data

        dump = (
            struct.pack("<I", 3)
            + tensor(b"a", b"\x00\x00\x01\x01")
            + tensor(b"b", b"\x00\x01\x00\x01")
            + tensor(b"c", bytes(8), 1)
        )
        result = screen.analyze(dump, meta(dump), 3, 2, 8)
        self.assertEqual(result["free_choice_bits"], 0)
        self.assertEqual(result["partitions"]["columns"]["ideal_bits"], 4)
        self.assertEqual(result["partitions"]["tensor"]["table_bytes"], 39)
        for bad in (dump[:-1], dump + b"x", bytes(len(dump))):
            with self.assertRaises(ValueError):
                screen.analyze(bad, meta(dump), 3, 2, 8)
        with self.assertRaises(ValueError):
            screen.analyze(dump, meta(dump), 3, 2, 9)

    def test_screen_uses_the_audited_pair(self):
        with (
            patch.object(screen, "audit", side_effect=ValueError("blocked")),
            self.assertRaisesRegex(ValueError, "blocked"),
        ):
            screen.screen()

    @unittest.skipUnless(
        (screen.BUILD / "original.dump").is_file(), "local dump not installed"
    )
    def test_reproduce_retained_screen(self):
        self.assertEqual(screen.screen(), receipt("weight-headroom-result"))
