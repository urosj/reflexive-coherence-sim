#!/usr/bin/env python3
"""P30 Step 47G: shape/shoulder refinement for gate lift."""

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
from p30_run_step47e_gate_competence_interpolation import (  # noqa: E402
    MIN_OVERLAP_MEAN,
    MIN_PEAK_MEAN,
    MIN_SCORE,
    _ellipse_like,
    _gate_competent,
    _loaded_coupled,
    _mean,
)


OUT_ROOT = ROOT / "outputs/p30/step47g-gate-lift-shape-refinement-v1"
STEP47F_SUMMARY = (
    ROOT
    / "outputs/p30/step47f-gate-overlap-boundary-refinement-v1/"
    / "p30_step47f_gate_overlap_boundary_refinement_summary.json"
)
STEP47F_LADDER = (
    ROOT
    / "outputs/p30/step47f-gate-overlap-boundary-refinement-v1/"
    / "p30_step47f_classification_ladder_v9.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47g_gate_lift_shape_refinement_summary_v1.json"

STEP47G_CLASSES = [
    {
        "class_id": "shape_refined_gate_lift_loaded_coupled_support",
        "definition": (
            "shape_refinement_preserves_loaded_coupling_and_reaches_gate_threshold"
        ),
        "promotion_allowed": "bounded_candidate_only",
        "introduced_by": "P30 Step 47G",
    },
    {
        "class_id": "partial_shape_refined_gate_lift_loaded_coupled_support",
        "definition": (
            "shape_refinement_preserves_loaded_coupling_and_improves_gate_count_without_reaching_gate_threshold"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47G",
    },
    {
        "class_id": "north_cap_shape_morph_member",
        "definition": (
            "area_preserving_support_shape_adds_north_boundary_cap_and_removes_south_boundary_cells"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47G",
    },
    {
        "class_id": "shape_refinement_no_gate_lift",
        "definition": "shape_refinement_does_not_improve_gate_count_under_loaded_coupling",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47G",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47G gate-lift shape refinement.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47g_gate_lift_shape_refinement")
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


def _key_for_variant(label: str) -> str:
    return f"local_null_east_B_47g_{label}_mask"


def _north_cap_morph(shape: tuple[int, int], base_y: float, target_y: float, fraction: float) -> tuple[np.ndarray, dict[str, Any]]:
    yy, _xx = _grid(shape[0], shape[1])
    base = _ellipse_like(shape, (0.6450, base_y))
    target = _ellipse_like(shape, (0.6450, target_y))
    add_pool = np.argwhere(target & ~base)
    remove_pool = np.argwhere(base & ~target)
    count = int(round(min(len(add_pool), len(remove_pool)) * float(fraction)))
    out = base.copy()
    if count > 0:
        add_order = np.argsort(yy[add_pool[:, 0], add_pool[:, 1]])
        remove_order = np.argsort(-yy[remove_pool[:, 0], remove_pool[:, 1]])
        add = add_pool[add_order[:count]]
        remove = remove_pool[remove_order[:count]]
        out[add[:, 0], add[:, 1]] = True
        out[remove[:, 0], remove[:, 1]] = False
    meta = {
        "base_y": float(base_y),
        "target_y": float(target_y),
        "north_cap_fraction": float(fraction),
        "north_cap_cells_added": int(count),
        "south_boundary_cells_removed": int(count),
        "base_area": int(base.sum()),
        "target_area": int(target.sum()),
        "morphed_area": int(out.sum()),
    }
    return out, meta


def _build_masks(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    variants: dict[str, dict[str, Any]] = {}

    for base_y in [0.318, 0.319]:
        label = f"anchor_y{int(round(base_y * 10000)):04d}"
        variants[f"47G_{label}"] = {
            "row_role": "shape_anchor",
            "row_family": "47G_gate_lift_shape_refinement",
            "loaded_mask_key": _key_for_variant(label),
            "mask": _ellipse_like(shape, (0.6450, base_y)),
            "shape_strategy": "same_ellipse_anchor",
            "shape_meta": {
                "base_y": float(base_y),
                "target_y": None,
                "north_cap_fraction": 0.0,
                "north_cap_cells_added": 0,
                "south_boundary_cells_removed": 0,
            },
            "description": "47F boundary anchor rerun in Step 47G source context.",
        }

    for base_y in [0.318, 0.319]:
        for fraction in [0.20, 0.40, 0.60]:
            mask, meta = _north_cap_morph(shape, base_y=base_y, target_y=0.310, fraction=fraction)
            label = f"y{int(round(base_y * 10000)):04d}_northcap{int(round(fraction * 100)):02d}"
            variants[f"47G_{label}"] = {
                "row_role": "north_cap_shape_morph",
                "row_family": "47G_gate_lift_shape_refinement",
                "loaded_mask_key": _key_for_variant(label),
                "mask": mask,
                "shape_strategy": "area_preserving_north_cap_south_trim",
                "shape_meta": meta,
                "description": (
                    "Area-preserving shape morph: add north-boundary cells from y=0.310 "
                    "gate-positive support and remove matched south-boundary cells."
                ),
            }
    return variants


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "gate_lift_shape_source"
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
            "schema_name": "P30Step47GGateLiftShapeInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "shape_strategy": spec["shape_strategy"],
            "shape_meta": spec["shape_meta"],
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step47g_gate_lift_shape_refinement_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"47g_{load_id}_seed{int(seed)}",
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
        "schema_name": "P30Step47GGateLiftShapeSetup",
        "schema_version": "1.0.0",
        "source_step47f_summary": _rel(STEP47F_SUMMARY),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variants": setup_variants,
        "heavy_validation_deferred": {
            "needed": True,
            "reason": "Step 47D-G are lightweight P30 classification rows, not P29 Step 11-style full witness/replay rows.",
            "suggested_panel": [
                "47D_candidate_high_proposal",
                "47F_boundary_y3180",
                "47F_boundary_y3190",
                "best_47G_shape_refinement_if_any",
                "47F_boundary_y3100",
            ],
        },
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _classify(row_metrics: dict[str, Any], source: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    full_candidates = [
        load_id
        for load_id, item in row_metrics.items()
        if _loaded_coupled(item, args) and _gate_competent(item, args)
    ]
    partial_candidates = [
        load_id
        for load_id, item in row_metrics.items()
        if _loaded_coupled(item, args) and int(item["gate_pass_count"]) > 0 and not _gate_competent(item, args)
    ]
    anchors = [
        load_id
        for load_id, item in row_metrics.items()
        if str((source.get(load_id) or {}).get("shape_strategy")) == "same_ellipse_anchor"
        and _loaded_coupled(item, args)
        and int(item["gate_pass_count"]) > 0
    ]
    shape_partials = [
        load_id
        for load_id in partial_candidates
        if str((source.get(load_id) or {}).get("shape_strategy")) == "area_preserving_north_cap_south_trim"
    ]

    assigned: list[str] = []
    if full_candidates:
        assigned.append("shape_refined_gate_lift_loaded_coupled_support")
    if shape_partials:
        assigned.append("partial_shape_refined_gate_lift_loaded_coupled_support")
    if any(str((source.get(load_id) or {}).get("shape_strategy")) == "area_preserving_north_cap_south_trim" for load_id in row_metrics):
        assigned.append("north_cap_shape_morph_member")
    if not full_candidates and not shape_partials:
        assigned.append("shape_refinement_no_gate_lift")

    if full_candidates:
        verdict = "step47g_shape_refined_gate_lift_loaded_coupled_candidate_non_promoting"
    elif shape_partials:
        verdict = "step47g_partial_shape_gate_lift_loaded_coupled_non_promoting"
    elif partial_candidates or anchors:
        verdict = "step47g_anchor_partial_gate_lift_reproduced_no_shape_gain_non_promoting"
    else:
        verdict = "step47g_shape_refinement_no_gate_lift_non_promoting"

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
        "shape_refined_gate_lift_candidates": full_candidates,
        "partial_shape_refined_gate_lift_loads": shape_partials,
        "all_partial_loaded_coupled_loads": partial_candidates,
        "loaded_coupled_anchor_partials": anchors,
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
            source[load_id]["shape_strategy"] = variant.get("shape_strategy")
            source[load_id]["shape_meta"] = variant.get("shape_meta")
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_metrics = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    classification = _classify(row_metrics, source, args)
    return {
        "schema_name": "P30Step47GGateLiftShapeRefinementSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_cuda_gate_lift_shape_refinement",
        "verdict": classification["verdict"],
        "source_manifest": _rel(manifest_path),
        "basis": {
            "step47f_verdict": "step47f_partial_gate_improvement_loaded_coupled_boundary_non_promoting",
            "declared_object": "shape_refined_gate_lift_under_loaded_coupling",
            "not_tested": "p29_step11_heavy_witness_equivalence_or_identity_lineage",
        },
        "method": {
            "mode": "observation_first_shape_refinement",
            "cuda_dispatched": not bool(args.dry_run),
            "seeds": [int(seed) for seed in args.seeds],
        },
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "property_classification": classification,
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47g_gate_lift_shape_refinement_only": True,
            "p29_step11_heavy_validation_deferred": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_appendix_c_execution": True,
        },
        "next_recommended_step": "classify_47g_before_heavy_validation_or_more_shape_search",
    }


def _build_ladder_v10() -> dict[str, Any]:
    ladder = _load_json(STEP47F_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47G_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47GClassificationLadderV10"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47g_extension"
    out["classes"] = classes
    out["step47g_extension_rule"] = "classes_capture_shape_refinement_gate_lift_without_p29_heavy_witness_promotion"
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step47g_classification_ladder_v10.json", _build_ladder_v10())
    lines = [
        "# P30 Step 47G - Gate-Lift Shape Refinement",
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
        "| load | strategy | cap | score mean | peak mean | overlap mean | body mean | gate pass | strong score |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["row_expression_metrics"].items():
        exposure = summary["source_exposure_metrics"].get(load_id) or {}
        shape_meta = exposure.get("shape_meta") or {}
        lines.append(
            f"| {load_id} | {exposure.get('shape_strategy', '')} | {_fmt(shape_meta.get('north_cap_fraction'))} | "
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
            "Step 47G refines shape under the lightweight P30 classifier only.",
            "A later selected panel should compare against P29 Step 11-like witness/Appendix-C settings.",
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
        "schema_name": "P30Step47GGateLiftShapeRefinementManifest",
        "schema_version": "1.0.0",
        "purpose": "Refine y=0.318-0.319 loaded-coupled boundary with area-preserving north-cap shape morphs.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step47g_gate_lift_shape_refinement_only": True,
            "p29_step11_heavy_validation_deferred": True,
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
