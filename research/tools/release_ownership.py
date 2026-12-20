"""Cross-check two frozen release views. Reuse, never repeat, the donor audit."""

import copy
import hashlib
import json
from pathlib import Path

from .donor_accounting import ledger
from .donor_compare import region_hash
from .donor_layout import FILES, check_map
from .release_assembly import LAB, STUDY, inputs, require, verify

WRITER = "a68ff80c467abb8875b1f38f759c13b847f200c378a8ade066bb37a7464be094"
READERS = "4ec3e1bc1ba3ebb66c54c94483563b511acc47f0731f4c978e4b7d24959379d9"
PRIOR = "packed-eleven-donor-boundary-audit"


def check(expected, spans, archive):
    check_map(spans, expected["total"], archive)
    require(set(expected["regions"]) == set(spans), "writer component set")
    charged = 0
    for role, region in expected["regions"].items():
        a, b = spans[role]
        require([a, b] == [region["start"], region["end"]], "reader/writer boundary: " + role)
        require(b - a == region["bytes"], "wrong length")
        if role != "payload":
            charged += b - a
    require(charged == expected["nonpayload"], "nonpayload mismatch")


def controls(expected, original):
    # Move the shared edge, not just one endpoint. This is still a perfect
    # partition, so a checker that only sums sizes must not pass this test.
    displaced = copy.deepcopy(original)
    displaced["dictionary"][1] += 1
    displaced["weights"][0] += 1
    missing = copy.deepcopy(original)
    del missing["weights"]
    detected = {}
    for label, spans, reason in [
        ("boundary", displaced, "reader/writer boundary: dictionary"),
        ("missing_copy", missing, "wrong component set"),
    ]:
        try:
            check(expected, spans, True)
        except ValueError as exc:
            require(str(exc) == reason, "unexpected control failure")
            detected[label] = reason
        else:
            raise ValueError("missed negative control: " + label)
    return detected


def inspect_model(stream, layout, digest):
    first, end = layout["range_stream"]
    require(layout["tables"][1] == first, "model table boundary")
    stream.seek(first - 1)
    require(stream.read(1)[0] >> (8 - layout["padding_bits"]) == 0, "nonzero padding")
    require(region_hash(stream, first, end - first) == digest, "model stream changed")


def snapshot(suffix, digest):
    raw = (LAB / f"{STUDY}-{suffix}.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "unrecognized " + suffix)
    return json.loads(raw)["result"]


def reconcile():
    frozen = inputs()
    writer = snapshot("assembly", WRITER)
    readers = snapshot("readers", READERS)["readers"]

    def previous(name):
        path = LAB / (name + ".json")
        verify(frozen, path)
        return json.loads(path.read_bytes())

    old = previous(PRIOR + "-ranges")["result"]["maps"]
    hashes = previous(PRIOR + "-comparison")["result"]["component_sha256"]
    model = previous("packed11-asset")
    archive = "packed11/archive9"
    negative = controls(writer[archive], readers[archive]["spans"])
    expected = {group + "/" + name for group in frozen["pairs"] for name in FILES}
    require(set(writer) == set(readers) == expected, "missing or extra executable")
    verified = {}
    maps = {}
    for group, folder in frozen["pairs"].items():
        maps[group] = {}
        order = writer[group + "/cmix"]["regions"]["order"]["bytes"]
        for name in FILES:
            label = group + "/" + name
            path = Path(folder) / name
            verify(frozen, path)
            source, actual = writer[label], readers[label]
            spans = actual["spans"]
            check(source, spans, name == "archive9")
            require(spans == old[group][name]["spans"] and actual["order_field"] == order,
                    "audit boundary or order metadata mismatch")
            require(actual["model"]["tensors"] == model["tensors"], "tensor count")
            for part in ("header", "tables", "range_stream"):
                require(source["model"][part] == actual["model"][part], "model framing")
            verified[label] = {}
            with path.open("rb") as stream:
                inspect_model(stream, source["model"], model["range_stream"]["sha256"])
                for role, (a, b) in spans.items():
                    # The whole file and coordinates are already tied to the
                    # prior comparison. No donor program or copied stream here.
                    prior = hashes[label][role]
                    digest = prior if role == "payload" else region_hash(stream, a, b - a)
                    require(digest == prior == source["regions"][role]["sha256"], label + ": " + role)
                    if role != "payload":
                        verified[label][role] = digest
            maps[group][name] = {"bytes": path.stat().st_size, "spans": spans}
    account = ledger(maps, 99_420_424)
    current = account["packed11"]
    other = current["machinery"] - current["roles"]["weights"]
    required = sum(current["roles"][role] for role in ("weights", "order", "dictionary"))
    ok = (current["total"] == 100_298_070 and account["repaired"]["total"] == 100_299_932
          and current["machinery"] == 6_529_482 and current["roles"]["weights"] == 5_806_556
          and other == 722_926 and account["pair_saving"] == 1862
          and account["saving_by_role"] == {"weights": 1942, "code": -80, "dictionary": 0,
                                            "order": 0, "footer": 0, "payload": 0})
    return {"accounting_pass": ok, "account": account, "other_nonpayload": other,
            "model_dictionary_order_bytes": required, "rehashed_nonpayload": verified,
            "payload_evidence": "prior verified spans within reauthenticated files",
            "controls": negative, "control_target": archive}
