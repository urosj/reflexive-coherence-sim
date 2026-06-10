#!/usr/bin/env python3
"""P30 Step 47D: validate gate/score competent body-coupled support."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _ellipse_mask,
    _fmt,
    _grid,
    _repo_path,
    _write_json,
    _write_npz,
)
from p30_run_step47_east_b_decontamination_rung import (  # noqa: E402
    ORIGINAL_EAST_MASK,
    _analyze_rows,
    _load_step43_source,
    _load_summary,
    _make_loaded_c0,
    _run_rows,
    _source_exposure_metrics,
)


OUT_ROOT = ROOT / "outputs/p30/step47d-gate-score-competent-support-v1"
STEP47C_SUMMARY = (
    ROOT
    / "outputs/p30/step47c-body-coupling-geometry-correction-v1/"
    / "p30_step47c_body_coupling_geometry_correction_summary.json"
)
STEP47C_LADDER = (
    ROOT
    / "outputs/p30/step47c-body-coupling-geometry-correction-v1/"
    / "p30_step47c_classification_ladder_v6.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47d_gate_score_competent_support_validation_summary_v1.json"

MIN_SCORE = 0.60
MIN_PEAK_MEAN = 0.80
MIN_OVERLAP_MEAN = 0.50
NULL_MARGIN = 0.05

STEP47D_CLASSES = [
    {
        "class_id": "gate_score_competent_body_coupled_support",
        "definition": (
            "body_coupled_same_area_support_replicates_loaded_score_peak_lineage_overlap_and_gate_competence"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "localized_gate_score_competent_body_coupled_support",
        "definition": (
            "candidate_gate_score_support_replicates_and_beats_same_shape_local_active_and_background_nulls"
        ),
        "promotion_allowed": "bounded_candidate_only",
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "gate_score_competent_support_family",
        "definition": (
            "candidate_replicates_but_same_shape_nulls_also_express_gate_score_competence"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "single_pocket_gate_score_candidate_nonpromoting",
        "definition": (
            "candidate_gate_score_competence_was_not_reproduced_on_new_seeds"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "score_competent_body_coupled_support_without_gate",
        "definition": (
            "candidate_replicates_loaded_score_peak_lineage_and_loaded_overlap_but_not_no_pulse_gate_status"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "gate_score_competent_low_overlap_neighbor_support",
        "definition": (
            "nearby_support_reaches_gate_status_and_score_threshold_but_loaded_overlap_is_below_declared_property_gate"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "local_shift_score_competitive_without_declared_property",
        "definition": (
            "local_shift_control_is_within_null_margin_by_score_while_failing_the_declared_body_coupled_property"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
    {
        "class_id": "active_null_competitive_gate_score_support",
        "definition": (
            "active_null_same_shape_control_matches_or_beats_candidate_gate_score_expression"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47D",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47D gate/score competent support validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47d_gate_score_competent_support_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2704, 2705, 2706])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--min-loaded-overlap", type=float, default=0.10)
    parser.add_argument("--min-loaded-score", type=float, default=MIN_SCORE)
    parser.add_argument("--required-seed-pass-count", type=int, default=2)
    parser.add_argument("--null-margin", type=float, default=NULL_MARGIN)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ellipse_like(shape: tuple[int, int], center: tuple[float, float]) -> np.ndarray:
    x, y = _grid(shape[0], shape[1])
    return _ellipse_mask(x, y, center=center, sigma_x=0.045, sigma_y=0.060, radius=1.915)


def _build_masks(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    return {
        "47D_candidate_high_proposal": {
            "row_role": "candidate",
            "loaded_mask_key": "local_null_east_B_47d_candidate_high_proposal_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.3300)),
            "description": "47C high-proposal body-coupled same-area candidate.",
        },
        "47D_active_null_ne_same_shape": {
            "row_role": "active_null_control",
            "loaded_mask_key": "local_null_east_B_47d_active_null_ne_same_shape_mask",
            "mask": _ellipse_like(shape, (0.7900, 0.4300)),
            "description": "Same-shape support centered on active_null_ne.",
        },
        "47D_nearby_shift_north": {
            "row_role": "local_shift_control",
            "loaded_mask_key": "local_null_east_B_47d_nearby_shift_north_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.2750)),
            "description": "Same-shape support shifted north of the candidate.",
        },
        "47D_nearby_shift_south": {
            "row_role": "local_shift_control",
            "loaded_mask_key": "local_null_east_B_47d_nearby_shift_south_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.3850)),
            "description": "Same-shape support shifted south of the candidate.",
        },
        "47D_low_source_background": {
            "row_role": "background_control",
            "loaded_mask_key": "local_null_east_B_47d_low_source_background_mask",
            "mask": _ellipse_like(shape, (0.8400, 0.2500)),
            "description": "Same-shape support in low-source background.",
        },
    }


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "gate_score_source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _build_masks(base_masks)
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))

    all_masks = dict(base_masks)
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
    mask_sha = _write_npz(
        source_dir / "source_masks.npz",
        **{key: value.astype(np.uint8) for key, value in all_masks.items()},
    )

    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        c0 = _make_loaded_c0(base_c0, mask, fixed_pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step47DGateScoreInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": "47D_gate_score_competence",
            "loaded_mask_key": spec["loaded_mask_key"],
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step47d_gate_score_competent_support_validation_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"47d_{load_id}_seed{int(seed)}",
                    "row_family": "47D_gate_score_competence",
                    "row_role": spec["row_role"],
                    "variant_id": "combined_boundary_candidate",
                    "load_id": load_id,
                    "control_kind": spec["row_role"],
                    "target_site": None,
                    "loaded_mask_key": spec["loaded_mask_key"],
                    "regime_id": contract["base_regime"]["regime_id"],
                    "seed": int(seed),
                    "background": float(contract["base_regime"]["background"]),
                    "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
                    "envelope_mode": "adaptive_slow_design",
                    "envelope_id": contract["base_regime"]["envelope_id"],
                    "init_field": _rel(init_path),
                    "init_field_sha256": init_sha,
                    "init_sidecar": _rel(sidecar_path),
                    "source_masks_npz": _rel(source_dir / "source_masks.npz"),
                    "source_masks_sha256": mask_sha,
                    "pulse_fraction": float(setup43["pulse_fraction"]),
                    "fixed_pulse_mass": fixed_pulse_mass,
                    "mass_policy": "fixed_mass",
                    "contract_id": contract["contract_id"],
                }
            )

    setup = {
        "schema_name": "P30Step47DGateScoreSetup",
        "schema_version": "1.0.0",
        "source_step47c_summary": _rel(STEP47C_SUMMARY),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variants": setup_variants,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _load_pass(summary: dict[str, Any], args: argparse.Namespace) -> bool:
    return (
        int(summary["strong_score_count"]) >= int(args.required_seed_pass_count)
        and int(summary["gate_pass_count"]) >= int(args.required_seed_pass_count)
        and float(summary["peak_lineage_summary"]["mean"] or 0.0) >= MIN_PEAK_MEAN
        and float(summary["loaded_overlap_summary"]["mean"] or 0.0) >= MIN_OVERLAP_MEAN
    )


def _score_shape_pass(summary: dict[str, Any], args: argparse.Namespace) -> bool:
    return (
        int(summary["strong_score_count"]) >= int(args.required_seed_pass_count)
        and float(summary["peak_lineage_summary"]["mean"] or 0.0) >= MIN_PEAK_MEAN
        and float(summary["loaded_overlap_summary"]["mean"] or 0.0) >= MIN_OVERLAP_MEAN
    )


def _gate_score_low_overlap_pass(summary: dict[str, Any], args: argparse.Namespace) -> bool:
    return (
        int(summary["strong_score_count"]) >= int(args.required_seed_pass_count)
        and int(summary["gate_pass_count"]) >= int(args.required_seed_pass_count)
        and float(summary["peak_lineage_summary"]["mean"] or 0.0) >= MIN_PEAK_MEAN
        and float(summary["loaded_overlap_summary"]["mean"] or 0.0) < MIN_OVERLAP_MEAN
    )


def _classify(row_metrics: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    candidate_id = "47D_candidate_high_proposal"
    candidate = row_metrics[candidate_id]
    controls = {key: value for key, value in row_metrics.items() if key != candidate_id}
    candidate_pass = _load_pass(candidate, args)
    candidate_score_shape_pass = _score_shape_pass(candidate, args)
    passing_controls = [key for key, value in controls.items() if _load_pass(value, args)]
    max_control_score = max(
        (float(value["score_summary"]["mean"] or 0.0) for value in controls.values()),
        default=0.0,
    )
    candidate_score = float(candidate["score_summary"]["mean"] or 0.0)
    margin = candidate_score - max_control_score
    active_score = float(controls["47D_active_null_ne_same_shape"]["score_summary"]["mean"] or 0.0)
    low_overlap_gate_score_controls = [
        key for key, value in controls.items() if _gate_score_low_overlap_pass(value, args)
    ]
    score_competitive_controls = [
        key
        for key, value in controls.items()
        if key != "47D_active_null_ne_same_shape"
        and float(value["score_summary"]["mean"] or 0.0) > 0.0
        and float(value["score_summary"]["mean"] or 0.0) >= candidate_score - float(args.null_margin)
    ]
    assigned: list[str] = []
    if candidate_pass:
        assigned.append("gate_score_competent_body_coupled_support")
        if not passing_controls and margin >= float(args.null_margin):
            assigned.append("localized_gate_score_competent_body_coupled_support")
        else:
            assigned.append("gate_score_competent_support_family")
    elif candidate_score_shape_pass:
        assigned.append("score_competent_body_coupled_support_without_gate")
    else:
        assigned.append("single_pocket_gate_score_candidate_nonpromoting")
    if low_overlap_gate_score_controls:
        assigned.append("gate_score_competent_low_overlap_neighbor_support")
    if score_competitive_controls:
        assigned.append("local_shift_score_competitive_without_declared_property")
    if active_score > 0.0 and active_score >= candidate_score - float(args.null_margin):
        assigned.append("active_null_competitive_gate_score_support")

    if "localized_gate_score_competent_body_coupled_support" in assigned:
        verdict = "step47d_localized_gate_score_competent_support_passes_non_promoting"
    elif "gate_score_competent_body_coupled_support" in assigned:
        verdict = "step47d_gate_score_competent_support_family_non_promoting"
    elif (
        "score_competent_body_coupled_support_without_gate" in assigned
        and "local_shift_score_competitive_without_declared_property" in assigned
    ):
        verdict = "step47d_score_competent_body_coupled_but_gate_absent_with_local_shift_competition_non_promoting"
    elif "score_competent_body_coupled_support_without_gate" in assigned:
        verdict = "step47d_score_competent_body_coupled_but_gate_absent_non_promoting"
    else:
        verdict = "step47d_gate_score_competence_not_reproduced_non_promoting"

    return {
        "verdict": verdict,
        "assigned_classes": assigned,
        "candidate_pass": candidate_pass,
        "candidate_score_shape_pass_without_gate": candidate_score_shape_pass,
        "passing_controls": passing_controls,
        "low_overlap_gate_score_controls": low_overlap_gate_score_controls,
        "score_competitive_controls": score_competitive_controls,
        "candidate_score_mean": candidate_score,
        "max_control_score_mean": max_control_score,
        "candidate_minus_max_control_score_mean": margin,
        "active_null_score_mean": active_score,
        "active_null_competitive": "active_null_competitive_gate_score_support" in assigned,
        "gate": {
            "min_loaded_score": float(args.min_loaded_score),
            "required_seed_pass_count": int(args.required_seed_pass_count),
            "min_peak_mean": MIN_PEAK_MEAN,
            "min_loaded_overlap_mean": MIN_OVERLAP_MEAN,
            "null_margin": float(args.null_margin),
        },
    }


def _summary_from_manifest(
    manifest: dict[str, Any],
    manifest_path: Path,
    args: argparse.Namespace,
    contract: dict[str, Any],
) -> dict[str, Any]:
    analyzed = _analyze_rows(manifest["runs"], args, contract)
    source = _source_exposure_metrics(manifest["setup"])
    for variant in manifest["setup"].get("variants", []):
        load_id = str(variant["load_id"])
        if load_id in source:
            source[load_id]["load_id"] = load_id
            source[load_id]["row_role"] = variant.get("row_role")
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_metrics = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    classification = _classify(row_metrics, args)
    return {
        "schema_name": "P30Step47DGateScoreCompetentSupportValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_cuda_gate_score_competent_support_validation",
        "verdict": classification["verdict"],
        "source_manifest": _rel(manifest_path),
        "basis": {
            "step47c_verdict": "step47c_body_coupling_remains_gate_score_only_non_promoting",
            "declared_property": "gate_score_competent_body_coupled_support",
            "candidate": "47C_body_coupled_high_proposal",
        },
        "method": {
            "mode": "declared_property_validation",
            "not_tested": "can_east_B_become_west_A",
            "cuda_dispatched": not bool(args.dry_run),
            "seeds": [int(seed) for seed in args.seeds],
        },
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "property_classification": classification,
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47d_gate_score_property_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_appendix_c_execution": True,
            "body_lineage_is_qualifier_not_gate": True,
        },
        "next_recommended_step": "classify_47d_result_before_any_step48_design",
    }


def _build_ladder_v7() -> dict[str, Any]:
    ladder = _load_json(STEP47C_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47D_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47DClassificationLadderV7"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47d_extension"
    out["classes"] = classes
    out["step47d_extension_rule"] = "classes_capture_declared_gate_score_support_property_without_body_lineage_promotion"
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step47d_classification_ladder_v7.json", _build_ladder_v7())
    lines = [
        "# P30 Step 47D - Gate/Score Competent Support Validation",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Declared Property",
        "",
        "```text",
        "gate_score_competent_body_coupled_support",
        "not: can east_B become west_A",
        "```",
        "",
        "## Classification",
        "",
        "```json",
        json.dumps(summary["property_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Rows",
        "",
        "| load | role | score mean | peak mean | overlap mean | body mean | gate pass | strong score |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["row_expression_metrics"].items():
        role = str((summary["source_exposure_metrics"].get(load_id) or {}).get("row_role") or "")
        lines.append(
            f"| {load_id} | {role} | {_fmt(item['score_summary']['mean'])} | "
            f"{_fmt(item['peak_lineage_summary']['mean'])} | {_fmt(item['loaded_overlap_summary']['mean'])} | "
            f"{_fmt(item['body_lineage_summary']['mean'])} | {item['gate_pass_count']} / {item['row_count']} | "
            f"{item['strong_score_count']} / {item['row_count']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 47D validates a P30 gate/score support property only.",
            "Body lineage is recorded as a qualifier, not the promotion gate.",
            "It does not promote identity, abundance, commitment, learning, collapse, or Appendix-C claims.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    contract = _load_json(_repo_path(args.contract))
    plan = _load_json(_repo_path(args.plan))
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
        return 0
    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    rows, setup = _write_rows(args, contract)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step47DGateScoreCompetentSupportManifest",
        "schema_version": "1.0.0",
        "purpose": "Validate declared gate_score_competent_body_coupled_support property.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step47d_gate_score_property_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_appendix_c_execution": True,
        },
        "runs": [],
    }
    _write_json(manifest_path, manifest)
    start = time.time()
    results = _run_rows(rows, args, contract, plan, manifest)
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(manifest_path, manifest)
    if not args.dry_run:
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
