"""Whole-model controls for the fixed previous-zero comparison. No release build."""

import math
import struct

from .packed11 import pack_values
from .weight_integration import meta, need
from .weight_tables import sub


def instrument(source, encoding):
    """Check the binary stream strictly, logging physical order before map insertion."""
    marker = "struct BinDecoder {"
    need(source.count(marker) == 1, "unknown reader")
    head, body = source.split(marker)
    end = "}  // namespace\n\nWeightsFile WeightsFile::load_compressed"
    body, tail = body.split(end)
    body = sub(body, "return p < end ? *p++ : 0;",
               'if (p == end) die("truncated binary stream"); return *p++;')
    body = sub(body, "BinDecoder dec(r.p, r.left);",
               'if (r.left < 5 || r.p[0]) die("bad initial cache");\n  BinDecoder dec(r.p, r.left);')
    # Include outstanding carry bytes, not the initial cache byte. On the
    # decoder side the initial five-byte preload is not charged per tensor.
    position = ("trial::enc.bytes.size() + trial::enc.pending - 1" if encoding
                else "size_t(dec.p - r.p - 5)")
    insert = "if (!wf.tensors.emplace"
    body = sub(body, insert,
               'std::fprintf(stderr, "%s\\t%u\\t%zu\\n", name.c_str(), unsigned(encoding), '
               + position + ");\n    " + insert)
    body = sub(body, "return wf;",
               'if (dec.p != dec.end || dec.code != 0) die("bad stream end");\n  return wf;')
    return head + marker + body + end + tail


def repack(raw):
    need(len(raw) >= 16 and raw[:8] == b"FX2TFT01", "bad table file")
    count, side = struct.unpack_from("<II", raw, 8)
    need(0 < side <= len(raw) - 21 and side % 2 == 0, "bad side length")
    table = pack_values(struct.unpack_from(f"<{side // 2}H", raw, 16))
    return struct.pack("<8sII", b"FX2TFT11", count, len(table)) + table + raw[16 + side:]


def trace(raw, stream_bytes, tensors=434):
    """Read tensor-end counters independently of the coder; return deltas."""
    rows = []
    previous = 0
    seen = set()
    for line in raw.decode("ascii").splitlines():
        name, kind, end = line.split("\t")
        offset = int(end)
        need(name and name not in seen and int(kind) in range(6), "bad tensor entry")
        need(previous <= offset <= stream_bytes, "bad tensor boundary")
        seen.add(name)
        rows.append((name, int(kind), offset - previous))
        previous = offset
    need(len(rows) == tensors and previous == stream_bytes, "incomplete tensor trace")
    return rows


def compare_dump(reference, decoded, names, counts=(434, 111, 5_868_864)):
    """Parse the independent canonical dump, then require exact bytes and a live guard."""
    pos = 0

    def take(n):
        nonlocal pos
        need(n <= len(reference) - pos, "short canonical dump")
        pos += n
        return reference[pos - n:pos]

    def u32():
        return struct.unpack("<I", take(4))[0]

    tensors = u32()
    need(tensors == len(names) == len(set(names)), "wrong name count")
    matrices = symbols = 0
    first = None
    for name in sorted(names):
        need(take(u32()) == name.encode("ascii"), "wrong tensor name")
        dtype = take(1)[0]
        rank = u32()
        need(dtype < 4 and rank <= 8, "invalid type or rank")
        shape = [u32() for _ in range(rank)]
        n = u32()
        need(n == math.prod(shape) * (1, 2, 4, 4)[dtype], "bad tensor shape")
        if dtype == 0:
            need(rank == 2 and n > 0, "bad quantized matrix")
            if first is None:
                first = pos
            matrices += 1
            symbols += n
            need(all(x <= 7 or x >= 249 for x in set(take(n))), "invalid weight")
        else:
            take(n)
    need(pos == len(reference) and (tensors, matrices, symbols) == counts, "wrong population")
    if first is None:
        raise ValueError("missing weight")

    def check(data):
        need(reference == data, "tensor bytes differ")

    check(decoded)
    changed = bytearray(decoded)
    changed[first] = int(changed[first] == 0)  # another legal INT4, not a framing error
    try:
        check(changed)
    except ValueError:
        return {"dump": meta(decoded), "mutation_offset": first, "detected": True,
                "tensors": tensors, "matrices": matrices, "weights": symbols}
    raise ValueError("missed changed symbol")
