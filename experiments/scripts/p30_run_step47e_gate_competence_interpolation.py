#!/usr/bin/env python3
"""P30 Step 47E: interpolate loaded support toward gate-competentness."""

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


OUT_ROOT = ROOT / "outputs/p30/step47e-gate-competence-interpolation-v1"
STEP47D_SUMMARY = (
    ROOT
    / "outputs/p30/step47d-gate-score-competent-support-v1/"
    / "p30_step47d_gate_score_competent_support_validation_summary.json"
)
STEP47D_LADDER = (
    ROOT
    / "outputs/p30/step47d-gate-score-competent-support-v1/"
    / "p30_step47d_classification_ladder_v7.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47e_gate_competence_interpolation_summary_v1.json"

MIN_SCORE = 0.60
MIN_PEAK_MEAN = 0.80
MIN_OVERLAP_MEAN = 0.50

STEP47E_CLASSES = [
    {
        "class_id": "gate_competence_improved_loaded_coupled_support",
        "definition": (
            "interpolated_support_keeps_loaded_score_peak_lineage_and_loaded_overlap_while_improving_no_pulse_gate_count"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47E",
    },
    {
        "class_id": "gate_score_loaded_overlap_interpolation_candidate",
        "definition": (
            "interpolated_support_reaches_score_peak_overlap_and_gate_thresholds_in_the_interpolation_sweep"
        ),
        "promotion_allowed": "bounded_candidate_only",
        "introduced_by": "P30 Step 47E",
    },
    {
        "class_id": "gate_overlap_tradeoff_support_phase",
        "definition": (
            "northward_interpolation_improves_gate_status_or_gate_proximity_while_reducing_loaded_overlap_coupling"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47E",
    },
    {
        "class_id": "gate_positive_low_overlap_interpolation_support",
        "definition": (
            "interpolated_support_is_gate_positive_but_fails_loaded_overlap_coupling"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47E",
    },
    {
        "class_id": "loaded_coupled_no_gate_support",
        "definition": (
            "interpolated_support_preserves_loaded_score_peak_lineage_and_overlap_but_has_no_no_pulse_gate_passes"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47E",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47E gate-competence interpolation sweep.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47e_gate_competence_interpolation")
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
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ellipse_like(shape: tuple[int, int], center: tuple[float, float]) -> np.ndarray:
    x, y = _grid(shape[0], shape[1])
    return _ellipse_mask(x, y, center=center, sigma_x=0.045, sigma_y=0.060, radius=1.915)


def _key_for_y(y_value: float) -> str:
    return f"local_null_east_B_47e_y{int(round(y_value * 10000)):04d}_mask"


def _build_masks(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    variants: dict[str, dict[str, Any]] = {}
    for label, y_value, role in [
        ("anchor_high_proposal_y0330", 0.330, "candidate_anchor"),
        ("interp_y0320", 0.320, "interpolation"),
        ("interp_y0310", 0.310, "interpolation"),
        ("interp_y0300", 0.300, "interpolation"),
        ("interp_y0290", 0.290, "interpolation"),
        ("interp_y0280", 0.280, "interpolation"),
        ("anchor_north_y0275", 0.275, "north_anchor"),
    ]:
        load_id = f"47E_{label}"
        variants[load_id] = {
            "row_role": role,
            "row_family": "47E_gate_competence_interpolation",
            "loaded_mask_key": _key_for_y(y_value),
            "mask": _ellipse_like(shape, (0.6450, y_value)),
            "center_x": 0.6450,
            "center_y": y_value,
            "description": (
                "Same-shape fixed-mass east_B support interpolated from high-proposal center "
                "toward the 47D north gate-positive support."
            ),
        }
    return variants


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "gate_interpolation_source"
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
            "schema_name": "P30Step47EGateInterpolationInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "center_x": float(spec["center_x"]),
            "center_y": float(spec["center_y"]),
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step47e_gate_competence_interpolation_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"47e_{load_id}_seed{int(seed)}",
                    "row_family": spec["row_family"],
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
        "schema_name": "P30Step47EGateInterpolationSetup",
        "schema_version": "1.0.0",
        "source_step47d_summary": _rel(STEP47D_SUMMARY),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variants": setup_variants,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _mean(summary: dict[str, Any], key: str) -> float:
    return float((summary.get(key) or {}).get("mean") or 0.0)


def _loaded_coupled(summary: dict[str, Any], args: argparse.Namespace) -> bool:
    return (
        int(summary["strong_score_count"]) >= int(args.required_seed_pass_count)
        and _mean(summary, "peak_lineage_summary") >= MIN_PEAK_MEAN
        and _mean(summary, "loaded_overlap_summary") >= MIN_OVERLAP_MEAN
    )


def _gate_competent(summary: dict[str, Any], args: argparse.Namespace) -> bool:
    return int(summary["gate_pass_count"]) >= int(args.required_seed_pass_count)


def _classify(row_metrics: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    anchor_id = "47E_anchor_high_proposal_y0330"
    anchor = row_metrics[anchor_id]
    anchor_gate = int(anchor["gate_pass_count"])
    assigned_by_load: dict[str, list[str]] = {}
    loaded_coupled: list[str] = []
    gate_competent: list[str] = []
    full_candidates: list[str] = []
    improved_loaded_coupled: list[str] = []
    low_overlap_gate_positive: list[str] = []

    for load_id, item in row_metrics.items():
        classes: list[str] = []
        is_loaded = _loaded_coupled(item, args)
        is_gate = _gate_competent(item, args)
        overlap_mean = _mean(item, "loaded_overlap_summary")
        if is_loaded:
            loaded_coupled.append(load_id)
        if is_gate:
            gate_competent.append(load_id)
        if is_loaded and int(item["gate_pass_count"]) > anchor_gate:
            improved_loaded_coupled.append(load_id)
            classes.append("gate_competence_improved_loaded_coupled_support")
        if is_loaded and is_gate:
            full_candidates.append(load_id)
            classes.append("gate_score_loaded_overlap_interpolation_candidate")
        if is_gate and overlap_mean < MIN_OVERLAP_MEAN:
            low_overlap_gate_positive.append(load_id)
            classes.append("gate_positive_low_overlap_interpolation_support")
        if is_loaded and int(item["gate_pass_count"]) == 0:
            classes.append("loaded_coupled_no_gate_support")
        if classes:
            assigned_by_load[load_id] = classes

    assigned: list[str] = []
    if improved_loaded_coupled:
        assigned.append("gate_competence_improved_loaded_coupled_support")
    if full_candidates:
        assigned.append("gate_score_loaded_overlap_interpolation_candidate")
    if low_overlap_gate_positive:
        assigned.append("gate_positive_low_overlap_interpolation_support")
    if len(gate_competent) > 0 and len(loaded_coupled) > 0 and not full_candidates:
        assigned.append("gate_overlap_tradeoff_support_phase")
    if "loaded_coupled_no_gate_support" in {cls for vals in assigned_by_load.values() for cls in vals}:
        assigned.append("loaded_coupled_no_gate_support")

    if full_candidates:
        verdict = "step47e_gate_score_loaded_overlap_interpolation_candidate_non_promoting"
    elif improved_loaded_coupled:
        verdict = "step47e_gate_competence_improved_under_loaded_coupling_non_promoting"
    elif "gate_overlap_tradeoff_support_phase" in assigned:
        verdict = "step47e_gate_overlap_tradeoff_phase_non_promoting"
    else:
        verdict = "step47e_no_gate_competence_improvement_non_promoting"

    ranked = sorted(
        row_metrics,
        key=lambda load_id: (
            int(row_metrics[load_id]["gate_pass_count"]),
            _mean(row_metrics[load_id], "loaded_overlap_summary"),
            _mean(row_metrics[load_id], "score_summary"),
        ),
        reverse=True,
    )
    return {
        "verdict": verdict,
        "assigned_classes": assigned,
        "assigned_classes_by_load": assigned_by_load,
        "anchor_gate_pass_count": anchor_gate,
        "loaded_coupled_loads": loaded_coupled,
        "gate_competent_loads": gate_competent,
        "gate_competence_improved_loaded_coupled_loads": improved_loaded_coupled,
        "gate_score_loaded_overlap_candidates": full_candidates,
        "gate_positive_low_overlap_loads": low_overlap_gate_positive,
        "ranked_loads_by_gate_overlap_score": ranked,
        "gate": {
            "min_loaded_score": float(args.min_loaded_score),
            "required_seed_pass_count": int(args.required_seed_pass_count),
            "min_peak_mean": MIN_PEAK_MEAN,
            "min_loaded_overlap_mean": MIN_OVERLAP_MEAN,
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
            source[load_id]["center_y"] = variant.get("center_y")
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_metrics = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    classification = _classify(row_metrics, args)
    return {
        "schema_name": "P30Step47EGateCompetenceInterpolationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_cuda_gate_competence_interpolation",
        "verdict": classification["verdict"],
        "source_manifest": _rel(manifest_path),
        "basis": {
            "step47d_verdict": "step47d_score_competent_body_coupled_but_gate_absent_with_local_shift_competition_non_promoting",
            "declared_object": "gate_competence_improvement_under_loaded_support_coupling",
            "not_tested": "west_A_rescue_or_identity_lineage",
        },
        "method": {
            "mode": "observation_first_interpolation_sweep",
            "cuda_dispatched": not bool(args.dry_run),
            "seeds": [int(seed) for seed in args.seeds],
        },
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "property_classification": classification,
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47e_gate_competence_interpolation_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_appendix_c_execution": True,
        },
        "next_recommended_step": "classify_step47e_tradeoff_before_any_new_geometry",
    }


def _build_ladder_v8() -> dict[str, Any]:
    ladder = _load_json(STEP47D_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47E_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47EClassificationLadderV8"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47e_extension"
    out["classes"] = classes
    out["step47e_extension_rule"] = "classes_capture_gate_competence_loaded_overlap_tradeoff_without_identity_or_abundance_promotion"
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step47e_classification_ladder_v8.json", _build_ladder_v8())
    lines = [
        "# P30 Step 47E - Gate-Competence Interpolation",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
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
        "| load | role | y | score mean | peak mean | overlap mean | body mean | gate pass | strong score |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["row_expression_metrics"].items():
        exposure = summary["source_exposure_metrics"].get(load_id) or {}
        lines.append(
            f"| {load_id} | {exposure.get('row_role', '')} | {_fmt(exposure.get('center_y'))} | "
            f"{_fmt(item['score_summary']['mean'])} | {_fmt(item['peak_lineage_summary']['mean'])} | "
            f"{_fmt(item['loaded_overlap_summary']['mean'])} | {_fmt(item['body_lineage_summary']['mean'])} | "
            f"{item['gate_pass_count']} / {item['row_count']} | {item['strong_score_count']} / {item['row_count']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 47E classifies gate competence versus loaded-support coupling.",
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
        "schema_name": "P30Step47EGateCompetenceInterpolationManifest",
        "schema_version": "1.0.0",
        "purpose": "Interpolate high-proposal support toward north gate-positive support to classify gate competence.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step47e_gate_competence_interpolation_only": True,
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
