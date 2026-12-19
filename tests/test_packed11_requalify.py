"""No codec execution: reject lost, ambiguous or unsuccessful termination."""

import os
import tempfile
import unittest


class ExitEvidence(unittest.TestCase):
    def test_only_sized_private_mounts_are_writable(self):
        from pathlib import Path

        from research.tools.packed11_requalify import bounded_box

        cmd = bounded_box({"codec": Path("/inputs/program")})
        self.assertNotIn("--bind", cmd)
        self.assertIn("--die-with-parent", cmd)
        self.assertIn("--unshare-all", cmd)
        self.assertEqual(cmd.count("--tmpfs"), 2)
        for target, capacity in [("/w", 512 << 20), ("/tmp", 16 << 20)]:
            pos = cmd.index(target)
            self.assertEqual(cmd[pos-3:pos], ["--size", str(capacity), "--tmpfs"])
        self.assertEqual(cmd[-3:], ["--ro-bind", "/inputs/program", "/w/codec"])

    def test_counts_settled_span_and_terminator_are_separate(self):
        from research.tools.encoder_control import HEADER
        from research.tools.packed11_requalify import compare_replay

        old = bytes(5831)
        donor = HEADER + old[:-1] + b"x"
        counts = b"524288 5830\n"
        self.assertTrue(compare_replay(donor, old, old, counts)["pass"])
        for body, count, offset in [
            (old[:-1] + b"x", counts, 5830),
            (old[:-1], counts, 5830),
            (b"x" + old[1:], counts, 0),
            (old, b"524287 5830\n", None),
            (old, b"524288 5829\n", None),
        ]:
            result = compare_replay(donor, old, body, count)
            self.assertFalse(result["pass"])
            self.assertEqual(result["body_first_difference"], offset)
        self.assertFalse(compare_replay(HEADER + b"x" + old, old, old, counts)["pass"])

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
