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
STEP40_RUN_ROOT = ROOT / "outputs" / "p28" / "step40-l4-l3a-target-rerun-v1"
STEP44_RUN_ROOT = ROOT / "outputs" / "p28" / "step44-l2-tensor-candidate-rerun-v1"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step44_l2_tensor_refinement_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step44-l2-tensor-candidate-rerun-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step44_l2_tensor_refinement_summary.md"

TARGET_REGIONS = ["east_organelle_pressure_baffle", "east_organelle_moderate_membrane"]
ACTIVE_NULLS = {
    "east_organelle_pressure_baffle": ["west_organelle_pressure_baffle", "south_organelle_pressure_baffle"],
    "east_organelle_moderate_membrane": ["west_organelle_moderate_membrane", "south_organelle_moderate_membrane"],
}
STAGE_KEYS = {
    "post_K_raw": [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ],
    "post_K_raw::rb_term": [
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
LANDSCAPES = {
    "cell_3_stable_withtransit": ROOT / "configs" / "landscapes" / "cell-3-stable-withtransit.json",
    "cell_4_stable_withtransit": ROOT / "configs" / "landscapes" / "cell-4-stable-withtransit.json",
}


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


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


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _primitive_center(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]]) -> tuple[float, float]:
    center = primitive.get("center")
    if isinstance(center, list) and len(center) == 2:
        return float(center[0]), float(center[1])
    parent = primitive.get("parent")
    if isinstance(parent, str) and parent in by_name:
        return _primitive_center(by_name[parent], by_name)
    raise ValueError(f"{primitive.get('name')} has no reconstructable center")


def _ellipse_radius(
    x: np.ndarray,
    y: np.ndarray,
    center: tuple[float, float],
    *,
    anisotropy: float,
    orientation_deg: float,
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
    dist = _ellipse_radius(
        x,
        y,
        center,
        anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
        orientation_deg=float(primitive.get("orientation_deg", 0.0)),
    )
    kind = str(primitive.get("type"))
    if kind == "basin":
        return dist <= float(primitive["radius"])
    if kind == "ridge":
        return (dist >= float(primitive["inner_radius"])) & (dist <= float(primitive["outer_radius"]))
    raise ValueError(f"unsupported primitive type for L2 tensor mask: {kind}")


def _masks(alias_id: str, ny: int, nx: int) -> dict[str, np.ndarray]:
    landscape = _load_json(LANDSCAPES[alias_id])
    by_name = {
        str(item["name"]): item
        for item in landscape["primitives"]
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    x, y = _grid(ny, nx)
    names = sorted({*TARGET_REGIONS, *[name for names in ACTIVE_NULLS.values() for name in names]})
    return {name: _primitive_mask(by_name[name], by_name, x, y) for name in names}


def _steps(npz: np.lib.npyio.NpzFile, key: str) -> list[int]:
    return [int(item) for item in npz[f"{key}__steps"].tolist()]


def _load_tensor(npz: np.lib.npyio.NpzFile, keys: list[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[int]]:
    missing = [key for key in keys if key not in npz.files]
    missing += [f"{key}__steps" for key in keys if f"{key}__steps" not in npz.files]
    if missing:
        raise ValueError(f"missing tensor fields: {missing}")
    common = sorted(set(_steps(npz, keys[0])).intersection(*[set(_steps(npz, key)) for key in keys[1:]]))
    indices = []
    for key in keys:
        by_step = {step: idx for idx, step in enumerate(_steps(npz, key))}
        indices.append([by_step[step] for step in common])
    return (
        npz[keys[0]][indices[0]].astype(np.float64, copy=False),
        npz[keys[1]][indices[1]].astype(np.float64, copy=False),
        npz[keys[2]][indices[2]].astype(np.float64, copy=False),
        common,
    )


def _tensor_shape_metrics(xx: np.ndarray, xy: np.ndarray, yy: np.ndarray, mask2: np.ndarray) -> dict[str, float]:
    tr = xx + yy
    disc = np.sqrt(np.maximum((xx - yy) ** 2 + 4.0 * xy * xy, 0.0))
    lmax = (tr + disc) / 2.0
    lmin = (tr - disc) / 2.0
    strength = np.maximum(np.maximum(np.abs(lmax), np.abs(lmin)), 1e-12)
    eps = float(np.quantile(strength, 0.05))
    positive = lmin > eps
    negative = lmax < -eps
    indefinite = (lmin < -eps) & (lmax > eps)
    flat = ~(positive | negative | indefinite)
    anisotropy = np.abs(lmax - lmin) / (np.abs(lmax) + np.abs(lmin) + 1e-12)
    w = mask2[None, :, :]
    denom = float(np.sum(w) * xx.shape[0])
    if denom <= 0.0:
        raise ValueError("empty mask")
    return {
        "positive_definite_fraction": float(np.sum(positive * w) / denom),
        "negative_definite_fraction": float(np.sum(negative * w) / denom),
        "indefinite_fraction": float(np.sum(indefinite * w) / denom),
        "flat_or_weak_fraction": float(np.sum(flat * w) / denom),
        "nonflat_fraction": float(np.sum((~flat) * w) / denom),
        "det_negative_fraction": float(np.sum(((xx * yy - xy * xy) < 0.0) * w) / denom),
        "anisotropy_mean": float(np.sum(anisotropy * w) / denom),
        "strength_mean": float(np.sum(strength * w) / denom),
    }


def _active_max(rows: list[dict[str, float]], key: str) -> float:
    return max(float(row[key]) for row in rows)


def _row_pass(real: dict[str, float], active_rows: list[dict[str, float]]) -> bool:
    return (
        real["anisotropy_mean"] > _active_max(active_rows, "anisotropy_mean") + 0.02
        and real["nonflat_fraction"] > _active_max(active_rows, "nonflat_fraction") + 0.02
        and real["strength_mean"] > _active_max(active_rows, "strength_mean") + 0.003
    )


def _analyze_run(run: dict[str, Any]) -> dict[str, Any]:
    alias = str(run["alias_id"])
    field_dump = ROOT / run["field_dump"]
    with np.load(field_dump) as npz:
        xx0, _, _, _ = _load_tensor(npz, STAGE_KEYS["post_K_raw::rb_term"])
        masks = _masks(alias, xx0.shape[1], xx0.shape[2])
        stages: dict[str, Any] = {}
        for stage, keys in STAGE_KEYS.items():
            xx, xy, yy, steps = _load_tensor(npz, keys)
            stage_rows: dict[str, Any] = {}
            for target in TARGET_REGIONS:
                real = _tensor_shape_metrics(xx, xy, yy, masks[target])
                active_rows = [
                    {"region_id": active, **_tensor_shape_metrics(xx, xy, yy, masks[active])}
                    for active in ACTIVE_NULLS[target]
                ]
                stage_rows[target] = {
                    "real": real,
                    "active_nulls": active_rows,
                    "deltas_vs_active_max": {
                        "anisotropy": real["anisotropy_mean"] - _active_max(active_rows, "anisotropy_mean"),
                        "nonflat_fraction": real["nonflat_fraction"] - _active_max(active_rows, "nonflat_fraction"),
                        "indefinite_fraction": real["indefinite_fraction"] - _active_max(active_rows, "indefinite_fraction"),
                        "strength": real["strength_mean"] - _active_max(active_rows, "strength_mean"),
                    },
                    "passes_tensor_l2_refined_gate": _row_pass(real, active_rows),
                }
            stages[stage] = {"common_steps": steps, "regions": stage_rows}
    return {
        "run_id": run["run_id"],
        "alias_id": alias,
        "envelope_id": run["envelope_id"],
        "seed": int(run["seed"]),
        "field_dump": run["field_dump"],
        "field_dump_sha256": _sha256(field_dump),
        "stages": stages,
    }


def _stats(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"n": 0, "mean": None, "min": None, "max": None}
    arr = np.asarray(values, dtype=np.float64)
    return {"n": int(arr.size), "mean": float(arr.mean()), "min": float(arr.min()), "max": float(arr.max())}


def _group(rows: list[dict[str, Any]], stage: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key_name in ("alias_id", "envelope_id", "region_id"):
        values = sorted({str(row[key_name]) for row in rows})
        out[f"by_{key_name}"] = {}
        for value in values:
            subset = [row for row in rows if str(row[key_name]) == value]
            out[f"by_{key_name}"][value] = _aggregate_rows(subset)
    out["overall"] = _aggregate_rows(rows)
    out["stage"] = stage
    return out


def _aggregate_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(rows),
        "pass_count": sum(1 for row in rows if row["passes_tensor_l2_refined_gate"]),
        "anisotropy_delta": _stats([row["deltas_vs_active_max"]["anisotropy"] for row in rows]),
        "nonflat_fraction_delta": _stats([row["deltas_vs_active_max"]["nonflat_fraction"] for row in rows]),
        "indefinite_fraction_delta": _stats([row["deltas_vs_active_max"]["indefinite_fraction"] for row in rows]),
        "strength_delta": _stats([row["deltas_vs_active_max"]["strength"] for row in rows]),
        "real_anisotropy": _stats([row["real"]["anisotropy_mean"] for row in rows]),
        "real_nonflat_fraction": _stats([row["real"]["nonflat_fraction"] for row in rows]),
        "real_indefinite_fraction": _stats([row["real"]["indefinite_fraction"] for row in rows]),
        "real_strength": _stats([row["real"]["strength_mean"] for row in rows]),
    }


def _manifest_runs(path: Path) -> list[dict[str, Any]]:
    manifest = _load_json(path / "campaign_manifest.json")
    if not all(run.get("status") == "pass" for run in manifest["runs"]):
        raise SystemExit(f"campaign has non-pass runs: {path}")
    return sorted(manifest["runs"], key=lambda run: (str(run["alias_id"]), str(run["envelope_id"]), int(run["seed"])))


def build_summary() -> dict[str, Any]:
    source_runs = [
        *[
            {**run, "campaign_ref": _rel(STEP40_RUN_ROOT / "campaign_manifest.json"), "candidate_source": "existing_step40_cell4_E1"}
            for run in _manifest_runs(STEP40_RUN_ROOT)
        ],
        *[
            {**run, "campaign_ref": _rel(STEP44_RUN_ROOT / "campaign_manifest.json"), "candidate_source": "new_step44_cell3_E2"}
            for run in _manifest_runs(STEP44_RUN_ROOT)
        ],
    ]
    run_results = [_analyze_run(run) for run in source_runs]

    flat_rows: list[dict[str, Any]] = []
    for run in run_results:
        for stage, stage_payload in run["stages"].items():
            for region_id, region_payload in stage_payload["regions"].items():
                flat_rows.append(
                    {
                        "alias_id": run["alias_id"],
                        "envelope_id": run["envelope_id"],
                        "seed": run["seed"],
                        "region_id": region_id,
                        "stage": stage,
                        **region_payload,
                    }
                )

    by_stage = {
        stage: _group([row for row in flat_rows if row["stage"] == stage], stage)
        for stage in STAGE_KEYS
    }
    rb = by_stage["post_K_raw::rb_term"]["overall"]
    post_k = by_stage["post_K_raw"]["overall"]
    post_g = by_stage["post_g_postblend"]["overall"]
    checks = {
        "new_cuda_panel_completed": len([run for run in source_runs if run["candidate_source"] == "new_step44_cell3_E2"]) == 3,
        "existing_step40_tensor_panel_consumed": len([run for run in source_runs if run["candidate_source"] == "existing_step40_cell4_E1"]) == 3,
        "rb_term_all_rows_pass_tensor_l2_gate": rb["pass_count"] == rb["n"],
        "post_K_raw_kept_supporting_context_only": post_k["pass_count"] < rb["pass_count"],
        "post_g_postblend_not_promoted": post_g["pass_count"] < rb["pass_count"],
    }
    step44_pass = all(checks.values())
    return {
        "schema_id": "p28_step44_l2_tensor_refinement_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_44",
        "generated_at_utc": _now(),
        "purpose": "Test whether selected L2 candidates improve when rerun/consumed with 28C operator tensor metrics.",
        "source_refs": {
            "existing_step40_cell4_E1_manifest": _rel(STEP40_RUN_ROOT / "campaign_manifest.json"),
            "new_step44_cell3_E2_manifest": _rel(STEP44_RUN_ROOT / "campaign_manifest.json"),
            "step30_l2_refinement": "experiments/configs/p28_step30_indefinite_class_refinement_summary_v1.json",
            "step42_l4rb": "experiments/configs/p28_step42_l4rb_report_layer_decision_v1.json",
        },
        "candidate_selection": {
            "selected_alias_envelopes": [
                "cell_4_stable_withtransit / E1_p21e_dt_drop_adaptive_homeostat_i3",
                "cell_3_stable_withtransit / E2_adaptive_i3_homeostat_off",
            ],
            "selected_regions": TARGET_REGIONS,
            "active_null_regions": ACTIVE_NULLS,
            "reason": "intersection of Step-30 L2 partial signal, Step-21 geometry-stable candidates, and Step-42 L4rb tensor support",
        },
        "tensor_l2_refined_gate": {
            "stage_primary": "post_K_raw::rb_term",
            "neutral_semantics": "tensor-shape fractions only; no basin/ridge/saddle names",
            "pass_rule": "real anisotropy beats active max by >0.02, real nonflat fraction beats active max by >0.02, and real strength beats active max by >0.003",
            "active_null_authority": "west/south same-component organelle regions",
        },
        "checks": checks,
        "by_stage": by_stage,
        "runs": run_results,
        "verdict": {
            "status": "L2_tensor_refined_selected_region_candidate"
            if step44_pass
            else "L2_tensor_refinement_remains_exploratory",
            "step44_pass": step44_pass,
            "summary": (
                "Selected L2 candidates improve under 28C tensor metrics: post_K_raw::rb_term separates target east organelle regions from active west/south organelle nulls across the selected panels. "
                "This supports a narrow tensor-refined neutral L2t candidate, not broad post_K_raw/postblend L2 and not semantic L2 curvature classes."
                if step44_pass
                else "Tensor metrics did not satisfy the selected L2 refinement gate; L2 remains exploratory."
            ),
        },
        "blocked_claims": [
            "semantic_L2_basin_ridge_saddle_classes",
            "global_L2_from_selected_tensor_regions",
            "experience_or_agency_from_L2_tensor_refinement",
            "spark_or_collapse_from_L2_tensor_refinement",
            "post_g_postblend_L2_promotion",
        ],
        "next_step_decision": {
            "recommended_step": "Step 45 - L2t Optional Tensor-Refined Report Layer Decision"
            if step44_pass
            else "Return to L2 candidate selection or keep L2 exploratory",
            "guard": "Any promotion must be named L2t/tensor-refined neutral L2 and must continue blocking semantic curvature names.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 44 - L2 Tensor Refinement",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Primary Stage",
        "",
    ]
    rb = summary["by_stage"]["post_K_raw::rb_term"]
    lines.append(f"- overall pass: `{rb['overall']['pass_count']}/{rb['overall']['n']}`")
    for region, stats in rb["by_region_id"].items():
        lines.append(
            f"- `{region}`: pass `{stats['pass_count']}/{stats['n']}`, "
            f"anisotropy delta mean `{stats['anisotropy_delta']['mean']}`, "
            f"nonflat delta mean `{stats['nonflat_fraction_delta']['mean']}`"
        )
    lines.extend(["", "## Boundary", ""])
    lines.extend(f"- {item}" for item in summary["blocked_claims"])
    return "\n".join(lines) + "\n"


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
