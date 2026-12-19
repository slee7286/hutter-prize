"""Read-only budget for the packed11 donor-payload experiment, not a scorer."""

import argparse
from pathlib import Path

from .dictionary_repair import receipt
from .repaired_pair import check_repaired_control, native_reference
from .weight_integration import ROOT, T, meta, need, parts

# Frozen 22 November comparison, not a live leaderboard lookup.
RECORD = 100_424_672
STRICT_LIMIT = 99_420_425
TARGET = min(99 * RECORD // 100, STRICT_LIMIT - 1)


def check_weights(asset):
    weights = receipt("transformer-weight-tables-result")
    canonical = {
        "bytes": weights["canonical_dump_bytes"],
        "sha256": weights["canonical_dump_sha256"],
    }
    old = receipt("transformer-integration-packages")["candidate"]["weights"]
    need(
        asset["verdict"] == "integrate"
        and all(asset[k] is True for k in ("exact", "tables_exact", "range_identical"))
        and asset["tensors"] == weights["tensors"] == 434
        and asset["control_dump"] == asset["candidate_dump"] == canonical
        and asset["control"] == old,
        "unverified weight comparison",
    )
    for key, table in [
        ("control", "table_bytes_old"),
        ("candidate", "table_bytes_new"),
    ]:
        need(
            asset[key]["bytes"] == 16 + asset[table] + asset["range_stream"]["bytes"],
            f"{key}: weight framing",
        )


def expected_checks():
    predictive = receipt("transformer-integration-predictive")
    controls = receipt("order-controls-result")["reference"]
    fresh = receipt("dictionary-fresh-result")["fresh_vs_shipped"]
    payload = receipt("hosted-reference/receipt")["payload"]
    need(
        payload == receipt("transformer-integration-packages")["corpus_payload"],
        "donor payload mismatch",
    )
    return {
        "verdict": "baseline",
        "native_vs_hosted": {"status": "match"},
        "archive_native_prefix": meta(native_reference()),
        "archive_prefix_stop": "prefix_limit",
        "restored_order": controls["order"],
        "both_recovered_dictionaries": controls["dictionary"],
        "embedded_dictionary": {k: fresh[k] for k in ("bytes", "sha256")},
        "short_payload": predictive["candidate"]["payload"],
        "exact_short_bytes": predictive["input"]["bytes"],
        "unchanged_corpus_payload": payload,
    }


def audit():
    """Cross-check tracked observations. No build tree, network or codec needed."""
    baseline = receipt("native-gate-baseline")
    check_repaired_control(baseline)
    snapshot = (ROOT / "research/site/index.htm.txt").read_text().replace("'", "")
    need(
        f"fx2-cmix-T |   {RECORD} " in snapshot and f"<{STRICT_LIMIT} " in snapshot,
        "review the changed scoring snapshot",
    )
    release = receipt("packed11-release")
    asset = receipt("packed11-asset")
    check_weights(asset)
    checks = release["checks"]
    labels = receipt("label-integration-result")
    need(
        release["verdict"] == "keep"
        and release["control_core_exact"] is True
        and release["control_core"] == labels["core"]
        and release["baseline"] == baseline["total"],
        "unverified matched control",
    )
    expected = expected_checks()
    dictionary = expected["embedded_dictionary"]["bytes"]
    payload = expected["unchanged_corpus_payload"]["bytes"]
    order = labels["order"]["bytes"]
    for key, row in [("control", baseline), ("candidate", checks)]:
        for field, value in expected.items():
            need(row[field] == value, f"{key}: inconsistent {field}")
        core = release[key + "_core"]["bytes"]
        common = core + dictionary + asset[key]["bytes"] + T.size
        need(
            row["cmix"]["bytes"] == common + order
            and row["archive9"]["bytes"] == common + payload
            and row["total"] == row["cmix"]["bytes"] + row["archive9"]["bytes"],
            f"{key}: inconsistent component or pair sizes",
        )
    growth = 2 * (release["candidate_core"]["bytes"] - release["control_core"]["bytes"])
    saving = asset["control"]["bytes"] - asset["candidate"]["bytes"]
    need(
        growth == release["packed_code_growth_both"]
        and saving == asset["model_saving_each"] > 0
        and 2 * saving == release["weight_saving_both"]
        and 2 * saving - growth == release["pair_saving"] > 0
        and release["pair_saving"] == baseline["total"] - checks["total"],
        "inconsistent matched savings",
    )
    return release, asset


def verify_pair(pair, release, asset):
    checks = release["checks"]
    order = receipt("label-integration-result")["order"]
    for name in ("cmix", "archive9"):
        file = pair / name
        need(file.is_file(), f"missing {file}")
        need(file.stat().st_size == checks[name]["bytes"], f"wrong {name} size")
        blob = file.read_bytes()
        need(meta(blob) == checks[name], f"wrong {name} digest")
        core, dic, ids, model, payload, n = parts(blob, name == "archive9")
        need(meta(core) == release["candidate_core"], f"{name}: core")
        need(meta(dic) == checks["embedded_dictionary"], f"{name}: dictionary")
        need(meta(model) == asset["candidate"], f"{name}: weights")
        need(n == order["bytes"], f"{name}: order header")
        if name == "cmix":
            need(meta(ids) == order, "wrong order stream")
        else:
            need(meta(payload) == checks["unchanged_corpus_payload"], "wrong payload")


def report(pair=None):
    release, asset = audit()
    if pair is not None:
        verify_pair(pair, release, asset)
    checks = release["checks"]
    compressor = checks["cmix"]["bytes"]
    archive = checks["archive9"]["bytes"]
    total = compressor + archive
    payload = checks["unchanged_corpus_payload"]["bytes"]
    models = 2 * asset["candidate"]["bytes"]
    gap = total - TARGET
    return "\n".join(
        [
            "packed11 | donor payload, bounded checks only; not a prize score",
            "Tracked receipts only" if pair is None else f"Rehashed pair: {pair}",
            f"Pair: {compressor:,} + {archive:,} = {total:,} B (before options)",
            f"2026-11-22 snapshot: {RECORD:,} B; conservative target {TARGET:,} B",
            f"Gap before options: {gap:,} B",
            (
                f"Payload: {payload:,} B | weights (two copies): {models:,} B | "
                f"everything else: {total - models - payload:,} B"
            ),
            f"Even deleting everything else leaves {payload + models - TARGET:,} B over target.",
            f"One lever alone: {gap / payload:.3%} of payload or {gap / models:.3%} of weights.",
            "Full enwik9 and resource compliance unverified. See research/README.md.",
        ]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", type=Path, help="also rehash cmix and archive9 here")
    args = parser.parse_args()
    try:
        print(report(args.pair))
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.exit(1, f"Blocked: {exc}\n")
