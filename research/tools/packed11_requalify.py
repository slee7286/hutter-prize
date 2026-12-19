"""One supervised encode using the authenticated repeat, never the lost exit."""

import json
import os
import subprocess as sp
import tempfile
from pathlib import Path

from .donor_prefix import published_assets
from .encoder_control import HEADER, inputs
from .encoder_replay import GATE, HARNESS, check_captures, diagnostic_stream
from .repaired_pair import native_reference
from .weight_integration import ROOT, W, meta, need, parts, sandbox

NAME = "packed-eleven-exit-requalification"
PRIOR = ROOT / "research/experiments/encoder-control-result.json"
PRIOR_SHA = "d6eed8782eab71e6048632ec1b962fa5881e0e528e98abf7fed929ba89c9f762"
ENCODE = ["./codec", "encode"]
LIMITS = (512 << 20, 16 << 20)
TRIAL = W / f"{NAME}-oE246baj"


def bounded_box(mounts):
    cmd = sandbox(TRIAL, mounts)
    pos = cmd.index("--tmpfs")
    need(cmd[pos:pos+5] == ["--tmpfs", "/tmp", "--bind", str(TRIAL), "/w"], "sandbox drift")
    cmd[pos:pos+5] = [
        "--size", str(LIMITS[1]), "--tmpfs", "/tmp",
        "--size", str(LIMITS[0]), "--tmpfs", "/w",
        "--remount-ro", "/dev", "--remount-ro", "/",
    ]
    return cmd


def compare_replay(donor, old, body, counts):
    def difference(expected, actual):
        for i, (x, y) in enumerate(zip(expected, actual, strict=False)):
            if x != y:
                return i
        return None if len(expected) == len(actual) else min(len(expected), len(actual))

    need(donor.startswith(HEADER) and len(old) == 5831, "invalid control")
    settled = donor[len(HEADER):len(HEADER)+5830]
    mismatch = difference(settled, body[:5830])
    full = difference(old, body)
    return {
        "pass": counts == b"524288 5830\n" and mismatch is None and full is None,
        "counts": counts.decode("ascii"), "body": meta(body),
        "settled_compared": min(len(body), 5830), "settled_first_difference": mismatch,
        "body_compared": min(len(body), len(old)), "body_first_difference": full,
    }


def allocated(fd):
    """Count filesystem blocks, not the logical length of a sparse mapping."""
    info = os.fstatvfs(fd)
    capacity = info.f_blocks * info.f_frsize
    free = info.f_bfree * info.f_frsize
    return {"capacity": capacity, "free": free, "used": capacity - free}


def confirm_exit(raw, wrapper):
    events = [json.loads(line) for line in raw.splitlines()]
    need(type(wrapper) is int and wrapper == 0, "unsuccessful wrapper")
    need(len(events) == 2 and all(isinstance(e, dict) for e in events), "missing or ambiguous event")
    pid = events[0].get("child-pid")
    code = events[1].get("exit-code")
    need(type(pid) is int and pid > 0 and "exit-code" not in events[0], "bad start")
    need(type(code) is int and code == 0 and "child-pid" not in events[1], "bad child exit")
    return pid


def authenticate():
    raw = PRIOR.read_bytes()
    need(meta(raw)["sha256"] == PRIOR_SHA, "changed prior grade")
    r = json.loads(raw)
    t = ROOT / r["trial"]
    for name, pin in r["files"].items():
        base = ROOT if name.startswith("research/") else t
        need(meta((base / name).read_bytes()) == pin, f"drift: {name}")
    pins = inputs()
    need(pins == dict(r["inputs"], pair=str(ROOT / r["inputs"]["pair"])), "release drift")
    src = t / "src"
    build = pins["build"]
    rev = sp.check_output(["git", "rev-parse", "HEAD"], cwd=src, text=True).strip()
    need(rev == build["revision"], "revision drift")
    diff = sp.check_output([
        "git", "-c", "color.ui=never", "diff", "--no-ext-diff", "--no-textconv",
        "--no-renames", "--binary", "--full-index", "HEAD", "--", ".", ":(exclude)src/runner.cpp",
    ], cwd=src)
    need(meta(diff) == build["patch"], "release patch drift")
    need(meta((src / "pgo_data/default.profdata").read_bytes()) == build["profile"], "profile")
    need(meta(HARNESS.read_bytes()) == meta((t / HARNESS.name).read_bytes()) == r["harness"], "harness")
    with tempfile.TemporaryDirectory() as tmp:
        unit = Path(tmp) / "src/runner.cpp"
        unit.parent.mkdir()
        unit.write_bytes(sp.check_output(["git", "show", "HEAD:src/runner.cpp"], cwd=src))
        sp.run(["git", "apply", "--recount", HARNESS], cwd=tmp, check=True)
        need(unit.read_bytes() == (src / "src/runner.cpp").read_bytes(), "runner drift")
    common = {"codec": src / "cmix", ".tfweights": t / "weights",
              ".dict": ROOT / "build/weight-research-src/dictionary/english.dic"}
    for k, pin in zip(common, (r["program"], pins["weights"], pins["dictionary"]), strict=True):
        need(meta(common[k].read_bytes()) == pin, k)
    enc = dict(common, header=t / "header", prefix=t / "prefix")
    prefix = native_reference()
    need(enc["header"].read_bytes() == HEADER and enc["prefix"].read_bytes() == prefix, "fixture")
    measured = json.loads((t / "measurement.json").read_bytes())
    for label, mounts, args in [("repeat", enc, ENCODE), ("inverse", dict(common, stream=t / "stream"), ["./codec", "decode"])]:
        phase = json.loads((t / (label + ".json")).read_bytes())
        need(phase == measured[label] and all(r[label][k] == v for k, v in phase.items()), label)
        status = (t / (label + ".status")).read_bytes()
        confirm_exit(status, phase["wrapper_exit"])
        cmd = json.loads((t / (label + ".argv")).read_bytes())
        expected = sandbox(t / label, mounts)
        expected[1:1] = ["--json-status-fd", cmd[2]]
        expected += ["/usr/bin/python3", "-I", "-c", GATE, "0", cmd[-3], *args]
        net = json.loads(status.splitlines()[0])["net-namespace"]
        need(cmd == expected and phase["exit"] == 0 and phase["argv"] == args, "invocation")
        need(phase["isolation"]["network"] == f"net:[{net}]" != cmd[-3], "namespace drift")
    archive = ROOT / "build/late/t-fixed/archive9"
    data = archive.read_bytes()
    need(meta(data) == r["donor_archive"] == published_assets()["t-fixed/archive9"], "archive")
    donor = parts(data, True)[4]
    need(meta(donor) == pins["payload"] == r["donor_payload"], "payload")
    body = (t / "repeat/body").read_bytes()
    need(meta(body) == r["repeat"]["body"] and len(body) == 5831, "body drift")
    need((t / "repeat/counts").read_bytes() == b"524288 5830\n", "repeat counts")
    stream = diagnostic_stream(body)
    need(stream == (t / "stream").read_bytes() == (ROOT / r["standalone_stream"]["file"]).read_bytes(), "inverse stream")
    need((t / "inverse/restored").read_bytes() == prefix and r["inverse"]["compared"] == 65536, "inverse")
    # Re-evaluate the historical negative controls on independent copies.
    first = (524288, 5830, (t / "first/body").read_bytes())
    checks = check_captures(donor, first, (524288, 5830, body))
    need(all(r["checks"][k] == checks[k] for k in ("matches", "flipped", "truncated")), "controls")
    return r, enc, archive, donor, body
