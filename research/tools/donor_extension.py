"""Outside grader: reproduce the normalization bytes from pre-update records."""

from struct import Struct

from .encoder_control import HEADER
from .weight_integration import need

ROW = Struct("<IHB")  # absolute bit, final grid, observed MSB-first label
ENDS = (65536, 131072, 196608, 200704)


def replay(records, raw, native, prior, ends=ENDS):
    need(len(records) == len(raw) * 8 * ROW.size == ends[-1] * 8 * ROW.size, "record count")
    need(len(prior) == 16 * len(native) == 16 * ends[0], "prefix control length")
    need(raw.startswith(native), "native mismatch")
    lo, hi = 0, 0xffffffff
    settled = bytearray()
    marks = []
    for i, (pos, grid, bit) in enumerate(ROW.iter_unpack(records)):
        if pos != i or not grid or bit != ((raw[i // 8] >> (7 - i % 8)) & 1):
            raise ValueError(f"position/grid/label at bit {i}")
        if i < len(native) * 8 and grid != prior[2*i] + 256 * prior[2*i+1]:
            raise ValueError(f"prefix grid at bit {i}")
        mid = lo + (((hi - lo) * grid) >> 16)
        if bit:
            hi = mid
        else:
            lo = mid + 1
        while lo >> 24 == hi >> 24:
            settled.append(hi >> 24)
            lo = (lo << 8) & 0xffffffff
            hi = ((hi << 8) & 0xffffffff) | 255
        if i + 1 == ends[len(marks)] * 8:
            marks.append(len(settled))
    need(len(marks) == len(ends), "missing boundary")
    return bytes(settled), marks


def check_body(donor, settled, required):
    need(donor.startswith(HEADER), "wrong header")
    need(len(donor) >= len(HEADER) + len(settled) and len(settled) >= required > 0,
         "short donor or insufficient guard")
    for i, actual in enumerate(settled):
        expected = donor[len(HEADER) + i]
        if actual != expected:
            raise ValueError(f"body offset {i}: donor {expected}, replay {actual}")
