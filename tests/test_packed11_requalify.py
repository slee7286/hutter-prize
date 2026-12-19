"""No codec execution: reject lost, ambiguous or unsuccessful termination."""

import os
import tempfile
import unittest


class ExitEvidence(unittest.TestCase):
    def test_tmpfs_budget_counts_pages_not_the_sparse_offset(self):
        from research.tools.packed11_requalify import allocated

        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryFile(dir=directory) as file,
        ):
            sample = allocated(file.fileno())
            self.assertGreater(sample["capacity"], 0)
            self.assertEqual(sample["capacity"], sample["used"] + sample["free"])
            fs = os.statvfs(directory)
            self.assertEqual(sample["capacity"], fs.f_blocks * fs.f_frsize)

    def test_both_wait_and_terminal_event_required(self):
        from research.tools.packed11_requalify import confirm_exit

        start = b'{"child-pid": 17, "net-namespace": 22}\n'
        good = start + b'{"exit-code": 0}\n'
        self.assertEqual(confirm_exit(good, 0), 17)
        for raw, wrapper in (
            (start, 0), (good, 1), (good, None), (b'', 0),
            (start + b'{"exit-code": 7}\n', 0),
            (start + b'{"exit-code": 137}\n', 137),
            (start + b'{"exit-code": false}\n', 0),
            (start + b'{"exit-code": 1}\n{"exit-code": 0}\n', 0),
            (b'{"exit-code": 0}\n', 0), (good + b'{', 0),
        ):
            with self.subTest(raw=raw, wrapper=wrapper), self.assertRaises(ValueError):
                confirm_exit(raw, wrapper)
