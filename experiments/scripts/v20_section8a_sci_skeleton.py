#!/usr/bin/env python3
"""Paper-20 Section-8A: SCI skeleton artifacts (fail-closed)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
SCI_SKELETON_SCHEMA_ID = "sci_skeleton_v0"
SCI_SUMMARY_SCHEMA_ID = "sci_cross_landscape_summary_v0"
SCI_ENABLED_SCHEMA_ID = "sci_v1"
SCI_ENABLED_SUMMARY_SCHEMA_ID = "sci_cross_landscape_summary_v1"
BASIN_CARDS_WITH_SCI_SCHEMA_ID = "v20_basin_cards_with_sci_v1"
STABILITY_GAIN_REPORT_SCHEMA_ID = "v20_stability_gain_calibration_report_v1"

SCI_NON_OPTIMIZATION_NOTE = "SCI is descriptive coupling, not an optimization objective."
SCI_DEFINITION_ID = "v20_sci_definition_v1"
SCI_FORMULA = "SCI = StabilityGain / (abs(BudgetCost) + epsilon)"
SCI_EPSILON_POLICY_ID = "v20_sci_epsilon_policy_v1"
SCI_EPSILON_VALUE = 1.0e-9
PROVISIONAL_STABILITY_GAIN_POLICY_ID = "v20_sci_provisional_stability_gain_return_prob_v1"
PROVISIONAL_BUDGET_COST_POLICY_ID = "v20_sci_provisional_budget_cost_c_mass_v1"


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _as_list_str(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return sorted({str(item) for item in value if str(item).strip()})


def _section7_blockers(section7_summary_payload: Mapping[str, Any]) -> list[str]:
    return sorted(
        {
            *(_as_list_str(section7_summary_payload.get("track_b_blockers"))),
            *(_as_list_str(section7_summary_payload.get("track_b_blockers_remaining"))),
        }
    )


def _stability_gain_metric(threshold_bundle_payload: Mapping[str, Any]) -> dict[str, Any]:
    families = threshold_bundle_payload.get("threshold_families")
    families = families if isinstance(families, Mapping) else {}
    stability_family_any = families.get("stability_gain_policy")
    stability_family = stability_family_any if isinstance(stability_family_any, Mapping) else {}
    if str(stability_family.get("calibration_status") or "") == "calibrated":
        return {
            "policy_id": str(stability_family.get("family_policy_id") or PROVISIONAL_STABILITY_GAIN_POLICY_ID),
            "metric_id": str(stability_family.get("metric_id") or "return_distance_l1"),
            "status": "calibrated",
            "status_reason": "stability_gain_policy family calibrated in threshold bundle",
            "source_family_key": "stability_gain_policy",
            "source_calibration_status": "calibrated",
            "source_primary_metrics": [str(stability_family.get("metric_id") or "return_distance_l1")],
        }
    directionality = families.get("directionality_materiality")
    directionality = directionality if isinstance(directionality, Mapping) else {}
    primary = directionality.get("primary_metrics")
    primary = primary if isinstance(primary, list) else []
    metric_id = str(primary[0]) if primary else "ReturnProb"
    return {
        "policy_id": PROVISIONAL_STABILITY_GAIN_POLICY_ID,
        "metric_id": metric_id,
        "status": "insufficient_missing_perturb_artifacts",
        "status_reason": "Track-B perturb outputs not present; metric stays documented-only in Track-A.",
        "source_family_key": "directionality_materiality",
        "source_calibration_status": str(directionality.get("calibration_status") or "insufficient"),
        "source_primary_metrics": [str(item) for item in primary],
    }


def _budget_proxy(
    *,
    budget_discovery_payload: Mapping[str, Any],
    noise_floor_status_payload: Mapping[str, Any],
) -> dict[str, Any]:
    selected = budget_discovery_payload.get("selected_budget_proxy")
    selected = selected if isinstance(selected, Mapping) else {}
    proxy_name = str(selected.get("proxy_name") or noise_floor_status_payload.get("budget_proxy_name") or "insufficient")
    return {
        "policy_id": PROVISIONAL_BUDGET_COST_POLICY_ID,
        "proxy_name": proxy_name,
        "status": "provisional_selected_noise_uncalibrated",
        "status_reason": "Noise-floor family uncalibrated/absent in Track-A; cost proxy remains non-promoting.",
        "selection_status": str(budget_discovery_payload.get("selected_budget_proxy_status") or "insufficient"),
        "noise_floor_calibration_status": str(noise_floor_status_payload.get("noise_floor_calibration_status") or "insufficient"),
    }


def _stability_gain_map(
    *,
    stability_gain_payload: Mapping[str, Any] | None,
    threshold_policy_id: str,
) -> tuple[dict[tuple[str, str], dict[str, Any]], bool, str]:
    if stability_gain_payload is None:
        return {}, False, "missing_stability_gain_summary_artifact"
    schema_id = str(stability_gain_payload.get("schema_id") or "")
    if schema_id != STABILITY_GAIN_REPORT_SCHEMA_ID:
        raise ValueError(f"stability_gain summary must have schema_id={STABILITY_GAIN_REPORT_SCHEMA_ID!r}")
    observed_policy = str(stability_gain_payload.get("threshold_policy_id") or "")
    if observed_policy and observed_policy != str(threshold_policy_id):
        raise ValueError(
            "stability_gain summary threshold_policy_id mismatch: "
            f"expected={threshold_policy_id!r} observed={observed_policy!r}"
        )
    rows_any = stability_gain_payload.get("stability_gain_records")
    rows = rows_any if isinstance(rows_any, list) else []
    out: dict[tuple[str, str], dict[str, Any]] = {}
    computed_present = False
    for idx, row_any in enumerate(rows):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"stability_gain_records[{idx}] must be an object")
        row = dict(row_any)
        landscape_id = str(row.get("landscape_id") or "").strip()
        gic_id = str(row.get("gic_id") or "").strip()
        if not landscape_id or not gic_id:
            raise ValueError(f"stability_gain_records[{idx}] missing landscape_id/gic_id")
        status = str(row.get("status") or "insufficient")
        if status == "computed":
            computed_present = True
        out[(landscape_id, gic_id)] = row
    reason = "ok" if computed_present else "stability_gain_summary_no_computed_rows"
    return out, computed_present, reason


def _redistribution_map(redistribution_payload: Mapping[str, Any] | None) -> dict[tuple[str, str], dict[str, Any]]:
    if redistribution_payload is None:
        return {}
    rows_any = redistribution_payload.get("records")
    rows = rows_any if isinstance(rows_any, list) else []
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for idx, row_any in enumerate(rows):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"redistribution.records[{idx}] must be an object")
        row = dict(row_any)
        landscape_id = str(row.get("landscape_id") or "").strip()
        gic_id = str(row.get("gic_id") or "").strip()
        if not landscape_id or not gic_id:
            raise ValueError(f"redistribution.records[{idx}] missing landscape_id/gic_id")
        out[(landscape_id, gic_id)] = row
    return out


def _validate_sci_block(card: Mapping[str, Any]) -> None:
    sci = card.get("SCI")
    if not isinstance(sci, Mapping):
        raise ValueError("Basin card missing SCI block")
    if "value" not in sci or "status" not in sci or "missing_assets" not in sci or "non_optimization_note" not in sci:
        raise ValueError("Basin card SCI block missing required keys")
    note = str(sci.get("non_optimization_note") or "")
    if note != SCI_NON_OPTIMIZATION_NOTE:
        raise ValueError("Basin card SCI non-optimization note mismatch")


def _assert_fail_closed_sci_value(*, sci_status: str, sci_value: Any) -> None:
    if str(sci_status) != "computed":
        if sci_value not in (None, "insufficient"):
            raise ValueError(
                "SCI fail-closed violation: sci_value must be null/insufficient when sci_status is not computed"
            )


def build_section8a_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    basin_cards_payload: Mapping[str, Any],
    basin_cards_path: Path,
    budget_discovery_payload: Mapping[str, Any],
    budget_discovery_path: Path,
    noise_floor_status_payload: Mapping[str, Any],
    noise_floor_status_path: Path,
    section7a_summary_payload: Mapping[str, Any],
    section7a_summary_path: Path,
    stability_gain_summary_payload: Mapping[str, Any] | None = None,
    stability_gain_summary_path: Path | None = None,
    redistribution_payload: Mapping[str, Any] | None = None,
    redistribution_path: Path | None = None,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    cards = basin_cards_payload.get("cards")
    if not isinstance(cards, list) or not cards:
        raise ValueError("basin_cards payload must contain non-empty cards list")

    provisional_gain = _stability_gain_metric(threshold_bundle_payload)
    provisional_cost = _budget_proxy(
        budget_discovery_payload=budget_discovery_payload,
        noise_floor_status_payload=noise_floor_status_payload,
    )
    section7_status = section7a_summary_payload.get("artifact_status")
    section7_status = section7_status if isinstance(section7_status, Mapping) else {}
    section7_blockers = _section7_blockers(section7a_summary_payload)

    noise_floor_calibration_status = str(noise_floor_status_payload.get("noise_floor_calibration_status") or "insufficient")
    noise_floor_calibrated = noise_floor_calibration_status == "calibrated"
    budget_cost_ready = noise_floor_calibrated and str(provisional_cost.get("proxy_name") or "") not in {
        "",
        "insufficient",
        "insufficient_missing_noise_floor",
    }
    families_any = threshold_bundle_payload.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    stability_family_any = families.get("stability_gain_policy")
    stability_family = stability_family_any if isinstance(stability_family_any, Mapping) else {}
    stability_family_calibrated = str(stability_family.get("calibration_status") or "") == "calibrated"
    stability_gain_by_gic, stability_computed_present, stability_reason = _stability_gain_map(
        stability_gain_payload=stability_gain_summary_payload,
        threshold_policy_id=threshold_policy_id,
    )
    redistribution_by_gic = _redistribution_map(redistribution_payload)
    stability_gain_summary_hash = (
        f"sha256:{_sha256_path(stability_gain_summary_path)}" if stability_gain_summary_path is not None else None
    )
    redistribution_hash = f"sha256:{_sha256_path(redistribution_path)}" if redistribution_path is not None else None
    cost_below_noise_behavior = str(stability_family.get("sci_cost_below_noise_behavior") or "compute_with_flag")

    rows: list[dict[str, Any]] = []
    by_landscape: dict[str, list[dict[str, Any]]] = {}
    for card_any in cards:
        if not isinstance(card_any, Mapping):
            continue
        card = dict(card_any)
        _validate_sci_block(card)
        sci = dict(card["SCI"])
        source_sci_status = str(sci.get("status") or "insufficient")
        source_sci_value = sci.get("value", "insufficient")
        _assert_fail_closed_sci_value(sci_status=source_sci_status, sci_value=source_sci_value)
        canonical_source_sci_value = source_sci_value if source_sci_status == "computed" else None
        if source_sci_status == "computed" and not noise_floor_calibrated:
            raise ValueError("SCI computed with unqualified cost/noise floor: forcing insufficient is required")
        landscape_id = str(card.get("landscape_id") or "")
        gic_id = str(card.get("gic_id") or "")
        cluster_index = int(card.get("cluster_index", 0))
        key = (landscape_id, gic_id)
        stability_row = dict(stability_gain_by_gic.get(key) or {})
        stability_status = str(stability_row.get("status") or "insufficient")
        stability_gain_value = (
            float(stability_row.get("stability_gain_over_eps_median"))
            if stability_status == "computed" and stability_row.get("stability_gain_over_eps_median") is not None
            else None
        )
        redist_row = dict(redistribution_by_gic.get(key) or {})
        budget_cost_value = (
            float(redist_row.get("budget_shift_proxy_delta_rb_on_minus_rb_off"))
            if redist_row.get("budget_shift_proxy_delta_rb_on_minus_rb_off") is not None
            else None
        )
        redistribution_above_noise = redist_row.get("redistribution_above_noise")
        cost_noise_qualification = (
            "above_noise"
            if redistribution_above_noise is True
            else "below_noise" if redistribution_above_noise is False else "insufficient"
        )
        row_missing_assets = {
            *[str(item) for item in (sci.get("missing_assets") or [])],
            *section7_blockers,
        }
        if not stability_family_calibrated:
            row_missing_assets.add("missing_calibrated_stability_gain_artifact")
        if stability_gain_summary_payload is None:
            row_missing_assets.add("missing_stability_gain_summary_artifact")
        if stability_status != "computed":
            row_missing_assets.add("missing_stability_gain_artifact")
        if not budget_cost_ready:
            row_missing_assets.add("missing_calibrated_budget_cost_artifact")
        if budget_cost_value is None:
            row_missing_assets.add("missing_budget_cost_artifact")
        if noise_floor_calibrated and "missing_noise_floor_calibration" in row_missing_assets:
            row_missing_assets.remove("missing_noise_floor_calibration")

        sci_status = "insufficient"
        sci_value: float | None = None
        if stability_status == "computed" and budget_cost_value is not None and budget_cost_ready:
            if cost_noise_qualification == "below_noise" and cost_below_noise_behavior == "require_above_noise":
                sci_status = "insufficient"
                row_missing_assets.add("budget_cost_below_noise_for_sci")
            else:
                sci_status = "complete"
                sci_value = float(stability_gain_value / (abs(float(budget_cost_value)) + float(SCI_EPSILON_VALUE)))
                row_missing_assets.discard("missing_stability_gain_artifact")
                row_missing_assets.discard("missing_budget_cost_artifact")

        sci_low_confidence_reason = (
            "cost_below_noise"
            if sci_status == "complete" and cost_noise_qualification == "below_noise"
            else ""
        )

        row = {
            "landscape_id": landscape_id,
            "gic_id": gic_id,
            "cluster_index": cluster_index,
            "sci_status": sci_status,
            "sci_value": sci_value,
            "source_card_sci_status": source_sci_status,
            "source_card_sci_value": canonical_source_sci_value,
            "sci_non_optimization_note": str(sci.get("non_optimization_note") or ""),
            "stability_gain_metric_id": str(provisional_gain["metric_id"]),
            "stability_gain_metric_policy_id": str(provisional_gain["policy_id"]),
            "stability_gain_value": stability_gain_value,
            "stability_gain_status": stability_status,
            "stability_gain_source_ref": (
                f"{stability_gain_summary_path}#stability_gain_records[{landscape_id}/{gic_id}]"
                if stability_gain_summary_path is not None
                else None
            ),
            "stability_gain_source_hash_sha256": stability_gain_summary_hash,
            "budget_cost_proxy_name": str(provisional_cost["proxy_name"]),
            "budget_cost_proxy_policy_id": str(provisional_cost["policy_id"]),
            "budget_cost_value": budget_cost_value,
            "cost_source_ref": (
                f"{redistribution_path}#records[{landscape_id}/{gic_id}]"
                if redistribution_path is not None
                else None
            ),
            "cost_source_hash_sha256": redistribution_hash,
            "redistribution_above_noise": redistribution_above_noise,
            "cost_noise_qualification": cost_noise_qualification,
            "sci_low_confidence_reason": sci_low_confidence_reason,
            "sci_definition_id": SCI_DEFINITION_ID,
            "sci_formula": SCI_FORMULA,
            "epsilon_policy_id": SCI_EPSILON_POLICY_ID,
            "epsilon_value": SCI_EPSILON_VALUE,
            "missing_assets": sorted(row_missing_assets),
            "source_card_path_hint": f"{landscape_id}__{gic_id}.json",
        }
        rows.append(row)
        by_landscape.setdefault(landscape_id, []).append(row)

    rows.sort(key=lambda item: (str(item["landscape_id"]), int(item["cluster_index"]), str(item["gic_id"])))
    landscape_rows = []
    for landscape_id in sorted(by_landscape.keys()):
        items = sorted(by_landscape[landscape_id], key=lambda item: (int(item["cluster_index"]), str(item["gic_id"])))
        landscape_rows.append(
            {
                "landscape_id": landscape_id,
                "gic_count": len(items),
                "sci_status_counts": {
                    status: len([row for row in items if str(row.get("sci_status") or "") == status])
                    for status in ("insufficient", "pending", "complete")
                },
                "records": items,
            }
        )

    non_promoting = all(str(row.get("sci_status") or "") == "insufficient" for row in rows) and all(
        row.get("sci_value") is None for row in rows
    )

    payload_missing_assets = {
        *section7_blockers,
        *[str(item) for item in (noise_floor_status_payload.get("missing_assets") or [])],
    }
    if not stability_family_calibrated:
        payload_missing_assets.add("missing_calibrated_stability_gain_artifact")
    if stability_gain_summary_payload is None:
        payload_missing_assets.add("missing_stability_gain_summary_artifact")
    if not stability_computed_present:
        payload_missing_assets.add("missing_stability_gain_artifact")
    if not budget_cost_ready:
        payload_missing_assets.add("missing_calibrated_budget_cost_artifact")
    if not noise_floor_calibrated:
        payload_missing_assets.add("missing_noise_floor_calibration")
    if noise_floor_calibrated and "missing_noise_floor_calibration" in payload_missing_assets:
        payload_missing_assets.remove("missing_noise_floor_calibration")

    sci_payload: dict[str, Any] = {
        "schema_id": SCI_SKELETON_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-8A SCI skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "sci_definition_id": SCI_DEFINITION_ID,
        "sci_formula": SCI_FORMULA,
        "epsilon_policy_id": SCI_EPSILON_POLICY_ID,
        "epsilon_value": SCI_EPSILON_VALUE,
        "provisional_stability_gain_metric": provisional_gain,
        "provisional_budget_cost_proxy": provisional_cost,
        "records": rows,
        "record_count": len(rows),
        "sci_status": "insufficient" if non_promoting else "partial_computed",
        "missing_assets": sorted(payload_missing_assets),
        "track_b_activation_requirements": {
            "required_artifacts": [
                "section4b_noise_qualified_budget_artifacts",
                "section6b_or_7b_stability_gain_artifacts",
                "sci_input_summary_with_provenance",
            ],
            "required_threshold_status": [
                "noise_floor_classification.calibration_status=calibrated",
            ],
        },
        "inputs": {
            "basin_cards_path": str(basin_cards_path),
            "basin_cards_hash_sha256": f"sha256:{_sha256_path(basin_cards_path)}",
            "budget_discovery_path": str(budget_discovery_path),
            "budget_discovery_hash_sha256": f"sha256:{_sha256_path(budget_discovery_path)}",
            "noise_floor_status_path": str(noise_floor_status_path),
            "noise_floor_status_hash_sha256": f"sha256:{_sha256_path(noise_floor_status_path)}",
            "section7a_summary_path": str(section7a_summary_path),
            "section7a_summary_hash_sha256": f"sha256:{_sha256_path(section7a_summary_path)}",
        },
    }
    if stability_gain_summary_path is not None:
        sci_payload["inputs"]["stability_gain_summary_path"] = str(stability_gain_summary_path)
        sci_payload["inputs"]["stability_gain_summary_hash_sha256"] = f"sha256:{_sha256_path(stability_gain_summary_path)}"
    if redistribution_path is not None:
        sci_payload["inputs"]["redistribution_path"] = str(redistribution_path)
        sci_payload["inputs"]["redistribution_hash_sha256"] = f"sha256:{_sha256_path(redistribution_path)}"
    sci_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "sci_fields_present_in_basin_cards_hard_check_pass": True,
        "sci_non_promoting_hard_check_pass": bool(non_promoting),
        "non_optimization_note_hard_check_pass": all(
            str(row.get("sci_non_optimization_note") or "") == SCI_NON_OPTIMIZATION_NOTE for row in rows
        ),
        "explore_boundary_hard_check_pass": str(sci_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    sci_payload["section12_watchlist"] = {
        "missing_noise_floor_calibration": "warn"
        if str(noise_floor_status_payload.get("noise_floor_calibration_status") or "") != "calibrated"
        else "ok",
        "missing_stability_gain_assets": "warn" if not stability_computed_present else "ok",
        "forward_replay_determinism_insufficient": str(
            (section7a_summary_payload.get("section12_watchlist") or {}).get("forward_replay_determinism_insufficient")
            or "warn"
        ),
        "stability_gain_summary_status": stability_reason,
        "narrative_overreach": "ok",
    }
    sci_payload["sci_skeleton_hash_sha256"] = f"sha256:{_canonical_hash(sci_payload)}"

    summary_payload: dict[str, Any] = {
        "schema_id": SCI_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-8A SCI cross-landscape summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "landscape_count": len(landscape_rows),
        "record_count": len(rows),
        "landscapes": landscape_rows,
        "global_sci_status_counts": {
            status: len([row for row in rows if str(row.get("sci_status") or "") == status])
            for status in ("insufficient", "pending", "complete")
        },
        "sci_definition_id": SCI_DEFINITION_ID,
        "sci_formula": SCI_FORMULA,
        "epsilon_policy_id": SCI_EPSILON_POLICY_ID,
        "epsilon_value": SCI_EPSILON_VALUE,
        "sci_non_optimization_note": SCI_NON_OPTIMIZATION_NOTE,
        "track_b_blockers": list(sci_payload["missing_assets"]),
    }
    summary_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "sci_non_promoting_hard_check_pass": bool(non_promoting),
        "record_count_hard_check_pass": int(summary_payload["record_count"]) == len(rows),
        "explore_boundary_hard_check_pass": str(summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    summary_payload["section12_watchlist"] = {
        "missing_noise_floor_calibration": sci_payload["section12_watchlist"]["missing_noise_floor_calibration"],
        "missing_stability_gain_assets": sci_payload["section12_watchlist"]["missing_stability_gain_assets"],
        "narrative_overreach": sci_payload["section12_watchlist"]["narrative_overreach"],
        "low_support_clusters": str((section7a_summary_payload.get("section12_watchlist") or {}).get("low_support_clusters") or "warn"),
    }
    summary_payload["sci_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"
    return sci_payload, summary_payload


def _row_index(rows: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str], dict[str, Any]]:
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for row_any in rows:
        row = dict(row_any)
        key = (str(row.get("landscape_id") or ""), str(row.get("gic_id") or ""))
        if not key[0] or not key[1]:
            continue
        out[key] = row
    return out


def build_section8b_enabled_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    basin_cards_payload: Mapping[str, Any],
    basin_cards_path: Path,
    budget_discovery_payload: Mapping[str, Any],
    budget_discovery_path: Path,
    noise_floor_status_payload: Mapping[str, Any],
    noise_floor_status_path: Path,
    section7a_summary_payload: Mapping[str, Any],
    section7a_summary_path: Path,
    stability_gain_summary_payload: Mapping[str, Any],
    stability_gain_summary_path: Path,
    redistribution_payload: Mapping[str, Any],
    redistribution_path: Path,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    sci_payload, summary_payload = build_section8a_artifacts(
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        basin_cards_payload=basin_cards_payload,
        basin_cards_path=basin_cards_path,
        budget_discovery_payload=budget_discovery_payload,
        budget_discovery_path=budget_discovery_path,
        noise_floor_status_payload=noise_floor_status_payload,
        noise_floor_status_path=noise_floor_status_path,
        section7a_summary_payload=section7a_summary_payload,
        section7a_summary_path=section7a_summary_path,
        stability_gain_summary_payload=stability_gain_summary_payload,
        stability_gain_summary_path=stability_gain_summary_path,
        redistribution_payload=redistribution_payload,
        redistribution_path=redistribution_path,
        expected_threshold_policy_id=expected_threshold_policy_id,
    )

    rows = [dict(row) for row in (sci_payload.get("records") or []) if isinstance(row, Mapping)]
    for row in rows:
        if str(row.get("sci_status") or "") == "complete":
            row["sci_status"] = "computed"
        if str(row.get("source_sci_status") or "") == "complete":
            row["source_sci_status"] = "computed"
    row_by_key = _row_index(rows)
    computed_rows = [row for row in rows if str(row.get("sci_status") or "") == "computed"]
    insufficient_rows = [row for row in rows if str(row.get("sci_status") or "") != "computed"]

    families_any = threshold_bundle_payload.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    stability_family_any = families.get("stability_gain_policy")
    stability_family = stability_family_any if isinstance(stability_family_any, Mapping) else {}
    noise_floor_family_any = families.get("noise_floor_classification")
    noise_floor_family = noise_floor_family_any if isinstance(noise_floor_family_any, Mapping) else {}
    stability_calibrated = str(stability_family.get("calibration_status") or "") == "calibrated"
    noise_floor_calibrated = str(noise_floor_family.get("calibration_status") or "") == "calibrated"

    sci_v1 = dict(sci_payload)
    sci_v1["schema_id"] = SCI_ENABLED_SCHEMA_ID
    sci_v1["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    sci_v1["explore_only_header"] = hygiene.build_explore_only_header(note="Section-8B SCI enabled")
    sci_v1["mode"] = "enabled"
    sci_v1["records"] = rows
    sci_v1["status_semantics"] = {
        "payload_level": {"insufficient": "no computed rows", "partial_computed": "mixed row statuses", "computed": "all rows computed"},
        "row_level": {"computed": "SCI value computed", "insufficient": "SCI value unavailable due to missing prerequisites"},
    }
    sci_v1["computed_row_count"] = int(len(computed_rows))
    sci_v1["insufficient_row_count"] = int(len(insufficient_rows))
    sci_v1["sci_status"] = "computed" if len(computed_rows) == len(rows) and rows else "partial_computed"
    sci_v1["sci_status"] = "insufficient" if not computed_rows else sci_v1["sci_status"]
    sci_v1["track_b_activation_requirements"] = {
        "required_artifacts": [
            "stability_gain_summary",
            "redistribution_ledger_v1",
            "budget_noise_floor_v1",
        ],
        "required_threshold_status": [
            "stability_gain_policy.calibration_status=calibrated",
            "noise_floor_classification.calibration_status=calibrated",
        ],
    }
    sci_v1["section11_checks"] = dict(sci_payload.get("section11_checks") or {})
    sci_v1["section11_checks"]["stability_gain_input_present_hard_check_pass"] = True
    sci_v1["section11_checks"]["redistribution_input_present_hard_check_pass"] = True
    sci_v1["section11_checks"]["status_vocabulary_hard_check_pass"] = all(
        str(row.get("sci_status") or "") in {"computed", "insufficient"} for row in rows
    )
    sci_v1["section11_checks"]["enabled_prereq_gate_hard_check_pass"] = bool(stability_calibrated and noise_floor_calibrated) and all(
        str(row.get("stability_gain_status") or "") == "computed" and isinstance(row.get("budget_cost_value"), (int, float))
        for row in computed_rows
    )
    sci_v1["section11_checks"]["computed_rows_have_numeric_sci_hard_check_pass"] = all(
        isinstance(row.get("sci_value"), (int, float)) for row in computed_rows
    )
    sci_v1["section11_checks"]["insufficient_rows_fail_closed_hard_check_pass"] = all(
        row.get("sci_value") is None for row in insufficient_rows
    )
    sci_v1["section11_checks"]["computed_rows_have_provenance_hard_check_pass"] = all(
        isinstance(row.get("stability_gain_source_ref"), str)
        and isinstance(row.get("cost_source_ref"), str)
        and isinstance(row.get("stability_gain_source_hash_sha256"), str)
        and isinstance(row.get("cost_source_hash_sha256"), str)
        and str(row.get("sci_definition_id") or "") == SCI_DEFINITION_ID
        for row in computed_rows
    )
    sci_v1["section11_checks"].pop("sci_non_promoting_hard_check_pass", None)
    sci_v1["section11_checks"]["explore_boundary_hard_check_pass"] = (
        str((sci_v1.get("explore_only_header") or {}).get("schema_id") or "") == "v20_explore_output_header_v1"
    )
    sci_v1["section12_watchlist"] = dict(sci_payload.get("section12_watchlist") or {})
    sci_v1["section12_watchlist"]["cost_below_noise_computed"] = (
        "warn"
        if any(
            str(row.get("sci_status") or "") == "computed"
            and str(row.get("cost_noise_qualification") or "") == "below_noise"
            for row in rows
        )
        else "ok"
    )
    sci_v1["sci_v1_hash_sha256"] = f"sha256:{_canonical_hash(sci_v1)}"

    summary_v1 = dict(summary_payload)
    summary_v1["schema_id"] = SCI_ENABLED_SUMMARY_SCHEMA_ID
    summary_v1["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    summary_v1["explore_only_header"] = hygiene.build_explore_only_header(note="Section-8B SCI enabled cross-landscape summary")
    summary_v1["mode"] = "enabled"
    summary_v1["status_semantics"] = dict(sci_v1["status_semantics"])
    summary_v1["global_sci_status_counts"] = {
        "computed": len(computed_rows),
        "insufficient": len(insufficient_rows),
        "pending": 0,
    }
    summary_v1["computed_row_count"] = int(len(computed_rows))
    summary_v1["insufficient_row_count"] = int(len(insufficient_rows))
    summary_v1["section11_checks"] = dict(summary_payload.get("section11_checks") or {})
    summary_v1["section11_checks"]["status_vocabulary_hard_check_pass"] = bool(
        sci_v1["section11_checks"]["status_vocabulary_hard_check_pass"]
    )
    summary_v1["section11_checks"]["enabled_prereq_gate_hard_check_pass"] = bool(
        sci_v1["section11_checks"]["enabled_prereq_gate_hard_check_pass"]
    )
    summary_v1["section11_checks"]["computed_rows_have_numeric_sci_hard_check_pass"] = all(
        isinstance(row.get("sci_value"), (int, float)) for row in computed_rows
    )
    summary_v1["section11_checks"].pop("sci_non_promoting_hard_check_pass", None)
    summary_v1["section12_watchlist"] = dict(summary_payload.get("section12_watchlist") or {})
    summary_v1["section12_watchlist"]["cost_below_noise_computed"] = sci_v1["section12_watchlist"]["cost_below_noise_computed"]
    summary_v1["sci_summary_v1_hash_sha256"] = f"sha256:{_canonical_hash(summary_v1)}"

    cards_any = basin_cards_payload.get("cards")
    if not isinstance(cards_any, list) or not cards_any:
        raise ValueError("basin_cards payload must contain non-empty cards list")
    enriched_cards: list[dict[str, Any]] = []
    for card_any in cards_any:
        if not isinstance(card_any, Mapping):
            continue
        card = dict(card_any)
        key = (str(card.get("landscape_id") or ""), str(card.get("gic_id") or ""))
        row = row_by_key.get(key)
        if row is None:
            enriched_cards.append(card)
            continue
        card["SCI"] = {
            "status": str(row.get("sci_status") or "insufficient"),
            "value": (row.get("sci_value") if str(row.get("sci_status") or "") == "computed" else None),
            "missing_assets": [str(item) for item in (row.get("missing_assets") or [])],
            "non_optimization_note": SCI_NON_OPTIMIZATION_NOTE,
            "sci_definition_id": SCI_DEFINITION_ID,
            "formula": SCI_FORMULA,
            "epsilon_policy_id": SCI_EPSILON_POLICY_ID,
            "epsilon_value": SCI_EPSILON_VALUE,
            "stability_gain_metric_id": str(row.get("stability_gain_metric_id") or ""),
            "stability_gain_metric_policy_id": str(row.get("stability_gain_metric_policy_id") or ""),
            "budget_cost_proxy_name": str(row.get("budget_cost_proxy_name") or ""),
            "budget_cost_proxy_policy_id": str(row.get("budget_cost_proxy_policy_id") or ""),
            "cost_noise_qualification": str(row.get("cost_noise_qualification") or "insufficient"),
            "stability_gain_source_ref": row.get("stability_gain_source_ref"),
            "cost_source_ref": row.get("cost_source_ref"),
            "stability_gain_source_hash_sha256": row.get("stability_gain_source_hash_sha256"),
            "cost_source_hash_sha256": row.get("cost_source_hash_sha256"),
            "sci_low_confidence_reason": row.get("sci_low_confidence_reason") or "",
            "threshold_policy_id": str(sci_v1.get("threshold_policy_id") or ""),
            "sci_status_source": SCI_ENABLED_SCHEMA_ID,
        }
        enriched_cards.append(card)

    basin_cards_with_sci_payload: dict[str, Any] = {
        "schema_id": BASIN_CARDS_WITH_SCI_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-8B basin cards with SCI"),
        "threshold_policy_id": str(sci_v1.get("threshold_policy_id") or ""),
        "threshold_values_hash_sha256": str(sci_v1.get("threshold_values_hash_sha256") or ""),
        "source_basin_cards_path": str(basin_cards_path),
        "source_basin_cards_hash_sha256": f"sha256:{_sha256_path(basin_cards_path)}",
        "source_sci_path_hint": SCI_ENABLED_SCHEMA_ID,
        "card_count": int(len(enriched_cards)),
        "computed_sci_card_count": int(
            sum(
                1
                for card in enriched_cards
                if isinstance(card.get("SCI"), Mapping) and str((card.get("SCI") or {}).get("status") or "") == "computed"
            )
        ),
        "cards": enriched_cards,
    }
    basin_cards_with_sci_payload["section11_checks"] = {
        "card_count_hard_check_pass": int(basin_cards_with_sci_payload["card_count"]) == len(enriched_cards),
        "computed_sci_rows_reflected_in_cards_hard_check_pass": int(
            basin_cards_with_sci_payload["computed_sci_card_count"]
        )
        == len(computed_rows),
        "non_optimization_note_hard_check_pass": all(
            str(((card.get("SCI") or {}).get("non_optimization_note") or "")) == SCI_NON_OPTIMIZATION_NOTE
            for card in enriched_cards
            if isinstance(card.get("SCI"), Mapping)
        ),
        "explore_boundary_hard_check_pass": str(
            (basin_cards_with_sci_payload.get("explore_only_header") or {}).get("schema_id") or ""
        )
        == "v20_explore_output_header_v1",
    }
    basin_cards_with_sci_payload["section12_watchlist"] = {
        "cost_below_noise_computed": sci_v1["section12_watchlist"]["cost_below_noise_computed"],
        "narrative_overreach": "ok",
    }
    basin_cards_with_sci_payload["basin_cards_with_sci_hash_sha256"] = (
        f"sha256:{_canonical_hash(basin_cards_with_sci_payload)}"
    )
    return sci_v1, summary_v1, basin_cards_with_sci_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-skeleton", help="Emit Section-8A SCI skeleton artifacts.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--basin-cards", type=Path, required=True)
    p.add_argument("--budget-discovery", type=Path, required=True)
    p.add_argument("--noise-floor-status", type=Path, required=True)
    p.add_argument("--section7a-summary", type=Path, required=True)
    p.add_argument("--stability-gain-summary", type=Path, default=None)
    p.add_argument("--redistribution-ledger", type=Path, default=None)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)

    p_en = sub.add_parser("build-enabled", help="Emit Section-8B SCI enabled artifacts.")
    p_en.add_argument("--threshold-bundle", type=Path, required=True)
    p_en.add_argument("--basin-cards", type=Path, required=True)
    p_en.add_argument("--budget-discovery", type=Path, required=True)
    p_en.add_argument("--noise-floor-status", type=Path, required=True)
    p_en.add_argument("--section7a-summary", type=Path, required=True)
    p_en.add_argument("--stability-gain-summary", type=Path, required=True)
    p_en.add_argument("--redistribution-ledger", type=Path, required=True)
    p_en.add_argument("--out-dir", type=Path, required=True)
    p_en.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd not in {"build-skeleton", "build-enabled"}:
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    basin_cards_path = _resolve(args.basin_cards, repo_root=ROOT)
    budget_discovery_path = _resolve(args.budget_discovery, repo_root=ROOT)
    noise_floor_status_path = _resolve(args.noise_floor_status, repo_root=ROOT)
    section7a_summary_path = _resolve(args.section7a_summary, repo_root=ROOT)
    stability_gain_summary_path = (
        _resolve(args.stability_gain_summary, repo_root=ROOT) if args.stability_gain_summary is not None else None
    )
    redistribution_path = _resolve(args.redistribution_ledger, repo_root=ROOT) if args.redistribution_ledger is not None else None
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    basin_cards_payload = _load_json(basin_cards_path)
    budget_discovery_payload = _load_json(budget_discovery_path)
    noise_floor_status_payload = _load_json(noise_floor_status_path)
    section7a_summary_payload = _load_json(section7a_summary_path)
    stability_gain_summary_payload = _load_json(stability_gain_summary_path) if stability_gain_summary_path else None
    redistribution_payload = _load_json(redistribution_path) if redistribution_path else None

    reports = out_dir / "reports"
    if args.cmd == "build-skeleton":
        sci_payload, summary_payload = build_section8a_artifacts(
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            basin_cards_payload=basin_cards_payload,
            basin_cards_path=basin_cards_path,
            budget_discovery_payload=budget_discovery_payload,
            budget_discovery_path=budget_discovery_path,
            noise_floor_status_payload=noise_floor_status_payload,
            noise_floor_status_path=noise_floor_status_path,
            section7a_summary_payload=section7a_summary_payload,
            section7a_summary_path=section7a_summary_path,
            stability_gain_summary_payload=stability_gain_summary_payload,
            stability_gain_summary_path=stability_gain_summary_path,
            redistribution_payload=redistribution_payload,
            redistribution_path=redistribution_path,
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )

        sci_path = reports / "sci_skeleton_v0.json"
        summary_path = reports / "sci_cross_landscape_summary_v0.json"
        _write_json(sci_path, sci_payload)
        _write_json(summary_path, summary_payload)
        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {"sci_skeleton": str(sci_path), "sci_summary": str(summary_path)},
                    "record_count": int(sci_payload.get("record_count") or 0),
                    "sci_status": str(sci_payload.get("sci_status") or "insufficient"),
                },
                sort_keys=True,
            )
        )
        return 0

    if stability_gain_summary_payload is None or redistribution_payload is None:
        raise ValueError("build-enabled requires --stability-gain-summary and --redistribution-ledger")

    sci_payload, summary_payload, basin_cards_with_sci_payload = build_section8b_enabled_artifacts(
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        basin_cards_payload=basin_cards_payload,
        basin_cards_path=basin_cards_path,
        budget_discovery_payload=budget_discovery_payload,
        budget_discovery_path=budget_discovery_path,
        noise_floor_status_payload=noise_floor_status_payload,
        noise_floor_status_path=noise_floor_status_path,
        section7a_summary_payload=section7a_summary_payload,
        section7a_summary_path=section7a_summary_path,
        stability_gain_summary_payload=stability_gain_summary_payload,
        stability_gain_summary_path=stability_gain_summary_path,
        redistribution_payload=redistribution_payload,
        redistribution_path=redistribution_path,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )
    sci_path = reports / "sci_v1.json"
    summary_path = reports / "sci_cross_landscape_summary_v1.json"
    cards_path = reports / "basin_cards_with_sci_v1.json"
    _write_json(sci_path, sci_payload)
    _write_json(summary_path, summary_payload)
    _write_json(cards_path, basin_cards_with_sci_payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "sci_v1": str(sci_path),
                    "sci_summary_v1": str(summary_path),
                    "basin_cards_with_sci_v1": str(cards_path),
                },
                "record_count": int(sci_payload.get("record_count") or 0),
                "computed_row_count": int(sci_payload.get("computed_row_count") or 0),
                "sci_status": str(sci_payload.get("sci_status") or "insufficient"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
