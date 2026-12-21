"""Research should be discoverable from a checkout without local build data."""

import re
import unittest

from research.tools.dictionary_repair import receipt
from research.tools.handoff import decision_context
from research.tools.research_status import TARGET
from research.tools.weight_integration import ROOT

RESEARCH = ROOT / "research"
EXPERIMENTS = RESEARCH / "experiments"


class ResearchIndex(unittest.TestCase):
    def test_reachable_experiments_and_receipts(self):
        todo = [ROOT / "README.md"]
        seen = set()
        while todo:
            path = todo.pop()
            if path in seen:
                continue
            seen.add(path)
            if path.suffix != ".md":
                continue
            for href in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                if "://" in href or href.startswith("#"):
                    continue
                target = (path.parent / href.split("#")[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT), href)
                self.assertTrue(target.exists(), f"{path.name} -> {href}")
                todo.append(target)
        missing = [
            str(p.relative_to(ROOT))
            for p in EXPERIMENTS.rglob("*")
            if p.suffix in {".json", ".md", ".bin"} and p not in seen
        ]
        self.assertEqual(sorted(missing), [])

    def test_handoff_names_the_measured_pair_and_gap(self):
        handoff = (RESEARCH / "README.md").read_text()
        self.assertTrue(decision_context(handoff))
        release = receipt("packed11-release")["checks"]
        for value in (release["total"], release["total"] - TARGET, TARGET):
            self.assertIn(f"{value:,}", handoff)
