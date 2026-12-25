"""Close the graded study, retain its proposal and publish one successor."""

import argparse
import fcntl
import json
import os
import re
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from . import next_search, scout
from .weight_integration import ROOT, need, sha

LAB = ROOT / "research"
VERDICTS = ("keep", "pass", "reject", "fail", "park", "blocked")
SLUG = r"[a-z][a-z0-9-]{0,63}"
FIELDS = ("control", "test", "budget", "pass", "fail", "stop")
LEVELS = ("none", "mechanism", "comparative", "replication-ready", "measured")
SLOTS = ("Control", "Award", "Challenger", "Lead", "Blocker", "Counterevidence")


def study(plan):
    matches = re.findall(rf"^<!-- study: ({SLUG}) -->\r?$", plan.decode(), re.MULTILINE)
    need(len(matches) == 1, "expected one valid study marker in next.md")
    return matches[0]


def text(value):
    need(isinstance(value, str) and value.strip(), "empty decision field")
    need(len(value) <= 4000 and value.isprintable(), "use one short line per field")
    need("<" not in value and "](" not in value, "use plain text in decision fields")
    return value


def validate_result(result, before, *, require_level=False):
    need(isinstance(result, dict) and result.get("verdict") in VERDICTS, "not final")
    need(result.get("plan_sha256") == sha(before), "result for a different plan")
    finding = text(result.get("finding"))
    need(len(finding.encode()) <= 4000, "summarize the finding in 4000 UTF-8 bytes")
    if require_level or "evidence_level" in result:
        need(result.get("evidence_level") in LEVELS, "missing or invalid evidence_level")
        if result["verdict"] == "blocked" or "blocked_on" in result:
            need(re.fullmatch(SLUG, text(result.get("blocked_on"))), "use a stable missing-fact slug")
            need(len(text(result.get("reopen")).encode()) <= 320, "limit reopen to 320 bytes")


def compact(note):
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", note).strip()


def decision_context(snapshot):
    """Keep the six planning inputs visible even when the narrative grows long."""
    sections = re.split(r"(?m)^## Decision context$", snapshot)
    if len(sections) == 1:
        return ""  # Historical snapshots and their packet hashes predate this section.
    need(len(sections) == 2, "duplicate decision context")
    card = compact(sections[1].partition("\n## ")[0])
    for slot in SLOTS:
        rows = re.findall(rf"(?m)^- {slot}: (.+)$", card)
        need(len(rows) == 1 and rows[0].strip(), f"expected one decision context row: {slot}")
    need(len(card.encode()) <= 1700, "shorten decision context to 1700 bytes excluding links")
    return card


def grade_label(result):
    label = result["verdict"]
    if "evidence_level" in result:
        if "blocked_on" in result:
            label += f" [{result['blocked_on']}]"
        label += f" ({result['evidence_level']})"
    return label


def packet(snapshot, ledger, before, prior, result):
    """Limit recurring context, not the on-disk record or latest finding."""

    def excerpt(note, size):
        raw = compact(note).encode()
        if len(raw) <= size:
            return raw.decode()
        return raw[: size - 3].decode(errors="ignore") + "..."

    negatives = ledger.partition("## What not to repeat without new evidence")[2]
    plan = before.decode().partition("## Why this task")[0]
    card = decision_context(snapshot)
    grade = grade_label(result) + ": " + result["finding"]
    if card:
        # Don't use most of the allowance repeating the predecessor's finding.
        title, _, goal = plan.partition("## One bounded goal")
        control, _, method = goal.partition("**Test:**")
        plan = excerpt(title.partition("\n")[0], 180) + "\n" + excerpt(control, 600)
        if method:
            plan += "\nTest: " + excerpt(method, 850)
    if "blocked_on" in result and "evidence_level" in result:
        fact = result["blocked_on"]
        grade += "\nReopen: " + result["reopen"]
        if result["verdict"] == "blocked" and any(
            g.partition(": ")[2].startswith(f"blocked [{fact}] ") for g in prior
        ):
            grade += f"\nREPEAT BLOCK: {fact}. Require a new source or instrument; otherwise park."
    return "\n\n".join(
        [
            card or excerpt(snapshot, 1700),
            "Previous tests: " + excerpt(negatives or ledger, 1050),
            "Recent grades:\n" + "\n".join(excerpt(g, 250) for g in prior[-3:]),
            "Outgoing plan: " + excerpt(plan, 1650 if "evidence_level" in result else 2250),
            "New grade: " + grade,
        ]
    )


def validate_decision(decision):
    proposal = decision["proposal"]
    need(re.fullmatch(SLUG, text(proposal["study"])), "unsafe successor name")
    minutes = proposal.get("budget")
    need(type(minutes) is int and 1 <= minutes <= 30, "budget must be 1–30 minutes")
    for field in (*FIELDS, "relevance"):
        if field != "budget":
            text(proposal[field])
    ranked = proposal["ranked"]
    need(isinstance(ranked, list) and len(ranked) == 3, "rank three alternatives")
    titles = {text(c["title"]).strip().casefold() for c in ranked}
    need(len(titles) == 3, "duplicate alternatives")
    for choice in ranked:
        text(choice["why"])
    lead = text(proposal["lead"])
    need(re.fullmatch(r"https://[^\s<>]+", lead), "expected an HTTPS lead")
    hits = {u for q in decision["queries"] if text(q["query"]) for u in q["urls"]}
    need(lead in hits, "lead was not returned by search")
    if "routing_version" in decision:
        need(decision["routing_version"] == 1, "unknown routing version")
        next_search.validate_queries(decision["queries"])
        next_search.validate_routes(proposal)
    return proposal["study"]


def encode(row):
    return (json.dumps(row, indent=2, allow_nan=False) + "\n").encode()


def render(result, proposal):
    choices = proposal["ranked"]
    lines = [
        "# Next decision: " + choices[0]["title"],
        "<!-- study: " + proposal["study"] + " -->",
        "**Proposed, not run.** This proposal authorizes no execution.",
        f"**Last result ({result['verdict']}):** {result['finding']}",
        "## One bounded goal",
    ]
    for field in FIELDS:
        value = proposal[field]
        if field == "budget":
            value = (
                f"{value} min total, one CPU, 8,500 MiB RAM, no swap, 5 GB scratch. "
                "Offline isolated codecs, 240 s per phase. No full run. "
                "Stop if any step requires more."
            )
        lines.append(f"**{field.title()}:** {value}")
    lines.append("## Why this task, not the alternatives?")
    lines.append("\n".join(f"1. **{c['title']}** — {c['why']}" for c in choices))
    lines.append(
        f"**Search lead, not verified evidence:** <{proposal['lead']}> — {proposal['relevance']}"
    )
    lines.append(
        "Freeze this plan's digest before measuring. Follow `research/agent-lab.md`: "
        "call `research.tools.handoff.complete(result)` or save "
        f"`research/experiments/{proposal['study']}-result.json` and run `make finish`. "
        "History: `research/experiments/archive/README.md`."
    )
    return ("\n\n".join(lines) + "\n").encode()


def local(path):
    need(path.resolve() == path, f"unexpected symlink: {path}")
    return path


def entry(name, result, decision):
    return (
        f"- {decision['closed'][:10]} · [{name}]({name}/next.md) · "
        f"[{result['verdict']}](../{name}-result.json) · "
        f"[search]({name}/decision.json) → {decision['proposal']['study']}\n"
    )


def read_archive(folder):
    name = folder.name
    original = local(folder / "next.md").read_bytes()
    need(study(original) == name, "wrong archived proposal")
    decision = json.loads(local(folder / "decision.json").read_bytes())
    validate_decision(decision)
    raw = local(folder.parent.parent / f"{name}-result.json").read_bytes()
    need(sha(raw) == decision["result_sha256"], "changed graded result")
    result = json.loads(raw)
    validate_result(result, original)
    return result, decision


def indexed_names(index):
    return re.findall(rf"\]\(({SLUG})/next.md\)", index)


def history(lab, current, *, resuming=False):
    archive = local(lab / "experiments/archive")
    index = local(archive / "README.md").read_text()
    names = indexed_names(index)
    folders = {p.name for p in archive.iterdir() if p.is_dir()}
    if resuming and current in folders and current not in names:
        folders.remove(current)
    need(len(names) == len(folders) and set(names) == folders, "unindexed history")
    for path in archive.parent.glob("*-result.json"):
        if path.name.removesuffix("-result.json") in folders | {current}:
            continue
        record = json.loads(local(path).read_bytes())
        need(
            not isinstance(record, dict) or "plan_sha256" not in record,
            f"unarchived grade: {path.name}",
        )
    grades = []
    expected = None
    for name in names:
        need(expected in (None, name), "broken plan sequence")
        result, decision = read_archive(archive / name)
        need(entry(name, result, decision) in index, "inconsistent archive index")
        expected = decision["proposal"]["study"]
        grades.append(f"{name}: {grade_label(result)} — {result['finding']}")
    if resuming and names and names[-1] == current:
        grades.pop()  # The indexed grade was not part of its own search context.
    else:
        need(expected in (None, current) and current not in folders, "detached plan")
    return grades


def check(lab=LAB):
    decision_context(local(lab / "README.md").read_text())
    name = study(local(lab / "next.md").read_bytes())
    result = local(lab / "experiments" / f"{name}-result.json")
    need(not result.exists(), f"{name}: unclosed result; run make finish")
    history(lab, name)
    return name


def reserve_planner(store, frozen):
    """One normal close plus one explicit recovery, never an automatic retry."""
    day = datetime.now(UTC).date().isoformat()
    folder = local(store / "planning" / frozen)
    folder.mkdir(parents=True, exist_ok=True)
    for attempt in (1, 2):
        try:
            with (folder / f"{day}-{attempt}").open("x") as reservation:
                reservation.write(next_search.MODEL + "\n")
        except FileExistsError:
            continue
        return attempt
    raise ValueError("planner attempt cap reached for this plan and UTC day")


def workers_for(store, frozen):
    fields = ("route", "requested_model", "runtime_model", "state", "usage")
    workers = []
    for path in sorted(store.glob("*.json")):
        row = json.loads(local(path).read_bytes())
        if row.get("plan_sha256") == frozen:
            workers.append({key: row.get(key) for key in fields})
    return workers


def complete(result=None, *, lab=LAB, search=None):
    directory = os.open(lab, os.O_DIRECTORY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
        before = local(lab / "next.md").read_bytes()
        token = f"{study(before)}:{sha(before)}"
        with tempfile.TemporaryDirectory(dir=lab) as temporary:
            successor = advance(lab, Path(temporary), result, search or next_search.search,
                                allow_scout=lab == LAB and search is None)
        # Only the integrator's checkout publishes. A scratch lab never touches Git.
        if lab == LAB:
            from . import checkpoint

            try:
                checkpoint.close(token, lab=lab)
            except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
                raise ValueError(
                    f"Plan already advanced. {exc}. Do not rerun the search. "
                    f"If not committed, run python3 -m research.tools.checkpoint close {token}"
                ) from exc
        return successor
    finally:
        os.close(directory)


def advance(lab, staging, result, search, *, allow_scout=False):
    plan = local(lab / "next.md")
    before = plan.read_bytes()
    name = study(before)
    experiments = lab / "experiments"
    archive = experiments / "archive"
    saved = local(archive / name)
    receipt = local(experiments / f"{name}-result.json")
    prior = history(lab, name, resuming=True)
    index = archive / "README.md"
    previous_index = index.read_bytes()
    snapshot = local(lab / "README.md").read_text()
    card = decision_context(snapshot)
    require_level = bool(card)
    replay = saved.exists()
    if replay:
        _, decision = read_archive(saved)
        need((saved / "next.md").read_bytes() == before, "archive collision")
    if result is not None:
        validate_result(result, before, require_level=require_level)
        if not receipt.exists():
            candidate = staging / "result.json"
            candidate.write_bytes(encode(result))
            os.link(candidate, receipt)
    need(receipt.is_file(), f"no graded result: {receipt}")
    raw = receipt.read_bytes()
    recorded = json.loads(raw)
    need(result is None or result == recorded, "different result already saved")
    result = recorded
    validate_result(result, before, require_level=require_level)
    ledger = local(experiments / "README.md").read_text()
    context = packet(snapshot, ledger, before, prior, result)
    inputs = {
        "result_sha256": sha(raw),
        "plan_sha256": sha(before),
        "context_sha256": sha(context.encode()),
        "sources_sha256": sha(encode([snapshot, ledger, prior])),
    }
    pending = local(lab / ".handoff-pending.json")
    cached = pending.exists()
    if cached:
        decision = json.loads(pending.read_bytes())
    elif not replay:
        store = local(lab.parent / "build/dispatch")
        frozen = inputs["plan_sha256"]
        workers = workers_for(store, frozen)
        recovering = any(local(store / "planning" / frozen).glob("*"))
        attempt = reserve_planner(store, frozen)
        planning_input = context
        reason = scout.trigger(prior, result) if allow_scout and require_level else None
        if reason:
            planning_input, report = scout.advise(context, reason, card, result, store, plan,
                                                  cache_only=recovering)
            workers = workers_for(store, frozen)
        decision = dict(
            search(planning_input),
            routing_version=1,
            closed=datetime.now(UTC).isoformat(),
            workers=workers,
            planner_attempts=attempt,
            evidence_bytes=len(context.encode()),
            **inputs,
        )
        if reason:
            decision["scout"] = report
    need(
        isinstance(decision, dict)
        and all(decision.get(k) == v for k, v in inputs.items()),
        "decision inputs changed",
    )
    successor = validate_decision(decision)
    need(successor != name and not (archive / successor).exists(), "reused study")
    need(
        not local(experiments / f"{successor}-result.json").exists(), "existing result"
    )
    replacement = render(result, decision["proposal"])
    need(study(replacement) == successor, "invalid replacement")
    outgoing = staging / "archive"
    outgoing.mkdir()
    (outgoing / "next.md").write_bytes(before)
    (outgoing / "decision.json").write_bytes(encode(decision))
    if not replay and not cached:
        # Retain the validated search even if publishing the directory fails.
        os.link(outgoing / "decision.json", pending)
    (staging / "next.md").write_bytes(replacement)
    line = entry(name, result, decision).encode()
    (staging / "index").write_bytes(previous_index + line)

    def check_grade_and_plan():
        need(local(receipt).read_bytes() == raw, "grade changed during selection")
        need(local(plan).read_bytes() == before, "plan changed during selection")

    def check_index():
        need(
            local(index).read_bytes() == previous_index,
            "history changed during selection",
        )

    check_grade_and_plan()
    check_index()
    if not saved.exists():
        outgoing.rename(saved)
    else:
        need(read_archive(saved) == (result, decision), "archive collision")
    if cached or not replay:
        pending.unlink()
    if line.rstrip(b"\n") not in previous_index.splitlines():
        check_index()
        (staging / "index").replace(index)
    check_grade_and_plan()
    (staging / "next.md").replace(plan)
    return check(lab)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("finish", "check"))
    args = parser.parse_args()
    try:
        active = complete() if args.action == "finish" else check()
        print(f"Current proposal: {active} (research/next.md)")
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as e:
        parser.exit(1, f"Handoff blocked: {e}\n")
