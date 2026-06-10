#!/usr/bin/env python3
"""Build E-014 Phase A non-CUDA definition artifacts and gate status."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA_MANIFEST = "p21e_output_manifest_v1"
SCHEMA_DEFINITION = "p21e_i11_split_topology_schema_definition_v1"
SCHEMA_REASON_CODES = "p21e_i11_split_block_reason_taxonomy_v1"
SCHEMA_PROJECTION = "p21e_i11_split_topology_rerun_projection_contract_v1"
SCHEMA_FIELD_AUDIT = "p21e_i11_split_topology_source_field_audit_v1"
SCHEMA_PHASEA_STATUS = "p21e_i11_split_topology_phasea_status_v1"
POLICY_ID = "p21e_i11_split_topology_witness_policy_v1"
PROJECTION_POLICY_ID = "p21e_i11_split_topology_rerun_projection_v1"
PER_STEP_SCHEMA_ID = "p21e_i11_split_topology_per_step_v1"
SCHEDULER_POLICY_ID = "p21e_cuda_multigpu_scheduler_policy_v1"

COMBOS: tuple[str, ...] = (
    "fs0p00-tb0p50-ss0p08-sl0p35",
    "fs0p10-tb0p50-ss0p08-sl0p50",
    "fs0p00-tb0p50-ss0p05-sl0p50",
    "fs0p10-tb0p50-ss0p05-sl0p35",
)
CELLS: tuple[str, ...] = ("cell1", "cell4")


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"No rows for csv output: {path}")
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_jsonl_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if not isinstance(payload, dict):
                continue
            rows.append(payload)
    return rows


def _find_telemetry_file(packet_root: Path) -> Path:
    telem_dir = packet_root / "outputs" / "readback-telemetry"
    files = sorted(telem_dir.glob("*.jsonl"))
    if len(files) != 1:
        raise ValueError(f"Expected exactly one telemetry jsonl in {telem_dir}, observed={len(files)}")
    return files[0]


def _build_definition_payload(*, source_root: Path, out_root: Path) -> dict[str, Any]:
    return {
        "schema_id": SCHEMA_DEFINITION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "per_step_schema_id": PER_STEP_SCHEMA_ID,
        "scope": {"lane": "explore_only", "non_promotion": True},
        "phase_model": {
            "phase_a": "schema/policy/mechanical-definition lock + non-CUDA validation",
            "phase_b": "CUDA execution on 4 anchor packets after explicit approval",
        },
        "source_root": str(source_root),
        "out_root": str(out_root),
        "topology_mechanics_lock": {
            "mask_source": "interface lens used for spark_proxy_interface_concentration (mask_high lineage)",
            "binarization_rule": "interface_mask = (interface_signal > 0)",
            "connectivity": "8-neighbor",
            "border_touch_policy": "retain",
            "min_component_size_px": 1,
            "lobe_count_method": "connected-component count on cleaned mask",
            "cleanup_method": "fill single-pixel holes only",
            "neck_width_definition": "minimum cross-section width (px) on dominant component centerline proxy",
            "pinch_score_definition": "1 - neck_width_px/max_width_px_dominant_component, clipped to [0,1]",
            "pinch_score_units": "unitless",
        },
        "witness_layers": {
            "raw_per_step_fields": [
                "routeb_window_dip_present",
                "window_shift_negative",
                "spark_mask_active_px",
                "spark_mask_interface_px",
                "spark_mask_interface_fraction",
                "spark_component_count",
                "spark_largest_component_px",
                "spark_largest_component_fraction",
                "spark_lobe_count",
                "spark_neck_width_px",
                "spark_pinch_score",
            ],
            "derived_split_block_flags": [
                "split_block_reason_codes[]",
                "split_block_front_instability_only",
                "split_block_routeb_missing",
                "split_block_window_stability_missing",
            ],
            "derived_flag_precedence": [
                "split_block_routeb_missing",
                "split_block_window_stability_missing",
                "split_block_front_instability_only",
            ],
        },
        "phase_b_minimum_artifacts": {
            "packet_count": 4,
            "packet_artifacts": [
                "instrumented_telemetry_jsonl",
                "per_step_witness_sheet_json",
                "per_step_witness_sheet_csv",
                "packet_summary_json",
                "packet_summary_md",
                "packet_manifest_json",
            ],
            "root_artifacts": [
                "stable_vs_unstable_comparison_table",
                "witness_completeness_report",
                "schema_policy_definition_artifact",
                "root_manifest_json",
            ],
            "scheduler_policy_id": SCHEDULER_POLICY_ID,
        },
    }


def _build_reason_codes_payload() -> dict[str, Any]:
    return {
        "schema_id": SCHEMA_REASON_CODES,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "reason_codes": [
            {
                "code": "routeb_missing",
                "description": "Route-B dip witness is absent/inadmissible in locked window",
                "maps_to_flag": "split_block_routeb_missing",
                "precedence": 1,
            },
            {
                "code": "window_stability_missing",
                "description": "Local window stability witness fails admissibility contract",
                "maps_to_flag": "split_block_window_stability_missing",
                "precedence": 2,
            },
            {
                "code": "front_instability_only",
                "description": "Interface/front-instability signature present without routeb/window support",
                "maps_to_flag": "split_block_front_instability_only",
                "precedence": 3,
            },
        ],
        "precedence_policy": "first-true in ascending precedence order; multiple codes may co-occur in reason_codes[]",
    }


def _build_projection_payload() -> dict[str, Any]:
    return {
        "schema_id": SCHEMA_PROJECTION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": PROJECTION_POLICY_ID,
        "per_step_schema_id": PER_STEP_SCHEMA_ID,
        "comparison_fields": [
            "routeb_window_dip_present",
            "window_shift_negative",
            "spark_mask_active_px",
            "spark_mask_interface_px",
            "spark_mask_interface_fraction",
            "spark_component_count",
            "spark_largest_component_px",
            "spark_largest_component_fraction",
            "spark_lobe_count",
            "spark_neck_width_px",
            "spark_pinch_score",
            "split_block_reason_codes[]",
            "split_block_front_instability_only",
            "split_block_routeb_missing",
            "split_block_window_stability_missing",
        ],
        "volatile_exclusions": [
            "generated_at_utc",
            "absolute_paths",
            "path_derived_hashes",
            "manifest_bookkeeping_fields",
            "runtime_wallclock_fields",
        ],
        "comparison_rule": "semantic_no_diff_on_declared_fields",
    }


def _audit_source_fields(source_root: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    required_pre = {
        "dt",
        "spark_proxy_interface_concentration",
        "routeb_window_dip_present",
        "window_shift_negative",
        "spark_mask_active_px",
        "spark_mask_interface_px",
        "spark_mask_interface_fraction",
        "spark_component_count",
        "spark_largest_component_px",
        "spark_largest_component_fraction",
        "spark_lobe_count",
        "spark_neck_width_px",
        "spark_pinch_score",
    }
    required_post = {
        "closure_births",
        "closure_prunes",
        "n_active",
        "split_block_reason_codes",
        "split_block_front_instability_only",
        "split_block_routeb_missing",
        "split_block_window_stability_missing",
    }

    per_packet_rows: list[dict[str, Any]] = []
    observed_pre_union: set[str] = set()
    observed_post_union: set[str] = set()
    packets_seen = 0

    for combo in COMBOS:
        for cell in CELLS:
            packet_root = source_root / combo / cell
            telemetry = _find_telemetry_file(packet_root)
            rows = _load_jsonl_rows(telemetry)
            pre_keys: set[str] = set()
            post_keys: set[str] = set()
            for row in rows:
                stage = row.get("stage")
                if stage == "post_core_pre_closure":
                    pre_keys.update(row.keys())
                elif stage == "post_closure":
                    post_keys.update(row.keys())

            observed_pre_union.update(pre_keys)
            observed_post_union.update(post_keys)
            packets_seen += 1

            missing_pre = sorted(required_pre - pre_keys)
            missing_post = sorted(required_post - post_keys)
            per_packet_rows.append(
                {
                    "combo_id": combo,
                    "cell_id": cell,
                    "telemetry_path": str(telemetry),
                    "post_core_pre_closure_missing_count": len(missing_pre),
                    "post_core_pre_closure_missing_fields": ";".join(missing_pre),
                    "post_closure_missing_count": len(missing_post),
                    "post_closure_missing_fields": ";".join(missing_post),
                    "all_required_present": len(missing_pre) == 0 and len(missing_post) == 0,
                }
            )

    audit_payload = {
        "schema_id": SCHEMA_FIELD_AUDIT,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "source_root": str(source_root),
        "packets_expected": len(COMBOS) * len(CELLS),
        "packets_observed": packets_seen,
        "required_fields": {
            "post_core_pre_closure": sorted(required_pre),
            "post_closure": sorted(required_post),
        },
        "observed_union_fields": {
            "post_core_pre_closure": sorted(observed_pre_union),
            "post_closure": sorted(observed_post_union),
        },
        "missing_union_fields": {
            "post_core_pre_closure": sorted(required_pre - observed_pre_union),
            "post_closure": sorted(required_post - observed_post_union),
        },
        "rows": per_packet_rows,
    }
    return audit_payload, per_packet_rows


def _build_phasea_status_payload(
    *,
    source_audit: dict[str, Any],
    out_root: Path,
    source_root: Path,
) -> dict[str, Any]:
    missing_pre = source_audit.get("missing_union_fields", {}).get("post_core_pre_closure", [])
    missing_post = source_audit.get("missing_union_fields", {}).get("post_closure", [])
    phase_a_pass = True
    phase_b_ready = len(missing_pre) == 0 and len(missing_post) == 0

    return {
        "schema_id": SCHEMA_PHASEA_STATUS,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "per_step_schema_id": PER_STEP_SCHEMA_ID,
        "projection_policy_id": PROJECTION_POLICY_ID,
        "source_root": str(source_root),
        "out_root": str(out_root),
        "phase_a_gate": {
            "definitions_locked": True,
            "reason_taxonomy_locked": True,
            "projection_contract_locked": True,
            "source_field_audit_completed": True,
            "phase_a_pass": phase_a_pass,
        },
        "phase_b_gate": {
            "phase_b_ready": phase_b_ready,
            "blockers": [
                "runtime_instrumentation_fields_not_present_in_source_root"
            ]
            if not phase_b_ready
            else [],
            "missing_required_pre_fields": missing_pre,
            "missing_required_post_fields": missing_post,
            "required_scheduler_policy_id": SCHEDULER_POLICY_ID,
        },
        "authorization_state": {
            "phase_a": "executed",
            "phase_b": "blocked_pending_explicit_user_approval_after_phase_a_validation",
        },
    }


def _build_markdown(
    *,
    definition: dict[str, Any],
    source_audit: dict[str, Any],
    phasea_status: dict[str, Any],
) -> str:
    missing_pre = source_audit.get("missing_union_fields", {}).get("post_core_pre_closure", [])
    missing_post = source_audit.get("missing_union_fields", {}).get("post_closure", [])
    lines = [
        "# E-014 Phase A: Split-Topology Witness Definition Lock",
        "",
        f"- generated_at_utc: `{phasea_status.get('generated_at_utc')}`",
        f"- policy_id: `{POLICY_ID}`",
        f"- per_step_schema_id: `{PER_STEP_SCHEMA_ID}`",
        f"- rerun_projection_policy_id: `{PROJECTION_POLICY_ID}`",
        f"- source_root: `{phasea_status.get('source_root')}`",
        "",
        "## Gate Status",
        f"- phase_a_pass: `{phasea_status.get('phase_a_gate', {}).get('phase_a_pass')}`",
        f"- phase_b_ready: `{phasea_status.get('phase_b_gate', {}).get('phase_b_ready')}`",
        "",
        "## Mechanical Locks",
        f"- connectivity: `{definition['topology_mechanics_lock']['connectivity']}`",
        f"- binarization_rule: `{definition['topology_mechanics_lock']['binarization_rule']}`",
        f"- lobe_count_method: `{definition['topology_mechanics_lock']['lobe_count_method']}`",
        f"- neck_width_definition: `{definition['topology_mechanics_lock']['neck_width_definition']}`",
        f"- pinch_score_definition: `{definition['topology_mechanics_lock']['pinch_score_definition']}`",
        "",
        "## Source Field Audit (S84)",
        f"- packets_observed: `{source_audit.get('packets_observed')}` / `{source_audit.get('packets_expected')}`",
        f"- missing_union_fields.post_core_pre_closure: `{missing_pre}`",
        f"- missing_union_fields.post_closure: `{missing_post}`",
        "",
        "## Phase Split",
        "- Phase A is non-CUDA and complete in this packet.",
        "- Phase B remains blocked until explicit user approval.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        required=True,
        help="Output root (e.g., outputs/p21e/S90-e014-i11-phasea-schema-lock-2026-03-11-r1)",
    )
    parser.add_argument(
        "--source-root",
        default="outputs/p21e/S84-i10-video-examples-2026-03-11-r1",
        help="Authoritative source root used for field availability audit.",
    )
    args = parser.parse_args()

    out_root = Path(args.out_root).resolve()
    source_root = Path(args.source_root).resolve()
    reports_dir = out_root / "reports"
    _ensure_dir(reports_dir)

    definition = _build_definition_payload(source_root=source_root, out_root=out_root)
    reason_codes = _build_reason_codes_payload()
    projection = _build_projection_payload()
    source_audit, audit_rows = _audit_source_fields(source_root)
    phasea_status = _build_phasea_status_payload(
        source_audit=source_audit,
        out_root=out_root,
        source_root=source_root,
    )

    definition_json = reports_dir / "p21e_i11_split_topology_schema_definition_v1.json"
    reason_json = reports_dir / "p21e_i11_split_block_reason_taxonomy_v1.json"
    projection_json = reports_dir / "p21e_i11_split_topology_rerun_projection_contract_v1.json"
    source_audit_json = reports_dir / "p21e_i11_split_topology_source_field_audit_v1.json"
    source_audit_csv = reports_dir / "p21e_i11_split_topology_source_field_audit_v1.csv"
    phasea_status_json = reports_dir / "p21e_i11_split_topology_phasea_status_v1.json"
    phasea_summary_md = reports_dir / "p21e_i11_split_topology_phasea_summary_v1.md"
    root_manifest = out_root / "p21e_root_manifest_v1.json"

    _write_json(definition_json, definition)
    _write_json(reason_json, reason_codes)
    _write_json(projection_json, projection)
    _write_json(source_audit_json, source_audit)
    _write_csv(source_audit_csv, audit_rows)
    _write_json(phasea_status_json, phasea_status)
    phasea_summary_md.write_text(
        _build_markdown(
            definition=definition,
            source_audit=source_audit,
            phasea_status=phasea_status,
        )
        + "\n",
        encoding="utf-8",
    )

    artifacts = [
        definition_json,
        reason_json,
        projection_json,
        source_audit_json,
        source_audit_csv,
        phasea_status_json,
        phasea_summary_md,
    ]
    manifest_payload = {
        "schema_id": SCHEMA_MANIFEST,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {"lane": "explore_only", "non_promotion": True},
        "source_root": str(source_root),
        "out_root": str(out_root),
        "artifacts": [str(p) for p in artifacts],
        "artifact_hashes_sha256": {str(p): _sha256(p) for p in artifacts},
        "checks": {
            "definitions_locked": True,
            "reason_taxonomy_locked": True,
            "projection_contract_locked": True,
            "source_field_audit_completed": True,
            "phase_a_pass": bool(phasea_status["phase_a_gate"]["phase_a_pass"]),
            "phase_b_ready": bool(phasea_status["phase_b_gate"]["phase_b_ready"]),
            "packets_observed": int(source_audit["packets_observed"]),
            "packets_expected": int(source_audit["packets_expected"]),
        },
    }
    _write_json(root_manifest, manifest_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "phase_a_pass": phasea_status["phase_a_gate"]["phase_a_pass"],
                "phase_b_ready": phasea_status["phase_b_gate"]["phase_b_ready"],
                "packets_observed": source_audit["packets_observed"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

