#!/usr/bin/env python3
"""P30 Step 49ZO: compare split-local two-center mechanism axes with integrated classification."""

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
    _selected_rows,
)
from p30_run_step49zj_min_component_pixels_validation import (  # noqa: E402
    MIN_COMPONENT_PIXELS,
    SOURCE_49ZI_SUMMARY,
)
from p30_run_step49zh_checkpoint_c0_constrained_detector_validation import (  # noqa: E402
    _post_result_classification as _post_result_classification_49zh,
)


SOURCE_49ZN_ROOT = ROOT / "outputs/p30/step49zn-split-local-two-center-feedback-validation-v1"
SOURCE_49ZN_SUMMARY = SOURCE_49ZN_ROOT / "p30_step49zn_split_local_two_center_feedback_validation_summary.json"
SOURCE_49ZN_MANIFEST = SOURCE_49ZN_ROOT / "p30_step49zn_split_local_two_center_feedback_validation_manifest.json"
SOURCE_49ZN_LADDER = SOURCE_49ZN_ROOT / "p30_step49zn_split_local_two_center_feedback_validation_classification_ladder.json"

OUT_ROOT = ROOT / "outputs/p30/step49zo-mechanism-axis-refinement-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zo_mechanism_axis_refinement_summary_v1.json"

TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER = "split_local_two_center_flux_coefficient_map"
TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER = "split_local_differential_two_center_flux_coefficient_map"
LOCAL_TARGET_ACTIONS = {
    TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
    TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER,
}

BASELINE_VARIANT = {
    "variant_id": "baseline_49zn_symmetric_scalar_axis_half08_sigma030",
    "axis_family": "baseline_49zn",
    "target_action": TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
    "coupling_beta": 0.15,
    "two_center_axis_source": "scalar_pair_axis",
    "two_center_half_separation_px": 8.0,
    "two_center_sigma_px": 3.0,
    "axis_hypothesis": "reused 49ZN baseline for comparison against all 49ZO axes",
}

VARIANTS = [
    {
        "variant_id": "spacing_compact_sharp_half04_sigma015",
        "axis_family": "spacing_sigma",
        "target_action": TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
        "coupling_beta": 0.15,
        "two_center_axis_source": "scalar_pair_axis",
        "two_center_half_separation_px": 4.0,
        "two_center_sigma_px": 1.5,
        "axis_hypothesis": "closer sharper centers test whether baseline spacing was too wide for split-local scale",
    },
    {
        "variant_id": "spacing_wide_sharp_half16_sigma015",
        "axis_family": "spacing_sigma",
        "target_action": TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
        "coupling_beta": 0.15,
        "two_center_axis_source": "scalar_pair_axis",
        "two_center_half_separation_px": 16.0,
        "two_center_sigma_px": 1.5,
        "axis_hypothesis": "wider sharper centers test whether source single-bipolar outcome was due to under-separated centers",
    },
    {
        "variant_id": "coupling_signed_differential_half08_sigma030",
        "axis_family": "coupling_mode",
        "target_action": TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER,
        "coupling_beta": 0.15,
        "two_center_axis_source": "scalar_pair_axis",
        "two_center_half_separation_px": 8.0,
        "two_center_sigma_px": 3.0,
        "axis_hypothesis": "signed differential coefficient map tests whether symmetric attenuation is the reason two centers collapse into one bipolar difference",
    },
    {
        "variant_id": "orientation_split_primary_axis_half08_sigma030",
        "axis_family": "orientation_phase",
        "target_action": TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
        "coupling_beta": 0.15,
        "two_center_axis_source": "split_primary_axis",
        "two_center_half_separation_px": 8.0,
        "two_center_sigma_px": 3.0,
        "axis_hypothesis": "split-primary-axis orientation tests whether scalar-pair-axis placement misses local split phase",
    },
    {
        "variant_id": "orientation_split_primary_perpendicular_half08_sigma030",
        "axis_family": "orientation_phase",
        "target_action": TARGET_ACTION_SPLIT_LOCAL_TWO_CENTER,
        "coupling_beta": 0.15,
        "two_center_axis_source": "split_primary_axis_perpendicular",
        "two_center_half_separation_px": 8.0,
        "two_center_sigma_px": 3.0,
        "axis_hypothesis": "perpendicular split-primary-axis orientation tests whether local phase responds to transverse placement",
    },
]


INTRO = """\
Step 49ZO uses the integrated 49ZN classification as its starting object.

49ZN already classified the new v23 split-local two-center target action:

  source_specific_split_local_two_center_map_bounded_bipolar_difference_without_two_center_resolution

So 49ZO is not a separate classifier. It is a comparative mechanism-axis panel
with classification integrated in the runner. The point is not to dive into one
axis too early; it is to compare the actual effect of the four candidate axes
that 49ZN exposed:

  coupling mode:
    symmetric multiplicative attenuation versus signed differential coefficient
    map

  spacing/sigma:
    two_center_half_separation_px and two_center_sigma_px relative to split-local
    scale

  pre-existing split-phase seed:
    inherited selector-like source rows versus premature-lineage controls,
    classified as a row-group axis across the same CUDA outputs

  orientation/phase:
    scalar-pair-axis placement versus split-primary-axis placement

The detector gate remains fixed from 49ZJ/49ZN:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512
  target_action = split_local_two_center_flux_coefficient_map

The question is observational:

  Which axis actually changes the observed post-split class, and which axes
  preserve the 49ZN bounded single-bipolar difference class?
"""


CLASSES = [
    {
        "class_id": "step49zo_mechanism_axis_refinement",
        "definition": "Compares mechanism axes from the Step 49ZN observed class.",
        "introduced_by": "P30 Step 49ZO",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zo_comparative_four_axis_panel",
        "definition": "Compares coupling mode, spacing/sigma, pre-existing seed group, and orientation/phase axes.",
        "introduced_by": "P30 Step 49ZO",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zo_axis_preserves_bounded_bipolar_difference",
        "definition": "A tested axis preserves bounded single-bipolar difference without local two-center geometry.",
        "introduced_by": "P30 Step 49ZO",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zo_axis_changes_observed_geometry_class",
        "definition": "A tested axis changes the observed post-split geometry class relative to 49ZN.",
        "introduced_by": "P30 Step 49ZO",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zo_no_recurrent_polarity_generation_claim",
        "definition": "49ZO is a bounded mechanism-axis refinement and does not promote recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZO",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZO split-local two-center scale refinement.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-selection", type=Path, default=SOURCE_49Y_SELECTION)
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-49zi-summary", type=Path, default=SOURCE_49ZI_SUMMARY)
    parser.add_argument("--source-49zn-summary", type=Path, default=SOURCE_49ZN_SUMMARY)
    parser.add_argument("--source-49zn-manifest", type=Path, default=SOURCE_49ZN_MANIFEST)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZN_LADDER)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zo_mechanism_axis_refinement")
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


def _labelize(obj: Any) -> Any:
    if isinstance(obj, str):
        if "outputs/" in obj or "/telemetry/" in obj or ".npz" in obj or ".jsonl" in obj:
            return obj
        out = obj
        for old in ["step49ze_", "step49zh_", "step49zj_", "step49zn_"]:
            out = out.replace(old, "step49zo_")
        for old in ["49ze_", "49zh_", "49zj_", "49zn_"]:
            out = out.replace(old, "49zo_")
        for old in ["49ZE", "49ZH", "49ZJ", "49ZN"]:
            out = out.replace(old, "49ZO")
        return out
    if isinstance(obj, list):
        return [_labelize(item) for item in obj]
    if isinstance(obj, dict):
        return {key: _labelize(value) for key, value in obj.items()}
    return obj


def _no_feedback_baseline_runs(source_49zn_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        row
        for row in source_49zn_manifest.get("runs", [])
        if str(row.get("status")) == "pass" and str(row.get("mode")) == "no_feedback"
    ]


def _scalar_baseline_runs(source_49zn_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        row
        for row in source_49zn_manifest.get("runs", [])
        if str(row.get("status")) == "pass" and str(row.get("mode")) == "scalar_pair_feedback"
    ]


def _write_variant_policy(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
    variant: dict[str, Any],
) -> dict[str, Any]:
    policy = _load_json(base_policy_path)
    variant_id = str(variant["variant_id"])
    policy_id = f"p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49zo_{variant_id}_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zo_mechanism_axis_refinement"
    policy.setdefault("scope", {})["purpose"] = f"P30 Step 49ZO variant {variant_id}."
    policy.setdefault("scope", {})["split_feedback_mode"] = "scalar_pair_feedback_v1"

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = (
        "Compare mechanism axes after 49ZN bounded bipolar difference classification."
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
    coeff_contract["coupling_beta"] = float(variant["coupling_beta"])

    scalar_contract = contract.setdefault("scalar_pair_feedback_contract", {})
    scalar_contract["enabled"] = True
    scalar_contract["source_surface"] = "checkpoint_C0"
    scalar_contract["anchor_surface"] = "checkpoint_C0"
    scalar_contract["detector_policy_id"] = f"p23_scalar_pair_checkpoint_c0_minpix512_policy_p30_step49zo_{variant_id}_v1"
    scalar_contract["detector_mode"] = "high_C_component_pair_v1"
    scalar_contract["threshold_quantile"] = 0.985
    scalar_contract["min_component_pixels"] = int(MIN_COMPONENT_PIXELS)
    scalar_contract["min_centroid_separation_px"] = 4.0
    scalar_contract["max_centroid_separation_px"] = 180.0
    scalar_contract["max_components_considered"] = 16
    scalar_contract["target_action"] = str(variant["target_action"])
    scalar_contract["two_center_sigma_px"] = float(variant["two_center_sigma_px"])
    scalar_contract["two_center_half_separation_px"] = float(variant["two_center_half_separation_px"])
    scalar_contract["two_center_axis_source"] = str(variant["two_center_axis_source"])

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "variant_id": variant_id,
        "feedback_policy_id": policy_id,
        "feedback_policy_path": _rel(path),
        "feedback_policy_sha256": _sha256(path),
        "axis_family": str(variant["axis_family"]),
        "source_surface": "checkpoint_C0",
        "anchor_surface": "checkpoint_C0",
        "min_component_pixels": int(MIN_COMPONENT_PIXELS),
        "target_action": str(variant["target_action"]),
        "coupling_beta": float(variant["coupling_beta"]),
        "two_center_sigma_px": float(variant["two_center_sigma_px"]),
        "two_center_half_separation_px": float(variant["two_center_half_separation_px"]),
        "two_center_axis_source": str(variant["two_center_axis_source"]),
        "axis_hypothesis": str(variant["axis_hypothesis"]),
    }


def _variant_scalar_rows(
    *,
    selected_rows: list[dict[str, Any]],
    variant_policy: dict[str, Any],
    out_root: Path,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    variant_id = str(variant_policy["variant_id"])
    for selected in selected_rows:
        role = _sanitize(str(selected["h6_role"]))
        hash_prefix = str(selected["feedback_source_run"]["selected_prepare_hash"])[:8]
        source_tag = _sanitize(str(selected["feedback_source_run"]["row_id"]))[:64]
        source_run = selected["feedback_source_run"]
        row_id = f"49zo_{variant_id}_scalar_pair_feedback_{role}_{source_tag}_{hash_prefix}"
        run_dir = out_root / "variants" / variant_id / "scalar_pair_feedback" / row_id
        cmd = _rewrite_command_for_v23([str(item) for item in source_run["command"]], run_dir)
        _set_arg_value(cmd, "--appendix-c-split-feedback-policy-id", variant_policy["feedback_policy_id"])
        _set_arg_value(cmd, "--appendix-c-split-feedback-policy-path", variant_policy["feedback_policy_path"])
        rows.append(
            {
                "row_id": row_id,
                "variant_id": variant_id,
                "mode": "scalar_pair_feedback",
                "feedback_enabled": True,
                "feedback_mode_expected": "scalar_pair_feedback_v1",
                "axis_family": str(variant_policy["axis_family"]),
                "target_action": str(variant_policy["target_action"]),
                "coupling_beta": float(variant_policy["coupling_beta"]),
                "two_center_axis_source": str(variant_policy["two_center_axis_source"]),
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
                "two_center_sigma_px": float(variant_policy["two_center_sigma_px"]),
                "two_center_half_separation_px": float(variant_policy["two_center_half_separation_px"]),
                "run_dir": _rel(run_dir),
                "telemetry_dir": _rel(run_dir / "telemetry"),
                "checkpoint_dir": _rel(run_dir / "native_c_checkpoints"),
                "command": cmd,
                "status": "pending",
            }
        )
    return rows


def _map_telemetry(path_raw: str | None, *, expected_action: str) -> dict[str, Any]:
    if not path_raw:
        return {"available": False, "path": "", "reason": "missing_hook_path"}
    path = _repo(path_raw)
    if not path.exists():
        return {"available": False, "path": _rel(path), "reason": "missing_hook_file"}

    target_actions: Counter[str] = Counter()
    map_classes: Counter[str] = Counter()
    coefficient_modes: Counter[str] = Counter()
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
        coefficient_mode = record.get("appendix_c_split_feedback_scalar_pair_coefficient_mode")
        if target_action:
            target_actions[str(target_action)] += 1
            map_steps.append(step)
        if map_class:
            map_classes[str(map_class)] += 1
        if coefficient_mode:
            coefficient_modes[str(coefficient_mode)] += 1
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
        "coefficient_mode_counts": dict(sorted(coefficient_modes.items())),
        "two_center_sigma_px_values": sorted(set(sigma_values)),
        "two_center_half_separation_px_values": sorted(set(half_sep_values)),
        "two_center_axis_source_counts": dict(sorted(axis_sources.items())),
        "target_action_observed": expected_action in target_actions,
        "map_class_observed": expected_action in map_classes,
    }


def _attach_map_telemetry_for_action(
    *,
    runs: list[dict[str, Any]],
    row_audits: list[dict[str, Any]],
    classified: list[dict[str, Any]],
    expected_action: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    run_by_id = {str(row["row_id"]): row for row in runs}
    telemetry_by_id = {
        row_id: _map_telemetry(row.get("hook_stream"), expected_action=expected_action)
        for row_id, row in run_by_id.items()
    }
    for audit in row_audits:
        telemetry = telemetry_by_id.get(str(audit["row_id"])) or {"available": False}
        audit["split_local_expected_map_telemetry"] = telemetry
    for row in classified:
        run = run_by_id.get(str(row["row_id"])) or {}
        telemetry = telemetry_by_id.get(str(row["row_id"])) or {"available": False}
        row["axis_family"] = str(run.get("axis_family") or row.get("axis_family") or "")
        row["target_action"] = str(run.get("target_action") or expected_action)
        row["two_center_axis_source"] = str(run.get("two_center_axis_source") or "")
        row["split_local_expected_target_action_observed"] = bool(telemetry.get("target_action_observed"))
        row["split_local_expected_map_class_observed"] = bool(telemetry.get("map_class_observed"))
        row["split_local_expected_map_telemetry"] = telemetry
        classes = list(row.get("assigned_row_classes") or [])
        if bool(telemetry.get("map_class_observed")):
            classes.append("step49zo_expected_split_local_map_scheduled")
        if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate":
            classes.append("step49zo_local_pair_geometry_candidate")
        elif bool(row.get("field_delta_present")) and str(row.get("mode")) == "scalar_pair_feedback":
            classes.append("step49zo_bounded_difference_without_two_center_geometry")
        row["assigned_row_classes"] = classes
    return row_audits, classified


def _post_result_classification(
    *,
    classified: list[dict[str, Any]],
    source_49y_summary: dict[str, Any],
    expected_action: str,
) -> dict[str, Any]:
    base = _labelize(_post_result_classification_49zh(classified, source_49y_summary))
    scalar = [row for row in classified if row["mode"] == "scalar_pair_feedback"]
    source = [row for row in scalar if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
    controls = [row for row in scalar if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"]

    source_map = sum(1 for row in source if bool(row.get("split_local_expected_map_class_observed")))
    control_map = sum(1 for row in controls if bool(row.get("split_local_expected_map_class_observed")))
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
        geometry_class = "split_local_map_geometry_candidate_all_source_rows"
        verdict = "step49zo_split_local_geometry_candidate_observed_non_promoting"
    elif detector_gate_passed and map_gate_passed and source_local_pair > 0:
        geometry_class = "mixed_split_local_geometry_candidate"
        verdict = "step49zo_mixed_split_local_geometry_candidate_non_promoting"
    elif detector_gate_passed and map_gate_passed and source_bipolar:
        geometry_class = "split_local_map_resolved_single_bipolar_difference_without_pair_multiplication"
        verdict = "step49zo_split_local_map_bounded_bipolar_difference_non_promoting"
    elif detector_gate_passed and map_gate_passed and source_field_delta:
        geometry_class = "split_local_map_bounded_difference_without_resolved_two_center_geometry"
        verdict = "step49zo_split_local_map_bounded_difference_without_two_center_geometry_non_promoting"
    elif detector_gate_passed and map_gate_passed:
        geometry_class = "split_local_map_scheduled_without_measurable_field_delta"
        verdict = "step49zo_split_local_map_no_measurable_delta_non_promoting"
    elif not detector_gate_passed:
        geometry_class = "detector_gate_not_preserved"
        verdict = "step49zo_detector_gate_not_preserved_non_promoting"
    else:
        geometry_class = "map_gate_not_preserved"
        verdict = "step49zo_map_gate_not_preserved_non_promoting"

    base.update(
        {
            "verdict": verdict,
            "target_action": expected_action,
            "map_gate": "source_expected_map_scheduled_control_not_scheduled",
            "map_gate_passed": map_gate_passed,
            "source_expected_map_rows": source_map,
            "control_expected_map_rows": control_map,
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
            "claim_boundary_class": "step49zo_comparative_axis_panel_not_recurrent_polarity_generation",
        }
    )
    return base


def _variant_result(
    *,
    variant: dict[str, Any],
    no_feedback_runs: list[dict[str, Any]],
    scalar_runs: list[dict[str, Any]],
    args: argparse.Namespace,
    source_49y_summary: dict[str, Any],
) -> dict[str, Any]:
    classification_runs = list(no_feedback_runs) + list(scalar_runs)
    row_audits, classified = _classify_runs(classification_runs, args) if not args.dry_run else ([], [])
    expected_action = str(variant["target_action"])
    row_audits, classified = _attach_map_telemetry_for_action(
        runs=classification_runs,
        row_audits=row_audits,
        classified=classified,
        expected_action=expected_action,
    )
    post = _labelize(
        _post_result_classification(
            classified=classified,
            source_49y_summary=source_49y_summary,
            expected_action=expected_action,
        )
    )
    aggregate = _labelize(_aggregate(classified))
    local_pair_rows = int(post.get("source_local_pair_delta_rows") or 0)
    detector_gate = bool(post.get("detector_specificity_gate_passed"))
    map_gate = bool(post.get("map_gate_passed"))
    source_bipolar = int(post.get("source_bipolar_transform_rows") or 0)
    if detector_gate and map_gate and local_pair_rows > 0:
        variant_class = "axis_two_center_candidate"
    elif detector_gate and map_gate and source_bipolar > 0:
        variant_class = "axis_bounded_bipolar_difference_without_two_center_resolution"
    elif detector_gate and map_gate:
        variant_class = "axis_bounded_difference_without_resolved_geometry"
    elif not detector_gate:
        variant_class = "axis_detector_gate_not_preserved"
    else:
        variant_class = "axis_map_gate_not_preserved"
    return {
        "variant": variant,
        "variant_class": variant_class,
        "runs": scalar_runs,
        "row_audits": _labelize(row_audits),
        "classified_rows": _labelize(classified),
        "aggregate_by_role_mode": aggregate,
        "post_result_classification": post,
    }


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
    out["schema_name"] = "P30Step49ZOMechanismAxisRefinementLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zo_mechanism_axis_refinement"
    out["classes"] = classes
    out["step49zo_ladder"] = [
        "49zn_observed_class",
        "compare_candidate_mechanism_axes",
        "coupling_mode_axis",
        "spacing_sigma_axis",
        "pre_existing_seed_group_axis",
        "orientation_phase_axis",
        "integrated_post_result_classification",
        "select_followup_axis_from_observed_effect",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 49ZO - Mechanism-Axis Refinement",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Result",
        "",
        f"- Runs: {summary['run_pass_count']} / {summary['run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Overall class: `{summary['overall_class']}`",
        "",
        "## Variants",
        "",
    ]
    for item in summary["variant_summaries"]:
        post = item["post_result_classification"]
        lines.extend(
            [
                f"### {item['variant_id']}",
                "",
                f"- Axis family: `{item['axis_family']}`",
                f"- Class: `{item['variant_class']}`",
                f"- Target action: `{item['target_action']}`",
                f"- Axis source: `{item['two_center_axis_source']}`",
                f"- Detector gate: `{post['detector_specificity_gate_passed']}`",
                f"- Map gate: `{post['map_gate_passed']}`",
                f"- Source local-pair delta rows: {post['source_local_pair_delta_rows']} / {post['source_scalar_rows']}",
                f"- Source bipolar rows: {post['source_bipolar_transform_rows']} / {post['source_scalar_rows']}",
                f"- Observed geometry: `{post['observed_geometry_class']}`",
                "",
            ]
        )
    lines.extend(["## Axis Families", ""])
    for family, payload in summary["axis_family_summaries"].items():
        lines.extend(
            [
                f"### {family}",
                "",
                f"- Variants: {payload['variant_count']}",
                f"- Variant classes: `{payload['variant_classes']}`",
                f"- Observed geometry classes: `{payload['observed_geometry_classes']}`",
                "",
            ]
        )
    lines.extend(["## Pre-Existing Seed Axis", ""])
    for group, payload in summary["pre_existing_seed_axis_summary"].items():
        lines.extend(
            [
                f"### {group}",
                "",
                f"- Rows: {payload['row_count']}",
                f"- Detected rows: {payload['detected_rows']}",
                f"- Map rows: {payload['map_rows']}",
                f"- Field-delta rows: {payload['field_delta_rows']}",
                f"- Local-pair rows: {payload['local_pair_rows']}",
                f"- Bipolar rows: {payload['bipolar_rows']}",
                "",
            ]
        )
    lines.extend(["## Interpretation", "", summary["interpretation"], "", "## Next", "", summary["next_recommended_step"], ""])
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
    source_49zn_summary = _load_json(args.source_49zn_summary)
    source_49zn_manifest = _load_json(args.source_49zn_manifest)
    no_feedback_runs = _no_feedback_baseline_runs(source_49zn_manifest)
    baseline_scalar_runs = _scalar_baseline_runs(source_49zn_manifest)

    variant_policies = [
        _write_variant_policy(
            out_root=out_root,
            base_policy_path=_repo(args.base_scalar_policy),
            source_feedback_manifest=feedback_manifest_source,
            selected_rows=selected,
            variant=variant,
        )
        for variant in VARIANTS
    ]
    planned_rows: list[dict[str, Any]] = []
    for policy in variant_policies:
        planned_rows.extend(
            _variant_scalar_rows(
                selected_rows=selected,
                variant_policy=policy,
                out_root=out_root,
            )
        )

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZOMechanismAxisRefinementManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_49zn_summary": _rel(args.source_49zn_summary),
                "source_49zn_manifest": _rel(args.source_49zn_manifest),
                "source_49y_selection": _rel(args.source_49y_selection),
                "source_49zd_summary": _rel(args.source_49zd_summary),
                "source_49zi_summary": _rel(args.source_49zi_summary),
            },
            "variants": variant_policies,
            "reused_no_feedback_rows": no_feedback_runs,
            "reused_baseline_scalar_rows": baseline_scalar_runs,
            "planned_rows": planned_rows,
            "runs": [],
        }
        _write_json(manifest_path, manifest)
        runs = _run_rows(planned_rows, args, manifest_path)
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    runs_by_variant: dict[str, list[dict[str, Any]]] = {str(item["variant_id"]): [] for item in VARIANTS}
    for run in runs:
        runs_by_variant.setdefault(str(run.get("variant_id") or ""), []).append(run)

    variant_results = [
        _variant_result(
            variant=BASELINE_VARIANT,
            no_feedback_runs=no_feedback_runs,
            scalar_runs=sorted(baseline_scalar_runs, key=lambda row: row["row_id"]),
            args=args,
            source_49y_summary=source_49y_summary,
        )
    ] + [
        _variant_result(
            variant=variant,
            no_feedback_runs=no_feedback_runs,
            scalar_runs=sorted(runs_by_variant.get(str(variant["variant_id"]), []), key=lambda row: row["row_id"]),
            args=args,
            source_49y_summary=source_49y_summary,
        )
        for variant in VARIANTS
    ]

    variant_summaries = []
    all_row_audits: list[dict[str, Any]] = []
    all_classified: list[dict[str, Any]] = []
    for result in variant_results:
        post = result["post_result_classification"]
        variant = result["variant"]
        variant_summaries.append(
            {
                "variant_id": str(variant["variant_id"]),
                "axis_family": str(variant["axis_family"]),
                "target_action": str(variant["target_action"]),
                "coupling_beta": float(variant["coupling_beta"]),
                "two_center_axis_source": str(variant["two_center_axis_source"]),
                "two_center_half_separation_px": float(variant["two_center_half_separation_px"]),
                "two_center_sigma_px": float(variant["two_center_sigma_px"]),
                "axis_hypothesis": str(variant["axis_hypothesis"]),
                "variant_class": result["variant_class"],
                "post_result_classification": post,
            }
        )
        for row in result["row_audits"]:
            if str(row.get("mode")) == "scalar_pair_feedback":
                row["variant_id"] = str(variant["variant_id"])
                all_row_audits.append(row)
        for row in result["classified_rows"]:
            if str(row.get("mode")) == "scalar_pair_feedback":
                row["variant_id"] = str(variant["variant_id"])
                all_classified.append(row)

    local_pair_variant_count = sum(
        1
        for item in variant_summaries
        if int(item["post_result_classification"].get("source_local_pair_delta_rows") or 0) > 0
    )
    bounded_bipolar_variant_count = sum(
        1
        for item in variant_summaries
        if item["variant_class"] == "axis_bounded_bipolar_difference_without_two_center_resolution"
    )
    variants_with_changed_class = [
        item
        for item in variant_summaries
        if item["variant_class"]
        != "axis_bounded_bipolar_difference_without_two_center_resolution"
    ]
    axis_family_summaries: dict[str, dict[str, Any]] = {}
    for item in variant_summaries:
        family = str(item["axis_family"])
        family_rows = axis_family_summaries.setdefault(
            family,
            {
                "variant_count": 0,
                "variant_classes": Counter(),
                "local_pair_variant_count": 0,
                "bounded_bipolar_variant_count": 0,
                "observed_geometry_classes": Counter(),
            },
        )
        family_rows["variant_count"] += 1
        family_rows["variant_classes"][str(item["variant_class"])] += 1
        family_rows["observed_geometry_classes"][
            str(item["post_result_classification"].get("observed_geometry_class"))
        ] += 1
        if int(item["post_result_classification"].get("source_local_pair_delta_rows") or 0) > 0:
            family_rows["local_pair_variant_count"] += 1
        if item["variant_class"] == "axis_bounded_bipolar_difference_without_two_center_resolution":
            family_rows["bounded_bipolar_variant_count"] += 1
    axis_family_summaries_json = {
        family: {
            "variant_count": int(payload["variant_count"]),
            "variant_classes": dict(sorted(payload["variant_classes"].items())),
            "local_pair_variant_count": int(payload["local_pair_variant_count"]),
            "bounded_bipolar_variant_count": int(payload["bounded_bipolar_variant_count"]),
            "observed_geometry_classes": dict(sorted(payload["observed_geometry_classes"].items())),
        }
        for family, payload in sorted(axis_family_summaries.items())
    }

    seed_axis_groups: dict[str, dict[str, Any]] = {}
    for row in all_classified:
        group = str(row.get("selection_role") or row.get("h6_role") or "unknown")
        payload = seed_axis_groups.setdefault(
            group,
            {
                "row_count": 0,
                "detected_rows": 0,
                "map_rows": 0,
                "field_delta_rows": 0,
                "local_pair_rows": 0,
                "bipolar_rows": 0,
                "delta_geometry_classes": Counter(),
            },
        )
        payload["row_count"] += 1
        if bool(row.get("scalar_pair_detected_steps")):
            payload["detected_rows"] += 1
        if bool(row.get("split_local_expected_map_class_observed")):
            payload["map_rows"] += 1
        if bool(row.get("field_delta_present")):
            payload["field_delta_rows"] += 1
        if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate":
            payload["local_pair_rows"] += 1
        if str(row.get("delta_geometry_class")) == "resolved_single_bipolar_transform_without_pair_multiplication":
            payload["bipolar_rows"] += 1
        payload["delta_geometry_classes"][str(row.get("delta_geometry_class"))] += 1
    pre_existing_seed_axis_summary = {
        group: {
            "row_count": int(payload["row_count"]),
            "detected_rows": int(payload["detected_rows"]),
            "map_rows": int(payload["map_rows"]),
            "field_delta_rows": int(payload["field_delta_rows"]),
            "local_pair_rows": int(payload["local_pair_rows"]),
            "bipolar_rows": int(payload["bipolar_rows"]),
            "delta_geometry_classes": dict(sorted(payload["delta_geometry_classes"].items())),
        }
        for group, payload in sorted(seed_axis_groups.items())
    }
    if local_pair_variant_count:
        overall_class = "comparative_axis_panel_finds_two_center_candidate_non_promoting"
        verdict = "step49zo_comparative_axis_panel_two_center_candidate_observed_non_promoting"
    elif bounded_bipolar_variant_count == len(variant_summaries):
        overall_class = "comparative_axis_panel_preserves_bounded_bipolar_difference_without_two_center_resolution"
        verdict = "step49zo_comparative_axis_panel_no_two_center_resolution_non_promoting"
    else:
        overall_class = "comparative_axis_panel_mixed_bounded_difference_classes"
        verdict = "step49zo_comparative_axis_panel_mixed_non_promoting"

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "source_49zd_boundary_loaded": bool(source_49zd_summary.get("verdict")),
        "source_49zi_candidate_loaded": bool(source_49zi_summary.get("verdict")),
        "source_49zn_summary_loaded": bool(source_49zn_summary.get("verdict")),
        "source_49zn_observed_class_loaded": bool(
            (source_49zn_summary.get("post_result_classification") or {}).get("observed_geometry_class")
        ),
        "selected_four_49y_rows": len(selected) == 4,
        "reused_four_no_feedback_rows": len(no_feedback_runs) == 4,
        "reused_four_baseline_scalar_rows": len(baseline_scalar_runs) == 4,
        "five_new_variants_defined": len(VARIANTS) == 5,
        "planned_twenty_scalar_rows": len(planned_rows) == 20,
        "all_four_candidate_axes_represented": args.dry_run
        or (
            {
                "coupling_mode",
                "spacing_sigma",
                "orientation_phase",
            }.issubset({str(item["axis_family"]) for item in VARIANTS})
            and bool(pre_existing_seed_axis_summary)
        ),
        "variant_policies_written": all(_repo(policy["feedback_policy_path"]).exists() for policy in variant_policies),
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "classified_rows_emitted": bool(all_classified) or bool(args.dry_run),
        "v23_commands_used": all(
            any(str(part).endswith("simulation-v23-cuda.py") for part in row.get("command", []))
            for row in planned_rows
        ),
        "v23_differential_action_available": TARGET_ACTION_SPLIT_LOCAL_DIFFERENTIAL_TWO_CENTER
        in SIM_V23.read_text(encoding="utf-8"),
        "v23_split_primary_axis_available": "split_primary_axis" in SIM_V23.read_text(encoding="utf-8"),
    }
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    if args.dry_run:
        verdict = "step49zo_dry_run_not_classified"

    if local_pair_variant_count:
        next_step = (
            "One or more mechanism-axis variants produced local two-center candidates. Classify the winning axis "
            "against localization and source/control specificity before replication."
        )
    else:
        next_step = (
            "No axis resolved local two-center geometry. Use the axis comparison to decide whether the next move "
            "should alter the feedback mechanism again or return to selecting a different pre-existing seed surface."
        )
    interpretation = (
        "49ZO compared the four candidate axes exposed by the 49ZN observed class: coupling mode, spacing/sigma, "
        "pre-existing seed group, and orientation/phase. "
        f"{local_pair_variant_count} / {len(variant_summaries)} classified variants produced local-pair delta rows, while "
        f"{bounded_bipolar_variant_count} / {len(variant_summaries)} classified variants remained bounded single-bipolar differences. "
        f"The overall class is {overall_class}. The result keeps the observation-first boundary: this is a mechanism-axis "
        "classification, not a recurrence, identity, abundance, basin objecthood, learning, collapse, or reproduction claim."
    )

    summary = {
        "schema_name": "P30Step49ZOMechanismAxisRefinementSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZO",
        "phase_status": (
            "completed_mechanism_axis_refinement_non_promoting"
            if all(checks.values()) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_mechanism_axis_refinement")
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "mechanism_axis": "comparative_coupling_spacing_seed_orientation_panel",
        "source_49zn_verdict": source_49zn_summary.get("verdict"),
        "source_49zn_observed_geometry_class": (
            source_49zn_summary.get("post_result_classification") or {}
        ).get("observed_geometry_class"),
        "source_artifacts": {
            "source_49zn_summary": _rel(args.source_49zn_summary),
            "source_49zn_manifest": _rel(args.source_49zn_manifest),
            "source_49y_summary": _rel(args.source_49y_summary),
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
        },
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "run_pass_count": run_pass_count,
        "run_total_count": len(runs),
        "variant_count": len(variant_summaries),
        "new_cuda_variant_count": len(VARIANTS),
        "variant_summaries": variant_summaries,
        "axis_family_summaries": axis_family_summaries_json,
        "pre_existing_seed_axis_summary": pre_existing_seed_axis_summary,
        "variants_with_changed_class": variants_with_changed_class,
        "overall_class": overall_class,
        "local_pair_variant_count": local_pair_variant_count,
        "bounded_bipolar_variant_count": bounded_bipolar_variant_count,
        "interpretation": interpretation,
        "next_recommended_step": next_step,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "simulator_v22_unchanged": True,
            "simulator_v23_modified_in_step": True,
            "simulator_v23_runtime_used": True,
            "classification_integrated_in_runner": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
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
    _write_jsonl(audit_path, all_row_audits)
    _write_jsonl(classified_path, all_classified)
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "runs": f"{run_pass_count}/{len(runs)}",
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "overall_class": overall_class,
                "local_pair_variant_count": local_pair_variant_count,
                "bounded_bipolar_variant_count": bounded_bipolar_variant_count,
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
