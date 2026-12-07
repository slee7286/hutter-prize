"""One midpoint per int4 tensor, using the pinned estimator and range coder."""

import struct
import subprocess as sp
import sys
import tempfile
from pathlib import Path

from .dictionary_repair import receipt, record
from .packed11 import loader11, pack_values, unpack_values
from .weight_integration import W, meta, need, sandbox, sha
from .weight_tables import BUILD, FIX, FLAGS, TOOLS, WEIGHTS, sub, variant


def split_loader(text):
    text = sub(text, "FX2TFT11", "FX2TFH11")
    text = sub(
        text,
        "uint16_t p[15]{};",
        "for (unsigned half=0; half<2; ++half) {\n        uint16_t p[15]{};",
    )
    text = sub(
        text,
        "for (size_t k=0; k<numel; ++k)",
        "for (size_t k=half ? numel/2 : 0, end=half ? numel : numel/2; k<end; ++k)",
    )
    return sub(
        text,
        "out[k]=int8_t(int(node)-16-7);",
        "out[k]=int8_t(int(node)-16-7);\n        }",
    )


def main(control):
    prior = receipt("packed11-asset")
    old = control.read_bytes()
    origin = BUILD / "v2.bin"
    need(
        meta(old) == prior["candidate"] and sha(origin.read_bytes()) == WEIGHTS,
        "unverified weights",
    )
    out = Path(tempfile.mkdtemp(prefix="split11-", dir=W))
    print(out, flush=True)
    src = (FIX / "weights_io_compressed.cpp").read_text()

    def invoke(name, text, weights, recode=False):
        unit = out / (name + ".cpp")
        unit.write_text(text)
        exe = out / name
        sp.run(
            [
                "g++",
                *FLAGS,
                *(["-DRECODE"] if recode else []),
                "-I",
                FIX,
                "-I",
                TOOLS,
                unit,
                FIX / "weights_io.cpp",
                TOOLS / "main.cpp",
                "-o",
                exe,
            ],
            check=True,
            timeout=60,
        )
        work = out / (name + "-work")
        work.mkdir()
        cmd = sandbox(work, {"exe": exe, "weights": weights})
        return sp.check_output(
            [*cmd, "./exe", "weights", *(["tables"] if recode else [])], timeout=90
        )

    encoder = sub(
        variant(src, "recode"),
        "trial::emit_tensor(out, numel);",
        "trial::emit_tensor(out, numel/2); trial::emit_tensor(out+numel/2, numel-numel/2);",
    )
    tmp = invoke("encoder", encoder, origin, True)
    n, side = struct.unpack_from("<II", tmp, 8)
    need(
        tmp[:8] == b"FX2TFT01" and n == 434 and side == 222 * 14 * 2,
        "wrong recoder framing",
    )
    vals = list(struct.unpack_from("<3108H", tmp, 16))
    data = pack_values(vals)
    need(unpack_values(data, len(vals)) == vals, "side round trip failed")
    stream = tmp[16 + side :]
    new = out / "weights.bin"
    new.write_bytes(b"FX2TFH11" + struct.pack("<II", n, len(data)) + data + stream)
    reader = loader11(variant(src, "tables"))
    gold = invoke("control", reader, control)
    need(
        meta(gold) == prior["candidate_dump"]
        and struct.unpack_from("<I", gold)[0] == n,
        "bad control dump",
    )
    dump = invoke("candidate", split_loader(reader), new)
    exact = gold == dump
    saving = len(old) - new.stat().st_size
    record(
        out,
        "asset.json",
        {
            "control": meta(old),
            "candidate": meta(new.read_bytes()),
            "tables": 222,
            "side_bytes": len(data),
            "framing_bytes": 16,
            "range_bytes": len(stream),
            "range_saving": prior["range_stream"]["bytes"] - len(stream),
            "extra_side_bytes": len(data) - prior["table_bytes_new"],
            "control_dump": meta(gold),
            "candidate_dump": meta(dump),
            "tensors": n,
            "exact": exact,
            "model_saving_each": saving,
            "verdict": "integrate" if exact and saving > 0 else "reject",
        },
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
