#!/usr/bin/env python3
"""P30 Step 49ZJ: validate min-component-pixels detector candidate."""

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


SOURCE_49ZI_SUMMARY = (
    ROOT
    / "outputs/p30/step49zi-detector-predicate-roi-classifier-v1/"
    / "p30_step49zi_detector_predicate_roi_classifier_summary.json"
)
SOURCE_49ZI_LADDER = (
    ROOT
    / "outputs/p30/step49zi-detector-predicate-roi-classifier-v1/"
    / "p30_step49zi_detector_predicate_roi_classifier_classification_ladder.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49zj-min-component-pixels-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zj_min_component_pixels_validation_summary_v1.json"

MIN_COMPONENT_PIXELS = 512


INTRO = """\
Step 49ZJ validates the Step 49ZI detector-predicate candidate.

49ZI replayed candidate detector predicates offline over the 49ZH checkpoint_C0
fields. The current checkpoint_C0 full-field detector remained
control-competitive, but the existing policy knob:

  min_component_pixels = 512

classified as source-specific offline:

  source: 2 / 2
  control: 0 / 2

49ZJ now runs the bounded v23 CUDA validation. It changes no v23 code. The
policy-only detector surface is:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0
  min_component_pixels = 512

The first gate remains:

  source_detected_control_rejected_before_pair_multiplication

Only after that detector gate is evaluated is the post-split geometry
classified.
"""


CLASSES = [
    {
        "class_id": "step49zj_min_component_pixels_detector_validation",
        "definition": "Validates the 49ZI min_component_pixels=512 checkpoint_C0 detector candidate with CUDA.",
        "introduced_by": "P30 Step 49ZJ",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zj_source_detected_control_rejected_gate",
        "definition": "The min-component-pixels detector detects source rows and rejects premature controls.",
        "introduced_by": "P30 Step 49ZJ",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zj_detector_gate_failed",
        "definition": "The min-component-pixels detector failed the source/control specificity gate.",
        "introduced_by": "P30 Step 49ZJ",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zj_post_gate_geometry_classified",
        "definition": "Post-split geometry was classified after the detector gate was evaluated.",
        "introduced_by": "P30 Step 49ZJ",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zj_no_recurrent_polarity_generation_claim",
        "definition": "49ZJ is a policy-only detector validation and does not promote recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZJ",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZJ min-component-pixels detector validation.",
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
    parser.add_argument("--artifact-stem", default="p30_step49zj_min_component_pixels_validation")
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


def _replace_step_prefix(obj: Any) -> Any:
    if isinstance(obj, str):
        return (
            obj.replace("step49ze_", "step49zj_")
            .replace("step49zh_", "step49zj_")
            .replace("49ze_", "49zj_")
            .replace("49zh_", "49zj_")
            .replace("49ZE", "49ZJ")
            .replace("49ZH", "49ZJ")
        )
    if isinstance(obj, list):
        return [_replace_step_prefix(item) for item in obj]
    if isinstance(obj, dict):
        return {key: _replace_step_prefix(value) for key, value in obj.items()}
    return obj


def _write_min_pixels_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    policy = _load_json(base_policy_path)
    policy_id = "p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49zj_minpix512_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zj_min_component_pixels_validation"
    policy.setdefault("scope", {})["purpose"] = "P30 Step 49ZJ min_component_pixels=512 detector validation."
    policy.setdefault("scope", {})["split_feedback_mode"] = "scalar_pair_feedback_v1"

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = "Validate the 49ZI min_component_pixels=512 checkpoint_C0 detector candidate."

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
    scalar_contract["detector_policy_id"] = "p23_scalar_pair_high_c_component_pair_checkpoint_c0_minpix512_policy_p30_step49zj_v1"
    scalar_contract["detector_mode"] = "high_C_component_pair_v1"
    scalar_contract["threshold_quantile"] = 0.985
    scalar_contract["min_component_pixels"] = int(MIN_COMPONENT_PIXELS)
    scalar_contract["min_centroid_separation_px"] = 4.0
    scalar_contract["max_centroid_separation_px"] = 180.0
    scalar_contract["max_components_considered"] = 16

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
    }


def _build_ladder(source_ladder_path: Path) -> dict[str, Any]:
    if _repo(source_ladder_path).exists():
        payload = _load_json(source_ladder_path)
    else:
        payload = {}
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
    out["schema_name"] = "P30Step49ZJMinComponentPixelsValidationLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zj_min_component_pixels_detector_validation"
    out["classes"] = classes
    out["step49zj_ladder"] = [
        "offline_min_component_pixels_candidate",
        "cuda_detector_specificity_gate",
        "post_gate_geometry_classification",
        "future_replication_or_predicate_revision",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZJ - Min Component Pixels Detector Validation",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Detector Gate",
        "",
        f"- Gate: `{post['detector_specificity_gate']}`",
        f"- Passed: `{post['detector_specificity_gate_passed']}`",
        f"- Source detections: {post['source_scalar_detected_rows']} / {post['source_scalar_rows']}",
        f"- Control detections: {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}",
        f"- Control fail-closed rows: {post['control_fail_closed_rows']} / {post['control_scalar_rows']}",
        "",
        "## Geometry",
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
    source_49zi_summary = _load_json(args.source_49zi_summary)
    scalar_policy = _write_min_pixels_policy_wrapper(
        out_root=out_root,
        base_policy_path=_repo(args.base_scalar_policy),
        source_feedback_manifest=feedback_manifest_source,
        selected_rows=selected,
    )
    planned_rows = _validation_rows(selected, scalar_policy, out_root)
    planned_rows = _replace_step_prefix(planned_rows)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZJMinComponentPixelsValidationManifest",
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
        runs = _run_rows(planned_rows, args, manifest_path)
        runs = _replace_step_prefix(runs)
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    row_audits, classified = _classify_runs(runs, args) if not args.dry_run else ([], [])
    row_audits = _replace_step_prefix(row_audits)
    classified = _replace_step_prefix(classified)
    aggregate = _replace_step_prefix(_aggregate(classified))
    post = _replace_step_prefix(_post_result_classification_49zh(classified, source_49y_summary))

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
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "classified_rows_emitted": bool(classified) or bool(args.dry_run),
        "v23_commands_used": all(
            any(str(part).endswith("simulation-v23-cuda.py") for part in row.get("command", []))
            for row in planned_rows
        ),
    }
    check_pass_count = sum(1 for item in checks.values() if bool(item))
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    verdict = post["verdict"] if not args.dry_run else "step49zj_dry_run_not_classified"
    if not args.dry_run:
        if post["detector_specificity_gate_passed"]:
            verdict = "step49zj_min_component_pixels_detector_gate_passed_geometry_classified_non_promoting"
        elif post["source_scalar_detected_rows"] and post["control_scalar_detected_rows"]:
            verdict = "step49zj_min_component_pixels_detector_still_control_competitive_non_promoting"
        elif not post["source_scalar_detected_rows"]:
            verdict = "step49zj_min_component_pixels_detector_lost_source_detection_non_promoting"

    interpretation = (
        "49ZJ validates the 49ZI min_component_pixels=512 checkpoint_C0 detector candidate with v23 CUDA. "
        f"The detector gate `{post['detector_specificity_gate']}` passed={post['detector_specificity_gate_passed']}: "
        f"source detections were {post['source_scalar_detected_rows']} / {post['source_scalar_rows']} and control "
        f"detections were {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}. "
        f"The geometry consequence class is {post['consequence_class']}. This is a policy-only detector validation, "
        "not a recurrence, identity, abundance, reproduction, or basin claim."
    )

    summary = {
        "schema_name": "P30Step49ZJMinComponentPixelsValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZJ",
        "phase_status": (
            "completed_min_component_pixels_validation_non_promoting"
            if all(checks.values()) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_min_component_pixels_validation")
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
                "49ZJ validates an existing v23 policy-only min_component_pixels detector candidate. "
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
                "detector_gate_passed": post["detector_specificity_gate_passed"],
                "specificity_class": post["specificity_class"],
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
