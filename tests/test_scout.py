"""Offline checks for a single independent suggestion at a stalled closeout."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from research.tools import dispatch, handoff, scout


def blocked(fact):
    return dict(verdict="blocked", evidence_level="mechanism", blocked_on=fact)


class Stall(unittest.TestCase):
    def test_one_opportunity_per_blocked_streak(self):
        prior = []
        fail = dict(verdict="fail", evidence_level="measured")
        for grade, reason in [
            (blocked("writer"), None), (fail, None), (fail, None),
            (blocked("writer"), "repeat-block"), (blocked("mapping"), None),
            (blocked("inputs"), None), (blocked("writer"), None),
            (dict(verdict="park"), None), (blocked("a"), None),
            (blocked("b"), None), (blocked("c"), "three-blocks"),
            (blocked("a"), None),
        ]:
            self.assertEqual(scout.trigger(prior, grade), reason)
            prior.append(f"study: {handoff.grade_label(grade)} — blocked [a] (none)")


class Advice(unittest.TestCase):
    def setUp(self):
        self.store = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.plan = self.store / "next.md"
        self.plan.write_text("Archived control")
        self.grade = dict(blocked("writer"), plan_sha256=dispatch.plan_key(self.plan))
        self.card = "- Control: Control\n- Award: Dated\n- Challenger: Pending"
        self.worker = self.enterContext(patch.object(dispatch, "worker"))
        self.idea = dict(hypothesis="Different context", test="Compare in bits", falsifier="No gain")
        self.worker.return_value = dict(answer=json.dumps(self.idea), usage=None)

    def advise(self, context="evidence", **kwargs):
        return scout.advise(context, "repeat-block", self.card, self.grade, self.store, self.plan, **kwargs)

    def test_recovery_can_only_reuse_the_identical_ticket(self):
        self.assertEqual(self.advise(cache_only=True)[0], "evidence")
        self.worker.assert_not_called()
        original = self.advise()
        self.assertEqual(self.advise(cache_only=True), original)
        self.assertEqual(self.advise(), original)
        self.worker.assert_called_once()

    def test_no_spend_when_plan_has_changed(self):
        self.plan.write_text("Replacement")
        with self.assertRaisesRegex(ValueError, "plan"):
            self.advise()
        self.worker.assert_not_called()

    def test_no_extra_budget_for_inspiration(self):
        ticket = dict(kind="extract", question="Which control?", source="report", excerpt="Control A")
        dispatch.dispatch(ticket, True, self.store, self.worker, plan=self.plan)
        self.assertEqual(self.advise()[0], "evidence")
        self.worker.assert_called_once()

    def test_timeout_leaves_evidence_unchanged_and_consumes_the_slot(self):
        self.worker.side_effect = subprocess.TimeoutExpired("worker", 90)
        for _ in range(2):
            context, report = self.advise()
            self.assertEqual(context, "evidence")
            self.assertEqual(report["status"], "unavailable")
        self.worker.assert_called_once()
        self.assertEqual(handoff.workers_for(self.store, self.grade["plan_sha256"])[0]["state"], "failed")

    def test_seed_selects_a_lens_not_arbitrary_facts(self):
        lenses = set()
        for i in range(len(scout.LENSES)):
            grade = dict(self.grade, plan_sha256=f"{i:064x}")
            lens, brief = scout.brief(self.card, grade)
            self.assertEqual(scout.brief(self.card, grade), (lens, brief))
            self.assertIn(scout.LENSES[lens], brief["question"])
            self.assertEqual(brief["excerpt"], self.card)
            lenses.add(lens)
        self.assertEqual(lenses, set(scout.LENSES))

    def test_full_packet_and_bad_answers_cannot_displace_evidence(self):
        full = "é" * 4700
        self.assertEqual(self.advise(full)[0], full)
        self.worker.assert_not_called()
        for bad in ("", self.idea["test"], "x\ny", "https://example.org", "é" * 81, 1):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                scout.suggestion(json.dumps(dict(self.idea, falsifier=bad)))
        self.worker.return_value = dict(answer="not JSON", usage=None)
        context, report = self.advise()
        self.assertEqual(context, "evidence")
        self.assertEqual(report["status"], "invalid")
