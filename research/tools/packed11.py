"""Pack only the static probability side section; leave range bytes untouched."""

import struct
import subprocess as sp
import tempfile
from pathlib import Path

from .dictionary_repair import receipt, record
from .weight_integration import W, meta, need, sandbox, sha
from .weight_tables import BUILD, FIX, FLAGS, TOOLS, sub, variant


def pack_values(values):
    bits = 0
    buf = 0
    result = bytearray()
    for v in values:
        need(0 < v < 2048, "invalid probability")
        buf |= v << bits
        bits += 11
        while bits >= 8:
            result.append(buf & 255)
            buf >>= 8
            bits -= 8
    if bits:
        result.append(buf)
    return bytes(result)


def unpack_values(data, n):
    need(len(data) == (11 * n + 7) // 8, "wrong length")
    all_bits = int.from_bytes(data, "little")
    need(not all_bits >> (11 * n), "nonzero padding")
    return [(all_bits >> (11 * i)) & 2047 for i in range(n)]


def loader11(src):
    src = sub(src, "FX2TFT01", "FX2TFT11")
    src = sub(
        src,
        "Reader side{r.p, n_side, path};",
        "Reader side{r.p, n_side, path};\n  unsigned buf=0, bits=0;",
    )
    src = sub(
        src,
        """uint8_t lo = side.u8();
          p[j] = uint16_t(lo | (unsigned(side.u8()) << 8));""",
        """while (bits < 11) { buf |= unsigned(side.u8()) << bits; bits += 8; }
          p[j] = uint16_t(buf & 2047); buf >>= 11; bits -= 11;""",
    )
    return sub(src, "if (side.left)", "if (side.left || buf)")


def asset():
    ref = receipt("transformer-weight-tables-result")
    old = (BUILD / "static.bin").read_bytes()
    need(sha(old) == ref["candidate_sha256"], "wrong complete weight file")
    n, size = struct.unpack_from("<II", old, 8)
    need(old[:8] == b"FX2TFT01" and n == 434 and size == 111 * 14 * 2, "wrong layout")
    values = list(struct.unpack_from("<1554H", old, 16))
    data = pack_values(values)
    need(unpack_values(data, len(values)) == values, "table mismatch")
    new = b"FX2TFT11" + struct.pack("<II", n, len(data)) + data + old[16 + size :]
    out = Path(tempfile.mkdtemp(prefix="packed11-", dir=W))
    print(out, flush=True)
    packed = out / "packed.bin"
    packed.write_bytes(new)
    on_disk = packed.read_bytes()
    need(
        on_disk == new and on_disk[16 + len(data) :] == old[16 + size :],
        "range stream mismatch",
    )
    src = variant((FIX / "weights_io_compressed.cpp").read_text(), "tables")
    dumps = []
    for name, unit, model in [
        ("control", src, BUILD / "static.bin"),
        ("candidate", loader11(src), packed),
    ]:
        cpp = out / (name + ".cpp")
        cpp.write_text(unit)
        exe = out / name
        sp.run(
            [
                "g++",
                *FLAGS,
                "-I",
                FIX,
                cpp,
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
        cmd = sandbox(work, {"reader": exe, "weights": model})
        dumps.append(sp.check_output([*cmd, "./reader", "weights"], timeout=60))
    need(
        sha(dumps[0]) == ref["canonical_dump_sha256"]
        and struct.unpack_from("<I", dumps[0])[0] == n,
        "unverified tensor control",
    )
    exact = dumps[0] == dumps[1]
    record(
        out,
        "asset.json",
        {
            "control": meta(old),
            "candidate": meta(on_disk),
            "probabilities": len(values),
            "min": min(values),
            "max": max(values),
            "table_bytes_old": size,
            "table_bytes_new": len(data),
            "tables_exact": True,
            "range_stream": meta(old[16 + size :]),
            "range_identical": True,
            "control_dump": meta(dumps[0]),
            "candidate_dump": meta(dumps[1]),
            "tensors": n,
            "exact": exact,
            "model_saving_each": len(old) - len(on_disk),
            "verdict": "integrate" if exact and len(on_disk) < len(old) else "reject",
        },
    )


if __name__ == "__main__":
    asset()
