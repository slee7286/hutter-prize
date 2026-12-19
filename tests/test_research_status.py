import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from research.tools import packed11_release, weight_headroom
from research.tools import research_status as status
from research.tools.dictionary_repair import receipt
from research.tools.weight_integration import ROOT


class ResearchStatus(unittest.TestCase):
    def test_offline_status_is_not_a_score(self):
        result = subprocess.run(
            [sys.executable, "-m", "research.tools.research_status"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("100,298,070", result.stdout)
        self.assertIn("877,646", result.stdout)
        self.assertIn("154,720", result.stdout)
        self.assertIn("not a prize score", result.stdout)

    def test_inconsistent_receipts_block_the_report(self):
        def changed(name):
            data = receipt(name)
            if name == source:
                row = data
                for key in keys[:-1]:
                    row = row[key]
                row[keys[-1]] = value
            return data

        for source, field, value in [
            ("packed11-release", "checks.total", 1),
            ("packed11-release", "checks.archive9.bytes", 1),
            ("packed11-release", "checks.native_vs_hosted.status", "incomplete"),
            ("packed11-release", "checks.archive_native_prefix.sha256", "0" * 64),
            ("packed11-release", "checks.unchanged_corpus_payload.bytes", 123),
            ("packed11-release", "checks.exact_short_bytes", 0),
            ("packed11-release", "checks.restored_order.sha256", "0" * 64),
            ("packed11-release", "control_core_exact", False),
            ("packed11-release", "baseline", 0),
            ("packed11-release", "verdict", "reject"),
            ("packed11-release", "pair_saving", 2),
            ("packed11-asset", "candidate_dump.sha256", "0" * 64),
            ("packed11-asset", "exact", "false"),
            ("packed11-asset", "tensors", 433),
            ("native-gate-baseline", "verdict", "blocked"),
        ]:
            keys = field.split(".")
            with (
                self.subTest(field=field),
                patch.object(status, "receipt", changed),
                self.assertRaises(ValueError),
            ):
                status.report()

    def test_unrepaired_program_blocks_audit_screen_and_build(self):
        def changed(name):
            return baseline if name == "native-gate-baseline" else receipt(name)

        blocked = receipt("label-integration-result")
        inputs = MagicMock()
        inputs.__truediv__.side_effect = AssertionError("unexpected input path")
        inputs.read_bytes.side_effect = AssertionError("unexpected asset read")
        for program in ("cmix", "archive9"):
            baseline = receipt("native-gate-baseline")
            self.assertEqual(baseline[program]["bytes"], blocked[program]["bytes"])
            self.assertNotEqual(baseline[program]["sha256"], blocked[program]["sha256"])
            baseline[program] = blocked[program]
            with (
                self.subTest(program=program, check="audit"),
                patch.object(status, "receipt", changed),
                self.assertRaisesRegex(ValueError, program),
            ):
                status.audit()
            with (
                self.subTest(program=program, check="screen"),
                patch.object(status, "receipt", changed),
                patch.object(weight_headroom, "BUILD", inputs),
                self.assertRaisesRegex(ValueError, program),
            ):
                weight_headroom.screen()
            with (
                self.subTest(program=program, check="build"),
                patch.object(packed11_release, "receipt", changed),
                self.assertRaisesRegex(ValueError, program),
            ):
                packed11_release.run(inputs, inputs, inputs)

    def test_local_pair_is_not_optional_when_requested(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("cmix", "archive9"):
                (Path(tmp) / name).write_bytes(b"not a release")
            result = subprocess.run(
                [sys.executable, "-m", "research.tools.research_status", "--pair", tmp],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("cmix", result.stderr)
            self.assertEqual(result.stdout, "")
