"""Recover portable and research release boundaries without the package builder."""

import hashlib
import json
import struct
from pathlib import Path

LAB = Path("research/experiments")
STUDY = "packed-eleven-donor-boundary-audit"
INPUT_SHA = "25188c7b26a87e5bef0019eab4513aaa577e25aaa06e0643717ef9183ad1c1f6"
FILES = ("cmix", "archive9")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def receipt(name):
    return json.loads((LAB / (name + ".json")).read_bytes())


def inputs():
    raw = (LAB / (STUDY + "-inputs.json")).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == INPUT_SHA, "unrecognized audit pins")
    frozen = json.loads(raw)
    for name, pin in frozen["result"]["pins"].items():
        with Path(name).open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
            require(digest == pin["sha256"] and f.seek(0, 2) == pin["bytes"], name)
    return frozen


def components(frozen):
    """Forward evidence: no program reads, measured offsets or footer values."""
    packages = receipt("transformer-integration-packages")
    donor = receipt("transformer-donor-prefix-result")["arms"]["t-fixed"]
    labels = receipt("label-integration-result")
    repair = receipt("dictionary-repaired-pair-result")
    release = receipt("packed11-release")
    weights = receipt("packed11-asset")
    payload = receipt("hosted-reference/receipt")["payload"]
    # No standalone digest for the shipped UPX core. Derive its length from
    # the OTHER executable; do not borrow the baseline rebuild's core size.
    cmix = frozen["result"]["pins"][frozen["pairs"]["donor"] + "cmix"]
    code = cmix["bytes"] - packages["dictionary"]["bytes"] - packages["order"]["bytes"]
    code -= donor["embedded_weights"]["bytes"] + 16
    common = {"dictionary": repair["embedded_dictionary"], "order": labels["order"],
              "payload": payload}
    return {
        "donor": {"code": {"bytes": code}, "dictionary": packages["dictionary"],
                  "order": packages["order"], "weights": donor["embedded_weights"],
                  "payload": payload},
        "repaired": {**common, "code": labels["core"], "weights": weights["control"]},
        "packed11": {**common, "code": release["candidate_core"], "weights": weights["candidate"]},
    }


def by_receipt(sizes, archive):
    position = 0
    result = {}
    order = ("code", "dictionary", "weights", "payload") if archive else (
        "code", "dictionary", "order", "weights",
    )
    for role in order:
        end = position + sizes[role]
        result[role] = [position, end]
        position = end
    result["footer"] = [position, position + 16]
    return result


def by_footer(stream, length, archive):
    """Read HeaderInfo from EOF and walk backwards, matching self_extract.h."""
    end = length - 16
    require(end > 0, "short executable")
    stream.seek(end)
    tail = stream.read(16)
    require(len(tail) == 16, "missing footer")
    d, o, c, w = struct.unpack("<4i", tail)
    require(min(d, o, w) > 0 and (c > 0 if archive else c == 0), "unexpected footer")
    result = {"footer": [end, length]}
    reverse = [("payload", c), ("weights", w)] if archive else [("weights", w), ("order", o)]
    for role, size in [*reverse, ("dictionary", d)]:
        result[role] = [end - size, end]
        end -= size
    require(end > 0, "missing code")
    result["code"] = [0, end]
    return result, [d, o, c, w]


def check_map(spans, length, archive):
    roles = {"code", "dictionary", "weights", "footer", "payload" if archive else "order"}
    require(set(spans) == roles, "wrong component set")
    cursor = 0
    for start, stop in sorted(spans.values()):
        require(start == cursor and stop > start, "gap, overlap or empty component")
        cursor = stop
    require(cursor == length and spans["footer"] == [length - 16, length], "unexplained end")


def framing(stream, start):
    stream.seek(start)
    first = stream.read(5)
    word = int.from_bytes(first, "big")
    length = word & ((1 << 39) - 1)
    require(word >> 39 == 1 and length >= 10000, "wrong dictionary or vocabulary mode")
    vocab = stream.read(32)
    require(len(vocab) == 32, "short vocabulary")
    return first + vocab, length, sum(b.bit_count() for b in vocab)


def ranges():
    frozen = inputs()
    prior = receipt("encoder-control-result")
    control = prior["inputs"]
    header_size = prior["standalone_stream"]["header_bytes"]
    settled = receipt("packed-eleven-exit-requalification-result")["settled_bytes_per_encode"]
    maps = {}
    for group, metadata in components(frozen).items():
        sizes = {name: pin["bytes"] for name, pin in metadata.items()}
        maps[group] = {}
        for name in FILES:
            archive = name == "archive9"
            path = Path(frozen["pairs"][group]) / name
            expected = by_receipt(sizes, archive)
            size = path.stat().st_size
            with path.open("rb") as f:
                actual, fields = by_footer(f, size, archive)
                check_map(actual, size, archive)
                require(actual == expected and fields[1] == sizes["order"], f"ambiguous: {path}")
                item = {"bytes": size, "spans": expected, "footer_fields": fields}
                maps[group][name] = item
                if not archive:
                    continue
                start, end = actual["payload"]
                header, length, symbols = framing(f, start)
                coded = f.tell()
                require(header.hex() == control["header_hex"] and length == control["predictive_length"]
                        and symbols == control["vocabulary"], "wrong coding header")
                require(coded == expected["payload"][0] + header_size and coded + settled < end,
                        "ambiguous coding offset")
                if group == "donor":
                    require(coded == prior["settled_start_in_archive"], "donor offset drift")
                item["inside_payload"] = {
                    "length_and_flag": [start, start + 5], "vocabulary": [start + 5, coded],
                    "settled": [coded, coded + settled], "remaining_body": [coded + settled, end],
                }
    return {"maps": maps, "methods_agree": True, "header_hex": control["header_hex"],
            "transformed_length": control["predictive_length"], "symbols": control["vocabulary"]}
