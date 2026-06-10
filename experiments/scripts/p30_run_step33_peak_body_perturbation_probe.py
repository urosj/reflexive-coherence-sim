#!/usr/bin/env python3
from __future__ import annotations

import argparse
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
from p30_build_step31_coherence_carrier_census import _components, _region_masks, _top_mask  # noqa: E402
from p30_build_step32_peak_body_carrier_relation_probe import _analyze_row as _analyze_peak_body_row  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _load_json,
    _rel,
    _repo_path,
    _run_row,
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


OUT_ROOT = ROOT / "outputs/p30/step33-peak-body-perturbation-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step33_peak_body_perturbation_probe_v1.json"
STEP27_MANIFEST = ROOT / "outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_manifest.json"
ACTIVE_NULL_REGIONS = ["west_organelle_pressure_baffle", "south_organelle_pressure_baffle"]
PROFILE_SPECS = [
    "authored_mask_load",
    "peak_only_load",
    "body_only_load",
    "peak_body_union_load",
    "active_null_body_load",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 33 peak-body perturbation probe.",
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
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701])
    parser.add_argument("--profiles", nargs="+", default=PROFILE_SPECS)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _reference_row(step27_manifest: dict[str, Any], seed: int) -> dict[str, Any]:
    rows = [
        row
        for row in step27_manifest.get("runs", [])
        if row.get("status") == "pass"
        and int(row.get("seed")) == int(seed)
        and float(row.get("pulse_fraction_under_test", row.get("pulse_fraction", 0.0))) == 0.0
        and row.get("profile_under_test") == "curvature_strength_weighted_load"
    ]
    if not rows:
        raise ValueError(f"no Step-27 zero-pulse curvature reference row for seed {seed}")
    return rows[0]


def _largest_component(components: list[np.ndarray], arr: np.ndarray) -> int:
    if not components:
        raise ValueError("no components available")
    return max(range(len(components)), key=lambda idx: float(np.nansum(arr[components[idx]])))


def _body_for_peak(peak: np.ndarray, bodies: list[np.ndarray]) -> np.ndarray:
    if not bodies:
        raise ValueError("no body components available")
    idx = max(range(len(bodies)), key=lambda item: int(np.sum(peak & bodies[item])))
    return bodies[idx]


def _region_top_mask(arr: np.ndarray, region: np.ndarray, fraction: float = 0.10) -> np.ndarray:
    vals = np.asarray(arr[region], dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    out = np.zeros_like(region, dtype=bool)
    if vals.size == 0:
        return out
    count = max(1, int(round(vals.size * fraction)))
    threshold = float(np.partition(vals, vals.size - count)[-count])
    out[region & np.isfinite(arr) & (arr >= threshold)] = True
    return out


def _upsample_bool(mask: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    mask = np.asarray(mask, dtype=bool)
    if mask.shape == shape:
        return mask
    sy = shape[0] // mask.shape[0]
    sx = shape[1] // mask.shape[1]
    if sy <= 0 or sx <= 0 or shape[0] % mask.shape[0] or shape[1] % mask.shape[1]:
        raise ValueError(f"cannot nearest-upsample mask {mask.shape} to {shape}")
    return np.repeat(np.repeat(mask, sy, axis=0), sx, axis=1)


def _derive_carrier_masks(
    reference_row: dict[str, Any],
    landscape: Path,
    target_region: str,
    active_null_regions: list[str],
) -> dict[str, Any]:
    dumps = _row_stage_field_dumps(reference_row)
    p0 = _load_c_final(dumps["P_at_S0"])
    target_native, primitive_meta = _region_mask(landscape_path=landscape, region_id=target_region, ny=512, nx=512)
    masks = _region_masks(landscape, p0.shape, target_region, active_null_regions)
    peak_components = _components(_top_mask(p0, 0.01), min_area=3)
    body_components = _components(_top_mask(p0, 0.05), min_area=3)
    peak = peak_components[_largest_component(peak_components, p0)]
    body = _body_for_peak(peak, body_components)
    body_only = body & ~peak
    active_candidates = []
    for region_id in active_null_regions:
        region_mask = masks[region_id]
        candidate = _region_top_mask(p0, region_mask, 0.10)
        active_candidates.append((region_id, candidate, float(np.nansum(p0[candidate]))))
    active_region, active_body, _mass = max(active_candidates, key=lambda item: item[2])
    if not np.any(body_only):
        raise ValueError("body_only mask is empty")
    native_shape = target_native.shape
    peak_native = _upsample_bool(peak, native_shape)
    body_native = _upsample_bool(body, native_shape)
    body_only_native = body_native & ~peak_native
    active_body_native = _upsample_bool(active_body, native_shape)
    return {
        "p0_shape": list(p0.shape),
        "native_shape": list(native_shape),
        "reference_row_id": reference_row["row_id"],
        "reference_field_dump": _rel(dumps["P_at_S0"]),
        "primitive_meta": primitive_meta,
        "target_native": target_native,
        "peak": peak_native,
        "body": body_native,
        "body_only": body_only_native,
        "active_null_body": active_body_native,
        "active_null_region": active_region,
        "mask_stats": {
            "peak_cells_downsampled": int(np.sum(peak)),
            "body_cells_downsampled": int(np.sum(body)),
            "body_only_cells_downsampled": int(np.sum(body_only)),
            "active_null_body_cells_downsampled": int(np.sum(active_body)),
            "peak_cells": int(np.sum(peak_native)),
            "body_cells": int(np.sum(body_native)),
            "body_only_cells": int(np.sum(body_only_native)),
            "active_null_body_cells": int(np.sum(active_body_native)),
            "peak_mass": float(np.nansum(p0[peak])),
            "body_mass": float(np.nansum(p0[body])),
            "body_only_mass": float(np.nansum(p0[body_only])),
            "active_null_body_mass": float(np.nansum(p0[active_body])),
        },
    }


def _profile_mask(profile: str, target_mask: np.ndarray, carrier_masks: dict[str, Any]) -> np.ndarray:
    if profile == "authored_mask_load":
        return target_mask
    if profile == "peak_only_load":
        return np.asarray(carrier_masks["peak"], dtype=bool)
    if profile == "body_only_load":
        return np.asarray(carrier_masks["body_only"], dtype=bool)
    if profile == "peak_body_union_load":
        return np.asarray(carrier_masks["body"], dtype=bool)
    if profile == "active_null_body_load":
        return np.asarray(carrier_masks["active_null_body"], dtype=bool)
    raise ValueError(f"unsupported Step-33 profile {profile!r}")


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
        carrier_masks = _derive_carrier_masks(_reference_row(step27_manifest, seed), landscape, args.target_region, list(args.active_null_regions))
        for profile in args.profiles:
            perturb_mask = _profile_mask(profile, target_mask, carrier_masks)
            row_id = (
                f"33_seed{seed}_e4_bg{_safe_float_label(background)}_"
                f"pulse{_safe_float_label(float(args.pulse_fraction))}_{_safe_label(profile)}"
            )
            init_path = out_root / row_id / "init" / "init_field.npz"
            masks_path = out_root / row_id / "init" / "masks.npz"
            init_sha = _write_c0(init_path, c0_template)
            masks_sha = _write_masks(
                masks_path,
                pocket_mask=target_mask,
                perturb_mask=perturb_mask,
                support_mask=np.asarray(carrier_masks["body"], dtype=bool),
                support_near_mask=_dilate(np.asarray(carrier_masks["body"], dtype=bool), 2) & ~np.asarray(carrier_masks["body"], dtype=bool),
                peak_mask=np.asarray(carrier_masks["peak"], dtype=bool),
                body_mask=np.asarray(carrier_masks["body"], dtype=bool),
                body_only_mask=np.asarray(carrier_masks["body_only"], dtype=bool),
                active_null_body_mask=np.asarray(carrier_masks["active_null_body"], dtype=bool),
            )
            sidecar = {
                "schema_name": "P30Step33PeakBodyPerturbationInitField",
                "schema_version": "1.0.0",
                "row_id": row_id,
                "seed": int(seed),
                "background": float(background),
                "ratio": float(args.ratio),
                "foreground_delta": float(background * args.ratio),
                "profile_under_test": profile,
                "harness_pulse_profile": "uniform_region_load",
                "profile_control": "external_peak_body_mask_uniform_load",
                "target_region": args.target_region,
                "primitive": primitive_meta,
                "carrier_reference": {
                    "reference_row_id": carrier_masks["reference_row_id"],
                    "reference_field_dump": carrier_masks["reference_field_dump"],
                    "active_null_region": carrier_masks["active_null_region"],
                    "mask_stats": carrier_masks["mask_stats"],
                },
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
                "audit_scope": "peak_body_relation_perturbation_probe_not_p29_aftereffect_evidence",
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
                "initial_state_role": "E4_design_substrate_peak_body_probe",
                "target_region": args.target_region,
                "background": float(background),
                "ratio": float(args.ratio),
                "profile_under_test": profile,
                "profile_control": "external_peak_body_mask_uniform_load",
                "harness_pulse_profile": "uniform_region_load",
                "pulse_profile": "uniform_region_load",
                "pulse_fraction": float(args.pulse_fraction),
                "pulse_fraction_under_test": float(args.pulse_fraction),
                "fixed_pulse_mass": float(fixed_pulse_mass),
                "perturb_mask_npz": _rel(masks_path),
                "perturb_mask_key": "perturb_mask",
                "init_field": _rel(init_path),
                "init_sidecar": sidecar["sidecar_path"],
            }
            rows.append(row)
            sidecars[row_id] = sidecar
    return rows, sidecars


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if row.get("status") != "pass":
        return {**row, "analysis_status": "unavailable"}
    try:
        relation = _analyze_peak_body_row(
            row=row,
            landscape=_repo_path(args.landscape),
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


def _mean_finite(values: list[float]) -> float:
    vals = np.asarray(values, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    return float(np.nanmean(vals)) if vals.size else float("nan")


def _group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(rows),
        "coupled_count": sum(1 for row in rows if row.get("peak_body_coupled")),
        "persistent_split_count": sum(1 for row in rows if row.get("relation_class") == "persistent_target_peak_on_background_body"),
        "peak_stable_count": sum(1 for row in rows if row.get("peak_lineage", {}).get("stable")),
        "body_stable_count": sum(1 for row in rows if row.get("body_lineage", {}).get("stable")),
        "mean_peak_lineage_score": _mean_finite([
            float(row["peak_lineage"]["lineage_score"]) for row in rows if row.get("peak_lineage", {}).get("available")
        ]),
        "mean_body_lineage_score": _mean_finite([
            float(row["body_lineage"]["lineage_score"]) for row in rows if row.get("body_lineage", {}).get("available")
        ]),
        "relation_class_counts": dict(__import__("collections").Counter(str(row.get("relation_class")) for row in rows)),
        "rows": [row["row_id"] for row in rows],
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    by_profile = {
        profile: _group([row for row in rows if row.get("profile_under_test") == profile])
        for profile in sorted({str(row.get("profile_under_test")) for row in rows})
    }
    best_profile = max(
        by_profile,
        key=lambda profile: (
            float(by_profile[profile]["mean_body_lineage_score"]),
            float(by_profile[profile]["mean_peak_lineage_score"]),
            int(by_profile[profile]["coupled_count"]),
        ),
    ) if by_profile else None
    peak_body = by_profile.get("peak_body_union_load", {})
    authored = by_profile.get("authored_mask_load", {})
    active = by_profile.get("active_null_body_load", {})
    if (
        peak_body
        and authored
        and active
        and float(peak_body.get("mean_body_lineage_score", -1.0)) > float(authored.get("mean_body_lineage_score", 0.0))
        and float(peak_body.get("mean_body_lineage_score", -1.0)) > float(active.get("mean_body_lineage_score", 0.0))
    ):
        verdict = "peak_body_intervention_outperforms_controls_non_promoting"
    elif best_profile == "active_null_body_load":
        verdict = "active_null_body_intervention_strongest_non_promoting"
    else:
        verdict = "peak_body_perturbation_probe_mixed_non_promoting"
    return {
        "schema_name": "P30Step33PeakBodyPerturbationProbe",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "rows": rows,
        "by_profile": by_profile,
        "best_profile_by_body_then_peak_score": best_profile,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "peak_body_intervention_probe_only": True,
            "single_seed_probe": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write_manifest(out_root: Path, manifest: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step33_peak_body_perturbation_probe_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step33_peak_body_perturbation_probe_summary.json"
    summary_md = out_root / "p30_step33_peak_body_perturbation_probe_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 33 - Peak-Body Perturbation Probe",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Summary",
        "",
        "| profile | rows | coupled | persistent split | peak stable | body stable | peak score | body score |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {item['coupled_count']} | "
            f"{item['persistent_split_count']} | {item['peak_stable_count']} | {item['body_stable_count']} | "
            f"{_fmt(item['mean_peak_lineage_score'])} | {_fmt(item['mean_body_lineage_score'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Step 33 perturbs the peak-body carrier relation identified in Step 32.",
            "It remains a single-seed P30 intervention probe, not P29 aftereffect evidence.",
            "The relevant comparison is whether peak/body perturbation preserves carrier relation better than authored-mask and active-null-body controls.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "No P29 G-rung evidence.",
            "No candidate geometric learning claim.",
            "No landscape-readiness claim.",
            "No same-authored-mask persistence claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step33_peak_body_perturbation_probe_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step33PeakBodyPerturbationProbeManifest",
        "schema_version": "1.0.0",
        "purpose": "Perturb peak/body carrier relation identified by P30 Step 32.",
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "runs": [],
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "peak_body_intervention_probe_only": True,
            "single_seed_probe": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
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
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
