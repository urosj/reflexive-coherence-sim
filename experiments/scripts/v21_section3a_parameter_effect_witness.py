#!/usr/bin/env python3
"""Paper-21 Section-3A runtime parameter-effect witness audit."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulations.helpers.v21_spark_threshold_formula import (
    DEFAULT_BASE,
    DEFAULT_CLOSURE_SLOPE,
    POLICY_ID as FORMULA_POLICY_ID,
    compute_threshold,
)

SCHEMA_ID = "v21_section3a_parameter_effect_witness_v1"
POLICY_ID = "v21_section3a_parameter_effect_witness_gate_v1"
SUPERSEDED_BY_SCHEMA_ID = "v21_section3a_parameter_effect_witness_dt_v1"
SUPERSEDED_BY_POLICY_ID = "v21_section3a_parameter_effect_witness_dt_gate_v1"
REQUIRED_RUN_SUMMARY_KEYS: tuple[str, ...] = (
    "sim_device",
    "spark_threshold_policy_id",
    "spark_threshold_policy_hash",
    "spark_threshold_policy_hash_canonicalization",
    "spark_threshold_formula",
    "spark_threshold_base",
    "spark_threshold_closure_slope",
    "spark_proxy_active_step_fraction",
    "spark_proxy_pixels_mean",
    "spark_proxy_score_mean_mean",
    "spark_proxy_score_max_mean",
    "identity_births_step_total",
    "I_mass_step_mean",
    "I_cont_mass_step_mean",
)
PRIMARY_EFFECT_METRICS: tuple[str, ...] = (
    "spark_proxy_active_step_fraction",
    "spark_proxy_pixels_mean",
    "spark_proxy_score_mean_mean",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_run_arg(token: str) -> tuple[str, str]:
    if "=" not in token:
        raise ValueError(f"Invalid --run value {token!r}; expected label=path")
    label, path = token.split("=", 1)
    label = label.strip()
    path = path.strip()
    if not label or not path:
        raise ValueError(f"Invalid --run value {token!r}; expected label=path")
    return label, path


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            payload = json.loads(text)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


def _last_stage_row(rows: list[dict[str, Any]], stage: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") == stage:
            out = row
    return out


def _run_metrics_from_summary(run_summary: dict[str, Any]) -> dict[str, float]:
    return {
        "spark_proxy_active_step_fraction": float(run_summary.get("spark_proxy_active_step_fraction")),
        "spark_proxy_pixels_mean": float(run_summary.get("spark_proxy_pixels_mean")),
        "spark_proxy_score_mean_mean": float(run_summary.get("spark_proxy_score_mean_mean")),
        "spark_proxy_score_max_mean": float(run_summary.get("spark_proxy_score_max_mean")),
        "identity_births_step_total": float(run_summary.get("identity_births_step_total")),
        "I_mass_step_mean": float(run_summary.get("I_mass_step_mean")),
        "I_cont_mass_step_mean": float(run_summary.get("I_cont_mass_step_mean")),
    }


def build_report(
    *,
    repo_root: Path,
    run_dirs: dict[str, Path],
    baseline_label: str,
    closure_softness_reference: float,
    min_primary_metric_abs_delta: float,
) -> dict[str, Any]:
    if baseline_label not in run_dirs:
        raise ValueError(f"Baseline label {baseline_label!r} not present in run set.")

    runs: dict[str, dict[str, Any]] = {}
    missing_key_rows: list[dict[str, Any]] = []
    for label, run_dir in run_dirs.items():
        telemetry_path = run_dir / "telemetry.jsonl"
        rows = _read_jsonl(telemetry_path)
        run_summary = _last_stage_row(rows, "run_summary")
        missing = [key for key in REQUIRED_RUN_SUMMARY_KEYS if key not in run_summary]
        if missing:
            missing_key_rows.append({"label": label, "missing_keys": missing})
            continue
        metrics = _run_metrics_from_summary(run_summary)
        base = float(run_summary["spark_threshold_base"])
        slope = float(run_summary["spark_threshold_closure_slope"])
        threshold_ref = float(
            compute_threshold(
                closure_softness_local=closure_softness_reference,
                base=base,
                closure_slope=slope,
            )
        )
        runs[label] = {
            "label": label,
            "run_dir": str(run_dir),
            "telemetry_path": str(telemetry_path),
            "telemetry_hash_sha256": f"sha256:{_sha256_path(telemetry_path)}",
            "sim_device": str(run_summary["sim_device"]),
            "spark_threshold_policy_id": str(run_summary["spark_threshold_policy_id"]),
            "spark_threshold_policy_hash": str(run_summary["spark_threshold_policy_hash"]),
            "spark_threshold_policy_hash_canonicalization": str(
                run_summary["spark_threshold_policy_hash_canonicalization"]
            ),
            "spark_threshold_formula": str(run_summary["spark_threshold_formula"]),
            "spark_threshold_base": base,
            "spark_threshold_closure_slope": slope,
            "spark_threshold_at_reference_closure_softness": threshold_ref,
            "metrics": metrics,
        }

    baseline = runs.get(baseline_label)
    if baseline is None:
        raise ValueError(f"Baseline run {baseline_label!r} missing or invalid.")

    baseline_metrics = baseline["metrics"]
    baseline_threshold_ref = float(baseline["spark_threshold_at_reference_closure_softness"])
    effect_rows: list[dict[str, Any]] = []
    directional_consistent_count = 0
    nontrivial_effect_count = 0
    for label in sorted(runs.keys()):
        if label == baseline_label:
            continue
        row = runs[label]
        metric_deltas: dict[str, dict[str, float]] = {}
        for key, value in row["metrics"].items():
            base_value = float(baseline_metrics[key])
            delta = float(value) - base_value
            metric_deltas[key] = {"baseline": base_value, "value": float(value), "delta": delta}

        threshold_delta = float(row["spark_threshold_at_reference_closure_softness"]) - baseline_threshold_ref
        primary_abs_deltas = [abs(metric_deltas[k]["delta"]) for k in PRIMARY_EFFECT_METRICS]
        nontrivial = any(d > float(min_primary_metric_abs_delta) for d in primary_abs_deltas)
        if nontrivial:
            nontrivial_effect_count += 1

        direction_signal = [
            metric_deltas["spark_proxy_active_step_fraction"]["delta"],
            metric_deltas["spark_proxy_pixels_mean"]["delta"],
        ]
        directional_consistent = True
        if threshold_delta > 0.0:
            directional_consistent = any(sig < 0.0 for sig in direction_signal)
        elif threshold_delta < 0.0:
            directional_consistent = any(sig > 0.0 for sig in direction_signal)
        if directional_consistent:
            directional_consistent_count += 1

        effect_rows.append(
            {
                "label": label,
                "spark_threshold_base": row["spark_threshold_base"],
                "spark_threshold_closure_slope": row["spark_threshold_closure_slope"],
                "spark_threshold_at_reference_closure_softness": row[
                    "spark_threshold_at_reference_closure_softness"
                ],
                "spark_threshold_delta_vs_baseline": threshold_delta,
                "metric_deltas_vs_baseline": metric_deltas,
                "nontrivial_primary_effect": nontrivial,
                "directional_consistent_with_threshold_shift": directional_consistent,
            }
        )

    bases = sorted({float(v["spark_threshold_base"]) for v in runs.values()})
    slopes = sorted({float(v["spark_threshold_closure_slope"]) for v in runs.values()})
    all_cuda = all(str(v["sim_device"]).lower() == "cuda" for v in runs.values())
    all_policy_id_match = all(str(v["spark_threshold_policy_id"]) == FORMULA_POLICY_ID for v in runs.values())
    baseline_defaults_match = (
        abs(float(baseline["spark_threshold_base"]) - float(DEFAULT_BASE)) <= 1.0e-12
        and abs(float(baseline["spark_threshold_closure_slope"]) - float(DEFAULT_CLOSURE_SLOPE)) <= 1.0e-12
    )
    coefficient_diversity_ok = len(bases) >= 2 and len(slopes) >= 2
    directional_consistency_ok = directional_consistent_count == len(effect_rows)
    nontrivial_effect_ok = nontrivial_effect_count >= 2

    hard_checks = {
        "all_runs_parsed_hard_check_pass": len(missing_key_rows) == 0,
        "all_runs_cuda_hard_check_pass": all_cuda,
        "all_policy_ids_match_hard_check_pass": all_policy_id_match,
        "baseline_defaults_match_hard_check_pass": baseline_defaults_match,
        "coefficient_diversity_hard_check_pass": coefficient_diversity_ok,
        "nontrivial_effect_detected_hard_check_pass": nontrivial_effect_ok,
        "directional_consistency_hard_check_pass": directional_consistency_ok,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "deprecation": {
            "status": "deprecated_noncanonical",
            "reason": (
                "superseded_by_dt_envelope_runtime_effect_witness_for_section3a_canonical_gate"
            ),
            "superseded_by_schema_id": SUPERSEDED_BY_SCHEMA_ID,
            "superseded_by_policy_id": SUPERSEDED_BY_POLICY_ID,
            "canonical_gate": False,
        },
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section3a_runtime_effect_witness",
        },
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "parameter_effect_witness",
            "non_promotion": True,
        },
        "inputs": {
            "baseline_label": baseline_label,
            "closure_softness_reference": float(closure_softness_reference),
            "min_primary_metric_abs_delta": float(min_primary_metric_abs_delta),
            "run_labels": sorted(run_dirs.keys()),
        },
        "baseline": baseline,
        "effect_rows": effect_rows,
        "summary": {
            "run_count": len(runs),
            "unique_spark_threshold_base_values": bases,
            "unique_spark_threshold_closure_slope_values": slopes,
            "nontrivial_effect_run_count": nontrivial_effect_count,
            "directional_consistent_run_count": directional_consistent_count,
            "canonical_gate_status": "deprecated_noncanonical",
            "canonical_gate_schema_id": SUPERSEDED_BY_SCHEMA_ID,
            "effect_witness_scope": (
                "proves control-surface sensitivity and directional consistency for tested packet regime; "
                "does not certify broader phenomenology equivalence."
            ),
        },
        "missing_run_summary_rows": missing_key_rows,
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    dep = payload.get("deprecation") or {}
    lines = [
        "# Paper-21 Section-3A Runtime Effect Witness",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        f"- deprecation_status: `{dep.get('status')}`",
        f"- superseded_by_schema_id: `{dep.get('superseded_by_schema_id')}`",
        "",
        "## Summary",
        f"- run_count: `{summary.get('run_count')}`",
        f"- unique_spark_threshold_base_values: `{summary.get('unique_spark_threshold_base_values')}`",
        f"- unique_spark_threshold_closure_slope_values: `{summary.get('unique_spark_threshold_closure_slope_values')}`",
        f"- nontrivial_effect_run_count: `{summary.get('nontrivial_effect_run_count')}`",
        f"- directional_consistent_run_count: `{summary.get('directional_consistent_run_count')}`",
        f"- canonical_gate_status: `{summary.get('canonical_gate_status')}`",
        f"- canonical_gate_schema_id: `{summary.get('canonical_gate_schema_id')}`",
        f"- effect_witness_scope: {summary.get('effect_witness_scope')}",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-3A effect witness only; this does not promote Level-B/Level-C claims.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-3A runtime effect witness report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--run", action="append", default=[], help="Run mapping in label=path form.")
    p.add_argument("--baseline-label", type=str, default="baseline")
    p.add_argument("--closure-softness-reference", type=float, default=0.6)
    p.add_argument("--min-primary-metric-abs-delta", type=float, default=1.0e-3)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    if not args.run:
        raise ValueError("At least one --run label=path argument is required.")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    run_dirs: dict[str, Path] = {}
    for raw in args.run:
        label, rel = _parse_run_arg(str(raw))
        if label in run_dirs:
            raise ValueError(f"Duplicate run label: {label}")
        run_dirs[label] = _resolve(Path(rel), repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        repo_root=repo_root,
        run_dirs=run_dirs,
        baseline_label=str(args.baseline_label),
        closure_softness_reference=float(args.closure_softness_reference),
        min_primary_metric_abs_delta=float(args.min_primary_metric_abs_delta),
    )
    _write_json(out_dir / "reports" / "v21_section3a_parameter_effect_witness_v1.json", payload)
    _write_text(
        out_dir / "reports" / "v21_section3a_parameter_effect_witness_v1.md",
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
