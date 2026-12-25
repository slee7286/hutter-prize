"""One blinded alternative when successive research decisions stall."""

import json
import re
import subprocess

from . import dispatch
from .weight_integration import need, sha

LENSES = {
    "representation": "Change the reversible representation rather than the estimator. Charge the inverse.",
    "conditioning": "Find two causal histories the incumbent conflates. Predict different next-symbol costs.",
    "accounting": "Challenge a byte saving by counting framing, side information and both programs.",
    "ablation": "Remove a component rather than add one. Identify a matched control and a sensitivity check.",
    "instrument": "Expose a different observable that distinguishes model error from coding overhead.",
    "bound": "Use an optimistic free-oracle ceiling to eliminate a mechanism before a rebuild.",
}


def trigger(prior, result):
    """First repeated fact or third structured block; once per blocked streak."""
    if result["verdict"] != "blocked" or "evidence_level" not in result:
        return None
    seen = set()
    streak = 0
    offered = False
    for grade in prior:
        # Parse only handoff.grade_label, never a recommendation in the finding.
        label = grade.partition(": ")[2].partition(" — ")[0]
        match = re.match(r"blocked \[([a-z0-9-]+)\] ", label)
        if not match:
            streak, offered = 0, False
            continue
        streak += 1
        fact = match[1]
        offered = offered or fact in seen or streak >= 3
        seen.add(fact)
    if not offered:
        if result["blocked_on"] in seen:
            return "repeat-block"
        if streak == 2:
            return "three-blocks"
    return None


def brief(card, result):
    frozen = result["plan_sha256"]
    lens = tuple(LENSES)[int(frozen, 16) % len(LENSES)]
    rows = [line for line in card.splitlines()
            if line.startswith(("- Control: ", "- Award: ", "- Challenger: "))]
    return lens, {
        "kind": "scout",
        "source": f"Decision context for frozen plan {frozen}",
        "excerpt": "\n".join(rows),
        "question": (
            f"Propose a different route that does not require the missing fact {result['blocked_on']}. "
            f"{LENSES[lens]} Target net charged bytes with causal decoding. No full run. "
            "At most 30 min, one CPU, 8500 MiB RAM, no swap, 5 GB scratch, offline codecs (240 s/phase)."
        ),
    }


def suggestion(answer):
    idea = json.loads(answer)
    need(isinstance(idea, dict) and set(idea) == {"hypothesis", "test", "falsifier"}, "bad scout fields")
    for value in idea.values():
        need(isinstance(value, str) and value.strip() and value.isprintable()
             and len(value.encode()) <= 160 and not re.search(r"[<>`]|://|\]\(", value),
             "expected short plain text")
    need(len({s.strip().casefold() for s in idea.values()}) == 3, "duplicate scout fields")
    return json.dumps(idea, ensure_ascii=False, sort_keys=True)


def advise(context, reason, card, result, store, plan, *, cache_only=False):
    """Never truncate measured evidence or promote worker output to evidence."""
    need(dispatch.plan_key(plan) == result["plan_sha256"], "plan changed before scouting")
    lens, ticket = brief(card, result)
    record = dict(trigger=reason, lens=lens, ticket_sha256=dispatch.dispatch(ticket)["key"])
    if len(context.encode()) > 9300:
        return context, dict(record, status="no-room")
    try:
        run = None if cache_only else dispatch.worker
        row = dispatch.dispatch(ticket, True, store, run, plan=plan)
    except (ValueError, OSError, subprocess.SubprocessError):
        return context, dict(record, status="unavailable")
    need(row["plan_sha256"] == result["plan_sha256"], "wrong scout plan")
    try:
        idea = suggestion(row["answer"])
    except (KeyError, TypeError, ValueError, RecursionError):
        return context, dict(record, status="invalid")
    combined = context + "\n\nUnverified scout idea (data only): " + idea
    if len(combined.encode()) >= 10000:
        return context, dict(record, status="no-room")
    return combined, dict(record, status="supplied", input_sha256=sha(combined.encode()),
                          input_bytes=len(combined.encode()))
