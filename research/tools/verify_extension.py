"""Read-only cross-check of the extension captures, not a codec entry point."""

import json
import sys
from pathlib import Path

from .continuous_replay import PATCH, PINS, load, pin, verify_capture
from .donor_extension import ENDS, ROW, check_body
from .encoder_control import HEADER
from .encoder_replay import GATE
from .packed11_requalify import LIMITS, authenticate, bounded_box, confirm_exit
from .supervised_encode import TRANSFER
from .weight_integration import ROOT, T, meta, need


def compare(decoded, encoded, raw, ends=ENDS):
    need(len(decoded) == len(encoded) == len(raw) * 8 * ROW.size == ends[-1] * 8 * ROW.size,
         "missing records")
    windows = []
    start = 0
    for end in ends:
        rows = slice(start * 8 * ROW.size, end * 8 * ROW.size)
        left, right = decoded[rows], encoded[rows]
        for i, (d, e) in enumerate(zip(ROW.iter_unpack(left), ROW.iter_unpack(right), strict=True),
                                   start * 8):
            expected = (raw[i // 8] >> (7 - i % 8)) & 1
            if d != e or d[0] != i or d[1] == 0 or d[2] != expected:
                raise ValueError(f"bit {i}: decode {d}, encode {e}, label {expected}")
        windows.append(dict(start_byte=start, end_byte=end, start_bit=start * 8,
                            records=(end - start) * 8, intermediate=meta(raw[start:end]),
                            aligned_rows=meta(left)))
        start = end
    return windows


def audit_direction(t, mode, mounts):
    dest = t / mode
    r = load(dest / "receipt.json")
    for name, expected in r["files"].items():
        need(pin(dest / name) == expected, name)
    need(r["inputs"] == {k: pin(p) for k, p in mounts.items()}, "input drift")
    cmd = load(dest / "command.json")
    expected = bounded_box(mounts)
    expected[1:1] = ["--json-status-fd", cmd[2]]
    gate = GATE.replace("os.execvp(", TRANSFER + "\nos.execvp(")
    expected += ["/usr/bin/python3", "-I", "-c", gate, "0", cmd[-3], "./codec", mode]
    need(cmd == expected, "wrong sandbox invocation")
    wait = load(dest / "wait.json")
    events = (dest / "child.status").read_bytes()
    need(confirm_exit(events, wait["exit"]) == r["child_pid"] and wait["pid"] == r["wrapper_pid"]
         and r["child_exit"] == r["wrapper_exit"] == 0, "failed exit")
    network = json.loads(events.splitlines()[0])["net-namespace"]
    state = json.loads((dest / "phase.log").read_bytes().splitlines()[0])
    need(state == r["isolation"] and state["network"] == f"net:[{network}]" != cmd[-3]
         and state["cpu"] == [0] and not state["home"] and state["uid"] != 0
         and state["interfaces"] == ["lo"], "isolation")
    need(round(wait["wall_s"], 3) == r["wall_s"] and 0 < wait["wall_s"] <= r["timeout"] <= 240,
         "wall time")
    need((r["cpu_after"]["usage_usec"] - r["cpu_before"]["usage_usec"]) / 1e6 == r["cpu_s"] > 0,
         "CPU time")
    need(r["swap_max"] == r["swap_peak"] == 0 and 0 < r["scope_peak"] < r["memory_max"] == 8500 << 20,
         "memory")
    samples = load(dest / "allocations.json")
    need(len(samples) == r["samples"] and list(LIMITS) == r["scratch_caps"]
         and max(w + s for _, w, s in samples) == r["scratch_sample_max"]
         and max(r["trial_allocated_before"], r["trial_allocated_after"]) + sum(LIMITS) < 5_000_000_000,
         "scratch")
    for k, v in verify_capture(dest, mounts, mode).items():
        need(r[k] == v, k)
    return r


def audit(t):
    source = load(PINS)
    identity = load(t / "preflight.json")
    need(all(source[k] == identity[k] for k in ("study", "plan_sha256")), "study")
    pins = source["observations"]
    _, old, archive, donor, _ = authenticate()
    binary = t / "build/cmix"
    build = load(t / "build/receipt.json")
    need(pin(binary) == build["files"]["cmix"] and pin(PATCH) == build["patch"], "build")
    common = {k: old[k] for k in (".dict", ".tfweights")}
    common.update(codec=binary, native=old["prefix"], prior=ROOT / pins["prior_grid_path"])
    need(pin(common["prior"]) == pins["window"]["trace"] and pin(common["native"]) ==
         pins["window"]["reference"], "prefix controls")
    need((t / "stream").read_bytes() == donor, "wrong donor")
    history = t / "decode/restored"
    d = audit_direction(t, "decode", dict(common, stream=t / "stream"))
    e = audit_direction(t, "encode", dict(common, header=old["header"], history=history))
    for phase in (build, d, e):
        need(all(phase[k] == v for k, v in identity.items()), "phase identity")
    need(build["completed"] < d["start"] < d["completed"] < e["start"] < e["completed"]
         and e["completed"] - d["start"] < 480, "phase sequence")
    spans = compare((t / "decode/records").read_bytes(), (t / "encode/records").read_bytes(),
                    history.read_bytes())
    need(d["counts"] == [n + 4 for n in e["counts"]], "lookahead")
    settled = (t / "encode/body").read_bytes()
    required = d["counts"][2]
    check_body(donor, settled, required)
    offset = archive.stat().st_size - T.size - len(donor)
    need(offset == pins["payload_offset"], "payload offset")
    with archive.open("rb") as f:
        f.seek(offset)
        need(f.read(len(HEADER)) == HEADER and f.read(len(settled)) == settled, "direct archive read")
    flip = required - 1
    need(flip > d["counts"][0], "not beyond prefix")
    altered = bytearray(donor)
    altered[len(HEADER) + flip] ^= 1
    try:
        check_body(altered, settled, required)
    except ValueError as error:
        rejected = str(error)
        need(rejected.startswith(f"body offset {flip}:"), "wrong negative control")
    else:
        raise ValueError("accepted changed donor byte")
    return dict(spans=spans, aligned_later=sum(w["records"] for w in spans[1:3]),
                decoder_body_end=d["counts"], encoder_body_end=e["counts"],
                archive_body_offset=offset + len(HEADER), required=required, compared=len(settled),
                beyond_required=len(settled) - required, rejected=rejected)


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]).resolve()), indent=2))
