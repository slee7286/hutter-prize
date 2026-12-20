"""Small histories only. No codec, release or captured outcomes needed."""

import unittest


class VoteTest(unittest.TestCase):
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
