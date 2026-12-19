"""Test, commit and push one reviewed experiment milestone, never the whole checkout."""

import argparse
import fcntl
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

from .weight_integration import ROOT, need, sha

MAIN = "refs/heads/main"
LAB = ROOT / "research"
PLAN = "research/next.md"
LEDGER = "research/experiments/README.md"
INDEX = "research/experiments/archive/README.md"


def git(root, *args, index=None, stdin=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if index is not None:
        env["GIT_INDEX_FILE"] = str(index)
    result = subprocess.run(
        ["git", "--literal-pathspecs", *args], cwd=root, env=env,
        capture_output=True, input=stdin, timeout=60, check=False,
    )
    # Git's diagnostics may repeat credentials embedded in a remote URL.
    need(result.returncode == 0, f"git {args[0]} failed; check the repository and origin")
    return result.stdout.decode().rstrip("\n")


@contextmanager
def locked(root):
    need(not any(os.getenv(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")),
         "use the checkout's own Git directory and index")
    need(git(root, "rev-parse", "--show-toplevel") == str(root), "not the lab checkout")
    directory = Path(git(root, "rev-parse", "--absolute-git-dir"))
    fd = os.open(directory, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        need(git(root, "branch", "--show-current") == "main", "expected main")
        need(git(root, "rev-parse", "--abbrev-ref", "@{upstream}") == "origin/main",
             "expected main tracking origin/main")
        url = git(root, "remote", "get-url", "--push", "--all", "origin")
        need("\n" not in url and url == git(root, "remote", "get-url", "origin"),
             "expected one matching fetch and push destination")
        need(not any((directory / name).exists() for name in (
            "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-apply", "rebase-merge",
        )), "finish the existing Git operation first")
        yield directory / "research-push.pending"
    finally:
        os.close(fd)


def remote_tip(root):
    row = git(root, "ls-remote", "--exit-code", "origin", MAIN)
    return row.split("\t")[0]


def push(root, pending):
    tip = pending.read_text().strip()
    need(tip == git(root, "rev-parse", "HEAD"), "HEAD changed since the pending checkpoint")
    try:
        remote = remote_tip(root)
        if remote != tip:
            need(remote == git(root, "rev-parse", "HEAD^"), "origin/main moved; reconcile manually")
            git(root, "push", "--no-follow-tags", "--recurse-submodules=no", "origin", f"{tip}:{MAIN}")
            need(remote_tip(root) == tip, "origin/main did not confirm this checkpoint")
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"{exc}; checkpoint saved locally, run python3 -m research.tools.checkpoint retry") from exc
    pending.unlink()
    return tip


def retry(root):
    with locked(root) as pending:
        need(pending.is_file(), "no pending checkpoint push")
        return push(root, pending)


def review_path(root, path):
    need(re.fullmatch(r"(?:research|tests)/(?:[a-zA-Z0-9_][\w.-]*/)*[a-zA-Z0-9_][\w.-]*|README\.md|Makefile", path),
         f"expected a literal project file: {path}")
    file = root / path
    need(not re.search(r"credential|secret|password|private[-_]?key|\.env\b", path, re.IGNORECASE)
         and (path == "Makefile" or file.suffix in {
             ".md", ".py", ".cpp", ".hpp", ".inc", ".sh", ".patch", ".json", ".tsv", ".bin",
         }), f"not a research source or receipt: {path}")
    need(file.resolve() == file, f"unexpected symlink: {path}")
    if file.exists():
        need(file.is_file() and file.stat().st_size <= 1_048_576, f"not a small file: {path}")
    else:
        need(git(root, "ls-files", "--", path) == path, f"not a tracked deletion: {path}")


def check_candidate(root, index, folder):
    # A green dirty worktree can hide an unstaged dependency. Test exactly what will ship.
    folder.mkdir()
    git(root, "checkout-index", "--all", f"--prefix={folder}/", index=index)
    result = subprocess.run(
        ["make", "--no-print-directory", "check"], cwd=folder, capture_output=True, check=False,
    )
    if result.returncode:
        log = (result.stdout + result.stderr).decode(errors="replace")
        raise ValueError("candidate failed make check:\n" + log[-2000:])


def publish(root, subject, paths):
    """Leave unrelated files and the user's index intact. Never push an existing local lead."""
    need(paths and subject.strip() and subject.isprintable() and len(subject) <= 120,
         "supply a short subject and the exact files for one checkpoint")
    for path in paths:
        review_path(root, path)
    with locked(root) as pending, tempfile.TemporaryDirectory() as tmp:
        need(not pending.exists(), "run python3 -m research.tools.checkpoint retry first")
        base = git(root, "rev-parse", "HEAD")
        need(not git(root, "diff", "--cached", "--name-only", "--", *paths),
             "selected files have staged work; reconcile it first")
        need(remote_tip(root) == base, "HEAD differs from origin/main; reconcile before checkpointing")
        index = Path(tmp) / "index"
        git(root, "read-tree", base, index=index)
        git(root, "add", "-A", "--", *paths, index=index)
        changed = git(root, "diff", "--cached", "--name-only", "--no-renames", base, index=index)
        if not changed:
            return base
        files = changed.splitlines()
        need(set(files) <= set(paths), "unreviewed files in checkpoint")
        # Frozen plans may have CRLF; unified diffs require blank context lines with a space.
        editable = [p for p in files if not p.endswith(".patch")
                    and not re.fullmatch(r"research/experiments/archive/[^/]+/next\.md", p)]
        if editable:
            git(root, "diff", "--cached", "--check", base, "--", *editable, index=index)
        tree = git(root, "write-tree", index=index)
        check_candidate(root, index, Path(tmp) / "candidate")
        need(not git(root, "diff", "--name-only", "--", *paths, index=index), "files changed during check")
        need(git(root, "rev-parse", "HEAD") == base and git(root, "branch", "--show-current") == "main",
             "checkout changed during check")
        git(root, "commit", "-qm", subject, index=index)
        tip = git(root, "rev-parse", "HEAD")
        need(git(root, "show", "-s", "--format=%P %T", tip) == f"{base} {tree}",
             "commit does not match the checked tree; inspect locally")
        need(not git(root, "diff", "--cached", "--name-only", base, "--", *paths),
             "index changed during commit; inspect locally")
        git(root, "restore", "--staged", f"--source={tip}", "--", *files)
        pending.write_text(tip + "\n")
        return push(root, pending)


def head_matches(root, path, content):
    need(git(root, "ls-tree", "--name-only", "HEAD", "--", path) == path,
         f"{path} is missing from the committed baseline; review prior work separately")
    return git(root, "rev-parse", f"HEAD:{path}") == git(root, "hash-object", "--stdin", stdin=content)


def save(token, subject, paths, *, lab=LAB):
    from . import study

    study.active(token, lab=lab)
    need(head_matches(lab.parent, PLAN, (lab / "next.md").read_bytes()),
         "commit the authorized plan baseline before checkpointing")
    need(all(p != PLAN and not p.startswith("research/experiments/archive/") for p in paths),
         "only closeout may publish the plan or archive")
    return publish(lab.parent, subject, paths)


def register(token, *, lab=LAB):
    from . import study

    name = study.active(token, lab=lab).split(":")[0]
    trial = f"research/experiments/{name}.md"
    need(token in (lab.parent / trial).read_text(), "record the frozen key in the trial")
    need(f"]({name}.md)" in (lab.parent / LEDGER).read_text(), "link the trial in the ledger")
    need(not git(lab.parent, "status", "--porcelain", "--", "research/README.md", INDEX),
         "the handoff or archive already has edits; reconcile before registering")
    return save(token, f"Preregister {name}", [trial, LEDGER], lab=lab)


def close(token, *, lab=LAB):
    """Publish an already validated rollover. Never measure, grade or search here."""
    from . import handoff, study

    study.verify(token, lab=lab)
    root = lab.parent
    name = token.split(":")[0]
    trial = f"research/experiments/{name}.md"
    folder = f"research/experiments/archive/{name}"
    result, decision = handoff.read_archive(root / folder)
    files = [PLAN, INDEX, f"{folder}/next.md", f"{folder}/decision.json",
             f"research/experiments/{name}-result.json", LEDGER, "research/README.md"]
    if (root / trial).exists():
        files.append(trial)
    if not head_matches(root, PLAN, (root / PLAN).read_bytes()):
        need(head_matches(root, PLAN, (root / folder / "next.md").read_bytes()),
             "the archived plan is not the committed baseline")
        line = handoff.entry(name, result, decision).encode()
        index = (root / INDEX).read_bytes()
        need(index.endswith(line) and head_matches(root, INDEX, index[:-len(line)]),
             "unexpected archive index edits")
        if not git(root, "ls-files", "--", trial):
            need(not git(root, "status", "--porcelain", "--", trial, LEDGER, "research/README.md"),
                 "unregistered study has additional edits; review them separately")
        prior = handoff.history(lab, decision["proposal"]["study"])[:-1]
        sources = [(lab / "README.md").read_text(), (root / LEDGER).read_text(), prior]
        need(sha(handoff.encode(sources)) == decision["sources_sha256"], "handoff changed after grading")
    else:
        need(not git(root, "status", "--porcelain", "--", *files), "already committed; unexpected edits")
    return publish(root, f"Record {name}: {result['verdict']} and advance the plan", files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("register").add_argument("key")
    milestone = commands.add_parser("save")
    milestone.add_argument("key")
    milestone.add_argument("subject")
    milestone.add_argument("paths", nargs="+")
    commands.add_parser("close").add_argument("key")
    commands.add_parser("retry")
    args = parser.parse_args()
    try:
        if args.action == "register":
            register(args.key)
        elif args.action == "save":
            save(args.key, args.subject, args.paths)
        elif args.action == "close":
            close(args.key)
        else:
            retry(ROOT)
        print("Checkpoint verified on origin/main.")
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Checkpoint blocked: {exc}\n")
