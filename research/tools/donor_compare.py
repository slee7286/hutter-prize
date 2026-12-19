"""Read exactly the previously frozen spans. No release builder or codec imports."""

import hashlib
import json
import os
import tempfile
from pathlib import Path

from .donor_layout import FILES, LAB, STUDY, check_map, components, inputs, require

MAP_SHA = "ad3f285629800083014808a4de7a7e76c45d5abc2990bcd03d439dd888a118ff"
CHUNK = 1 << 20


def frozen_maps():
    raw = (LAB / (STUDY + "-ranges.json")).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == MAP_SHA, "unrecognized boundaries")
    recorded = json.loads(raw)["result"]
    require(recorded["methods_agree"], "not independently mapped")
    return recorded["maps"]


def compare(left, start, right, offset, size, *, chunk=CHUNK):
    require(size > 0 and chunk > 0 and min(start, offset) >= 0, "invalid range")
    left.seek(start)
    right.seek(offset)
    matched = 0
    while matched < size:
        n = min(chunk, size - matched)
        a, b = left.read(n), right.read(n)
        if a != b:
            pos = next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
                       min(len(a), len(b)))
            matched += pos
            return {"matched": matched, "first_difference": {
                "relative": matched, "left_offset": start + matched, "right_offset": offset + matched,
                "left": a[pos] if pos < len(a) else None, "right": b[pos] if pos < len(b) else None,
            }}
        require(len(a) == n, "both streams ended early")
        matched += n
    return {"matched": matched, "first_difference": None}


def blocks(stream, start, size):
    stream.seek(start)
    while size:
        count = min(CHUNK, size)
        data = stream.read(count)
        require(len(data) == count, "short component")
        yield data
        size -= count


def region_hash(stream, start, size):
    digest = hashlib.sha256()
    for block in blocks(stream, start, size):
        digest.update(block)
    return digest.hexdigest()


def negatives(source, start, size, flip_at):
    require(0 <= flip_at < size - 1, "invalid control offset")
    checks = {}
    for mutation, expected in [("flip", flip_at), ("truncate", size - 1)]:
        with tempfile.TemporaryFile() as scratch:
            for block in blocks(source, start, size):
                scratch.write(block)
            if mutation == "flip":
                scratch.seek(expected)
                value = scratch.read(1)[0]
                scratch.seek(expected)
                scratch.write(bytes([value ^ 1]))
            else:
                scratch.truncate(expected)
            scratch.flush()
            result = compare(source, start, scratch, 0, size)
            diff = result["first_difference"]
            require(diff is not None and diff["relative"] == expected and diff["left"] is not None,
                    "missed or misplaced negative control")
            wanted = diff["left"] ^ 1 if mutation == "flip" else None
            require(diff["right"] == wanted, "wrong control byte")
            stat = os.fstat(scratch.fileno())
            checks[mutation] = {**result, "copy_bytes": stat.st_size, "allocated": stat.st_blocks * 512}
    return checks


def audit():
    frozen = inputs()
    maps = frozen_maps()
    pairs = {name: Path(path) for name, path in frozen["pairs"].items()}
    shipped = maps["donor"]["archive9"]
    start, end = shipped["spans"]["payload"]
    size = end - start
    flip = shipped["inside_payload"]["settled"][1] - start - 1
    require((size, flip) == (93768588, 5866), "control coordinates")
    paths = {key: folder / "archive9" for key, folder in pairs.items()}
    comparisons = {}
    with paths["donor"].open("rb") as donor, Path(frozen["repeat"]).open("rb") as repeat:
        controls = negatives(donor, start, size, flip)
        for group, path in paths.items():
            item = maps[group]["archive9"]
            a, b = item["spans"]["payload"]
            x, y = item["inside_payload"]["settled"]
            require(b - a == size and y - x == 5830 and x == a + 37, "range drift")
            with path.open("rb") as actual:
                comparisons[group + "/settled"] = compare(repeat, 0, actual, x, y - x)
                if group != "donor":
                    comparisons[group + "/payload"] = compare(donor, start, actual, a, size)

    hashes = {}
    mismatches = []
    for group, metadata in components(frozen).items():
        directory = pairs[group]
        for name in FILES:
            path = directory / name
            spans = maps[group][name]["spans"]
            check_map(spans, path.stat().st_size, name == "archive9")
            with path.open("rb") as stream:
                digests = {}
                for role, (a, b) in spans.items():
                    digest = region_hash(stream, a, b - a)
                    digests[role] = digest
                    pin = metadata.get(role, {})
                    if "sha256" in pin and digest != pin["sha256"]:
                        mismatches.append(f"{group}/{name}/{role}")
                hashes[f"{group}/{name}"] = digests
        # Also compare the unpinned shipped core directly between executables.
        with (directory / "cmix").open("rb") as compressor, paths[group].open("rb") as archive:
            for role in ("code", "dictionary", "weights"):
                a, b = maps[group]["cmix"]["spans"][role]
                x, y = maps[group]["archive9"]["spans"][role]
                require(b - a == y - x, "unequal shared component lengths")
                comparisons[group + "/" + role] = compare(compressor, a, archive, x, b - a)
    ok = not mismatches and all(r["first_difference"] is None for r in comparisons.values())
    return {"controls": controls, "comparisons": comparisons, "component_sha256": hashes,
            "pin_mismatches": mismatches, "pass": ok, "chunk_bytes": CHUNK}
