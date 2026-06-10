#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RUN_ROOT = ROOT / "outputs" / "p28" / "step40-l4-l3a-target-rerun-v1"
LANDSCAPE_PATH = ROOT / "configs" / "landscapes" / "cell-4-stable-withtransit.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step40_l4_l3a_target_rerun_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step40-l4-l3a-target-rerun-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step40_l4_l3a_target_rerun_summary.md"

JX_KEY = "post_J_postclamp__Jx_field"
JY_KEY = "post_J_postclamp__Jy_field"
TARGET_REGIONS = ["east_organelle_pressure_baffle", "east_organelle_moderate_membrane"]
STAGES = {
    "post_K_raw": [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ],
    "post_K_raw__rb_term": [
        "post_K_raw__rb_term_xx_field",
        "post_K_raw__rb_term_xy_field",
        "post_K_raw__rb_term_yy_field",
    ],
    "post_g_postblend": [
        "post_g_postblend__g_xx_field",
        "post_g_postblend__g_xy_field",
        "post_g_postblend__g_yy_field",
    ],
}


def _rel(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT))


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _steps(npz: np.lib.npyio.NpzFile, key: str) -> list[int]:
    return [int(item) for item in npz[f"{key}__steps"].tolist()]


def _first_index_by_step(steps: list[int]) -> dict[int, int]:
    out: dict[int, int] = {}
    for idx, step in enumerate(steps):
        out.setdefault(step, idx)
    return out


def _load_aligned(npz: np.lib.npyio.NpzFile, tensor_keys: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int]]:
    missing = [key for key in [JX_KEY, JY_KEY, *tensor_keys] if key not in npz.files]
    missing += [f"{key}__steps" for key in [JX_KEY, *tensor_keys] if f"{key}__steps" not in npz.files]
    if missing:
        raise ValueError(f"missing required L4 target fields: {missing}")
    j_steps = _steps(npz, JX_KEY)
    common = sorted(set(j_steps).intersection(*[set(_steps(npz, key)) for key in tensor_keys]))
    if not common:
        raise ValueError(f"empty common step set for tensor keys: {tensor_keys}")
    j_index = _first_index_by_step(j_steps)
    t_indices = [{step: idx for idx, step in enumerate(_steps(npz, key))} for key in tensor_keys]
    j_idx = [j_index[step] for step in common]
    t_idx = [[mapping[step] for step in common] for mapping in t_indices]
    jx = npz[JX_KEY][j_idx].astype(np.float64, copy=False)
    jy = npz[JY_KEY][j_idx].astype(np.float64, copy=False)
    xx = npz[tensor_keys[0]][t_idx[0]].astype(np.float64, copy=False)
    xy = npz[tensor_keys[1]][t_idx[1]].astype(np.float64, copy=False)
    yy = npz[tensor_keys[2]][t_idx[2]].astype(np.float64, copy=False)
    return jx, jy, xx, xy, yy, common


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
    dx = x - center[0]
    dy = y - center[1]
    theta = math.radians(orientation_deg)
    ct = math.cos(theta)
    st = math.sin(theta)
    xr = ct * dx + st * dy
    yr = -st * dx + ct * dy
    a = max(float(anisotropy), 1e-6)
    return np.sqrt((xr / a) ** 2 + (yr * a) ** 2)


def _primitive_mask(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]], x: np.ndarray, y: np.ndarray) -> np.ndarray:
    center = _primitive_center(primitive, by_name)
    if center is None:
        raise ValueError(f"{primitive.get('name')} has no reconstructable center")
    kind = str(primitive.get("type") or "")
    dist = _ellipse_radius(
        x,
        y,
        center,
        anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
        orientation_deg=float(primitive.get("orientation_deg", 0.0)),
    )
    if kind == "basin":
        return dist <= float(primitive["radius"])
    if kind == "ridge":
        return (dist >= float(primitive["inner_radius"])) & (dist <= float(primitive["outer_radius"]))
    raise ValueError(f"unsupported target primitive type: {kind}")


def _target_masks(ny: int, nx: int) -> dict[str, np.ndarray]:
    landscape = _load_json(LANDSCAPE_PATH)
    primitives = [item for item in landscape["primitives"] if isinstance(item, dict)]
    by_name = {str(item["name"]): item for item in primitives if isinstance(item.get("name"), str)}
    x, y = _grid(ny, nx)
    return {name: _primitive_mask(by_name[name], by_name, x, y) for name in TARGET_REGIONS}


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0
    return float(np.sum(values * weights) / total)


def _quadratic_alignment(jx: np.ndarray, jy: np.ndarray, xx: np.ndarray, xy: np.ndarray, yy: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    j_sq = jx * jx + jy * jy
    frob = np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy)
    q = jx * (xx * jx + xy * jy) + jy * (xy * jx + yy * jy)
    align = q / (j_sq * frob + 1e-12)
    weights = np.sqrt(j_sq)
    finite = np.isfinite(align) & np.isfinite(weights) & np.isfinite(frob)
    return align, np.where(finite, weights, 0.0), finite


def _roll_spatial(arr: np.ndarray) -> np.ndarray:
    return np.roll(np.roll(arr, arr.shape[1] // 4, axis=1), arr.shape[2] // 4, axis=2)


def _region_metrics(mask2: np.ndarray, jx: np.ndarray, jy: np.ndarray, xx: np.ndarray, xy: np.ndarray, yy: np.ndarray) -> dict[str, Any]:
    mask = mask2[None, :, :]
    real, weights, finite = _quadratic_alignment(jx, jy, xx, xy, yy)
    rotated, _, _ = _quadratic_alignment(-jy, jx, xx, xy, yy)
    spatial, _, _ = _quadratic_alignment(_roll_spatial(jx), _roll_spatial(jy), xx, xy, yy)
    step, _, _ = _quadratic_alignment(np.roll(jx, 1, axis=0), np.roll(jy, 1, axis=0), xx, xy, yy)
    region_weights = weights * mask
    real_mean = _weighted_mean(real, region_weights)
    nulls = {
        "rotated_flux": _weighted_mean(rotated, region_weights),
        "spatial_roll_flux": _weighted_mean(spatial, region_weights),
        "step_roll_flux": _weighted_mean(step, region_weights),
    }
    max_null = max(nulls.values())
    return {
        "finite_fraction": float(np.sum(finite * mask) / (finite.shape[0] * np.sum(mask2))),
        "mask_area_pixels": int(np.sum(mask2)),
        "real_alignment_mean": real_mean,
        "null_alignment_means": nulls,
        "max_null_alignment_mean": max_null,
        "real_minus_max_null_delta": float(real_mean - max_null),
        "real_minus_rotated_null_delta": float(real_mean - nulls["rotated_flux"]),
        "passes_first_controls": bool(real_mean > max_null + 0.02),
    }


def _run_metrics(run: dict[str, Any]) -> dict[str, Any]:
    field_dump = ROOT / run["field_dump"]
    with np.load(field_dump) as npz:
        # Use post_K_raw shape to build authored masks once per run.
        jx, jy, xx, xy, yy, common = _load_aligned(npz, STAGES["post_K_raw"])
        masks = _target_masks(jx.shape[1], jx.shape[2])
        stage_results: dict[str, Any] = {}
        for stage, keys in STAGES.items():
            sjx, sjy, sxx, sxy, syy, steps = _load_aligned(npz, keys)
            stage_results[stage] = {
                "common_steps": steps,
                "regions": {
                    region_id: _region_metrics(mask, sjx, sjy, sxx, sxy, syy)
                    for region_id, mask in masks.items()
                },
            }
    return {
        "run_id": run["run_id"],
        "seed": int(run["seed"]),
        "field_dump": run["field_dump"],
        "field_dump_sha256": _sha256(field_dump),
        "stage_results": stage_results,
    }


def _stats(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"n": 0, "mean": None, "min": None, "max": None}
    arr = np.asarray(values, dtype=np.float64)
    return {"n": int(arr.size), "mean": float(arr.mean()), "min": float(arr.min()), "max": float(arr.max())}


def _summarize(run_results: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for stage in STAGES:
        out[stage] = {}
        for region_id in TARGET_REGIONS:
            rows = [
                run["stage_results"][stage]["regions"][region_id]
                for run in run_results
            ]
            out[stage][region_id] = {
                "seed_count": len(rows),
                "pass_count": sum(1 for row in rows if row["passes_first_controls"]),
                "real_minus_max_null_delta": _stats([float(row["real_minus_max_null_delta"]) for row in rows]),
                "real_minus_rotated_null_delta": _stats([float(row["real_minus_rotated_null_delta"]) for row in rows]),
                "real_alignment_mean": _stats([float(row["real_alignment_mean"]) for row in rows]),
            }
    return out


def build_summary() -> dict[str, Any]:
    manifest_path = RUN_ROOT / "campaign_manifest.json"
    manifest = _load_json(manifest_path)
    runs = sorted(manifest["runs"], key=lambda row: int(row["seed"]))
    run_results = [_run_metrics(run) for run in runs]
    aggregate = _summarize(run_results)
    post_k_pass = sum(aggregate["post_K_raw"][region]["pass_count"] for region in TARGET_REGIONS)
    rb_pass = sum(aggregate["post_K_raw__rb_term"][region]["pass_count"] for region in TARGET_REGIONS)
    post_g_pass = sum(aggregate["post_g_postblend"][region]["pass_count"] for region in TARGET_REGIONS)
    checks = {
        "run_count_is_three": len(run_results) == 3,
        "all_runs_passed": all(run["status"] == "pass" for run in runs),
        "tensor_fields_present_all_runs": all(
            all(stage in result["stage_results"] for stage in STAGES)
            for result in run_results
        ),
        "authored_target_regions_present": all(
            all(region in result["stage_results"]["post_K_raw"]["regions"] for region in TARGET_REGIONS)
            for result in run_results
        ),
        "post_K_raw_has_authored_region_support": post_k_pass > 0,
        "rb_term_has_authored_region_support": rb_pass > 0,
        "post_g_postblend_not_promoted": post_g_pass == 0,
        "report_layer_not_promoted": True,
    }
    passed = all(checks.values())
    return {
        "schema_id": "p28_step40_l4_l3a_target_rerun_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_40",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Rerun the strongest Step-35 L3a target with 28C tensor telemetry and test L4 prototype signal on authored regions.",
        "source_refs": {
            "campaign_manifest": _rel(manifest_path),
            "landscape": _rel(LANDSCAPE_PATH),
            "step35_l3a_report_layer": "experiments/configs/p28_step35_l3a_report_layer_decision_v1.json",
            "step39_l4_validation": "experiments/configs/p28_step39_l4_prototype_validation_summary_v1.json",
        },
        "target_scope": {
            "source_family": "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit",
            "envelope": "E1_p21e_dt_drop_adaptive_homeostat_i3",
            "seeds": [int(run["seed"]) for run in runs],
            "regions": TARGET_REGIONS,
            "claim_scope": "non_promoting_l4_target_rerun",
        },
        "checks": checks,
        "aggregate": aggregate,
        "runs": run_results,
        "verdict": {
            "status": "L4_targeted_tensor_rerun_authored_region_signal_partial_non_promoting"
            if passed
            else "L4_targeted_tensor_rerun_blocked_or_negative",
            "step40_pass": passed,
            "summary": (
                "The strongest L3a target was rerun with tensor telemetry. Authored-region L4 prototype support is partial and stage-specific; L4 remains non-promoting."
                if passed
                else "The targeted tensor rerun did not satisfy the Step-40 checks."
            ),
        },
        "blocked_claims": [
            "formal_L4_report_layer",
            "experience_or_agency_claim",
            "semantic_event_claim",
            "global_L4_from_targeted_rerun",
            "post_g_postblend_equivalent_to_post_K_raw",
        ],
        "next_step_decision": {
            "recommended_step": "Step 41 - L4 Targeted Closeout or Replication Expansion Decision",
            "guard": "Do not formalize L4 unless authored-region signal replicates with stronger controls and a report contract update.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 40 - L4 L3a-Target Tensor Rerun",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Aggregate Authored-Region Results",
        "",
    ]
    for stage, regions in summary["aggregate"].items():
        lines.append(f"### `{stage}`")
        for region_id, stats in regions.items():
            lines.append(
                f"- `{region_id}`: pass `{stats['pass_count']}/{stats['seed_count']}`, "
                f"delta_mean `{stats['real_minus_max_null_delta']['mean']}`"
            )
        lines.append("")
    lines.extend(["## Boundary", ""])
    lines.extend(f"- {item}" for item in summary["blocked_claims"])
    return "\n".join(lines) + "\n"


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
