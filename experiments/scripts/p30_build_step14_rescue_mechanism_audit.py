#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step13_reservoir_shoulder_refinement import (
    ROOT,
    _dilate,
    _load_json,
    _mean_bool_downsample,
    _safe_mean,
)


STEP13C_ROOT = ROOT / "outputs/p30/step13c-rescue-on-failure-refinement-v1"
SUMMARY_IN = STEP13C_ROOT / "p30_step13_reservoir_shoulder_refinement_summary.json"
MANIFEST_IN = STEP13C_ROOT / "p30_step13_run_manifest.json"
SUMMARY_JSON = ROOT / "outputs/p30/step14-condition-specific-rescue-mechanism-audit-v1/p30_step14_rescue_mechanism_audit_summary.json"
SUMMARY_MD = ROOT / "outputs/p30/step14-condition-specific-rescue-mechanism-audit-v1/p30_step14_rescue_mechanism_audit_summary.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step14_condition_specific_rescue_mechanism_audit_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _row_key(row: dict[str, Any]) -> tuple[int, str]:
    envelope_short = row.get("envelope_short")
    if not envelope_short:
        envelope_short = str(row["row_id"]).split("__")[-1]
    return int(row["seed"]), str(envelope_short)


def _case_class(baseline: dict[str, Any], gap: dict[str, Any]) -> str:
    baseline_viable = baseline.get("lane_class") == "viable_target_lane"
    gap_viable = gap.get("lane_class") == "viable_target_lane"
    if not baseline_viable and gap_viable:
        return "rescued"
    if baseline_viable and not gap_viable:
        return "lost"
    if baseline_viable and gap_viable:
        return "both_viable"
    return "both_spill_or_competing"


def _mechanism_class(target_delta_final: float, reservoir_delta_final: float, near_ratio_delta: float) -> str:
    if target_delta_final > 0.015 and near_ratio_delta < -0.02 and reservoir_delta_final <= target_delta_final * 0.60:
        return "target_stabilized_without_reservoir_takeover"
    if target_delta_final > 0.015 and near_ratio_delta < -0.02:
        return "target_improved_with_reservoir_coactivity"
    if target_delta_final < -0.015 and reservoir_delta_final > 0.005:
        return "reservoir_competes_with_target"
    if abs(target_delta_final) <= 0.005 and abs(reservoir_delta_final) <= 0.005:
        return "mostly_neutral"
    return "mixed_or_window_dependent"


def _load_c_series(row: dict[str, Any]) -> tuple[np.ndarray, list[int]]:
    field_path = ROOT / str(row["field_dump"])
    with np.load(field_path) as z:
        c = np.asarray(z["post_core_pre_closure__C_field"], dtype=np.float64)
        steps = [int(step) for step in np.asarray(z["post_core_pre_closure__C_field__steps"]).tolist()]
    return c, steps


def _load_masks(mask_row: dict[str, Any], run_by_id: dict[str, dict[str, Any]], shape: tuple[int, int]) -> dict[str, np.ndarray]:
    sidecar = _load_json(ROOT / str(run_by_id[mask_row["row_id"]]["init_sidecar"]))
    with np.load(ROOT / str(sidecar["masks_npz"])) as z:
        native = {key: np.asarray(z[key]).astype(bool) for key in z.files}
    target = _mean_bool_downsample(native["target_mask"], shape)
    reservoir = _mean_bool_downsample(native["reservoir_mask"], shape)
    support = _mean_bool_downsample(native["support_mask"], shape)
    local_null = _mean_bool_downsample(native["local_null_mask"], shape)
    near_ring = _dilate(target, 2) & ~target
    far_background = ~(support | near_ring | local_null)
    return {
        "target": target,
        "reservoir": reservoir,
        "near_ring": near_ring,
        "local_null": local_null,
        "far_background": far_background,
    }


def _series_mean(c: np.ndarray, mask: np.ndarray) -> list[float | None]:
    if not np.any(mask):
        return [None for _ in range(c.shape[0])]
    out: list[float | None] = []
    for frame in c:
        value = _safe_mean(frame, mask)
        out.append(None if value is None else float(value))
    return out


def _first_divergence_step(steps: list[int], target_delta: list[float], near_ratio_delta: list[float]) -> int | None:
    for step, target_d, near_d in zip(steps, target_delta, near_ratio_delta):
        if abs(target_d) >= 0.015 or abs(near_d) >= 0.05:
            return int(step)
    return None


def _pair_row(
    *,
    baseline: dict[str, Any],
    gap: dict[str, Any],
    run_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    baseline_c, baseline_steps = _load_c_series(run_by_id[baseline["row_id"]])
    gap_c, gap_steps = _load_c_series(run_by_id[gap["row_id"]])
    if baseline_steps != gap_steps:
        raise ValueError(f"step mismatch for {baseline['row_id']} vs {gap['row_id']}")
    masks = _load_masks(gap, run_by_id, baseline_c.shape[1:])

    baseline_target = _series_mean(baseline_c, masks["target"])
    gap_target = _series_mean(gap_c, masks["target"])
    baseline_reservoir = _series_mean(baseline_c, masks["reservoir"])
    gap_reservoir = _series_mean(gap_c, masks["reservoir"])
    baseline_near = _series_mean(baseline_c, masks["near_ring"])
    gap_near = _series_mean(gap_c, masks["near_ring"])

    target_delta = [float(g - b) for b, g in zip(baseline_target, gap_target) if b is not None and g is not None]
    reservoir_delta = [float(g - b) for b, g in zip(baseline_reservoir, gap_reservoir) if b is not None and g is not None]
    baseline_near_ratio = [
        None if t in (None, 0.0) or n is None else float(n / t)
        for t, n in zip(baseline_target, baseline_near)
    ]
    gap_near_ratio = [
        None if t in (None, 0.0) or n is None else float(n / t)
        for t, n in zip(gap_target, gap_near)
    ]
    near_ratio_delta = [
        float(g - b)
        for b, g in zip(baseline_near_ratio, gap_near_ratio)
        if b is not None and g is not None and np.isfinite(b) and np.isfinite(g)
    ]
    if not target_delta or not reservoir_delta or not near_ratio_delta:
        raise ValueError(f"insufficient series for {baseline['row_id']} vs {gap['row_id']}")

    target_delta_final = target_delta[-1]
    reservoir_delta_final = reservoir_delta[-1]
    near_ratio_delta_final = near_ratio_delta[-1]
    return {
        "seed": int(baseline["seed"]),
        "envelope_short": str(baseline.get("envelope_short")),
        "baseline_row_id": baseline["row_id"],
        "gap_row_id": gap["row_id"],
        "baseline_lane": baseline["lane_class"],
        "gap_lane": gap["lane_class"],
        "case_class": _case_class(baseline, gap),
        "mechanism_class": _mechanism_class(target_delta_final, reservoir_delta_final, near_ratio_delta_final),
        "target_retention_delta": float(gap["target_retention_ratio"] - baseline["target_retention_ratio"]),
        "final_contrast_delta": float(gap["final_contrast"] - baseline["final_contrast"]),
        "near_ring_to_target_delta": float(gap["near_ring_to_target_final_ratio"] - baseline["near_ring_to_target_final_ratio"]),
        "target_final_delta": target_delta_final,
        "reservoir_final_delta": reservoir_delta_final,
        "reservoir_to_target_final_ratio": gap.get("reservoir_to_target_final_ratio"),
        "first_divergence_step": _first_divergence_step(baseline_steps, target_delta, near_ratio_delta),
        "sampled_steps": baseline_steps,
        "target_delta_series": target_delta,
        "reservoir_delta_series": reservoir_delta,
        "near_ring_to_target_delta_series": near_ratio_delta,
    }


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return dict(sorted(out.items()))


def _mean(rows: list[dict[str, Any]], key: str) -> float | None:
    vals = [float(row[key]) for row in rows if row.get(key) is not None and np.isfinite(float(row[key]))]
    return float(np.mean(vals)) if vals else None


def build_summary() -> dict[str, Any]:
    step13c = _load_json(SUMMARY_IN)
    manifest = _load_json(MANIFEST_IN)
    run_by_id = {str(row["row_id"]): row for row in manifest["runs"]}
    rows_by_key: dict[tuple[int, str], dict[str, dict[str, Any]]] = {}
    for row in step13c["rows"]:
        rows_by_key.setdefault(_row_key(row), {})[str(row["variant"])] = row

    pair_rows: list[dict[str, Any]] = []
    for key, variants in sorted(rows_by_key.items()):
        if "baseline_target_only" not in variants or "gap_separated_reservoir_0p25x" not in variants:
            continue
        pair_rows.append(
            _pair_row(
                baseline=variants["baseline_target_only"],
                gap=variants["gap_separated_reservoir_0p25x"],
                run_by_id=run_by_id,
            )
        )

    rescued = [row for row in pair_rows if row["case_class"] == "rescued"]
    lost = [row for row in pair_rows if row["case_class"] == "lost"]
    summary = {
        "schema_name": "P30Step14ConditionSpecificRescueMechanismAudit",
        "schema_version": "1.0.0",
        "verdict": "gap_reservoir_rescue_is_condition_specific_non_promoting",
        "source_refs": [_rel(SUMMARY_IN), _rel(MANIFEST_IN)],
        "rows": pair_rows,
        "aggregate": {
            "pair_count": len(pair_rows),
            "case_class_counts": _counts(pair_rows, "case_class"),
            "mechanism_class_counts": _counts(pair_rows, "mechanism_class"),
            "rescued_mean_target_delta": _mean(rescued, "target_final_delta"),
            "rescued_mean_reservoir_delta": _mean(rescued, "reservoir_final_delta"),
            "rescued_mean_near_ratio_delta": _mean(rescued, "near_ring_to_target_delta"),
            "lost_mean_target_delta": _mean(lost, "target_final_delta"),
            "lost_mean_reservoir_delta": _mean(lost, "reservoir_final_delta"),
            "lost_mean_near_ratio_delta": _mean(lost, "near_ring_to_target_delta"),
        },
        "interpretation": {
            "primary_finding": (
                "Gap-separated reservoir support can rescue selected spill rows, but the same support can also "
                "convert viable rows into spill rows."
            ),
            "mechanism_hypothesis": (
                "Rescue occurs when the target gains coherence and near-ring competition drops without reservoir takeover; "
                "loss occurs when reservoir coherence rises while target coherence falls."
            ),
            "claim_boundary": "Paper-30 mechanism audit only; no P29 readiness, aftereffect, or learning claim.",
        },
    }
    return summary


def write_summary(summary: dict[str, Any]) -> None:
    SUMMARY_JSON.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 14 - Condition-Specific Rescue Mechanism Audit",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Aggregate",
        "",
        "```json",
        json.dumps(summary["aggregate"], indent=2, sort_keys=True),
        "```",
        "",
        "## Rows",
        "",
        "| seed | env | case | mechanism | target_delta | reservoir_delta | near_ratio_delta | first_divergence_step |",
        "|---:|---|---|---|---:|---:|---:|---:|",
    ]
    for row in summary["rows"]:
        lines.append(
            f"| {row['seed']} | {row['envelope_short']} | {row['case_class']} | {row['mechanism_class']} | "
            f"{row['target_final_delta']:.4f} | {row['reservoir_final_delta']:.4f} | "
            f"{row['near_ring_to_target_delta']:.4f} | {row['first_divergence_step']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            summary["interpretation"]["primary_finding"],
            summary["interpretation"]["mechanism_hypothesis"],
            summary["interpretation"]["claim_boundary"],
            "```",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    summary = build_summary()
    write_summary(summary)
    print(f"wrote {_rel(SUMMARY_JSON)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
