#!/usr/bin/env python3
"""P30 Step 49ZH: validate checkpoint-C0 constrained scalar-pair detection."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    BASE_SCALAR_POLICY,
    EXPECTED_V22_SHA256,
    SIM_V22,
    SIM_V23,
    _aggregate,
    _classify_runs,
    _load_json,
    _rel,
    _rewrite_command_for_v23,
    _run_rows,
    _sanitize,
    _set_arg_value,
    _sha256,
    _write_json,
    _write_jsonl,
    _write_text,
)
from p30_run_step49zf_v23_lineage_aware_scalar_pair_search import (  # noqa: E402
    SOURCE_49Y_FEEDBACK_MANIFEST,
    SOURCE_49Y_NO_FEEDBACK_MANIFEST,
    SOURCE_49Y_SELECTION,
    SOURCE_49Y_SUMMARY,
    SOURCE_49ZC_ROWS,
    SOURCE_49ZD_SUMMARY,
    SOURCE_49ZE_LADDER,
    _selected_rows,
)


OUT_ROOT = ROOT / "outputs/p30/step49zh-checkpoint-c0-constrained-detector-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zh_checkpoint_c0_constrained_detector_validation_summary_v1.json"


INTRO = """\
Step 49ZH follows directly from 49ZG.

49ZG classified the current v23 scalar-pair detector surface:

  checkpoint-local scalar C pair proxy:
    source-specific in the existing evidence

  endpoint scalar C pair proxy and live full-field detector:
    control-competitive

The next CUDA step should therefore not ask for pair multiplication yet. The
first validation gate is:

  source_detected_control_rejected_before_pair_multiplication

49ZH tests the smallest available constrained detector surface without changing
v23. The v23 scalar_pair_feedback_v1 policy already allows source_surface and
anchor_surface to be either live_C or checkpoint_C0, with H4 requiring them to
match. 49ZH keeps the same four 49Y/49ZF staged C-initialized selected rows,
but changes the scalar-pair policy wrapper to:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0

This asks whether the source-specific checkpoint-local scalar pair proxy from
49ZC is enough to make the v23 detector source/control specific at split
execution time.

This is still P30 diagnostic work. It is not a recurrence, identity,
reproduction, abundance, basin, learning, collapse, or agency claim.
"""


CLASSES = [
    {
        "class_id": "step49zh_checkpoint_c0_constrained_detector_validation",
        "definition": "Validates scalar_pair_feedback_v1 with source_surface=anchor_surface=checkpoint_C0.",
        "introduced_by": "P30 Step 49ZH",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zh_source_detected_control_rejected_gate",
        "definition": "The constrained detector detects source rows and rejects premature controls.",
        "introduced_by": "P30 Step 49ZH",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zh_checkpoint_c0_detector_control_competitive",
        "definition": "The checkpoint-C0 constrained detector still detects premature controls.",
        "introduced_by": "P30 Step 49ZH",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zh_checkpoint_c0_detector_lost_source",
        "definition": "The checkpoint-C0 constrained detector fails to retain source detection.",
        "introduced_by": "P30 Step 49ZH",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zh_geometry_consequence_after_detector_gate",
        "definition": "Post-split geometry is classified only after detector specificity is known.",
        "introduced_by": "P30 Step 49ZH",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zh_no_recurrent_polarity_generation_claim",
        "definition": "49ZH is a constrained detector validation and does not promote recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZH",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZH checkpoint-C0 constrained detector validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-selection", type=Path, default=SOURCE_49Y_SELECTION)
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZE_LADDER)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zh_checkpoint_c0_constrained_detector_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--endpoint-scalar-threshold-quantile", type=float, default=0.985)
    parser.add_argument("--endpoint-min-component-pixels", type=int, default=12)
    parser.add_argument("--endpoint-min-separation-px", type=float, default=4.0)
    parser.add_argument("--endpoint-max-separation-px", type=float, default=180.0)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_checkpoint_c0_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
) -> dict[str, str]:
    policy = _load_json(base_policy_path)
    policy_id = "p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49zh_checkpoint_c0_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zh_checkpoint_c0_constrained_detector_validation"
    policy.setdefault("scope", {})["purpose"] = "P30 Step 49ZH checkpoint-C0 constrained detector validation."
    policy.setdefault("scope", {})["split_feedback_mode"] = "scalar_pair_feedback_v1"

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = (
        "Validate checkpoint_C0 constrained scalar-pair detector support over the same 49Y selected surface."
    )

    contract = policy.setdefault("policy_contract", {})
    execution = contract.setdefault("execution_tranche", {})
    execution["stable_trusted_anchors_only"] = False
    execution["allowed_packet_ids"] = packet_ids
    packet_shape = contract.setdefault("baseline_packet_shape_contract", {})
    packet_shape["seed"] = "per_row"
    packet_shape["headless_steps"] = "per_regime"

    mode_contract = contract.setdefault("feedback_mode_contract", {})
    mode_contract["selected_mode"] = "scalar_pair_feedback_v1"
    mode_contract["allowed_modes"] = ["scalar_pair_feedback_v1"]

    coeff_contract = contract.setdefault("feedback_coefficient_map_contract", {})
    coeff_contract["mode"] = "scalar_pair_feedback_v1"
    coeff_contract["coupling_beta"] = 0.15

    scalar_contract = contract.setdefault("scalar_pair_feedback_contract", {})
    scalar_contract["enabled"] = True
    scalar_contract["source_surface"] = "checkpoint_C0"
    scalar_contract["anchor_surface"] = "checkpoint_C0"
    scalar_contract["detector_policy_id"] = "p23_scalar_pair_high_c_component_pair_checkpoint_c0_policy_p30_step49zh_v1"
    scalar_contract["detector_mode"] = "high_C_component_pair_v1"

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "feedback_policy_id": policy_id,
        "feedback_policy_path": _rel(path),
        "feedback_policy_sha256": _sha256(path),
        "source_surface": "checkpoint_C0",
        "anchor_surface": "checkpoint_C0",
    }


def _validation_rows(selected_rows: list[dict[str, Any]], scalar_policy: dict[str, str], out_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for selected in selected_rows:
        role = _sanitize(str(selected["h6_role"]))
        hash_prefix = str(selected["feedback_source_run"]["selected_prepare_hash"])[:8]
        source_tag = _sanitize(str(selected["feedback_source_run"]["row_id"]))[:64]
        for mode in ["no_feedback", "scalar_pair_feedback"]:
            source_run = selected["no_feedback_source_run"] if mode == "no_feedback" else selected["feedback_source_run"]
            row_id = f"49zh_{mode}_{role}_{source_tag}_{hash_prefix}"
            run_dir = out_root / mode / row_id
            cmd = _rewrite_command_for_v23([str(item) for item in source_run["command"]], run_dir)
            if mode == "scalar_pair_feedback":
                _set_arg_value(cmd, "--appendix-c-split-feedback-policy-id", scalar_policy["feedback_policy_id"])
                _set_arg_value(cmd, "--appendix-c-split-feedback-policy-path", scalar_policy["feedback_policy_path"])
            rows.append(
                {
                    "row_id": row_id,
                    "mode": mode,
                    "feedback_enabled": mode != "no_feedback",
                    "feedback_mode_expected": "disabled" if mode == "no_feedback" else "scalar_pair_feedback_v1",
                    "scalar_pair_source_surface_expected": "disabled" if mode == "no_feedback" else "checkpoint_C0",
                    "candidate_id": selected["candidate_id"],
                    "source_prepare_row_id": selected["candidate_id"],
                    "source_49y_row_id": source_run["row_id"],
                    "h6_role": selected["h6_role"],
                    "selection_role": selected["selection_role"],
                    "row_role": selected["selection_role"],
                    "load_id": selected["load_id"],
                    "seed": int(selected["seed"]),
                    "packet_id": str(source_run.get("packet_id") or ""),
                    "selected_prepare_hash": str(source_run.get("selected_prepare_hash") or ""),
                    "selected_prepare_step": int(source_run.get("selected_prepare_step") or 0),
                    "checkpoint_scalar_pair_proxy": bool(selected["checkpoint_scalar_pair_proxy"]),
                    "checkpoint_scalar_component_count": int(selected["checkpoint_scalar_component_count"]),
                    "checkpoint_scalar_component_spread_px": float(selected["checkpoint_scalar_component_spread_px"]),
                    "source_pair_relation_observed": bool(selected["source_pair_relation_observed"]),
                    "source_candidate_class": selected["source_candidate_class"],
                    "source_observed_post_split_class": selected["source_observed_post_split_class"],
                    "source_pair_like_observed": bool(selected["source_pair_like_observed"]),
                    "source_low_delta_observed": bool(selected["source_low_delta_observed"]),
                    "early_c_restart_class": selected["early_c_restart_class"],
                    "selector_class": selected["selector_class"],
                    "selector_score": float(selected["selector_score"]),
                    "source_49zc_split_feedback_class": selected["split_feedback_observed_post_split_class"],
                    "source_49zc_split_feedback_transform_class": selected["split_feedback_transform_class"],
                    "run_dir": _rel(run_dir),
                    "telemetry_dir": _rel(run_dir / "telemetry"),
                    "checkpoint_dir": _rel(run_dir / "native_c_checkpoints"),
                    "command": cmd,
                    "status": "pending",
                }
            )
    return rows


def _replace_step_prefix(obj: Any) -> Any:
    if isinstance(obj, str):
        return obj.replace("step49ze_", "step49zh_").replace("49ZE", "49ZH")
    if isinstance(obj, list):
        return [_replace_step_prefix(item) for item in obj]
    if isinstance(obj, dict):
        return {key: _replace_step_prefix(value) for key, value in obj.items()}
    return obj


def _count(rows: list[dict[str, Any]], *, role: str, key: str, value: Any | None = None) -> int:
    role_rows = [row for row in rows if str(row.get("h6_role")) == role]
    if value is None:
        return sum(1 for row in role_rows if bool(row.get(key)))
    return sum(1 for row in role_rows if row.get(key) == value)


def _post_result_classification(classified: list[dict[str, Any]], source_49y_summary: dict[str, Any]) -> dict[str, Any]:
    scalar = [row for row in classified if row["mode"] == "scalar_pair_feedback"]
    no_feedback = [row for row in classified if row["mode"] == "no_feedback"]
    source = [row for row in scalar if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
    controls = [row for row in scalar if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"]

    source_detected = sum(1 for row in source if bool(row.get("scalar_pair_detected_steps")))
    control_detected = sum(1 for row in controls if bool(row.get("scalar_pair_detected_steps")))
    source_fail_closed = sum(1 for row in source if "no_target_detected_fail_closed" in str(row.get("runtime_class")))
    control_fail_closed = sum(1 for row in controls if "no_target_detected_fail_closed" in str(row.get("runtime_class")))
    source_pair_delta = sum(
        1 for row in source if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
    )
    control_pair_delta = sum(
        1 for row in controls if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
    )
    source_bipolar = _count(
        scalar,
        role="source_scalar_checkpoint_pair_proxy",
        key="delta_geometry_class",
        value="resolved_single_bipolar_transform_without_pair_multiplication",
    )
    control_bipolar = _count(
        scalar,
        role="premature_control_no_scalar_checkpoint_pair_proxy",
        key="delta_geometry_class",
        value="resolved_single_bipolar_transform_without_pair_multiplication",
    )
    field_delta_rows = sum(1 for row in scalar if bool(row.get("field_delta_present")))
    no_feedback_execute = sum(1 for row in no_feedback if bool(row.get("execute_reached")))

    detector_gate_passed = bool(source) and source_detected == len(source) and control_detected == 0
    if detector_gate_passed:
        specificity_class = "step49zh_checkpoint_c0_detector_source_specific_gate_passed"
    elif source_detected and control_detected:
        specificity_class = "step49zh_checkpoint_c0_detector_still_control_competitive"
    elif not source_detected and control_detected:
        specificity_class = "step49zh_checkpoint_c0_detector_control_only"
    elif not source_detected:
        specificity_class = "step49zh_checkpoint_c0_detector_lost_source_detection"
    else:
        specificity_class = "step49zh_checkpoint_c0_detector_mixed"

    if detector_gate_passed and source_pair_delta:
        consequence_class = "step49zh_detector_gate_passed_source_pair_multiplication_candidate"
    elif detector_gate_passed and source_bipolar:
        consequence_class = "step49zh_detector_gate_passed_source_single_bipolar_transform_no_pair_multiplication"
    elif detector_gate_passed and field_delta_rows:
        consequence_class = "step49zh_detector_gate_passed_field_consequence_without_pair_multiplication"
    elif detector_gate_passed:
        consequence_class = "step49zh_detector_gate_passed_no_feedback_induced_geometry"
    elif field_delta_rows:
        consequence_class = "step49zh_detector_gate_failed_field_consequence_non_promoting"
    else:
        consequence_class = "step49zh_detector_gate_failed_no_geometry_non_promoting"

    if detector_gate_passed and source_pair_delta:
        verdict = "step49zh_checkpoint_c0_detector_gate_passed_source_pairlike_delta_candidate_non_promoting"
    elif detector_gate_passed:
        verdict = "step49zh_checkpoint_c0_detector_gate_passed_geometry_classified_non_promoting"
    elif source_detected and control_detected:
        verdict = "step49zh_checkpoint_c0_detector_still_control_competitive_non_promoting"
    elif not source_detected:
        verdict = "step49zh_checkpoint_c0_detector_lost_source_detection_non_promoting"
    else:
        verdict = "step49zh_checkpoint_c0_detector_mixed_non_promoting"

    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "verdict": verdict,
        "specificity_class": specificity_class,
        "consequence_class": consequence_class,
        "detector_specificity_gate": "source_detected_control_rejected_before_pair_multiplication",
        "detector_specificity_gate_passed": detector_gate_passed,
        "same_selection_surface_as_49y": True,
        "v23_modified": False,
        "selected_rows": len({str(row["candidate_id"]) for row in classified}),
        "no_feedback_execute_rows": no_feedback_execute,
        "no_feedback_row_count": len(no_feedback),
        "scalar_feedback_field_delta_rows": field_delta_rows,
        "scalar_feedback_row_count": len(scalar),
        "source_scalar_detected_rows": source_detected,
        "source_scalar_rows": len(source),
        "control_scalar_detected_rows": control_detected,
        "control_scalar_rows": len(controls),
        "source_fail_closed_rows": source_fail_closed,
        "control_fail_closed_rows": control_fail_closed,
        "source_pair_delta_rows": source_pair_delta,
        "control_pair_delta_rows": control_pair_delta,
        "source_bipolar_transform_rows": source_bipolar,
        "control_bipolar_transform_rows": control_bipolar,
        "source_delta_geometry_class_counts": dict(sorted(Counter(str(row["delta_geometry_class"]) for row in source).items())),
        "control_delta_geometry_class_counts": dict(
            sorted(Counter(str(row["delta_geometry_class"]) for row in controls).items())
        ),
        "v22_49y_reference": {
            "verdict": source_49y_summary.get("verdict"),
            "aggregate_by_role": source_49y_summary.get("aggregate_by_role") or {},
        },
        "claim_boundary_class": "step49zh_constrained_detector_validation_not_recurrent_polarity_generation",
    }


def _build_ladder(source_ladder_path: Path) -> dict[str, Any]:
    payload: Any = {}
    path = _repo(source_ladder_path)
    if path.exists():
        payload = _load_json(path)
    if isinstance(payload, list):
        out: dict[str, Any] = {"source_ladder_shape": "list", "source_classes": payload}
        classes = list(payload)
    elif isinstance(payload, dict):
        out = dict(payload)
        classes = list(out.get("classes") or out.get("classification_ladder") or [])
    else:
        out = {}
        classes = []

    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZHCheckpointC0ConstrainedDetectorLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zh_checkpoint_c0_constrained_detector_validation"
    out["classes"] = classes
    out["step49zh_ladder"] = [
        "checkpoint_local_scalar_pair_proxy_source_specific_candidate",
        "checkpoint_c0_runtime_detector_validation",
        "source_detected_control_rejected_before_pair_multiplication",
        "post_detector_gate_geometry_classification",
        "future_constrained_detector_or_geometry_rung",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZH - Checkpoint-C0 Constrained Detector Validation",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Gate",
        "",
        f"- Gate: `{post['detector_specificity_gate']}`",
        f"- Passed: `{post['detector_specificity_gate_passed']}`",
        f"- Source detections: {post['source_scalar_detected_rows']} / {post['source_scalar_rows']}",
        f"- Control detections: {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}",
        f"- Control fail-closed rows: {post['control_fail_closed_rows']} / {post['control_scalar_rows']}",
        "",
        "## Consequence",
        "",
        f"- Consequence class: `{post['consequence_class']}`",
        f"- Source pair-delta rows: {post['source_pair_delta_rows']} / {post['source_scalar_rows']}",
        f"- Control pair-delta rows: {post['control_pair_delta_rows']} / {post['control_scalar_rows']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"

    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    selected, feedback_manifest_source, _no_feedback_manifest_source = _selected_rows(args)
    source_49y_summary = _load_json(args.source_49y_summary)
    source_49zd_summary = _load_json(args.source_49zd_summary)
    scalar_policy = _write_checkpoint_c0_policy_wrapper(
        out_root=out_root,
        base_policy_path=_repo(args.base_scalar_policy),
        source_feedback_manifest=feedback_manifest_source,
        selected_rows=selected,
    )
    planned_rows = _validation_rows(selected, scalar_policy, out_root)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZHCheckpointC0ConstrainedDetectorValidationManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_49y_selection": _rel(args.source_49y_selection),
                "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
                "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
                "source_49zc_rows": _rel(args.source_49zc_rows),
                "source_49zd_summary": _rel(args.source_49zd_summary),
            },
            "selected_rows": [
                {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
                for row in selected
            ],
            "scalar_pair_policy": scalar_policy,
            "planned_rows": planned_rows,
            "runs": [],
        }
        _write_json(manifest_path, manifest)
        runs = _run_rows(planned_rows, args, manifest_path)
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    row_audits, classified = _classify_runs(runs, args) if not args.dry_run else ([], [])
    row_audits = _replace_step_prefix(row_audits)
    classified = _replace_step_prefix(classified)
    aggregate = _replace_step_prefix(_aggregate(classified))
    post = _post_result_classification(classified, source_49y_summary)

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "source_49zd_boundary_loaded": bool(source_49zd_summary.get("verdict")),
        "selected_four_49y_rows": len(selected) == 4,
        "planned_eight_v23_rows": len(planned_rows) == 8,
        "scalar_wrapper_policy_written": _repo(scalar_policy["feedback_policy_path"]).exists(),
        "policy_source_surface_checkpoint_c0": scalar_policy["source_surface"] == "checkpoint_C0",
        "policy_anchor_surface_checkpoint_c0": scalar_policy["anchor_surface"] == "checkpoint_C0",
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "classified_rows_emitted": bool(classified) or bool(args.dry_run),
        "v23_commands_used": all(
            any(str(part).endswith("simulation-v23-cuda.py") for part in row.get("command", []))
            for row in planned_rows
        ),
    }
    check_pass_count = sum(1 for item in checks.values() if bool(item))
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    verdict = post["verdict"] if not args.dry_run else "step49zh_dry_run_not_classified"
    interpretation = (
        "49ZH validates the checkpoint_C0 constrained scalar-pair detector over the same 49Y selected surface. "
        f"The detector gate `{post['detector_specificity_gate']}` passed={post['detector_specificity_gate_passed']}: "
        f"source detections were {post['source_scalar_detected_rows']} / {post['source_scalar_rows']} and control "
        f"detections were {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}. "
        f"The geometry consequence class is {post['consequence_class']}. This is a constrained detector validation, "
        "not a recurrence, identity, abundance, reproduction, or basin claim."
    )

    summary = {
        "schema_name": "P30Step49ZHCheckpointC0ConstrainedDetectorValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZH",
        "phase_status": (
            "completed_checkpoint_c0_constrained_detector_validation_non_promoting"
            if all(checks.values()) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_checkpoint_c0_constrained_detector_validation")
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "source_49zd_verdict": source_49zd_summary.get("verdict"),
        "source_49y_verdict": source_49y_summary.get("verdict"),
        "source_artifacts": {
            "source_49y_selection": _rel(args.source_49y_selection),
            "source_49y_summary": _rel(args.source_49y_summary),
            "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
            "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
            "source_49zc_rows": _rel(args.source_49zc_rows),
            "source_49zd_summary": _rel(args.source_49zd_summary),
        },
        "files": {
            "sim_v22": _rel(SIM_V22),
            "sim_v23": _rel(SIM_V23),
            "base_scalar_policy": _rel(args.base_scalar_policy),
            "manifest": _rel(manifest_path),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
            "scalar_wrapper_policy": scalar_policy["feedback_policy_sha256"],
        },
        "selected_rows": [
            {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
            for row in selected
        ],
        "scalar_pair_policy": scalar_policy,
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "run_pass_count": run_pass_count,
        "run_total_count": len(runs),
        "aggregate_by_role_mode": aggregate,
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "simulator_v22_unchanged": True,
            "simulator_v23_unchanged_in_step": True,
            "same_selection_surface_as_49y": True,
            "staged_c_initialized_rows_not_continuous_in_run_recurrence": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "summary": (
                "49ZH validates an existing v23 checkpoint_C0 constrained scalar-pair detector surface. "
                "It does not modify v22 or v23 and does not promote recurrence, identity, abundance, "
                "basin objecthood, learning, collapse, or reproduction."
            ),
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    audit_path = out_root / f"{args.artifact_stem}_row_audits.jsonl"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"

    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, _build_ladder(args.source_ladder))
    _write_jsonl(audit_path, row_audits)
    _write_jsonl(classified_path, classified)
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "runs": f"{run_pass_count}/{len(runs)}",
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "specificity_class": post["specificity_class"],
                "detector_gate_passed": post["detector_specificity_gate_passed"],
                "consequence_class": post["consequence_class"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
