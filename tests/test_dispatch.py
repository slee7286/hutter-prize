import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from research.tools import dispatch as d


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Path(self.tmp.name)
        self.plan = self.store / "next.md"
        self.plan.write_text("Frozen plan")
        self.t = {
            "kind": "extract",
            "question": "Which build was tested?",
            "source": "release table, row 2",
            "excerpt": "July build: startup only.",
        }
        self.worker = Mock(
            return_value={
                "answer": "Only startup.",
                "usage": {
                    "input_tokens": 34,
                    "cached_input_tokens": 11,
                    "output_tokens": 4,
                },
            }
        )

    def go(self, t=None, live=True):
        return d.dispatch(
            self.t if t is None else t, live, self.store, self.worker, plan=self.plan
        )

    def test_no_spend_routes(self):
        self.assertEqual(
            self.go({"kind": "script", "question": "Hash archive?"})["route"], "script"
        )
        self.assertEqual(
            self.go(
                {
                    "kind": "decision",
                    "question": "Does a size match establish identity?",
                }
            )["route"],
            "premium-parent",
        )
        self.go(live=False)
        self.worker.assert_not_called()

    def test_one_turn_worker_uses_gateway_compatible_timeout(self):
        with (
            patch.object(d.subprocess, "run", side_effect=OSError) as run,
            self.assertRaises(OSError),
        ):
            d.worker(d.ROUTES["extract"][1], "excerpt")
        argv = run.call_args.args[0]
        self.assertNotIn("--run-budget", argv)
        self.assertEqual(run.call_args.kwargs["timeout"], 90)
        self.assertEqual(argv[argv.index("--max-turns") + 1], "1")
        self.assertEqual(argv[argv.index("-t") + 1], "todo")

    def test_cli_cannot_start_an_untriggered_scout(self):
        path = self.store / "ticket.json"
        path.write_text(json.dumps(dict(self.t, kind="scout")))
        with (patch("sys.argv", ["dispatch", str(path), "--run"]),
              patch.object(d, "dispatch", side_effect=AssertionError),
              patch("sys.stderr"), self.assertRaises(SystemExit)):
            d.main()

    def test_worker_using_a_tool_is_not_an_independent_answer(self):
        model = d.ROUTES["scout"][1]
        events = [{"type": "system", "subtype": "init", "model": model},
                  {"type": "tool_use", "name": "todo"},
                  {"type": "result", "exit_code": 0, "text": "Idea"}]
        result = subprocess.CompletedProcess([], 0, "\n".join(map(json.dumps, events)))
        with patch.object(d.subprocess, "run", return_value=result), self.assertRaises(ValueError):
            d.worker(model, "brief")

    def test_reuse_instead_of_second_dispatch(self):
        a = self.go()
        b = self.go()
        self.assertEqual(b["answer"], a["answer"])
        self.assertTrue(b["reused"])
        self.worker.assert_called_once()

    def test_fail_closed_on_worker_failure(self):
        self.worker.side_effect = ValueError("Unavailable")
        with self.assertRaises(ValueError):
            self.go()
        with self.assertRaises(ValueError):
            self.go()
        self.worker.assert_called_once()

    def test_no_unjustified_premium_worker(self):
        with self.assertRaises(ValueError):
            self.go(dict(self.t, kind="challenge"))
        self.worker.assert_not_called()

    def test_reserve_premium_separately(self):
        for i in range(3):
            self.plan.write_text(f"Plan {i}")
            self.go(dict(self.t, question=str(i)))
        self.plan.write_text("Fourth plan")
        with self.assertRaises(ValueError):
            self.go()
        premium = dict(
            self.t,
            kind="challenge",
            stakes="Committing days of compute to the wrong build",
        )
        self.assertEqual(self.go(premium)["route"], "premium-review")
        with self.assertRaises(ValueError):
            self.go(dict(premium, question="Another?"))

    def test_each_plan_has_its_own_smaller_allowance(self):
        first = self.go()
        self.assertEqual(first["plan_sha256"], d.plan_key(self.plan))
        with self.assertRaisesRegex(ValueError, "plan"):
            self.go(dict(self.t, question="Yet another reader?"))
        self.assertTrue(self.go()["reused"])
        self.plan.write_text("Next frozen plan")
        self.assertTrue(self.go()["reused"])
        later = self.go(dict(self.t, question="Which version?"))
        self.assertNotEqual(first["plan_sha256"], later["plan_sha256"])
        self.assertEqual(self.worker.call_count, 2)

    def test_failure_also_consumes_the_plan_allowance(self):
        self.worker.side_effect = ValueError("failed")
        with self.assertRaisesRegex(ValueError, "failed"):
            self.go()
        with self.assertRaisesRegex(ValueError, "plan"):
            self.go(dict(self.t, question="Different wording"))
        self.worker.assert_called_once()

    def test_context_bound(self):
        with self.assertRaises(ValueError):
            self.go(dict(self.t, excerpt="X" * 13000))
        self.worker.assert_not_called()

    def test_usage_unknown_not_zero(self):
        self.assertIsNone(d.usage({}))
        self.assertIsNone(d.usage({"tokens": {"input": 0, "output": 0}}))
        buckets = {"input": 14, "cache_read": 4, "output": 2}
        self.assertEqual(d.usage({"tokens": buckets}), buckets)
