#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_build_step28_e4_replay_evolution_audit import _row_stage_field_dumps  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _load_json,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import _shift_no_overlap, _write_masks  # noqa: E402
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
from p30_run_step33_peak_body_perturbation_probe import ACTIVE_NULL_REGIONS, _derive_carrier_masks  # noqa: E402
from p30_run_step35_peak_body_preservation_test import _write_density_profile  # noqa: E402
from p30_run_step37a_peak_body_geometry_pilot import (  # noqa: E402
    STEP36_CONTRACT,
    _analyze_row,
    _annotate_row,
    _fmt,
    _target_mask,
    _write_variant_landscape,
)


OUT_ROOT = ROOT / "outputs/p30/step38a-carrier-directed-flow-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step38a_carrier_directed_flow_probe_v1.json"

PROFILE_SUPPORTS = [
    ("uniform_region_load", "target_authored_mask"),
    ("uniform_region_load", "east_shifted_local_null"),
    ("uniform_region_load", "active_null_body"),
    ("density_preserving_load", "target_peak_body"),
    ("density_preserving_load", "east_shifted_local_null"),
    ("density_preserving_load", "active_null_body"),
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 38A carrier-directed flow probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step38a_carrier_directed_flow_probe")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--step25-summary", type=Path, default=STEP25_SUMMARY)
    parser.add_argument("--step36-contract", type=Path, default=STEP36_CONTRACT)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--geometry", default="baseline_selected_baffle")
    parser.add_argument("--background", type=float, default=None)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--pulse-fraction", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--flow-alignment-threshold", type=float, default=0.70)
    parser.add_argument("--binding-delta-threshold", type=float, default=0.0)
    parser.add_argument("--min-paths-supported", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _row_id(*, args: argparse.Namespace, profile: str, support: str, pulse_fraction: float) -> str:
    return (
        f"38a_seed{args.seed}_e4_bg{_safe_float_label(float(args.background))}_"
        f"{_safe_label(args.geometry)}_{_safe_label(profile)}_{_safe_label(support)}_"
        f"pulse{_safe_float_label(pulse_fraction)}"
    )


def _load_field_dump_from_harness(row: dict[str, Any], stage: str) -> Path | None:
    manifest_ref = row.get("harness_manifest")
    if not manifest_ref:
        return None
    payload = _load_json(ROOT / str(manifest_ref))
    for run in payload.get("runs", []):
        runs = run.get("runs", {})
        if stage in runs and runs[stage].get("field_dump"):
            return ROOT / str(runs[stage]["field_dump"])
    return None


def _native_to_dump_mask(mask: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    if mask.shape == shape:
        return mask.astype(bool)
    fy = mask.shape[0] // shape[0]
    fx = mask.shape[1] // shape[1]
    if fy < 1 or fx < 1 or mask.shape[0] % shape[0] or mask.shape[1] % shape[1]:
        raise ValueError(f"cannot downsample mask {mask.shape} to {shape}")
    return mask.reshape(shape[0], fy, shape[1], fx).mean(axis=(1, 3)) > 0.0


def _declared_paths(shape: tuple[int, int]) -> dict[str, dict[str, Any]]:
    nx, ny = shape
    x = (np.arange(nx)[:, None] + 0.5) / float(nx)
    y = (np.arange(ny)[None, :] + 0.5) / float(ny)
    cx, cy = 0.62, 0.42
    dx = x - cx
    dy = y - cy
    r = np.sqrt(dx * dx + dy * dy)
    ux_out = dx / (r + 1e-12)
    uy_out = dy / (r + 1e-12)
    return {
        "peak_to_saddle_ring_descent": {
            "mask": (r >= 0.018) & (r <= 0.037),
            "ux": ux_out,
            "uy": uy_out,
            "declared_direction": "outward_from_internal_peak_to_baffle_saddle_ring",
        },
        "saddle_to_background_relaxation": {
            "mask": (r >= 0.037) & (r <= 0.075),
            "ux": ux_out,
            "uy": uy_out,
            "declared_direction": "outward_from_saddle_ring_to_background_body",
        },
        "body_to_peak_reflux": {
            "mask": r <= 0.037,
            "ux": -ux_out,
            "uy": -uy_out,
            "declared_direction": "inward_from_body_to_internal_peak",
        },
    }


def _common_indices(step_a: np.ndarray, step_b: np.ndarray) -> tuple[np.ndarray, np.ndarray, list[int]]:
    a = {int(step): idx for idx, step in enumerate(step_a.tolist())}
    b = {int(step): idx for idx, step in enumerate(step_b.tolist())}
    common = sorted(set(a) & set(b))
    return np.asarray([a[step] for step in common]), np.asarray([b[step] for step in common]), common


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return float("nan")
    return float(np.sum(values * weights) / total)


def _path_flux_metrics(npz: np.lib.npyio.NpzFile, path: dict[str, Any]) -> dict[str, Any]:
    jx = np.asarray(npz["post_J_postclamp__Jx_field"], dtype=np.float64)
    jy = np.asarray(npz["post_J_postclamp__Jy_field"], dtype=np.float64)
    mask = path["mask"][None, :, :]
    ux = path["ux"][None, :, :]
    uy = path["uy"][None, :, :]
    mag = np.sqrt(jx * jx + jy * jy)
    cos = (jx * ux + jy * uy) / (mag + 1e-12)
    positive = np.clip(cos, 0.0, 1.0)
    weights = mag * mask
    return {
        "flow_alignment_ratio": _weighted_mean(positive, weights),
        "signed_flow_alignment": _weighted_mean(cos, weights),
        "mean_flux_magnitude": _weighted_mean(mag, mask.astype(np.float64)),
        "path_pixels": int(np.sum(path["mask"])),
    }


def _quadratic_alignment(jx: np.ndarray, jy: np.ndarray, xx: np.ndarray, xy: np.ndarray, yy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    j_sq = jx * jx + jy * jy
    frob = np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy)
    q = jx * (xx * jx + xy * jy) + jy * (xy * jx + yy * jy)
    align = q / (j_sq * frob + 1e-12)
    return align, np.sqrt(j_sq)


def _path_l4rb_metrics(npz: np.lib.npyio.NpzFile, path: dict[str, Any]) -> dict[str, Any]:
    j_steps = np.asarray(npz["post_J_postclamp__Jx_field__steps"], dtype=int)
    t_steps = np.asarray(npz["post_K_raw__rb_term_xx_field__steps"], dtype=int)
    j_idx, t_idx, common = _common_indices(j_steps, t_steps)
    if len(common) == 0:
        return {"status": "unavailable", "reason": "no_common_J_and_rb_term_steps"}
    jx = np.asarray(npz["post_J_postclamp__Jx_field"], dtype=np.float64)[j_idx]
    jy = np.asarray(npz["post_J_postclamp__Jy_field"], dtype=np.float64)[j_idx]
    xx = np.asarray(npz["post_K_raw__rb_term_xx_field"], dtype=np.float64)[t_idx]
    xy = np.asarray(npz["post_K_raw__rb_term_xy_field"], dtype=np.float64)[t_idx]
    yy = np.asarray(npz["post_K_raw__rb_term_yy_field"], dtype=np.float64)[t_idx]
    real, weights = _quadratic_alignment(jx, jy, xx, xy, yy)
    rotated, _ = _quadratic_alignment(-jy, jx, xx, xy, yy)
    mask = path["mask"][None, :, :]
    region_weights = weights * mask
    real_mean = _weighted_mean(real, region_weights)
    rotated_mean = _weighted_mean(rotated, region_weights)
    return {
        "status": "emitted",
        "common_steps": common,
        "rb_flux_quadratic_alignment": real_mean,
        "rotated_flux_null_alignment": rotated_mean,
        "rb_minus_rotated_flux_delta": real_mean - rotated_mean if np.isfinite(real_mean) and np.isfinite(rotated_mean) else float("nan"),
    }


def _analyze_flow_row(row: dict[str, Any], baseline_by_stage: dict[str, dict[str, dict[str, float]]] | None = None) -> dict[str, Any]:
    if row.get("status") != "pass":
        return {**row, "flow_analysis_status": "unavailable"}
    stage_results: dict[str, Any] = {}
    for stage in ("P_at_S0", "P_at_S1"):
        field_dump = _load_field_dump_from_harness(row, stage)
        if field_dump is None or not field_dump.exists():
            stage_results[stage] = {"status": "missing_field_dump"}
            continue
        with np.load(field_dump) as npz:
            sample = np.asarray(npz["post_J_postclamp__Jx_field"])
            _, nx, ny = sample.shape
            paths = _declared_paths((nx, ny))
            path_results: dict[str, Any] = {}
            for path_id, path in paths.items():
                flux = _path_flux_metrics(npz, path)
                l4rb = _path_l4rb_metrics(npz, path)
                binding_delta = float("nan")
                if baseline_by_stage and l4rb.get("status") == "emitted":
                    baseline = baseline_by_stage.get(stage, {}).get(path_id, {})
                    base_binding = baseline.get("rb_flux_quadratic_alignment")
                    if base_binding is not None and np.isfinite(float(base_binding)):
                        binding_delta = float(l4rb["rb_flux_quadratic_alignment"] - float(base_binding))
                path_results[path_id] = {
                    **flux,
                    "l4rb": l4rb,
                    "rb_binding_delta_vs_no_pulse": binding_delta,
                }
            stage_results[stage] = {
                "status": "emitted",
                "field_dump": _rel(field_dump),
                "paths": path_results,
            }
    return {**row, "flow_analysis_status": "emitted", "flow_stages": stage_results}


def _gate_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    paths = row.get("flow_stages", {}).get("P_at_S0", {}).get("paths", {})
    supported = []
    for path_id, metrics in paths.items():
        l4rb = metrics.get("l4rb", {})
        pass_path = (
            float(metrics.get("flow_alignment_ratio", float("nan"))) >= float(args.flow_alignment_threshold)
            and l4rb.get("status") == "emitted"
            and float(metrics.get("rb_binding_delta_vs_no_pulse", float("nan"))) > float(args.binding_delta_threshold)
        )
        if pass_path:
            supported.append(path_id)
    return {
        **row,
        "step38a_supported_paths": supported,
        "step38a_supported_path_count": len(supported),
        "step38a_gate_pass": len(supported) >= int(args.min_paths_supported),
    }


def _make_row(
    *,
    args: argparse.Namespace,
    out_root: Path,
    landscape: Path,
    target_mask: np.ndarray,
    c0_template: np.ndarray,
    support_mask: np.ndarray,
    profile: str,
    support_id: str,
    fixed_pulse_mass: float,
    reference_row: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    is_no_pulse = profile == "baseline_no_pulse"
    pulse_fraction = 0.0 if is_no_pulse else float(args.pulse_fraction)
    row_id = _row_id(args=args, profile=profile, support=support_id, pulse_fraction=pulse_fraction)
    init_path = out_root / row_id / "init" / "init_field.npz"
    masks_path = out_root / row_id / "init" / "masks.npz"
    init_sha = _write_c0(init_path, c0_template)
    masks_sha = _write_masks(
        masks_path,
        pocket_mask=target_mask,
        perturb_mask=support_mask,
        support_mask=support_mask,
        support_near_mask=np.zeros_like(target_mask, dtype=bool),
        peak_mask=target_mask,
        body_mask=target_mask,
        active_null_body_mask=np.zeros_like(target_mask, dtype=bool),
    )
    external_profile_npz: Path | None = None
    external_meta: dict[str, Any] | None = None
    pulse_profile = "uniform_region_load"
    if profile == "density_preserving_load":
        if reference_row is None:
            raise ValueError("density-preserving load requires no-pulse reference row")
        pulse_profile = "external_weighted_load"
        external_profile_npz = out_root / row_id / "init" / "external_pulse_profile.npz"
        external_meta = _write_density_profile(external_profile_npz, reference_row=reference_row, body_mask=support_mask)
        external_meta["density_source"] = "Step38A_no_pulse_P_at_S0_C_final_nearest_upsampled_to_native"
    sidecar = {
        "schema_name": "P30Step38ACarrierDirectedFlowProbeInitField",
        "schema_version": "1.0.0",
        "row_id": row_id,
        "seed": int(args.seed),
        "geometry_id": str(args.geometry),
        "variant_landscape": _rel(landscape),
        "variant_landscape_sha256": _sha256(landscape),
        "background": float(args.background),
        "ratio": float(args.ratio),
        "profile_under_test": profile,
        "support_id": support_id,
        "target_region": args.target_region,
        "fixed_pulse_mass": 0.0 if is_no_pulse else float(fixed_pulse_mass),
        "pulse_fraction_under_test": float(pulse_fraction),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "masks_npz": _rel(masks_path),
        "masks_sha256": masks_sha,
        "external_pulse_profile": external_meta,
        "target_cells": int(target_mask.sum()),
        "support_cells": int(support_mask.sum()),
        "target_support_overlap_cells": int(np.count_nonzero(target_mask & support_mask)),
        "target_initial_mass": float(np.sum(c0_template[target_mask])),
        "support_initial_mass": float(np.sum(c0_template[support_mask])),
        "audit_scope": "p30_carrier_directed_flow_probe_not_p29_aftereffect_evidence",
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
        "geometry_id": str(args.geometry),
        "variant_landscape": _rel(landscape),
        "initial_state_role": "E4_design_substrate_step38a_carrier_directed_flow_probe",
        "target_region": args.target_region,
        "background": float(args.background),
        "ratio": float(args.ratio),
        "profile_under_test": profile,
        "support_id": support_id,
        "profile_control": "no_pulse_flow_baseline" if is_no_pulse else "carrier_flow_support_probe",
        "harness_pulse_profile": pulse_profile,
        "pulse_profile": pulse_profile,
        "pulse_fraction": float(pulse_fraction),
        "pulse_fraction_under_test": float(pulse_fraction),
        "fixed_pulse_mass": 0.0 if is_no_pulse else float(fixed_pulse_mass),
        "perturb_mask_npz": _rel(masks_path),
        "perturb_mask_key": "perturb_mask",
        "external_pulse_profile_npz": _rel(external_profile_npz) if external_profile_npz is not None else None,
        "external_pulse_profile_key": "weight" if external_profile_npz is not None else None,
        "init_field": _rel(init_path),
        "init_sidecar": sidecar["sidecar_path"],
    }
    return row, sidecar


def _make_initial_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    args.background = _load_step25_background(args) if args.background is None else float(args.background)
    landscape, variant = _write_variant_landscape(_repo_path(args.landscape), out_root, str(args.geometry))
    target_mask, primitive_meta = _target_mask(landscape, args.target_region)
    c0_template = _make_c0(target_mask, float(args.background), float(args.ratio))
    fixed_pulse_mass = float(np.sum(c0_template[target_mask])) * float(args.pulse_fraction)
    row, sidecar = _make_row(
        args=args,
        out_root=out_root,
        landscape=landscape,
        target_mask=target_mask,
        c0_template=c0_template,
        support_mask=target_mask,
        profile="baseline_no_pulse",
        support_id="target_authored_mask",
        fixed_pulse_mass=fixed_pulse_mass,
        reference_row=None,
    )
    setup = {
        "variant_landscape": _rel(landscape),
        "geometry_variant": variant,
        "primitive": primitive_meta,
        "target_cells": int(target_mask.sum()),
        "target_initial_mass": float(np.sum(c0_template[target_mask])),
        "fixed_pulse_mass": fixed_pulse_mass,
    }
    return [row], {row["row_id"]: sidecar}, setup


def _make_probe_rows(
    args: argparse.Namespace,
    no_pulse_result: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    landscape = ROOT / str(no_pulse_result["variant_landscape"])
    target_mask, _ = _target_mask(landscape, args.target_region)
    c0_template = _make_c0(target_mask, float(args.background), float(args.ratio))
    fixed_pulse_mass = float(np.sum(c0_template[target_mask])) * float(args.pulse_fraction)
    carrier_masks = _derive_carrier_masks(no_pulse_result, landscape, args.target_region, list(args.active_null_regions))
    supports = {
        "target_authored_mask": target_mask,
        "target_peak_body": np.asarray(carrier_masks["body"], dtype=bool),
        "east_shifted_local_null": _shift_no_overlap(target_mask, "east"),
        "active_null_body": np.asarray(carrier_masks["active_null_body"], dtype=bool),
    }
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    for profile, support_id in PROFILE_SUPPORTS:
        support = supports[support_id]
        row, sidecar = _make_row(
            args=args,
            out_root=out_root,
            landscape=landscape,
            target_mask=target_mask,
            c0_template=c0_template,
            support_mask=support,
            profile=profile,
            support_id=support_id,
            fixed_pulse_mass=fixed_pulse_mass,
            reference_row=no_pulse_result if profile == "density_preserving_load" else None,
        )
        rows.append(row)
        sidecars[row["row_id"]] = sidecar
    refs = {
        "no_pulse_reference_row": no_pulse_result["row_id"],
        "carrier_reference": {
            "reference_row_id": carrier_masks["reference_row_id"],
            "reference_field_dump": carrier_masks["reference_field_dump"],
            "active_null_region": carrier_masks["active_null_region"],
            "mask_stats": carrier_masks["mask_stats"],
        },
    }
    return rows, sidecars, refs


def _run_rows(rows: list[dict[str, Any]], sidecars: dict[str, dict[str, Any]], args: argparse.Namespace, manifest: dict[str, Any], existing: list[dict[str, Any]]) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, sidecars[row["row_id"]], args, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {
            executor.submit(_run_row, row, sidecars[row["row_id"]], args, cuda): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(existing + results, key=lambda item: item["row_id"])
            _write_manifest(_repo_path(args.out_root), manifest, args.artifact_stem)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _write_manifest(out_root: Path, manifest: dict[str, Any], artifact_stem: str) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / f"{artifact_stem}_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _baseline_flow_metrics(no_pulse: dict[str, Any]) -> dict[str, dict[str, dict[str, float]]]:
    analyzed = _analyze_flow_row(no_pulse, baseline_by_stage=None)
    out: dict[str, dict[str, dict[str, float]]] = {}
    for stage, stage_item in analyzed.get("flow_stages", {}).items():
        out[stage] = {}
        for path_id, metrics in stage_item.get("paths", {}).items():
            l4rb = metrics.get("l4rb", {})
            out[stage][path_id] = {
                "rb_flux_quadratic_alignment": float(l4rb.get("rb_flux_quadratic_alignment", float("nan"))),
                "flow_alignment_ratio": float(metrics.get("flow_alignment_ratio", float("nan"))),
            }
    return out


def _summarize(rows: list[dict[str, Any]], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    no_pulse = next(row for row in rows if row.get("profile_under_test") == "baseline_no_pulse")
    baseline = _baseline_flow_metrics(no_pulse)
    analyzed = [_gate_row(_analyze_flow_row(row, baseline), args) for row in rows]
    target_authored = next(
        row for row in analyzed if row.get("profile_under_test") == "uniform_region_load" and row.get("support_id") == "target_authored_mask"
    )
    target_density = next(
        row for row in analyzed if row.get("profile_under_test") == "density_preserving_load" and row.get("support_id") == "target_peak_body"
    )
    controls = [
        row
        for row in analyzed
        if row.get("support_id") in {"east_shifted_local_null", "active_null_body"}
        and row.get("profile_under_test") != "baseline_no_pulse"
    ]
    target_pass = bool(target_authored.get("step38a_gate_pass"))
    density_pass = bool(target_density.get("step38a_gate_pass"))
    control_pass_count = sum(1 for row in controls if row.get("step38a_gate_pass"))
    if target_pass and control_pass_count == 0:
        verdict = "carrier_directed_flow_target_signal_candidate_non_promoting"
    elif target_pass:
        verdict = "carrier_directed_flow_signal_null_competitive_non_promoting"
    else:
        verdict = "carrier_directed_flow_not_supported_in_step38a_non_promoting"
    return {
        "schema_name": "P30Step38ACarrierDirectedFlowProbe",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "step36_contract": _rel(_repo_path(args.step36_contract)),
        "declared_scope": {
            "paper": "P30",
            "method": "carrier_directed_flow_probe",
            "geometry_id": str(args.geometry),
            "regime": "E4 adaptive slow design substrate",
            "background": float(args.background),
            "foreground_background_ratio": float(args.ratio),
            "seed": int(args.seed),
            "declared_paths": [
                "peak_to_saddle_ring_descent",
                "saddle_to_background_relaxation",
                "body_to_peak_reflux",
            ],
        },
        "gate": {
            "flow_alignment_threshold": float(args.flow_alignment_threshold),
            "binding_delta_threshold": float(args.binding_delta_threshold),
            "min_paths_supported": int(args.min_paths_supported),
            "target_authored_pass": target_pass,
            "target_density_pass": density_pass,
            "control_pass_count": control_pass_count,
        },
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_seed_flow_probe": True,
            "not_p29_aftereffect_evidence": True,
            "no_candidate_learning_claim": True,
            "no_p28_experience_claim": True,
            "readback_metrics_are_P30_scoped": True,
            "C_initialized_replay_only": True,
        },
    }


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    config = _repo_path(args.summary_config)
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 38A - Carrier-Directed Flow Probe",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Gate",
        "",
        "```json",
        json.dumps(summary["gate"], indent=2, sort_keys=True),
        "```",
        "",
        "## P@S0 Path Metrics",
        "",
        "| row | support | profile | pass | supported paths | peak→ring | saddle→background | body→peak |",
        "|---|---|---|---:|---|---:|---:|---:|",
    ]
    for row in summary["rows"]:
        paths = row.get("flow_stages", {}).get("P_at_S0", {}).get("paths", {})
        lines.append(
            f"| {row['row_id']} | {row.get('support_id')} | {row.get('profile_under_test')} | "
            f"{int(bool(row.get('step38a_gate_pass')))} | {','.join(row.get('step38a_supported_paths', [])) or '-'} | "
            f"{_fmt(paths.get('peak_to_saddle_ring_descent', {}).get('flow_alignment_ratio'))} | "
            f"{_fmt(paths.get('saddle_to_background_relaxation', {}).get('flow_alignment_ratio'))} | "
            f"{_fmt(paths.get('body_to_peak_reflux', {}).get('flow_alignment_ratio'))} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 38A is a single-seed P30 directed-flow probe.",
            "It uses P28-derived readback surfaces as P30-scoped diagnostics only.",
            "It emits no P29 G-rung, no candidate learning claim, and no P28 experience claim.",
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
        _write_summary(out_root, _summarize(manifest["runs"], manifest_path, args), args)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    contract = _load_json(_repo_path(args.step36_contract))
    initial_rows, initial_sidecars, setup = _make_initial_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step38ACarrierDirectedFlowProbeManifest",
        "schema_version": "1.0.0",
        "purpose": "Run a baseline carrier-directed flow probe under the Step-36 property-driven search contract.",
        "step36_contract": _rel(_repo_path(args.step36_contract)),
        "step36_contract_id": contract.get("contract_id"),
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "seed": int(args.seed),
        "geometry_id": str(args.geometry),
        "setup": setup,
        "phase_status": "no_pulse_pending",
        "runs": [],
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_seed_flow_probe": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "C_initialized_replay_only": True,
        },
    }
    _write_manifest(out_root, manifest, args.artifact_stem)
    start = time.time()
    no_pulse_results = _run_rows(initial_rows, initial_sidecars, args, manifest, [])
    manifest["runs"] = sorted(no_pulse_results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "no_pulse_complete"
    _write_manifest(out_root, manifest, args.artifact_stem)
    if args.dry_run:
        return 0
    if any(row.get("status") != "pass" for row in no_pulse_results):
        raise RuntimeError("no-pulse row failed; cannot derive carrier supports")
    probe_rows, probe_sidecars, refs = _make_probe_rows(args, no_pulse_results[0])
    manifest["phase_status"] = "probe_pending"
    manifest["carrier_references"] = refs
    _write_manifest(out_root, manifest, args.artifact_stem)
    probe_results = _run_rows(probe_rows, probe_sidecars, args, manifest, no_pulse_results)
    results = no_pulse_results + probe_results
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_manifest(out_root, manifest, args.artifact_stem)
    _write_summary(out_root, _summarize(manifest["runs"], manifest_path, args), args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
