"""Grading and framing checks without running a codec."""

import tempfile
import unittest
from pathlib import Path

from research.tools.encoder_control import HEADER


class Replay(unittest.TestCase):
    def test_sparse_ppm_mapping_charges_only_allocated_scratch(self):
        from research.tools.encoder_replay import scratch_bytes

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ppm.temp"
            with path.open("wb") as stream:
                stream.seek(16 * 1024**2)
                stream.write(b"x")
            self.assertGreaterEqual(scratch_bytes(tmp), path.stat().st_blocks * 512)
            self.assertLess(scratch_bytes(tmp), path.stat().st_size)

    def test_short_stream_changes_only_bound_and_keeps_termination(self):
        from research.tools.encoder_replay import diagnostic_stream

        body = b"abc!"
        stream = diagnostic_stream(body)
        self.assertEqual(stream[:5], bytes.fromhex("8000010000"))
        self.assertEqual(stream[5:37], HEADER[5:])
        self.assertEqual(stream[37:], body)

    def test_repeat_requires_even_the_ignored_terminator_to_be_identical(self):
        from research.tools.encoder_replay import check_captures

        donor = HEADER + b"abcX"
        first = (524288, 3, b"abc!")
        result = check_captures(donor, first, first)
        self.assertEqual(result["matches"], [{"status": "match", "compared": 3}] * 2)
        self.assertEqual(result["flipped"]["offset"], 2)
        self.assertEqual(result["truncated"], {"status": "incomplete"})
        with self.assertRaisesRegex(ValueError, "unstable"):
            check_captures(donor, first, (524288, 3, b"abc?"))
        for bad in [(524287, 3, b"abc!"), (524288, 0, b"!"), (524288, 3, b"abc")]:
            with self.assertRaisesRegex(ValueError, "incomplete"):
                check_captures(donor, bad, bad)

    def test_stable_mismatch_preserves_the_first_zero_based_offset(self):
        from research.tools.encoder_replay import check_captures

        capture = (524288, 3, b"axc!")
        result = check_captures(HEADER + b"abc", capture, capture)
        self.assertEqual(
            result["matches"],
            [{"status": "differ", "offset": 1, "donor": 98, "actual": 120}] * 2,
        )
