"""One fresh build, two matched prefix arms. No reference data in the decoder."""

import json
import struct
import subprocess as sp
import sys
import time
from pathlib import Path

from . import study
from .continuous_replay import cpu_stat, load, pin
from .encoder_control import inputs, probe
from .encoder_replay import MAKE, diagnostic_stream, prepare, scratch_bytes
from .packed11_requalify import LIMITS, authenticate, compare_replay
from .supervised_encode import supervise
from .weight_integration import ROOT, meta, need

NAME = "surviving-match-neutralization-gate"
TRIAL = ROOT / "build" / NAME
PATCH = Path(__file__).with_name("match-neutral.patch")
PHASES = ("build", "control-encode", "control-decode", "mute-encode", "mute-decode")
BITS = 524288


def check_input(raw, mute, control):
    # 16 actual rand-derived offsets, then the first eligible primary vector twice.
    start = 16 * 8
    end = start + 461 * 4
    need(len(raw) == len(control) == end + 461 * 4, "missing input vectors")
    need(raw[:end] == control[:end], "different initialization or first inputs")
    expected = bytearray(raw[start:end])
    value, = struct.unpack_from("<f", expected, 433 * 4)
    need(value != 0, "no active match")
    if mute:
        struct.pack_into("<f", expected, 433 * 4, 0.)
    need(raw[end:] == expected, "unexpected slot change")
    return dict(offsets=meta(raw[:start]), before=meta(raw[start:end]),
                after=meta(raw[end:]), stretched=value)


def first_change(control, candidate):
    need(len(candidate) == len(control) and len(control) % 2 == 0, "partial grid")
    a = struct.iter_unpack("<H", control)
    b = struct.iter_unpack("<H", candidate)
    for i, ((x,), (y,)) in enumerate(zip(a, b, strict=True)):
        if x != y:
            return i, x, y
    raise ValueError("unchanged coding probabilities")


def terminated(n, counts):
    need(n > 1 and counts == f"{BITS} {n - 1}\n".encode(), "not one flush byte")
    return n - 5831


def verify_arm(dest, mounts, donor, old):
    arm, mode = dest.name.split("-")
    mute = arm == "mute"
    control = TRIAL / "control-encode"
    enc = TRIAL / (arm + "-encode")
    grid = (dest / "grid").read_bytes()
    need(len(grid) == 2 * BITS, "missing coding events")
    result = check_input((dest / "audit").read_bytes(), mute, (control / "audit").read_bytes())
    events, first, eligible, changes = map(int, (dest / "stats").read_text().split())
    need(events == BITS and 0 <= first < events and 0 < eligible <= events - first
         and changes == (eligible if mute else 0), "intervention counts")
    need(first == int((control / "stats").read_text().split()[1]), "different first bit")
    result.update(events=events, first_active=first, eligible=eligible, changes=changes)
    if mute:
        change = first_change((control / "grid").read_bytes(), grid)
        need(change[0] >= first, "probability changed before treatment")
        result.update(first_change=change)
    if mode == "decode":
        for f in ("grid", "audit", "stats"):
            need((dest / f).read_bytes() == (enc / f).read_bytes(), f"asymmetric {f}")
        sp.run(["cmp", dest / "restored", mounts["prefix"]], check=True)
        need((dest / "restored").read_bytes() == mounts["prefix"].read_bytes(), "inverse")
        result.update(compared=(dest / "restored").stat().st_size)
    else:
        body = (dest / "body").read_bytes()
        n = (dest / "body").stat().st_size
        counts = (dest / "counts").read_bytes()
        delta = terminated(n, counts)
        if not mute:
            check = compare_replay(donor, old, body, counts)
            need(check["pass"], "control drift")
            sp.run(["cmp", dest / "body", mounts["prefix"].parent / "repeat/body"], check=True)
            result.update(reference=check)
        need(delta == n - (control / "body").stat().st_size, "length disagreement")
        result.update(terminated=n, counts=counts.decode().strip(), delta=delta)
        (dest / "stream").write_bytes(diagnostic_stream(body))
    return result


def run(key, phase, registered, preparation):
    study.active(key)
    need(load(TRIAL / "preflight.json") == {"study": NAME, "plan_sha256": key.split(":")[1]},
         "preflight mismatch")
    need(registered <= preparation <= registered + 540 and preparation <= time.time(), "budget")
    probe()
    dest = TRIAL / phase
    previous = PHASES[:PHASES.index(phase)]
    for name in previous:
        root = TRIAL / name
        receipt = load(root / "receipt.json")
        need(receipt["key"] == key and receipt["patch"] == pin(PATCH), "recipe drift")
        for f, expected in receipt["files"].items():
            need(pin(root / f) == expected, f"changed {name}/{f}")
    dest.mkdir()  # Never relaunch a missing or interrupted measurement.
    start = time.time()
    if phase == "build":
        deadline = preparation + 420
    else:
        epoch = start if phase == "control-encode" else load(TRIAL / "control-encode/receipt.json")["start"]
        deadline = min(epoch + 720, registered + 1680)
    need(start + 245 < deadline, "insufficient phase reserve")
    _, common, _, donor, old = authenticate()
    if phase == "build":
        src = prepare(TRIAL, inputs())
        sp.run(["git", "apply", PATCH], cwd=src, check=True)
        mounts = {n: src / n for n in ("makefile", "src", "cpp_infer", "pgo_data")}
        argv, kind = MAKE, "build"
    else:
        arm, mode = phase.split("-")
        mounts = {k: common[k] for k in (".tfweights", ".dict")}
        mounts["codec"] = TRIAL / "build/cmix"
        if mode == "encode":
            mounts.update(header=common["header"], prefix=common["prefix"])
        else:
            mounts.update(stream=TRIAL / (arm + "-encode") / "stream")
        argv = ["./codec", mode] + (["mute"] if arm == "mute" else [])
        kind = "match-" + mode
    scope = Path("/sys/fs/cgroup") / Path("/proc/self/cgroup").read_text().strip().removeprefix("0::/")
    before = scratch_bytes(TRIAL)
    need(before + sum(LIMITS) + (32 << 20) < 5_000_000_000, "scratch cap")
    study.active(key)
    need(time.time() + 245 < deadline, "insufficient remaining time")
    cpu = cpu_stat(scope)
    info = supervise(dest, mounts, argv, 240, phase=kind)
    used = cpu_stat(scope)["usage_usec"] - cpu["usage_usec"]
    need(info["scope_peak"] < info["memory_max"] and int((scope / "memory.swap.peak").read_text()) == 0,
         "memory cap")
    if phase == "build":
        (dest / "cmix").chmod(0o500)
    else:
        info["checks"] = verify_arm(dest, common, donor, old)
    info.update(key=key, patch=pin(PATCH), start=start, end=time.time(), cpu_s=used / 1e6,
                argv=argv, mounts=sorted(mounts), allocated=scratch_bytes(TRIAL),
                files={p.name: pin(p) for p in sorted(dest.iterdir())})
    need(info["allocated"] + sum(LIMITS) < 5_000_000_000 and info["end"] < deadline, "budget")
    (dest / "receipt.json").write_text(json.dumps(info, indent=2) + "\n")
    print(phase, info["wall_s"], info["scope_peak"], info.get("checks", {}).get("first_change"))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
