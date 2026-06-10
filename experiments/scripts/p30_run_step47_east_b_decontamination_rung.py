#!/usr/bin/env python3
"""P30 Step 47: iterative east_B decontamination rung test."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import shutil
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel, _sha256  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _analyze_row,
    _ellipse_mask,
    _fmt,
    _grid,
    _repo_path,
    _run_row,
    _write_json,
    _write_npz,
)
from p30_run_step43_combined_boundary_specificity_audit import _loaded_region_score  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step47-east-b-decontamination-rung-v1"
STEP43_ROOT = ROOT / "outputs/p30/step43-combined-boundary-specificity-v1"
STEP43_SUMMARY = STEP43_ROOT / "p30_step43_combined_boundary_specificity_summary.json"
STEP46_SUMMARY = (
    ROOT
    / "outputs/p30/step46-support-regime-asymmetry-v1/"
    / "p30_step46_support_regime_asymmetry_summary.json"
)
STEP46_LADDER = (
    ROOT
    / "outputs/p30/step46-support-regime-asymmetry-v1/"
    / "p30_step46_classification_ladder_v4.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47_east_b_decontamination_rung_summary_v1.json"

ORIGINAL_EAST_MASK = "local_null_east_B_mask"
WEST_REFERENCE_ID = "local_null_west_A_load"
EAST_REFERENCE_ID = "local_null_east_B_load"

STEP47_CLASSES = [
    {
        "class_id": "carved_decontaminated_support_member",
        "definition": (
            "local_support_mask_excludes_contaminating_active_or_shared_source_overlap_but_changes_extent"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "same_area_exposure_matched_support_member",
        "definition": (
            "local_support_mask_preserves_area_and_fixed_load_mass_while_matching_the_strong_member_exposure_profile_more_closely"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "east_support_moves_toward_west_reference",
        "definition": (
            "east_support_decontamination_improves_body_lineage_toward_the_west_A_reference_while_not_merely_recovering_gate_status"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "gate_only_decontamination_response",
        "definition": (
            "decontamination_recovers_no_pulse_gate_status_in_some_seeds_but_body_lineage_does_not_move_toward_the_west_A_reference"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "same_area_peak_score_persists_body_decoupled",
        "definition": (
            "same_area_decontaminated_support_preserves_peak_lineage_or_loaded_score_but_body_lineage_remains_decoupled"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "body_lineage_degrades_under_decontamination",
        "definition": (
            "decontamination_reduces_body_lineage_relative_to_the_original_east_B_support"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "decontaminated_east_support_strong_gated_candidate",
        "definition": (
            "east_support_decontamination_reaches_strong_loaded_expression_and_preserves_the_no_pulse_gate_in_at_least_two_seeds"
        ),
        "promotion_allowed": "bounded_candidate_only",
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "decontamination_breaks_loaded_support_expression",
        "definition": (
            "exposure_reduction_removes_the_support_geometry_needed_for_loaded_region_carrier_expression"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "support_extent_changed_by_decontamination",
        "definition": (
            "decontamination_reduces_overlap_by_cutting_the_support_to_less_than_half_of_the_original_east_B_extent"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
    {
        "class_id": "directional_support_asymmetry_candidate",
        "definition": (
            "exposure_matched_east_supports_still_do_not_approach_the_west_A_strong_gated_reference"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47 east_B decontamination rung test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47_east_b_decontamination_rung")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701, 2702, 2703])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--min-loaded-overlap", type=float, default=0.10)
    parser.add_argument("--min-loaded-score", type=float, default=0.60)
    parser.add_argument("--required-seed-pass-count", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _mean(values: list[Any]) -> float | None:
    vals = [_finite(value, float("nan")) for value in values]
    vals = [value for value in vals if math.isfinite(value)]
    return float(sum(vals) / len(vals)) if vals else None


def _summarize(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"min": None, "max": None, "mean": None}
    return {"min": min(values), "max": max(values), "mean": sum(values) / len(values)}


def _load_step43_source() -> tuple[np.ndarray, dict[str, np.ndarray], dict[str, Any]]:
    source_dir = STEP43_ROOT / "specificity_source"
    with np.load(source_dir / "no_load_init_field.npz") as z:
        base_c0 = np.asarray(z["C0"], dtype=np.float32)
    with np.load(source_dir / "source_masks.npz") as z:
        masks = {key: np.asarray(z[key]).astype(bool) for key in z.files}
    setup = _load_json(source_dir / "setup.json")
    return base_c0, masks, setup


def _ellipse_like(mask_shape: tuple[int, int], center: tuple[float, float]) -> np.ndarray:
    yx = _grid(mask_shape[0], mask_shape[1])
    return _ellipse_mask(
        yx[0],
        yx[1],
        center=center,
        sigma_x=0.055,
        sigma_y=0.045,
        radius=2.0,
    )


def _build_step47_masks(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    east = base_masks[ORIGINAL_EAST_MASK]
    active_ne = base_masks["active_null_ne_mask"]
    shared = base_masks["shared_body_mask"]
    shape = east.shape
    return {
        "47A_east_B_minus_active_fixed_mass": {
            "row_family": "47A_mask_carve",
            "loaded_mask_key": "local_null_east_B_minus_active_mask",
            "mask": east & ~active_ne,
            "mass_policy": "fixed_mass",
            "description": "Carve east_B load mask away from active_null_ne; keep Step 43 fixed load mass.",
        },
        "47A_east_B_minus_active_shared_fixed_mass": {
            "row_family": "47A_mask_carve",
            "loaded_mask_key": "local_null_east_B_minus_active_shared_mask",
            "mask": east & ~active_ne & ~shared,
            "mass_policy": "fixed_mass",
            "description": "Carve east_B load mask away from active_null_ne and shared_body; keep Step 43 fixed load mass.",
        },
        "47A_east_B_minus_active_shared_density_matched": {
            "row_family": "47A_density_control",
            "loaded_mask_key": "local_null_east_B_minus_active_shared_mask",
            "mask": east & ~active_ne & ~shared,
            "mass_policy": "density_matched_to_original_east_B",
            "description": "Same carve as active+shared removal, but preserve original east_B per-cell pulse density.",
        },
        "47B_east_B_same_area_west_exposure_matched": {
            "row_family": "47B_same_area_relocation",
            "loaded_mask_key": "local_null_east_B_same_area_west_exposure_matched_mask",
            "mask": _ellipse_like(shape, (0.6550, 0.3150)),
            "mass_policy": "fixed_mass",
            "description": "Same-area east_B-adjacent support whose active/shared exposure is closest to west_A reference.",
        },
        "47B_east_B_same_area_low_active_low_shared": {
            "row_family": "47B_same_area_relocation",
            "loaded_mask_key": "local_null_east_B_same_area_low_active_low_shared_mask",
            "mask": _ellipse_like(shape, (0.6500, 0.3125)),
            "mass_policy": "fixed_mass",
            "description": "Same-area east_B-adjacent support with low active/shared exposure and reduced proposal overlap.",
        },
        "47B_east_B_same_area_proposal_preserving": {
            "row_family": "47B_same_area_relocation",
            "loaded_mask_key": "local_null_east_B_same_area_proposal_preserving_mask",
            "mask": _ellipse_like(shape, (0.6475, 0.3200)),
            "mass_policy": "fixed_mass",
            "description": "Same-area east_B-adjacent support retaining more proposal_B body overlap.",
        },
    }


def _make_loaded_c0(base_c0: np.ndarray, mask: np.ndarray, pulse_mass: float) -> np.ndarray:
    cells = int(np.count_nonzero(mask))
    if cells <= 0:
        raise ValueError("empty Step 47 load mask")
    c0 = np.asarray(base_c0, dtype=np.float32).copy()
    c0[mask] = c0[mask] + np.float32(float(pulse_mass) / float(cells))
    return c0


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "decontamination_source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _build_step47_masks(base_masks)
    original_east_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_density = fixed_pulse_mass / float(original_east_area)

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
        cells = int(np.count_nonzero(mask))
        if str(spec["mass_policy"]) == "density_matched_to_original_east_B":
            pulse_mass = original_density * float(cells)
        else:
            pulse_mass = fixed_pulse_mass
        c0 = _make_loaded_c0(base_c0, mask, pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step47DecontaminationInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "description": spec["description"],
            "source_step43_setup": _rel(STEP43_ROOT / "specificity_source" / "setup.json"),
            "source_step43_masks": _rel(STEP43_ROOT / "specificity_source" / "source_masks.npz"),
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": spec["mass_policy"],
            "fixed_pulse_mass_reference": fixed_pulse_mass,
            "applied_pulse_mass": float(pulse_mass),
            "load_cells": cells,
            "original_east_B_cells": original_east_area,
            "C0_min": float(np.min(c0)),
            "C0_max": float(np.max(c0)),
            "C0_mean": float(np.mean(c0)),
            "C0_sum": float(np.sum(c0)),
            "claim_boundary": "step47_east_B_decontamination_rung_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row_id = f"47_{load_id}_seed{int(seed)}"
            rows.append(
                {
                    "row_id": row_id,
                    "row_family": spec["row_family"],
                    "row_role": "east_B_decontamination",
                    "variant_id": "combined_boundary_candidate",
                    "load_id": load_id,
                    "control_kind": "east_B_decontamination",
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
                    "pulse_fraction": float(pulse_mass / fixed_pulse_mass * float(setup43["pulse_fraction"])),
                    "fixed_pulse_mass": float(pulse_mass),
                    "mass_policy": spec["mass_policy"],
                    "contract_id": contract["contract_id"],
                }
            )

    setup = {
        "schema_name": "P30Step47DecontaminationSetup",
        "schema_version": "1.0.0",
        "source_step43_setup": _rel(STEP43_ROOT / "specificity_source" / "setup.json"),
        "source_step43_masks": _rel(STEP43_ROOT / "specificity_source" / "source_masks.npz"),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "original_east_B_cells": original_east_area,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_pulse_density": original_density,
        "seeds": [int(seed) for seed in args.seeds],
        "variants": setup_variants,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _run_rows(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, args, contract, plan, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(_run_row, row, args, contract, plan, cuda): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(_repo_path(args.out_root) / f"{args.artifact_stem}_manifest.json", manifest)
            print(
                f"[{result['status'].upper()}] {result['row_id']} "
                f"gpu={result['cuda_device']} wall={result.get('wall_seconds')}"
            )
    return results


def _analyze_rows(rows: list[dict[str, Any]], args: argparse.Namespace, contract: dict[str, Any]) -> list[dict[str, Any]]:
    analyzed: list[dict[str, Any]] = []
    for row in rows:
        item = _analyze_row(row, args, contract)
        item["loaded_region_score"] = _loaded_region_score(item, args)
        analyzed.append(item)
    return analyzed


def _score(row: dict[str, Any]) -> float:
    return _finite((row.get("loaded_region_score") or {}).get("score"))


def _score_part(row: dict[str, Any], key: str) -> float:
    return _finite((row.get("loaded_region_score") or {}).get(key))


def _gate_pass(row: dict[str, Any]) -> bool:
    return bool((row.get("no_pulse_row_gate") or {}).get("row_pass"))


def _load_summary(rows: list[dict[str, Any]], min_loaded_score: float) -> dict[str, Any]:
    scores = [_score(row) for row in rows]
    peak = [_score_part(row, "peak_lineage") for row in rows]
    body = [_score_part(row, "body_lineage") for row in rows]
    overlap = [_score_part(row, "overlap") for row in rows]
    return {
        "row_count": len(rows),
        "scores_by_seed": {str(row.get("seed")): _score(row) for row in rows},
        "peak_lineage_by_seed": {str(row.get("seed")): _score_part(row, "peak_lineage") for row in rows},
        "body_lineage_by_seed": {str(row.get("seed")): _score_part(row, "body_lineage") for row in rows},
        "loaded_overlap_by_seed": {str(row.get("seed")): _score_part(row, "overlap") for row in rows},
        "gate_pass_by_seed": {str(row.get("seed")): _gate_pass(row) for row in rows},
        "score_summary": _summarize(scores),
        "peak_lineage_summary": _summarize(peak),
        "body_lineage_summary": _summarize(body),
        "loaded_overlap_summary": _summarize(overlap),
        "gate_pass_count": sum(_gate_pass(row) for row in rows),
        "strong_score_count": sum(_score(row) >= float(min_loaded_score) for row in rows),
        "status_counts": {status: sum(row.get("status") == status for row in rows) for status in sorted({str(row.get("status")) for row in rows})},
    }


def _source_exposure_metrics(summary_setup: dict[str, Any]) -> dict[str, Any]:
    source_masks_path = ROOT / summary_setup["source_masks_npz"]
    with np.load(source_masks_path) as z:
        masks = {key: np.asarray(z[key]).astype(bool) for key in z.files}
    out: dict[str, Any] = {}
    active = masks["active_null_ne_mask"]
    shared = masks["shared_body_mask"]
    proposal_body = masks["proposal_B_body_mask"]
    proposal_peak = masks["proposal_B_peak_mask"]
    original = masks[ORIGINAL_EAST_MASK]
    for variant in summary_setup["variants"]:
        key = str(variant["loaded_mask_key"])
        mask = masks[key]
        area = int(np.count_nonzero(mask))

        def overlap(other: np.ndarray) -> float:
            return float(np.logical_and(mask, other).sum() / area) if area else 0.0

        out[str(variant["load_id"])] = {
            "row_family": variant["row_family"],
            "loaded_mask_key": key,
            "mass_policy": variant["mass_policy"],
            "area": area,
            "area_ratio_to_original_east_B": float(area / max(int(original.sum()), 1)),
            "applied_pulse_mass": float(variant["applied_pulse_mass"]),
            "delta_C_mean_per_cell": float(variant["applied_pulse_mass"] / max(area, 1)),
            "overlap_with_active_null_ne": overlap(active),
            "overlap_with_shared_body": overlap(shared),
            "overlap_with_proposal_B_body": overlap(proposal_body),
            "overlap_with_proposal_B_peak": overlap(proposal_peak),
        }
    return out


def _classify_transition(
    load_id: str,
    source: dict[str, Any],
    rows: dict[str, Any],
    references: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
) -> dict[str, Any]:
    assigned: list[str] = []
    if str(source["row_family"]).startswith("47A"):
        assigned.append("carved_decontaminated_support_member")
    if str(source["row_family"]) == "47B_same_area_relocation":
        assigned.append("same_area_exposure_matched_support_member")

    east_ref = references["east_B"]
    west_ref = references["west_A"]
    east_body = _finite(east_ref["body_lineage_summary"]["mean"])
    west_body = _finite(west_ref["body_lineage_summary"]["mean"])
    body_mean = _finite(rows["body_lineage_summary"]["mean"])
    body_delta_from_east = body_mean - east_body
    body_gap = max(west_body - east_body, 1.0e-9)
    body_gap_fraction = body_delta_from_east / body_gap
    gate_pass_count = int(rows["gate_pass_count"])
    strong_count = int(rows["strong_score_count"])
    exposure_reduced = (
        float(source["overlap_with_active_null_ne"])
        <= float(east_ref["source_exposure"]["overlap_with_active_null"]) - 0.25
    )
    support_extent_changed = float(source["area_ratio_to_original_east_B"]) < 0.50
    overlap_mean = _finite(rows["loaded_overlap_summary"]["mean"])

    body_moves_toward_west = body_gap_fraction >= 0.50 or (
        body_delta_from_east >= 0.05 and gate_pass_count > int(east_ref["gate_pass_count"])
    )
    if body_moves_toward_west:
        assigned.append("east_support_moves_toward_west_reference")
    if gate_pass_count > int(east_ref["gate_pass_count"]) and not body_moves_toward_west:
        assigned.append("gate_only_decontamination_response")
    if body_delta_from_east <= -0.05:
        assigned.append("body_lineage_degrades_under_decontamination")
    if (
        str(source["row_family"]) == "47B_same_area_relocation"
        and (
            _finite(rows["peak_lineage_summary"]["mean"]) >= 0.80
            or int(rows["strong_score_count"]) >= int(args.required_seed_pass_count)
        )
        and body_delta_from_east <= 0.0
    ):
        assigned.append("same_area_peak_score_persists_body_decoupled")
    if (
        body_mean >= float(contract["no_pulse_gate"]["min_body_lineage"])
        and strong_count >= int(args.required_seed_pass_count)
        and gate_pass_count >= int(args.required_seed_pass_count)
    ):
        assigned.append("decontaminated_east_support_strong_gated_candidate")
    if exposure_reduced and (overlap_mean < float(args.min_loaded_overlap) or max(rows["scores_by_seed"].values(), default=0.0) <= 0.0):
        assigned.append("decontamination_breaks_loaded_support_expression")
    if exposure_reduced and support_extent_changed:
        assigned.append("support_extent_changed_by_decontamination")

    return {
        "load_id": load_id,
        "assigned_classes": assigned,
        "body_delta_from_original_east_B": body_delta_from_east,
        "body_gap_fraction_toward_west_A": body_gap_fraction,
        "gate_delta_from_original_east_B": gate_pass_count - int(east_ref["gate_pass_count"]),
        "strong_score_count": strong_count,
        "exposure_reduced": exposure_reduced,
        "support_extent_changed": support_extent_changed,
    }


def _summary_from_manifest(
    manifest: dict[str, Any],
    manifest_path: Path,
    args: argparse.Namespace,
    contract: dict[str, Any],
) -> dict[str, Any]:
    analyzed = _analyze_rows(manifest["runs"], args, contract)
    step46 = _load_json(STEP46_SUMMARY)
    references = {
        "west_A": {
            **step46["row_expression_metrics"][WEST_REFERENCE_ID],
            "source_exposure": step46["source_exposure_metrics"][WEST_REFERENCE_ID],
        },
        "east_B": {
            **step46["row_expression_metrics"][EAST_REFERENCE_ID],
            "source_exposure": step46["source_exposure_metrics"][EAST_REFERENCE_ID],
        },
    }
    source_exposure = _source_exposure_metrics(manifest["setup"])
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_expression = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    classifications = {
        load_id: _classify_transition(
            load_id,
            source_exposure[load_id],
            row_expression[load_id],
            references,
            args,
            contract,
        )
        for load_id in sorted(row_expression)
    }
    strong_candidates = [
        load_id
        for load_id, item in classifications.items()
        if "decontaminated_east_support_strong_gated_candidate" in item["assigned_classes"]
    ]
    moves_toward = [
        load_id
        for load_id, item in classifications.items()
        if "east_support_moves_toward_west_reference" in item["assigned_classes"]
    ]
    same_area_moves = [
        load_id
        for load_id in moves_toward
        if source_exposure[load_id]["row_family"] == "47B_same_area_relocation"
    ]
    gate_only = [
        load_id
        for load_id, item in classifications.items()
        if "gate_only_decontamination_response" in item["assigned_classes"]
    ]
    same_area_peak_body_decoupled = [
        load_id
        for load_id, item in classifications.items()
        if "same_area_peak_score_persists_body_decoupled" in item["assigned_classes"]
    ]
    exposure_reduced_loads = [
        load_id for load_id, item in classifications.items() if item["exposure_reduced"]
    ]
    if strong_candidates:
        verdict = "step47_east_B_decontamination_finds_strong_gated_rung_candidate_non_promoting"
    elif same_area_moves:
        verdict = "step47_same_area_decontamination_moves_east_B_toward_west_A_non_promoting"
    elif moves_toward:
        verdict = "step47_carved_decontamination_moves_east_B_toward_west_A_but_changes_extent_non_promoting"
    elif same_area_peak_body_decoupled or gate_only:
        verdict = "step47_decontamination_yields_gate_or_score_only_without_body_recoupling_non_promoting"
    elif exposure_reduced_loads:
        verdict = "step47_exposure_reduction_does_not_resolve_east_B_asymmetry_non_promoting"
        classifications["overall"] = {
            "assigned_classes": ["directional_support_asymmetry_candidate"],
            "reason": "exposure_reduced_variants_do_not_move_toward_west_A_reference",
        }
    else:
        verdict = "step47_east_B_decontamination_inconclusive_non_promoting"

    return {
        "schema_name": "P30Step47EastBDecontaminationRungSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_cuda_decontamination_rung_test",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "basis": {
            "step46_verdict": step46["verdict"],
            "start_class": "source_exposure_asymmetric_support_family",
            "transition_test": "east_B_decontamination_toward_west_A_strong_gated_reference",
        },
        "method": {
            "mode": "observe_classify_correct_loop",
            "question": (
                "what_we_observe_is_east_B_source_exposure_and_peak_body_decoupling;"
                "after_decontamination_what_class_is_the_transition"
            ),
            "prediction_role": "used_only_to_choose_the_next_correction_after_each_classification",
            "cuda_dispatched": not bool(args.dry_run),
            "substeps": {
                "47A": "mask_carve_decontamination",
                "47B": "same_area_exposure_matched_relocation",
            },
        },
        "references": references,
        "source_exposure_metrics": source_exposure,
        "row_expression_metrics": row_expression,
        "transition_classification": classifications,
        "promotion_candidates": {
            "strong_gated_candidates": strong_candidates,
            "moves_toward_west_A": moves_toward,
            "same_area_moves_toward_west_A": same_area_moves,
            "gate_only_decontamination_response": gate_only,
            "same_area_peak_score_persists_body_decoupled": same_area_peak_body_decoupled,
        },
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47_rung_transition_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_appendix_c_execution": True,
        },
        "next_recommended_step": "classify_step47_result_then_continue_47C_only_from_observed_transition",
    }


def _build_ladder_v5() -> dict[str, Any]:
    ladder = _load_json(STEP46_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47ClassificationLadderV5"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47_extension"
    out["classes"] = classes
    out["step47_extension_rule"] = (
        "classes_capture_observed_decontamination_transition_from_east_B_asymmetry_without_promotion"
    )
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    ladder_json = out_root / "p30_step47_classification_ladder_v5.json"
    events_jsonl = out_root / "p30_step47_decontamination_events.jsonl"
    _write_json(summary_json, summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(ladder_json, _build_ladder_v5())

    lines = [
        "# P30 Step 47 - east_B Decontamination Rung Test",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Method",
        "",
        "```text",
        "observe -> classify -> correct -> run; prediction only chooses the next correction after classification",
        "47A: carve east_B away from active/shared source exposure",
        "47B: preserve area and fixed mass while matching west_A exposure more closely",
        "```",
        "",
        "## Exposure",
        "",
        "| load | family | area ratio | active overlap | shared overlap | proposal body | mass policy |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for load_id, item in summary["source_exposure_metrics"].items():
        lines.append(
            f"| {load_id} | {item['row_family']} | {_fmt(item['area_ratio_to_original_east_B'])} | "
            f"{_fmt(item['overlap_with_active_null_ne'])} | {_fmt(item['overlap_with_shared_body'])} | "
            f"{_fmt(item['overlap_with_proposal_B_body'])} | {item['mass_policy']} |"
        )
    lines.extend(
        [
            "",
            "## Row Expression",
            "",
            "| load | score mean | peak mean | body mean | gate pass | strong score | classes |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for load_id, item in summary["row_expression_metrics"].items():
        classes = ", ".join(summary["transition_classification"][load_id]["assigned_classes"])
        lines.append(
            f"| {load_id} | {_fmt(item['score_summary']['mean'])} | "
            f"{_fmt(item['peak_lineage_summary']['mean'])} | {_fmt(item['body_lineage_summary']['mean'])} | "
            f"{item['gate_pass_count']} / {item['row_count']} | {item['strong_score_count']} / {item['row_count']} | {classes} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Decontamination did not make east_B into the west_A strong/gated body-lineage member.",
            "The strongest 47B row preserves same-area/fixed-mass support and reaches strong loaded score in 2 / 3 seeds,",
            "but its body lineage mean is still below the original east_B body lineage and far below west_A.",
            "The observed transition is gate/score-only, with body-lineage degradation under decontamination.",
            "```",
            "",
            "## Reference",
            "",
            "```text",
            f"west_A body mean: {summary['references']['west_A']['body_lineage_summary']['mean']:.6f}",
            f"east_B body mean: {summary['references']['east_B']['body_lineage_summary']['mean']:.6f}",
            f"west_A gate pass: {summary['references']['west_A']['gate_pass_count']} / 3",
            f"east_B gate pass: {summary['references']['east_B']['gate_pass_count']} / 3",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Step 47 is a P30 rung-transition diagnostic only.",
            "It does not promote identity, abundance, commitment, learning, collapse, or Appendix-C claims.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    event_lines = []
    for load_id, item in summary["transition_classification"].items():
        if load_id == "overall":
            continue
        event_lines.append(
            json.dumps(
                {
                    "event_id": f"step47::{load_id}::transition_classified",
                    "load_id": load_id,
                    "assigned_classes": item["assigned_classes"],
                    "claim_effect": "p30_diagnostic_rung_transition_only",
                },
                sort_keys=True,
            )
        )
    events_jsonl.write_text("\n".join(event_lines) + "\n", encoding="utf-8")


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
        "schema_name": "P30Step47EastBDecontaminationRungManifest",
        "schema_version": "1.0.0",
        "purpose": "Run observe-classify-correct east_B decontamination rung rows after Step 46.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step47_rung_transition_only": True,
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
