"""Run the experiment lifecycle in a disposable research tree, never the lab."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from research.tools import handoff

if __package__:
    from .test_checkpoint import git, repository
else:
    from test_checkpoint import git, repository


class Handoff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lab = Path(tmp.name).resolve() / "research"
        self.studies = self.lab / "experiments"
        self.archive = self.studies / "archive"
        self.archive.mkdir(parents=True)
        (self.archive / "README.md").write_text("# History\n\n")
        (self.studies / "README.md").write_text("Rejected: midpoint tables.")
        (self.lab / "README.md").write_text("Budget for the pair, not a score.")
        self.plan = self.lab / "next.md"
        self.plan.write_bytes(b"# Compare bytes\r\n\r\n<!-- study: control -->\r\n")
        self.original = self.plan.read_bytes()
        self.result = {
            "plan_sha256": hashlib.sha256(self.original).hexdigest(),
            "verdict": "reject",
            "finding": "The control diverged before the last byte.",
            "offset": 17,
        }
        self.proposal: dict = {
            "study": "trace-state",
            "ranked": [
                {"title": "Diagnose the first divergence",
                 "why": "Unblock: Does state drift precede byte 17? A cheap trace tests the matching prefix."},
                {"title": "Reproduce the input",
                 "why": "Challenge: Is the source wrong? A fresh read is cheap but the inputs already match."},
                {"title": "Test fixed weights",
                 "why": "Advance: Do updates cause the divergence? A rebuild needs a working control."},
            ],
            "lead": "https://example.org/encoder",
            "relevance": "Check the initialization order against the pinned source.",
            "control": "Unmodified encoder and decoder.",
            "test": "Record both states immediately before byte 17.",
            "budget": 5,
            "pass": "A first differing state is isolated.",
            "fail": "Identical states exclude this boundary.",
            "stop": "Missing inputs or timeout block interpretation.",
        }
        self.search = Mock(
            return_value={
                "proposal": self.proposal,
                "queries": [
                    {"query": "encoder state drift", "urls": [self.proposal["lead"]]},
                    {"query": "decoder initialization", "urls": [self.proposal["lead"]]},
                ],
                "usage": None,
            }
        )
        self.receipt = self.studies / "control-result.json"

    def test_grade_searches_and_publishes_one_successor(self):
        handoff.complete(self.result, lab=self.lab, search=self.search)
        self.search.assert_called_once()
        context = self.search.call_args.args[0]
        self.assertIn(self.result["finding"], context)
        self.assertIn("Rejected: midpoint", context)
        self.assertIn("Compare bytes", context)
        self.assertEqual((self.archive / "control/next.md").read_bytes(), self.original)
        self.assertEqual(json.loads(self.receipt.read_text()), self.result)
        index = (self.archive / "README.md").read_text()
        for link in (
            "control/next.md",
            "control/decision.json",
            "../control-result.json",
        ):
            self.assertIn(f"]({link})", index)
        new = self.plan.read_text()
        self.assertIn("<!-- study: trace-state -->", new)
        self.assertIn("5 min total, one CPU, 8,500 MiB RAM", new)
        for field in ("control", "test", "pass", "fail", "stop", "lead"):
            self.assertIn(self.proposal[field], new)
        self.assertIn(self.result["finding"], new)
        for choice in self.proposal["ranked"]:
            self.assertIn(choice["why"], new)
        _, saved = handoff.read_archive(self.archive / "control")
        self.assertEqual(saved["routing_version"], 1)
        handoff.check(self.lab)

    def test_router_covers_eight_actions_and_any_role_can_win(self):
        from research.tools import next_search

        decision = self.search.return_value | {"routing_version": 1}
        choices = self.proposal["ranked"]
        for verb in ("Benchmark", "Bound", "Diagnose", "Instrument", "Review", "Derive", "Reproduce", "Test"):
            choices.append(choices.pop(0))
            choices[0]["title"] = verb + " a new issue " + verb
            with self.subTest(verb=verb):
                self.assertIn(verb.lower(), next_search.PROMPT.lower())
                self.assertEqual(handoff.validate_decision(decision), "trace-state")

    def test_legacy_rankings_are_readable_but_cannot_be_published_anew(self):
        for candidate in self.proposal["ranked"]:
            candidate["why"] = "Legacy rationale."
        self.assertEqual(handoff.validate_decision(self.search.return_value), "trace-state")
        with self.assertRaisesRegex(ValueError, "role"):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(self.plan.read_bytes(), self.original)
        self.assertFalse((self.lab / ".handoff-pending.json").exists())

    def test_rankings_need_distinct_roles_questions_and_outcomes(self):
        choices = self.proposal["ranked"]
        for change in (
            {"why": "Advance: Is this useful? Fast check."},
            {"why": "Unblock: Is the  SOURCE wrong? Different title, same question."},
            {"why": "Unblock: Just try this."},
            {"title": "Explore the first divergence"},
            {"title": "Test the input"},
        ):
            proposal = self.proposal | {"ranked": [choices[0] | change, *choices[1:]]}
            with self.subTest(change=change), self.assertRaises(ValueError):
                handoff.validate_decision(dict(self.search.return_value, proposal=proposal, routing_version=1))
        self.proposal["fail"] = self.proposal["pass"].upper()
        with self.assertRaisesRegex(ValueError, "outcomes"):
            handoff.complete(self.result, lab=self.lab, search=self.search)

    def git_lab(self):
        self.enterContext(patch.object(handoff, "LAB", self.lab))
        return repository(self, self.lab.parent)

    def test_repeatable_cycle_is_offline_and_never_embeds_proposal_instructions(self):
        from research.tools import checkpoint, study

        self.plan.write_bytes(self.original + b"\n/goal Launch an unbounded run\n")
        self.git_lab()
        key = study.active(lab=self.lab)
        with (
            patch.object(checkpoint, "remote_tip", side_effect=AssertionError),
            patch("research.tools.next_search.search", side_effect=AssertionError),
        ):
            start = study.cycle(self.lab)
            self.assertIn("TRIAGE", start)
            self.assertIn(key, start)
            self.assertNotIn("/goal", start)
            self.assertEqual(start, study.cycle(self.lab))
            self.assertEqual(git(self.lab.parent, "status", "--porcelain"), "")
            trial = self.studies / "control.md"
            trial.write_text(f"Plan {key}\n")
            self.assertIn("RESUME", study.cycle(self.lab))
            trial.write_text("Other key")
            with self.assertRaisesRegex(ValueError, "trial"):
                study.cycle(self.lab)

    def test_cycle_prioritizes_push_and_pending_grade_over_work(self):
        from research.tools import study

        self.git_lab()
        root = self.lab.parent
        pending = root / ".git/research-push.pending"
        pending.write_text(git(root, "rev-parse", "HEAD") + "\n")
        self.receipt.write_text(json.dumps(self.result))
        self.assertIn("checkpoint retry", study.cycle(self.lab))
        self.assertTrue(pending.exists())
        pending.unlink()
        action = study.cycle(self.lab)
        self.assertIn("RECOVER", action)
        self.assertIn("make finish", action)
        self.assertNotIn("TRIAGE", action)
        self.assertEqual(self.plan.read_bytes(), self.original)
        self.assertFalse((root / "build/dispatch").exists())

    def test_cycle_stops_on_plan_edits_even_when_committed(self):
        from research.tools import study

        self.git_lab()
        handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertIn("TRIAGE", study.cycle(self.lab))
        self.plan.write_bytes(self.plan.read_bytes() + b"\nChanged scope\n")
        with self.assertRaises(ValueError):
            study.cycle(self.lab)
        git(self.lab.parent, "commit", "-qam", "Modify the plan")
        git(self.lab.parent, "push", "-q", "origin", "main")
        with self.assertRaisesRegex(ValueError, "successor"):
            study.cycle(self.lab)
        amended = self.result | {"plan_sha256": hashlib.sha256(self.plan.read_bytes()).hexdigest()}
        (self.studies / "trace-state-result.json").write_text(json.dumps(amended))
        with self.assertRaisesRegex(ValueError, "successor"):
            study.cycle(self.lab)

    def test_pilot_counts_selected_plans_not_prompts_or_old_grades(self):
        from research.tools import study

        self.git_lab()
        self.assertNotIn("pilot", study.cycle(self.lab))
        for i in range(1, 7):
            prior = study.active(lab=self.lab)
            self.proposal["study"] = f"trial-{i}"
            grade = dict(self.result, plan_sha256=prior.split(":")[1], evidence_level="none",
                         verdict="park", finding="Not run: source displaced by a new control.")
            handoff.complete(grade, lab=self.lab, search=self.search)
            self.assertIn("park", study.verify(prior, lab=self.lab))
            action = study.cycle(self.lab)
            self.assertIn(f"pilot {i}/6", action)
            self.assertEqual(action, study.cycle(self.lab))
            self.assertEqual(self.search.call_count, i)
        self.assertIn("compare", action)

    def test_preregistration_code_and_closeout_are_separate_checked_pushes(self):
        from research.tools import checkpoint, study

        remote = self.git_lab()
        token = study.active(lab=self.lab)
        trial = self.studies / "control.md"
        trial.write_text(f"Freeze {token}\n")
        ledger = self.studies / "README.md"
        ledger.write_text("[Control](control.md)\n")
        checkpoint.register(token, lab=self.lab)
        first = git(remote, "rev-parse", "main")
        self.assertIn(token, git(remote, "show", "main:research/experiments/control.md"))
        tool = self.lab / "probe.py"
        tool.write_text("# probe\n")
        with self.assertRaisesRegex(ValueError, "authorized"):
            checkpoint.save("control:" + "0" * 64, "Wrong plan", ["research/probe.py"], lab=self.lab)
        checkpoint.save(token, "Test input equality", ["research/probe.py"], lab=self.lab)
        second = git(remote, "rev-parse", "main")
        self.assertEqual(git(remote, "rev-parse", "main^"), first)
        self.assertEqual(git(remote, "diff", "--name-only", first, second), "research/probe.py")
        (self.lab / "other.md").write_text("not part of the study")
        trial.write_text(trial.read_text() + "Reject at byte 17.\n")
        (self.lab / "README.md").write_text("Rejected the control.\n" + self.decision_context())
        self.result["evidence_level"] = "measured"
        ledger.write_text("[Control](control.md): rejected.\n")
        self.assertEqual(handoff.complete(self.result, lab=self.lab, search=self.search), "trace-state")
        self.assertEqual(git(remote, "rev-parse", "main^"), second)
        self.assertEqual(git(remote, "rev-parse", "main"), git(self.lab.parent, "rev-parse", "HEAD"))
        self.assertEqual(set(git(remote, "diff", "--name-only", second, "main").splitlines()), {
            "research/next.md", "research/README.md", "research/experiments/README.md",
            "research/experiments/control.md", "research/experiments/control-result.json",
            "research/experiments/archive/README.md", "research/experiments/archive/control/next.md",
            "research/experiments/archive/control/decision.json",
        })
        self.assertIn("trace-state", git(remote, "show", "main:research/next.md"))
        self.assertIn("reject", git(remote, "log", "-1", "--format=%s"))
        self.search.assert_called_once()

    def test_hand_grade_git_failure_does_not_require_repeating_search(self):
        from research.tools import checkpoint, study

        remote = self.git_lab()
        token = study.active(lab=self.lab)
        base = git(remote, "rev-parse", "main")
        self.receipt.write_text(json.dumps(self.result))
        with (
            patch.object(checkpoint, "check_candidate", side_effect=ValueError("failed check")),
            self.assertRaisesRegex(ValueError, "checkpoint close"),
        ):
            handoff.complete(lab=self.lab, search=self.search)
        self.assertEqual(git(remote, "rev-parse", "main"), base)
        self.assertIn("reject", study.verify(token, lab=self.lab))
        recovery = study.cycle(self.lab)
        self.assertIn("checkpoint close " + token, recovery)
        self.assertNotIn("make finish", recovery)
        checkpoint.close(token, lab=self.lab)
        checkpoint.close(token, lab=self.lab)
        self.assertEqual(git(remote, "rev-parse", "main^"), base)
        self.search.assert_called_once()

    def test_uncommitted_lab_baseline_cannot_be_swept_into_an_experiment(self):
        from research.tools import checkpoint, study

        token = study.active(lab=self.lab)
        self.plan.unlink()
        remote = self.git_lab()
        self.plan.write_bytes(self.original)
        with self.assertRaisesRegex(ValueError, "baseline"):
            checkpoint.save(token, "Review control", ["research/README.md"], lab=self.lab)
        self.assertEqual(git(remote, "rev-list", "--count", "main"), "1")

    def test_only_an_explicit_grade_for_this_plan_can_advance(self):
        for changes in [
            {"verdict": "running"},
            {"verdict": "interrupted"},
            {"plan_sha256": "0" * 64},
            {"finding": ""},
        ]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                handoff.complete(
                    self.result | changes, lab=self.lab, search=self.search
                )
            self.assertFalse(self.receipt.exists())
            self.assertEqual(self.original, self.plan.read_bytes())
        self.search.assert_not_called()

    def test_pending_result_blocks_offline_check_and_retries_without_regrading(self):
        (self.studies / "unrelated-result.json").write_text("{}")
        self.assertEqual(handoff.check(self.lab), "control")
        with self.assertRaisesRegex(ValueError, "result"):
            handoff.complete(lab=self.lab, search=self.search)
        self.search.assert_not_called()
        self.receipt.write_text(json.dumps(self.result))
        before = self.receipt.read_bytes()
        with self.assertRaisesRegex(ValueError, "make finish"):
            handoff.check(self.lab)
        with self.assertRaisesRegex(ValueError, "different"):
            handoff.complete(
                dict(self.result, verdict="pass"), lab=self.lab, search=self.search
            )
        self.search.side_effect = ValueError("no search")
        with self.assertRaisesRegex(ValueError, "no search"):
            handoff.complete(lab=self.lab, search=self.search)
        self.assertEqual(self.receipt.read_bytes(), before)
        self.assertEqual(self.original, self.plan.read_bytes())
        self.assertFalse((self.archive / "control").exists())
        self.search.side_effect = None
        handoff.complete(lab=self.lab, search=self.search)
        with self.assertRaises(ValueError):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(self.search.call_count, 2)
        self.assertEqual(handoff.check(self.lab), "trace-state")

    def test_unsafe_or_missing_study_is_not_a_filename(self):
        for slug in ("../outside", "A", "", "a -->\n<!-- study: b"):
            self.plan.write_text(f"<!-- study: {slug} -->\n")
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                handoff.check(self.lab)

    def test_no_plan_without_a_real_search_and_a_bounded_new_choice(self):
        (self.studies / "old-result.json").write_text("{}")
        for change in (
            {"study": "control"},
            {"study": "old"},
            {"study": "../outside"},
            {"lead": "https://example.org/invented"},
            {"ranked": self.proposal["ranked"][:2]},
            {"ranked": self.proposal["ranked"][:1] * 3},
            {"budget": ""},
            {"budget": 31},
            {"budget": True},
            {"stop": "missing\n<!-- study: injected -->"},
        ):
            self.search.return_value["proposal"] = self.proposal | change
            with (
                self.subTest(change=change),
                patch.object(handoff, "reserve_planner", return_value=1),
                self.assertRaises(ValueError),
            ):
                handoff.complete(self.result, lab=self.lab, search=self.search)
            self.search.assert_called_once()
            self.search.reset_mock()
            self.assertEqual(self.original, self.plan.read_bytes())
            self.assertFalse((self.archive / "control").exists())

    def test_worker_requires_observed_hits_not_just_a_model_claim(self):
        from research.tools import next_search

        search = {"type": "tool_use", "name": "web_search", "tool_call_id": "q"}
        search["input"] = {"query": "encoder state drift", "limit": 2}
        body = {"success": True, "data": {"web": [{"url": self.proposal["lead"]}]}}
        response = dict(search, type="tool_result", output=json.dumps(body))
        start = {"type": "system", "subtype": "init", "model": next_search.MODEL}
        end = {"type": "result", "exit_code": 0, "text": json.dumps(self.proposal)}
        second = dict(search, tool_call_id="r", input={"query": "decoder initialization", "limit": 2})
        reply = dict(response, tool_call_id="r")
        parsed = next_search.parse([start, search, second, response, reply, end])
        self.assertEqual(parsed["queries"], self.search.return_value["queries"])
        self.assertEqual(parsed["proposal"], self.proposal)
        for events in (
            [start, end],
            [start, search, response, end],
            [start, search, response, dict(search, tool_call_id="r"), reply, end],
            [start, search, response, dict(second, input={"query": "decoder", "limit": 3}), reply, end],
            [start, search, response, second, reply, search, response, end],
            [start, search, dict(response, is_error=True), end],
            [start, search, dict(response, tool_call_id="wrong"), end],
            [start, search, dict(response, output="{}"), end],
            [start, search, response, dict(end, exit_code=1)],
        ):
            with self.subTest(events=events), self.assertRaises(ValueError):
                next_search.parse(events)

    def test_default_grader_uses_search_and_the_prior_decisions(self):
        with patch("research.tools.next_search.search", self.search):
            handoff.complete(self.result, lab=self.lab)
            first = self.plan.read_bytes()
            self.search.return_value["proposal"] = self.proposal | {
                "study": "check-order"
            }
            handoff.complete(
                dict(
                    self.result,
                    verdict="blocked",
                    plan_sha256=hashlib.sha256(first).hexdigest(),
                ),
                lab=self.lab,
            )
        self.assertEqual(self.search.call_count, 2)
        self.assertIn("control: reject", self.search.call_args.args[0])
        self.assertEqual((self.archive / "trace-state/next.md").read_bytes(), first)
        self.assertEqual((self.archive / "control/next.md").read_bytes(), self.original)
        self.assertEqual(handoff.check(self.lab), "check-order")

    def interrupt_archive_rename(self):
        with (
            patch.object(Path, "rename", side_effect=OSError("archive interrupted")),
            self.assertRaisesRegex(OSError, "archive interrupted"),
        ):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertFalse((self.archive / "control").exists())
        self.assertEqual(self.plan.read_bytes(), self.original)

    def test_archive_rename_retry_reuses_search_and_cleans_up(self):
        initial = set(self.lab.iterdir())
        self.interrupt_archive_rename()
        handoff.complete(lab=self.lab, search=self.search)
        self.search.assert_called_once()
        self.assertEqual(set(self.lab.iterdir()), initial)
        self.assertEqual(handoff.check(self.lab), "trace-state")

    def test_archive_rename_retry_rejects_changed_inputs(self):
        self.interrupt_archive_rename()
        for path in (self.receipt, self.lab / "README.md", self.plan):
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            with self.subTest(path=path), self.assertRaises(ValueError):
                handoff.complete(lab=self.lab, search=self.search)
            path.write_bytes(original)
        self.search.assert_called_once()
        self.assertFalse((self.archive / "control").exists())

    def test_partial_publish_resumes_once_without_another_search(self):
        replace = Path.replace

        def interrupted(path, target):
            if target == self.plan:
                raise OSError("interrupted")
            return replace(path, target)

        with patch.object(Path, "replace", interrupted), self.assertRaises(OSError):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(self.plan.read_bytes(), self.original)
        handoff.complete(lab=self.lab, search=self.search)
        self.search.assert_called_once()
        index = (self.archive / "README.md").read_text()
        self.assertEqual(index.count("(control/next.md)"), 1)
        self.assertEqual(handoff.check(self.lab), "trace-state")

    def test_archive_drift_or_detached_result_invalidates_the_chain(self):
        handoff.complete(self.result, lab=self.lab, search=self.search)
        for path in (
            self.archive / "control/next.md",
            self.archive / "README.md",
            self.receipt,
        ):
            original = path.read_bytes()
            path.write_bytes(original.replace(b"control", b"skipped") + b" ")
            with self.subTest(path=path), self.assertRaises(ValueError):
                handoff.check(self.lab)
            path.write_bytes(original)
        self.plan.write_bytes(b"<!-- study: skipped -->\n")
        with self.assertRaises(ValueError):
            handoff.check(self.lab)

    def test_concurrent_edits_during_search_are_not_clobbered(self):
        def edit(_):
            self.plan.write_text("Replacement by another editor.")
            return self.search.return_value

        with self.assertRaises(ValueError):
            handoff.complete(self.result, lab=self.lab, search=edit)
        self.assertEqual(self.plan.read_text(), "Replacement by another editor.")
        self.assertFalse((self.archive / "control").exists())

    def edit_after_index_replace(self, path):
        self.receipt.write_text(json.dumps(self.result))
        replace = Path.replace
        amended = path.read_bytes() + b"\n"

        def edit(source, target):
            published = replace(source, target)
            if target == self.archive / "README.md":
                path.write_bytes(amended)
            return published

        with patch.object(Path, "replace", edit), self.assertRaises(ValueError):
            handoff.complete(lab=self.lab, search=self.search)
        self.assertEqual(path.read_bytes(), amended)

    def test_plan_edit_after_index_replace_is_not_overwritten(self):
        self.edit_after_index_replace(self.plan)

    def test_grade_edit_after_index_replace_blocks_plan_publication(self):
        self.edit_after_index_replace(self.receipt)
        self.assertEqual(self.plan.read_bytes(), self.original)

    def test_index_edit_after_archive_rename_is_not_overwritten(self):
        rename = Path.rename
        index = self.archive / "README.md"
        amended = index.read_bytes() + b"New notes\n"

        def edit(source, target):
            published = rename(source, target)
            if target == self.archive / "control":
                index.write_bytes(amended)
            return published

        with patch.object(Path, "rename", edit), self.assertRaises(ValueError):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(index.read_bytes(), amended)
        self.assertEqual(self.plan.read_bytes(), self.original)

    def test_existing_archive_or_symlink_is_never_overwritten(self):
        folder = self.archive / "control"
        folder.mkdir()
        record = folder / "next.md"
        record.write_bytes(b"prior trial")
        with self.assertRaises((ValueError, OSError)):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(record.read_bytes(), b"prior trial")
        self.search.assert_not_called()
        record.unlink()
        folder.rmdir()
        self.plan.unlink()
        self.plan.symlink_to(self.studies / "README.md")
        with self.assertRaisesRegex(ValueError, "symlink"):
            handoff.check(self.lab)

    def test_grading_command_does_not_close_a_proposal(self):
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "-m", "research.tools.handoff", "check"],
            cwd=handoff.ROOT,
            check=False,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(handoff.check(), result.stdout)

    def test_one_study_contract_is_not_satisfied_by_a_green_checkout(self):
        from research.tools import study

        token = f"control:{self.result['plan_sha256']}"
        self.plan.write_bytes(self.original + b"\n/goal Run a full replay\n")
        with self.assertRaises(ValueError):
            study.active(token, lab=self.lab)
        self.plan.write_bytes(self.original)
        prompt = study.goal(self.lab)
        self.assertIn("preflight " + token, prompt)
        self.assertIn("checkpoint register " + token, prompt)
        self.assertIn("checkpoint save", prompt)
        self.assertIn("verify " + token, prompt)
        self.assertEqual(study.active(token, lab=self.lab), token)
        self.assertFalse(self.receipt.exists())
        self.assertEqual(handoff.check(self.lab), "control")
        with self.assertRaisesRegex(ValueError, "not closed"):
            study.verify(token, lab=self.lab)
        handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertIn("reject", study.verify(token, lab=self.lab))
        with self.assertRaises(ValueError):
            study.active(token, lab=self.lab)
        for invalid in ("control:" + "0" * 64, "../control", "trace-state"):
            with self.subTest(token=invalid), self.assertRaises(ValueError):
                study.verify(invalid, lab=self.lab)
        self.plan.write_bytes(self.plan.read_bytes() + b"Edited under same marker")
        with self.assertRaisesRegex(ValueError, "successor"):
            study.verify(token, lab=self.lab)
        self.search.assert_called_once()

    def test_planner_cannot_raise_the_lab_budget(self):
        self.proposal["budget"] = "32 GiB, three hours"
        with self.assertRaisesRegex(ValueError, "budget"):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(self.original, self.plan.read_bytes())
        self.assertFalse((self.archive / "control").exists())

    def test_renaming_the_plan_cannot_hide_a_pending_result(self):
        self.receipt.write_text(json.dumps(self.result))
        self.plan.write_bytes(self.original.replace(b"control", b"silent-skip"))
        with self.assertRaisesRegex(ValueError, "unarchived"):
            handoff.check(self.lab)

    def test_early_crash_reuses_the_saved_decision(self):
        index = self.archive / "README.md"
        original = index.read_bytes()
        with (
            patch.object(Path, "replace", side_effect=OSError),
            self.assertRaises(OSError),
        ):
            handoff.complete(self.result, lab=self.lab, search=self.search)
        self.assertEqual(index.read_bytes(), original)
        self.assertEqual(self.plan.read_bytes(), self.original)
        handoff.complete(lab=self.lab, search=self.search)
        self.search.assert_called_once()
        self.assertEqual(handoff.check(self.lab), "trace-state")

    def test_planner_input_stays_bounded_as_history_grows(self):
        (self.lab / "README.md").write_text(
            "Measured budget.\n" + "Long notes. " * 3000
        )
        for i in range(6):
            self.proposal["study"] = f"decision-{i}"
            grade = dict(
                self.result,
                plan_sha256=hashlib.sha256(self.plan.read_bytes()).hexdigest(),
                finding=f"Result {i}. " + "Exact input. " * 90,
            )
            handoff.complete(grade, lab=self.lab, search=self.search)
            packet = self.search.call_args.args[0]
            self.assertLessEqual(len(packet.encode()), 10000)
            self.assertIn(grade["finding"], packet)
            self.assertIn("Rejected: midpoint", packet)
        self.assertNotIn("Result 0.", packet)
        self.assertIn("Result 4.", packet)
        self.assertEqual(len(list(self.archive.glob("*/next.md"))), 6)

    def decision_context(self):
        return """## Decision context

- Control: Donor only
- Award: Old threshold
- Challenger: Pending, not awarded
- Lead: [Test the smaller container](https://example.org/path)
- Blocker: Need emitted lengths
- Counterevidence: Prior reset mismatch
"""

    def test_stalled_closeout_sends_one_blinded_rival_to_the_real_ranking_path(self):
        from research.tools import dispatch, next_search, study

        (self.lab / "README.md").write_text(self.decision_context())
        self.git_lab()
        search = self.enterContext(patch.object(next_search, "search", self.search))
        idea = {"hypothesis": "Length flags dominate small streams.",
                "test": "Count mandatory flags per block in bytes.",
                "falsifier": "No per-block flags exist."}
        worker = self.enterContext(patch.object(dispatch, "worker", return_value={
            "answer": json.dumps(idea), "usage": {"input": 17},
            "runtime_model": dispatch.ROUTES["extract"][1],
        }))
        for i in range(2):
            key = study.active(lab=self.lab)
            grade = dict(self.result, plan_sha256=key.split(":")[1], evidence_level="none",
                         verdict="blocked", blocked_on="exact-lengths", reopen="Obtain emitted lengths.")
            self.proposal["study"] = f"option-{i}"
            handoff.complete(grade, lab=self.lab)
            if i == 0:
                worker.assert_not_called()
        worker.assert_called_once()
        model, prompt = worker.call_args.args
        self.assertEqual(model, dispatch.ROUTES["extract"][1])
        for included in ("Donor only", "Old threshold", "Pending, not awarded", "exact-lengths"):
            self.assertIn(included, prompt)
        for omitted in (grade["finding"], grade["reopen"], "Test the smaller container",
                        "Prior reset mismatch", self.proposal["test"], "midpoint tables"):
            self.assertNotIn(omitted, prompt)
        self.assertEqual(search.call_count, 2)
        context = search.call_args.args[0]
        for included in (*idea.values(), grade["finding"], "REPEAT BLOCK", "Prior reset mismatch"):
            self.assertIn(included, context)
        self.assertLess(len(context.encode()), 10000)
        _, saved = handoff.read_archive(self.archive / "option-0")
        self.assertEqual(saved["workers"][0]["usage"], {"input": 17})
        self.assertEqual(saved["scout"]["trigger"], "repeat-block")
        self.assertEqual(saved["scout"]["status"], "supplied")
        self.assertEqual(saved["scout"]["input_sha256"], handoff.sha(context.encode()))
        self.assertNotIn(idea["hypothesis"], json.dumps(saved))
        self.assertIn("option-1", study.verify(key, lab=self.lab))
        self.assertIn("Scout", study.cycle(self.lab))
        self.assertNotIn(idea["hypothesis"], study.cycle(self.lab))
        worker.assert_called_once()
        self.assertEqual(search.call_count, 2)

    def test_third_supplied_idea_prompts_review_even_after_routing_pilot(self):
        from research.tools import study

        names = [f"study-{i}" for i in range(9)]

        def read(path):
            decision: dict = dict(self.search.return_value, routing_version=1)
            if path.name in ("study-0", "study-3", "study-8"):
                decision["scout"] = {"status": "supplied"}
            elif path.name == "study-5":
                decision["scout"] = {"status": "unavailable"}
            return self.result, decision

        with patch.object(handoff, "read_archive", side_effect=read):
            note = study.routing_note(self.archive, names, handoff.render(self.result, self.proposal))
        self.assertIn("review the first three", note)
        self.assertNotIn("Routing pilot", note)

    def test_recovering_a_prior_day_does_not_start_a_new_scout(self):
        from research.tools import dispatch, next_search, study

        (self.lab / "README.md").write_text(self.decision_context())
        self.git_lab()
        self.enterContext(patch.object(next_search, "search", self.search))
        worker = self.enterContext(patch.object(dispatch, "worker", side_effect=AssertionError))
        grade = dict(self.result, evidence_level="none", verdict="blocked",
                     blocked_on="missing-control", reopen="Obtain control.")
        handoff.complete(grade, lab=self.lab)
        frozen = study.active(lab=self.lab).split(":")[1]
        prior = self.lab.parent / "build/dispatch/planning" / frozen
        prior.mkdir(parents=True)
        (prior / "2000-01-01-1").write_text("prior planner attempt")
        self.proposal["study"] = "recovered"
        handoff.complete(dict(grade, plan_sha256=frozen), lab=self.lab)
        worker.assert_not_called()
        self.assertNotIn("Scout", study.cycle(self.lab))
        self.assertIn("REPEAT BLOCK", self.search.call_args.args[0])

    def test_decision_context_survives_long_notes_and_repeat_blocks(self):
        snapshot = "Old news. " * 800 + "\n" + self.decision_context() + "\n## Noise\n" + "x" * 8000
        (self.lab / "README.md").write_text(snapshot)
        for i in range(5):
            self.proposal["study"] = f"new-{i}"
            grade = dict(self.result, plan_sha256=hashlib.sha256(self.plan.read_bytes()).hexdigest(),
                         finding=f"Observation {i}. " + "é" * 1990, evidence_level="comparative")
            if i in (0, 4):
                grade.update(verdict="blocked", blocked_on="exact-lengths", reopen="Obtain the coder output.")
            handoff.complete(grade, lab=self.lab, search=self.search)
            packet = self.search.call_args.args[0]
            self.assertLess(len(packet.encode()), 10000)
            self.assertIn(grade["finding"], packet)
            self.assertIn("Test the smaller container", packet)
            self.assertIn("Pending, not awarded", packet)
            self.assertIn("Prior reset mismatch", packet)
            self.assertNotIn("example.org/path", packet)
            self.assertEqual("REPEAT BLOCK" in packet, i == 4)
            if i:
                self.assertIn(self.proposal["test"], packet)
        self.assertIn("exact-lengths", packet)
        self.assertIn("Obtain the coder output.", packet)
        self.assertIn("comparative", packet)
        self.assertNotIn("Observation 0.", packet)

    def test_router_checks_evidence_and_missing_fact_before_spending(self):
        (self.lab / "README.md").write_text(self.decision_context())
        for extra in ({}, {"evidence_level": "probably"},
                      {"evidence_level": "none", "verdict": "blocked"},
                      {"evidence_level": "none", "verdict": "blocked", "blocked_on": "trace"},
                      {"evidence_level": "none", "blocked_on": "bad key", "reopen": "trace"}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                handoff.complete(self.result | extra, lab=self.lab, search=self.search)
        self.search.assert_not_called()
        self.assertFalse(self.receipt.exists())

    def test_dropping_a_context_slot_is_detected_offline(self):
        (self.lab / "README.md").write_text(self.decision_context().replace("- Lead:", "- Notes:"))
        with self.assertRaisesRegex(ValueError, "Lead"):
            handoff.check(self.lab)

    def test_planner_cannot_delegate_or_make_unlimited_attempts(self):
        with patch.object(handoff.subprocess, "run", side_effect=OSError) as run:
            for _ in range(2):
                with self.assertRaises(OSError):
                    handoff.complete(self.result, lab=self.lab)
            argv = run.call_args.args[0]
            self.assertEqual(argv[argv.index("-t") + 1], "search")
            self.assertEqual(argv[argv.index("--max-turns") + 1], "3")
            with self.assertRaisesRegex(ValueError, "attempt cap"):
                handoff.complete(self.result, lab=self.lab)
            self.assertEqual(run.call_count, 2)
            self.assertEqual(self.plan.read_bytes(), self.original)

    def test_decision_records_only_new_workers_for_the_active_plan(self):
        from research.tools import dispatch

        ticket = {
            "kind": "extract",
            "question": "Which result?",
            "source": "note",
            "excerpt": "Only startup.",
        }
        store = self.lab.parent / "build/dispatch"
        worker = Mock(return_value={"answer": "Only startup.", "usage": {"input": 9}})
        for _ in range(2):
            dispatch.dispatch(ticket, True, store, worker, plan=self.plan)
        worker.assert_called_once()
        handoff.complete(self.result, lab=self.lab, search=self.search)
        saved = json.loads((self.archive / "control/decision.json").read_bytes())
        self.assertEqual(len(saved["workers"]), 1)
        self.assertEqual(saved["workers"][0]["usage"], {"input": 9})
        self.assertEqual(saved["workers"][0]["route"], "economy")
        self.assertNotIn("answer", saved["workers"][0])
        self.assertEqual(saved["planner_attempts"], 1)
