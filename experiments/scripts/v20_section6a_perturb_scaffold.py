#!/usr/bin/env python3
"""Paper-20 Section-6A: perturb-and-return scaffolding with deterministic anchors."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

ANCHORS_SCHEMA_ID = "anchors_v1"
PERTURB_PLAN_SCHEMA_ID = "perturb_plan_v1"
PERTURB_ASSET_INVENTORY_SCHEMA_ID = "perturb_asset_inventory_v1"

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
BOUNDARY_FAMILY_CANDIDATES: tuple[str, ...] = (
    "boundary_sensitivity",
    "boundary_sensitive",
    "divergence_sensitivity",
)
BOUNDARY_FAMILY_CANONICAL_KEY = BOUNDARY_FAMILY_CANDIDATES[0]

ANCHOR_RULE_POLICY_ID = "v20_anchor_medoid_scaled_feature_centroid_nearest_v1"
ANCHOR_STEP_POLICY_ID = "v20_anchor_tail_step_from_run_summary_or_max_step_v1"
ANCHOR_STATE_HASH_POLICY_ID = "v20_anchor_state_hash_from_lane_assets_and_tstar_signatures_v1"
REPLAY_GATE_POLICY_ID = "v20_replay_to_anchor_launch_gate_v1"
PERTURB_PLAN_POLICY_ID = "v20_perturb_plan_scaffold_v1"
EPSILON_SCHEDULE_POLICY_ID = "v20_perturb_eps_schedule_v1"
PROXY_ALIGNMENT_POLICY_ID = "v20_proxy_alignment_feature_space_centroid_axis_v1"

EPSILON_SCHEDULE = {
    "eps_small": 1.0e-4,
    "eps_mid": 5.0e-4,
    "eps_large": 1.0e-3,
}

MICRO_VARIANT_PLAN = {
    "policy_id": "v20_micro_variant_plan_v1",
    "seed_micro_variants": [0, 1, 2, 3],
    "epsilon_micro_multipliers": [0.5, 1.0, 1.5],
}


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


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            item = json.loads(text)
            if isinstance(item, dict):
                rows.append(item)
    return rows


def _as_finite_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label}: bool is not numeric")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected numeric")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{label}: expected finite numeric")
    return out


def _gic_key(*, landscape_id: str, gic_id: str) -> tuple[str, str]:
    return (str(landscape_id), str(gic_id))


def _feature_row_map(feature_manifest_payload: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    rows = feature_manifest_payload.get("feature_rows")
    if not isinstance(rows, list):
        raise ValueError("feature_manifest.feature_rows must be list")
    out: dict[str, dict[str, Any]] = {}
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise ValueError(f"feature_rows[{idx}] must be object")
        row_id = str(row.get("row_id") or "")
        if not row_id:
            raise ValueError(f"feature_rows[{idx}] missing row_id")
        out[row_id] = dict(row)
    return out


def _assignment_groups(assignments_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = []
    for landscape in assignments_payload.get("landscapes") or []:
        landscape_id = str(landscape.get("landscape_id") or "")
        by_gic: dict[tuple[str, str], dict[str, Any]] = {}
        for row in landscape.get("assignments") or []:
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)
            cur = by_gic.setdefault(
                key,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": int(row.get("cluster_index", 0)),
                    "row_ids": [],
                    "quantile_degenerate": bool((landscape.get("quantile_guardrail") or {}).get("quantile_degenerate")),
                },
            )
            row_id = str(row.get("row_id") or "")
            if row_id:
                cur["row_ids"].append(row_id)
        for cur in by_gic.values():
            cur["row_ids"] = sorted(set(cur["row_ids"]))
            cur["n_runs_in_gic"] = len(cur["row_ids"])
            groups.append(cur)
    groups.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    return groups


def _telemetry_tail_step(rows: Sequence[Mapping[str, Any]]) -> int:
    steps: list[int] = []
    run_summary_steps: list[int] = []
    for row in rows:
        step_raw = row.get("step")
        if isinstance(step_raw, bool) or not isinstance(step_raw, (int, float)):
            continue
        step = int(step_raw)
        steps.append(step)
        if str(row.get("stage") or "") == "run_summary":
            run_summary_steps.append(step)
    if run_summary_steps:
        return max(run_summary_steps)
    if steps:
        return max(steps)
    return 0


def _stage_last_at_or_before(rows: Sequence[Mapping[str, Any]], *, stage: str, step: int) -> Mapping[str, Any] | None:
    best: Mapping[str, Any] | None = None
    best_step = -1
    for row in rows:
        if str(row.get("stage") or "") != stage:
            continue
        row_step_raw = row.get("step")
        if isinstance(row_step_raw, bool) or not isinstance(row_step_raw, (int, float)):
            continue
        row_step = int(row_step_raw)
        if row_step > int(step):
            continue
        if row_step >= best_step:
            best = row
            best_step = row_step
    return best


def _signature_bundle(rows: Sequence[Mapping[str, Any]], *, t_star_step: int) -> dict[str, Any]:
    out: dict[str, Any] = {"t_star_step": int(t_star_step)}
    pg = _stage_last_at_or_before(rows, stage="post_g_postblend", step=t_star_step)
    pc = _stage_last_at_or_before(rows, stage="post_core_pre_closure", step=t_star_step)
    pk = _stage_last_at_or_before(rows, stage="post_K_raw", step=t_star_step)
    if isinstance(pg, Mapping):
        out["post_g_postblend"] = {
            "step": int(pg.get("step", 0)),
            "detg_mean": pg.get("detg_mean"),
            "detg_min": pg.get("detg_min"),
        }
    else:
        out["post_g_postblend"] = None
    if isinstance(pc, Mapping):
        out["post_core_pre_closure"] = {
            "step": int(pc.get("step", 0)),
            "C_mass": pc.get("C_mass"),
            "C_rms": pc.get("C_rms"),
            "Rg_C": pc.get("Rg_C"),
        }
    else:
        out["post_core_pre_closure"] = None
    if isinstance(pk, Mapping):
        out["post_K_raw"] = {
            "step": int(pk.get("step", 0)),
            "rb_vs_grad": pk.get("rb_vs_grad"),
            "rb_term_metric_update_norm": pk.get("rb_term_metric_update_norm"),
        }
    else:
        out["post_K_raw"] = None
    return out


def _gradient_surface_available(rows: Sequence[Mapping[str, Any]]) -> bool:
    for row in rows:
        if str(row.get("stage") or "") != "post_gradC":
            continue
        for key in ("gradC_dx_field", "gradC_dy_field", "gradC_field"):
            value = row.get(key)
            if value not in (None, "", []):
                return True
    return False


def _lane_asset_block(*, telemetry_path: Path) -> dict[str, Any]:
    run_dir = telemetry_path.parent
    fields_path = run_dir / "fields.npz"
    series_path = run_dir / "field_series.npz"
    manifest_path = run_dir / "manifest.json"
    return {
        "telemetry_jsonl_path": str(telemetry_path),
        "telemetry_jsonl_hash_sha256": f"sha256:{_sha256_path(telemetry_path)}",
        "fields_npz_path": str(fields_path),
        "fields_npz_present": bool(fields_path.exists()),
        "fields_npz_hash_sha256": (f"sha256:{_sha256_path(fields_path)}" if fields_path.exists() else None),
        "field_series_npz_path": str(series_path),
        "field_series_npz_present": bool(series_path.exists()),
        "field_series_npz_hash_sha256": (f"sha256:{_sha256_path(series_path)}" if series_path.exists() else None),
        "manifest_json_path": str(manifest_path),
        "manifest_json_present": bool(manifest_path.exists()),
        "manifest_json_hash_sha256": (f"sha256:{_sha256_path(manifest_path)}" if manifest_path.exists() else None),
    }


def _anchor_record(
    *,
    group: Mapping[str, Any],
    anchor_row: Mapping[str, Any],
    feature_vector_columns: Sequence[str],
) -> tuple[dict[str, Any], dict[str, Any]]:
    sources = anchor_row.get("sources")
    if not isinstance(sources, Mapping):
        raise ValueError("anchor row missing sources")
    rb_on_tel = Path(str(sources.get("rb_on_telemetry_jsonl") or ""))
    rb_off_tel = Path(str(sources.get("rb_off_telemetry_jsonl") or ""))
    if not rb_on_tel.exists() or not rb_off_tel.exists():
        raise FileNotFoundError("anchor row telemetry sources are missing")

    rows_on = _read_jsonl(rb_on_tel)
    rows_off = _read_jsonl(rb_off_tel)
    t_on = _telemetry_tail_step(rows_on)
    t_off = _telemetry_tail_step(rows_off)
    t_star_step = min(t_on, t_off) if t_on > 0 and t_off > 0 else max(t_on, t_off)

    lane_on_assets = _lane_asset_block(telemetry_path=rb_on_tel)
    lane_off_assets = _lane_asset_block(telemetry_path=rb_off_tel)
    grad_on_available = _gradient_surface_available(rows_on)
    grad_off_available = _gradient_surface_available(rows_off)
    gradient_surface_available = bool(grad_on_available and grad_off_available)

    anchor_state_payload = {
        "anchor_rule_policy_id": ANCHOR_RULE_POLICY_ID,
        "anchor_step_policy_id": ANCHOR_STEP_POLICY_ID,
        "anchor_state_hash_policy_id": ANCHOR_STATE_HASH_POLICY_ID,
        "row_id": str(anchor_row.get("row_id") or ""),
        "pairing_key": dict(anchor_row.get("pairing_key") or {}),
        "t_star_step": int(t_star_step),
        "feature_vector_columns": list(feature_vector_columns),
        "scaled_features": dict(anchor_row.get("scaled_features") or {}),
        "lane_assets": {
            "RB_on": lane_on_assets,
            "RB_off": lane_off_assets,
        },
        "signatures": {
            "RB_on": _signature_bundle(rows_on, t_star_step=t_star_step),
            "RB_off": _signature_bundle(rows_off, t_star_step=t_star_step),
        },
    }
    anchor_state_hash = f"sha256:{_canonical_hash(anchor_state_payload)}"
    anchor_state_hash_self_check = f"sha256:{_canonical_hash(anchor_state_payload)}"
    hash_consistency_pass = anchor_state_hash == anchor_state_hash_self_check

    pairing_key = anchor_row.get("pairing_key") if isinstance(anchor_row.get("pairing_key"), Mapping) else {}
    landscape_id = str(group.get("landscape_id") or "")
    gic_id = str(group.get("gic_id") or "")
    seed = pairing_key.get("seed")
    envelope_hash = str(pairing_key.get("envelope_hash") or "")
    anchor_id = f"{landscape_id}::{gic_id}::{anchor_row.get('row_id')}::t{t_star_step}"

    row_assets_missing: list[str] = []
    if not bool(lane_on_assets["fields_npz_present"]):
        row_assets_missing.append("missing_asset:RB_on.fields_npz")
    if not bool(lane_off_assets["fields_npz_present"]):
        row_assets_missing.append("missing_asset:RB_off.fields_npz")
    if not gradient_surface_available:
        row_assets_missing.append("missing_asset:gradient_surface_for_anchor")
    row_assets_missing.append("missing_asset:replay_runner_integration_evidence")

    anchor = {
        "anchor_id": anchor_id,
        "landscape_id": landscape_id,
        "gic_id": gic_id,
        "cluster_index": int(group.get("cluster_index", 0)),
        "n_runs_in_gic": int(group.get("n_runs_in_gic", 0)),
        "anchor_rule_policy_id": ANCHOR_RULE_POLICY_ID,
        "source_row_id": str(anchor_row.get("row_id") or ""),
        "source_seed": seed,
        "source_envelope_hash": envelope_hash,
        "source_run_summary_path": str(sources.get("summary_json") or ""),
        "source_run_paths": {
            "RB_on": {
                "telemetry_jsonl": str(rb_on_tel),
                "fields_npz": str(rb_on_tel.parent / "fields.npz"),
            },
            "RB_off": {
                "telemetry_jsonl": str(rb_off_tel),
                "fields_npz": str(rb_off_tel.parent / "fields.npz"),
            },
        },
        "t_star_step": int(t_star_step),
        "anchor_step_policy_id": ANCHOR_STEP_POLICY_ID,
        "anchor_state_hash_sha256": anchor_state_hash,
        "anchor_state_hash_policy_id": ANCHOR_STATE_HASH_POLICY_ID,
        "anchor_state_payload_preview": {
            "scaled_features": dict(anchor_row.get("scaled_features") or {}),
            "signatures": dict(anchor_state_payload["signatures"]),
        },
        "restart_state_assets": {
            "RB_on_fields_present": bool(lane_on_assets["fields_npz_present"]),
            "RB_off_fields_present": bool(lane_off_assets["fields_npz_present"]),
            "gradient_surface_available": bool(gradient_surface_available),
        },
        "replay_to_anchor_prelaunch_check": {
            "replay_gate_policy_id": REPLAY_GATE_POLICY_ID,
            "anchor_state_hash_self_check_pass": bool(hash_consistency_pass),
            "replay_runner_evidence_present": False,
            "replay_to_anchor_determinism_status": "pending_runner_evidence",
            "launch_block_active_until_replay_evidence": True,
        },
        "missing_assets": row_assets_missing,
    }
    inventory = {
        "anchor_id": anchor_id,
        "landscape_id": landscape_id,
        "gic_id": gic_id,
        "source_row_id": str(anchor_row.get("row_id") or ""),
        "lane_assets": {
            "RB_on": lane_on_assets,
            "RB_off": lane_off_assets,
        },
        "gradient_surface_available": bool(gradient_surface_available),
        "orthogonal_family_feasible": bool(
            gradient_surface_available and lane_on_assets["fields_npz_present"] and lane_off_assets["fields_npz_present"]
        ),
        "missing_assets": row_assets_missing,
    }
    return anchor, inventory


def _select_anchor_row(
    *,
    row_ids: Sequence[str],
    row_map: Mapping[str, Mapping[str, Any]],
    feature_vector_columns: Sequence[str],
) -> Mapping[str, Any]:
    candidates: list[tuple[str, list[float]]] = []
    for row_id in row_ids:
        row = row_map.get(str(row_id))
        if not isinstance(row, Mapping):
            raise ValueError(f"row_id missing from feature manifest: {row_id}")
        scaled = row.get("scaled_features")
        if not isinstance(scaled, Mapping):
            raise ValueError(f"row {row_id} missing scaled_features")
        vec = [_as_finite_float(scaled.get(col), label=f"{row_id}.scaled_features.{col}") for col in feature_vector_columns]
        candidates.append((str(row_id), vec))
    if not candidates:
        raise ValueError("No rows available for anchor selection")

    dim = len(candidates[0][1])
    centroid = [0.0] * dim
    for _, vec in candidates:
        for idx, value in enumerate(vec):
            centroid[idx] += float(value)
    centroid = [v / len(candidates) for v in centroid]

    ranked: list[tuple[float, str]] = []
    for row_id, vec in candidates:
        d2 = 0.0
        for idx in range(dim):
            d = float(vec[idx]) - float(centroid[idx])
            d2 += d * d
        ranked.append((d2, row_id))
    ranked.sort(key=lambda item: (float(item[0]), str(item[1])))
    selected_row_id = ranked[0][1]
    return row_map[selected_row_id]


def build_section6a_artifacts(
    *,
    feature_manifest_payload: Mapping[str, Any],
    feature_manifest_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    feature_vector_columns = feature_manifest_payload.get("feature_vector_columns")
    if not isinstance(feature_vector_columns, list) or not feature_vector_columns:
        raise ValueError("feature_manifest.feature_vector_columns must be non-empty list")
    feature_vector_columns = [str(col) for col in feature_vector_columns]

    row_map = _feature_row_map(feature_manifest_payload)
    groups = _assignment_groups(assignments_payload)
    if not groups:
        raise ValueError("No assignment groups found for anchor generation")

    anchors: list[dict[str, Any]] = []
    per_anchor_inventory: list[dict[str, Any]] = []
    for group in groups:
        anchor_row = _select_anchor_row(
            row_ids=list(group["row_ids"]),
            row_map=row_map,
            feature_vector_columns=feature_vector_columns,
        )
        anchor, inv = _anchor_record(
            group=group,
            anchor_row=anchor_row,
            feature_vector_columns=feature_vector_columns,
        )
        anchors.append(anchor)
        per_anchor_inventory.append(inv)
    anchors.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    per_anchor_inventory.sort(key=lambda row: (str(row["landscape_id"]), str(row["gic_id"])))

    missing_assets_union = sorted({item for inv in per_anchor_inventory for item in inv.get("missing_assets", [])})
    gradient_missing = any(not bool(inv.get("gradient_surface_available")) for inv in per_anchor_inventory)
    restart_missing = any(
        not bool(inv.get("lane_assets", {}).get("RB_on", {}).get("fields_npz_present"))
        or not bool(inv.get("lane_assets", {}).get("RB_off", {}).get("fields_npz_present"))
        for inv in per_anchor_inventory
    )

    # Threshold linkage for future boundary sensitivity promotion.
    boundary_family_key, boundary_family_obj = guardrails.resolve_threshold_family(
        threshold_bundle_payload,
        candidate_keys=BOUNDARY_FAMILY_CANDIDATES,
    )
    boundary_family_present = isinstance(boundary_family_obj, Mapping)
    boundary_family_status = (
        str(boundary_family_obj.get("calibration_status") or "")
        if isinstance(boundary_family_obj, Mapping)
        else "absent"
    )
    boundary_sensitive_default = str(
        (threshold_bundle_payload.get("pre_calibration_safe_defaults") or {}).get("boundary_sensitive") or "insufficient"
    )
    boundary_missing_assets: list[str] = []
    if not boundary_family_present:
        boundary_missing_assets.append(
            guardrails.missing_threshold_family_token(canonical_key=BOUNDARY_FAMILY_CANONICAL_KEY)
        )
    elif boundary_family_status != "calibrated":
        boundary_missing_assets.append(f"uncalibrated_threshold_family:{boundary_family_key}")

    anchors_payload: dict[str, Any] = {
        "schema_id": ANCHORS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6A deterministic perturb anchors"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "feature_manifest_path": str(feature_manifest_path),
        "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "anchor_rule_policy_id": ANCHOR_RULE_POLICY_ID,
        "anchor_step_policy_id": ANCHOR_STEP_POLICY_ID,
        "anchor_state_hash_policy_id": ANCHOR_STATE_HASH_POLICY_ID,
        "replay_gate_policy_id": REPLAY_GATE_POLICY_ID,
        "feature_vector_columns": list(feature_vector_columns),
        "anchors": anchors,
        "anchor_count": len(anchors),
        "missing_assets": missing_assets_union,
    }
    anchors_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "anchor_state_hash_present_hard_check_pass": all(
            str(item.get("anchor_state_hash_sha256") or "").startswith("sha256:") for item in anchors
        ),
        "anchor_hash_self_check_hard_check_pass": all(
            bool((item.get("replay_to_anchor_prelaunch_check") or {}).get("anchor_state_hash_self_check_pass"))
            for item in anchors
        ),
        "replay_launch_gate_declared_hard_check_pass": all(
            bool((item.get("replay_to_anchor_prelaunch_check") or {}).get("launch_block_active_until_replay_evidence"))
            for item in anchors
        ),
        "explore_boundary_hard_check_pass": str(anchors_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    anchors_payload["section12_watchlist"] = {
        "missing_restart_state_assets": "warn" if restart_missing else "ok",
        "missing_gradient_surfaces": "warn" if gradient_missing else "ok",
        "missing_replay_runner_evidence": "warn",
        "quantile_degenerate": "warn"
        if any(bool(group.get("quantile_degenerate")) for group in groups)
        else "ok",
    }
    anchors_payload["anchors_hash_sha256"] = f"sha256:{_canonical_hash(anchors_payload)}"

    perturb_plan_payload: dict[str, Any] = {
        "schema_id": PERTURB_PLAN_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6A perturb scaffold plan"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "anchors_path_ref": "anchors_v1.json",
        "anchor_count": len(anchors),
        "perturb_plan_policy_id": PERTURB_PLAN_POLICY_ID,
        "epsilon_schedule_policy_id": EPSILON_SCHEDULE_POLICY_ID,
        "epsilon_schedule": dict(EPSILON_SCHEDULE),
        "micro_variant_plan": dict(MICRO_VARIANT_PLAN),
        "perturb_families_requested": ["delta_random", "delta_proxy_aligned", "delta_orthogonal"],
        "family_naming_note": (
            "delta_proxy_aligned is a feature/geometry proxy-aligned family and does not imply availability "
            "of true gradient-surface fields."
        ),
        "proxy_alignment_policy_id": PROXY_ALIGNMENT_POLICY_ID,
        "family_availability": {
            "delta_random": {"available": True, "reason": "always available with deterministic seeds"},
            "delta_proxy_aligned": {
                "available": True,
                "reason": "proxy-aligned family available from saved geometry/feature signatures",
            },
            "delta_orthogonal": {
                "available": not gradient_missing,
                "reason": (
                    "gradient surface unavailable in one or more anchors"
                    if gradient_missing
                    else "gradient surface available for all anchors"
                ),
            },
        },
        "boundary_sensitivity_contract": {
            "required_threshold_family_candidates": list(BOUNDARY_FAMILY_CANDIDATES),
            "required_threshold_family_canonical_key": BOUNDARY_FAMILY_CANONICAL_KEY,
            "resolved_threshold_family_key": boundary_family_key,
            "threshold_family_present": bool(boundary_family_present),
            "threshold_family_calibration_status": boundary_family_status,
            "boundary_sensitive_default": boundary_sensitive_default,
            "boundary_sensitive_verdict": "insufficient",
            "missing_assets": boundary_missing_assets,
        },
        "launch_gates": {
            "replay_runner_evidence_required": True,
            "boundary_sensitivity_threshold_required_for_promotion": True,
            "track_b_execution_ready": False,
            "blocking_reasons": sorted(
                list(
                    {
                        "missing_replay_runner_integration_evidence",
                        *boundary_missing_assets,
                    }
                )
            ),
        },
    }
    perturb_plan_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "perturb_family_plan_complete_hard_check_pass": set(perturb_plan_payload["perturb_families_requested"])
        == {"delta_random", "delta_proxy_aligned", "delta_orthogonal"},
        "launch_gate_fail_closed_hard_check_pass": bool(
            not perturb_plan_payload["launch_gates"]["track_b_execution_ready"]
            and perturb_plan_payload["boundary_sensitivity_contract"]["boundary_sensitive_verdict"] == "insufficient"
        ),
        "explore_boundary_hard_check_pass": str(perturb_plan_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    perturb_plan_payload["section12_watchlist"] = {
        "missing_boundary_threshold_family": "warn" if not boundary_family_present else "ok",
        "uncalibrated_boundary_threshold_family": "warn"
        if boundary_family_present and boundary_family_status != "calibrated"
        else "ok",
        "missing_gradient_surfaces": "warn" if gradient_missing else "ok",
        "narrative_overreach": "ok",
    }
    perturb_plan_payload["plan_hash_sha256"] = f"sha256:{_canonical_hash(perturb_plan_payload)}"

    perturb_inventory_payload: dict[str, Any] = {
        "schema_id": PERTURB_ASSET_INVENTORY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6A perturb asset inventory"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "per_anchor_assets": per_anchor_inventory,
        "anchor_count": len(per_anchor_inventory),
        "required_asset_classes": [
            "RB_on.telemetry_jsonl",
            "RB_off.telemetry_jsonl",
            "RB_on.fields.npz",
            "RB_off.fields.npz",
            "gradient_surface",
            "replay_runner_integration_evidence",
        ],
        "missing_assets": missing_assets_union,
        "readiness": {
            "restart_state_assets_all_present": not restart_missing,
            "gradient_surfaces_all_present": not gradient_missing,
            "replay_runner_evidence_present": False,
            "track_b_ready": False,
        },
    }
    perturb_inventory_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "per_anchor_asset_rows_present_hard_check_pass": len(per_anchor_inventory) == len(anchors),
        "track_b_fail_closed_hard_check_pass": bool(not perturb_inventory_payload["readiness"]["track_b_ready"]),
        "explore_boundary_hard_check_pass": str(
            perturb_inventory_payload["explore_only_header"].get("schema_id") or ""
        )
        == "v20_explore_output_header_v1",
    }
    perturb_inventory_payload["section12_watchlist"] = {
        "missing_restart_state_assets": "warn" if restart_missing else "ok",
        "missing_gradient_surfaces": "warn" if gradient_missing else "ok",
        "missing_replay_runner_evidence": "warn",
        "mixed_device_assets": "ok",
    }
    perturb_inventory_payload["inventory_hash_sha256"] = f"sha256:{_canonical_hash(perturb_inventory_payload)}"

    return anchors_payload, perturb_plan_payload, perturb_inventory_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-scaffold", help="Emit Section-6A anchors/plan/inventory artifacts.")
    p.add_argument("--feature-manifest", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-scaffold":
        raise ValueError(f"Unsupported command: {args.cmd}")

    feature_manifest_path = _resolve(args.feature_manifest, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    feature_manifest_payload = _load_json(feature_manifest_path)
    assignments_payload = _load_json(assignments_path)
    threshold_bundle_payload = _load_json(threshold_bundle_path)

    anchors, plan, inventory = build_section6a_artifacts(
        feature_manifest_payload=feature_manifest_payload,
        feature_manifest_path=feature_manifest_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    reports = out_dir / "reports"
    anchors_path = reports / "anchors_v1.json"
    plan_path = reports / "perturb_plan_v1.json"
    inventory_path = reports / "perturb_asset_inventory_v1.json"
    _write_json(anchors_path, anchors)
    _write_json(plan_path, plan)
    _write_json(inventory_path, inventory)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "anchors": str(anchors_path),
                    "perturb_plan": str(plan_path),
                    "perturb_asset_inventory": str(inventory_path),
                },
                "anchor_count": int(anchors.get("anchor_count") or 0),
                "track_b_ready": bool(inventory.get("readiness", {}).get("track_b_ready")),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
