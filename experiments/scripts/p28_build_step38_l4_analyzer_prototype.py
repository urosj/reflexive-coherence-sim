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
STEP37_PATH = ROOT / "experiments" / "configs" / "p28_step37_l4_tensor_telemetry_reopen_summary_v1.json"
P28C_SMOKE_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step38_l4_analyzer_prototype_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step38-l4-analyzer-prototype-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step38_l4_analyzer_prototype_summary.md"

JX_KEY = "post_J_postclamp__Jx_field"
JY_KEY = "post_J_postclamp__Jy_field"

STAGES = {
    "post_K_raw": {
        "field_keys": [
            "post_K_raw__K_raw_xx_field",
            "post_K_raw__K_raw_xy_field",
            "post_K_raw__K_raw_yy_field",
        ],
        "tensor_semantics": "raw operator tensor before regularization/postblend",
    },
    "post_g_postblend": {
        "field_keys": [
            "post_g_postblend__g_xx_field",
            "post_g_postblend__g_xy_field",
            "post_g_postblend__g_yy_field",
        ],
        "tensor_semantics": "metric tensor after postblend stage",
    },
}

K_TERMS = {
    "grad_term": [
        "post_K_raw__grad_term_xx_field",
        "post_K_raw__grad_term_xy_field",
        "post_K_raw__grad_term_yy_field",
    ],
    "rb_term": [
        "post_K_raw__rb_term_xx_field",
        "post_K_raw__rb_term_xy_field",
        "post_K_raw__rb_term_yy_field",
    ],
    "id_term": [
        "post_K_raw__id_term_xx_field",
        "post_K_raw__id_term_xy_field",
        "post_K_raw__id_term_yy_field",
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


def _load_aligned_tensor(
    npz: np.lib.npyio.NpzFile,
    *,
    tensor_keys: list[str],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int]]:
    missing = [key for key in [JX_KEY, JY_KEY, *tensor_keys] if key not in npz.files]
    missing += [f"{key}__steps" for key in [JX_KEY, *tensor_keys] if f"{key}__steps" not in npz.files]
    if missing:
        raise ValueError(f"missing required fields for L4 prototype: {missing}")
    j_steps = _steps(npz, JX_KEY)
    step_sets = [set(j_steps)]
    for key in tensor_keys:
        step_sets.append(set(_steps(npz, key)))
    common = sorted(set.intersection(*step_sets))
    if not common:
        raise ValueError(f"empty step intersection for tensor keys: {tensor_keys}")
    j_index = _first_index_by_step(j_steps)
    tensor_indices = [{step: idx for idx, step in enumerate(_steps(npz, key))} for key in tensor_keys]
    j_idx = [j_index[step] for step in common]
    t_idx = [[mapping[step] for step in common] for mapping in tensor_indices]
    jx = npz[JX_KEY][j_idx].astype(np.float64, copy=False)
    jy = npz[JY_KEY][j_idx].astype(np.float64, copy=False)
    xx = npz[tensor_keys[0]][t_idx[0]].astype(np.float64, copy=False)
    xy = npz[tensor_keys[1]][t_idx[1]].astype(np.float64, copy=False)
    yy = npz[tensor_keys[2]][t_idx[2]].astype(np.float64, copy=False)
    shapes = {arr.shape for arr in (jx, jy, xx, xy, yy)}
    if len(shapes) != 1:
        raise ValueError(f"inconsistent aligned shapes: {sorted(map(str, shapes))}")
    return jx, jy, xx, xy, yy, common


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0
    return float(np.sum(values * weights) / total)


def _weighted_std(values: np.ndarray, weights: np.ndarray, mean: float) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0
    return float(math.sqrt(max(float(np.sum(((values - mean) ** 2) * weights) / total), 0.0)))


def _eig_axis_alignment(jx: np.ndarray, jy: np.ndarray, xx: np.ndarray, xy: np.ndarray, yy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    trace_half = 0.5 * (xx + yy)
    delta = np.sqrt(((xx - yy) * 0.5) ** 2 + xy * xy)
    lam_hi = trace_half + delta
    lam_lo = trace_half - delta
    use_hi = np.abs(lam_hi) >= np.abs(lam_lo)
    lam_dom = np.where(use_hi, lam_hi, lam_lo)
    vx = xy
    vy = lam_dom - xx
    norm = np.sqrt(vx * vx + vy * vy)
    fallback = norm < 1e-12
    vx = np.where(fallback, 1.0, vx / (norm + 1e-12))
    vy = np.where(fallback, 0.0, vy / (norm + 1e-12))
    j_sq = jx * jx + jy * jy
    axis = ((jx * vx + jy * vy) ** 2) / (j_sq + 1e-12)
    anisotropy = np.clip(np.abs(lam_hi - lam_lo) / (np.abs(lam_hi) + np.abs(lam_lo) + 1e-12), 0.0, 1.0)
    return axis, anisotropy


def _stage_metrics(
    npz: np.lib.npyio.NpzFile,
    *,
    stage: str,
    tensor_keys: list[str],
    semantics: str,
) -> dict[str, Any]:
    jx, jy, xx, xy, yy, common = _load_aligned_tensor(npz, tensor_keys=tensor_keys)
    j_sq = jx * jx + jy * jy
    j_mag = np.sqrt(j_sq)
    frob = np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy)
    q_real = jx * (xx * jx + xy * jy) + jy * (xy * jx + yy * jy)
    rjx = -jy
    rjy = jx
    q_rot = rjx * (xx * rjx + xy * rjy) + rjy * (xy * rjx + yy * rjy)
    denom = j_sq * frob + 1e-12
    align = q_real / denom
    null_align = q_rot / denom
    delta = align - null_align
    axis_align, anisotropy = _eig_axis_alignment(jx, jy, xx, xy, yy)
    finite = np.isfinite(align) & np.isfinite(null_align) & np.isfinite(axis_align) & np.isfinite(anisotropy)
    weights = np.where(finite, j_mag, 0.0)
    align_mean = _weighted_mean(align, weights)
    null_mean = _weighted_mean(null_align, weights)
    delta_mean = _weighted_mean(delta, weights)
    axis_mean = _weighted_mean(axis_align, weights)
    anisotropy_mean = _weighted_mean(anisotropy, weights)
    return {
        "stage": stage,
        "tensor_semantics": semantics,
        "tensor_field_keys": tensor_keys,
        "common_steps": common,
        "field_shape": [int(v) for v in jx.shape],
        "finite_fraction": float(np.sum(finite) / finite.size),
        "weight_integral_mean": float(np.mean(np.sum(j_mag, axis=(1, 2)))),
        "quadratic_alignment_mean": align_mean,
        "quadratic_alignment_std": _weighted_std(align, weights, align_mean),
        "rotated_flux_null_alignment_mean": null_mean,
        "real_minus_rotated_null_delta": delta_mean,
        "dominant_axis_alignment_mean": axis_mean,
        "tensor_anisotropy_mean": anisotropy_mean,
        "prototype_metric_formula": "A_T = (J^T T J) / (|J|^2 ||T||_F + eps); rotated null uses J_rot=(-Jy,Jx)",
        "claim_scope": "whole_field_stage_level_non_promoting_prototype",
    }


def build_summary() -> dict[str, Any]:
    step37 = _load_json(STEP37_PATH)
    smoke = _load_json(P28C_SMOKE_PATH)
    field_dump = ROOT / smoke["default_on_smoke"]["field_dump_ref"]
    with np.load(field_dump) as npz:
        stage_metrics = {
            stage: _stage_metrics(
                npz,
                stage=stage,
                tensor_keys=config["field_keys"],
                semantics=config["tensor_semantics"],
            )
            for stage, config in STAGES.items()
        }
        term_metrics = {
            term: _stage_metrics(
                npz,
                stage=f"post_K_raw::{term}",
                tensor_keys=keys,
                semantics=f"raw-K contribution tensor: {term}",
            )
            for term, keys in K_TERMS.items()
        }
    checks = {
        "step37_reopen_allows_prototype": step37["verdict"]["status"]
        == "L4_reopened_for_non_promoting_analyzer_prototype",
        "field_dump_exists": field_dump.exists(),
        "post_K_raw_computed": "post_K_raw" in stage_metrics,
        "post_g_postblend_computed": "post_g_postblend" in stage_metrics,
        "all_stage_metrics_finite": all(item["finite_fraction"] == 1.0 for item in stage_metrics.values()),
        "term_decomposition_computed": set(term_metrics) == {"grad_term", "rb_term", "id_term"},
        "report_layer_not_promoted": True,
    }
    pass_status = all(checks.values())
    return {
        "schema_id": "p28_step38_l4_analyzer_prototype_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_38",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Build a non-promoting prototype analyzer for L4 operator/induced-geometry alignment from 28C tensor telemetry.",
        "source_refs": {
            "step37_l4_tensor_telemetry_reopen": _rel(STEP37_PATH),
            "p28c_operator_tensor_smoke": _rel(P28C_SMOKE_PATH),
            "field_dump": _rel(field_dump),
        },
        "input_hashes": {
            "field_dump": _sha256(field_dump),
            "step37_l4_tensor_telemetry_reopen": _sha256(STEP37_PATH),
        },
        "checks": checks,
        "tensor_coordinate_convention": {
            "basis": "grid_xy",
            "component_order": ["xx", "xy", "yy"],
            "symmetry_assumed": True,
            "tensor_form": "[[xx, xy], [xy, yy]]",
        },
        "stage_metrics": stage_metrics,
        "raw_K_term_metrics": term_metrics,
        "prototype_interpretation": {
            "allowed": [
                "whole-field stage-level operator-alignment readback from 28C tensor telemetry",
                "post_K_raw and post_g_postblend comparison as distinct tensor stages",
                "rotated-flux null comparison as a first directional control",
            ],
            "not_allowed": [
                "L4 report-layer emission",
                "experience or agency claim",
                "semantic event claim",
                "retrofitting L4 to pre-28C trace-only artifacts",
                "equating post_K_raw with post_g_postblend",
            ],
        },
        "verdict": {
            "status": "L4_operator_alignment_prototype_computed_non_promoting"
            if pass_status
            else "L4_operator_alignment_prototype_blocked",
            "step38_pass": pass_status,
            "summary": (
                "A non-promoting L4 prototype analyzer computed whole-field operator-alignment metrics from 28C tensor telemetry. "
                "The result remains outside the formal report layer until validation, regionalization, and contract gates are added."
                if pass_status
                else "L4 prototype analyzer failed one or more input/provenance checks."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 39 - L4 Prototype Validation and Regionalization Decision",
            "guard": "Do not update the formal P28 report layer until prototype metrics are validated against nulls, stages, and regions.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 38 - L4 Analyzer Prototype",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Stage Metrics",
        "",
    ]
    for stage, metrics in summary["stage_metrics"].items():
        lines.extend(
            [
                f"### `{stage}`",
                "",
                f"- `quadratic_alignment_mean`: `{metrics['quadratic_alignment_mean']:.6f}`",
                f"- `rotated_flux_null_alignment_mean`: `{metrics['rotated_flux_null_alignment_mean']:.6f}`",
                f"- `real_minus_rotated_null_delta`: `{metrics['real_minus_rotated_null_delta']:.6f}`",
                f"- `dominant_axis_alignment_mean`: `{metrics['dominant_axis_alignment_mean']:.6f}`",
                f"- `tensor_anisotropy_mean`: `{metrics['tensor_anisotropy_mean']:.6f}`",
                "",
            ]
        )
    lines.extend(["## Boundary", ""])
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
