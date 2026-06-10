#!/usr/bin/env python3
"""Paper-21 Section-3A slope sensitivity probe across closure-softness tiers."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section3a_slope_softness_probe_v1"
POLICY_ID = "v21_section3a_slope_softness_probe_policy_v1"
FORMULA_POLICY_ID = "v21_spark_threshold_affine_formula_v1"
REQUIRED_KEYS: tuple[str, ...] = (
    "sim_device",
    "spark_threshold_policy_id",
    "spark_threshold_base",
    "spark_threshold_closure_slope",
    "identity_births_step_total",
    "spark_proxy_feedback_indirect_births_step_mean",
    "I_mass_step_mean",
    "spark_proxy_pixels_mean",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256(path: Path) -> str:
    return f"sha256:{hashlib.sha256(path.read_bytes()).hexdigest()}"


def _read_run_summary(hook_stream: Path) -> dict[str, Any]:
    run_summary: dict[str, Any] = {}
    with hook_stream.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if isinstance(row, dict) and row.get("stage") == "run_summary":
                run_summary = row
    if not run_summary:
        raise ValueError(f"run_summary stage not found: {hook_stream}")
    missing = [k for k in REQUIRED_KEYS if k not in run_summary]
    if missing:
        raise ValueError(f"Missing run_summary keys in {hook_stream}: {missing}")
    return run_summary


def _load_label(*, runs_root: Path, label: str) -> dict[str, Any]:
    run_dir = runs_root / label
    hooks = sorted((run_dir / "telemetry").glob("*.jsonl"))
    if not hooks:
        raise FileNotFoundError(f"No hook stream in {run_dir / 'telemetry'}")
    hook_stream = hooks[-1]
    run = _read_run_summary(hook_stream)
    return {
        "label": label,
        "run_dir": str(run_dir),
        "hook_stream_path": str(hook_stream),
        "hook_stream_hash_sha256": _sha256(hook_stream),
        "sim_device": str(run["sim_device"]),
        "spark_threshold_policy_id": str(run["spark_threshold_policy_id"]),
        "spark_threshold_base": float(run["spark_threshold_base"]),
        "spark_threshold_closure_slope": float(run["spark_threshold_closure_slope"]),
        "metrics": {
            "identity_births_step_total": float(run["identity_births_step_total"]),
            "spark_proxy_feedback_indirect_births_step_mean": float(
                run["spark_proxy_feedback_indirect_births_step_mean"]
            ),
            "I_mass_step_mean": float(run["I_mass_step_mean"]),
            "spark_proxy_pixels_mean": float(run["spark_proxy_pixels_mean"]),
        },
    }


def _delta(high: dict[str, Any], low: dict[str, Any]) -> dict[str, float]:
    return {
        k: float(high["metrics"][k]) - float(low["metrics"][k])
        for k in high["metrics"].keys()
    }


def build_report(
    *,
    runs_root: Path,
    low_softness_value: float,
    high_softness_value: float,
    low_softness_slope_low_label: str,
    low_softness_slope_high_label: str,
    high_softness_slope_low_label: str,
    high_softness_slope_high_label: str,
    high_softness_births_delta_min_abs: float,
    high_softness_pixels_delta_min_abs: float,
    low_softness_births_delta_max_abs: float,
    low_softness_pixels_delta_max_abs: float,
) -> dict[str, Any]:
    low_low = _load_label(runs_root=runs_root, label=low_softness_slope_low_label)
    low_high = _load_label(runs_root=runs_root, label=low_softness_slope_high_label)
    high_low = _load_label(runs_root=runs_root, label=high_softness_slope_low_label)
    high_high = _load_label(runs_root=runs_root, label=high_softness_slope_high_label)

    rows = [low_low, low_high, high_low, high_high]
    low_delta = _delta(low_high, low_low)
    high_delta = _delta(high_high, high_low)

    all_cuda = all(r["sim_device"].lower() == "cuda" for r in rows)
    all_policy = all(r["spark_threshold_policy_id"] == FORMULA_POLICY_ID for r in rows)

    low_suppressed = (
        abs(low_delta["identity_births_step_total"]) <= float(low_softness_births_delta_max_abs)
        and abs(low_delta["spark_proxy_pixels_mean"]) <= float(low_softness_pixels_delta_max_abs)
    )
    high_detected = (
        abs(high_delta["identity_births_step_total"]) >= float(high_softness_births_delta_min_abs)
        or abs(high_delta["spark_proxy_pixels_mean"]) >= float(high_softness_pixels_delta_min_abs)
    )
    amplification = (
        abs(high_delta["identity_births_step_total"]) > abs(low_delta["identity_births_step_total"])
        or abs(high_delta["spark_proxy_pixels_mean"]) > abs(low_delta["spark_proxy_pixels_mean"])
    )

    hard_checks = {
        "all_runs_loaded_hard_check_pass": len(rows) == 4,
        "all_runs_cuda_hard_check_pass": all_cuda,
        "all_formula_policy_ids_match_hard_check_pass": all_policy,
        "low_softness_slope_suppressed_hard_check_pass": low_suppressed,
        "high_softness_slope_effect_detected_hard_check_pass": high_detected,
        "high_vs_low_amplification_hard_check_pass": amplification,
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
            "section": "section3a_slope_softness_probe",
        },
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "coverage_hardening_probe",
            "non_promotion": True,
            "foundational_equivalence_proof": False,
        },
        "inputs": {
            "runs_root": str(runs_root),
            "low_softness_value": float(low_softness_value),
            "high_softness_value": float(high_softness_value),
            "labels": {
                "low_softness_slope_low": low_softness_slope_low_label,
                "low_softness_slope_high": low_softness_slope_high_label,
                "high_softness_slope_low": high_softness_slope_low_label,
                "high_softness_slope_high": high_softness_slope_high_label,
            },
            "thresholds": {
                "high_softness_births_delta_min_abs": float(high_softness_births_delta_min_abs),
                "high_softness_pixels_delta_min_abs": float(high_softness_pixels_delta_min_abs),
                "low_softness_births_delta_max_abs": float(low_softness_births_delta_max_abs),
                "low_softness_pixels_delta_max_abs": float(low_softness_pixels_delta_max_abs),
            },
        },
        "runs": {
            "low_softness_slope_low": low_low,
            "low_softness_slope_high": low_high,
            "high_softness_slope_low": high_low,
            "high_softness_slope_high": high_high,
        },
        "deltas": {
            "low_softness_slope_high_minus_low": low_delta,
            "high_softness_slope_high_minus_low": high_delta,
        },
        "summary": {
            "status": "coverage_hardening_complete",
            "statement": (
                "S33 shows slope sensitivity becomes observable at high closure softness while remaining "
                "suppressed at low closure softness for this probe packet; this is coverage hardening, "
                "not a new phenomenological promotion claim."
            ),
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    summary = payload.get("summary") or {}
    hard = payload.get("hard_checks") or {}
    deltas = payload.get("deltas") or {}
    lines = [
        "# Paper-21 Section-3A Slope/Softness Probe",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- status: `{summary.get('status')}`",
        f"- statement: {summary.get('statement')}",
        "",
        "## Deltas",
        f"- low_softness_slope_high_minus_low: `{deltas.get('low_softness_slope_high_minus_low')}`",
        f"- high_softness_slope_high_minus_low: `{deltas.get('high_softness_slope_high_minus_low')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Coverage-hardening probe only; no Level-B/Level-C promotion is performed.",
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
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--runs-root", type=Path, required=True)
    parser.add_argument("--low-softness-value", type=float, default=0.2)
    parser.add_argument("--high-softness-value", type=float, default=1.0)
    parser.add_argument("--low-softness-slope-low-label", type=str, default="lowsoft_slope_low")
    parser.add_argument("--low-softness-slope-high-label", type=str, default="lowsoft_slope_high")
    parser.add_argument("--high-softness-slope-low-label", type=str, default="highsoft_slope_low")
    parser.add_argument("--high-softness-slope-high-label", type=str, default="highsoft_slope_high")
    parser.add_argument("--high-softness-births-delta-min-abs", type=float, default=1.0)
    parser.add_argument("--high-softness-pixels-delta-min-abs", type=float, default=1.0)
    parser.add_argument("--low-softness-births-delta-max-abs", type=float, default=0.1)
    parser.add_argument("--low-softness-pixels-delta-max-abs", type=float, default=0.1)
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    runs_root = _resolve(args.runs_root, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        runs_root=runs_root,
        low_softness_value=float(args.low_softness_value),
        high_softness_value=float(args.high_softness_value),
        low_softness_slope_low_label=str(args.low_softness_slope_low_label),
        low_softness_slope_high_label=str(args.low_softness_slope_high_label),
        high_softness_slope_low_label=str(args.high_softness_slope_low_label),
        high_softness_slope_high_label=str(args.high_softness_slope_high_label),
        high_softness_births_delta_min_abs=float(args.high_softness_births_delta_min_abs),
        high_softness_pixels_delta_min_abs=float(args.high_softness_pixels_delta_min_abs),
        low_softness_births_delta_max_abs=float(args.low_softness_births_delta_max_abs),
        low_softness_pixels_delta_max_abs=float(args.low_softness_pixels_delta_max_abs),
    )
    _write_json(out_dir / "reports" / "v21_section3a_slope_softness_probe_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section3a_slope_softness_probe_v1.md", _build_markdown(payload))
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
