"""Regression checks that do not need the retained binary or a user scope."""

import os
import tempfile
import unittest
from pathlib import Path


class Extraction(unittest.TestCase):
    def test_phase_specific_output_contracts(self):
        from research.tools.supervised_encode import outputs

        self.assertEqual(outputs("encode"), {"counts": 128, "body": 65536})
        self.assertEqual(outputs("trace"), dict(outputs("encode"), trace=1048576))
        self.assertEqual(outputs("build"), {"cmix": 1048576})
        both = {"counts": 256, "records": 200704 * 8 * 7}
        self.assertEqual(outputs("extend-decode"), dict(both, restored=200704))
        self.assertEqual(outputs("extend-encode"), dict(both, body=200704 * 3))
        with self.assertRaises(ValueError):
            outputs("other")

    def test_retain_only_regular_bounded_outputs(self):
        from research.tools.supervised_encode import copy_output

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "dest"
            dest.mkdir()
            (root / "body").write_bytes(b"123")
            (root / "link").symlink_to(root / "body")
            os.mkfifo(root / "fifo")
            fd = os.open(root, os.O_DIRECTORY)
            try:
                for name in ("link", "fifo", "body"):
                    with self.assertRaises((OSError, ValueError)):
                        copy_output(fd, name, dest, 2)
                self.assertFalse(list(dest.iterdir()))
                copy_output(fd, "body", dest, 3)
                self.assertEqual((dest / "body").read_bytes(), b"123")
            finally:
                os.close(fd)
