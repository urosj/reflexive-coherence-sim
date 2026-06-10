#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP38_PATH = ROOT / "experiments" / "configs" / "p28_step38_l4_analyzer_prototype_summary_v1.json"
P28C_SMOKE_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step39_l4_prototype_validation_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step39-l4-prototype-validation-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step39_l4_prototype_validation_summary.md"

JX_KEY = "post_J_postclamp__Jx_field"
JY_KEY = "post_J_postclamp__Jy_field"

TENSOR_STAGES = {
    "post_K_raw": [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ],
    "post_g_postblend": [
        "post_g_postblend__g_xx_field",
        "post_g_postblend__g_xy_field",
        "post_g_postblend__g_yy_field",
    ],
    "post_K_raw__rb_term": [
        "post_K_raw__rb_term_xx_field",
        "post_K_raw__rb_term_xy_field",
        "post_K_raw__rb_term_yy_field",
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


def _load_aligned(
    npz: np.lib.npyio.NpzFile,
    tensor_keys: list[str],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int]]:
    required = [JX_KEY, JY_KEY, *tensor_keys]
    missing = [key for key in required if key not in npz.files]
    missing += [f"{key}__steps" for key in [JX_KEY, *tensor_keys] if f"{key}__steps" not in npz.files]
    if missing:
        raise ValueError(f"missing required L4 validation fields: {missing}")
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


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0
    return float(np.sum(values * weights) / total)


def _quadratic_alignment(
    jx: np.ndarray,
    jy: np.ndarray,
    xx: np.ndarray,
    xy: np.ndarray,
    yy: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    j_sq = jx * jx + jy * jy
    frob = np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy)
    q = jx * (xx * jx + xy * jy) + jy * (xy * jx + yy * jy)
    align = q / (j_sq * frob + 1e-12)
    weights = np.sqrt(j_sq)
    finite = np.isfinite(align) & np.isfinite(weights) & np.isfinite(frob)
    return align, np.where(finite, weights, 0.0), finite


def _anisotropy(xx: np.ndarray, xy: np.ndarray, yy: np.ndarray) -> np.ndarray:
    trace_half = 0.5 * (xx + yy)
    delta = np.sqrt(((xx - yy) * 0.5) ** 2 + xy * xy)
    lam_hi = trace_half + delta
    lam_lo = trace_half - delta
    return np.clip(np.abs(lam_hi - lam_lo) / (np.abs(lam_hi) + np.abs(lam_lo) + 1e-12), 0.0, 1.0)


def _region_masks(jx: np.ndarray, jy: np.ndarray, xx: np.ndarray, xy: np.ndarray, yy: np.ndarray) -> dict[str, np.ndarray]:
    _, ny, nx = jx.shape
    y = np.arange(ny)[:, None]
    x = np.arange(nx)[None, :]
    j_mag_mean = np.mean(np.sqrt(jx * jx + jy * jy), axis=0)
    anis_mean = np.mean(_anisotropy(xx, xy, yy), axis=0)
    tensor_norm = np.mean(np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy), axis=0)
    return {
        "whole_field": np.ones((ny, nx), dtype=bool),
        "high_flux_support_q75": j_mag_mean >= float(np.quantile(j_mag_mean, 0.75)),
        "high_tensor_anisotropy_q75": anis_mean >= float(np.quantile(anis_mean, 0.75)),
        "high_tensor_norm_q75": tensor_norm >= float(np.quantile(tensor_norm, 0.75)),
        "northwest_quadrant": (y < ny // 2) & (x < nx // 2),
        "northeast_quadrant": (y < ny // 2) & (x >= nx // 2),
        "southwest_quadrant": (y >= ny // 2) & (x < nx // 2),
        "southeast_quadrant": (y >= ny // 2) & (x >= nx // 2),
    }


def _roll_spatial(arr: np.ndarray) -> np.ndarray:
    return np.roll(np.roll(arr, arr.shape[1] // 4, axis=1), arr.shape[2] // 4, axis=2)


def _region_result(
    *,
    region_id: str,
    mask2: np.ndarray,
    jx: np.ndarray,
    jy: np.ndarray,
    xx: np.ndarray,
    xy: np.ndarray,
    yy: np.ndarray,
) -> dict[str, Any]:
    mask = mask2[None, :, :]
    real, weights, finite = _quadratic_alignment(jx, jy, xx, xy, yy)
    rotated, _, _ = _quadratic_alignment(-jy, jx, xx, xy, yy)
    spatial, _, _ = _quadratic_alignment(_roll_spatial(jx), _roll_spatial(jy), xx, xy, yy)
    step, _, _ = _quadratic_alignment(np.roll(jx, 1, axis=0), np.roll(jy, 1, axis=0), xx, xy, yy)
    sign_flip, _, _ = _quadratic_alignment(-jx, -jy, xx, xy, yy)
    region_weights = weights * mask
    nulls = {
        "rotated_flux": _weighted_mean(rotated, region_weights),
        "spatial_roll_flux": _weighted_mean(spatial, region_weights),
        "step_roll_flux": _weighted_mean(step, region_weights),
    }
    real_mean = _weighted_mean(real, region_weights)
    max_null = max(nulls.values())
    return {
        "region_id": region_id,
        "mask_area_pixels": int(np.sum(mask2)),
        "finite_fraction": float(np.sum(finite * mask) / (finite.shape[0] * np.sum(mask2))),
        "real_alignment_mean": real_mean,
        "null_alignment_means": nulls,
        "max_null_alignment_mean": max_null,
        "real_minus_max_null_delta": float(real_mean - max_null),
        "real_minus_rotated_null_delta": float(real_mean - nulls["rotated_flux"]),
        "sign_flip_invariance_error": abs(real_mean - _weighted_mean(sign_flip, region_weights)),
        "passes_first_controls": bool(real_mean > max_null + 0.02),
    }


def _stage_validation(npz: np.lib.npyio.NpzFile, stage: str, tensor_keys: list[str]) -> dict[str, Any]:
    jx, jy, xx, xy, yy, steps = _load_aligned(npz, tensor_keys)
    masks = _region_masks(jx, jy, xx, xy, yy)
    regions = {
        region_id: _region_result(
            region_id=region_id,
            mask2=mask,
            jx=jx,
            jy=jy,
            xx=xx,
            xy=xy,
            yy=yy,
        )
        for region_id, mask in masks.items()
    }
    return {
        "stage": stage,
        "tensor_field_keys": tensor_keys,
        "common_steps": steps,
        "region_count": len(regions),
        "passing_region_count": sum(1 for item in regions.values() if item["passes_first_controls"]),
        "regions": regions,
    }


def build_summary() -> dict[str, Any]:
    step38 = _load_json(STEP38_PATH)
    smoke = _load_json(P28C_SMOKE_PATH)
    field_dump = ROOT / smoke["default_on_smoke"]["field_dump_ref"]
    with np.load(field_dump) as npz:
        stage_results = {
            stage: _stage_validation(npz, stage, keys)
            for stage, keys in TENSOR_STAGES.items()
        }
    post_k = stage_results["post_K_raw"]
    post_g = stage_results["post_g_postblend"]
    rb = stage_results["post_K_raw__rb_term"]
    checks = {
        "step38_prototype_available": step38["verdict"]["status"]
        == "L4_operator_alignment_prototype_computed_non_promoting",
        "post_K_raw_validated_regions_present": post_k["passing_region_count"] > 0,
        "rb_term_validated_regions_present": rb["passing_region_count"] > 0,
        "post_g_postblend_not_promoted_by_controls": post_g["passing_region_count"] < post_k["passing_region_count"],
        "sign_flip_invariance_holds": all(
            region["sign_flip_invariance_error"] < 1e-10
            for stage in stage_results.values()
            for region in stage["regions"].values()
        ),
        "report_layer_not_promoted": True,
        "single_dump_replication_blocked": True,
    }
    validated = all(checks.values())
    return {
        "schema_id": "p28_step39_l4_prototype_validation_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_39",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Validate and regionalize the Step-38 non-promoting L4 prototype against first-pass controls.",
        "source_refs": {
            "step38_l4_analyzer_prototype": _rel(STEP38_PATH),
            "p28c_operator_tensor_smoke": _rel(P28C_SMOKE_PATH),
            "field_dump": _rel(field_dump),
        },
        "input_hashes": {
            "field_dump": _sha256(field_dump),
            "step38_l4_analyzer_prototype": _sha256(STEP38_PATH),
        },
        "validation_policy": {
            "controls": ["rotated_flux", "spatial_roll_flux", "step_roll_flux", "sign_flip_invariance"],
            "regions": [
                "whole_field",
                "high_flux_support_q75",
                "high_tensor_anisotropy_q75",
                "high_tensor_norm_q75",
                "quadrants",
            ],
            "pass_rule": "real alignment must exceed the maximum null alignment by > 0.02",
            "replication_status": "blocked_single_28c_smoke_dump_only",
        },
        "checks": checks,
        "stage_validation": stage_results,
        "validated_findings": {
            "post_K_raw": {
                "passing_region_count": post_k["passing_region_count"],
                "whole_field_delta_vs_max_null": post_k["regions"]["whole_field"]["real_minus_max_null_delta"],
                "status": "stage_specific_first_controls_positive"
                if post_k["passing_region_count"] > 0
                else "not_validated",
            },
            "post_K_raw__rb_term": {
                "passing_region_count": rb["passing_region_count"],
                "whole_field_delta_vs_max_null": rb["regions"]["whole_field"]["real_minus_max_null_delta"],
                "status": "candidate_directional_contribution_survives_first_controls"
                if rb["passing_region_count"] > 0
                else "not_validated",
            },
            "post_g_postblend": {
                "passing_region_count": post_g["passing_region_count"],
                "whole_field_delta_vs_max_null": post_g["regions"]["whole_field"]["real_minus_max_null_delta"],
                "status": "not_promoted_metric_stage_weak_or_null_competitive",
            },
        },
        "prototype_interpretation": {
            "allowed": [
                "post_K_raw has first-pass stage-specific L4 prototype signal in this smoke dump",
                "rb_term remains a candidate directional contribution under first-pass controls",
                "post_g_postblend should remain separate and not be treated as equivalent to post_K_raw",
            ],
            "not_allowed": [
                "formal_L4_report_layer",
                "replicated_L4_from_single_dump",
                "regional_L4_claim_for_authored_L1r_regions",
                "experience_or_agency_claim",
                "semantic_event_claim",
            ],
        },
        "verdict": {
            "status": "L4_stage_specific_signal_survives_first_controls_prototype_only"
            if validated
            else "L4_prototype_validation_inconclusive_or_blocked",
            "step39_pass": validated,
            "summary": (
                "The Step-38 post_K_raw signal survives first-pass null controls in selected derived regions, and rb_term remains the strongest candidate contribution. "
                "The result remains prototype-only because it uses a single smoke dump and non-authored derived regions."
                if validated
                else "The Step-38 prototype did not survive one or more first-pass validation controls."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 40 - L4 Replication Run Design or Return to L2",
            "guard": "Do not formalize L4 until replicated tensor dumps and authored/landscape regional masks are available.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 39 - L4 Prototype Validation and Regionalization",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Validated Findings",
        "",
    ]
    for key, value in summary["validated_findings"].items():
        lines.append(f"- `{key}`: `{value['status']}`, passing regions `{value['passing_region_count']}`, whole-field delta `{value['whole_field_delta_vs_max_null']:.6f}`")
    lines.extend(["", "## Boundary", ""])
    lines.extend(f"- {item}" for item in summary["prototype_interpretation"]["not_allowed"])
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
