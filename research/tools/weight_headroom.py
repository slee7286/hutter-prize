"""Static histogram screen on a canonical dump. No model or codec execution."""

import json
import math
import struct
from collections import Counter
from io import BytesIO

from .dictionary_repair import receipt
from .research_status import TARGET, audit
from .weight_integration import meta, need
from .weight_tables import BUILD


def ideal_bits(group):
    n = len(group)
    return math.fsum(c * math.log2(n / c) for c in Counter(group).values())


def costs(data, rows, cols):
    need(rows > 0 and cols > 0 and len(data) == rows * cols, "bad matrix shape")
    # int8 -7..7 stored in two's complement. Histogram labels need no conversion.
    need(all(x <= 7 or x >= 249 for x in set(data)), "not quantized weights")
    mid = len(data) // 2
    return {
        "tensor": (ideal_bits(data), 1),
        "halves": (ideal_bits(data[:mid]) + ideal_bits(data[mid:]), 2),
        "rows": (
            math.fsum(
                ideal_bits(data[i : i + cols]) for i in range(0, len(data), cols)
            ),
            rows,
        ),
        "columns": (math.fsum(ideal_bits(data[i::cols]) for i in range(cols)), cols),
    }


def analyze(dump, expected, tensors, matrices, symbols):
    """Read the little-endian canonical format from weight_tables/main.cpp."""
    need(meta(dump) == expected, "wrong canonical dump")
    stream = BytesIO(dump)

    def take(n):
        data = stream.read(n)
        need(len(data) == n, "short dump")
        return data

    def u32():
        return struct.unpack("<I", take(4))[0]

    need(u32() == tensors, "wrong tensor count")
    rows = []
    count = 0
    for _ in range(tensors):
        take(u32())  # name
        dtype = take(1)[0]
        shape = [u32() for _ in range(u32())]
        data = take(u32())
        if dtype == 0:  # DT_I8; all such tensors are quantized in this dump
            need(len(shape) == 2, "expected a matrix")
            rows.append(costs(data, *shape))
            count += len(data)
    need(stream.tell() == len(dump), "trailing dump bytes")
    need(len(rows) == matrices and count == symbols, "wrong quantized population")

    partitions = {}
    for name in rows[0]:
        groups = sum(row[name][1] for row in rows)
        partitions[name] = {
            "groups": groups,
            "ideal_bits": round(math.fsum(row[name][0] for row in rows), 3),
            "table_bytes": (groups * 14 * 11 + 7) // 8,
        }
    free = math.fsum(min(bits for bits, _ in row.values()) for row in rows)
    return {
        "dump": expected,
        "tensors": tensors,
        "matrices": matrices,
        "symbols": count,
        "partitions": partitions,
        "free_choice_bits": round(free, 3),
    }


def screen():
    original = receipt("transformer-weight-tables-result")
    release, control = audit()
    result = analyze(
        (BUILD / "original.dump").read_bytes(),
        control["candidate_dump"],
        original["tensors"],
        original["int4_tensors"],
        original["int4_weights"],
    )
    gap = release["checks"]["total"] - TARGET
    weights = 2 * control["candidate"]["bytes"]
    optimistic = weights - 2 * result["free_choice_bits"] / 8
    result.update(
        gap_before_options=gap,
        model_bytes_both=weights,
        optimistic_saving_both=round(optimistic, 3),
        verdict="park" if optimistic < gap else "price_next",
    )
    return result


if __name__ == "__main__":
    print(json.dumps(screen(), indent=2))
