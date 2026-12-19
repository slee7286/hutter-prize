"""Matched release weigh-in, starting from the retained label-enabled source."""

import os
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

from .core_packing import UPX
from .dictionary_repair import receipt, record
from .packed11 import loader11
from .repaired_pair import check_repaired_control, validate
from .weight_integration import W, assemble, meta, need, parts
from .weight_tables import SRC_PIN, sub


def run(old, prepared, asset):
    baseline = receipt("native-gate-baseline")
    check_repaired_control(baseline)
    obj = receipt("packed11-asset")
    weights = asset.read_bytes()
    need(
        obj["verdict"] == "integrate" and meta(weights) == obj["candidate"],
        "wrong asset",
    )
    originals = {}
    for name in ("cmix", "archive9"):
        b = (old / name).read_bytes()
        need(meta(b) == baseline[name], "wrong verified baseline")
        originals[name] = parts(b, name == "archive9")
        need(meta(originals[name][3]) == obj["control"], "unexpected old weights")
    out = Path(tempfile.mkdtemp(prefix="packed11-release-", dir=W))
    print(out, flush=True)
    src = out / "src"
    sp.run(
        ["git", "clone", "-q", "--no-hardlinks", prepared, src], check=True, timeout=60
    )
    need(
        sp.check_output(["git", "rev-parse", "HEAD"], cwd=src, text=True).strip()
        == SRC_PIN,
        "wrong sources",
    )
    diff = sp.check_output(["git", "diff", "HEAD", "--"], cwd=prepared)
    sp.run(["git", "apply", "-"], cwd=src, input=diff, check=True)
    (src / "pgo_data").mkdir()
    shutil.copyfile(
        prepared / "pgo_data/default.profdata", src / "pgo_data/default.profdata"
    )
    usr = W / "sysroot/usr"
    env = dict(
        os.environ,
        PATH=f"{usr}/bin:{os.environ['PATH']}",
        LD_LIBRARY_PATH=f"{usr}/lib/x86_64-linux-gnu:{usr}/lib/llvm-17/lib",
    )
    for arm in ["control", "candidate"]:
        if arm == "candidate":
            loader = src / "cpp_infer/src/weights_io_compressed.cpp"
            loader.write_text(loader11(loader.read_text()))
            dispatch = src / "cpp_infer/src/opt/arena_build.cpp"
            dispatch.write_text(sub(dispatch.read_text(), "FX2TFT01", "FX2TFT11"))
        with (out / (arm + ".log")).open("wb") as log:
            sp.run(
                [
                    "make",
                    "-j1",
                    "CFLAGS_DEFINES=-DSEED=923 -DUPDATE_LIMIT=3000 -include stdint.h",
                    "prof_use",
                ],
                cwd=src,
                env=env,
                stdout=log,
                stderr=sp.STDOUT,
                check=True,
                timeout=240,
            )
        packed = out / (arm + ".core")
        sp.run(
            [UPX, "-q", "-9", "--lzma", "-o", packed, src / "cmix"],
            check=True,
            timeout=60,
            stdout=sp.DEVNULL,
        )
        sp.run([UPX, "-q", "-t", packed], check=True, timeout=60, stdout=sp.DEVNULL)
        core = packed.read_bytes()
        if arm == "control":
            need(all(v[0] == core for v in originals.values()), "control core drift")
    for name, (_, d, o, _, p, n) in originals.items():
        fields = (core, d, o, weights, p, n)
        exe = out / name
        exe.write_bytes(assemble(*fields))
        exe.chmod(0o755)
        need(parts(exe.read_bytes(), name == "archive9") == fields, "release readback")
    r = validate(out)
    saving = baseline["total"] - r["total"]
    inc = 2 * (len(core) - len(originals["cmix"][0]))
    need(saving == 2 * obj["model_saving_each"] - inc, "pair accounting")
    record(
        out,
        "release.json",
        {
            "checks": r,
            "control_core_exact": True,
            "control_core": meta(originals["cmix"][0]),
            "candidate_core": meta(core),
            "packed_code_growth_both": inc,
            "weight_saving_both": 2 * obj["model_saving_each"],
            "baseline": baseline["total"],
            "pair_saving": saving,
            "verdict": "keep"
            if saving > 0 and r["verdict"] == "baseline"
            else "reject",
        },
    )


if __name__ == "__main__":
    run(*(Path(arg).resolve() for arg in sys.argv[1:]))
