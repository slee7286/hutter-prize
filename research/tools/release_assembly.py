"""Forward ownership ledger from authenticated writer inputs only, not the binaries."""

import hashlib
import json
import struct
from pathlib import Path

STUDY = "packed-eleven-release-data-ownership"
INPUT_SHA = "0745fbfcde6bc9de56abe4c9e04c493876f72f2b0a5f543c6855b04390c0f24c"
LAB = Path("research/experiments")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def inputs():
    raw = (LAB / f"{STUDY}-inputs.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == INPUT_SHA, "wrong ownership inputs")
    return json.loads(raw)


def verify(frozen, path):
    pin = frozen["result"]["pins"][str(path)]
    with Path(path).open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        require(digest == pin["sha256"] and f.seek(0, 2) == pin["bytes"], str(path))


def forward(assets, archive, total):
    # The writer concatenates raw fields with no alignment or inter-field gaps.
    order = assets["order"]["bytes"]
    payload = assets["payload"]["bytes"] if archive else 0
    trailer = struct.pack("<4I", assets["dictionary"]["bytes"], order, payload,
                          assets["weights"]["bytes"])
    footer = {"bytes": len(trailer), "sha256": hashlib.sha256(trailer).hexdigest()}
    pos = 0
    regions = {}
    for role in ("code", "dictionary", "order", "weights", "payload", "footer"):
        if role == ("order" if archive else "payload"):
            continue
        pin = footer if role == "footer" else assets[role]
        size = pin["bytes"]
        if type(size) is not int or size <= 0:
            raise ValueError("invalid component length")
        stop = pos + size
        regions[role] = {"start": pos, "end": stop, **pin}
        pos = stop
    require(pos == total, "writer did not explain the complete file")
    return {"regions": regions, "total": pos, "nonpayload": pos - payload, "gap_bytes": 0}


def model_layout(start, size, count, bits, stream):
    # These subdivisions are inside the charged model, not additional costs.
    data = start + 16
    tables = (count * bits + 7) // 8
    body = data + tables
    require(body + stream == start + size, "model extent mismatch")
    return {"header": [start, data], "tables": [data, body], "range_stream": [body, body + stream],
            "padding_bits": tables * 8 - count * bits}


def assembly():
    frozen = inputs()

    def receipt(name):
        path = LAB / (name + ".json")
        verify(frozen, path)
        return json.loads(path.read_bytes())

    repair = receipt("dictionary-repaired-pair-result")
    release = receipt("packed11-release")
    labels = receipt("label-integration-result")
    models = receipt("packed11-asset")
    payload = receipt("hosted-reference/receipt")["payload"]
    result = {}
    for group, bits, kind in [("repaired", 16, "control"), ("packed11", 11, "candidate")]:
        source = repair if group == "repaired" else release["checks"]
        assets = {"code": labels["core"] if group == "repaired" else release["candidate_core"],
                  "dictionary": repair["embedded_dictionary"], "order": labels["order"],
                  "weights": models[kind], "payload": payload}
        for name in ("cmix", "archive9"):
            item = forward(assets, name == "archive9", source[name]["bytes"])
            model = item["regions"]["weights"]
            item["model"] = model_layout(model["start"], model["bytes"], models["probabilities"],
                                         bits, models["range_stream"]["bytes"])
            result[group + "/" + name] = item
    return result
