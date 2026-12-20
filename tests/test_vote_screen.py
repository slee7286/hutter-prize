"""Small histories only. No codec, release or captured outcomes needed."""

import math
import unittest
from struct import pack


class VoteTest(unittest.TestCase):
    def test_fixed_gate_checks_both_windows_before_deciding(self):
        from research.tools.vote_screen import decision

        good = dict(disagreements=256, gain_bits=8, positive_quarters=3)
        self.assertEqual(decision([good, good]), "pass")
        self.assertEqual(decision([dict(good, gain_bits=-1), dict(good, disagreements=255)]),
                         "blocked")
        for change in [dict(gain_bits=0), dict(gain_bits=7.99), dict(positive_quarters=2)]:
            self.assertEqual(decision([good, dict(good, **change)]), "fail")
        with self.assertRaises(ValueError):
            decision([good, dict(good, gain_bits=float("nan"))])

    def test_independent_scan_detects_a_reset_on_a_sampled_byte(self):
        from research.tools.vote_screen import Vote, score_range

        raw = bytes(129)
        rows = b"".join(pack("<IHB", i, 32768, 0) for i in range(129 * 8))
        with self.assertRaisesRegex(ValueError, "history at byte 128"):
            score_range(Vote(), raw, rows, 128, 129)
        vote = Vote()
        for _ in range(128 * 8):
            vote.observe(0)
        result = score_range(vote, raw, rows, 128, 129)
        self.assertEqual(result["checked_bytes"], 1)
        self.assertEqual(result["eligible_bits"], 8)
        self.assertEqual(result["disagreements"], 0)
        self.assertAlmostEqual(result["gain_bits"], 8 * math.log2(1.01))

    def test_missing_guard_is_not_a_valid_capture(self):
        from research.tools.vote_screen import score

        with self.assertRaisesRegex(ValueError, "capture length"):
            score(bytes(196608), b"")

    def test_strict_vote_disagreement_is_not_a_blend_flip(self):
        from research.tools.vote_screen import Vote, score_range

        for target, grid in [(0x80, 16384), (0x7f, 49152)]:
            vote = Vote()
            vote.followers = bytes([target ^ 0x40])
            rows = b"".join(pack("<IHB", i, grid if i == 0 else 32768, (target >> (7-i)) & 1)
                            for i in range(8))
            result = score_range(vote, bytes([target]), rows, 0, 1)
            # First bit corrected; on the second p ties and q is wrong. Then abstain.
            self.assertEqual(result["eligible_bits"], 2)
            self.assertEqual(result["disagreements"], 1)
            self.assertEqual((result["corrected"], result["spoiled"]), (1, 0))
            self.assertEqual(result["disagreement_loss_bits"], 2)
            self.assertAlmostEqual(result["gain_bits"], math.log2(1.03) + math.log2(0.99))

    def test_spoil_and_position_checks(self):
        from research.tools.vote_screen import Vote, score_range

        vote = Vote()
        vote.followers = b"\xff"
        rows = b"".join(pack("<IHB", i, 16384, 0) for i in range(8))
        result = score_range(vote, b"\x00", rows, 0, 1)
        self.assertEqual((result["corrected"], result["spoiled"]), (0, 1))
        self.assertAlmostEqual(result["gain_bits"], math.log2(0.99))
        for bad in (rows[7:] + rows[:7], rows[:-1] + b"\x01", pack("<IHB", 0, 0, 0) + rows[7:]):
            with self.assertRaises(ValueError):
                score_range(Vote(), b"\x00", bad, 0, 1)

    def test_scan_includes_overlaps_and_stops_at_last_slot_collision(self):
        from research.tools.vote_screen import Vote, scan

        k, d = b"abcdefgh", b"UVWXYZgh"
        for history, wanted in [(k, b""), (k + b"x" + k, b"x"),
                                (b"a" * 13, b"aaaa"),
                                (k + b"x" + d + b"y" + k, b""),
                                (k + b"x" + d + b"y" + k + b"z" + k, b"z")]:
            vote = Vote()
            for byte in history:
                for shift in reversed(range(8)):
                    vote.observe((byte >> shift) & 1)
            self.assertEqual(vote.followers, wanted)
            self.assertEqual(scan(history), wanted)

    def test_future_cannot_change_a_prediction_even_within_a_byte(self):
        from research.tools.vote_screen import Vote

        def predictions(data):
            vote = Vote()
            out = []
            for byte in data:
                for shift in reversed(range(8)):
                    out.append(vote.predict())
                    vote.observe((byte >> shift) & 1)
            return out

        history = b"abcdefghxabcdefgh"
        left = predictions(history + b"xabcdefghi")
        right = predictions(history + b"yzz")
        end = 8 * (len(history) + 1)
        self.assertEqual(left[:end], right[:end])
        self.assertEqual(left[end - 1], (0, 8))
        self.assertEqual(predictions(history + b"\xff")[-7:], [(0, 0)] * 7)

    def test_filter_does_not_reassign_weights(self):
        from research.tools.vote_screen import Vote, reference_vote

        vote = Vote()
        vote.followers = bytes([0x00, 0x80, 0x00, 0xc0])
        vote.observe(1)
        self.assertEqual(vote.predict(), (1, 5))
        self.assertEqual(reference_vote(vote.followers, "1"), (1, 5))

    def test_order_matters_only_after_the_shared_seven_bits(self):
        from research.tools.vote_screen import Vote

        key = b"abcdefgh"
        for history, newest, ones in [(b"xxyx", b"xyxx", 4), (b"yxxx", b"xxxy", 1)]:
            vote = Vote()
            for byte in b"".join(key + bytes([x]) for x in history) + key:
                for shift in reversed(range(8)):
                    vote.observe((byte >> shift) & 1)
            self.assertEqual(vote.followers, newest)
            for bit in (0, 1, 1, 1, 1, 0, 0):
                self.assertEqual(vote.predict(), (bit * 15, 15))
                vote.observe(bit)
            self.assertEqual(vote.predict(), (ones, 15))
