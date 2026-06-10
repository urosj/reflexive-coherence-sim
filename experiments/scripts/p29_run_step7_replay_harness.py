#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"

BASE_ACTION_POLICY = ROOT / "experiments/policies/p26/appendix_c/p26_appendix_c_action_policy_step19_1_geometry_only_v1.json"
BASE_INSTRUMENTATION_POLICY = (
    ROOT / "experiments/policies/p26/appendix_c/p26_appendix_c_instrumentation_policy_step19_1_geometry_only_v1.json"
)
BASE_SPLIT_POLICY = ROOT / "experiments/policies/p26/appendix_c/p26_appendix_c_split_execution_policy_step19_1_geometry_only_v1.json"

DEFAULT_INVENTORY = ROOT / "experiments/configs/p29_step3_p28_qualified_target_inventory_v1.json"
DEFAULT_PROTOCOL = ROOT / "experiments/configs/p29_step4_perturbation_exposure_protocol_v1.json"
DEFAULT_CONTROL_POLICY = ROOT / "experiments/configs/p29_step5_control_policy_v1.json"
DEFAULT_PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p29/step7-replay-harness-v1"

CONTRACT_ID = "p29_step7_c_initialized_replay_harness_v1"
CHECKPOINT_AUTHORITY = "C_initialized_replay_only"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run or prepare the Paper 29 Step 7 C-initialized replay harness.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--inventory", type=Path, default=DEFAULT_INVENTORY)
    parser.add_argument("--protocol", type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument("--control-policy", type=Path, default=DEFAULT_CONTROL_POLICY)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT)
    parser.add_argument("--alias", default="cell_4_stable_withtransit")
    parser.add_argument("--envelope", default="E1_p21e_dt_drop_adaptive_homeostat_i3")
    parser.add_argument("--initial-field-override", type=Path, default=None)
    parser.add_argument("--initial-state-role", default="S0")
    parser.add_argument("--target-region", default=None)
    parser.add_argument("--perturb-mask-npz", type=Path, default=None)
    parser.add_argument("--perturb-mask-key", default="mask")
    parser.add_argument(
        "--pulse-profile",
        choices=[
            "uniform_region_load",
            "curvature_strength_weighted_load",
            "axis_ramp_load",
            "mass_redistribution_dipole",
            "external_weighted_load",
        ],
        default="uniform_region_load",
        help="Init-field perturbation profile. Non-uniform profiles are generated from S0 and reused for P@S1.",
    )
    parser.add_argument(
        "--external-pulse-profile-npz",
        type=Path,
        default=None,
        help="Optional external native-grid nonnegative pulse weights for external_weighted_load.",
    )
    parser.add_argument("--external-pulse-profile-key", default="weight")
    parser.add_argument(
        "--pulse-fraction",
        type=float,
        default=None,
        help="Override the Step-4 protocol pulse fraction for search panels.",
    )
    parser.add_argument("--fixed-pulse-mass", type=float, default=None)
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701])
    parser.add_argument("--headless-steps", type=int, default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0"])
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument(
        "--stage-parallel",
        action="store_true",
        help=(
            "For single-seed execution, run independent stage branches "
            "(P@S0/no-exposure/sham/reset) concurrently across --cuda-devices. "
            "P@S1 still waits for the P@S0 S1 checkpoint."
        ),
    )
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--execute", action="store_true", help="Run simulation-v22-cuda. Omit for manifest-only dry-run.")
    parser.add_argument("--include-no-exposure", action="store_true")
    parser.add_argument("--include-reset-replay", action="store_true")
    parser.add_argument("--include-sham", action="store_true")
    parser.add_argument("--sham-region", default="cell4_pressure_neutral_routing_hub")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _slug(value: str) -> str:
    return (
        value.strip()
        .lower()
        .replace("/", "_")
        .replace(":", "_")
        .replace("-", "_")
        .replace(".", "_")
        .replace(" ", "_")
    )


def _flag_name(name: str) -> str:
    return "--" + name.replace("_", "-")


def _append_cli_args(cmd: list[str], cli_args: dict[str, Any]) -> None:
    for key, value in cli_args.items():
        if isinstance(value, bool):
            if value:
                cmd.append(_flag_name(key))
            continue
        cmd.extend([_flag_name(key), str(value)])


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _primitive_center(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]]) -> tuple[float, float] | None:
    center = primitive.get("center")
    if isinstance(center, list) and len(center) == 2:
        return float(center[0]), float(center[1])
    parent = primitive.get("parent")
    if isinstance(parent, str) and parent in by_name:
        return _primitive_center(by_name[parent], by_name)
    return None


def _ellipse_radius(
    x: np.ndarray,
    y: np.ndarray,
    center: tuple[float, float],
    *,
    anisotropy: float = 1.0,
    orientation_deg: float = 0.0,
) -> np.ndarray:
    theta = math.radians(float(orientation_deg))
    ct = math.cos(theta)
    st = math.sin(theta)
    dx = x - center[0]
    dy = y - center[1]
    xr = ct * dx + st * dy
    yr = -st * dx + ct * dy
    a = max(float(anisotropy), 1e-6)
    return np.sqrt((xr / a) ** 2 + (yr * a) ** 2)


def _primitive_mask(
    primitive: dict[str, Any],
    by_name: dict[str, dict[str, Any]],
    *,
    ny: int,
    nx: int,
) -> np.ndarray:
    center = _primitive_center(primitive, by_name)
    if center is None:
        raise ValueError(f"region {primitive.get('name')!r} has no reconstructable center")
    x, y = _grid(ny, nx)
    dist = _ellipse_radius(
        x,
        y,
        center,
        anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
        orientation_deg=float(primitive.get("orientation_deg", 0.0)),
    )
    kind = str(primitive.get("type") or "")
    if kind == "basin":
        return dist <= float(primitive["radius"])
    if kind == "ridge":
        return (dist >= float(primitive["inner_radius"])) & (dist <= float(primitive["outer_radius"]))
    raise ValueError(f"region {primitive.get('name')!r} has unsupported perturbation primitive type {kind!r}")


def _region_mask(*, landscape_path: Path, region_id: str, ny: int, nx: int) -> np.ndarray:
    landscape = _load_json(landscape_path)
    primitives = [item for item in landscape.get("primitives", []) if isinstance(item, dict)]
    by_name = {str(item["name"]): item for item in primitives if isinstance(item.get("name"), str)}
    if region_id not in by_name:
        raise KeyError(f"region {region_id!r} not found in {landscape_path}")
    mask = _primitive_mask(by_name[region_id], by_name, ny=ny, nx=nx)
    if not np.any(mask):
        raise ValueError(f"region {region_id!r} produced an empty mask")
    return mask


def _region_axis_metadata(*, landscape_path: Path, region_id: str) -> dict[str, Any]:
    landscape = _load_json(landscape_path)
    primitives = [item for item in landscape.get("primitives", []) if isinstance(item, dict)]
    by_name = {str(item["name"]): item for item in primitives if isinstance(item.get("name"), str)}
    primitive = by_name.get(region_id)
    if primitive is None:
        raise KeyError(f"region {region_id!r} not found in {landscape_path}")
    if "orientation_deg" in primitive:
        orientation = float(primitive["orientation_deg"])
        source = "target_region_orientation_deg"
    else:
        child_with_orientation = next(
            (
                item
                for item in primitives
                if item.get("parent") == region_id and "orientation_deg" in item
            ),
            None,
        )
        if child_with_orientation is not None:
            orientation = float(child_with_orientation["orientation_deg"])
            source = f"child_region_orientation_deg::{child_with_orientation.get('name')}"
        else:
            orientation = 0.0
            source = "fallback_grid_x_axis"
    theta = math.radians(orientation)
    return {
        "orientation_deg": orientation,
        "axis_source": source,
        "axis_unit_x": math.cos(theta),
        "axis_unit_y": math.sin(theta),
    }


def _load_c0(path: Path) -> np.ndarray:
    with np.load(path) as npz:
        if "C0" not in npz:
            raise KeyError(f"{path} does not contain C0")
        c0 = np.asarray(npz["C0"])
    if c0.ndim != 2:
        raise ValueError(f"{path} C0 must be rank 2, got shape {c0.shape}")
    if not np.isfinite(c0).all():
        raise ValueError(f"{path} C0 contains non-finite values")
    return c0.astype(np.float32, copy=True)


def _load_external_mask(path: Path, *, key: str, shape: tuple[int, int]) -> np.ndarray:
    with np.load(path) as npz:
        if key not in npz:
            raise KeyError(f"{path} does not contain mask key {key!r}")
        mask = np.asarray(npz[key]).astype(bool)
    if mask.shape != shape:
        raise ValueError(f"{path} mask shape {mask.shape} does not match C shape {shape}")
    if not np.any(mask):
        raise ValueError(f"{path} mask key {key!r} is empty")
    return mask


def _external_weighted_profile(
    path: Path,
    *,
    key: str,
    mask: np.ndarray,
    shape: tuple[int, int],
) -> tuple[np.ndarray, dict[str, Any]]:
    with np.load(path) as npz:
        if key not in npz:
            raise KeyError(f"{path} does not contain external pulse profile key {key!r}")
        raw = np.asarray(npz[key], dtype=np.float64)
    if raw.shape != shape:
        raise ValueError(f"{path} external pulse profile shape {raw.shape} does not match C shape {shape}")
    if not np.isfinite(raw).all():
        raise ValueError(f"{path} external pulse profile contains non-finite values")
    if float(np.nanmin(raw)) < 0.0:
        raise ValueError("external_weighted_load requires nonnegative weights")
    masked = np.where(mask, raw, 0.0)
    total = float(np.sum(masked))
    if total <= 0.0 or not np.isfinite(total):
        raise ValueError(f"{path} external pulse profile has no positive support inside perturbation mask")
    weights = masked / total
    profile_meta = {
        "profile_source": "external_native_grid_weight_npz",
        "profile_description": "Positive delta_C weighted by caller-supplied native-grid weights inside the perturbation mask.",
        "external_pulse_profile_npz": _rel(path),
        "external_pulse_profile_key": key,
        "external_raw_weight_sum": float(np.sum(raw)),
        "external_masked_weight_sum": total,
        "external_weight_nonzero_cells": int(np.sum(masked > 0.0)),
    }
    return weights.astype(np.float32), profile_meta


def _write_c0_npz(path: Path, c0: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, C0=c0.astype(np.float32, copy=False))


def _write_sidecar(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _box_blur_3x3(field: np.ndarray, *, iterations: int = 1) -> np.ndarray:
    out = field.astype(np.float64, copy=True)
    for _ in range(max(0, int(iterations))):
        padded = np.pad(out, 1, mode="edge")
        out = (
            padded[:-2, :-2]
            + padded[:-2, 1:-1]
            + padded[:-2, 2:]
            + padded[1:-1, :-2]
            + padded[1:-1, 1:-1]
            + padded[1:-1, 2:]
            + padded[2:, :-2]
            + padded[2:, 1:-1]
            + padded[2:, 2:]
        ) / 9.0
    return out


def _curvature_strength(c0: np.ndarray) -> np.ndarray:
    gy, gx = np.gradient(c0.astype(np.float64, copy=False))
    gyy, gyx = np.gradient(gy)
    gxy, gxx = np.gradient(gx)
    dxy = 0.5 * (gxy + gyx)
    return np.sqrt((gxx * gxx) + (2.0 * dxy * dxy) + (gyy * gyy))


def _axis_projection(mask: np.ndarray, axis_meta: dict[str, Any]) -> np.ndarray:
    ny, nx = mask.shape
    x, y = _grid(ny, nx)
    coords = (x * float(axis_meta["axis_unit_x"])) + (y * float(axis_meta["axis_unit_y"]))
    inside = coords[mask]
    if inside.size == 0:
        raise ValueError("cannot construct axis projection over empty mask")
    span = float(np.max(inside) - np.min(inside))
    if span <= 1e-12:
        return np.where(mask, 0.5, 0.0)
    return np.where(mask, (coords - float(np.min(inside))) / span, 0.0)


def _pulse_profile_weights(
    c0: np.ndarray,
    mask: np.ndarray,
    *,
    pulse_profile: str,
    axis_meta: dict[str, Any] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    if pulse_profile == "uniform_region_load":
        weights = mask.astype(np.float64)
        profile_meta = {
            "profile_source": "source_defined_region_mask",
            "profile_description": "Uniform delta_C over all target mask cells.",
        }
    elif pulse_profile == "curvature_strength_weighted_load":
        strength = _box_blur_3x3(_curvature_strength(c0), iterations=2)
        masked = np.where(mask, strength, 0.0)
        positive = masked[mask]
        if positive.size == 0 or float(np.nanmax(positive)) <= 0.0:
            weights = mask.astype(np.float64)
            fallback = True
        else:
            floor = float(np.nanpercentile(positive, 25))
            weights = np.where(mask, np.maximum(masked - floor, 0.0), 0.0)
            if float(np.sum(weights)) <= 0.0:
                weights = np.where(mask, masked, 0.0)
            fallback = float(np.sum(weights)) <= 0.0
            if fallback:
                weights = mask.astype(np.float64)
        profile_meta = {
            "profile_source": "S0_native_C_hessian_strength",
            "profile_description": "Fixed positive delta_C weighted by smoothed Hessian-strength proxy inside the target mask.",
            "smoothing": "3x3_box_blur_iterations_2",
            "fallback_to_uniform": fallback,
        }
    elif pulse_profile == "axis_ramp_load":
        if axis_meta is None:
            raise ValueError("axis_ramp_load requires axis metadata")
        ramp = _axis_projection(mask, axis_meta)
        weights = np.where(mask, 0.15 + 0.85 * ramp, 0.0)
        profile_meta = {
            "profile_source": "source_geometry_axis",
            "profile_description": "Positive delta_C ramped across the target along the declared geometry axis.",
            "axis_metadata": axis_meta,
            "signed_profile": False,
        }
    elif pulse_profile == "mass_redistribution_dipole":
        if axis_meta is None:
            raise ValueError("mass_redistribution_dipole requires axis metadata")
        ramp = _axis_projection(mask, axis_meta)
        pos = np.where(mask, np.maximum(ramp - 0.5, 0.0), 0.0)
        neg = np.where(mask, np.maximum(0.5 - ramp, 0.0), 0.0)
        if float(np.sum(pos)) <= 0.0 or float(np.sum(neg)) <= 0.0:
            raise ValueError("mass_redistribution_dipole could not form positive and negative lobes")
        weights = (pos / float(np.sum(pos))) - (neg / float(np.sum(neg)))
        profile_meta = {
            "profile_source": "source_geometry_axis",
            "profile_description": "Near-zero-net signed dipole: add on positive axis side and subtract on negative axis side.",
            "axis_metadata": axis_meta,
            "signed_profile": True,
            "positive_lobe_sum": float(np.sum(np.maximum(weights, 0.0))),
            "negative_lobe_sum": float(np.sum(np.minimum(weights, 0.0))),
            "net_weight_sum": float(np.sum(weights)),
        }
    else:
        raise ValueError(f"unsupported pulse profile {pulse_profile!r}")

    if pulse_profile != "mass_redistribution_dipole":
        total = float(np.sum(weights))
        if total <= 0.0 or not np.isfinite(total):
            raise ValueError(f"pulse profile {pulse_profile!r} produced invalid weight sum {total}")
        weights = weights / total
    total_abs = float(np.sum(np.abs(weights)))
    if total_abs <= 0.0 or not np.isfinite(total_abs):
        raise ValueError(f"pulse profile {pulse_profile!r} produced invalid abs weight sum {total_abs}")
    nonzero = weights[np.abs(weights) > 0]
    profile_meta.update(
        {
            "pulse_profile": pulse_profile,
            "profile_weight_sum": float(np.sum(weights)),
            "profile_abs_weight_sum": total_abs,
            "profile_nonzero_cells": int(nonzero.size),
            "profile_max_weight": float(np.max(nonzero)) if nonzero.size else 0.0,
            "profile_min_weight": float(np.min(nonzero)) if nonzero.size else 0.0,
            "profile_mean_nonzero_abs_weight": float(np.mean(np.abs(nonzero))) if nonzero.size else 0.0,
        }
    )
    return weights.astype(np.float32), profile_meta


def _perturb_field(
    *,
    source_npz: Path,
    out_npz: Path,
    landscape_path: Path,
    target_region: str,
    pulse_profile: str,
    pulse_fraction: float,
    fixed_pulse_mass: float | None,
    fixed_profile_weights: np.ndarray | None,
    external_pulse_profile_npz: Path | None,
    external_pulse_profile_key: str,
    perturb_mask_npz: Path | None,
    perturb_mask_key: str,
    source_role: str,
) -> dict[str, Any]:
    c0 = _load_c0(source_npz)
    ny, nx = c0.shape
    if perturb_mask_npz is None:
        mask = _region_mask(landscape_path=landscape_path, region_id=target_region, ny=ny, nx=nx)
        anchor_mode = "source_defined_geometry"
        perturbation_mask_source = "source_defined_region_mask"
    else:
        mask = _load_external_mask(_repo_path(perturb_mask_npz), key=perturb_mask_key, shape=(ny, nx))
        anchor_mode = "external_mask"
        perturbation_mask_source = "external_mask_npz"
    axis_meta = _region_axis_metadata(landscape_path=landscape_path, region_id=target_region)
    mask_mass = float(np.sum(c0[mask]))
    mask_area = int(np.sum(mask))
    pulse_mass = float(mask_mass * pulse_fraction) if fixed_pulse_mass is None else float(fixed_pulse_mass)
    if fixed_profile_weights is None:
        if pulse_profile == "external_weighted_load":
            if external_pulse_profile_npz is None:
                raise ValueError("external_weighted_load requires --external-pulse-profile-npz")
            profile_weights, profile_meta = _external_weighted_profile(
                _repo_path(external_pulse_profile_npz),
                key=external_pulse_profile_key,
                mask=mask,
                shape=c0.shape,
            )
        else:
            profile_weights, profile_meta = _pulse_profile_weights(
                c0,
                mask,
                pulse_profile=pulse_profile,
                axis_meta=axis_meta,
            )
        profile_reused_from_S0 = False
    else:
        profile_weights = fixed_profile_weights.astype(np.float32, copy=False)
        if profile_weights.shape != c0.shape:
            raise ValueError(f"fixed profile shape {profile_weights.shape} does not match C shape {c0.shape}")
        profile_meta = {
            "pulse_profile": pulse_profile,
            "profile_source": "S0_fixed_profile_reuse",
            "profile_description": "Exact S0-derived profile reused to preserve same-perturbation equivalence.",
            "profile_weight_sum": float(np.sum(profile_weights)),
            "profile_abs_weight_sum": float(np.sum(np.abs(profile_weights))),
            "profile_nonzero_cells": int(np.sum(np.abs(profile_weights) > 0)),
            "profile_max_weight": float(np.max(profile_weights)),
            "profile_min_weight": float(np.min(profile_weights)),
            "profile_mean_nonzero_abs_weight": float(np.mean(np.abs(profile_weights[np.abs(profile_weights) > 0]))) if np.any(np.abs(profile_weights) > 0) else 0.0,
            "axis_metadata": axis_meta,
        }
        profile_reused_from_S0 = True
    delta = profile_weights * np.float32(pulse_mass)
    perturbed = c0.copy()
    perturbed = perturbed + delta
    negative_correction_scale = 1.0
    if float(np.min(perturbed)) < 0.0:
        negative_delta = delta < 0
        if np.any(negative_delta):
            max_safe_scale = float(np.min(c0[negative_delta] / np.maximum(-delta[negative_delta], 1e-12)))
            negative_correction_scale = max(0.0, min(1.0, max_safe_scale))
            delta = np.where(negative_delta, delta * np.float32(negative_correction_scale), delta)
            perturbed = c0 + delta
        if float(np.min(perturbed)) < -1e-7:
            raise ValueError(f"pulse profile {pulse_profile!r} would create negative C after safety scaling")
    _write_c0_npz(out_npz, perturbed)
    profile_npz = out_npz.with_name(f"{out_npz.stem}_pulse_profile.npz")
    np.savez_compressed(
        profile_npz,
        weight=profile_weights.astype(np.float32, copy=False),
        delta=delta.astype(np.float32, copy=False),
    )
    sidecar = {
        "schema_name": "P29PerturbedInitField",
        "schema_version": "1.0.0",
        "contract_id": CONTRACT_ID,
        "source_npz": _rel(source_npz),
        "source_npz_sha256": _sha256(source_npz),
        "output_npz": _rel(out_npz),
        "output_npz_sha256": _sha256(out_npz),
        "source_role": source_role,
        "target_region": target_region,
        "anchor_mode": anchor_mode,
        "perturbation_mask_source": perturbation_mask_source,
        "perturb_mask_npz": _rel(_repo_path(perturb_mask_npz)) if perturb_mask_npz is not None else None,
        "perturb_mask_key": perturb_mask_key if perturb_mask_npz is not None else None,
        "external_pulse_profile_npz": _rel(_repo_path(external_pulse_profile_npz)) if external_pulse_profile_npz is not None else None,
        "external_pulse_profile_key": external_pulse_profile_key if external_pulse_profile_npz is not None else None,
        "field_modified": "C",
        "runtime_injection": False,
        "pulse_profile": pulse_profile,
        "pulse_profile_npz": _rel(profile_npz),
        "pulse_profile_npz_sha256": _sha256(profile_npz),
        "pulse_profile_reused_from_S0": profile_reused_from_S0,
        "pulse_profile_metadata": profile_meta,
        "pulse_fraction_of_S0_target_mass": pulse_fraction,
        "pulse_mass": pulse_mass,
        "signed_delta": bool(np.any(delta < 0)),
        "delta_positive_mass": float(np.sum(np.maximum(delta, 0.0))),
        "delta_negative_mass": float(np.sum(np.minimum(delta, 0.0))),
        "delta_net_mass": float(np.sum(delta)),
        "negative_delta_safety_scale": negative_correction_scale,
        "mask_area_cells": mask_area,
        "source_target_mass": mask_mass,
        "delta_min": float(np.min(delta)),
        "delta_max": float(np.max(delta)),
        "delta_nonzero_cells": int(np.sum(np.abs(delta) > 0)),
        "shape": list(perturbed.shape),
        "dtype": "float32",
        "finite": bool(np.isfinite(perturbed).all()),
        "claim_boundary": {
            "no_explicit_memory_module": True,
            "solver_semantics_changed": False,
            "step_function_changed": False,
        },
    }
    sidecar_path = out_npz.with_suffix(".json")
    _write_sidecar(sidecar_path, sidecar)
    sidecar["_profile_weights"] = profile_weights
    return sidecar


def _packet_id(alias_id: str, envelope_id: str, seed: int, stage: str) -> str:
    return f"p29_step7::{stage}::{alias_id}::{envelope_id}::seed{seed}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p29_step7_v1"
    action["namespace"] = "p29_learning_as_geometric_aftereffect"
    action["scope"]["purpose"] = "P29 Step 7 replay harness action wrapper."
    action["lineage"]["wrapper_reason"] = "Allow P29 C-initialized replay packet ids without changing Appendix-C semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packet_ids

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p29_step7_v1"
    instrumentation["namespace"] = "p29_learning_as_geometric_aftereffect"
    instrumentation["scope"]["purpose"] = "P29 Step 7 replay harness instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow P29 C-initialized replay packet ids without changing Appendix-C semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packet_ids
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p29_step7_v1"
    split["namespace"] = "p29_learning_as_geometric_aftereffect"
    split["scope"]["purpose"] = "P29 Step 7 replay harness split wrapper."
    split["lineage"]["wrapper_reason"] = "Allow P29 C-initialized replay packet ids without changing Appendix-C semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packet_ids

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p29_step7_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p29_step7_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p29_step7_v1.json",
    }
    paths["action_policy_path"].write_text(json.dumps(action, indent=2) + "\n", encoding="utf-8")
    paths["instrumentation_policy_path"].write_text(json.dumps(instrumentation, indent=2) + "\n", encoding="utf-8")
    paths["split_policy_path"].write_text(json.dumps(split, indent=2) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _latest_checkpoint_sidecar(path: Path) -> dict[str, Any] | None:
    matches = sorted(path.rglob("*.json"), key=lambda p: p.stat().st_mtime)
    if not matches:
        return None
    payload = _load_json(matches[-1])
    payload["_sidecar_path"] = _rel(matches[-1])
    return payload


def _build_command(
    *,
    plan: dict[str, Any],
    envelope: dict[str, Any],
    init_field: Path,
    run_dir: Path,
    seed: int,
    steps: int,
    packet_id: str,
    policies: dict[str, str],
) -> list[str]:
    runtime = plan["runtime_surface"]
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(steps),
        "--nx",
        str(runtime["nx"]),
        "--ny",
        str(runtime["ny"]),
        "--dx",
        str(runtime["dx"]),
        "--seed",
        str(seed),
        "--storage-mode",
        str(runtime["storage_mode"]),
        "--snapshot-interval",
        str(runtime["snapshot_interval"]),
        "--snapshot-dir",
        str(run_dir / "snapshots"),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--init-mode",
        "field",
        "--init-field",
        str(init_field),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    _append_cli_args(cmd, dict(envelope["cli_args"]))
    if runtime.get("normal_form_witness_enabled"):
        cmd.extend(
            [
                "--normal-form-witness-enabled",
                "--normal-form-witness-policy-id",
                "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
                "--normal-form-witness-every-n-steps",
                "10",
            ]
        )
    if runtime.get("v_guard_claim_gate_enabled"):
        cmd.append("--v-guard-claim-gate-enabled")
    if runtime.get("appendix_c_event_enabled"):
        cmd.extend(["--appendix-c-event-enabled", "--appendix-c-event-regime-label", "routeb_legible_split_support"])
    if runtime.get("appendix_c_action_enabled"):
        cmd.extend(
            [
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                policies["action_policy_id"],
                "--appendix-c-action-policy-path",
                policies["action_policy_path"],
                "--appendix-c-action-packet-id",
                packet_id,
            ]
        )
    if runtime.get("appendix_c_split_enabled"):
        cmd.extend(
            [
                "--appendix-c-instrumentation-enabled",
                "--appendix-c-instrumentation-policy-id",
                policies["instrumentation_policy_id"],
                "--appendix-c-instrumentation-policy-path",
                policies["instrumentation_policy_path"],
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                policies["split_policy_id"],
                "--appendix-c-split-policy-path",
                policies["split_policy_path"],
                "--appendix-c-split-packet-id",
                packet_id,
            ]
        )
    return cmd


def _run_sim(
    *,
    cmd: list[str],
    run_dir: Path,
    telemetry_dir: Path,
    checkpoint_dir: Path,
    seed: int,
    steps: int,
    cuda_device: str,
    field_interval: int,
    field_downsample: int,
    execute: bool,
) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "command": cmd,
        "status": "dry_run" if not execute else "pending",
        "run_dir": _rel(run_dir),
        "telemetry_dir": _rel(telemetry_dir),
        "checkpoint_dir": _rel(checkpoint_dir),
        "cuda_device": cuda_device,
        "checkpoint_replay_authority": CHECKPOINT_AUTHORITY,
    }
    if not execute:
        return entry
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p29"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(field_downsample),
            "RC_READBACK_FIELD_INTERVAL": str(field_interval),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "1",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "RC_HEADLESS_SKIP_ANIMATION": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_DUMP": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_STEPS": str(steps),
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{steps}:S1",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": cuda_device,
        }
    )
    log_path = run_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry.update(
        {
            "returncode": proc.returncode,
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _latest(telemetry_dir, "*.jsonl"),
            "field_dump": _latest(telemetry_dir, "*.fields.npz"),
            "checkpoint_sidecar": _latest(checkpoint_dir, "**/*.json"),
            "checkpoint_npz": _latest(checkpoint_dir, "**/*.npz"),
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _run_stage_wave(
    *,
    tasks: list[dict[str, Any]],
    execute: bool,
    stage_parallel: bool,
) -> dict[str, dict[str, Any]]:
    if not tasks:
        return {}
    if execute and stage_parallel and len(tasks) > 1:
        results: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=len(tasks)) as executor:
            futures = {
                executor.submit(
                    _run_sim,
                    cmd=task["cmd"],
                    run_dir=task["run_dir"],
                    telemetry_dir=task["telemetry_dir"],
                    checkpoint_dir=task["checkpoint_dir"],
                    seed=task["seed"],
                    steps=task["steps"],
                    cuda_device=task["cuda_device"],
                    field_interval=task["field_interval"],
                    field_downsample=task["field_downsample"],
                    execute=execute,
                ): task["stage"]
                for task in tasks
            }
            for future in as_completed(futures):
                results[futures[future]] = future.result()
        return results

    results = {}
    for task in tasks:
        results[task["stage"]] = _run_sim(
            cmd=task["cmd"],
            run_dir=task["run_dir"],
            telemetry_dir=task["telemetry_dir"],
            checkpoint_dir=task["checkpoint_dir"],
            seed=task["seed"],
            steps=task["steps"],
            cuda_device=task["cuda_device"],
            field_interval=task["field_interval"],
            field_downsample=task["field_downsample"],
            execute=execute,
        )
    return results


def _find_alias(plan: dict[str, Any], alias_id: str) -> dict[str, Any]:
    for alias in plan["promoted_aliases_under_test"]:
        if str(alias["alias_id"]) == alias_id:
            return alias
    raise KeyError(f"alias {alias_id!r} not found in plan")


def _find_envelope(plan: dict[str, Any], envelope_id: str) -> dict[str, Any]:
    for envelope in plan["envelopes"]:
        if str(envelope["envelope_id"]) == envelope_id:
            return envelope
    raise KeyError(f"envelope {envelope_id!r} not found in plan")


def _protocol_pulse_fraction(protocol: dict[str, Any]) -> float:
    text = json.dumps(protocol)
    if "0.025" in text:
        return 0.025
    return 0.025


def _protocol_target_region(protocol: dict[str, Any]) -> str:
    def walk(value: Any) -> str | None:
        if isinstance(value, dict):
            for key, item in value.items():
                if key in {"target_region", "target_region_id", "region"} and isinstance(item, str):
                    if "organelle" in item:
                        return item
                found = walk(item)
                if found:
                    return found
        if isinstance(value, list):
            for item in value:
                found = walk(item)
                if found:
                    return found
        return None

    return walk(protocol) or "east_organelle_pressure_baffle"


def _initial_field_ref(inventory: dict[str, Any], alias_id: str) -> str:
    text = json.dumps(inventory)
    candidates = []
    for token in text.replace('"', " ").replace(",", " ").split():
        if token.endswith("init_field.npz") and alias_id in token:
            candidates.append(token)
    if candidates:
        return candidates[0]
    # The Step-3 inventory currently stores this as the canonical S0 for cell_4.
    return f"outputs/p26/p26h-stage-a-fields-512/{alias_id}/init_field.npz"


def _run_seed(
    *,
    plan: dict[str, Any],
    alias: dict[str, Any],
    envelope: dict[str, Any],
    initial_field: Path,
    landscape_path: Path,
    target_region: str,
    perturb_mask_npz: Path | None,
    perturb_mask_key: str,
    pulse_profile: str,
    external_pulse_profile_npz: Path | None,
    external_pulse_profile_key: str,
    pulse_fraction: float,
    fixed_pulse_mass_override: float | None,
    initial_state_role: str,
    seed: int,
    out_root: Path,
    steps: int,
    cuda_device: str,
    stage_cuda_devices: list[str],
    stage_parallel: bool,
    policies: dict[str, str],
    execute: bool,
    include_no_exposure: bool,
    include_reset_replay: bool,
    include_sham: bool,
    sham_region: str,
    field_interval: int,
    field_downsample: int,
) -> dict[str, Any]:
    alias_id = str(alias["alias_id"])
    envelope_id = str(envelope["envelope_id"])
    seed_dir = out_root / f"{alias_id}__{envelope_id}__seed{seed}"
    init_dir = seed_dir / "init_fields"
    seed_dir.mkdir(parents=True, exist_ok=True)

    p_s0_init = init_dir / "P_at_S0_init_field.npz"
    p_s0_sidecar = _perturb_field(
        source_npz=initial_field,
        out_npz=p_s0_init,
        landscape_path=landscape_path,
        target_region=target_region,
        pulse_profile=pulse_profile,
        pulse_fraction=pulse_fraction,
        fixed_pulse_mass=fixed_pulse_mass_override,
        fixed_profile_weights=None,
        external_pulse_profile_npz=external_pulse_profile_npz,
        external_pulse_profile_key=external_pulse_profile_key,
        perturb_mask_npz=perturb_mask_npz,
        perturb_mask_key=perturb_mask_key,
        source_role=initial_state_role,
    )
    fixed_pulse_mass = float(p_s0_sidecar["pulse_mass"])
    fixed_target_profile = p_s0_sidecar.pop("_profile_weights")

    packet_ids = {
        "P_at_S0": _packet_id(alias_id, envelope_id, seed, "P_at_S0"),
        "P_at_S1": _packet_id(alias_id, envelope_id, seed, "P_at_S1"),
        "no_exposure": _packet_id(alias_id, envelope_id, seed, "no_exposure"),
        "reset_P_at_S0": _packet_id(alias_id, envelope_id, seed, "reset_P_at_S0"),
        "sham": _packet_id(alias_id, envelope_id, seed, "sham"),
    }

    result: dict[str, Any] = {
        "seed": seed,
        "alias_id": alias_id,
        "envelope_id": envelope_id,
        "landscape_ref": alias["landscape_ref"],
        "source_step": alias.get("source_step"),
        "target_region": target_region,
        "pulse_policy": {
            "field_modified": "C",
            "implementation_level": "init_field_pre_run",
            "fixed_pulse_mass": fixed_pulse_mass,
            "pulse_profile": pulse_profile,
            "external_pulse_profile_npz": _rel(_repo_path(external_pulse_profile_npz)) if external_pulse_profile_npz is not None else None,
            "external_pulse_profile_key": external_pulse_profile_key if external_pulse_profile_npz is not None else None,
            "profile_fixed_from_S0": True,
            "anchor_mode": "external_mask" if perturb_mask_npz is not None else "source_defined_geometry",
            "perturb_mask_npz": _rel(_repo_path(perturb_mask_npz)) if perturb_mask_npz is not None else None,
            "perturb_mask_key": perturb_mask_key if perturb_mask_npz is not None else None,
            "initial_state_role": initial_state_role,
        },
        "state_replay_mode": "C_only",
        "replay_authority": CHECKPOINT_AUTHORITY,
        "runs": {},
    }

    p_s0_dir = seed_dir / "P_at_S0"
    p_s0_cmd = _build_command(
        plan=plan,
        envelope=envelope,
        init_field=p_s0_init,
        run_dir=p_s0_dir,
        seed=seed,
        steps=steps,
        packet_id=packet_ids["P_at_S0"],
        policies=policies,
    )
    stage_devices = stage_cuda_devices or [cuda_device]
    first_wave: list[dict[str, Any]] = [
        {
            "stage": "P_at_S0",
            "cmd": p_s0_cmd,
            "run_dir": p_s0_dir,
            "telemetry_dir": p_s0_dir / "telemetry",
            "checkpoint_dir": p_s0_dir / "native_c_checkpoints",
            "seed": seed,
            "steps": steps,
            "cuda_device": stage_devices[0 % len(stage_devices)],
            "field_interval": field_interval,
            "field_downsample": field_downsample,
        }
    ]

    if include_no_exposure:
        no_dir = seed_dir / "no_exposure"
        no_cmd = _build_command(
            plan=plan,
            envelope=envelope,
            init_field=initial_field,
            run_dir=no_dir,
            seed=seed,
            steps=steps,
            packet_id=packet_ids["no_exposure"],
            policies=policies,
        )
        first_wave.append(
            {
                "stage": "no_exposure",
                "cmd": no_cmd,
                "run_dir": no_dir,
                "telemetry_dir": no_dir / "telemetry",
                "checkpoint_dir": no_dir / "native_c_checkpoints",
                "seed": seed,
                "steps": steps,
                "cuda_device": stage_devices[len(first_wave) % len(stage_devices)],
                "field_interval": field_interval,
                "field_downsample": field_downsample,
            }
        )

    if include_sham:
        sham_init = init_dir / "sham_init_field.npz"
        sham_sidecar = _perturb_field(
            source_npz=initial_field,
            out_npz=sham_init,
            landscape_path=landscape_path,
            target_region=sham_region,
            pulse_profile=pulse_profile,
            pulse_fraction=pulse_fraction,
            fixed_pulse_mass=fixed_pulse_mass,
            fixed_profile_weights=None,
            external_pulse_profile_npz=None,
            external_pulse_profile_key=external_pulse_profile_key,
            perturb_mask_npz=None,
            perturb_mask_key=perturb_mask_key,
            source_role="S0_sham",
        )
        sham_sidecar.pop("_profile_weights", None)
        result["sham_init_field"] = sham_sidecar
        sham_dir = seed_dir / "sham"
        sham_cmd = _build_command(
            plan=plan,
            envelope=envelope,
            init_field=sham_init,
            run_dir=sham_dir,
            seed=seed,
            steps=steps,
            packet_id=packet_ids["sham"],
            policies=policies,
        )
        first_wave.append(
            {
                "stage": "sham",
                "cmd": sham_cmd,
                "run_dir": sham_dir,
                "telemetry_dir": sham_dir / "telemetry",
                "checkpoint_dir": sham_dir / "native_c_checkpoints",
                "seed": seed,
                "steps": steps,
                "cuda_device": stage_devices[len(first_wave) % len(stage_devices)],
                "field_interval": field_interval,
                "field_downsample": field_downsample,
            }
        )

    if include_reset_replay:
        reset_dir = seed_dir / "reset_P_at_S0"
        reset_cmd = _build_command(
            plan=plan,
            envelope=envelope,
            init_field=p_s0_init,
            run_dir=reset_dir,
            seed=seed,
            steps=steps,
            packet_id=packet_ids["reset_P_at_S0"],
            policies=policies,
        )
        first_wave.append(
            {
                "stage": "reset_P_at_S0",
                "cmd": reset_cmd,
                "run_dir": reset_dir,
                "telemetry_dir": reset_dir / "telemetry",
                "checkpoint_dir": reset_dir / "native_c_checkpoints",
                "seed": seed,
                "steps": steps,
                "cuda_device": stage_devices[len(first_wave) % len(stage_devices)],
                "field_interval": field_interval,
                "field_downsample": field_downsample,
            }
        )

    result["runs"].update(_run_stage_wave(tasks=first_wave, execute=execute, stage_parallel=stage_parallel))
    if result["runs"]["P_at_S0"]["status"] == "fail":
        return result

    if not execute:
        result["runs"]["P_at_S1"] = {
            "status": "dry_run_blocked_until_P_at_S0_checkpoint_exists",
            "expected_source": "P_at_S0 native C checkpoint at final step",
        }
        return result

    checkpoint = _latest_checkpoint_sidecar(p_s0_dir / "native_c_checkpoints")
    if checkpoint is None:
        result["runs"]["P_at_S1"] = {"status": "blocked_missing_S1_checkpoint"}
        return result
    source_s1 = _repo_path(checkpoint["npz_path"])
    p_s1_init = init_dir / "P_at_S1_init_field.npz"
    p_s1_sidecar = _perturb_field(
        source_npz=source_s1,
        out_npz=p_s1_init,
        landscape_path=landscape_path,
        target_region=target_region,
        pulse_profile=pulse_profile,
        pulse_fraction=pulse_fraction,
        fixed_pulse_mass=fixed_pulse_mass,
        fixed_profile_weights=fixed_target_profile,
        external_pulse_profile_npz=external_pulse_profile_npz,
        external_pulse_profile_key=external_pulse_profile_key,
        perturb_mask_npz=perturb_mask_npz,
        perturb_mask_key=perturb_mask_key,
        source_role="S1",
    )
    p_s1_sidecar.pop("_profile_weights", None)
    result["S1_checkpoint"] = checkpoint
    result["P_at_S1_init_field"] = p_s1_sidecar

    p_s1_dir = seed_dir / "P_at_S1"
    p_s1_cmd = _build_command(
        plan=plan,
        envelope=envelope,
        init_field=p_s1_init,
        run_dir=p_s1_dir,
        seed=seed,
        steps=steps,
        packet_id=packet_ids["P_at_S1"],
        policies=policies,
    )
    result["runs"]["P_at_S1"] = _run_sim(
        cmd=p_s1_cmd,
        run_dir=p_s1_dir,
        telemetry_dir=p_s1_dir / "telemetry",
        checkpoint_dir=p_s1_dir / "native_c_checkpoints",
        seed=seed,
        steps=steps,
        cuda_device=stage_devices[0],
        field_interval=field_interval,
        field_downsample=field_downsample,
        execute=execute,
    )
    return result


def main() -> int:
    args = _parse_args()
    if args.max_workers < 1:
        raise ValueError("--max-workers must be >= 1")
    if args.stage_parallel and len(args.seeds) != 1:
        raise ValueError("--stage-parallel is currently limited to single-seed panels")
    if args.stage_parallel and args.max_workers != 1:
        raise ValueError("--stage-parallel cannot be combined with --max-workers > 1")
    if args.pulse_profile == "external_weighted_load" and args.external_pulse_profile_npz is None:
        raise ValueError("--pulse-profile external_weighted_load requires --external-pulse-profile-npz")
    if args.include_sham and args.pulse_profile == "external_weighted_load":
        raise ValueError("--include-sham is not supported with external_weighted_load")
    inventory = _load_json(args.inventory)
    protocol = _load_json(args.protocol)
    control_policy = _load_json(args.control_policy)
    plan = _load_json(args.plan)
    alias = _find_alias(plan, args.alias)
    envelope = _find_envelope(plan, args.envelope)
    steps = int(args.headless_steps or plan["runtime_surface"]["steps"])
    target_region = args.target_region or _protocol_target_region(protocol)
    pulse_fraction = float(args.pulse_fraction) if args.pulse_fraction is not None else _protocol_pulse_fraction(protocol)
    if pulse_fraction < 0.0:
        raise ValueError("--pulse-fraction must be >= 0")
    if pulse_fraction == 0.0 and float(args.fixed_pulse_mass or 0.0) != 0.0:
        raise ValueError("--pulse-fraction 0 requires --fixed-pulse-mass 0 or omitted")
    out_root = _repo_path(args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    initial_field = (
        _repo_path(args.initial_field_override).resolve()
        if args.initial_field_override is not None
        else _repo_path(_initial_field_ref(inventory, args.alias)).resolve()
    )
    landscape_path = _repo_path(alias["landscape_ref"]).resolve()
    all_packet_ids = []
    for seed in args.seeds:
        for stage in ("P_at_S0", "P_at_S1", "no_exposure", "reset_P_at_S0", "sham"):
            all_packet_ids.append(_packet_id(args.alias, args.envelope, int(seed), stage))
    policies = _write_policy_wrappers(out_root=out_root, packet_ids=all_packet_ids)

    freeze = {
        "simulation_v22_sha256": _sha256(SIM),
        "inventory_sha256": _sha256(_repo_path(args.inventory)),
        "protocol_sha256": _sha256(_repo_path(args.protocol)),
        "control_policy_sha256": _sha256(_repo_path(args.control_policy)),
        "plan_sha256": _sha256(_repo_path(args.plan)),
    }
    manifest: dict[str, Any] = {
        "schema_name": "P29Step7ReplayHarnessManifest",
        "schema_version": "1.0.0",
        "contract_id": CONTRACT_ID,
        "status": "executed" if args.execute else "dry_run_manifest_only",
        "execution_authority": CHECKPOINT_AUTHORITY,
        "state_replay_mode": "C_only",
        "exact_native_snapshot_replay": "unsupported",
        "operator_runtime_state_restore": "unsupported",
        "domain_homeostat_dynamic_state_restore": "unsupported",
        "random_state_restore": "unsupported",
        "identity_tensor_restore": "unsupported",
        "aftereffect_claims_emitted": False,
        "G_rung_evidence_emitted": False,
        "inputs": {
            "inventory": _rel(_repo_path(args.inventory)),
            "protocol": _rel(_repo_path(args.protocol)),
            "control_policy": _rel(_repo_path(args.control_policy)),
            "plan": _rel(_repo_path(args.plan)),
            "initial_field": _rel(initial_field),
            "initial_field_override": args.initial_field_override is not None,
            "initial_state_role": args.initial_state_role,
            "landscape": _rel(landscape_path),
            "alias": args.alias,
            "envelope": args.envelope,
            "target_region": target_region,
            "seeds": [int(seed) for seed in args.seeds],
            "steps": steps,
            "pulse_fraction": pulse_fraction,
            "fixed_pulse_mass": args.fixed_pulse_mass,
            "pulse_profile": args.pulse_profile,
            "external_pulse_profile_npz": _rel(_repo_path(args.external_pulse_profile_npz)) if args.external_pulse_profile_npz is not None else None,
            "external_pulse_profile_key": args.external_pulse_profile_key if args.external_pulse_profile_npz is not None else None,
            "perturb_mask_npz": _rel(_repo_path(args.perturb_mask_npz)) if args.perturb_mask_npz is not None else None,
            "perturb_mask_key": args.perturb_mask_key if args.perturb_mask_npz is not None else None,
        },
        "control_policy_ref": {
            "include_no_exposure": bool(args.include_no_exposure),
            "include_reset_replay": bool(args.include_reset_replay),
            "include_sham": bool(args.include_sham),
            "sham_region": args.sham_region,
            "active_null_policy_locked": bool(control_policy),
            "active_nulls_executed_by_step7": False,
        },
        "runtime_env_policy": {
            "readback_hooks": "1",
            "field_dump": "1",
            "field_downsample": args.field_downsample,
            "field_interval": args.field_interval,
            "operator_tensor_dump": "1",
            "native_C_checkpoint_dump": "1 only inside executed simulation subprocesses",
            "stage_parallel": bool(args.stage_parallel),
            "stage_parallel_scope": "single_seed_independent_first_wave_only",
            "stage_parallel_dependency_boundary": "P_at_S1 waits for P_at_S0 S1 checkpoint",
        },
        "freeze": freeze,
        "policy_wrappers": policies,
        "runs": [],
    }
    manifest_path = out_root / "p29_step7_replay_harness_manifest_v1.json"

    assignments = [
        (int(seed), args.cuda_devices[index % len(args.cuda_devices)])
        for index, seed in enumerate(args.seeds)
    ]
    if args.execute and args.max_workers > 1:
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = [
                executor.submit(
                    _run_seed,
                    plan=plan,
                    alias=alias,
                    envelope=envelope,
                    initial_field=initial_field,
                    landscape_path=landscape_path,
                    target_region=target_region,
                    perturb_mask_npz=_repo_path(args.perturb_mask_npz).resolve() if args.perturb_mask_npz is not None else None,
                    perturb_mask_key=args.perturb_mask_key,
                    pulse_profile=args.pulse_profile,
                    external_pulse_profile_npz=_repo_path(args.external_pulse_profile_npz).resolve() if args.external_pulse_profile_npz is not None else None,
                    external_pulse_profile_key=args.external_pulse_profile_key,
                    pulse_fraction=pulse_fraction,
                    fixed_pulse_mass_override=args.fixed_pulse_mass,
                    initial_state_role=args.initial_state_role,
                    seed=seed,
                    out_root=out_root,
                    steps=steps,
                    cuda_device=cuda_device,
                    stage_cuda_devices=[cuda_device],
                    stage_parallel=False,
                    policies=policies,
                    execute=True,
                    include_no_exposure=args.include_no_exposure,
                    include_reset_replay=args.include_reset_replay,
                    include_sham=args.include_sham,
                    sham_region=args.sham_region,
                    field_interval=args.field_interval,
                    field_downsample=args.field_downsample,
                )
                for seed, cuda_device in assignments
            ]
            for future in as_completed(futures):
                manifest["runs"].append(future.result())
                manifest["runs"].sort(key=lambda row: row["seed"])
                manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    else:
        for seed, cuda_device in assignments:
            result = _run_seed(
                plan=plan,
                alias=alias,
                envelope=envelope,
                initial_field=initial_field,
                landscape_path=landscape_path,
                target_region=target_region,
                perturb_mask_npz=_repo_path(args.perturb_mask_npz).resolve() if args.perturb_mask_npz is not None else None,
                perturb_mask_key=args.perturb_mask_key,
                pulse_profile=args.pulse_profile,
                external_pulse_profile_npz=_repo_path(args.external_pulse_profile_npz).resolve() if args.external_pulse_profile_npz is not None else None,
                external_pulse_profile_key=args.external_pulse_profile_key,
                pulse_fraction=pulse_fraction,
                fixed_pulse_mass_override=args.fixed_pulse_mass,
                initial_state_role=args.initial_state_role,
                seed=seed,
                out_root=out_root,
                steps=steps,
                cuda_device=cuda_device,
                stage_cuda_devices=args.cuda_devices if args.stage_parallel else [cuda_device],
                stage_parallel=bool(args.stage_parallel),
                policies=policies,
                execute=bool(args.execute),
                include_no_exposure=args.include_no_exposure,
                include_reset_replay=args.include_reset_replay,
                include_sham=args.include_sham,
                sham_region=args.sham_region,
                field_interval=args.field_interval,
                field_downsample=args.field_downsample,
            )
            manifest["runs"].append(result)
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    failures = [
        run
        for run in manifest["runs"]
        for stage in run.get("runs", {}).values()
        if isinstance(stage, dict) and stage.get("status") == "fail"
    ]
    manifest["status"] = "fail" if failures else manifest["status"]
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"[P29_STEP7] manifest={_rel(manifest_path)} status={manifest['status']}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
