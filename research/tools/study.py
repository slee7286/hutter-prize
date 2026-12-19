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


def goal(lab=handoff.LAB):
    # Never interpolate body text or search results into a slash command.
    token = active(lab=lab)
    name = token.split(":")[0]
    return f"""/goal Run only the {name} study in this hutter-prize checkout using the hutter-prize-research skill.
Outcome: Grade once from observed evidence, archive the frozen plan and propose one successor. A negative or justified blocked verdict counts.
Verify: Report decisive evidence, verified origin/main checkpoints, passing `make check` and `python3 -m research.tools.study verify {token}`.
Constraints: First run make check and python3 -m research.tools.study preflight {token}. Before measuring, preregister with python3 -m research.tools.checkpoint register {token}. Use checkpoint save for every coherent tested change as it lands. Never rerun a graded study or spend on automatic retries.
Scope: Follow research/agent-lab.md and research/next.md within their caps. No optional agents, full replay, prize submission, background monitoring or successor execution.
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
    commands.add_parser("goal")
    start = commands.add_parser("preflight")
    start.add_argument("plan", nargs="?")
    start.add_argument("--json", action="store_true")
    commands.add_parser("verify").add_argument("plan")
    args = parser.parse_args()
    try:
        if args.action == "goal":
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
