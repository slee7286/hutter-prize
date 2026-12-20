"""One bounded direction at a time. The encoder sandbox never sees donor bytes."""

import json
import subprocess as sp
import sys
import time
from pathlib import Path

from . import study
from .donor_extension import ENDS, ROW, check_body, replay
from .encoder_control import inputs, probe
from .encoder_replay import MAKE, prepare, scratch_bytes
from .packed11_requalify import LIMITS, authenticate
from .supervised_encode import supervise
from .weight_integration import ROOT, W, meta, need

NAME = "continuous-donor-extension-gate"
PATCH = Path(__file__).with_name("donor-extension.patch")
PINS = ROOT / "research/experiments" / (NAME + "-inputs.json")


def check_counts(text, settled, mode):
    need(mode in ("decode", "encode"), "unknown direction")
    rows = [list(map(int, line.split())) for line in text.splitlines()]
    counts = [n + (4 if mode == "decode" else 0) for n in settled]
    need(rows == [[n, v] for n, v in zip(ENDS, counts, strict=True)], "logical offsets")
    return counts


def pin(path):
    return meta(path.read_bytes())


def load(path):
    return json.loads(path.read_bytes())


def build_inputs(t, pins):
    fresh = inputs()
    expected = pins["inputs"]
    need(fresh == dict(expected, pair=str(ROOT / expected["pair"])), "release drift")
    need(MAKE == pins["build_command"], "build command")
    src = prepare(t, fresh)
    for name, expected in pins["coder_files"].items():
        need(pin(src / name) == expected, name)
    sp.run(["git", "apply", "--unidiff-zero", PATCH], cwd=src, check=True)
    return {n: src / n for n in ("makefile", "src", "cpp_infer", "pgo_data")}


def codec_inputs(t, pins, mode):
    _, common, _, donor, _ = authenticate()
    program = t / "build/cmix"
    build = load(t / "build/receipt.json")
    need(pin(program) == build["files"]["cmix"] and pin(PATCH) == build["patch"], "build drift")
    native = common["prefix"]
    prior = ROOT / pins["prior_grid_path"]
    need(pin(native) == pins["window"]["reference"] and pin(prior) == pins["window"]["trace"],
         "prefix references")
    mounts = {k: common[k] for k in (".dict", ".tfweights")}
    mounts.update(codec=program, native=native, prior=prior)
    if mode == "decode":
        stream = t / "stream"
        with stream.open("xb") as f:
            f.write(donor)
        need(pin(stream) == pins["inputs"]["payload"], "donor drift")
        mounts.update(stream=stream)
    else:
        history = t / "decode/restored"
        capture = load(t / "decode/receipt.json")
        need(pin(history) == capture["files"]["restored"] and history.stat().st_size == ENDS[-1],
             "history drift")
        mounts.update(header=common["header"], history=history)
    return mounts


def cpu_stat(scope):
    # A wrapper's RUSAGE_CHILDREN can miss Bubblewrap's namespace child.
    return {k: int(v) for k, v in (line.split() for line in (scope / "cpu.stat").read_text().splitlines())}


def measure(dest, mounts, mode, deadline):
    build = mode == "build"
    argv = MAKE if build else ["./codec", mode]
    phase = mode if build else "extend-" + mode
    group = Path("/proc/self/cgroup").read_text().strip().removeprefix("0::/")
    scope = Path("/sys/fs/cgroup") / group
    before = scratch_bytes(dest.parent)
    need(before + sum(LIMITS) + (32 << 20) < 5_000_000_000, "scratch")
    timeout = min(240, deadline - time.time() - 5)
    need(timeout > 0, "time cap")
    old = cpu_stat(scope)
    start = time.time()
    info = supervise(dest, mounts, argv, timeout, phase=phase)
    new = cpu_stat(scope)
    delta = {k: (new[k] - old[k]) / 1e6 for k in ("usage_usec", "user_usec", "system_usec")}
    info.update(start=start, argv=argv, mounts=sorted(mounts), timeout=timeout,
                cpu_before=old, cpu_after=new, cpu_s=delta["usage_usec"],
                cpu_user_s=delta["user_usec"], cpu_system_s=delta["system_usec"],
                swap_peak=int((scope / "memory.swap.peak").read_text()),
                trial_allocated_before=before, trial_allocated_after=scratch_bytes(dest.parent),
                files={p.name: pin(p) for p in sorted(dest.iterdir())}, patch=pin(PATCH))
    need(info["swap_peak"] == 0 and info["scope_peak"] < info["memory_max"], "memory cap")
    need(info["trial_allocated_after"] + sum(LIMITS) < 5_000_000_000, "scratch cap")
    return info


def verify_capture(dest, mounts, mode):
    raw = (dest / "restored" if mode == "decode" else mounts["history"]).read_bytes()
    records = (dest / "records").read_bytes()
    body, marks = replay(records, raw, mounts["native"].read_bytes(), mounts["prior"].read_bytes())
    counts = check_counts((dest / "counts").read_bytes(), marks, mode)
    need(marks[0] == 5830, "prefix normalization count")
    if mode == "decode":
        check_body(mounts["stream"].read_bytes(), body, marks[0])
    else:
        need(body == (dest / "body").read_bytes(), "unexpected unfinalized output")
    return dict(processed=len(raw), records=len(records) // ROW.size, counts=counts,
                independently_settled=marks, reconstructed_body=meta(body))


def run(key, directory, mode, deadline):
    study.active(key)
    t = Path(directory).resolve()
    need(t.parent == W and t.name.startswith(NAME + "-"), "wrong trial")
    frozen = load(t / "preflight.json")
    need(key == NAME + ":" + frozen["plan_sha256"] and frozen["study"] == NAME, "wrong key")
    inputs_record = load(PINS)
    need(all(inputs_record[k] == v for k, v in frozen.items()), "pins")
    pins = inputs_record["observations"]
    need(probe()["cpu"] == [0] and 0 < deadline - time.time() <= 480, "scope or deadline")
    need(mode in ("build", "decode", "encode"), "unknown phase")
    dest = t / mode
    dest.mkdir()
    mounts = build_inputs(t, pins) if mode == "build" else codec_inputs(t, pins, mode)
    info = measure(dest, mounts, mode, deadline)
    if mode == "build":
        (dest / "cmix").chmod(0o500)
        info["sources"] = {f: pin(t / "src" / f) for f in pins["coder_files"]}
    else:
        info["inputs"] = {n: pin(p) for n, p in mounts.items()}
        info.update(verify_capture(dest, mounts, mode))
    info.update(frozen, completed=time.time())
    need(info["completed"] < deadline, "phase deadline")
    (dest / "receipt.json").write_text(json.dumps(info, indent=2) + "\n")
    print(mode, info["wall_s"], info["scope_peak"], info.get("counts"))


if __name__ == "__main__":
    run(*sys.argv[1:4], int(sys.argv[4]))
