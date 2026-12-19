"""Regression checks that do not need the retained binary or a user scope."""

import os
import tempfile
import unittest
from pathlib import Path


class Extraction(unittest.TestCase):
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
