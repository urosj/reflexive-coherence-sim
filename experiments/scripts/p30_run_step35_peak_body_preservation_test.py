#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_build_step28_e4_replay_evolution_audit import _load_c_final, _row_stage_field_dumps  # noqa: E402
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
    STEP27_MANIFEST,
    _analyze_row,
    _derive_carrier_masks,
    _fmt,
    _profile_mask,
    _reference_row,
)


OUT_ROOT = ROOT / "outputs/p30/step35-peak-body-preservation-test-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step35_peak_body_preservation_test_v1.json"
REPLICATION_PROFILES = [
    "authored_mask_load",
    "peak_only_load",
    "peak_body_union_load",
    "active_null_body_load",
]
REDESIGN_PROFILES = ["density_preserving_peak_body_load"]
PROFILE_SPECS = REPLICATION_PROFILES + REDESIGN_PROFILES


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 35 regime-scoped peak-body preservation test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--step25-summary", type=Path, default=STEP25_SUMMARY)
    parser.add_argument("--step27-manifest", type=Path, default=STEP27_MANIFEST)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--background", type=float, default=None)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--pulse-fraction", type=float, default=0.01)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701, 2702, 2703])
    parser.add_argument("--profiles", nargs="+", default=PROFILE_SPECS)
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


def _upsample_float(field: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    field = np.asarray(field, dtype=np.float64)
    if field.shape == shape:
        return field
    sy = shape[0] // field.shape[0]
    sx = shape[1] // field.shape[1]
    if sy <= 0 or sx <= 0 or shape[0] % field.shape[0] or shape[1] % field.shape[1]:
        raise ValueError(f"cannot nearest-upsample field {field.shape} to {shape}")
    return np.repeat(np.repeat(field, sy, axis=0), sx, axis=1)


def _write_density_profile(
    path: Path,
    *,
    reference_row: dict[str, Any],
    body_mask: np.ndarray,
) -> dict[str, Any]:
    dumps = _row_stage_field_dumps(reference_row)
    p0 = _load_c_final(dumps["P_at_S0"])
    p0_native = _upsample_float(p0, body_mask.shape)
    raw = np.where(body_mask, np.maximum(p0_native, 0.0), 0.0)
    total = float(np.sum(raw))
    if total <= 0.0 or not np.isfinite(total):
        raise ValueError("density-preserving profile has no positive carrier mass")
    weight = (raw / total).astype(np.float32)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, weight=weight)
    peak_weight = float("nan")
    body_weight = float(np.sum(weight[body_mask]))
    return {
        "external_pulse_profile_npz": _rel(path),
        "external_pulse_profile_key": "weight",
        "external_pulse_profile_sha256": _sha256(path),
        "density_source": "Step27_zero_pulse_P_at_S0_C_final_nearest_upsampled_to_native",
        "density_source_field_dump": _rel(dumps["P_at_S0"]),
        "density_weight_sum": float(np.sum(weight)),
        "density_nonzero_cells": int(np.sum(weight > 0.0)),
        "density_body_weight": body_weight,
        "density_peak_weight": peak_weight,
    }


def _profile_lane(profile: str) -> str:
    if profile in REPLICATION_PROFILES:
        return "35A_replication_intervention_object_ladder"
    if profile in REDESIGN_PROFILES:
        return "35B_profile_redesign_density_preserving"
    raise ValueError(f"unsupported Step-35 profile {profile!r}")


def _profile_plan(profile: str, target_mask: np.ndarray, carrier_masks: dict[str, Any]) -> dict[str, Any]:
    if profile == "density_preserving_peak_body_load":
        return {
            "perturb_mask": np.asarray(carrier_masks["body"], dtype=bool),
            "harness_pulse_profile": "external_weighted_load",
            "profile_control": "external_peak_body_density_preserving_load",
            "requires_external_profile": True,
        }
    return {
        "perturb_mask": _profile_mask(profile, target_mask, carrier_masks),
        "harness_pulse_profile": "uniform_region_load",
        "profile_control": "external_peak_body_mask_uniform_load",
        "requires_external_profile": False,
    }


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    out_root = _repo_path(args.out_root)
    background = _load_step25_background(args)
    landscape = _repo_path(args.landscape)
    step27_manifest = _load_json(_repo_path(args.step27_manifest))
    target_mask, primitive_meta = _region_mask(landscape_path=landscape, region_id=args.target_region, ny=512, nx=512)
    c0_template = _make_c0(target_mask, background, args.ratio)
    fixed_pulse_mass = float(np.sum(c0_template[target_mask])) * float(args.pulse_fraction)
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    for seed in args.seeds:
        reference = _reference_row(step27_manifest, seed)
        carrier_masks = _derive_carrier_masks(reference, landscape, args.target_region, list(args.active_null_regions))
        for profile in args.profiles:
            plan = _profile_plan(profile, target_mask, carrier_masks)
            perturb_mask = np.asarray(plan["perturb_mask"], dtype=bool)
            row_id = (
                f"35_seed{seed}_e4_bg{_safe_float_label(background)}_"
                f"pulse{_safe_float_label(float(args.pulse_fraction))}_{_safe_label(profile)}"
            )
            init_path = out_root / row_id / "init" / "init_field.npz"
            masks_path = out_root / row_id / "init" / "masks.npz"
            profile_npz: Path | None = None
            profile_meta: dict[str, Any] = {}
            if plan["requires_external_profile"]:
                profile_npz = out_root / row_id / "init" / "external_pulse_profile.npz"
                profile_meta = _write_density_profile(
                    profile_npz,
                    reference_row=reference,
                    body_mask=np.asarray(carrier_masks["body"], dtype=bool),
                )
            init_sha = _write_c0(init_path, c0_template)
            masks_sha = _write_masks(
                masks_path,
                pocket_mask=target_mask,
                perturb_mask=perturb_mask,
                support_mask=np.asarray(carrier_masks["body"], dtype=bool),
                support_near_mask=_dilate(np.asarray(carrier_masks["body"], dtype=bool), 2) & ~np.asarray(carrier_masks["body"], dtype=bool),
                peak_mask=np.asarray(carrier_masks["peak"], dtype=bool),
                body_mask=np.asarray(carrier_masks["body"], dtype=bool),
                active_null_body_mask=np.asarray(carrier_masks["active_null_body"], dtype=bool),
            )
            sidecar = {
                "schema_name": "P30Step35PeakBodyPreservationInitField",
                "schema_version": "1.0.0",
                "row_id": row_id,
                "seed": int(seed),
                "background": float(background),
                "ratio": float(args.ratio),
                "foreground_delta": float(background * args.ratio),
                "profile_under_test": profile,
                "profile_lane": _profile_lane(profile),
                "harness_pulse_profile": plan["harness_pulse_profile"],
                "profile_control": plan["profile_control"],
                "target_region": args.target_region,
                "primitive": primitive_meta,
                "carrier_reference": {
                    "reference_row_id": carrier_masks["reference_row_id"],
                    "reference_field_dump": carrier_masks["reference_field_dump"],
                    "active_null_region": carrier_masks["active_null_region"],
                    "mask_stats": carrier_masks["mask_stats"],
                },
                "external_pulse_profile": profile_meta or None,
                "fixed_pulse_mass": float(fixed_pulse_mass),
                "pulse_fraction_under_test": float(args.pulse_fraction),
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
                "audit_scope": "regime_scoped_peak_body_preservation_not_p29_aftereffect_evidence",
            }
            sidecar_path = init_path.with_suffix(".json")
            sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            sidecar["sidecar_path"] = _rel(sidecar_path)
            row = {
                "row_id": row_id,
                "seed": int(seed),
                "alias": ALIAS,
                "envelope": ENVELOPE,
                "envelope_regime": "adaptive_slow_design",
                "initial_state_role": "E4_design_substrate_peak_body_preservation_test",
                "target_region": args.target_region,
                "background": float(background),
                "ratio": float(args.ratio),
                "profile_under_test": profile,
                "profile_lane": _profile_lane(profile),
                "profile_control": plan["profile_control"],
                "harness_pulse_profile": plan["harness_pulse_profile"],
                "pulse_profile": plan["harness_pulse_profile"],
                "pulse_fraction": float(args.pulse_fraction),
                "pulse_fraction_under_test": float(args.pulse_fraction),
                "fixed_pulse_mass": float(fixed_pulse_mass),
                "perturb_mask_npz": _rel(masks_path),
                "perturb_mask_key": "perturb_mask",
                "external_pulse_profile_npz": _rel(profile_npz) if profile_npz is not None else None,
                "external_pulse_profile_key": "weight" if profile_npz is not None else None,
                "init_field": _rel(init_path),
                "init_sidecar": sidecar["sidecar_path"],
            }
            rows.append(row)
            sidecars[row_id] = sidecar
    return rows, sidecars


def _finite(value: Any, default: float = float("nan")) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _combined_score(row: dict[str, Any]) -> float:
    vals = [
        _finite(row.get("peak_lineage", {}).get("lineage_score")),
        _finite(row.get("body_lineage", {}).get("lineage_score")),
    ]
    vals = [value for value in vals if np.isfinite(value)]
    return float(np.mean(vals)) if vals else float("nan")


def _annotate_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if row.get("analysis_status") != "emitted":
        return {**row, "step35_pass": False, "step35_pass_reasons": ["analysis_not_emitted"]}
    audit = _audit_row(row, args.target_region)
    peak_score = _finite(row.get("peak_lineage", {}).get("lineage_score"))
    body_score = _finite(row.get("body_lineage", {}).get("lineage_score"))
    reasons = []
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
        "step35_audit": audit,
        "combined_peak_body_lineage_score": _combined_score(row),
        "step35_pass": not reasons,
        "step35_pass_reasons": reasons,
    }


def _mean_finite(values: list[float]) -> float:
    vals = np.asarray(values, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    return float(np.nanmean(vals)) if vals.size else float("nan")


def _profile_group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(rows),
        "pass_count": sum(1 for row in rows if row.get("step35_pass")),
        "coupled_count": sum(1 for row in rows if row.get("peak_body_coupled")),
        "peak_stable_count": sum(1 for row in rows if row.get("peak_lineage", {}).get("stable")),
        "body_stable_count": sum(1 for row in rows if row.get("body_lineage", {}).get("stable")),
        "endpoint_body_transition_counts": dict(Counter(row.get("step35_audit", {}).get("endpoint_body_transition_class") for row in rows)),
        "relation_class_counts": dict(Counter(str(row.get("relation_class")) for row in rows)),
        "mean_peak_lineage_score": _mean_finite([
            _finite(row.get("peak_lineage", {}).get("lineage_score")) for row in rows
        ]),
        "mean_body_lineage_score": _mean_finite([
            _finite(row.get("body_lineage", {}).get("lineage_score")) for row in rows
        ]),
        "mean_combined_peak_body_lineage_score": _mean_finite([
            _finite(row.get("combined_peak_body_lineage_score")) for row in rows
        ]),
        "seeds_passed": [int(row["seed"]) for row in rows if row.get("step35_pass")],
        "rows": [row["row_id"] for row in rows],
    }


def _active_margins(rows: list[dict[str, Any]], profile: str, active_margin: float) -> dict[str, Any]:
    selected = {int(row["seed"]): row for row in rows if row.get("profile_under_test") == profile}
    active = {int(row["seed"]): row for row in rows if row.get("profile_under_test") == "active_null_body_load"}
    margins = []
    for seed, row in selected.items():
        if seed not in active:
            continue
        margin = _finite(row.get("combined_peak_body_lineage_score")) - _finite(active[seed].get("combined_peak_body_lineage_score"))
        margins.append(
            {
                "seed": seed,
                "profile": profile,
                "active_null_profile": "active_null_body_load",
                "target_score": _finite(row.get("combined_peak_body_lineage_score")),
                "active_null_score": _finite(active[seed].get("combined_peak_body_lineage_score")),
                "target_minus_active_null": margin,
                "margin_pass": bool(np.isfinite(margin) and margin >= active_margin),
            }
        )
    return {
        "profile": profile,
        "margin_threshold": float(active_margin),
        "margin_count": len(margins),
        "margin_pass_count": sum(1 for item in margins if item["margin_pass"]),
        "mean_margin": _mean_finite([item["target_minus_active_null"] for item in margins]),
        "margins": margins,
    }


def _authored_margins(rows: list[dict[str, Any]], profile: str) -> dict[str, Any]:
    selected = {int(row["seed"]): row for row in rows if row.get("profile_under_test") == profile}
    authored = {int(row["seed"]): row for row in rows if row.get("profile_under_test") == "authored_mask_load"}
    margins = []
    for seed, row in selected.items():
        if seed not in authored:
            continue
        margins.append(
            {
                "seed": seed,
                "profile": profile,
                "authored_score": _finite(authored[seed].get("combined_peak_body_lineage_score")),
                "profile_score": _finite(row.get("combined_peak_body_lineage_score")),
                "profile_minus_authored": _finite(row.get("combined_peak_body_lineage_score"))
                - _finite(authored[seed].get("combined_peak_body_lineage_score")),
            }
        )
    return {
        "profile": profile,
        "margin_count": len(margins),
        "mean_margin": _mean_finite([item["profile_minus_authored"] for item in margins]),
        "matches_or_beats_authored_count": sum(
            1 for item in margins if np.isfinite(item["profile_minus_authored"]) and item["profile_minus_authored"] >= 0.0
        ),
        "margins": margins,
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    profiles = sorted({str(row.get("profile_under_test")) for row in rows})
    by_profile = {profile: _profile_group([row for row in rows if row.get("profile_under_test") == profile]) for profile in profiles}
    active_margins = {
        profile: _active_margins(rows, profile, float(args.active_margin))
        for profile in profiles
        if profile != "active_null_body_load"
    }
    authored_margins = {
        profile: _authored_margins(rows, profile)
        for profile in profiles
        if profile not in {"authored_mask_load", "active_null_body_load"}
    }
    required = int(np.ceil((2.0 / 3.0) * max(1, len(args.seeds))))
    density = by_profile.get("density_preserving_peak_body_load", {})
    density_active = active_margins.get("density_preserving_peak_body_load", {})
    candidate_profiles = [
        profile
        for profile, group in by_profile.items()
        if profile != "active_null_body_load"
        and int(group.get("pass_count", 0)) >= required
        and int(active_margins.get(profile, {}).get("margin_pass_count", 0)) >= required
    ]
    if "density_preserving_peak_body_load" in candidate_profiles:
        verdict = "density_preserving_peak_body_preservation_candidate_non_promoting"
    elif candidate_profiles:
        verdict = "peak_body_preservation_candidate_profile_found_non_promoting"
    else:
        verdict = "peak_body_preservation_not_recovered_under_step35_non_promoting"
    return {
        "schema_name": "P30Step35PeakBodyPreservationTest",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "declared_scope": {
            "paper": "P30",
            "method": "regime_scoped_structure_method",
            "regime": "E4 adaptive slow design substrate",
            "background": "bg0p45 selected baffle prior unless overridden",
            "property": "peak_body_carrier_preservation_under_bounded_perturbation",
            "success_required_seed_count": required,
        },
        "rows": rows,
        "by_profile": by_profile,
        "active_null_margins": active_margins,
        "authored_baseline_margins": authored_margins,
        "candidate_profiles": candidate_profiles,
        "density_preserving_gate": {
            "pass_count": int(density.get("pass_count", 0)),
            "active_margin_pass_count": int(density_active.get("margin_pass_count", 0)),
            "required_count": required,
        },
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "regime_scoped_structure_test_only": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "no_universal_parameter_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _write_manifest(out_root: Path, manifest: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step35_peak_body_preservation_test_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step35_peak_body_preservation_test_summary.json"
    summary_md = out_root / "p30_step35_peak_body_preservation_test_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 35 - Regime-Scoped Peak-Body Preservation Test",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Summary",
        "",
        "| profile | rows | pass | coupled | peak stable | body stable | peak score | body score | combined | transition counts |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {item['pass_count']} | {item['coupled_count']} | "
            f"{item['peak_stable_count']} | {item['body_stable_count']} | "
            f"{_fmt(item['mean_peak_lineage_score'])} | {_fmt(item['mean_body_lineage_score'])} | "
            f"{_fmt(item['mean_combined_peak_body_lineage_score'])} | "
            f"{json.dumps(item['endpoint_body_transition_counts'], sort_keys=True)} |"
        )
    lines.extend(["", "## Active-Null Margins", "", "| profile | margins | pass | mean target-active |", "|---|---:|---:|---:|"])
    for profile, item in summary["active_null_margins"].items():
        lines.append(
            f"| {profile} | {item['margin_count']} | {item['margin_pass_count']} | {_fmt(item['mean_margin'])} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 35 tests whether the P30 regime-scoped structure method can preserve a detected peak-body carrier.",
            "It is not P29 aftereffect evidence, does not emit G-rungs, and does not claim learning.",
            "authored_mask_load is a baseline/control, not an automatically inferior comparator.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step35_peak_body_preservation_test_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_annotate_row(_analyze_row(row, args), args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step35PeakBodyPreservationTestManifest",
        "schema_version": "1.0.0",
        "purpose": "Test regime-scoped peak-body carrier preservation across replication and density-preserving intervention lanes.",
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "profiles": list(args.profiles),
        "seeds": [int(seed) for seed in args.seeds],
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "regime_scoped_structure_test_only": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
        "runs": [],
    }
    _write_manifest(out_root, manifest)
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = [_run_row(row, sidecars[row["row_id"]], args, cuda) for row, cuda in assignments]
    else:
        iterator = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(_run_row, row, sidecars[row["row_id"]], args, cuda): row["row_id"]
                for row, cuda in assignments
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
                _write_manifest(out_root, manifest)
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    for result in iterator:
        results.append(result)
        print(f"[{result['status'].upper()}] {result['row_id']}")
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    _write_manifest(out_root, manifest)
    if not args.dry_run:
        analyzed = [_annotate_row(_analyze_row(row, args), args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args))
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
