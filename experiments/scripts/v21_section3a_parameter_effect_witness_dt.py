#!/usr/bin/env python3
"""Paper-21 Section-3A parameter-effect witness on locked dt-drop windows."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section3a_parameter_effect_witness_dt_v1"
POLICY_ID = "v21_section3a_parameter_effect_witness_dt_gate_v1"
FORMULA_POLICY_ID = "v21_spark_threshold_affine_formula_v1"
DEFAULT_LABELS: tuple[str, ...] = ("baseline", "base_high", "base_low", "slope_low", "slope_high")
CELLS: tuple[str, ...] = ("cell1", "cell4")
RUNTIME_KEYS: tuple[str, ...] = (
    "sim_device",
    "spark_threshold_policy_id",
    "spark_threshold_base",
    "spark_threshold_closure_slope",
    "identity_births_step_total",
    "spark_proxy_feedback_indirect_births_step_mean",
    "I_mass_step_mean",
    "I_cont_mass_step_mean",
)
DT_KEYS: tuple[str, ...] = (
    "dt_collapse_ratio_baseline_over_min",
    "first_dip_step",
    "duration_below_threshold_steps",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return f"sha256:{hashlib.sha256(path.read_bytes()).hexdigest()}"


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _read_run_summary(telemetry_path: Path) -> dict[str, Any]:
    run_summary: dict[str, Any] = {}
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if isinstance(row, dict) and row.get("stage") == "run_summary":
                run_summary = row
    if not run_summary:
        raise ValueError(f"run_summary stage not found: {telemetry_path}")
    missing = [k for k in RUNTIME_KEYS if k not in run_summary]
    if missing:
        raise ValueError(f"Missing run_summary keys in {telemetry_path}: {missing}")
    return run_summary


def _load_one_label(*, runs_root: Path, dt_root: Path, cell: str, label: str) -> dict[str, Any]:
    run_dir = runs_root / cell / label
    hook_candidates = sorted((run_dir / "telemetry").glob("*.jsonl"))
    if not hook_candidates:
        raise FileNotFoundError(f"No telemetry hook stream found: {run_dir / 'telemetry'}")
    telemetry_path = hook_candidates[-1]
    run_summary = _read_run_summary(telemetry_path)

    dt_summary_path = dt_root / cell / label / "reports" / "dt_collapse_summary_v1.json"
    dt_summary = _read_json(dt_summary_path)
    selected = dt_summary.get("selected_range") or {}
    missing_dt = [k for k in DT_KEYS if k not in selected]
    if missing_dt:
        raise ValueError(f"Missing dt summary keys in {dt_summary_path}: {missing_dt}")

    return {
        "label": label,
        "cell": cell,
        "run_dir": str(run_dir),
        "telemetry_path": str(telemetry_path),
        "telemetry_hash_sha256": _sha256_path(telemetry_path),
        "dt_summary_path": str(dt_summary_path),
        "dt_summary_hash_sha256": _sha256_path(dt_summary_path),
        "sim_device": str(run_summary["sim_device"]),
        "spark_threshold_policy_id": str(run_summary["spark_threshold_policy_id"]),
        "spark_threshold_base": float(run_summary["spark_threshold_base"]),
        "spark_threshold_closure_slope": float(run_summary["spark_threshold_closure_slope"]),
        "runtime_metrics": {
            "identity_births_step_total": float(run_summary["identity_births_step_total"]),
            "spark_proxy_feedback_indirect_births_step_mean": float(
                run_summary["spark_proxy_feedback_indirect_births_step_mean"]
            ),
            "I_mass_step_mean": float(run_summary["I_mass_step_mean"]),
            "I_cont_mass_step_mean": float(run_summary["I_cont_mass_step_mean"]),
        },
        "dt_window_metrics": {
            "dt_collapse_ratio_baseline_over_min": float(selected["dt_collapse_ratio_baseline_over_min"]),
            "first_dip_step": (
                int(selected["first_dip_step"]) if selected["first_dip_step"] is not None else None
            ),
            "duration_below_threshold_steps": int(selected["duration_below_threshold_steps"]),
        },
    }


def build_report(
    *,
    runs_root: Path,
    dt_root: Path,
    labels: tuple[str, ...],
    expected_cell1_dip_step: int,
    expected_cell4_dip_step: int,
    min_births_delta: float,
    min_dt_ratio_delta: float,
) -> dict[str, Any]:
    rows: dict[str, dict[str, dict[str, Any]]] = {}
    for cell in CELLS:
        rows[cell] = {}
        for label in labels:
            rows[cell][label] = _load_one_label(runs_root=runs_root, dt_root=dt_root, cell=cell, label=label)

    deltas: dict[str, list[dict[str, Any]]] = {}
    nontrivial_effect_rows = 0
    dt_window_effect_rows = 0
    slope_effect_rows = 0
    for cell in CELLS:
        baseline = rows[cell]["baseline"]
        base_runtime = baseline["runtime_metrics"]
        base_dt = baseline["dt_window_metrics"]
        out_rows: list[dict[str, Any]] = []
        for label in labels:
            if label == "baseline":
                continue
            row = rows[cell][label]
            runtime_delta = {
                k: float(row["runtime_metrics"][k]) - float(base_runtime[k]) for k in base_runtime.keys()
            }
            dt_delta = {
                "dt_collapse_ratio_baseline_over_min": float(
                    row["dt_window_metrics"]["dt_collapse_ratio_baseline_over_min"]
                )
                - float(base_dt["dt_collapse_ratio_baseline_over_min"]),
                "first_dip_step": (
                    (row["dt_window_metrics"]["first_dip_step"] - base_dt["first_dip_step"])
                    if row["dt_window_metrics"]["first_dip_step"] is not None and base_dt["first_dip_step"] is not None
                    else None
                ),
                "duration_below_threshold_steps": int(row["dt_window_metrics"]["duration_below_threshold_steps"])
                - int(base_dt["duration_below_threshold_steps"]),
            }
            nontrivial_runtime = abs(runtime_delta["identity_births_step_total"]) >= float(min_births_delta)
            nontrivial_dt = (
                abs(dt_delta["dt_collapse_ratio_baseline_over_min"]) >= float(min_dt_ratio_delta)
                or abs(dt_delta["duration_below_threshold_steps"]) >= 1
            )
            nontrivial = nontrivial_runtime or nontrivial_dt
            if nontrivial:
                nontrivial_effect_rows += 1
            if nontrivial_dt:
                dt_window_effect_rows += 1
            if label.startswith("slope_") and nontrivial:
                slope_effect_rows += 1
            out_rows.append(
                {
                    "label": label,
                    "spark_threshold_base": row["spark_threshold_base"],
                    "spark_threshold_closure_slope": row["spark_threshold_closure_slope"],
                    "runtime_delta_vs_baseline": runtime_delta,
                    "dt_window_delta_vs_baseline": dt_delta,
                    "nontrivial_runtime_effect": nontrivial_runtime,
                    "nontrivial_dt_window_effect": nontrivial_dt,
                    "nontrivial_effect_any": nontrivial,
                }
            )
        deltas[cell] = out_rows

    all_runs = [rows[cell][label] for cell in CELLS for label in labels]
    all_cuda = all(v["sim_device"].lower() == "cuda" for v in all_runs)
    all_policy_ids = all(v["spark_threshold_policy_id"] == FORMULA_POLICY_ID for v in all_runs)
    anchors = {
        "cell1_first_dip_step": rows["cell1"]["baseline"]["dt_window_metrics"]["first_dip_step"],
        "cell4_first_dip_step": rows["cell4"]["baseline"]["dt_window_metrics"]["first_dip_step"],
    }
    anchor_cell1_ok = anchors["cell1_first_dip_step"] == int(expected_cell1_dip_step)
    anchor_cell4_ok = anchors["cell4_first_dip_step"] == int(expected_cell4_dip_step)

    hard_checks = {
        "all_runs_loaded_hard_check_pass": len(all_runs) == len(CELLS) * len(labels),
        "all_runs_cuda_hard_check_pass": all_cuda,
        "all_formula_policy_ids_match_hard_check_pass": all_policy_ids,
        "baseline_cell1_dip_anchor_hard_check_pass": anchor_cell1_ok,
        "baseline_cell4_dip_anchor_hard_check_pass": anchor_cell4_ok,
        "nontrivial_effect_detected_hard_check_pass": nontrivial_effect_rows > 0,
        "dt_window_effect_detected_hard_check_pass": dt_window_effect_rows > 0,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section3a_runtime_effect_witness_dt_windows",
        },
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "parameter_effect_witness_dt_windows",
            "non_promotion": True,
            "phenomenology_equivalence_certified": False,
        },
        "inputs": {
            "runs_root": str(runs_root),
            "dt_root": str(dt_root),
            "labels": list(labels),
            "expected_cell1_dip_step": int(expected_cell1_dip_step),
            "expected_cell4_dip_step": int(expected_cell4_dip_step),
            "min_births_delta": float(min_births_delta),
            "min_dt_ratio_delta": float(min_dt_ratio_delta),
        },
        "baseline_rows": {cell: rows[cell]["baseline"] for cell in CELLS},
        "effect_rows": deltas,
        "summary": {
            "cell_count": len(CELLS),
            "runs_per_cell": len(labels),
            "nontrivial_effect_row_count": nontrivial_effect_rows,
            "dt_window_effect_row_count": dt_window_effect_rows,
            "slope_effect_row_count": slope_effect_rows,
            "baseline_dip_anchors": anchors,
            "witness_statement": (
                "S31 proves compatibility/control-surface sensitivity on the locked dt-drop envelope; "
                "it does not certify phenomenological equivalence to v19."
            ),
        },
        "watchlist": {
            "slope_family_effect_absent": "warn" if slope_effect_rows == 0 else "ok",
            "small_packet_interpretation_risk": "ok",
            "non_promotion_required": "ok",
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    summary = payload.get("summary") or {}
    hard = payload.get("hard_checks") or {}
    watch = payload.get("watchlist") or {}
    lines = [
        "# Paper-21 Section-3A Parameter Effect Witness (DT Envelope)",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- nontrivial_effect_row_count: `{summary.get('nontrivial_effect_row_count')}`",
        f"- dt_window_effect_row_count: `{summary.get('dt_window_effect_row_count')}`",
        f"- slope_effect_row_count: `{summary.get('slope_effect_row_count')}`",
        f"- baseline_dip_anchors: `{summary.get('baseline_dip_anchors')}`",
        f"- witness_statement: {summary.get('witness_statement')}",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(["", "## Watchlist"])
    for key in sorted(watch.keys()):
        lines.append(f"- {key}: `{watch.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-3A effect witness only; no Level-B/Level-C promotion is performed.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_labels(raw: str) -> tuple[str, ...]:
    parts = tuple(v.strip() for v in raw.split(",") if v.strip())
    if not parts:
        raise ValueError("Labels list must not be empty.")
    if "baseline" not in parts:
        raise ValueError("Labels list must include 'baseline'.")
    return parts


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--runs-root", type=Path, required=True)
    parser.add_argument("--dt-root", type=Path, required=True)
    parser.add_argument("--labels", type=str, default=",".join(DEFAULT_LABELS))
    parser.add_argument("--expected-cell1-dip-step", type=int, default=549)
    parser.add_argument("--expected-cell4-dip-step", type=int, default=429)
    parser.add_argument("--min-births-delta", type=float, default=1.0)
    parser.add_argument("--min-dt-ratio-delta", type=float, default=1.0e-3)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    runs_root = _resolve(args.runs_root, repo_root=repo_root)
    dt_root = _resolve(args.dt_root, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    labels = _parse_labels(str(args.labels))

    payload = build_report(
        runs_root=runs_root,
        dt_root=dt_root,
        labels=labels,
        expected_cell1_dip_step=int(args.expected_cell1_dip_step),
        expected_cell4_dip_step=int(args.expected_cell4_dip_step),
        min_births_delta=float(args.min_births_delta),
        min_dt_ratio_delta=float(args.min_dt_ratio_delta),
    )
    _write_json(out_dir / "reports" / "v21_section3a_parameter_effect_witness_dt_v1.json", payload)
    _write_text(
        out_dir / "reports" / "v21_section3a_parameter_effect_witness_dt_v1.md",
        _build_markdown(payload),
    )
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
