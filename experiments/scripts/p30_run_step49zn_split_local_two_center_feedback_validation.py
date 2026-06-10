#!/usr/bin/env python3
"""P30 Step 49ZN: validate v23 split-local two-center feedback."""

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
    _run_rows,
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
    _selected_rows,
)
from p30_run_step49zh_checkpoint_c0_constrained_detector_validation import (  # noqa: E402
    _post_result_classification as _post_result_classification_49zh,
    _validation_rows,
)
from p30_run_step49zj_min_component_pixels_validation import (  # noqa: E402
    MIN_COMPONENT_PIXELS,
    SOURCE_49ZI_LADDER,
    SOURCE_49ZI_SUMMARY,
)


OUT_ROOT = ROOT / "outputs/p30/step49zn-split-local-two-center-feedback-validation-v1"
SUMMARY_CONFIG = (
    ROOT
    / "experiments/configs/"
    / "p30_step49zn_split_local_two_center_feedback_validation_summary_v1.json"
)

TARGET_ACTION = "split_local_two_center_flux_coefficient_map"
DEFAULT_ACTION = "pair_local_flux_coefficient_map"


INTRO = """\
Step 49ZN validates the v23-only split-local two-center feedback target added
by 30H/H7.

The detector gate is intentionally held fixed from 49ZJ:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512

The only intervention change is:

  target_action = split_local_two_center_flux_coefficient_map

This step is observation-first. It does not ask whether the result matches a
predicted promotion class. It asks what the new opt-in map actually expresses:
split-local two-center geometry, carrier-axis reweighting, bounded scar, no
field consequence, or a new observed class.
"""


CLASSES = [
    {
        "class_id": "step49zn_split_local_two_center_feedback_validation",
        "definition": "Validates the v23 opt-in split_local_two_center_flux_coefficient_map target action.",
        "introduced_by": "P30 Step 49ZN",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zn_detector_gate_preserved",
        "definition": "The 49ZJ source/control detector gate remains intact under the new target action.",
        "introduced_by": "P30 Step 49ZN",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zn_split_local_two_center_map_scheduled",
        "definition": "The source row schedules the new split-local two-center map target.",
        "introduced_by": "P30 Step 49ZN",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zn_split_local_two_center_geometry_candidate",
        "definition": "The new map produces local-pair / two-center-like delta geometry.",
        "introduced_by": "P30 Step 49ZN",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zn_bounded_difference_without_two_center_geometry",
        "definition": "The new map produces a field consequence but no local two-center geometry candidate.",
        "introduced_by": "P30 Step 49ZN",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zn_no_recurrent_polarity_generation_claim",
        "definition": "49ZN validates one bounded intervention consequence and does not promote recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZN",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZN split-local two-center feedback validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-selection", type=Path, default=SOURCE_49Y_SELECTION)
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-49zi-summary", type=Path, default=SOURCE_49ZI_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZI_LADDER)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zn_split_local_two_center_feedback_validation")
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
    parser.add_argument("--two-center-sigma-px", type=float, default=3.0)
    parser.add_argument("--two-center-half-separation-px", type=float, default=8.0)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _replace_step_prefix(obj: Any) -> Any:
    if isinstance(obj, str):
        out = obj
        for old in ["step49ze_", "step49zh_", "step49zj_"]:
            out = out.replace(old, "step49zn_")
        for old in ["49ze_", "49zh_", "49zj_"]:
            out = out.replace(old, "49zn_")
        for old in ["49ZE", "49ZH", "49ZJ"]:
            out = out.replace(old, "49ZN")
        return out
    if isinstance(obj, list):
        return [_replace_step_prefix(item) for item in obj]
    if isinstance(obj, dict):
        return {key: _replace_step_prefix(value) for key, value in obj.items()}
    return obj


def _write_two_center_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
    args: argparse.Namespace,
) -> dict[str, Any]:
    policy = _load_json(base_policy_path)
    policy_id = "p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49zn_two_center_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zn_split_local_two_center_feedback_validation"
    policy.setdefault("scope", {})["purpose"] = (
        "P30 Step 49ZN validation of split_local_two_center_flux_coefficient_map."
    )
    policy.setdefault("scope", {})["split_feedback_mode"] = "scalar_pair_feedback_v1"

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = (
        "Validate the v23 opt-in split-local two-center map while preserving the 49ZJ detector gate."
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
    scalar_contract["detector_policy_id"] = "p23_scalar_pair_high_c_component_pair_checkpoint_c0_minpix512_policy_p30_step49zn_v1"
    scalar_contract["detector_mode"] = "high_C_component_pair_v1"
    scalar_contract["threshold_quantile"] = 0.985
    scalar_contract["min_component_pixels"] = int(MIN_COMPONENT_PIXELS)
    scalar_contract["min_centroid_separation_px"] = 4.0
    scalar_contract["max_centroid_separation_px"] = 180.0
    scalar_contract["max_components_considered"] = 16
    scalar_contract["target_action"] = TARGET_ACTION
    scalar_contract["two_center_sigma_px"] = float(args.two_center_sigma_px)
    scalar_contract["two_center_half_separation_px"] = float(args.two_center_half_separation_px)
    scalar_contract["two_center_axis_source"] = "scalar_pair_axis"

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "feedback_policy_id": policy_id,
        "feedback_policy_path": _rel(path),
        "feedback_policy_sha256": _sha256(path),
        "source_surface": "checkpoint_C0",
        "anchor_surface": "checkpoint_C0",
        "min_component_pixels": int(MIN_COMPONENT_PIXELS),
        "threshold_quantile": 0.985,
        "target_action": TARGET_ACTION,
        "two_center_sigma_px": float(args.two_center_sigma_px),
        "two_center_half_separation_px": float(args.two_center_half_separation_px),
        "two_center_axis_source": "scalar_pair_axis",
    }


def _map_telemetry(hook_stream: str | None) -> dict[str, Any]:
    if not hook_stream:
        return {"available": False, "reason": "missing_hook_stream"}
    path = _repo(hook_stream)
    if not path.exists():
        return {"available": False, "path": _rel(path), "reason": "missing_hook_file"}

    target_actions: Counter[str] = Counter()
    map_classes: Counter[str] = Counter()
    map_steps: list[int] = []
    sigma_values: list[float] = []
    half_sep_values: list[float] = []
    axis_sources: Counter[str] = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if record.get("stage") != "post_core_pre_closure":
            continue
        step = int(record.get("step") or 0)
        target_action = record.get("appendix_c_split_feedback_scalar_pair_target_action")
        map_class = record.get("appendix_c_split_feedback_scalar_pair_map_class")
        if target_action:
            target_actions[str(target_action)] += 1
            map_steps.append(step)
        if map_class:
            map_classes[str(map_class)] += 1
        sigma = record.get("appendix_c_split_feedback_scalar_pair_two_center_sigma_px")
        half_sep = record.get("appendix_c_split_feedback_scalar_pair_two_center_half_separation_px")
        axis_source = record.get("appendix_c_split_feedback_scalar_pair_two_center_axis_source")
        if isinstance(sigma, (int, float)):
            sigma_values.append(float(sigma))
        if isinstance(half_sep, (int, float)):
            half_sep_values.append(float(half_sep))
        if axis_source:
            axis_sources[str(axis_source)] += 1

    return {
        "available": True,
        "path": _rel(path),
        "map_telemetry_steps": sorted(set(map_steps)),
        "target_action_counts": dict(sorted(target_actions.items())),
        "map_class_counts": dict(sorted(map_classes.items())),
        "two_center_sigma_px_values": sorted(set(sigma_values)),
        "two_center_half_separation_px_values": sorted(set(half_sep_values)),
        "two_center_axis_source_counts": dict(sorted(axis_sources.items())),
        "target_action_observed": TARGET_ACTION in target_actions,
        "map_class_observed": TARGET_ACTION in map_classes,
    }


def _attach_map_telemetry(
    *,
    runs: list[dict[str, Any]],
    row_audits: list[dict[str, Any]],
    classified: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    run_by_id = {str(row["row_id"]): row for row in runs}
    telemetry_by_id = {
        row_id: _map_telemetry(row.get("hook_stream"))
        for row_id, row in run_by_id.items()
    }
    for audit in row_audits:
        telemetry = telemetry_by_id.get(str(audit["row_id"])) or {"available": False}
        audit["split_local_two_center_map_telemetry"] = telemetry
    for row in classified:
        telemetry = telemetry_by_id.get(str(row["row_id"])) or {"available": False}
        row["split_local_two_center_target_action_observed"] = bool(telemetry.get("target_action_observed"))
        row["split_local_two_center_map_class_observed"] = bool(telemetry.get("map_class_observed"))
        row["split_local_two_center_map_telemetry"] = telemetry
        classes = list(row.get("assigned_row_classes") or [])
        if bool(telemetry.get("map_class_observed")):
            classes.append("step49zn_split_local_two_center_map_scheduled")
        if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate":
            classes.append("step49zn_split_local_two_center_geometry_candidate")
        elif bool(row.get("field_delta_present")) and str(row.get("mode")) == "scalar_pair_feedback":
            classes.append("step49zn_bounded_difference_without_two_center_geometry")
        row["assigned_row_classes"] = classes
    return row_audits, classified


def _post_result_classification(
    *,
    classified: list[dict[str, Any]],
    source_49y_summary: dict[str, Any],
) -> dict[str, Any]:
    base = _replace_step_prefix(_post_result_classification_49zh(classified, source_49y_summary))
    scalar = [row for row in classified if row["mode"] == "scalar_pair_feedback"]
    source = [row for row in scalar if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
    controls = [row for row in scalar if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"]

    source_map = sum(1 for row in source if bool(row.get("split_local_two_center_map_class_observed")))
    control_map = sum(1 for row in controls if bool(row.get("split_local_two_center_map_class_observed")))
    source_local_pair = sum(
        1 for row in source if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
    )
    source_bipolar = sum(
        1
        for row in source
        if str(row.get("delta_geometry_class")) == "resolved_single_bipolar_transform_without_pair_multiplication"
    )
    source_field_delta = sum(1 for row in source if bool(row.get("field_delta_present")))
    control_field_delta = sum(1 for row in controls if bool(row.get("field_delta_present")))

    detector_gate_passed = bool(base.get("detector_specificity_gate_passed"))
    map_gate_passed = bool(source) and source_map == len(source) and control_map == 0
    if detector_gate_passed and map_gate_passed and source_local_pair == len(source):
        geometry_class = "split_local_two_center_geometry_candidate_all_source_rows"
        verdict = "step49zn_split_local_two_center_geometry_candidate_observed_non_promoting"
    elif detector_gate_passed and map_gate_passed and source_local_pair > 0:
        geometry_class = "mixed_split_local_two_center_geometry_candidate"
        verdict = "step49zn_mixed_split_local_two_center_geometry_candidate_non_promoting"
    elif detector_gate_passed and map_gate_passed and source_bipolar:
        geometry_class = "split_local_two_center_map_resolved_single_bipolar_difference_without_pair_multiplication"
        verdict = "step49zn_split_local_two_center_map_bounded_bipolar_difference_non_promoting"
    elif detector_gate_passed and map_gate_passed and source_field_delta:
        geometry_class = "split_local_two_center_map_bounded_difference_without_resolved_two_center_geometry"
        verdict = "step49zn_split_local_two_center_map_bounded_difference_without_two_center_geometry_non_promoting"
    elif detector_gate_passed and map_gate_passed:
        geometry_class = "split_local_two_center_map_scheduled_without_measurable_field_delta"
        verdict = "step49zn_split_local_two_center_map_no_measurable_delta_non_promoting"
    elif not detector_gate_passed:
        geometry_class = "detector_gate_not_preserved"
        verdict = "step49zn_detector_gate_not_preserved_non_promoting"
    else:
        geometry_class = "map_gate_not_preserved"
        verdict = "step49zn_map_gate_not_preserved_non_promoting"

    base.update(
        {
            "verdict": verdict,
            "target_action": TARGET_ACTION,
            "map_gate": "source_two_center_map_scheduled_control_not_scheduled",
            "map_gate_passed": map_gate_passed,
            "source_two_center_map_rows": source_map,
            "control_two_center_map_rows": control_map,
            "source_local_pair_delta_rows": source_local_pair,
            "source_bipolar_transform_rows": source_bipolar,
            "source_field_delta_rows": source_field_delta,
            "control_field_delta_rows": control_field_delta,
            "source_delta_geometry_class_counts": dict(
                sorted(Counter(str(row.get("delta_geometry_class")) for row in source).items())
            ),
            "control_delta_geometry_class_counts": dict(
                sorted(Counter(str(row.get("delta_geometry_class")) for row in controls).items())
            ),
            "observed_geometry_class": geometry_class,
            "claim_boundary_class": "step49zn_split_local_two_center_validation_not_recurrent_polarity_generation",
        }
    )
    return base


def _build_ladder(source_ladder_path: Path) -> dict[str, Any]:
    path = _repo(source_ladder_path)
    payload = _load_json(path) if path.exists() else {}
    if isinstance(payload, dict):
        out = dict(payload)
        classes = list(out.get("classes") or [])
    else:
        out = {}
        classes = []
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZNSplitLocalTwoCenterFeedbackValidationLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zn_split_local_two_center_feedback_validation"
    out["classes"] = classes
    out["step49zn_ladder"] = [
        "implementation_available",
        "detector_gate_preserved",
        "split_local_two_center_map_scheduled",
        "observed_geometry_classified",
        "future_parameter_or_mechanism_revision",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZN - Split-Local Two-Center Feedback Validation",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Gates",
        "",
        f"- Detector gate passed: `{post['detector_specificity_gate_passed']}`",
        f"- Map gate passed: `{post['map_gate_passed']}`",
        f"- Source detections: {post['source_scalar_detected_rows']} / {post['source_scalar_rows']}",
        f"- Control detections: {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}",
        f"- Source two-center map rows: {post['source_two_center_map_rows']} / {post['source_scalar_rows']}",
        f"- Control two-center map rows: {post['control_two_center_map_rows']} / {post['control_scalar_rows']}",
        "",
        "## Geometry",
        "",
        f"- Observed geometry class: `{post['observed_geometry_class']}`",
        f"- Source local-pair delta rows: {post['source_local_pair_delta_rows']} / {post['source_scalar_rows']}",
        f"- Source field-delta rows: {post['source_field_delta_rows']} / {post['source_scalar_rows']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_recommended_step"],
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
    source_49zi_summary = _load_json(args.source_49zi_summary)
    scalar_policy = _write_two_center_policy_wrapper(
        out_root=out_root,
        base_policy_path=_repo(args.base_scalar_policy),
        source_feedback_manifest=feedback_manifest_source,
        selected_rows=selected,
        args=args,
    )
    planned_rows = _replace_step_prefix(_validation_rows(selected, scalar_policy, out_root))

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZNSplitLocalTwoCenterFeedbackValidationManifest",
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
                "source_49zi_summary": _rel(args.source_49zi_summary),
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
        runs = _replace_step_prefix(_run_rows(planned_rows, args, manifest_path))
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    row_audits, classified = _classify_runs(runs, args) if not args.dry_run else ([], [])
    row_audits = _replace_step_prefix(row_audits)
    classified = _replace_step_prefix(classified)
    row_audits, classified = _attach_map_telemetry(runs=runs, row_audits=row_audits, classified=classified)
    aggregate = _replace_step_prefix(_aggregate(classified))
    post = _post_result_classification(classified=classified, source_49y_summary=source_49y_summary)

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "source_49zd_boundary_loaded": bool(source_49zd_summary.get("verdict")),
        "source_49zi_candidate_loaded": bool(source_49zi_summary.get("verdict")),
        "selected_four_49y_rows": len(selected) == 4,
        "planned_eight_v23_rows": len(planned_rows) == 8,
        "scalar_wrapper_policy_written": _repo(scalar_policy["feedback_policy_path"]).exists(),
        "policy_source_surface_checkpoint_c0": scalar_policy["source_surface"] == "checkpoint_C0",
        "policy_anchor_surface_checkpoint_c0": scalar_policy["anchor_surface"] == "checkpoint_C0",
        "policy_min_component_pixels_512": scalar_policy["min_component_pixels"] == MIN_COMPONENT_PIXELS,
        "policy_target_action_two_center": scalar_policy["target_action"] == TARGET_ACTION,
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "classified_rows_emitted": bool(classified) or bool(args.dry_run),
        "v23_commands_used": all(
            any(str(part).endswith("simulation-v23-cuda.py") for part in row.get("command", []))
            for row in planned_rows
        ),
    }
    check_pass_count = sum(1 for item in checks.values() if bool(item))
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    verdict = post["verdict"] if not args.dry_run else "step49zn_dry_run_not_classified"

    interpretation = (
        "49ZN validates the v23 opt-in split-local two-center feedback target on the same selected "
        "49ZJ/49ZK panel. The detector gate "
        f"`{post['detector_specificity_gate']}` passed={post['detector_specificity_gate_passed']}; "
        f"the map gate `{post['map_gate']}` passed={post['map_gate_passed']}. "
        f"The observed geometry class is {post['observed_geometry_class']}. "
        "This is a bounded P30 intervention consequence, not a recurrent polarity generation, identity, "
        "reproduction, abundance, basin objecthood, learning, or collapse claim."
    )
    if post["map_gate_passed"] and post["source_local_pair_delta_rows"]:
        next_step = (
            "Classify the split-local candidate more tightly before replication: localize whether the two-center "
            "delta is centered on the split-local map centers, whether it persists to endpoint, and whether it is "
            "stable under a small two-center half-separation/sigma perturbation."
        )
    elif post["map_gate_passed"]:
        next_step = (
            "Treat the result as a new observed bounded-difference class, then classify why the split-local map did "
            "not resolve a local two-center geometry before sweeping parameters."
        )
    else:
        next_step = (
            "Repair the detector/map scheduling boundary before any geometry search; the two-center mechanism is not "
            "being tested if the map gate does not pass."
        )

    summary = {
        "schema_name": "P30Step49ZNSplitLocalTwoCenterFeedbackValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZN",
        "phase_status": (
            "completed_split_local_two_center_feedback_validation_non_promoting"
            if all(checks.values()) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_split_local_two_center_feedback_validation")
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "source_49zd_verdict": source_49zd_summary.get("verdict"),
        "source_49y_verdict": source_49y_summary.get("verdict"),
        "source_49zi_verdict": source_49zi_summary.get("verdict"),
        "source_artifacts": {
            "source_49y_selection": _rel(args.source_49y_selection),
            "source_49y_summary": _rel(args.source_49y_summary),
            "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
            "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
            "source_49zc_rows": _rel(args.source_49zc_rows),
            "source_49zd_summary": _rel(args.source_49zd_summary),
            "source_49zi_summary": _rel(args.source_49zi_summary),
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
        "scalar_pair_policy": scalar_policy,
        "selected_rows": [
            {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
            for row in selected
        ],
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "run_pass_count": run_pass_count,
        "run_total_count": len(runs),
        "aggregate_by_role_mode": aggregate,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_recommended_step": next_step,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "simulator_v22_unchanged": True,
            "simulator_v23_runtime_used": True,
            "simulator_v23_modified_in_step": False,
            "same_selection_surface_as_49zj": True,
            "target_action": TARGET_ACTION,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "summary": (
                "49ZN validates the new v23 opt-in map on a selected panel. It does not promote "
                "recurrence, identity, abundance, basin objecthood, learning, collapse, or reproduction."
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
                "detector_gate_passed": post["detector_specificity_gate_passed"],
                "map_gate_passed": post["map_gate_passed"],
                "observed_geometry_class": post["observed_geometry_class"],
                "source_local_pair_delta_rows": post["source_local_pair_delta_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
