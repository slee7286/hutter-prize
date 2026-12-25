"""Bounded packed11 phases. The requalification entry point only encodes."""

import json
import os
import socket
import stat
import subprocess as sp
import sys
import time
from contextlib import ExitStack
from pathlib import Path

from . import study
from .donor_prefix import WALL
from .encoder_control import HEADER, probe
from .encoder_replay import GATE, diagnostic_stream
from .packed11_requalify import (
    ENCODE,
    LIMITS,
    NAME,
    TRIAL,
    allocated,
    authenticate,
    bounded_box,
    compare_replay,
    confirm_exit,
)
from .weight_integration import ROOT, T, W, meta, need

# Send private directory handles out, not a writable host path in. The grader
# checks the mounts before allowing exec. Restore stdin and inherit no handles.
TRANSFER = """
with socket.socket(fileno=0) as channel:
    fds = [os.open(p, os.O_DIRECTORY) for p in ('/w', '/tmp')]
    socket.send_fds(channel, [b'R'], fds)
    if channel.recv(1) != b'G':
        sys.exit(125)
if os.open('/dev/null', os.O_RDONLY) != 0:
    sys.exit(125)
os.set_inheritable(0, True)
"""


def copy_output(directory, name, dest, limit):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(fd)
        need(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "invalid output")
        data = f.read(limit + 1)
        need(len(data) == info.st_size, "short output")
    (dest / name).write_bytes(data)


def outputs(phase):
    if phase == "build":
        return {"cmix": 1 << 20}
    if phase in ("match-encode", "match-decode"):
        limits = {"grid": 524288 * 2, "audit": 16 * 8 + 461 * 8, "stats": 128}
        if phase == "match-decode":
            return dict(limits, restored=65536)
        return dict(limits, counts=128, body=65536)
    if phase in ("extend-decode", "extend-encode"):
        from .donor_extension import ENDS, ROW

        n = ENDS[-1]
        limits = {"counts": 256, "records": n * 8 * ROW.size}
        if phase == "extend-decode":
            return dict(limits, restored=n)
        return dict(limits, body=3 * n)
    need(phase in ("encode", "trace"), "unknown phase")
    limits = {"counts": 128, "body": 65536}
    if phase == "trace":
        limits["trace"] = 524288 * 2
    return limits


def supervise(dest, mounts, argv, timeout, *, phase="encode"):
    limits = outputs(phase)
    info = probe()
    need(info["cpu"] == [0] and 0 < timeout <= WALL, "phase limits")
    group = Path("/proc/self/cgroup").read_text().strip().removeprefix("0::/")
    scope = Path("/sys/fs/cgroup") / group
    events_before = (scope / "memory.events").read_text()
    gate = GATE.replace("os.execvp(", TRANSFER + "\nos.execvp(")
    need(TRANSFER in gate, "gate changed")
    cmd = bounded_box(mounts)
    if phase == "build":
        # Keep the qualified toolchain but put objects and linker scratch on
        # the larger capped volume. Source and profile are read-only binds.
        pos = cmd.index("--remount-ro")
        cmd[pos:pos] = [
            "--ro-bind", str(W / "sysroot/usr"), "/llvm",
            "--setenv", "PATH", "/llvm/bin:/usr/bin",
            "--setenv", "LD_LIBRARY_PATH", "/llvm/lib/x86_64-linux-gnu:/llvm/lib/llvm-17/lib",
            "--setenv", "TMPDIR", "/w",
        ]
    cmd += [
        "/usr/bin/python3", "-I", "-c", gate, "0", os.readlink("/proc/self/ns/net"), *argv,
    ]
    status = dest / "child.status"
    parent, child = socket.socketpair()
    with parent, child, status.open("xb") as events, ExitStack() as handles:
        cmd[1:1] = ["--json-status-fd", str(events.fileno())]
        (dest / "command.json").write_text(json.dumps(cmd) + "\n")
        start = time.monotonic()
        log = bytearray()
        samples = []
        with sp.Popen(cmd, stdin=child.fileno(), stdout=sp.PIPE, stderr=sp.STDOUT,
                      pass_fds=(events.fileno(),), start_new_session=True) as proc:
            try:
                child.close()
                parent.settimeout(min(5, timeout))
                ready, fds, flags, _ = socket.recv_fds(parent, 1, 2)
                for fd in fds:
                    handles.callback(os.close, fd)
                need(ready == b"R" and len(fds) == 2 and not flags, "missing mount handles")
                need(tuple(allocated(fd)["capacity"] for fd in fds) == LIMITS, "wrong capacities")
                need(set(os.listdir(fds[0])) == set(mounts) and not os.listdir(fds[1]), "not fresh")
                if proc.stdout is None:
                    raise ValueError("no output pipe")
                output = proc.stdout.fileno()
                os.set_blocking(output, False)
                parent.sendall(b"G")
                while True:
                    elapsed = time.monotonic() - start
                    need(elapsed < timeout, "phase timeout")
                    used = [allocated(fd)["used"] for fd in fds]
                    samples.append([round(elapsed, 4), *used])
                    need(all(n < cap for n, cap in zip(used, LIMITS, strict=True)), "scratch limit")
                    try:
                        chunk = os.read(output, 65536)
                    except BlockingIOError:
                        chunk = None
                    if chunk:
                        log.extend(chunk)
                        need(len(log) < 1 << 20, "log limit")
                    elif chunk == b"" and proc.poll() is not None:
                        break
                    else:
                        time.sleep(min(0.05, timeout - elapsed))
            finally:
                if proc.poll() is None:
                    proc.kill()  # --die-with-parent propagates termination inside the sandbox.
                wrapper = proc.wait(timeout=5)
                wall = time.monotonic() - start
                wait = {"pid": proc.pid, "exit": wrapper, "wall_s": wall}
                (dest / "wait.json").write_text(json.dumps(wait))
                (dest / "phase.log").write_bytes(log)
                (dest / "allocations.json").write_text(json.dumps(samples))
        after = (scope / "memory.events").read_text()
        (dest / "memory.events").write_text(after)
        raw = status.read_bytes()
        pid = confirm_exit(raw, wrapper)
        need(after == events_before and wall <= timeout, "resource event")
        state = json.loads(log.splitlines()[0])
        net = json.loads(raw.splitlines()[0])["net-namespace"]
        need(state["network"] == f"net:[{net}]", "wrong network namespace")
        for name, limit in limits.items():
            copy_output(fds[0], name, dest, limit)
        return {
            "child_pid": pid, "child_exit": 0, "wrapper_pid": proc.pid, "wrapper_exit": wrapper,
            "wall_s": round(wall, 3), "isolation": state, "memory_max": info["memory_max"],
            "swap_max": info["swap_max"], "scope_peak": int((scope / "memory.peak").read_text()),
            "memory_events": after.splitlines(), "scratch_caps": LIMITS, "samples": len(samples),
            "scratch_sample_max": max(w + t for _, w, t in samples),
        }


def run(key, authorized_at):
    study.active(key)
    preflight = json.loads((TRIAL / "preflight.json").read_bytes())
    need(preflight == {"study": NAME, "plan_sha256": key.split(":")[1]}, "wrong trial")
    prior, mounts, archive, donor, old = authenticate()
    remain = authorized_at + 1200 - time.time()
    need(WALL + 10 < remain <= 1200, "study deadline")
    study.active(key)
    dest = TRIAL / "single-encode"
    dest.mkdir()  # Never reuse an interrupted attempt.
    start = {"key": key, "epoch": time.time(), "authorized_at": authorized_at}
    (dest / "start.json").write_text(json.dumps(start))
    report = supervise(dest, mounts, ENCODE, WALL)
    body = (dest / "body").read_bytes()
    old_dir = ROOT / prior["trial"]
    report["comparison"] = compare_replay(donor, old, body, (dest / "counts").read_bytes())
    if report["comparison"]["pass"]:
        offset = archive.stat().st_size - T.size - len(donor) + len(HEADER)
        sp.run(["cmp", "-n", "5830", "-i", f"{offset}:0", archive, dest / "body"], check=True)
        sp.run(["cmp", old_dir / "repeat/body", dest / "body"], check=True)
        reference = ROOT / "research/experiments/hosted-reference/prefix.bin"
        sp.run(["cmp", old_dir / "inverse/restored", reference], check=True)
        need(diagnostic_stream(body) == (old_dir / "stream").read_bytes(), "inverse binding")
        report["gnu_cmp"] = {"offset": offset, "settled": 5830, "flushed": 5831, "inverse": 65536}
    study.active(key)
    need(time.time() < authorized_at + 1200, "study deadline")
    report["files"] = {p.name: meta(p.read_bytes()) for p in sorted(dest.iterdir())}
    (dest / "measurement.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
