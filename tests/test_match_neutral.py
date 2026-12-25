"""Small, deterministic controls for the word-match intervention."""

import struct
import unittest

from research.tools.supervised_encode import outputs


class MatchNeutral(unittest.TestCase):
    def test_export_contract(self):
        shared = dict(grid=524288 * 2, audit=16 * 8 + 461 * 8, stats=128)
        self.assertEqual(outputs('match-encode'), dict(shared, counts=128, body=65536))
        self.assertEqual(outputs('match-decode'), dict(shared, restored=65536))

    def test_slot_and_initialization_controls(self):
        from research.tools.match_neutral import check_input

        offsets = struct.pack('<16Q', *range(16))
        before = struct.pack('<461f', *([1.] * 461))
        after = bytearray(before)
        struct.pack_into('<f', after, 433 * 4, 0.)
        control = offsets + before + before
        muted = offsets + before + after
        check_input(control, False, control)
        check_input(muted, True, control)
        for raw, mute in [(control, True), (muted, False), (muted[:-1], True),
                          (b'x' + muted[1:], True), (muted[:-1] + b'x', True)]:
            with self.assertRaises(ValueError):
                check_input(raw, mute, control)

    def test_grid_and_flush_controls(self):
        from research.tools.match_neutral import first_change, terminated

        reference = struct.pack('<3H', 100, 200, 300)
        changed = struct.pack('<3H', 100, 201, 300)
        self.assertEqual(first_change(reference, changed), (1, 200, 201))
        for other in [reference, changed[:-2], changed[:-1]]:
            with self.assertRaises(ValueError):
                first_change(reference, other)
        for n in (5830, 5831, 5832):
            counts = f'524288 {n - 1}\n'.encode()
            self.assertEqual(terminated(n, counts), n - 5831)
            with self.assertRaises(ValueError):
                terminated(n - 1, counts)
