"""Safety checks for the encoder-control diagnostic, with no codec execution."""

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from research.tools import encoder_control as control
from research.tools import study
from research.tools.weight_integration import W


class Preflight(unittest.TestCase):
    def test_preflight_cannot_succeed_on_receipts_alone(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(os.environ, HUTTER_PAIR=tmp),
            patch.object(study, "active", return_value="encoder-control:" + "a" * 64),
            self.assertRaisesRegex(ValueError, "missing .*cmix"),
        ):
            study.preflight()

    def test_never_select_a_release_by_mtime(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(control, "W", Path(tmp)),
        ):
            first = Path(tmp) / "packed11-release-one"
            first.mkdir()
            with patch.dict(os.environ, HUTTER_PAIR=""):
                self.assertEqual(control.release_dir(), first)
                (Path(tmp) / "packed11-release-two").mkdir()
                with self.assertRaisesRegex(ValueError, "HUTTER_PAIR"):
                    control.release_dir()

    @unittest.skipUnless(len(list(W.glob("packed11-release-*"))) == 1, "no unique pair")
    def test_retained_inputs_and_profile_drift(self):
        with patch.dict(os.environ, HUTTER_PAIR=""):
            pins = control.inputs()
        self.assertEqual(pins["bits"], 524288)
        self.assertEqual(pins["vocabulary"], 205)
        self.assertEqual(pins["predictive_length"], 586459020)
        with (
            patch.object(control, "PROFILE", "0" * 64),
            self.assertRaisesRegex(ValueError, "profile drift"),
        ):
            control.build_inputs(Path(pins["pair"]) / "src")

    def test_missing_isolation_blocks_before_reporting_ready(self):
        with (
            patch.object(study, "active", return_value="encoder-control:" + "a" * 64),
            patch.object(control, "inputs", return_value={}),
            patch.object(
                control.shutil,
                "disk_usage",
                return_value=SimpleNamespace(free=5_000_000_000),
            ),
            patch.dict(os.environ, PATH="/nonexistent"),
            self.assertRaisesRegex(FileNotFoundError, "systemd-run"),
        ):
            study.preflight()


class SettledBytes(unittest.TestCase):
    def test_grade_only_the_complete_pre_flush_span(self):
        donor = control.HEADER + b"abcXYZ"
        body = b"abc!"
        match = control.compare_settled(donor, body, bits=524288, settled=3)
        self.assertEqual(match, {"status": "match", "compared": 3})
        flipped = control.HEADER + b"accXYZ"
        diff = control.compare_settled(flipped, body, bits=524288, settled=3)
        self.assertEqual(diff["status"], "differ")
        self.assertEqual(diff["offset"], 1)
        self.assertEqual((diff["donor"], diff["actual"]), (ord("c"), ord("b")))
        for ref, data, bits, count in (
            (donor, body[:-1], 524288, 3),
            (donor, body + b"!", 524288, 3),
            (donor, body, 524287, 3),
            (donor, body, 524288, 2),
            (donor, b"!", 524288, 0),
            (donor, b"a!", 524288, True),
            (donor[1:], body, 524288, 3),
            (control.HEADER + b"ab", body, 524288, 3),
        ):
            with self.subTest(data=data, bits=bits, count=count):
                result = control.compare_settled(ref, data, bits=bits, settled=count)
                self.assertEqual(result["status"], "incomplete")
