#!/usr/bin/env python3
"""Paper-21 Section-5 Level-A diagnostics observability report + smoke gate."""

from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section5_levela_diagnostics_v1"
POLICY_ID = "v21_section5_levela_diagnostics_gate_v1"
COHERENCE_DRIFT_THRESHOLD_DEFAULT = 0.02

REQUIRED_NUMERIC_FIELDS: tuple[str, ...] = (
    "spark_proxy_pixels_mean",
    "spark_proxy_pixels_p95",
    "spark_proxy_pixels_max",
    "spark_proxy_score_mean_mean",
    "spark_proxy_score_max_mean",
    "spark_proxy_active_step_fraction",
    "spark_proxy_active_run_count",
    "spark_proxy_active_run_length_mean",
    "spark_proxy_active_run_length_max",
    "spark_proxy_interface_concentration_mean",
    "spark_proxy_interface_concentration_p95",
    "n_active_step_mean",
    "n_active_step_p95",
    "n_active_step_max",
    "I_mass_step_mean",
    "I_mass_step_p95",
    "I_mass_step_max",
    "I_cont_mass_step_mean",
    "I_cont_mass_step_p95",
    "I_cont_mass_step_max",
    "identity_births_step_total",
    "identity_births_step_mean",
    "identity_prunes_step_total",
    "identity_prunes_step_mean",
    "identity_proxy_band_ratio_mean",
    "identity_proxy_band_ratio_p95",
    "coherence_conservation_error_abs_mean",
    "coherence_conservation_error_abs_p95",
    "coherence_conservation_error_abs_max",
    "coherence_projection_applied_fraction",
    "spark_proxy_feedback_indirect_births_step_mean",
)

REQUIRED_BOOL_FIELDS: tuple[str, ...] = (
    "spark_proxy_feedback_surface_separation_active",
    "coherence_projection_restoration_logged",
)

REQUIRED_STRING_FIELDS: tuple[str, ...] = (
    "spark_proxy_feedback_direct_surface_step_witness_stage",
    "spark_proxy_feedback_indirect_surface_step_witness_stage",
    "coherence_projection_step_witness_stage",
    "coherence_conservation_error_source",
    "spark_semantics",
    "split_semantics",
    "sim_family",
    "sim_script_name",
    "sim_device",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


def _last_stage_row(rows: list[Mapping[str, Any]], stage: str) -> Mapping[str, Any]:
    out: Mapping[str, Any] | None = None
    for row in rows:
        if str(row.get("record_type") or "") == "hook_stream_metadata":
            continue
        if str(row.get("stage") or "") == stage:
            out = row
    if out is None:
        raise ValueError(f"Missing stage={stage!r} in hook stream.")
    return out


def _load_run_summary_from_telemetry(path: Path) -> dict[str, Any]:
    rows = _read_jsonl(path)
    run_summary = _last_stage_row(rows, "run_summary")
    out = dict(run_summary)
    out.pop("stage", None)
    out.pop("step", None)
    return out


def _is_finite_number(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def _validate_required_fields(run_summary: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    missing: list[str] = []
    type_errors: list[str] = []

    for key in REQUIRED_NUMERIC_FIELDS:
        if key not in run_summary:
            missing.append(key)
            continue
        if not _is_finite_number(run_summary.get(key)):
            type_errors.append(f"{key}: expected finite number")

    for key in REQUIRED_BOOL_FIELDS:
        if key not in run_summary:
            missing.append(key)
            continue
        if not isinstance(run_summary.get(key), bool):
            type_errors.append(f"{key}: expected bool")

    for key in REQUIRED_STRING_FIELDS:
        if key not in run_summary:
            missing.append(key)
            continue
        value = run_summary.get(key)
        if not isinstance(value, str) or not value.strip():
            type_errors.append(f"{key}: expected non-empty string")

    return missing, type_errors


def build_report(
    *,
    run_summary: Mapping[str, Any],
    coherence_drift_threshold: float,
    telemetry_jsonl: str,
) -> dict[str, Any]:
    missing, type_errors = _validate_required_fields(run_summary)
    spark_semantics_ok = (
        str(run_summary.get("spark_semantics") or "") == "proxy_instability"
        and str(run_summary.get("split_semantics") or "") in {"none", "level_b_effective"}
    )
    sim_identity_ok = (
        str(run_summary.get("sim_family") or "") == "v21"
        and str(run_summary.get("sim_script_name") or "") == "simulation-v21-cuda.py"
    )
    sim_device_cuda_ok = str(run_summary.get("sim_device") or "").lower() == "cuda"
    separation_ok = (
        bool(run_summary.get("spark_proxy_feedback_surface_separation_active"))
        and str(run_summary.get("spark_proxy_feedback_direct_surface_step_witness_stage") or "")
        == "post_core_pre_closure"
        and str(run_summary.get("spark_proxy_feedback_indirect_surface_step_witness_stage") or "") == "post_closure"
    )
    coherence_p95 = float(run_summary.get("coherence_conservation_error_abs_p95") or 0.0)
    projection_applied_fraction = float(run_summary.get("coherence_projection_applied_fraction") or 0.0)
    projection_logged = bool(run_summary.get("coherence_projection_restoration_logged"))
    drift_above_threshold = coherence_p95 > float(coherence_drift_threshold)
    conservation_projection_ok = bool(
        (not drift_above_threshold) or (projection_logged and projection_applied_fraction > 0.0)
    )

    hard_checks = {
        "required_levela_fields_present_hard_check_pass": len(missing) == 0,
        "required_levela_field_types_hard_check_pass": len(type_errors) == 0,
        "spark_semantics_lock_hard_check_pass": spark_semantics_ok,
        "sim_identity_v21_hard_check_pass": sim_identity_ok,
        "sim_device_cuda_hard_check_pass": sim_device_cuda_ok,
        "direct_vs_indirect_surface_separation_hard_check_pass": separation_ok,
        "conservation_projection_observability_hard_check_pass": conservation_projection_ok,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "section": "section5_levela_diagnostics_cleanup",
            "claim_surface_change_allowed": False,
        },
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "levela_observability_and_control_surface_correctness",
            "non_promotion": True,
        },
        "source": {
            "telemetry_jsonl": telemetry_jsonl,
            "run_summary_stage": "run_summary",
        },
        "coherence_drift_threshold": float(coherence_drift_threshold),
        "missing_fields": missing,
        "type_errors": type_errors,
        "key_metrics": {
            "spark_proxy_active_step_fraction": float(run_summary.get("spark_proxy_active_step_fraction") or 0.0),
            "spark_proxy_active_run_count": int(run_summary.get("spark_proxy_active_run_count") or 0),
            "spark_proxy_interface_concentration_mean": float(
                run_summary.get("spark_proxy_interface_concentration_mean") or 0.0
            ),
            "n_active_step_mean": float(run_summary.get("n_active_step_mean") or 0.0),
            "I_mass_step_mean": float(run_summary.get("I_mass_step_mean") or 0.0),
            "identity_births_step_total": float(run_summary.get("identity_births_step_total") or 0.0),
            "identity_prunes_step_total": float(run_summary.get("identity_prunes_step_total") or 0.0),
            "identity_proxy_band_ratio_mean": float(run_summary.get("identity_proxy_band_ratio_mean") or 0.0),
            "coherence_conservation_error_abs_p95": coherence_p95,
            "coherence_projection_applied_fraction": projection_applied_fraction,
        },
        "inference": {
            "drift_above_threshold": drift_above_threshold,
            "conservation_projection_path_logged": projection_logged,
            "projection_observability_only_not_innocuousness_claim": True,
            "small_packet_plumbing_witness_only_not_phenomenology_summary": True,
            "compatibility_not_phenomenological_equivalence": True,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    metrics = payload.get("key_metrics") or {}
    lines = [
        "# Paper-21 Section-5 Level-A Diagnostics",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Key Metrics",
            f"- spark_proxy_active_step_fraction: `{metrics.get('spark_proxy_active_step_fraction')}`",
            f"- spark_proxy_active_run_count: `{metrics.get('spark_proxy_active_run_count')}`",
            f"- n_active_step_mean: `{metrics.get('n_active_step_mean')}`",
            f"- I_mass_step_mean: `{metrics.get('I_mass_step_mean')}`",
            f"- coherence_conservation_error_abs_p95: `{metrics.get('coherence_conservation_error_abs_p95')}`",
            "",
            "## Interpretation Guardrails",
            "- `coherence_projection_applied_fraction` is an observability/provenance witness (path applied and logged), not a claim that projection is innocuous in all regimes.",
            "- `spark_proxy_active_step_fraction` from this small packet is a plumbing witness, not a representative phenomenology summary.",
            "",
            "## Scope Guard",
            "- Compatibility/control-surface correctness only; not phenomenological equivalence to v19.",
            "- Level-A observability cleanup only; no Level-C promotion.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-5 Level-A diagnostics report.")
    p.add_argument("--telemetry-jsonl", type=Path, required=True)
    p.add_argument("--coherence-drift-threshold", type=float, default=COHERENCE_DRIFT_THRESHOLD_DEFAULT)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    telemetry_jsonl = _resolve(args.telemetry_jsonl, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    run_summary = _load_run_summary_from_telemetry(telemetry_jsonl)
    payload = build_report(
        run_summary=run_summary,
        coherence_drift_threshold=float(args.coherence_drift_threshold),
        telemetry_jsonl=str(telemetry_jsonl),
    )
    _write_json(out_dir / "reports" / "v21_section5_levela_diagnostics_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section5_levela_diagnostics_v1.md", _build_markdown(payload))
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
