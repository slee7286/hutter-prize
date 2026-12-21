"""Independent, overlapping full-byte searches for serialized release assets."""

import re


def direct(data, blob):
    """Enumerate half-open spans, advancing one byte even after a full hit."""
    if not blob:
        raise ValueError("empty reference")
    spans = []
    start = data.find(blob)
    while start != -1:
        spans.append((start, start + len(blob)))
        start = data.find(blob, start + 1)
    return spans


def by_suffix(data, blob):
    """Every occurrence ends in this literal suffix; no start hints required."""
    if not blob:
        raise ValueError("empty reference")
    suffix = blob[-32:]
    candidates = re.compile(b"(?=" + re.escape(suffix) + b")")
    spans = []
    for match in candidates.finditer(data):
        end = match.start() + len(suffix)
        start = end - len(blob)
        if start >= 0 and data[start:end] == blob:
            spans.append((start, end))
    return spans


def verified_bytes(data, blobs, found):
    """Recompute without using the first search's offsets, then check coverage."""
    independent = {name: by_suffix(data, blob) for name, blob in blobs.items()}
    if independent != found:
        raise ValueError("container search disagreement")
    ranges = sorted(span for hits in independent.values() for span in hits)
    if any(left[1] > right[0] for left, right in zip(ranges, ranges[1:])):
        raise ValueError("overlapping container spans")
    return sum(end - start for start, end in ranges)
