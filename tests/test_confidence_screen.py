"""No retained inputs or codecs: check the boundary before any cost calculation."""

import tempfile
import unittest
from pathlib import Path

from research.tools.confidence_screen import check_capture, reserve
from research.tools.encoder_control import HEADER
from research.tools.encoder_replay import diagnostic_stream


class TraceGate(unittest.TestCase):
    def test_only_one_attempt_per_frozen_trial(self):
        with tempfile.TemporaryDirectory() as work:
            trial = Path(work)
            (trial / "preflight.json").write_text('{"study":"a", "plan_sha256":"b"}')
            with self.assertRaises(ValueError):
                reserve(trial, "a:c")
            reserve(trial, "a:b")
            with self.assertRaises((ValueError, FileExistsError)):
                reserve(trial, "a:b")

    def test_refuse_a_wrong_body_stream_count_or_trace(self):
        old = bytes(5831)
        donor = HEADER + old[:-1] + b"x"
        complete = {"donor": donor, "old": old, "body": old, "counts": b"524288 5830\n",
                    "stream": diagnostic_stream(old), "trace": bytes(1048576)}
        self.assertTrue(check_capture(**complete)["pass"])
        for field, bad in [("body", old[:-1] + b"x"), ("donor", HEADER + b"x" + old),
                           ("stream", diagnostic_stream(old)[1:]), ("counts", b"524289 5830\n"),
                           ("trace", bytes(1048574)), ("trace", bytes(1048577))]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_capture(**{**complete, field: bad})
