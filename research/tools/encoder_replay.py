"""One bounded packed11 diagnostic. Only the outside grader sees the donor."""

import json
import os
import shutil
import subprocess as sp
import sys
import time
from pathlib import Path

from . import study
from .donor_prefix import LIMIT, WALL, compare, published_assets
from .encoder_control import HEADER, build_inputs, compare_settled, inputs, probe
from .repaired_pair import native_reference
from .weight_integration import ROOT, W, meta, need, parts, sandbox

HARNESS = Path(__file__).with_name("encoder-control.patch")
MAKE = [
    "make", "-j1", "CFLAGS_DEFINES=-DSEED=923 -DUPDATE_LIMIT=3000 -include stdint.h",
    "prof_use",
]


def diagnostic_stream(body):
    return ((1 << 39) | LIMIT).to_bytes(5, "big") + HEADER[5:] + body


def check_captures(donor, first, second):
    matches = [
        compare_settled(donor, body, bits=bits, settled=count)
        for bits, count, body in (first, second)
    ]
    need(all(m["status"] != "incomplete" for m in matches), "incomplete control")
    need(first == second, "unstable control")
    result = {"matches": matches}
    if matches[0]["status"] == "differ":
        return result

    bits, count, body = first
    flipped = bytearray(donor)
    flipped[len(HEADER) + count - 1] ^= 1
    result["flipped"] = compare_settled(flipped, body, bits=bits, settled=count)
    result["truncated"] = compare_settled(donor, body[:-1], bits=bits, settled=count)
    need(
        result["flipped"] == {
            "status": "differ",
            "offset": count - 1,
            "donor": body[count - 1] ^ 1,
            "actual": body[count - 1],
        }
        and result["truncated"] == {"status": "incomplete"},
        "negative controls failed",
    )
    return result


def prepare(trial, pins):
    retained = Path(pins["pair"]) / "src"
    src = trial / "src"
    sp.run(
        ["git", "clone", "-q", "--local", "--no-hardlinks", retained, src],
        check=True, timeout=60,
    )
    need(not sp.check_output(["git", "status", "--porcelain"], cwd=src), "dirty clone")
    diff = sp.check_output(
        ["git", "-c", "color.ui=never", "diff", "--no-ext-diff", "--no-textconv",
         "--no-renames", "--binary", "--full-index", "HEAD", "--"], cwd=retained,
    )
    need(meta(diff) == pins["build"]["patch"], "wrong retained diff")
    (trial / "retained.patch").write_bytes(diff)
    sp.run(["git", "apply", "-"], input=diff, cwd=src, check=True)
    (src / "pgo_data").mkdir()
    profile = "pgo_data/default.profdata"
    shutil.copyfile(retained / profile, src / profile)
    need(build_inputs(src) == pins["build"], "clone differs from preflight")
    shutil.copyfile(HARNESS, trial / HARNESS.name)
    sp.run(["git", "apply", "--recount", trial / HARNESS.name], cwd=src, check=True)
    return src


# Check the actual namespace immediately before replacing the probe with the program.
GATE = """
import json, os, socket, sys
state = dict(cpu=sorted(os.sched_getaffinity(0)), uid=os.geteuid(),
             network=os.readlink('/proc/self/ns/net'),
             interfaces=[s for _, s in socket.if_nameindex()],
             home=os.path.exists('/home') or bool(os.getenv('HOME')))
print(json.dumps(state), flush=True)
if (state['cpu'] != [int(sys.argv[1])] or not state['uid'] or state['home'] or
        state['network'] == sys.argv[2] or state['interfaces'] != ['lo']):
    sys.exit(125)
os.execvp(sys.argv[3], sys.argv[3:])
"""


def scratch_bytes(trial):
    # PPMd seeks to 14000 MiB, writes one byte and mmaps the sparse file.
    # Budget allocated blocks, not the virtual length of untouched holes.
    return int(sp.check_output(["du", "-sB1", trial]).split()[0])


def phase(trial, label, work, mounts, argv):
    info = probe()  # Read the actual cgroup caps and exercise an empty box.
    cmd = sandbox(work, mounts)
    if label == "build":
        cmd += [
            "--ro-bind", str(W / "sysroot/usr"), "/llvm",
            "--setenv", "PATH", "/llvm/bin:/usr/bin",
            "--setenv", "LD_LIBRARY_PATH", "/llvm/lib/x86_64-linux-gnu:/llvm/lib/llvm-17/lib",
        ]
    cmd += ["/usr/bin/python3", "-I", "-c", GATE, str(info["cpu"][0]),
            os.readlink("/proc/self/ns/net"), *argv]
    log = trial / (label + ".log")
    status = trial / (label + ".status")
    peak = scratch_bytes(trial)
    need(peak < 5_000_000_000, "scratch budget exceeded")
    with log.open("xb") as output, status.open("xb") as events:
        fd = events.fileno()
        cmd[1:1] = ["--json-status-fd", str(fd)]
        (trial / (label + ".argv")).write_text(json.dumps(cmd) + "\n")
        start = time.monotonic()
        # Supervise Bubblewrap directly. A separate timeout process can form its
        # own process group, leaving the codec running if the timer is killed.
        with sp.Popen(cmd, stdin=sp.DEVNULL, stdout=output, stderr=sp.STDOUT,
                      pass_fds=(fd,), start_new_session=True) as run:
            try:
                while True:
                    left = start + WALL - time.monotonic()
                    need(left > 0, f"{label} timeout")
                    try:
                        run.wait(timeout=min(0.5, left))
                        break
                    except sp.TimeoutExpired:
                        peak = max(peak, scratch_bytes(trial))
                        need(peak < 5_000_000_000, "scratch budget exceeded")
            finally:
                if run.poll() is None:
                    os.killpg(run.pid, 9)
    wall = time.monotonic() - start
    need(run.returncode == 0, f"{label} exit {run.returncode}; inspect {log}")
    events_log = [json.loads(line) for line in status.read_bytes().splitlines()]
    need(events_log[-1].get("exit-code") == 0 and wall <= WALL, "invalid phase exit")
    with log.open("rb") as f:
        state = json.loads(f.readline())
    group = Path("/proc/self/cgroup").read_text().strip().removeprefix("0::/")
    scope_peak = int((Path("/sys/fs/cgroup") / group / "memory.peak").read_text())
    disk = scratch_bytes(trial)
    need(disk < 5_000_000_000, "scratch budget exceeded")
    row = dict(
        argv=argv, inputs=sorted(mounts), exit=events_log[-1]["exit-code"],
        wrapper_exit=run.returncode, wall_s=round(wall, 3), scope_peak=scope_peak,
        scratch_sample_max=max(disk, peak), isolation=state,
        memory_max=info["memory_max"], swap_max=info["swap_max"],
    )
    (trial / (label + ".json")).write_text(json.dumps(row, indent=2) + "\n")
    print(label, row, flush=True)
    return row


def run(trial, key):
    start = time.monotonic()
    need(trial.parent == W and trial.name.startswith("encoder-control-"), "wrong trial")
    need({p.name for p in trial.iterdir()} == {"preflight.json"}, "not a fresh trial")
    frozen = json.loads((trial / "preflight.json").read_bytes())
    need(
        frozen["study"] == "encoder-control"
        and key == frozen["study"] + ":" + frozen["plan_sha256"], "wrong preflight",
    )
    study.active(key)
    pins = frozen["inputs"]
    need(sorted(os.sched_getaffinity(0)) == frozen["probe"]["cpu"], "wrong CPU")
    need(probe()["memory_max"] == frozen["probe"]["memory_max"], "scope drift")
    need(pins == inputs(), "inputs changed after preflight")
    need(shutil.disk_usage(trial).free >= 5_000_000_000, "insufficient scratch")
    src = prepare(trial, pins)
    phases = {"build": phase(trial, "build", src, {}, MAKE)}
    binary = src / "cmix"
    program = meta(binary.read_bytes())
    weights = parts((Path(pins["pair"]) / "cmix").read_bytes(), False)[3]
    dictionary = ROOT / "build/weight-research-src/dictionary/english.dic"
    prefix = native_reference()
    need(
        meta(weights) == pins["weights"] and meta(dictionary.read_bytes()) == pins["dictionary"]
        and meta(prefix) == pins["prefix"], "asset drift",
    )
    (trial / "weights").write_bytes(weights)
    (trial / "prefix").write_bytes(prefix)
    (trial / "header").write_bytes(HEADER)
    common = {"codec": binary, ".tfweights": trial / "weights", ".dict": dictionary}
    enc = dict(common, header=trial / "header", prefix=trial / "prefix")
    captures = []
    for label in ("first", "repeat"):
        work = trial / label
        work.mkdir()
        row = phase(trial, label, work, enc, ["./codec", "encode"])
        bits, count = map(int, (work / "counts").read_text().split())
        body = (work / "body").read_bytes()
        row.update(bits=bits, settled=count, body=meta(body), termination=len(body)-count)
        phases[label] = row
        captures.append((bits, count, body))

    # The published t-fixed archive, not a stream generated by this build.
    archive = (ROOT / "build/late/t-fixed/archive9").read_bytes()
    need(meta(archive) == published_assets()["t-fixed/archive9"], "wrong original")
    donor = parts(archive, True)[4]
    need(meta(donor) == pins["payload"], "wrong donor payload")
    checks = check_captures(donor, *captures)
    stream = diagnostic_stream(captures[0][2])
    (trial / "stream").write_bytes(stream)
    work = trial / "inverse"
    work.mkdir()
    dec = dict(common, stream=trial / "stream")
    row = phase(trial, "inverse", work, dec, ["./codec", "decode"])
    restored = (work / "restored").read_bytes()
    row.update(restored=meta(restored), comparison=compare(prefix, restored))
    phases["inverse"] = row
    need(program == meta(binary.read_bytes()), "diagnostic changed")
    study.active(key)
    report = dict(
        phases=phases, binary=program, harness=meta((trial / HARNESS.name).read_bytes()),
        donor=meta(donor), checks=checks, stream=meta(stream),
        header_hex=stream[:len(HEADER)].hex(), elapsed_s=round(time.monotonic()-start, 3),
    )
    (trial / "measurement.json").write_text(json.dumps(report, indent=2) + "\n")
    print(checks, row["comparison"])


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), sys.argv[2])
