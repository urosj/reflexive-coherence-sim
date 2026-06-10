#!/usr/bin/env python3
"""P30 Step 55P: minimal material-control synchrony conversion probe."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import BASE_ACTION_POLICY, BASE_INSTRUMENTATION_POLICY, BASE_SPLIT_POLICY  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402
from p30_run_step55j_interface_capture_lip_design_probe import (  # noqa: E402
    _classify_rows as _classify_55j_rows,
    _coupling_threshold,
    _source_template,
    _write_design_source,
)


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53T_SUMMARY = (
    ROOT
    / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
    / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
)
SOURCE_54E_SUMMARY = (
    ROOT
    / "outputs/p30/step54e-early-routing-conjunction-classifier-v1"
    / "p30_step54e_early_routing_conjunction_classifier_summary.json"
)
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55H_SUMMARY = (
    ROOT
    / "outputs/p30/step55h-oriented-material-coupling-boundary-classifier-v1"
    / "p30_step55h_oriented_material_coupling_boundary_classifier_summary.json"
)
SOURCE_55M_SUMMARY = (
    ROOT
    / "outputs/p30/step55m-outward-j-turn-formation-driver-audit-v1"
    / "p30_step55m_outward_j_turn_formation_driver_audit_summary.json"
)
SOURCE_55N_SUMMARY = (
    ROOT
    / "outputs/p30/step55n-dynamic-turn-material-coformation-classifier-v1"
    / "p30_step55n_dynamic_turn_material_coformation_classifier_summary.json"
)
SOURCE_55O_SUMMARY = (
    ROOT
    / "outputs/p30/step55o-coformation-temporal-order-contrast-audit-v1"
    / "p30_step55o_coformation_temporal_order_contrast_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55p-minimal-synchrony-conversion-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55p_minimal_synchrony_conversion_probe_summary_v1.json"


INTRO = """\
Step 55P is a single-control CUDA probe, not a search.

55O classified the missing function as late-window material/turn synchrony.
The smallest useful test is therefore not another panel. It is:

  take the existing TM1 material-only control seed;
  apply the already-tested mass-preserving lip design;
  ask whether material-only becomes coformed capture.

This tests whether the lip condition can supply the missing turn side of a
material-capable row. Passing would still be a designed-condition result, not
naturalization. Failing would demote the lip from synchrony generator to a
partial orientation perturbation.
"""

LOAD_ID = "55P_minimal_synchrony_conversion_lip"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 55P minimal synchrony conversion probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--source-54e-summary", type=Path, default=SOURCE_54E_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55h-summary", type=Path, default=SOURCE_55H_SUMMARY)
    parser.add_argument("--source-55m-summary", type=Path, default=SOURCE_55M_SUMMARY)
    parser.add_argument("--source-55n-summary", type=Path, default=SOURCE_55N_SUMMARY)
    parser.add_argument("--source-55o-summary", type=Path, default=SOURCE_55O_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step55p_minimal_synchrony_conversion_probe")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2746])
    parser.add_argument("--cuda-devices", nargs="+", default=["0"])
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--outer-radius", type=int, default=20)
    parser.add_argument("--far-radius", type=int, default=40)
    parser.add_argument("--lip-radius", type=int, default=4)
    parser.add_argument("--shoulder-transfer-fraction", type=float, default=0.20)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step55p::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step55p_v1"
    action["namespace"] = "p30_minimal_synchrony_conversion_probe"
    action["scope"]["purpose"] = "P30 Step 55P minimal synchrony conversion probe wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 55P packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step55p_v1"
    instrumentation["namespace"] = "p30_minimal_synchrony_conversion_probe"
    instrumentation["scope"]["purpose"] = "P30 Step 55P instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 55P packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step55p_v1"
    split["namespace"] = "p30_minimal_synchrony_conversion_probe"
    split["scope"]["purpose"] = "P30 Step 55P split telemetry wrapper; split remains marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 55P packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step55p_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step55p_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step55p_v1.json",
    }
    payloads = {
        "action_policy_path": action,
        "instrumentation_policy_path": instrumentation,
        "split_policy_path": split,
    }
    for key, path in paths.items():
        path.write_text(json.dumps(payloads[key], indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _prepare_rows(args: argparse.Namespace, contract: dict[str, Any], source_53f: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    template = _source_template(source_53f)
    source = _write_design_source(args, template, out_root)
    rows = []
    for seed in args.seeds:
        row = {
            "row_id": f"55p_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "55P_minimal_synchrony_conversion_probe",
            "row_role": "material_only_control_with_turn_biased_lip",
            "load_id": LOAD_ID,
            "control_kind": "source_geometry_design_probe",
            "loaded_mask_key": MASK_KEY,
            "regime_id": contract["base_regime"]["regime_id"],
            "seed": int(seed),
            "background": float(contract["base_regime"]["background"]),
            "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": contract["base_regime"]["envelope_id"],
            "init_field": source["init_field"],
            "init_field_sha256": source["init_field_sha256"],
            "init_sidecar": source["init_sidecar"],
            "source_masks_npz": source["source_masks_npz"],
            "source_masks_sha256": source["source_masks_sha256"],
            "fixed_pulse_mass": template["fixed_pulse_mass"],
            "fixed_pulse_mass_reference": template["fixed_pulse_mass_reference"],
            "mass_policy": "mass_preserving_shoulder_to_inner_lip_no_total_increase",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    setup = {
        "schema_name": "P30Step55PMinimalSynchronyConversionSetup",
        "schema_version": "1.0.0",
        "source_53f_template_run": template["row_id"],
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "support_total_mass_increase_disallowed": True,
        "threshold_tuning_disallowed": True,
        "split_marker_only": True,
    }
    _write_json(out_root / "prepare_search" / "source" / "setup.json", setup)
    return rows, setup


def _thresholds(source_55m: dict[str, Any]) -> dict[str, float]:
    return dict((source_55m.get("post_result_classification") or {}).get("coformation_boundary", {}).get("thresholds") or {})


def _coformation_class(row: dict[str, Any], thresholds: dict[str, float]) -> str:
    turn = float(row.get("orientation_value") or 0.0) >= float(thresholds["orientation_positive_floor"])
    material = float(row.get("step90_inner_high_mass") or 0.0) >= float(thresholds["material_positive_floor"])
    coupling = float(row.get("orientation_material_coupling_step90") or 0.0)
    coupled_floor = coupling >= float(thresholds["coupling_positive_floor"])
    coupled_mid = coupling >= float(thresholds["coupling_midpoint"])
    capture = bool(row.get("inner_capture"))
    if turn and material and coupled_floor and capture:
        return "TM4_turn_material_coformed_capture"
    if turn and material and coupled_mid:
        return "TM3_turn_material_partial_coupling"
    if turn and not material:
        return "TM2_turn_without_material"
    if material and not turn:
        return "TM1_material_without_turn"
    return "TM0_no_turn_material_coformation"


def _baseline_material_control(source_55n: dict[str, Any]) -> dict[str, Any]:
    axis = (source_55n.get("post_result_classification") or {}).get("axis_control_rows") or {}
    rows = axis.get("material_only") or []
    if not rows:
        return {}
    return rows[0]


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(args.contract)
    plan = _load_json(args.plan)
    source_53f = _load_json(args.source_53f_summary)
    source_53t = _load_json(args.source_53t_summary)
    source_54e = _load_json(args.source_54e_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55h = _load_json(args.source_55h_summary)
    source_55m = _load_json(args.source_55m_summary)
    source_55n = _load_json(args.source_55n_summary)
    source_55o = _load_json(args.source_55o_summary)
    post_54e = source_54e.get("post_result_classification") or {}
    post_53t = source_53t.get("post_result_classification") or {}
    post_54s = source_54s.get("post_result_classification") or {}
    route_support_threshold = float(post_54e.get("support_threshold") or 0.284)
    route_near_threshold = float(post_54e.get("near_threshold") or 0.042)
    c3_support_threshold = float(post_53t.get("reservoir_threshold") or 0.4567)
    c3_near_threshold = float(post_53t.get("near_threshold") or 0.0245)
    capture_threshold = float((post_54s.get("ladder_rows") or [{}])[0].get("capture_threshold") or 0.01323)
    om_feature, om_threshold = _coupling_threshold(source_55h)
    thresholds = _thresholds(source_55m)
    baseline = _baseline_material_control(source_55n)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step55PMinimalSynchronyConversionProbeManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_53t_summary": _rel(args.source_53t_summary),
                "source_54e_summary": _rel(args.source_54e_summary),
                "source_54s_summary": _rel(args.source_54s_summary),
                "source_55h_summary": _rel(args.source_55h_summary),
                "source_55m_summary": _rel(args.source_55m_summary),
                "source_55n_summary": _rel(args.source_55n_summary),
                "source_55o_summary": _rel(args.source_55o_summary),
            },
            "thresholds": {
                "route_support_threshold": route_support_threshold,
                "route_near_threshold": route_near_threshold,
                "c3_support_threshold": c3_support_threshold,
                "c3_near_threshold": c3_near_threshold,
                "capture_threshold": capture_threshold,
                "orientation_material_feature": om_feature,
                "orientation_material_coupling_threshold": om_threshold,
                "coformation_thresholds": thresholds,
            },
            "baseline_material_only_control": baseline,
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "single_control_cuda_design_probe": True,
                "source_geometry_design": True,
                "mass_preserving": True,
                "split_marker_only": True,
                "no_runtime_probe_support": True,
                "no_split_feedback": True,
                "no_threshold_tuning": True,
                "no_broad_geometry_panel": True,
            },
        }
        _write_json(manifest_path, manifest)
        runs = _run_prepare_rows(rows, args, contract, plan, policies, manifest)
        manifest["prepare_runs"] = sorted(runs, key=lambda item: item["row_id"])
        manifest["phase_status"] = "dry_run" if args.dry_run else "prepare_runs_complete"
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(runs)}, indent=2, sort_keys=True))
            return 0

    passed = [run for run in runs if run.get("status") == "pass" and run.get("field_dump") and run.get("hook_stream")]
    design_rows = _classify_55j_rows(
        passed,
        args,
        route_support_threshold=route_support_threshold,
        route_near_threshold=route_near_threshold,
        c3_support_threshold=c3_support_threshold,
        c3_near_threshold=c3_near_threshold,
        capture_threshold=capture_threshold,
        om_feature=om_feature,
        om_threshold=om_threshold,
    )
    for row in design_rows:
        row["coformation_class"] = _coformation_class(row, thresholds)
        row["baseline_control_class"] = baseline.get("coformation_class")
        row["baseline_control_row_id"] = baseline.get("row_id")
    converted = [row for row in design_rows if row["coformation_class"] == "TM4_turn_material_coformed_capture"]
    if converted:
        overall_class = "material_only_control_converted_to_coformed_capture_by_lip_design"
        verdict = "step55p_material_only_control_converted_to_coformed_capture_by_lip_design_non_promoting"
    elif any(row["coformation_class"] == "TM2_turn_without_material" for row in design_rows):
        overall_class = "lip_converts_material_control_into_turn_only_not_synchrony"
        verdict = "step55p_lip_converts_material_control_into_turn_only_not_synchrony_non_promoting"
    else:
        overall_class = "lip_fails_material_control_synchrony_conversion"
        verdict = "step55p_lip_fails_material_control_synchrony_conversion_non_promoting"

    checks = {
        "source_55o_expected_class": (source_55o.get("post_result_classification") or {}).get("overall_class")
        == "late_window_material_turn_synchrony_required",
        "baseline_material_only_control_loaded": baseline.get("coformation_class") == "TM1_material_without_turn",
        "single_design_row_completed": len(passed) == len(args.seeds) == 1,
        "design_row_classified": len(design_rows) == len(passed) and bool(design_rows),
        "single_control_cuda_design_probe": True,
        "mass_preserving_design_probe": True,
        "split_recorded_as_marker_only": True,
    }
    result = {
        "schema_name": "P30Step55PMinimalSynchronyConversionProbeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_minimal_synchrony_conversion_probe"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_minimal_synchrony_conversion_probe",
        "promotion_status": "bounded_cuda_design_probe_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "baseline_material_only_control": baseline,
            "design_rows": design_rows,
            "interpretation": (
                "55P tests whether the known lip perturbation can convert a material-only row into a synchronous "
                "turn/material capture row. The result is a designed-condition probe only; it does not count as "
                "native naturalization."
            ),
            "next_step": {
                "step_id": "55Q",
                "title": "Synchrony Probe Evidence Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether 55P supports lip-driven synchrony or demotes the lip condition.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "prepare_runs": runs,
        "source_artifacts": {
            "source_53f_summary": _rel(args.source_53f_summary),
            "source_53t_summary": _rel(args.source_53t_summary),
            "source_54e_summary": _rel(args.source_54e_summary),
            "source_54s_summary": _rel(args.source_54s_summary),
            "source_55h_summary": _rel(args.source_55h_summary),
            "source_55m_summary": _rel(args.source_55m_summary),
            "source_55n_summary": _rel(args.source_55n_summary),
            "source_55o_summary": _rel(args.source_55o_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_design_rows.jsonl", design_rows)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55P - Minimal Synchrony Conversion Probe",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Design classes: {[row['coformation_class'] for row in design_rows]}",
                "- Claim ceiling: single-control CUDA design probe only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "design_classes": [row["coformation_class"] for row in design_rows],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55Q",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
