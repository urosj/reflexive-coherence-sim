#!/usr/bin/env python3
"""Paper-20 Section-9A: cross-landscape synthesis (fail-closed defaults + enabled rows)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_dt_collapse_context as dt_context
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"

LANDSCAPE_SUMMARY_SCHEMA_ID = "section9a_landscape_summary_package_v0"
TYPOLOGY_RECURRENCE_SCHEMA_ID = "section9a_typology_recurrence_package_v0"
CONDITIONAL_RB_EFFECTS_SCHEMA_ID = "section9a_conditional_rb_effect_table_v0"
MODEL_DIAGNOSTICS_SCHEMA_ID = "section9a_model_diagnostics_status_v0"
SECTION9A_SUMMARY_SCHEMA_ID = "section9a_synthesis_summary_v0"
PREDICTIVE_MODEL_METRICS_SCHEMA_ID = "predictive_model_metrics_v1"
LOO_MODEL_METRICS_SCHEMA_ID = "loo_model_metrics_v1"

DEFAULT_PRIMARY_METRICS: tuple[str, ...] = ("ReturnProb", "SparkRate", "ReturnTime")
PERTURB_ARTIFACT_BLOCKER_PREFIX = "missing_artifact:perturb_"
PERTURB_ASSET_BLOCKERS: tuple[str, ...] = (
    "missing_artifact:directionality_delta_payload_v1",
    "missing_artifact:switch_event_payload_v1",
)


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


def _gic_key(*, landscape_id: str, gic_id: str) -> tuple[str, str]:
    return (str(landscape_id), str(gic_id))


def _as_list_str(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return sorted({str(item) for item in value if str(item).strip()})


def _as_ordered_list_str(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for item in value:
        text = str(item).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        out.append(text)
    return out


def _as_optional_float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _first_non_none(*values: Any) -> Any:
    for value in values:
        if value is not None:
            return value
    return None


def _normalize_bool_or_insufficient(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value).strip().lower()
    if text in {"true", "false", "insufficient"}:
        return text
    return "insufficient"


def _normalize_directionality(value: Any) -> str:
    text = str(value).strip().lower()
    if text in {"true", "false", "insufficient"}:
        return text
    return "insufficient"


def _normalize_leakage(value: Any) -> str:
    text = str(value).strip()
    if text in {"drift", "structural_leakage", "insufficient"}:
        return text
    return "insufficient"


def _normalize_sci_status(value: Any) -> str:
    text = str(value).strip()
    if text == "complete":
        return "computed"
    if text in {"computed", "insufficient", "pending", "partial_computed"}:
        return text
    return "insufficient"


def _count_values(values: Sequence[str], *, categories: Sequence[str]) -> dict[str, int]:
    out = {str(category): 0 for category in categories}
    for value in values:
        key = str(value)
        if key not in out:
            continue
        out[key] += 1
    return out


def _extract_section7_blockers(section7_summary_payload: Mapping[str, Any]) -> list[str]:
    merged = {
        *(_as_list_str(section7_summary_payload.get("track_b_blockers"))),
        *(_as_list_str(section7_summary_payload.get("track_b_blockers_remaining"))),
    }
    return sorted(merged)


def _has_missing_perturb_assets(blockers: Sequence[str]) -> bool:
    for item in blockers:
        text = str(item)
        if text.startswith(PERTURB_ARTIFACT_BLOCKER_PREFIX):
            return True
        if text in PERTURB_ASSET_BLOCKERS:
            return True
    return False


def _extract_primary_metrics(threshold_bundle_payload: Mapping[str, Any]) -> tuple[list[str], str]:
    families_any = threshold_bundle_payload.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    directionality = families.get("directionality_materiality")
    directionality = directionality if isinstance(directionality, Mapping) else {}
    primary = _as_ordered_list_str(directionality.get("primary_metrics"))
    if not primary:
        primary = list(DEFAULT_PRIMARY_METRICS)
    calibration_status = str(directionality.get("calibration_status") or "insufficient")
    return primary, calibration_status


def _assignments_index(
    assignments_payload: Mapping[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[tuple[str, str], dict[str, Any]]]:
    landscapes_any = assignments_payload.get("landscapes")
    if not isinstance(landscapes_any, list) or not landscapes_any:
        raise ValueError("gic_assignments.landscapes must be a non-empty list")

    landscape_index: dict[str, dict[str, Any]] = {}
    gic_index: dict[tuple[str, str], dict[str, Any]] = {}
    for landscape_any in landscapes_any:
        if not isinstance(landscape_any, Mapping):
            continue
        landscape = dict(landscape_any)
        landscape_id = str(landscape.get("landscape_id") or "")
        if not landscape_id:
            continue
        assignments = landscape.get("assignments")
        assignments = assignments if isinstance(assignments, list) else []
        quantile_guardrail = landscape.get("quantile_guardrail")
        quantile_guardrail = quantile_guardrail if isinstance(quantile_guardrail, Mapping) else {}
        landscape_total = int(landscape.get("n_rows") or len(assignments))
        landscape_record = {
            "landscape_id": landscape_id,
            "n_rows": landscape_total,
            "quantile_degenerate": bool(quantile_guardrail.get("quantile_degenerate")),
            "degenerate_features": _as_list_str(quantile_guardrail.get("degenerate_features")),
            "gic_keys": set(),
        }
        landscape_index[landscape_id] = landscape_record

        for row_any in assignments:
            if not isinstance(row_any, Mapping):
                continue
            row = dict(row_any)
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)
            cur = gic_index.setdefault(
                key,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": int(row.get("cluster_index", 0)),
                    "row_count": 0,
                    "typology_tags": set(),
                },
            )
            cur["row_count"] = int(cur["row_count"]) + 1
            cur["typology_tags"].update(_as_list_str(row.get("typology_tags")))
            landscape_record["gic_keys"].add(key)

    # Canonicalize mutable helper sets.
    for landscape in landscape_index.values():
        landscape["gic_keys"] = sorted(list(landscape["gic_keys"]))
    for gic in gic_index.values():
        gic["typology_tags"] = sorted(list(gic["typology_tags"]))
    return landscape_index, gic_index


def _card_index(basin_cards_payload: Mapping[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    cards_any = basin_cards_payload.get("cards")
    cards = cards_any if isinstance(cards_any, list) else []
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for card_any in cards:
        if not isinstance(card_any, Mapping):
            continue
        card = dict(card_any)
        key = _gic_key(landscape_id=str(card.get("landscape_id") or ""), gic_id=str(card.get("gic_id") or ""))
        out[key] = card
    return out


def _ledger_index(redistribution_payload: Mapping[str, Any]) -> tuple[dict[tuple[str, str], dict[str, Any]], str, list[str]]:
    records_any = redistribution_payload.get("records")
    records = records_any if isinstance(records_any, list) else []
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for rec_any in records:
        if not isinstance(rec_any, Mapping):
            continue
        rec = dict(rec_any)
        key = _gic_key(landscape_id=str(rec.get("landscape_id") or ""), gic_id=str(rec.get("gic_id") or ""))
        out[key] = rec
    noise_floor_status = str(redistribution_payload.get("noise_floor_calibration_status") or "insufficient")
    missing_assets = _as_list_str(redistribution_payload.get("missing_assets"))
    return out, noise_floor_status, missing_assets


def _sci_index(sci_summary_payload: Mapping[str, Any]) -> tuple[dict[tuple[str, str], dict[str, Any]], list[str]]:
    landscapes_any = sci_summary_payload.get("landscapes")
    landscapes = landscapes_any if isinstance(landscapes_any, list) else []
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for landscape_any in landscapes:
        if not isinstance(landscape_any, Mapping):
            continue
        landscape = dict(landscape_any)
        for rec_any in landscape.get("records") or []:
            if not isinstance(rec_any, Mapping):
                continue
            rec = dict(rec_any)
            key = _gic_key(landscape_id=str(rec.get("landscape_id") or ""), gic_id=str(rec.get("gic_id") or ""))
            out[key] = rec
    blockers = _as_list_str(sci_summary_payload.get("track_b_blockers"))
    return out, blockers


def _model_metrics_index(
    payload: Mapping[str, Any] | None,
    *,
    required_mapping_key: str,
    expected_threshold_policy_id: str,
    expected_schema_id: str,
) -> dict[tuple[str, str], dict[str, Any]]:
    if not isinstance(payload, Mapping):
        return {}
    schema_id = str(payload.get("schema_id") or "")
    if schema_id != expected_schema_id:
        raise ValueError(f"Unexpected {required_mapping_key} schema_id: expected={expected_schema_id!r} observed={schema_id!r}")
    threshold_policy_id = str(payload.get("threshold_policy_id") or "")
    if threshold_policy_id != expected_threshold_policy_id:
        raise ValueError(
            f"Unexpected threshold_policy_id in {required_mapping_key} artifact: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )
    records_any = payload.get("records")
    records = records_any if isinstance(records_any, list) else []
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for rec_any in records:
        if not isinstance(rec_any, Mapping):
            continue
        rec = dict(rec_any)
        landscape_id = str(rec.get("landscape_id") or "")
        gic_id = str(rec.get("gic_id") or "")
        if not landscape_id or not gic_id:
            continue
        if required_mapping_key not in rec and required_mapping_key != "loo_metrics":
            continue
        out[_gic_key(landscape_id=landscape_id, gic_id=gic_id)] = rec
    return out


def _landscape_records(
    *,
    landscape_index: Mapping[str, Mapping[str, Any]],
    assignment_gics: Mapping[tuple[str, str], Mapping[str, Any]],
    card_by_gic: Mapping[tuple[str, str], Mapping[str, Any]],
    ledger_by_gic: Mapping[tuple[str, str], Mapping[str, Any]],
    sci_by_gic: Mapping[tuple[str, str], Mapping[str, Any]],
    noise_floor_calibration_status: str,
    dt_context_by_cell: Mapping[str, Mapping[str, Any]],
    dt_context_branch_summary: Mapping[str, Any],
) -> list[dict[str, Any]]:
    all_keys = sorted(set(assignment_gics.keys()) | set(card_by_gic.keys()), key=lambda item: (item[0], item[1]))
    rows: list[dict[str, Any]] = []

    for key in all_keys:
        landscape_id, gic_id = key
        landscape = dict(landscape_index.get(landscape_id) or {})
        assignment = dict(assignment_gics.get(key) or {})
        card = dict(card_by_gic.get(key) or {})
        ledger = dict(ledger_by_gic.get(key) or {})
        sci = dict(sci_by_gic.get(key) or {})

        n_runs_in_gic = int(card.get("n_runs_in_gic") or assignment.get("row_count") or 0)
        n_rows_landscape = int(landscape.get("n_rows") or 0)
        occupancy_share = (float(n_runs_in_gic) / float(n_rows_landscape)) if n_rows_landscape > 0 else None
        typology_tags = _as_list_str(card.get("typology_tags")) or _as_list_str(assignment.get("typology_tags"))

        # Prefer per-row SCI summary missing-assets when available; basin-card lists can be stale
        # after downstream policy bumps/reruns.
        sci_missing_assets = _as_list_str(sci.get("missing_assets"))
        if sci:
            missing_assets = set(sci_missing_assets)
        else:
            missing_assets = set(_as_list_str((card.get("perturb_and_return") or {}).get("missing_assets")))
            missing_assets.update(_as_list_str((card.get("SCI") or {}).get("missing_assets")))
        if noise_floor_calibration_status != "calibrated":
            missing_assets.add("missing_noise_floor_calibration")
        else:
            missing_assets.discard("missing_noise_floor_calibration")
        ledger_reason = str(ledger.get("insufficient_reason") or "").strip()
        if ledger_reason:
            missing_assets.add(f"redistribution:{ledger_reason}")
        if not bool(ledger.get("lane_labels_available", False)):
            missing_assets.add("missing_lane_labels_for_occupancy_shift")

        card_sci_status = str((card.get("SCI") or {}).get("status") or "")
        sci_summary_status = str(sci.get("sci_status") or "")
        if card_sci_status in {"", "insufficient"} and sci_summary_status:
            effective_sci_status = sci_summary_status
        else:
            effective_sci_status = card_sci_status or sci_summary_status or "insufficient"
        if effective_sci_status == "complete":
            effective_sci_status = "computed"
        sci_summary_value = sci.get("sci_value")
        card_sci_value = (card.get("SCI") or {}).get("value")
        effective_sci_value = None
        if str(effective_sci_status) == "computed":
            if isinstance(sci_summary_value, (int, float)):
                effective_sci_value = float(sci_summary_value)
            elif isinstance(card_sci_value, (int, float)):
                effective_sci_value = float(card_sci_value)
        sci_low_confidence_reason = str(sci.get("sci_low_confidence_reason") or (card.get("SCI") or {}).get("sci_low_confidence_reason") or "")
        cell_key = dt_context.normalize_cell_key(landscape_id)
        dt_row = dict(dt_context_by_cell.get(cell_key) or {})
        if not dt_row:
            dt_row = {
                "cell_key": cell_key,
                "status": "insufficient",
                "routeb_informative": None,
                "dip_positive_stable": None,
                "control_negative_stable": None,
                "shift_negative_stable": None,
                "confidence_labels": [],
                "confidence_pair_labels": [],
                "indeterminate_confidence_present": False,
                "hypothesis_tags": [],
                "hypothesis_pair_labels": [],
                "window_policy_dependency_confirmed": dt_context_branch_summary.get("window_policy_dependency_confirmed"),
                "regime_dependency_confirmed": dt_context_branch_summary.get("regime_dependency_confirmed"),
                "no_switch_events_regime": str(dt_context_branch_summary.get("no_switch_events_regime") or "insufficient"),
                "non_promoting": True,
                "context_scope_level": "cell_level_shared_across_gics",
                "context_scope_note": (
                    "dt-collapse context is shared at landscape/cell level and reused across GIC rows; "
                    "it is non-gating interpretive context, not GIC-specific evidence."
                ),
                "missing_assets": _as_list_str(dt_context_branch_summary.get("missing_assets")),
            }

        rows.append(
            {
                "landscape_id": landscape_id,
                "gic_id": gic_id,
                "cluster_index": int(card.get("cluster_index") or assignment.get("cluster_index") or 0),
                "n_runs_in_gic": n_runs_in_gic,
                "n_rows_landscape": n_rows_landscape,
                "occupancy_share_all_runs": occupancy_share,
                "typology_tags": typology_tags,
                "quantile_degenerate": bool(card.get("quantile_degenerate", landscape.get("quantile_degenerate", False))),
                "low_support_cluster": bool(card.get("low_support_cluster", False)),
                "guardrail_status": dict(card.get("guardrail_status") or {}),
                "directionality_confirmed": str(_first_non_none(card.get("directionality_confirmed"), "insufficient")),
                "history_stratification_status": str(card.get("history_stratification_status") or "insufficient"),
                "redistribution_above_noise": _first_non_none(
                    card.get("redistribution_above_noise"),
                    ledger.get("redistribution_above_noise"),
                    "insufficient",
                ),
                "leakage_classification": str(
                    _first_non_none(card.get("leakage_classification"), ledger.get("leakage_classification"), "insufficient")
                ),
                "sci_status": str(effective_sci_status),
                "sci_value": effective_sci_value,
                "sci_low_confidence_reason": sci_low_confidence_reason,
                "dt_collapse_context": dt_row,
                "dt_collapse_context_status": str(dt_row.get("status") or "insufficient"),
                "dt_collapse_routeb_informative": dt_row.get("routeb_informative"),
                "dt_collapse_confidence_labels": _as_ordered_list_str(dt_row.get("confidence_labels")),
                "dt_collapse_hypothesis_tags": _as_ordered_list_str(dt_row.get("hypothesis_tags")),
                "model_generalization_ok": str(_first_non_none(card.get("model_generalization_ok"), "insufficient")),
                "missing_assets": sorted(missing_assets),
            }
        )
    rows.sort(key=lambda item: (str(item["landscape_id"]), int(item["cluster_index"]), str(item["gic_id"])))
    return rows


def _build_landscape_summary_payload(
    *,
    rows: Sequence[Mapping[str, Any]],
    threshold_policy_id: str,
    threshold_values_hash_sha256: str,
    inputs: Mapping[str, str],
    dt_context_branch_summary: Mapping[str, Any],
) -> dict[str, Any]:
    by_landscape: dict[str, list[dict[str, Any]]] = {}
    for row_any in rows:
        row = dict(row_any)
        by_landscape.setdefault(str(row["landscape_id"]), []).append(row)

    landscapes = []
    for landscape_id in sorted(by_landscape.keys()):
        records = sorted(
            by_landscape[landscape_id],
            key=lambda item: (int(item["cluster_index"]), str(item["gic_id"])),
        )
        n_rows_landscape = int(records[0].get("n_rows_landscape", 0)) if records else 0
        landscapes.append(
            {
                "landscape_id": landscape_id,
                "n_rows_landscape": n_rows_landscape,
                "gic_count": len(records),
                "quantile_degenerate_any": any(bool(item.get("quantile_degenerate")) for item in records),
                "low_support_cluster_any": any(bool(item.get("low_support_cluster")) for item in records),
                "records": records,
            }
        )

    payload: dict[str, Any] = {
        "schema_id": LANDSCAPE_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9A landscape summary package"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "landscape_count": len(landscapes),
        "gic_record_count": len(rows),
        "landscapes": landscapes,
        "dt_collapse_context_branch": dict(dt_context_branch_summary),
        "inputs": dict(inputs),
    }
    payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "record_count_hard_check_pass": int(payload["gic_record_count"]) == sum(
            len(item.get("records") or []) for item in landscapes
        ),
        "guardrail_fields_present_hard_check_pass": all("guardrail_status" in row for row in rows),
    }
    payload["section12_watchlist"] = {
        "quantile_degenerate": "warn" if any(bool(row.get("quantile_degenerate")) for row in rows) else "ok",
        "low_support_clusters": "warn" if any(bool(row.get("low_support_cluster")) for row in rows) else "ok",
        "narrative_overreach": "ok",
    }
    payload["landscape_summary_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _build_typology_recurrence_payload(
    *,
    rows: Sequence[Mapping[str, Any]],
    threshold_policy_id: str,
    threshold_values_hash_sha256: str,
    inputs: Mapping[str, str],
) -> dict[str, Any]:
    tag_map: dict[str, dict[str, Any]] = {}
    for row_any in rows:
        row = dict(row_any)
        for tag in _as_list_str(row.get("typology_tags")):
            cur = tag_map.setdefault(
                tag,
                {
                    "typology_tag": tag,
                    "landscapes": set(),
                    "gic_records": [],
                },
            )
            cur["landscapes"].add(str(row["landscape_id"]))
            cur["gic_records"].append(
                {
                    "landscape_id": str(row["landscape_id"]),
                    "gic_id": str(row["gic_id"]),
                    "cluster_index": int(row["cluster_index"]),
                }
            )

    recurrence = []
    for tag in sorted(tag_map.keys()):
        item = tag_map[tag]
        gic_records = sorted(
            list(item["gic_records"]),
            key=lambda rec: (str(rec["landscape_id"]), int(rec["cluster_index"]), str(rec["gic_id"])),
        )
        tagged_rows = [dict(row) for row in rows if tag in _as_list_str(row.get("typology_tags"))]
        by_landscape: dict[str, list[dict[str, Any]]] = {}
        for tagged in tagged_rows:
            lid = str(tagged.get("landscape_id") or "")
            if not lid:
                continue
            by_landscape.setdefault(lid, []).append(tagged)

        directionality_values = [_normalize_directionality(row.get("directionality_confirmed")) for row in tagged_rows]
        redistribution_values = [_normalize_bool_or_insufficient(row.get("redistribution_above_noise")) for row in tagged_rows]
        leakage_values = [_normalize_leakage(row.get("leakage_classification")) for row in tagged_rows]
        sci_status_values = [_normalize_sci_status(row.get("sci_status")) for row in tagged_rows]

        landscape_comparisons: list[dict[str, Any]] = []
        for lid in sorted(by_landscape.keys()):
            lrows = by_landscape[lid]
            l_dir = [_normalize_directionality(row.get("directionality_confirmed")) for row in lrows]
            l_redist = [_normalize_bool_or_insufficient(row.get("redistribution_above_noise")) for row in lrows]
            l_leak = [_normalize_leakage(row.get("leakage_classification")) for row in lrows]
            l_sci = [_normalize_sci_status(row.get("sci_status")) for row in lrows]
            landscape_comparisons.append(
                {
                    "landscape_id": lid,
                    "gic_count": len(lrows),
                    "directionality_counts": _count_values(l_dir, categories=("true", "false", "insufficient")),
                    "redistribution_above_noise_counts": _count_values(
                        l_redist, categories=("true", "false", "insufficient")
                    ),
                    "leakage_classification_counts": _count_values(
                        l_leak, categories=("drift", "structural_leakage", "insufficient")
                    ),
                    "sci_status_counts": _count_values(
                        l_sci, categories=("computed", "insufficient", "pending", "partial_computed")
                    ),
                }
            )

        recurrence.append(
            {
                "typology_tag": tag,
                "landscape_count": len(item["landscapes"]),
                "gic_count": len(gic_records),
                "landscapes": sorted(item["landscapes"]),
                "gic_records": gic_records,
                "perturb_noisefloor_comparisons": {
                    "directionality_counts": _count_values(directionality_values, categories=("true", "false", "insufficient")),
                    "redistribution_above_noise_counts": _count_values(
                        redistribution_values, categories=("true", "false", "insufficient")
                    ),
                    "leakage_classification_counts": _count_values(
                        leakage_values, categories=("drift", "structural_leakage", "insufficient")
                    ),
                    "sci_status_counts": _count_values(
                        sci_status_values, categories=("computed", "insufficient", "pending", "partial_computed")
                    ),
                    "landscape_comparisons": landscape_comparisons,
                },
            }
        )

    payload: dict[str, Any] = {
        "schema_id": TYPOLOGY_RECURRENCE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9A typology recurrence"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "typology_tag_count": len(recurrence),
        "recurrence": recurrence,
        "inputs": dict(inputs),
    }
    payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "deterministic_tag_sort_hard_check_pass": recurrence == sorted(recurrence, key=lambda item: str(item["typology_tag"])),
        "perturb_noisefloor_comparison_fields_present_hard_check_pass": all(
            isinstance((item.get("perturb_noisefloor_comparisons") or {}).get("directionality_counts"), Mapping)
            and isinstance((item.get("perturb_noisefloor_comparisons") or {}).get("redistribution_above_noise_counts"), Mapping)
            and isinstance((item.get("perturb_noisefloor_comparisons") or {}).get("leakage_classification_counts"), Mapping)
            and isinstance((item.get("perturb_noisefloor_comparisons") or {}).get("sci_status_counts"), Mapping)
            and isinstance((item.get("perturb_noisefloor_comparisons") or {}).get("landscape_comparisons"), list)
            for item in recurrence
        ),
    }
    payload["section12_watchlist"] = {
        "low_support_clusters": "warn" if any(bool(row.get("low_support_cluster")) for row in rows) else "ok",
        "narrative_overreach": "ok",
    }
    payload["typology_recurrence_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _build_conditional_rb_effect_payload(
    *,
    rows: Sequence[Mapping[str, Any]],
    card_by_gic: Mapping[tuple[str, str], Mapping[str, Any]],
    primary_metrics: Sequence[str],
    directionality_calibration_status: str,
    noise_floor_calibration_status: str,
    section7_blockers: Sequence[str],
    ledger_missing_assets: Sequence[str],
    threshold_policy_id: str,
    threshold_values_hash_sha256: str,
    inputs: Mapping[str, str],
) -> dict[str, Any]:
    missing_perturb_assets = _has_missing_perturb_assets(section7_blockers)
    required_assets_set = {
        *[str(item) for item in section7_blockers],
        *[str(item) for item in ledger_missing_assets],
    }
    if noise_floor_calibration_status != "calibrated":
        required_assets_set.add("missing_artifact:budget_noise_floor_v1")
    required_assets = sorted(required_assets_set)
    records: list[dict[str, Any]] = []
    numeric_fields = (
        "rb_on_metric_value",
        "rb_off_metric_value",
        "delta_rb_on_minus_rb_off",
        "stability_gain_rb_off_minus_rb_on",
    )
    metric_order = {str(metric): idx for idx, metric in enumerate(primary_metrics)}
    expected_computed_from_pairs = 0
    mixed_device_source_ok = True
    for row_any in rows:
        row = dict(row_any)
        gic_key = _gic_key(landscape_id=str(row["landscape_id"]), gic_id=str(row["gic_id"]))
        card_any = card_by_gic.get(gic_key)
        card = dict(card_any) if isinstance(card_any, Mapping) else {}
        perturb = card.get("perturb_and_return") if isinstance(card.get("perturb_and_return"), Mapping) else {}
        perturb_cells = perturb.get("cells") if isinstance(perturb.get("cells"), list) else []
        device_classes = [str(item) for item in perturb.get("device_classes") or [] if str(item).strip()]
        if perturb_cells:
            if bool(perturb.get("mixed_device_rejected", False)) or len(set(device_classes)) > 1:
                mixed_device_source_ok = False
        paired_cells: dict[tuple[str, str], dict[str, float]] = {}
        for cell_any in perturb_cells:
            if not isinstance(cell_any, Mapping):
                continue
            delta_type = str(cell_any.get("delta_type") or "")
            epsilon_label = str(cell_any.get("epsilon_label") or "")
            lane = str(cell_any.get("lane") or "")
            mean_value = _as_optional_float(cell_any.get("mean_return_distance_l1"))
            if not delta_type or not epsilon_label or lane not in {"RB_on", "RB_off"} or mean_value is None:
                continue
            slot = paired_cells.setdefault((delta_type, epsilon_label), {})
            slot[lane] = mean_value
            sample_count = cell_any.get("sample_count")
            if isinstance(sample_count, int):
                slot[f"sample_count_{lane}"] = float(sample_count)

        row_required_assets = sorted({*required_assets_set, *[str(item) for item in row.get("missing_assets") or []]})
        context = {
            "directionality_confirmed": str(row.get("directionality_confirmed") or "insufficient"),
            "redistribution_above_noise": row.get("redistribution_above_noise"),
            "leakage_classification": str(row.get("leakage_classification") or "insufficient"),
            "sci_status": str(row.get("sci_status") or "insufficient"),
            "sci_value": row.get("sci_value"),
            "sci_low_confidence_reason": str(row.get("sci_low_confidence_reason") or ""),
            "dt_collapse_context_status": str(row.get("dt_collapse_context_status") or "insufficient"),
            "dt_collapse_routeb_informative": row.get("dt_collapse_routeb_informative"),
            "dt_collapse_confidence_labels": _as_ordered_list_str(row.get("dt_collapse_confidence_labels")),
            "dt_collapse_hypothesis_tags": _as_ordered_list_str(row.get("dt_collapse_hypothesis_tags")),
        }
        for metric_id in primary_metrics:
            records.append(
                {
                    "landscape_id": str(row["landscape_id"]),
                    "gic_id": str(row["gic_id"]),
                    "cluster_index": int(row["cluster_index"]),
                    "metric_id": str(metric_id),
                    "delta_type": None,
                    "epsilon_label": None,
                    "rb_on_metric_value": None,
                    "rb_off_metric_value": None,
                    "delta_rb_on_minus_rb_off": None,
                    "stability_gain_rb_off_minus_rb_on": None,
                    "rb_effect_status": "insufficient",
                    "insufficient_reason": (
                        "section9a_trackA_missing_perturb_or_noise_assets"
                        if missing_perturb_assets or noise_floor_calibration_status != "calibrated"
                        else "metric_not_available_in_current_perturb_contract"
                    ),
                    "required_assets": row_required_assets,
                    "directionality_calibration_status": directionality_calibration_status,
                    "noise_floor_calibration_status": noise_floor_calibration_status,
                    **context,
                }
            )

        for delta_type, epsilon_label in sorted(paired_cells.keys(), key=lambda item: (item[0], item[1])):
            pair = paired_cells[(delta_type, epsilon_label)]
            rb_on = _as_optional_float(pair.get("RB_on"))
            rb_off = _as_optional_float(pair.get("RB_off"))
            if rb_on is None or rb_off is None:
                records.append(
                    {
                        "landscape_id": str(row["landscape_id"]),
                        "gic_id": str(row["gic_id"]),
                        "cluster_index": int(row["cluster_index"]),
                        "metric_id": "return_distance_l1",
                        "delta_type": delta_type,
                        "epsilon_label": epsilon_label,
                        # Keep fail-closed semantics strict: insufficient rows carry no numeric RB outputs.
                        "rb_on_metric_value": None,
                        "rb_off_metric_value": None,
                        "delta_rb_on_minus_rb_off": None,
                        "stability_gain_rb_off_minus_rb_on": None,
                        "rb_effect_status": "insufficient",
                        "insufficient_reason": "missing_lane_pair_for_return_distance_l1",
                        "required_assets": row_required_assets,
                        "directionality_calibration_status": directionality_calibration_status,
                        "noise_floor_calibration_status": noise_floor_calibration_status,
                        **context,
                    }
                )
                continue
            expected_computed_from_pairs += 1
            sample_count_on = _as_optional_float(pair.get("sample_count_RB_on"))
            sample_count_off = _as_optional_float(pair.get("sample_count_RB_off"))
            records.append(
                {
                    "landscape_id": str(row["landscape_id"]),
                    "gic_id": str(row["gic_id"]),
                    "cluster_index": int(row["cluster_index"]),
                    "metric_id": "return_distance_l1",
                    "delta_type": delta_type,
                    "epsilon_label": epsilon_label,
                    "rb_on_metric_value": rb_on,
                    "rb_off_metric_value": rb_off,
                    "delta_rb_on_minus_rb_off": rb_on - rb_off,
                    "stability_gain_rb_off_minus_rb_on": rb_off - rb_on,
                    "rb_effect_status": "computed",
                    "insufficient_reason": "",
                    "required_assets": row_required_assets,
                    "directionality_calibration_status": directionality_calibration_status,
                    "noise_floor_calibration_status": noise_floor_calibration_status,
                    "sample_count_rb_on": int(sample_count_on) if sample_count_on is not None else None,
                    "sample_count_rb_off": int(sample_count_off) if sample_count_off is not None else None,
                    **context,
                }
            )

    if "return_distance_l1" not in metric_order:
        metric_order["return_distance_l1"] = len(metric_order)
    records.sort(
        key=lambda item: (
            str(item["landscape_id"]),
            int(item["cluster_index"]),
            str(item["gic_id"]),
            int(metric_order.get(str(item["metric_id"]), 10_000)),
            str(item["metric_id"]),
            str(item.get("delta_type") or ""),
            str(item.get("epsilon_label") or ""),
        )
    )

    computed_count = sum(1 for item in records if str(item.get("rb_effect_status") or "") == "computed")
    insufficient_count = sum(1 for item in records if str(item.get("rb_effect_status") or "") == "insufficient")
    verdict = "partial_computed" if computed_count > 0 and insufficient_count > 0 else ("computed" if computed_count > 0 else "insufficient")
    computed_keys = [
        (
            str(item.get("landscape_id") or ""),
            str(item.get("gic_id") or ""),
            str(item.get("metric_id") or ""),
            str(item.get("delta_type") or ""),
            str(item.get("epsilon_label") or ""),
        )
        for item in records
        if str(item.get("rb_effect_status") or "") == "computed"
    ]
    computed_unique_keys = len(computed_keys) == len(set(computed_keys))

    payload: dict[str, Any] = {
        "schema_id": CONDITIONAL_RB_EFFECTS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9A conditional RB effect table"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "primary_metrics": [str(metric) for metric in primary_metrics],
        "record_count": len(records),
        "records": records,
        "verdict": verdict,
        "missing_assets": list(required_assets),
        "n_computed_records": computed_count,
        "n_insufficient_records": insufficient_count,
        "rb_effect_sign_convention": "delta_rb_on_minus_rb_off = rb_on - rb_off",
        "stability_gain_sign_convention": "stability_gain_rb_off_minus_rb_on = rb_off - rb_on (positive means RB_on improvement for return_distance_l1)",
        "inputs": dict(inputs),
    }
    row_fail_closed_contract_ok = True
    for item in records:
        status = str(item.get("rb_effect_status") or "")
        insufficient_reason = str(item.get("insufficient_reason") or "").strip()
        if status == "computed":
            if not (
                isinstance(item.get("rb_on_metric_value"), (int, float))
                and isinstance(item.get("rb_off_metric_value"), (int, float))
                and isinstance(item.get("delta_rb_on_minus_rb_off"), (int, float))
                and isinstance(item.get("stability_gain_rb_off_minus_rb_on"), (int, float))
                and not insufficient_reason
            ):
                row_fail_closed_contract_ok = False
                break
            continue
        if status == "insufficient":
            if not insufficient_reason:
                row_fail_closed_contract_ok = False
                break
            if any(item.get(field) is not None for field in numeric_fields):
                row_fail_closed_contract_ok = False
                break
            continue
        row_fail_closed_contract_ok = False
        break

    computed_consistent = bool(row_fail_closed_contract_ok)
    payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "conditional_rb_fail_closed_hard_check_pass": bool(row_fail_closed_contract_ok),
        "conditional_rb_consistency_hard_check_pass": bool(computed_consistent),
        "computed_rows_unique_key_hard_check_pass": bool(computed_unique_keys),
        "computed_rows_match_paired_cells_hard_check_pass": int(computed_count) == int(expected_computed_from_pairs),
        "no_mixed_device_source_hard_check_pass": bool(mixed_device_source_ok),
        "record_count_hard_check_pass": int(payload["record_count"]) == len(records),
    }
    payload["section12_watchlist"] = {
        "missing_noise_floor_calibration": "warn" if noise_floor_calibration_status != "calibrated" else "ok",
        "missing_perturb_assets": "warn" if missing_perturb_assets else "ok",
        "narrative_overreach": "ok",
    }
    payload["conditional_rb_effect_table_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _build_model_diagnostics_payload(
    *,
    model_rows: Sequence[Mapping[str, Any]],
    model_generalization_calibration_status: str,
    model_generalization_insufficient_reason: str,
    predictive_artifacts_present: bool,
    loo_artifacts_present: bool,
    threshold_policy_id: str,
    threshold_values_hash_sha256: str,
    inputs: Mapping[str, str],
) -> dict[str, Any]:
    predictive_records = 0
    loo_records = 0
    predictive_rows_computed = 0
    loo_rows_computed = 0
    observed_model_generalization: str | None = None
    for row_any in model_rows:
        row = dict(row_any)
        predictive_model = row.get("predictive_model")
        model_metrics = row.get("model_metrics")
        loo_metrics = row.get("loo_metrics")
        if isinstance(predictive_model, Mapping) and isinstance(model_metrics, Mapping):
            predictive_records += 1
            fit_status = str(predictive_model.get("fit_status") or predictive_model.get("status") or "computed")
            if fit_status in {"computed", "complete"}:
                predictive_rows_computed += 1
        if isinstance(loo_metrics, Mapping):
            loo_records += 1
            loo_status = str(row.get("loo_status") or row.get("status") or loo_metrics.get("status") or "computed")
            if loo_status in {"computed", "complete"}:
                loo_rows_computed += 1
        if "model_generalization_ok" in row:
            observed_model_generalization = str(row.get("model_generalization_ok") or "insufficient")

    model_generalization_ok = "insufficient"
    status = "insufficient"
    insufficient_reason = "section9a_trackA_no_predictive_model_assets"
    missing_assets = [
        "missing_artifact:predictive_model_metrics_v1",
        "missing_artifact:loo_model_metrics_v1",
    ]
    if predictive_records > 0 and loo_records == 0:
        insufficient_reason = "predictive_assets_present_without_loo_authoritative_metrics"
        missing_assets = ["missing_artifact:loo_model_metrics_v1"]
    elif predictive_records == 0 and loo_records > 0:
        insufficient_reason = "loo_assets_present_without_predictive_metrics"
        missing_assets = ["missing_artifact:predictive_model_metrics_v1"]
    elif predictive_records > 0 and loo_records > 0:
        missing_assets = []
        if predictive_rows_computed > 0 and loo_rows_computed > 0:
            status = "complete"
            insufficient_reason = ""
        else:
            insufficient_reason = "predictive_or_loo_assets_present_without_computed_rows"

    if status == "complete":
        if model_generalization_calibration_status != "calibrated":
            model_generalization_ok = "insufficient"
            missing_assets.append("uncalibrated_threshold_family:model_generalization_thresholds")
        else:
            model_generalization_ok = observed_model_generalization or "pending"
    else:
        model_generalization_ok = "insufficient"

    fail_closed_generalization = not (
        model_generalization_calibration_status != "calibrated"
        and guardrails.verdict_is_promoting(model_generalization_ok, require_calibrated=False)
    )

    payload: dict[str, Any] = {
        "schema_id": MODEL_DIAGNOSTICS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9A model diagnostics status"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "status": status,
        "insufficient_reason": insufficient_reason,
        "missing_assets": sorted(set(missing_assets)),
        "predictive_artifacts_present": bool(predictive_artifacts_present),
        "loo_artifacts_present": bool(loo_artifacts_present),
        "diagnostics_artifact_completeness": "complete"
        if bool(predictive_artifacts_present and loo_artifacts_present)
        else "insufficient",
        "policy_completeness": "complete" if model_generalization_calibration_status == "calibrated" else "insufficient",
        "model_generalization_calibration_status": model_generalization_calibration_status,
        "model_generalization_calibration_insufficient_reason": (
            model_generalization_insufficient_reason if model_generalization_calibration_status != "calibrated" else ""
        ),
        "n_predictive_records_detected": predictive_records,
        "n_loo_records_detected": loo_records,
        "n_predictive_rows_computed": predictive_rows_computed,
        "n_loo_rows_computed": loo_rows_computed,
        "model_generalization_ok": model_generalization_ok,
        "inputs": dict(inputs),
    }
    payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "loo_authoritative_guard_hard_check_pass": not (status == "complete" and int(payload["n_loo_rows_computed"]) <= 0),
        "computed_row_parity_hard_check_pass": not (
            status == "complete"
            and (int(payload["n_predictive_rows_computed"]) <= 0 or int(payload["n_loo_rows_computed"]) <= 0)
        ),
        "artifact_vs_policy_separation_hard_check_pass": bool(
            payload["diagnostics_artifact_completeness"] in {"complete", "insufficient"}
            and payload["policy_completeness"] in {"complete", "insufficient"}
        ),
        "model_generalization_fail_closed_hard_check_pass": bool(fail_closed_generalization),
    }
    payload["section12_watchlist"] = {
        "model_overfit_risk": "warn"
        if status != "complete" or model_generalization_calibration_status != "calibrated"
        else "ok",
        "narrative_overreach": "ok"
        if str(payload["model_generalization_ok"] or "insufficient") in {"insufficient", "pending", "false"}
        else "warn",
    }
    payload["model_diagnostics_status_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def build_section9a_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    redistribution_payload: Mapping[str, Any],
    redistribution_path: Path,
    basin_cards_payload: Mapping[str, Any],
    basin_cards_path: Path,
    section7a_summary_payload: Mapping[str, Any],
    section7a_summary_path: Path,
    sci_summary_payload: Mapping[str, Any],
    sci_summary_path: Path,
    predictive_model_payload: Mapping[str, Any] | None = None,
    predictive_model_path: Path | None = None,
    loo_model_payload: Mapping[str, Any] | None = None,
    loo_model_path: Path | None = None,
    dt_meta_synthesis_payload: Mapping[str, Any] | None = None,
    dt_meta_synthesis_path: Path | None = None,
    dt_confidence_payload: Mapping[str, Any] | None = None,
    dt_confidence_path: Path | None = None,
    dt_hypothesis_payload: Mapping[str, Any] | None = None,
    dt_hypothesis_path: Path | None = None,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )
    threshold_values_hash_sha256 = str(threshold_bundle_payload.get("threshold_values_hash_sha256") or "")
    families_any = threshold_bundle_payload.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    model_family_any = families.get("model_generalization_thresholds")
    model_family = model_family_any if isinstance(model_family_any, Mapping) else {}
    model_generalization_calibration_status = str(model_family.get("calibration_status") or "insufficient")
    model_generalization_insufficient_reason = str(
        model_family.get("insufficient_reason") or "model_generalization_thresholds_not_calibrated"
    )

    landscape_index, assignment_gics = _assignments_index(assignments_payload)
    card_by_gic = _card_index(basin_cards_payload)
    ledger_by_gic, noise_floor_calibration_status, ledger_missing_assets = _ledger_index(redistribution_payload)
    sci_by_gic, sci_blockers = _sci_index(sci_summary_payload)

    primary_metrics, directionality_calibration_status = _extract_primary_metrics(threshold_bundle_payload)
    section7_blockers = _extract_section7_blockers(section7a_summary_payload)
    missing_perturb_assets = _has_missing_perturb_assets(section7_blockers)

    predictive_by_gic = _model_metrics_index(
        predictive_model_payload,
        required_mapping_key="predictive_model",
        expected_threshold_policy_id=threshold_policy_id,
        expected_schema_id=PREDICTIVE_MODEL_METRICS_SCHEMA_ID,
    )
    loo_by_gic = _model_metrics_index(
        loo_model_payload,
        required_mapping_key="loo_metrics",
        expected_threshold_policy_id=threshold_policy_id,
        expected_schema_id=LOO_MODEL_METRICS_SCHEMA_ID,
    )
    predictive_artifacts_present = isinstance(predictive_model_payload, Mapping)
    loo_artifacts_present = isinstance(loo_model_payload, Mapping)
    dt_context_by_cell, dt_context_branch_summary, dt_context_inputs = dt_context.build_context_index(
        meta_synthesis_payload=dt_meta_synthesis_payload,
        meta_synthesis_path=dt_meta_synthesis_path,
        confidence_layer_payload=dt_confidence_payload,
        confidence_layer_path=dt_confidence_path,
        hypothesis_payload=dt_hypothesis_payload,
        hypothesis_path=dt_hypothesis_path,
    )

    rows = _landscape_records(
        landscape_index=landscape_index,
        assignment_gics=assignment_gics,
        card_by_gic=card_by_gic,
        ledger_by_gic=ledger_by_gic,
        sci_by_gic=sci_by_gic,
        noise_floor_calibration_status=noise_floor_calibration_status,
        dt_context_by_cell=dt_context_by_cell,
        dt_context_branch_summary=dt_context_branch_summary,
    )
    if not rows:
        raise ValueError("No Section-9A rows resolved from inputs")

    inputs = {
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "redistribution_path": str(redistribution_path),
        "redistribution_hash_sha256": f"sha256:{_sha256_path(redistribution_path)}",
        "basin_cards_path": str(basin_cards_path),
        "basin_cards_hash_sha256": f"sha256:{_sha256_path(basin_cards_path)}",
        "section7a_summary_path": str(section7a_summary_path),
        "section7a_summary_hash_sha256": f"sha256:{_sha256_path(section7a_summary_path)}",
        "sci_summary_path": str(sci_summary_path),
        "sci_summary_hash_sha256": f"sha256:{_sha256_path(sci_summary_path)}",
    }
    if predictive_model_path is not None and isinstance(predictive_model_payload, Mapping):
        inputs["predictive_model_metrics_path"] = str(predictive_model_path)
        inputs["predictive_model_metrics_hash_sha256"] = f"sha256:{_sha256_path(predictive_model_path)}"
    if loo_model_path is not None and isinstance(loo_model_payload, Mapping):
        inputs["loo_model_metrics_path"] = str(loo_model_path)
        inputs["loo_model_metrics_hash_sha256"] = f"sha256:{_sha256_path(loo_model_path)}"
    for key, value in sorted(dt_context_inputs.items()):
        inputs[str(key)] = str(value)

    model_rows: list[dict[str, Any]] = []
    model_keys = sorted(set(assignment_gics.keys()) | set(predictive_by_gic.keys()) | set(loo_by_gic.keys()), key=lambda item: (item[0], item[1]))
    for key in model_keys:
        row: dict[str, Any] = {
            "landscape_id": key[0],
            "gic_id": key[1],
            "model_generalization_ok": "insufficient",
        }
        predictive = predictive_by_gic.get(key)
        if isinstance(predictive, Mapping):
            if isinstance(predictive.get("predictive_model"), Mapping):
                row["predictive_model"] = dict(predictive.get("predictive_model") or {})
            if isinstance(predictive.get("model_metrics"), Mapping):
                row["model_metrics"] = dict(predictive.get("model_metrics") or {})
            if "model_generalization_ok" in predictive:
                row["model_generalization_ok"] = str(predictive.get("model_generalization_ok") or "insufficient")
        loo_row = loo_by_gic.get(key)
        if isinstance(loo_row, Mapping):
            if isinstance(loo_row.get("loo_metrics"), Mapping):
                row["loo_metrics"] = dict(loo_row.get("loo_metrics") or {})
            if "status" in loo_row:
                row["loo_status"] = str(loo_row.get("status") or "")
            if "model_generalization_ok" in loo_row and row.get("model_generalization_ok") == "insufficient":
                row["model_generalization_ok"] = str(loo_row.get("model_generalization_ok") or "insufficient")
        model_rows.append(row)

    landscape_payload = _build_landscape_summary_payload(
        rows=rows,
        threshold_policy_id=threshold_policy_id,
        threshold_values_hash_sha256=threshold_values_hash_sha256,
        inputs=inputs,
        dt_context_branch_summary=dt_context_branch_summary,
    )
    typology_payload = _build_typology_recurrence_payload(
        rows=rows,
        threshold_policy_id=threshold_policy_id,
        threshold_values_hash_sha256=threshold_values_hash_sha256,
        inputs=inputs,
    )
    conditional_rb_payload = _build_conditional_rb_effect_payload(
        rows=rows,
        card_by_gic=card_by_gic,
        primary_metrics=primary_metrics,
        directionality_calibration_status=directionality_calibration_status,
        noise_floor_calibration_status=noise_floor_calibration_status,
        section7_blockers=section7_blockers,
        ledger_missing_assets=ledger_missing_assets,
        threshold_policy_id=threshold_policy_id,
        threshold_values_hash_sha256=threshold_values_hash_sha256,
        inputs=inputs,
    )
    model_payload = _build_model_diagnostics_payload(
        model_rows=model_rows,
        model_generalization_calibration_status=model_generalization_calibration_status,
        model_generalization_insufficient_reason=model_generalization_insufficient_reason,
        predictive_artifacts_present=predictive_artifacts_present,
        loo_artifacts_present=loo_artifacts_present,
        threshold_policy_id=threshold_policy_id,
        threshold_values_hash_sha256=threshold_values_hash_sha256,
        inputs=inputs,
    )

    global_monotone_rb_claim_suppressed = True
    track_b_blockers = sorted(
        {
            *section7_blockers,
            *sci_blockers,
            *ledger_missing_assets,
            *[str(item) for item in conditional_rb_payload.get("missing_assets") or []],
            *[str(item) for item in model_payload.get("missing_assets") or []],
        }
    )

    summary_payload: dict[str, Any] = {
        "schema_id": SECTION9A_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9A synthesis summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "artifact_status": {
            "landscape_summary_status": "complete",
            "typology_recurrence_status": "complete",
            "conditional_rb_effect_table_status": str(conditional_rb_payload.get("verdict") or "insufficient"),
            "model_diagnostics_status": str(model_payload.get("status") or "insufficient"),
            "model_diagnostics_artifact_completeness": str(model_payload.get("diagnostics_artifact_completeness") or "insufficient"),
            "model_diagnostics_policy_completeness": str(model_payload.get("policy_completeness") or "insufficient"),
            "dt_collapse_context_status": str(dt_context_branch_summary.get("status") or "insufficient"),
        },
        "global_monotone_rb_claim_suppressed": global_monotone_rb_claim_suppressed,
        "global_narrative_policy": "conditional_only_no_monotone_rb_claim",
        "track_b_blockers": track_b_blockers,
        "dt_collapse_context_branch": dict(dt_context_branch_summary),
        "inputs": dict(inputs),
    }
    summary_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "conditional_rb_fail_closed_hard_check_pass": bool(
            conditional_rb_payload.get("section11_checks", {}).get("conditional_rb_fail_closed_hard_check_pass")
        ),
        "conditional_rb_consistency_hard_check_pass": bool(
            conditional_rb_payload.get("section11_checks", {}).get("conditional_rb_consistency_hard_check_pass")
        ),
        "dt_context_non_gating_contract_hard_check_pass": bool(
            str(summary_payload["artifact_status"].get("dt_collapse_context_status") or "insufficient")
            in {"computed", "insufficient"}
        ),
        "global_monotone_rb_claim_suppressed_hard_check_pass": bool(global_monotone_rb_claim_suppressed),
        "explore_boundary_hard_check_pass": str(summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    summary_payload["section12_watchlist"] = {
        "missing_noise_floor_calibration": "warn" if noise_floor_calibration_status != "calibrated" else "ok",
        "missing_perturb_assets": "warn" if missing_perturb_assets else "ok",
        "model_overfit_risk": str(model_payload.get("section12_watchlist", {}).get("model_overfit_risk") or "warn"),
        "quantile_degenerate": str(landscape_payload.get("section12_watchlist", {}).get("quantile_degenerate") or "warn"),
        "low_support_clusters": str(landscape_payload.get("section12_watchlist", {}).get("low_support_clusters") or "warn"),
        "dt_context_missing": "warn" if str(dt_context_branch_summary.get("status") or "insufficient") != "computed" else "ok",
        "narrative_overreach": "ok" if global_monotone_rb_claim_suppressed else "warn",
    }
    summary_payload["section9a_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"

    return landscape_payload, typology_payload, conditional_rb_payload, model_payload, summary_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-skeleton", help="Emit Section-9A synthesis artifacts with fail-closed defaults.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--redistribution-ledger", type=Path, required=True)
    p.add_argument("--basin-cards", type=Path, required=True)
    p.add_argument("--section7a-summary", type=Path, required=True)
    p.add_argument("--sci-summary", type=Path, required=True)
    p.add_argument("--predictive-model-metrics", type=Path, default=None)
    p.add_argument("--loo-model-metrics", type=Path, default=None)
    p.add_argument("--dt-meta-synthesis", type=Path, default=None)
    p.add_argument("--dt-confidence-layer", type=Path, default=None)
    p.add_argument("--dt-hypothesis-assessment", type=Path, default=None)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-skeleton":
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    redistribution_path = _resolve(args.redistribution_ledger, repo_root=ROOT)
    basin_cards_path = _resolve(args.basin_cards, repo_root=ROOT)
    section7a_summary_path = _resolve(args.section7a_summary, repo_root=ROOT)
    sci_summary_path = _resolve(args.sci_summary, repo_root=ROOT)
    predictive_model_path = _resolve(args.predictive_model_metrics, repo_root=ROOT) if args.predictive_model_metrics else None
    loo_model_path = _resolve(args.loo_model_metrics, repo_root=ROOT) if args.loo_model_metrics else None
    dt_meta_synthesis_path = _resolve(args.dt_meta_synthesis, repo_root=ROOT) if args.dt_meta_synthesis else None
    dt_confidence_path = _resolve(args.dt_confidence_layer, repo_root=ROOT) if args.dt_confidence_layer else None
    dt_hypothesis_path = _resolve(args.dt_hypothesis_assessment, repo_root=ROOT) if args.dt_hypothesis_assessment else None
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    assignments_payload = _load_json(assignments_path)
    redistribution_payload = _load_json(redistribution_path)
    basin_cards_payload = _load_json(basin_cards_path)
    section7a_summary_payload = _load_json(section7a_summary_path)
    sci_summary_payload = _load_json(sci_summary_path)
    predictive_model_payload = _load_json(predictive_model_path) if predictive_model_path else None
    loo_model_payload = _load_json(loo_model_path) if loo_model_path else None
    dt_meta_synthesis_payload = _load_json(dt_meta_synthesis_path) if dt_meta_synthesis_path else None
    dt_confidence_payload = _load_json(dt_confidence_path) if dt_confidence_path else None
    dt_hypothesis_payload = _load_json(dt_hypothesis_path) if dt_hypothesis_path else None

    landscape_payload, typology_payload, conditional_rb_payload, model_payload, summary_payload = build_section9a_artifacts(
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payload=redistribution_payload,
        redistribution_path=redistribution_path,
        basin_cards_payload=basin_cards_payload,
        basin_cards_path=basin_cards_path,
        section7a_summary_payload=section7a_summary_payload,
        section7a_summary_path=section7a_summary_path,
        sci_summary_payload=sci_summary_payload,
        sci_summary_path=sci_summary_path,
        predictive_model_payload=predictive_model_payload,
        predictive_model_path=predictive_model_path,
        loo_model_payload=loo_model_payload,
        loo_model_path=loo_model_path,
        dt_meta_synthesis_payload=dt_meta_synthesis_payload,
        dt_meta_synthesis_path=dt_meta_synthesis_path,
        dt_confidence_payload=dt_confidence_payload,
        dt_confidence_path=dt_confidence_path,
        dt_hypothesis_payload=dt_hypothesis_payload,
        dt_hypothesis_path=dt_hypothesis_path,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    reports = out_dir / "reports"
    landscape_path = reports / "section9a_landscape_summary_package_v0.json"
    typology_path = reports / "section9a_typology_recurrence_package_v0.json"
    conditional_path = reports / "section9a_conditional_rb_effect_table_v0.json"
    model_path = reports / "section9a_model_diagnostics_status_v0.json"
    summary_path = reports / "section9a_synthesis_summary_v0.json"
    _write_json(landscape_path, landscape_payload)
    _write_json(typology_path, typology_payload)
    _write_json(conditional_path, conditional_rb_payload)
    _write_json(model_path, model_payload)
    _write_json(summary_path, summary_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "landscape_summary": str(landscape_path),
                    "typology_recurrence": str(typology_path),
                    "conditional_rb_effect_table": str(conditional_path),
                    "model_diagnostics_status": str(model_path),
                    "synthesis_summary": str(summary_path),
                },
                "gic_record_count": int(landscape_payload.get("gic_record_count") or 0),
                "conditional_verdict": str(conditional_rb_payload.get("verdict") or "insufficient"),
                "global_monotone_rb_claim_suppressed": bool(summary_payload.get("global_monotone_rb_claim_suppressed")),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
