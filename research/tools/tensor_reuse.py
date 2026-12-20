"""Whole-tensor reuse screen. Operates on materialized values, not coded slices."""

import hashlib
import math


def classify(rows):
    """One (operation, operand) for each (name, type, shape, bytes, encoding, cost)."""
    actions = []
    first = {}
    for i, (name, dtype, shape, data, encoding, _) in enumerate(rows):
        if dtype not in range(4) or any(d <= 0 for d in shape):
            raise ValueError("invalid tensor")
        width = (1, 2, 4, 4)[dtype]
        expected = {"rope.sin": 4, "rope.cos": 5}.get(name, (1, 2, 3, 3)[dtype])
        if not data or len(data) != width * math.prod(shape) or expected != encoding:
            raise ValueError("invalid representation")
        if encoding in (4, 5):
            if dtype != 2:
                raise ValueError("expected FP32 rotary table")
            actions.append(("implicit", None))
            continue
        if dtype == 0 and any(7 < x < 249 for x in set(data)):
            raise ValueError("invalid signed weight")
        if len(data) > width and data == data[:width] * (len(data) // width):
            actions.append(("fill", data[:width]))
            continue
        key = dtype, encoding, tuple(shape), len(data), hashlib.sha256(data).digest()
        j = first.setdefault(key, i)
        if j == i:
            actions.append(("retain", None))
        elif rows[j][3] == data:
            actions.append(("copy", j))
        else:
            raise ValueError("digest matched but bytes differed")
    return actions


def instructions(actions):
    """LSB-first eligibility bitmap followed by the operands in loader order."""
    bitmap = bytearray((len(actions) + 7) // 8)
    operations = bytearray()
    for i, (kind, value) in enumerate(actions):
        if kind in ("implicit", "retain"):
            continue
        bitmap[i // 8] |= 1 << (i % 8)
        if kind == "copy" and isinstance(value, int) and 0 <= value < i:
            operations.extend(b"C" + value.to_bytes(2, "little"))
        elif kind == "fill" and isinstance(value, bytes) and len(value) in (1, 2, 4):
            operations.extend(b"F" + value)
        else:
            raise ValueError("invalid instruction")
    return bytes(bitmap + operations)
