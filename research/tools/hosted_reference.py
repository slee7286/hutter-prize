"""Qualify a fresh runner independently before tapping the unmodified archive."""

import json
import os
import sys
from pathlib import Path

from .dictionary_repair import receipt
from .repaired_pair import run_tap
from .weight_integration import ROOT, box, meta, need, parts


def collect(archive, out):
    out.mkdir()
    cpu = next(
        x.strip()
        for x in Path("/proc/cpuinfo").read_text().splitlines()
        if x.startswith("model name")
    )
    need(len(os.sched_getaffinity(0)) == 1, "one CPU required")
    manifest = {
        r[0]: {"bytes": int(r[1]), "sha256": r[2]}
        for r in (
            s.split("\t")
            for s in (ROOT / "research/tools/late-artifacts.tsv")
            .read_text()
            .splitlines()
        )
    }
    blob = archive.read_bytes()
    need(meta(blob) == manifest["t-fixed/archive9"], "wrong release")
    _, compressed, _, weights, payload, _ = parts(blob, True)
    need(
        meta(payload) == receipt("transformer-donor-prefix-result")["corpus_payload"],
        "wrong donor",
    )
    expected = manifest["lex/english.dic"]
    stream = out / "dictionary.stream"
    stream.write_bytes(compressed)
    files = {"archive9": archive}
    qual = box(
        out,
        "qualify",
        dict(files, stream=stream),
        ["./archive9", "-d", "stream", "decoded"],
    )
    q = meta((qual / "decoded").read_bytes())
    info = {
        "cpu": cpu,
        "archive": meta(blob),
        "payload": meta(payload),
        "qualification": q,
        "qualified": q == expected,
    }
    report = out / "receipt.json"
    report.write_text(json.dumps(info, indent=2) + "\n")
    need(q == expected, "independent shipped dictionary decode failed; stop")
    raw, work = run_tap(out, "normal", files, ".cmix.temp", ["./archive9"])
    need(
        meta((work / ".dict").read_bytes()) == expected
        and (work / ".ready4cmix_decomp").read_bytes() == payload
        and (work / ".tfweights").read_bytes() == weights,
        "unexpected native assets",
    )
    (out / "prefix.bin").write_bytes(raw)
    info.update(reference=meta(raw), stop="prefix_limit")
    report.write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    collect(*(Path(x).resolve() for x in sys.argv[1:]))
