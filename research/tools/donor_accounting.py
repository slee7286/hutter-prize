"""Reconcile the confirmed physical partitions, never charge a nested range twice."""

import hashlib
import json

from .donor_compare import MAP_SHA, frozen_maps
from .donor_layout import FILES, LAB, STUDY, check_map, require

COMPARISON_SHA = "e2f9075173f588bd00f4c9f2cb8f54b9d253430c7cfb0e8f6706009f640a1933"


def pair(files):
    roles = {}
    sizes = {}
    for name in FILES:
        item = files[name]
        spans = item["spans"]
        check_map(spans, item["bytes"], name == "archive9")
        sizes[name] = 0
        for role, (start, end) in spans.items():
            roles[role] = roles.get(role, 0) + end - start
            sizes[name] += end - start
        require(sizes[name] == item["bytes"], "unaccounted file bytes")
    total = sum(roles.values())
    require(total == sum(sizes.values()), "pair mismatch")
    return {**sizes, "roles": roles, "machinery": total - roles["payload"], "total": total}


def ledger(maps, target):
    old = pair(maps["repaired"])
    new = pair(maps["packed11"])
    delta = {k: v - new["roles"][k] for k, v in old["roles"].items()}
    saving = old["total"] - new["total"]
    require(sum(delta.values()) == saving, "component deltas do not reconcile")
    return {"repaired": old, "packed11": new, "saving_by_role": delta,
            "pair_saving": saving, "target": target, "gap_before_options": new["total"] - target,
            "option_bytes": None, "regenerated_payload_change": None}


def reconcile():
    raw = (LAB / (STUDY + "-comparison.json")).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == COMPARISON_SHA, "different comparison")
    audit = json.loads(raw)
    require(audit["ranges"]["sha256"] == MAP_SHA and audit["result"]["pass"], "unverified ranges")
    maps = frozen_maps()
    result = ledger(maps, 99_420_424)
    result["portable_reference"] = pair(maps["donor"])
    result["pass"] = (
        result["repaired"]["total"] == 100_299_932 and result["packed11"]["total"] == 100_298_070
        and result["pair_saving"] == 1862 and result["gap_before_options"] == 877646
        and result["saving_by_role"]["payload"] == 0
    )
    return result
