"""Read-only entry and exit checks for one proposal, never a study runner."""

import argparse
import json
import re
import subprocess

from . import handoff
from .weight_integration import need, sha


def active(expected=None, *, lab=handoff.LAB):
    path = handoff.local(lab / "next.md")
    plan = path.read_bytes()
    name = handoff.check(lab)
    need(
        not (lab / ".handoff-pending.json").exists(),
        "pending decision; reconcile first",
    )
    need(path.read_bytes() == plan, "plan changed during check")
    token = f"{name}:{sha(plan)}"
    need(expected is None or expected == token, "not the authorized plan; stop")
    return token


def preflight(expected=None, *, lab=handoff.LAB):
    token = active(expected, lab=lab)
    name, digest = token.split(":")
    report = {"study": name, "plan_sha256": digest}
    if name == "encoder-control":
        from . import encoder_control

        report["inputs"] = encoder_control.inputs()
        report["probe"] = encoder_control.isolation()
    active(token, lab=lab)
    return report


def routing_note(archive, predecessors, plan):
    """Bind the proposal to its issuing decision, not a mutable count of prompts."""
    if not predecessors:
        return ""
    result, decision = handoff.read_archive(archive / predecessors[-1])
    need(plan == handoff.render(result, decision["proposal"]), "not the exact successor; stop")
    if decision.get("routing_version") != 1:
        return ""
    number, supplied = 1, 0
    for name in predecessors[:-1]:
        _, earlier = handoff.read_archive(archive / name)
        number += earlier.get("routing_version") == 1
        supplied += earlier.get("scout", {}).get("status") == "supplied"
    note = ""
    if decision.get("scout", {}).get("status") == "supplied":
        note = "\nScout suggestion supplied: record novelty, effect on selection, decision resolved and cost."
        if supplied == 2:
            note += " At close, review the first three suggestions under research/delegation.md."
    if number > 6:
        return note
    task = "compare with the preceding six at close" if number == 6 else "record decision and cost"
    return f"\nRouting pilot {number}/6: {task}." + note


def cycle(lab=handoff.LAB):
    """Inspect local state only. Recovery takes precedence over new authorization."""
    from . import checkpoint

    root = lab.parent
    studies = lab / "experiments"
    archive = studies / "archive"
    with checkpoint.locked(root) as pending:
        head = checkpoint.git(root, "rev-parse", "HEAD")
        if pending.exists():
            need(handoff.local(pending).read_text().strip() == head, "pending push is not HEAD")
            return "RECOVER push only: review HEAD, then python3 -m research.tools.checkpoint retry. Verify and stop."
        need(checkpoint.git(root, "rev-parse", "origin/main") == head,
             "local origin/main differs from HEAD; check the remote and reconcile first")
        plan = handoff.local(lab / "next.md").read_bytes()
        name = handoff.study(plan)
        token = f"{name}:{sha(plan)}"
        names = handoff.indexed_names(handoff.local(archive / "README.md").read_text())
        if not checkpoint.head_matches(root, checkpoint.PLAN, plan):
            need(names, "uncommitted plan edit; stop")
            previous = handoff.local(archive / names[-1] / "next.md").read_bytes()
            need(checkpoint.head_matches(root, checkpoint.PLAN, previous), "unexpected plan edit; stop")
            old = f"{names[-1]}:{sha(previous)}"
            verify(old, lab=lab)
            return (f"RECOVER rollover only: review, then python3 -m research.tools.checkpoint close {old}. "
                    "No search or measurements. Verify and stop.")
        # An interrupted rollover may already have indexed this plan's own grade.
        predecessors = names[:-1] if names and names[-1] == name else names
        note = routing_note(archive, predecessors, plan)
        receipt = handoff.local(studies / f"{name}-result.json")
        if receipt.exists():
            handoff.history(lab, name, resuming=True)
            card = handoff.decision_context(handoff.local(lab / "README.md").read_text())
            handoff.validate_result(json.loads(receipt.read_bytes()), plan, require_level=bool(card))
            return (f"RECOVER grade only: {token}\nReview evidence, saved decision and attempt cap. "
                    "Use make finish once if eligible. Never remeasure. Verify and stop.")
        active(token, lab=lab)
        trial = handoff.local(studies / f"{name}.md")
        if trial.exists():
            need(token in trial.read_text(), "existing trial has a different or missing key")
            action = "RESUME: inspect registration, receipts, job state and remaining budget. No restart or redesign."
        else:
            need(not checkpoint.git(root, "ls-files", "--", str(trial.relative_to(root))),
                 "tracked trial missing; reconcile first")
            action = ("TRIAGE: compare Advance, Unblock and Challenge. Use the most decisive feasible mode. "
                      "Honor this plan or document why to park it unrun; never substitute a different trial.")
        return (f"{action}{note}\nKEY: {token}\nFollow research/agent-lab.md. Verify live origin/main, "
                "run keyed preflight, register before measuring and checkpoint each milestone. "
                "Close and verify only this key. Leave the successor unstarted.")


def goal(lab=handoff.LAB):
    # Never interpolate body text or search results into a slash command.
    token = active(lab=lab)
    name = token.split(":")[0]
    return f"""/goal Run only the {name} study in this hutter-prize checkout using the hutter-prize-research skill.
Outcome: Grade once from observed evidence, archive the frozen plan and propose one successor. A negative or justified blocked verdict counts.
Verify: Report decisive evidence, verified origin/main checkpoints, passing `make check` and `python3 -m research.tools.study verify {token}`.
Constraints: First run make check and python3 -m research.tools.study preflight {token}. Before measuring, preregister with python3 -m research.tools.checkpoint register {token}. Use checkpoint save for every coherent tested change as it lands. Never rerun a graded study or spend on automatic retries.
Scope: Follow research/agent-lab.md and research/next.md within their caps. Only the closeout hook may request a stall scout. No other agents, full replay, prize submission, background monitoring or successor execution.
Stop when: The study closes, the plan changed, closeout fails, or work needs more authority or an unattended wait. Preserve evidence; ask rather than continuing."""


def verify(token, *, lab=handoff.LAB):
    need(re.fullmatch(rf"{handoff.SLUG}:[0-9a-f]{{64}}", token), "invalid plan key")
    name, digest = token.split(":")
    successor = active(lab=lab)
    folder = handoff.local(lab / "experiments/archive" / name)
    need(folder.is_dir(), f"{name} not closed")
    result, decision = handoff.read_archive(folder)
    need(
        result["plan_sha256"] == digest == decision["plan_sha256"],
        "different archived plan",
    )
    proposal = decision["proposal"]
    need(
        successor == f"{proposal['study']}:{sha(handoff.render(result, proposal))}",
        "active plan is not the exact successor; stop",
    )
    return f"Closed {name}: {result['verdict']}. Successor: {proposal['study']}. Stop."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("prompt")
    commands.add_parser("cycle")
    commands.add_parser("goal")
    start = commands.add_parser("preflight")
    start.add_argument("plan", nargs="?")
    start.add_argument("--json", action="store_true")
    commands.add_parser("verify").add_argument("plan")
    args = parser.parse_args()
    try:
        if args.action == "prompt":
            print(f"Run one autonomous research cycle in {handoff.LAB.parent}. "
                  "Start with make cycle and follow research/agent-lab.md. Recover unfinished work first; "
                  "otherwise choose and complete the highest-value decision. Commit, push and verify. "
                  "Leave the next proposal unstarted.")
        elif args.action == "cycle":
            print(cycle())
        elif args.action == "goal":
            print(goal())
        elif args.action == "verify":
            print(verify(args.plan))
        else:
            report = preflight(args.plan)
            if args.json:
                print(json.dumps(report, indent=2))
            elif "inputs" in report:
                print("Verified pair, build inputs, header, prefix and empty sandbox.")
            else:
                print("Plan and history only; check this study's inputs separately.")
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.SubprocessError,
    ) as exc:
        parser.exit(1, f"Study check blocked: {exc}\n")
