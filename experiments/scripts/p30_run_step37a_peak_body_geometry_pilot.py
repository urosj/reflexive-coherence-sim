#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_build_step28_e4_replay_evolution_audit import _load_c_final, _row_stage_field_dumps  # noqa: E402
from p30_build_step32_peak_body_carrier_relation_probe import _analyze_row as _analyze_peak_body_row  # noqa: E402
from p30_build_step34_peak_body_relation_change_audit import _audit_row  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _load_json,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import _dilate, _write_masks  # noqa: E402
from p30_run_step26_e4_carrier_compatible_stimulus_check import (  # noqa: E402
    ALIAS,
    DEFAULT_LANDSCAPE,
    ENVELOPE,
    STEP25_SUMMARY,
    TARGET_REGION,
    _load_step25_background,
    _make_c0,
    _safe_float_label,
    _safe_label,
)
from p30_run_step1b_background_coherence import _region_mask  # noqa: E402
from p30_run_step33_peak_body_perturbation_probe import (  # noqa: E402
    ACTIVE_NULL_REGIONS,
    _derive_carrier_masks,
    _fmt,
    _profile_mask,
)
from p30_run_step35_peak_body_preservation_test import (  # noqa: E402
    _combined_score,
    _finite,
    _mean_finite,
    _upsample_float,
    _write_density_profile,
)


OUT_ROOT = ROOT / "outputs/p30/step37a-peak-body-geometry-pilot-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step37a_peak_body_geometry_pilot_v1.json"
STEP36_CONTRACT = ROOT / "experiments/configs/p30_step36_property_driven_geometry_search_contract_v1.json"

PILOT_GEOMETRIES = [
    "baseline_selected_baffle",
    "soft_shoulder_added",
    "body_footprint_matched_expansion",
]
ACTIVE_PROFILES = [
    "authored_mask_load",
    "density_preserving_peak_body_load",
    "active_null_body_load",
]
NO_PULSE_PROFILE = "baseline_no_pulse"


GEOMETRY_VARIANTS: dict[str, dict[str, Any]] = {
    "baseline_selected_baffle": {
        "role": "step35_comparability_anchor",
        "description": "Unchanged selected baffle geometry.",
        "baffle_radius": 0.037,
        "membrane_inner_radius": 0.037,
        "membrane_outer_radius": 0.055,
    },
    "soft_shoulder_added": {
        "role": "pilot_variant",
        "description": "Widen the baffle and boundary membrane as a first-pass soft-shoulder proxy.",
        "baffle_radius": 0.044,
        "membrane_inner_radius": 0.044,
        "membrane_outer_radius": 0.066,
    },
    "body_footprint_matched_expansion": {
        "role": "pilot_variant",
        "description": "Expand authored support toward the observed top-5% carrier body footprint.",
        "baffle_radius": 0.055,
        "membrane_inner_radius": 0.055,
        "membrane_outer_radius": 0.075,
    },
    "baffle_radius_minus_05pct": {
        "role": "topology_preserving_micro_edit",
        "description": "Reduce the selected baffle radius by 5% while preserving the same center.",
        "baffle_radius": 0.037 * 0.95,
        "membrane_inner_radius": 0.037 * 0.95,
        "membrane_outer_radius": 0.055 * 0.95,
    },
    "baffle_radius_plus_05pct": {
        "role": "topology_preserving_micro_edit",
        "description": "Increase the selected baffle radius by 5% while preserving the same center.",
        "baffle_radius": 0.037 * 1.05,
        "membrane_inner_radius": 0.037 * 1.05,
        "membrane_outer_radius": 0.055 * 1.05,
    },
    "baffle_radius_minus_10pct": {
        "role": "topology_preserving_micro_edit",
        "description": "Reduce the selected baffle radius by 10% while preserving the same center.",
        "baffle_radius": 0.037 * 0.90,
        "membrane_inner_radius": 0.037 * 0.90,
        "membrane_outer_radius": 0.055 * 0.90,
    },
    "baffle_radius_plus_10pct": {
        "role": "topology_preserving_micro_edit",
        "description": "Increase the selected baffle radius by 10% while preserving the same center.",
        "baffle_radius": 0.037 * 1.10,
        "membrane_inner_radius": 0.037 * 1.10,
        "membrane_outer_radius": 0.055 * 1.10,
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 37A peak-body preservation geometry pilot.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step37a_peak_body_geometry_pilot")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--summary-title", default="P30 Step 37A - Peak-Body Preservation Geometry Pilot")
    parser.add_argument("--summary-schema-name", default="P30Step37APeakBodyGeometryPilot")
    parser.add_argument("--manifest-schema-name", default="P30Step37APeakBodyGeometryPilotManifest")
    parser.add_argument("--row-prefix", default="37a")
    parser.add_argument("--step25-summary", type=Path, default=STEP25_SUMMARY)
    parser.add_argument("--step36-contract", type=Path, default=STEP36_CONTRACT)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--background", type=float, default=None)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--pulse-fraction", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--geometries", nargs="+", default=PILOT_GEOMETRIES)
    parser.add_argument("--profiles", nargs="+", default=ACTIVE_PROFILES)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--min-peak-lineage", type=float, default=0.55)
    parser.add_argument("--min-body-lineage", type=float, default=0.60)
    parser.add_argument("--active-margin", type=float, default=0.05)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _primitive_by_name(landscape: dict[str, Any], name: str) -> dict[str, Any]:
    for primitive in landscape.get("primitives", []):
        if primitive.get("name") == name:
            return primitive
    raise KeyError(f"primitive {name!r} not found")


def _write_variant_landscape(base: Path, out_root: Path, geometry_id: str) -> tuple[Path, dict[str, Any]]:
    if geometry_id not in GEOMETRY_VARIANTS:
        raise ValueError(f"unsupported Step-37A geometry {geometry_id!r}")
    payload = copy.deepcopy(_load_json(base))
    spec = GEOMETRY_VARIANTS[geometry_id]
    baffle = _primitive_by_name(payload, "east_organelle_pressure_baffle")
    membrane = _primitive_by_name(payload, "east_organelle_moderate_membrane")
    previous = {
        "baffle_radius": float(baffle["radius"]),
        "membrane_inner_radius": float(membrane["inner_radius"]),
        "membrane_outer_radius": float(membrane["outer_radius"]),
    }
    baffle["radius"] = float(spec["baffle_radius"])
    membrane["inner_radius"] = float(spec["membrane_inner_radius"])
    membrane["outer_radius"] = float(spec["membrane_outer_radius"])
    payload.setdefault("meta", {})
    payload["meta"]["p30_step37a_geometry_variant"] = {
        "geometry_id": geometry_id,
        "source_landscape": _rel(base),
        "role": spec["role"],
        "description": spec["description"],
        "previous_values": previous,
        "new_values": {
            "baffle_radius": float(baffle["radius"]),
            "membrane_inner_radius": float(membrane["inner_radius"]),
            "membrane_outer_radius": float(membrane["outer_radius"]),
        },
        "implementation_scope": (
            "First-pass source-footprint geometry proxy. This changes authored masks and initial support; "
            "it is not a full LoB/Morse landscape compiler."
        ),
    }
    path = out_root / "landscapes" / f"{geometry_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path, payload["meta"]["p30_step37a_geometry_variant"]


def _target_mask(landscape: Path, target_region: str) -> tuple[np.ndarray, dict[str, Any]]:
    return _region_mask(landscape_path=landscape, region_id=target_region, ny=512, nx=512)


def _row_id(*, row_prefix: str, geometry: str, seed: int, background: float, pulse_fraction: float, profile: str) -> str:
    return (
        f"{_safe_label(row_prefix)}_seed{seed}_e4_bg{_safe_float_label(background)}_"
        f"{_safe_label(geometry)}_{_safe_label(profile)}_pulse{_safe_float_label(pulse_fraction)}"
    )


def _profile_plan(profile: str, target_mask: np.ndarray, carrier_masks: dict[str, Any] | None) -> dict[str, Any]:
    if profile == NO_PULSE_PROFILE:
        return {
            "perturb_mask": target_mask,
            "harness_pulse_profile": "uniform_region_load",
            "profile_control": "zero_pulse_geometry_baseline",
            "requires_external_profile": False,
            "pulse_fraction_override": 0.0,
        }
    if profile == "density_preserving_peak_body_load":
        if carrier_masks is None:
            raise ValueError("density-preserving profile requires carrier masks")
        return {
            "perturb_mask": np.asarray(carrier_masks["body"], dtype=bool),
            "harness_pulse_profile": "external_weighted_load",
            "profile_control": "geometry_local_density_preserving_peak_body_load",
            "requires_external_profile": True,
        }
    if profile in {"authored_mask_load", "active_null_body_load"}:
        if profile == "authored_mask_load":
            perturb_mask = target_mask
        else:
            if carrier_masks is None:
                raise ValueError("active-null-body profile requires carrier masks")
            perturb_mask = _profile_mask(profile, target_mask, carrier_masks)
        return {
            "perturb_mask": perturb_mask,
            "harness_pulse_profile": "uniform_region_load",
            "profile_control": "geometry_local_uniform_mask_load",
            "requires_external_profile": False,
        }
    raise ValueError(f"unsupported Step-37A profile {profile!r}")


def _make_row(
    *,
    args: argparse.Namespace,
    out_root: Path,
    geometry_id: str,
    landscape: Path,
    geometry_variant: dict[str, Any],
    target_mask: np.ndarray,
    primitive_meta: dict[str, Any],
    c0_template: np.ndarray,
    carrier_masks: dict[str, Any] | None,
    profile: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    pulse_fraction = 0.0 if profile == NO_PULSE_PROFILE else float(args.pulse_fraction)
    fixed_pulse_mass = float(np.sum(c0_template[target_mask])) * pulse_fraction
    plan = _profile_plan(profile, target_mask, carrier_masks)
    perturb_mask = np.asarray(plan["perturb_mask"], dtype=bool)
    row_id = _row_id(
        row_prefix=str(args.row_prefix),
        geometry=geometry_id,
        seed=int(args.seed),
        background=float(args.background),
        pulse_fraction=pulse_fraction,
        profile=profile,
    )
    init_path = out_root / row_id / "init" / "init_field.npz"
    masks_path = out_root / row_id / "init" / "masks.npz"
    init_sha = _write_c0(init_path, c0_template)
    support_mask = np.asarray(carrier_masks["body"], dtype=bool) if carrier_masks else target_mask
    peak_mask = np.asarray(carrier_masks["peak"], dtype=bool) if carrier_masks else target_mask
    body_mask = np.asarray(carrier_masks["body"], dtype=bool) if carrier_masks else target_mask
    active_null_body = (
        np.asarray(carrier_masks["active_null_body"], dtype=bool)
        if carrier_masks
        else np.zeros_like(target_mask, dtype=bool)
    )
    masks_sha = _write_masks(
        masks_path,
        pocket_mask=target_mask,
        perturb_mask=perturb_mask,
        support_mask=support_mask,
        support_near_mask=_dilate(support_mask, 2) & ~support_mask,
        peak_mask=peak_mask,
        body_mask=body_mask,
        active_null_body_mask=active_null_body,
    )
    profile_npz: Path | None = None
    profile_meta: dict[str, Any] = {}
    if plan["requires_external_profile"]:
        profile_npz = out_root / row_id / "init" / "external_pulse_profile.npz"
        if carrier_masks is None or carrier_masks.get("reference_row") is None:
            raise ValueError("density-preserving row requires carrier reference row")
        profile_meta = _write_density_profile(
            profile_npz,
            reference_row=carrier_masks["reference_row"],
            body_mask=np.asarray(carrier_masks["body"], dtype=bool),
        )
        profile_meta["density_source"] = "Step37A_geometry_no_pulse_P_at_S0_C_final_nearest_upsampled_to_native"
    sidecar = {
        "schema_name": "P30Step37APeakBodyGeometryPilotInitField",
        "schema_version": "1.0.0",
        "row_id": row_id,
        "seed": int(args.seed),
        "geometry_id": geometry_id,
        "geometry_variant": geometry_variant,
        "variant_landscape": _rel(landscape),
        "variant_landscape_sha256": _sha256(landscape),
        "background": float(args.background),
        "ratio": float(args.ratio),
        "foreground_delta": float(args.background * args.ratio),
        "profile_under_test": profile,
        "harness_pulse_profile": plan["harness_pulse_profile"],
        "profile_control": plan["profile_control"],
        "target_region": args.target_region,
        "primitive": primitive_meta,
        "carrier_reference": None
        if carrier_masks is None
        else {
            "reference_row_id": carrier_masks["reference_row_id"],
            "reference_field_dump": carrier_masks["reference_field_dump"],
            "active_null_region": carrier_masks["active_null_region"],
            "mask_stats": carrier_masks["mask_stats"],
        },
        "external_pulse_profile": profile_meta or None,
        "fixed_pulse_mass": float(fixed_pulse_mass),
        "pulse_fraction_under_test": float(pulse_fraction),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "masks_npz": _rel(masks_path),
        "masks_sha256": masks_sha,
        "target_cells": int(target_mask.sum()),
        "perturb_cells": int(perturb_mask.sum()),
        "target_initial_mass": float(np.sum(c0_template[target_mask])),
        "C0_min": float(c0_template.min()),
        "C0_max": float(c0_template.max()),
        "C0_mean": float(c0_template.mean()),
        "C0_sum": float(c0_template.sum()),
        "audit_scope": "p30_property_driven_geometry_pilot_not_p29_aftereffect_evidence",
    }
    sidecar_path = init_path.with_suffix(".json")
    sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sidecar["sidecar_path"] = _rel(sidecar_path)
    row = {
        "row_id": row_id,
        "seed": int(args.seed),
        "alias": ALIAS,
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "geometry_id": geometry_id,
        "variant_landscape": _rel(landscape),
        "initial_state_role": "E4_design_substrate_peak_body_geometry_pilot",
        "target_region": args.target_region,
        "background": float(args.background),
        "ratio": float(args.ratio),
        "profile_under_test": profile,
        "profile_control": plan["profile_control"],
        "harness_pulse_profile": plan["harness_pulse_profile"],
        "pulse_profile": plan["harness_pulse_profile"],
        "pulse_fraction": float(pulse_fraction),
        "pulse_fraction_under_test": float(pulse_fraction),
        "fixed_pulse_mass": float(fixed_pulse_mass),
        "perturb_mask_npz": _rel(masks_path),
        "perturb_mask_key": "perturb_mask",
        "external_pulse_profile_npz": _rel(profile_npz) if profile_npz is not None else None,
        "external_pulse_profile_key": "weight" if profile_npz is not None else None,
        "init_field": _rel(init_path),
        "init_sidecar": sidecar["sidecar_path"],
    }
    return row, sidecar


def _prepare_geometry_inputs(args: argparse.Namespace) -> dict[str, Any]:
    out_root = _repo_path(args.out_root)
    base_landscape = _repo_path(args.landscape)
    args.background = _load_step25_background(args) if args.background is None else float(args.background)
    out: dict[str, Any] = {}
    for geometry_id in args.geometries:
        landscape_path, variant = _write_variant_landscape(base_landscape, out_root, geometry_id)
        target_mask, primitive_meta = _target_mask(landscape_path, args.target_region)
        c0_template = _make_c0(target_mask, float(args.background), float(args.ratio))
        out[geometry_id] = {
            "landscape": landscape_path,
            "variant": variant,
            "target_mask": target_mask,
            "primitive_meta": primitive_meta,
            "c0_template": c0_template,
        }
    return out


def _make_no_pulse_rows(args: argparse.Namespace, geometry_inputs: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    out_root = _repo_path(args.out_root)
    for geometry_id, item in geometry_inputs.items():
        row, sidecar = _make_row(
            args=args,
            out_root=out_root,
            geometry_id=geometry_id,
            landscape=item["landscape"],
            geometry_variant=item["variant"],
            target_mask=item["target_mask"],
            primitive_meta=item["primitive_meta"],
            c0_template=item["c0_template"],
            carrier_masks=None,
            profile=NO_PULSE_PROFILE,
        )
        rows.append(row)
        sidecars[row["row_id"]] = sidecar
    return rows, sidecars


def _make_perturbation_rows(
    args: argparse.Namespace,
    geometry_inputs: dict[str, Any],
    no_pulse_results: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    by_geometry = {row["geometry_id"]: row for row in no_pulse_results if row.get("status") == "pass"}
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    carrier_refs: dict[str, Any] = {}
    out_root = _repo_path(args.out_root)
    for geometry_id, item in geometry_inputs.items():
        if geometry_id not in by_geometry:
            raise RuntimeError(f"no-pulse row failed for {geometry_id}; cannot derive carrier masks")
        reference = by_geometry[geometry_id]
        carrier_masks = _derive_carrier_masks(
            reference,
            item["landscape"],
            args.target_region,
            list(args.active_null_regions),
        )
        carrier_masks["reference_row"] = reference
        carrier_refs[geometry_id] = {
            "reference_row_id": carrier_masks["reference_row_id"],
            "reference_field_dump": carrier_masks["reference_field_dump"],
            "active_null_region": carrier_masks["active_null_region"],
            "mask_stats": carrier_masks["mask_stats"],
        }
        for profile in args.profiles:
            row, sidecar = _make_row(
                args=args,
                out_root=out_root,
                geometry_id=geometry_id,
                landscape=item["landscape"],
                geometry_variant=item["variant"],
                target_mask=item["target_mask"],
                primitive_meta=item["primitive_meta"],
                c0_template=item["c0_template"],
                carrier_masks=carrier_masks,
                profile=profile,
            )
            rows.append(row)
            sidecars[row["row_id"]] = sidecar
    return rows, sidecars, carrier_refs


def _run_rows(
    *,
    rows: list[dict[str, Any]],
    sidecars: dict[str, dict[str, Any]],
    args: argparse.Namespace,
    manifest: dict[str, Any],
    existing_results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = [_run_row(row, sidecars[row["row_id"]], args, cuda) for row, cuda in assignments]
        for result in iterator:
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
    else:
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(_run_row, row, sidecars[row["row_id"]], args, cuda): row["row_id"]
                for row, cuda in assignments
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                manifest["runs"] = sorted(existing_results + results, key=lambda item: item["row_id"])
                _write_manifest(_repo_path(args.out_root), manifest, str(args.artifact_stem))
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if row.get("status") != "pass":
        return {**row, "analysis_status": "unavailable"}
    try:
        relation = _analyze_peak_body_row(
            row=row,
            landscape=_repo_path(row["variant_landscape"]),
            target_region=args.target_region,
            active_null_regions=list(args.active_null_regions),
            min_component_area=3,
        )
    except Exception as exc:  # pragma: no cover - preserved in manifest for field debugging
        return {**row, "analysis_status": "relation_analysis_failed", "analysis_error": repr(exc)}
    return {
        **row,
        "analysis_status": "emitted",
        "relation_class": relation["relation_class"],
        "peak_body_coupled": relation["peak_body_coupled"],
        "peak_lineage": relation["peak_lineage"],
        "body_lineage": relation["body_lineage"],
        "p0_relation": relation["p0_relation"],
        "p1_relation": relation["p1_relation"],
    }


def _annotate_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if row.get("analysis_status") != "emitted":
        return {**row, "step37a_pass": False, "step37a_pass_reasons": ["analysis_not_emitted"]}
    audit = _audit_row(row, args.target_region)
    peak_score = _finite(row.get("peak_lineage", {}).get("lineage_score"))
    body_score = _finite(row.get("body_lineage", {}).get("lineage_score"))
    reasons = []
    if row.get("profile_under_test") == NO_PULSE_PROFILE:
        reasons.append("baseline_no_pulse_not_a_preservation_candidate")
    if not bool(row.get("peak_body_coupled")):
        reasons.append("peak_body_not_coupled")
    if not bool(row.get("peak_lineage", {}).get("stable")):
        reasons.append("peak_lineage_not_stable")
    if not bool(row.get("body_lineage", {}).get("stable")):
        reasons.append("body_lineage_not_stable")
    if audit["endpoint_body_transition_class"] != "background_body_split_preserved":
        reasons.append("endpoint_body_transition_not_background_split_preserved")
    if peak_score < float(args.min_peak_lineage):
        reasons.append("peak_lineage_below_threshold")
    if body_score < float(args.min_body_lineage):
        reasons.append("body_lineage_below_threshold")
    return {
        **row,
        "step37a_audit": audit,
        "combined_peak_body_lineage_score": _combined_score(row),
        "step37a_pass": not reasons,
        "step37a_pass_reasons": reasons,
    }


def _group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(rows),
        "pass_count": sum(1 for row in rows if row.get("step37a_pass")),
        "coupled_count": sum(1 for row in rows if row.get("peak_body_coupled")),
        "peak_stable_count": sum(1 for row in rows if row.get("peak_lineage", {}).get("stable")),
        "body_stable_count": sum(1 for row in rows if row.get("body_lineage", {}).get("stable")),
        "endpoint_body_transition_counts": dict(Counter(row.get("step37a_audit", {}).get("endpoint_body_transition_class") for row in rows)),
        "relation_class_counts": dict(Counter(str(row.get("relation_class")) for row in rows)),
        "mean_peak_lineage_score": _mean_finite([_finite(row.get("peak_lineage", {}).get("lineage_score")) for row in rows]),
        "mean_body_lineage_score": _mean_finite([_finite(row.get("body_lineage", {}).get("lineage_score")) for row in rows]),
        "mean_combined_peak_body_lineage_score": _mean_finite([_finite(row.get("combined_peak_body_lineage_score")) for row in rows]),
        "rows": [row["row_id"] for row in rows],
    }


def _active_margins_by_geometry(rows: list[dict[str, Any]], active_margin: float) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for geometry in sorted({str(row.get("geometry_id")) for row in rows}):
        geometry_rows = [row for row in rows if row.get("geometry_id") == geometry]
        active = next((row for row in geometry_rows if row.get("profile_under_test") == "active_null_body_load"), None)
        if active is None:
            continue
        output[geometry] = {}
        for row in geometry_rows:
            profile = str(row.get("profile_under_test"))
            if profile in {NO_PULSE_PROFILE, "active_null_body_load"}:
                continue
            margin = _finite(row.get("combined_peak_body_lineage_score")) - _finite(active.get("combined_peak_body_lineage_score"))
            output[geometry][profile] = {
                "geometry_id": geometry,
                "profile": profile,
                "active_null_profile": "active_null_body_load",
                "target_score": _finite(row.get("combined_peak_body_lineage_score")),
                "active_null_score": _finite(active.get("combined_peak_body_lineage_score")),
                "target_minus_active_null": margin,
                "margin_threshold": float(active_margin),
                "margin_pass": bool(np.isfinite(margin) and margin >= active_margin),
            }
    return output


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    by_geometry: dict[str, Any] = {}
    for geometry in sorted({str(row.get("geometry_id")) for row in rows}):
        geometry_rows = [row for row in rows if row.get("geometry_id") == geometry]
        by_geometry[geometry] = {
            "row_count": len(geometry_rows),
            "by_profile": {
                profile: _group([row for row in geometry_rows if row.get("profile_under_test") == profile])
                for profile in sorted({str(row.get("profile_under_test")) for row in geometry_rows})
            },
        }
    active_margins = _active_margins_by_geometry(rows, float(args.active_margin))
    candidates = []
    for geometry, profiles in active_margins.items():
        for profile, margin in profiles.items():
            row = next(
                item
                for item in rows
                if item.get("geometry_id") == geometry and item.get("profile_under_test") == profile
            )
            if bool(row.get("step37a_pass")) and bool(margin.get("margin_pass")):
                candidates.append(
                    {
                        "geometry_id": geometry,
                        "profile": profile,
                        "combined_peak_body_lineage_score": _finite(row.get("combined_peak_body_lineage_score")),
                        "active_null_margin": margin["target_minus_active_null"],
                        "is_nonbaseline_geometry": geometry != "baseline_selected_baffle",
                    }
                )
    nonbaseline = [item for item in candidates if item["is_nonbaseline_geometry"]]
    if nonbaseline:
        verdict = "geometry_pilot_nonbaseline_candidate_found_non_promoting"
    elif candidates:
        verdict = "geometry_pilot_baseline_only_candidate_non_promoting"
    else:
        verdict = "geometry_pilot_no_candidate_non_promoting"
    return {
        "schema_name": str(args.summary_schema_name),
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "step36_contract": _rel(_repo_path(args.step36_contract)),
        "declared_scope": {
            "paper": "P30",
            "method": "property_driven_geometry_search",
            "regime": "E4 adaptive slow design substrate",
            "background": float(args.background),
            "foreground_background_ratio": float(args.ratio),
            "seed": int(args.seed),
            "property": "peak_body_carrier_preservation_under_bounded_perturbation",
            "baseline_no_pulse_rows": True,
        },
        "rows": rows,
        "by_geometry": by_geometry,
        "active_null_margins": active_margins,
        "candidate_geometry_profiles": candidates,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_seed_screen": True,
            "geometry_pilot_only": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "no_universal_geometry_rule": True,
            "C_initialized_replay_only": True,
        },
        "next_gate": {
            "local_null_audit_required_before_37B_if_nonbaseline_candidate": bool(nonbaseline),
            "step37B_multi_seed_allowed_only_after_local_null_audit": bool(nonbaseline),
        },
    }


def _write_manifest(out_root: Path, manifest: dict[str, Any], artifact_stem: str = "p30_step37a_peak_body_geometry_pilot") -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / f"{artifact_stem}_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary_config = _repo_path(args.summary_config)
    summary_config.parent.mkdir(parents=True, exist_ok=True)
    summary_config.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        f"# {args.summary_title}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Geometry Summary",
        "",
        "| geometry | profile | rows | pass | peak score | body score | combined | transition counts |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for geometry, item in summary["by_geometry"].items():
        for profile, group in item["by_profile"].items():
            lines.append(
                f"| {geometry} | {profile} | {group['row_count']} | {group['pass_count']} | "
                f"{_fmt(group['mean_peak_lineage_score'])} | {_fmt(group['mean_body_lineage_score'])} | "
                f"{_fmt(group['mean_combined_peak_body_lineage_score'])} | "
                f"{json.dumps(group['endpoint_body_transition_counts'], sort_keys=True)} |"
            )
    lines.extend(["", "## Active-Null Margins", "", "| geometry | profile | pass | target-active |", "|---|---|---:|---:|"])
    for geometry, profiles in summary["active_null_margins"].items():
        for profile, item in profiles.items():
            lines.append(
                f"| {geometry} | {profile} | {int(bool(item['margin_pass']))} | {_fmt(item['target_minus_active_null'])} |"
            )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            f"{args.summary_title} is a single-seed geometry screen under the Step-36 contract.",
            "baseline_no_pulse rows separate geometry-driven depletion from pulse-driven disruption.",
            "Non-baseline candidates require local-null audit before any Step 37B multi-seed stability audit.",
            "No P29 G-rung evidence and no candidate learning claim are emitted.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.analyze_only:
        args.background = _load_step25_background(args) if args.background is None else float(args.background)
        manifest = _load_json(manifest_path)
        analyzed = [_annotate_row(_analyze_row(row, args), args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args), args)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    if len(args.cuda_devices) == 0:
        raise ValueError("--cuda-devices must not be empty")
    contract = _load_json(_repo_path(args.step36_contract))
    geometry_inputs = _prepare_geometry_inputs(args)
    no_pulse_rows, no_pulse_sidecars = _make_no_pulse_rows(args, geometry_inputs)
    manifest: dict[str, Any] = {
        "schema_name": str(args.manifest_schema_name),
        "schema_version": "1.0.0",
        "purpose": "Run a single-seed property-driven geometry screen for peak-body preservation.",
        "step36_contract": _rel(_repo_path(args.step36_contract)),
        "step36_contract_id": contract.get("contract_id"),
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "geometries": list(args.geometries),
        "profiles": [NO_PULSE_PROFILE, *list(args.profiles)],
        "seed": int(args.seed),
        "phase_status": "no_pulse_pending",
        "carrier_references": {},
        "runs": [],
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_seed_screen": True,
            "geometry_pilot_only": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }
    _write_manifest(out_root, manifest, str(args.artifact_stem))
    no_pulse_results = _run_rows(
        rows=no_pulse_rows,
        sidecars=no_pulse_sidecars,
        args=args,
        manifest=manifest,
        existing_results=[],
    )
    manifest["runs"] = sorted(no_pulse_results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "no_pulse_complete"
    _write_manifest(out_root, manifest, str(args.artifact_stem))
    if args.dry_run:
        return 0
    perturb_rows, perturb_sidecars, carrier_refs = _make_perturbation_rows(args, geometry_inputs, no_pulse_results)
    manifest["phase_status"] = "perturbation_pending"
    manifest["carrier_references"] = carrier_refs
    _write_manifest(out_root, manifest, str(args.artifact_stem))
    perturb_results = _run_rows(
        rows=perturb_rows,
        sidecars=perturb_sidecars,
        args=args,
        manifest=manifest,
        existing_results=no_pulse_results,
    )
    results = no_pulse_results + perturb_results
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "complete"
    _write_manifest(out_root, manifest, str(args.artifact_stem))
    analyzed = [_annotate_row(_analyze_row(row, args), args) for row in manifest["runs"]]
    _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args), args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
