"""One trace build and one unchanged encode. Never generate a candidate stream."""

import json
import subprocess as sp
import sys
import time
from pathlib import Path

from . import study
from .confidence_score import BITS, score
from .donor_prefix import WALL
from .encoder_control import HEADER, inputs, probe
from .encoder_replay import MAKE, diagnostic_stream, prepare, scratch_bytes
from .packed11_requalify import (
    ENCODE,
    LIMITS,
    authenticate,
    compare_replay,
    confirm_exit,
)
from .repaired_pair import native_reference
from .supervised_encode import supervise
from .weight_integration import ROOT, T, W, meta, need, sha

NAME = "packed-eleven-confidence-screen"
TRIAL = W / f"{NAME}-sTMsmcCz"
START = 1797685905
PATCH = Path(__file__).with_name("confidence-trace.patch")
GRADE = ROOT / "research/experiments/packed-eleven-exit-requalification-result.json"
GRADE_SHA = "63c6f614c6ed25dd77a2ca41b39171a9161fe2f23a44b201a61a131d59a74f97"
QUALIFIED_SOURCE = "186abe39a5bd13375ab7250403e3e5f93fa05ed1"


def save(path, data):
    with path.open("x") as out:
        json.dump(data, out, indent=2, allow_nan=False)
        out.write("\n")


def reserve(trial, key):
    frozen = json.loads((trial / "preflight.json").read_bytes())
    need(key == frozen["study"] + ":" + frozen["plan_sha256"], "wrong preflight")
    need({f.name for f in trial.iterdir()} == {"preflight.json"}, "not a fresh trial")
    save(trial / "attempt.json", {"key": key, "epoch": time.time()})


def qualified():
    prior, mounts, archive, donor, old = authenticate()
    raw = GRADE.read_bytes()
    need(sha(raw) == GRADE_SHA, "requalification grade drift")
    grade = json.loads(raw)
    study.verify(grade["study"] + ":" + grade["plan_sha256"])
    evidence = grade["evidence"]
    raw = (ROOT / evidence["path"]).read_bytes()
    need(meta(raw) == {k: evidence[k] for k in ("bytes", "sha256")}, "receipt drift")
    cap = json.loads(raw)
    for name, pin in cap["pins"].items():
        # The original supervisor predates the separate trace and build modes.
        if name == "research/tools/supervised_encode.py":
            data = sp.check_output(["git", "show", f"{QUALIFIED_SOURCE}:{name}"], cwd=ROOT)
        else:
            data = (ROOT / name).read_bytes()
        need(meta(data) == pin, name)
    d = ROOT / cap["trial"]
    replay = cap["replay"]["measurement"]
    need(replay == json.loads((d / "measurement.json").read_bytes()), "measurement drift")
    for name, pin in replay["files"].items():
        need(meta((d / name).read_bytes()) == pin, name)
    wait = json.loads((d / "wait.json").read_bytes())
    pid = confirm_exit((d / "child.status").read_bytes(), wait["exit"])
    need(pid == replay["child_pid"] and wait["pid"] == replay["wrapper_pid"], "wrong execution")
    control = compare_replay(donor, old, (d / "body").read_bytes(), (d / "counts").read_bytes())
    need(control["pass"] and control == replay["comparison"], "unqualified body")
    return prior, mounts, archive, donor, old


def check_capture(donor, old, body, counts, stream, trace):
    comparison = compare_replay(donor, old, body, counts)
    need(comparison["pass"], f"control mismatch: {comparison}")
    need(diagnostic_stream(body) == stream, "not the authenticated inverse stream")
    need(len(trace) == BITS * 2, "wrong trace length")
    return comparison


def phase(name, mounts, argv, deadline):
    scratch = scratch_bytes(TRIAL)
    need(scratch + sum(LIMITS) + (16 << 20) < 5_000_000_000, "insufficient scratch budget")
    need(time.time() + WALL < deadline, "insufficient phase time")
    dest = TRIAL / name
    dest.mkdir()
    report = supervise(dest, mounts, argv, WALL, phase=name)
    report.update(argv=argv, mounts=sorted(mounts), trial_allocated_before=scratch)
    report["files"] = {p.name: meta(p.read_bytes()) for p in sorted(dest.iterdir())}
    save(dest / "measurement.json", report)
    print(name, report["wall_s"], report["child_exit"], report["wrapper_exit"], flush=True)
    return report


def run(key):
    study.active(key)
    need(key.startswith(NAME + ":") and START <= time.time() < START + 900, "wrong window")
    need(probe()["cpu"] == [0], "wrong core")
    reserve(TRIAL, key)
    prior, mounts, archive, donor, old = qualified()
    original = ROOT / prior["trial"]
    src = prepare(TRIAL, inputs())
    for unit in ("src/runner.cpp", "src/coder/encoder.cpp", "src/coder/decoder.cpp"):
        need((src / unit).read_bytes() == (original / "src" / unit).read_bytes(), unit)
    sp.run(["git", "apply", "--recount", PATCH], cwd=src, check=True)
    sources = {n: src / n for n in ("makefile", "src", "cpp_infer", "pgo_data")}
    build = phase("build", sources, MAKE, START + 900)
    binary = TRIAL / "build/cmix"
    need(meta(binary.read_bytes()) == build["files"]["cmix"], "build drift")
    binary.chmod(0o500)
    study.active(key)
    deadline = min(START + 1200, time.time() + 300)
    encode = phase("trace", dict(mounts, codec=binary), ENCODE, deadline)
    dest = TRIAL / "trace"
    body = (dest / "body").read_bytes()
    trace = (dest / "trace").read_bytes()
    need(meta(trace) == encode["files"]["trace"], "trace drift")
    comparison = check_capture(donor, old, body, (dest / "counts").read_bytes(),
                               (original / "stream").read_bytes(), trace)
    offset = archive.stat().st_size - T.size - len(donor) + len(HEADER)
    sp.run(["cmp", "-n", "5830", "-i", f"{offset}:0", archive, dest / "body"], check=True)
    sp.run(["cmp", original / "repeat/body", dest / "body"], check=True)
    fixture = native_reference()
    need(fixture == (original / "inverse/restored").read_bytes() == mounts["prefix"].read_bytes(),
         "inverse or fixture drift")
    need(time.time() < deadline, "comparison timeout")
    study.active(key)
    started = time.time()
    result = score(fixture, trace)
    elapsed = time.time() - started
    need(elapsed < 480 and time.time() < START + 1680, "scoring timeout")
    report = {
        "key": key, "trial": str(TRIAL.relative_to(ROOT)), "authorized_at": START,
        "qualified_grade_sha256": GRADE_SHA, "qualified_supervisor_commit": QUALIFIED_SOURCE,
        "inputs": prior["inputs"], "build": build, "encode": encode, "comparison": comparison,
        "gnu_cmp": {"donor_offset": offset, "settled": 5830, "flushed": 5831},
        "inverse_rechecked": meta(fixture), "negative_controls": prior["checks"],
        "scorer_s": round(elapsed, 4), "score": result, "finished_at": time.time(),
        "trace_format": "u16le P(one) numerator / 65536; one record per MSB-first payload bit",
        "files": {str(p.relative_to(ROOT)): meta(p.read_bytes()) for p in (
            TRIAL / "preflight.json", TRIAL / "attempt.json", PATCH, Path(__file__).resolve(),
            PATCH.with_name("confidence_score.py"), PATCH.with_name("supervised_encode.py"),
            src / "src/coder/encoder.cpp", src / "src/coder/decoder.cpp", src / "src/runner.cpp",
        )},
    }
    save(TRIAL / "measurement.json", report)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    run(sys.argv[1])
