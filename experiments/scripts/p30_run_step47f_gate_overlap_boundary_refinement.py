#!/usr/bin/env python3
"""P30 Step 47F: refine the gate/loaded-overlap boundary."""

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
    _fmt,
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
from p30_run_step47e_gate_competence_interpolation import (  # noqa: E402
    MIN_OVERLAP_MEAN,
    MIN_PEAK_MEAN,
    MIN_SCORE,
    _ellipse_like,
    _gate_competent,
    _loaded_coupled,
    _mean,
)


OUT_ROOT = ROOT / "outputs/p30/step47f-gate-overlap-boundary-refinement-v1"
STEP47E_SUMMARY = (
    ROOT
    / "outputs/p30/step47e-gate-competence-interpolation-v1/"
    / "p30_step47e_gate_competence_interpolation_summary.json"
)
STEP47E_LADDER = (
    ROOT
    / "outputs/p30/step47e-gate-competence-interpolation-v1/"
    / "p30_step47e_classification_ladder_v8.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47f_gate_overlap_boundary_refinement_summary_v1.json"

STEP47F_CLASSES = [
    {
        "class_id": "gate_loaded_overlap_boundary_candidate",
        "definition": (
            "boundary_support_reaches_gate_threshold_and_loaded_overlap_threshold_in_the_same_interpolated_support"
        ),
        "promotion_allowed": "bounded_candidate_only",
        "introduced_by": "P30 Step 47F",
    },
    {
        "class_id": "partial_gate_improved_loaded_coupled_boundary_support",
        "definition": (
            "boundary_support_preserves_loaded_coupling_and_improves_gate_count_without_reaching_gate_threshold"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47F",
    },
    {
        "class_id": "sharp_gate_overlap_boundary",
        "definition": (
            "gate_threshold_appears_only_after_loaded_overlap_drops_below_the_declared_coupling_threshold"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47F",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47F gate/overlap boundary refinement.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47f_gate_overlap_boundary_refinement")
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


def _key_for_y(y_value: float) -> str:
    return f"local_null_east_B_47f_y{int(round(y_value * 10000)):04d}_mask"


def _build_masks(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    variants: dict[str, dict[str, Any]] = {}
    for y_value in [0.310, 0.312, 0.314, 0.316, 0.318, 0.319, 0.320]:
        label = f"y{int(round(y_value * 10000)):04d}"
        load_id = f"47F_boundary_{label}"
        variants[load_id] = {
            "row_role": "boundary_refinement",
            "row_family": "47F_gate_overlap_boundary_refinement",
            "loaded_mask_key": _key_for_y(y_value),
            "mask": _ellipse_like(shape, (0.6450, y_value)),
            "center_x": 0.6450,
            "center_y": y_value,
            "description": (
                "Fine interpolation between 47E y0310 gate-positive support and "
                "47E y0320 loaded-coupled support."
            ),
        }
    return variants


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "gate_overlap_boundary_source"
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
            "schema_name": "P30Step47FGateOverlapBoundaryInitField",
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
            "claim_boundary": "step47f_gate_overlap_boundary_refinement_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"47f_{load_id}_seed{int(seed)}",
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
        "schema_name": "P30Step47FGateOverlapBoundarySetup",
        "schema_version": "1.0.0",
        "source_step47e_summary": _rel(STEP47E_SUMMARY),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variants": setup_variants,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _classify(row_metrics: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    gate_loaded_candidates = [
        load_id
        for load_id, item in row_metrics.items()
        if _loaded_coupled(item, args) and _gate_competent(item, args)
    ]
    partial_loaded_gate = [
        load_id
        for load_id, item in row_metrics.items()
        if _loaded_coupled(item, args) and int(item["gate_pass_count"]) > 0 and not _gate_competent(item, args)
    ]
    loaded_no_gate = [
        load_id
        for load_id, item in row_metrics.items()
        if _loaded_coupled(item, args) and int(item["gate_pass_count"]) == 0
    ]
    gate_low_overlap = [
        load_id
        for load_id, item in row_metrics.items()
        if _gate_competent(item, args) and _mean(item, "loaded_overlap_summary") < MIN_OVERLAP_MEAN
    ]

    assigned: list[str] = []
    if gate_loaded_candidates:
        assigned.append("gate_loaded_overlap_boundary_candidate")
    if partial_loaded_gate:
        assigned.append("partial_gate_improved_loaded_coupled_boundary_support")
    if loaded_no_gate and gate_low_overlap and not gate_loaded_candidates:
        assigned.append("sharp_gate_overlap_boundary")

    if gate_loaded_candidates:
        verdict = "step47f_gate_loaded_overlap_boundary_candidate_non_promoting"
    elif partial_loaded_gate:
        verdict = "step47f_partial_gate_improvement_loaded_coupled_boundary_non_promoting"
    else:
        verdict = "step47f_sharp_gate_overlap_boundary_non_promoting"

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
        "gate_loaded_overlap_boundary_candidates": gate_loaded_candidates,
        "partial_gate_improved_loaded_coupled_loads": partial_loaded_gate,
        "loaded_coupled_no_gate_loads": loaded_no_gate,
        "gate_competent_low_overlap_loads": gate_low_overlap,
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
        "schema_name": "P30Step47FGateOverlapBoundaryRefinementSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_cuda_gate_overlap_boundary_refinement",
        "verdict": classification["verdict"],
        "source_manifest": _rel(manifest_path),
        "basis": {
            "step47e_verdict": "step47e_gate_overlap_tradeoff_phase_non_promoting",
            "declared_object": "gate_loaded_overlap_boundary_refinement",
            "not_tested": "west_A_rescue_or_identity_lineage",
        },
        "method": {
            "mode": "observation_first_boundary_refinement",
            "cuda_dispatched": not bool(args.dry_run),
            "seeds": [int(seed) for seed in args.seeds],
        },
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "property_classification": classification,
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47f_gate_overlap_boundary_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_appendix_c_execution": True,
        },
        "next_recommended_step": "classify_gate_overlap_boundary_before_more_geometry",
    }


def _build_ladder_v9() -> dict[str, Any]:
    ladder = _load_json(STEP47E_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47F_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47FClassificationLadderV9"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47f_extension"
    out["classes"] = classes
    out["step47f_extension_rule"] = "classes_capture_boundary_between_gate_threshold_and_loaded_overlap_threshold"
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step47f_classification_ladder_v9.json", _build_ladder_v9())
    lines = [
        "# P30 Step 47F - Gate/Overlap Boundary Refinement",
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
        "| load | y | score mean | peak mean | overlap mean | body mean | gate pass | strong score |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["row_expression_metrics"].items():
        exposure = summary["source_exposure_metrics"].get(load_id) or {}
        lines.append(
            f"| {load_id} | {_fmt(exposure.get('center_y'))} | {_fmt(item['score_summary']['mean'])} | "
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
            "Step 47F refines a gate/overlap boundary only.",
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
        "schema_name": "P30Step47FGateOverlapBoundaryRefinementManifest",
        "schema_version": "1.0.0",
        "purpose": "Refine the gate/loaded-overlap boundary exposed by Step 47E.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step47f_gate_overlap_boundary_only": True,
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
