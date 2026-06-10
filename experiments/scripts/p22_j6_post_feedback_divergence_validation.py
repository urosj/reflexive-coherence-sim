#!/usr/bin/env python3
"""Appendix J-E J6 post-feedback divergence validation."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p22_j6_post_feedback_divergence_validation_summary_v1"
ROWS_SCHEMA_ID = "p22_j6_post_feedback_divergence_validation_rows_v1"
POLICY_ID = "p22_j6_post_feedback_divergence_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S139-e079-i17-appendixje-j6-post-feedback-divergence-2026-03-23-r1"
DEFAULT_FEEDBACK_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json"
)

STAGE_CORE = "post_core_pre_closure"
STAGE_FLUX = "post_divergence"
TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")


@dataclass(frozen=True)
class CaseDef:
    name: str
    cell: str
    root_rel: str
    policy_tier: str


CASES: list[CaseDef] = [
    CaseDef(
        name="strict_21e_cell1",
        cell="cell1",
        root_rel="outputs/p22/S119-e066-i17-appendixje-j3-video-cell1-initfield-2026-03-23-r1",
        policy_tier="21/21E-phenomenology",
    ),
    CaseDef(
        name="strict_21e_cell4",
        cell="cell4",
        root_rel="outputs/p22/S120-e067-i17-appendixje-j3-video-cell4-initfield-2026-03-23-r1",
        policy_tier="21/21E-phenomenology",
    ),
]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _telemetry_from_run_log(path: Path) -> Path:
    text = _read_text(path)
    match = TELEMETRY_RE.search(text)
    if not match:
        raise ValueError(f"Missing [TELEMETRY] marker in {path}")
    tpath = Path(match.group("path"))
    if not tpath.is_absolute():
        tpath = (ROOT / tpath).resolve()
    return tpath


def _read_stage_rows(telemetry_path: Path, stage_name: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") == stage_name:
                rows.append(obj)
    return rows


def _read_run_summary(telemetry_path: Path) -> dict[str, Any]:
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") == "run_summary":
                return obj
    raise ValueError(f"Missing run_summary in {telemetry_path}")


def _step_of(row: dict[str, Any]) -> int:
    value = row.get("normal_form_step", row.get("step"))
    return int(value)


def _index_core_rows(rows: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for row in rows:
        out[_step_of(row)] = row
    return out


def _index_flux_rows(rows: list[dict[str, Any]]) -> dict[int, float]:
    by_step: dict[int, list[float]] = {}
    for row in rows:
        step = _step_of(row)
        value = row.get("dCdt_flux_rms")
        if value is None:
            continue
        by_step.setdefault(step, []).append(float(value))
    return {step: float(sum(vals) / max(1, len(vals))) for step, vals in by_step.items()}


def _l2_relative_delta(a: list[float], b: list[float], eps: float = 1e-12) -> float:
    if len(a) != len(b):
        raise ValueError("Vector length mismatch for l2_relative_delta")
    num = math.sqrt(sum((x - y) * (x - y) for x, y in zip(a, b)))
    den = max(math.sqrt(sum(y * y for y in b)), eps)
    return float(num / den)


def _family_thresholds(policy: dict[str, Any]) -> tuple[dict[str, Any], float, float]:
    contract = policy["policy_contract"]["divergence_threshold_contract"]
    thresholds = dict(contract["field_family_thresholds"])
    min_post = float(contract["minimum_post_activation_exceedance_fraction"])
    max_pre = float(contract["maximum_pre_activation_exceedance_fraction"])
    return thresholds, min_post, max_pre


def _c_field_vec(row: dict[str, Any]) -> list[float]:
    # Deterministic scalar projection used for family-level l2 delta.
    return [
        float(row.get("p2r_C") or 0.0),
        float(row.get("Rg_C") or 0.0),
        float(row.get("C_rms") or 0.0),
        float(row.get("C_max") or 0.0),
    ]


def _family_series(
    *,
    family: str,
    prepare_core: dict[int, dict[str, Any]],
    execute_core: dict[int, dict[str, Any]],
    prepare_flux: dict[int, float],
    execute_flux: dict[int, float],
) -> dict[int, float]:
    if family == "c_field":
        steps = sorted(set(prepare_core.keys()) & set(execute_core.keys()))
        return {
            step: _l2_relative_delta(_c_field_vec(execute_core[step]), _c_field_vec(prepare_core[step]))
            for step in steps
        }
    if family == "dt_telemetry":
        steps = sorted(set(prepare_core.keys()) & set(execute_core.keys()))
        return {
            step: abs(float(execute_core[step].get("dt") or 0.0) - float(prepare_core[step].get("dt") or 0.0))
            for step in steps
        }
    if family == "flux_telemetry":
        steps = sorted(set(prepare_flux.keys()) & set(execute_flux.keys()))
        return {
            step: _l2_relative_delta([float(execute_flux[step])], [float(prepare_flux[step])]) for step in steps
        }
    raise ValueError(f"Unsupported family: {family}")


def _family_stats(
    *,
    deltas: dict[int, float],
    activation_step: int,
    pre_tol: float,
    post_thr: float,
    min_post_fraction: float,
    max_pre_fraction: float,
) -> dict[str, Any]:
    pre_steps = [s for s in sorted(deltas.keys()) if s < activation_step]
    post_steps = [s for s in sorted(deltas.keys()) if s >= activation_step]
    pre_exceeds = [s for s in pre_steps if deltas[s] > pre_tol]
    post_exceeds = [s for s in post_steps if deltas[s] > post_thr]
    pre_frac = float(len(pre_exceeds) / len(pre_steps)) if pre_steps else 0.0
    post_frac = float(len(post_exceeds) / len(post_steps)) if post_steps else 0.0
    return {
        "steps_total": len(deltas),
        "pre_steps": len(pre_steps),
        "post_steps": len(post_steps),
        "pre_exceed_steps": pre_exceeds,
        "post_exceed_steps": post_exceeds,
        "pre_exceed_fraction": pre_frac,
        "post_exceed_fraction": post_frac,
        "pre_pass": bool(pre_frac <= max_pre_fraction),
        "post_pass": bool(post_frac >= min_post_fraction),
        "family_pass": bool((pre_frac <= max_pre_fraction) and (post_frac >= min_post_fraction)),
    }


def _resolve_case(case: CaseDef, thresholds: dict[str, Any], min_post: float, max_pre: float) -> dict[str, Any]:
    case_root = (ROOT / case.root_rel).resolve()

    prepare_log = case_root / "prepare" / "run.log"
    execute_r1_log = case_root / "execute-r1" / "run.log"
    execute_r2_log = case_root / "execute-r2" / "run.log"
    if not prepare_log.exists() or not execute_r1_log.exists() or not execute_r2_log.exists():
        raise ValueError(f"Missing run logs for case: {case.name}")

    prepare_t = _telemetry_from_run_log(prepare_log)
    execute_r1_t = _telemetry_from_run_log(execute_r1_log)
    execute_r2_t = _telemetry_from_run_log(execute_r2_log)

    prepare_core = _index_core_rows(_read_stage_rows(prepare_t, STAGE_CORE))
    execute_r1_core = _index_core_rows(_read_stage_rows(execute_r1_t, STAGE_CORE))
    execute_r2_core = _index_core_rows(_read_stage_rows(execute_r2_t, STAGE_CORE))
    prepare_flux = _index_flux_rows(_read_stage_rows(prepare_t, STAGE_FLUX))
    execute_r1_flux = _index_flux_rows(_read_stage_rows(execute_r1_t, STAGE_FLUX))
    execute_r2_flux = _index_flux_rows(_read_stage_rows(execute_r2_t, STAGE_FLUX))

    run_prepare = _read_run_summary(prepare_t)
    run_execute_r1 = _read_run_summary(execute_r1_t)
    run_execute_r2 = _read_run_summary(execute_r2_t)

    split_steps = [
        step
        for step, row in sorted(execute_r1_core.items())
        if str(row.get("appendix_c_split_status") or "") == "split_executed"
    ]
    split_step = split_steps[0] if split_steps else None

    active_steps = [
        step
        for step, row in sorted(execute_r1_core.items())
        if bool(row.get("appendix_c_split_feedback_core_coupling_applied"))
    ]
    activation_step = active_steps[0] if active_steps else None
    activation_tplus1_pass = bool(
        split_step is not None and activation_step is not None and activation_step == split_step + 1
    )

    family_payload: dict[str, Any] = {}
    first_any_exceed_step: int | None = None
    for family in ("c_field", "dt_telemetry", "flux_telemetry"):
        fam_series = _family_series(
            family=family,
            prepare_core=prepare_core,
            execute_core=execute_r1_core,
            prepare_flux=prepare_flux,
            execute_flux=execute_r1_flux,
        )
        fam_cfg = thresholds[family]
        fam_stats = _family_stats(
            deltas=fam_series,
            activation_step=int(activation_step or 10**9),
            pre_tol=float(fam_cfg["pre_activation_tolerance"]),
            post_thr=float(fam_cfg["post_activation_threshold"]),
            min_post_fraction=min_post,
            max_pre_fraction=max_pre,
        )
        family_payload[family] = {
            "metric_id": (
                "absolute_delta" if family == "dt_telemetry" else "l2_relative_delta"
            ),
            "thresholds": fam_cfg,
            "stats": fam_stats,
        }
        if fam_stats["post_exceed_steps"]:
            this_first = int(fam_stats["post_exceed_steps"][0])
            if first_any_exceed_step is None or this_first < first_any_exceed_step:
                first_any_exceed_step = this_first

    any_pinned_family_post = any(
        bool(family_payload[f]["stats"]["post_pass"]) for f in ("c_field", "dt_telemetry", "flux_telemetry")
    )
    all_families_pre_tol = all(
        bool(family_payload[f]["stats"]["pre_pass"]) for f in ("c_field", "dt_telemetry", "flux_telemetry")
    )
    localization_pass = bool(
        activation_step is not None
        and first_any_exceed_step is not None
        and int(first_any_exceed_step) >= int(activation_step)
    )

    active_rows_r1 = [row for step, row in sorted(execute_r1_core.items()) if step >= int(activation_step or 10**9)]
    split_aware_authoritative_pass = bool(
        active_rows_r1
        and all(bool(r.get("appendix_c_instrumentation_split_aware_observer_emitted")) for r in active_rows_r1)
        and all(bool(r.get("appendix_c_instrumentation_legacy_only_forbidden")) for r in active_rows_r1)
        and all(str(r.get("appendix_c_instrumentation_validation_path") or "") == "authoritative_acceptance" for r in active_rows_r1)
    )

    observer_divergence_determinism_pass = bool(
        run_execute_r1.get("appendix_c_instrumentation_divergence_report_id_hash")
        == run_execute_r2.get("appendix_c_instrumentation_divergence_report_id_hash")
        and run_execute_r1.get("appendix_c_instrumentation_divergence_classes")
        == run_execute_r2.get("appendix_c_instrumentation_divergence_classes")
    )
    execution_determinism_pass = bool(
        run_execute_r1.get("dt_hash") == run_execute_r2.get("dt_hash")
        and run_execute_r1.get("appendix_c_split_feedback_core_coupling_applied_fraction")
        == run_execute_r2.get("appendix_c_split_feedback_core_coupling_applied_fraction")
        and run_execute_r1.get("appendix_c_split_status_counts_json")
        == run_execute_r2.get("appendix_c_split_status_counts_json")
    )

    envelope_keyset = (
        "homeostat_mode",
        "closure_mode",
        "domain_mode",
        "nonlocal_mode",
        "domain_adapt_interval",
        "homeostat_gain",
        "homeostat_cap",
        "homeostat_ema_gamma",
    )
    envelope_match_prepare_execute_pass = all(
        run_prepare.get(key) == run_execute_r1.get(key) for key in envelope_keyset
    )

    case_pass = bool(
        activation_tplus1_pass
        and any_pinned_family_post
        and all_families_pre_tol
        and localization_pass
        and split_aware_authoritative_pass
        and observer_divergence_determinism_pass
        and execution_determinism_pass
        and envelope_match_prepare_execute_pass
    )

    return {
        "case": case.name,
        "cell": case.cell,
        "policy_tier": case.policy_tier,
        "root": _rel(case_root),
        "telemetry": {
            "prepare": _rel(prepare_t),
            "execute_r1": _rel(execute_r1_t),
            "execute_r2": _rel(execute_r2_t),
        },
        "split_step": split_step,
        "activation_step": activation_step,
        "first_any_exceed_step": first_any_exceed_step,
        "activation_tplus1_pass": activation_tplus1_pass,
        "any_pinned_family_post_activation_pass": any_pinned_family_post,
        "all_pinned_family_pre_activation_tolerance_pass": all_families_pre_tol,
        "localization_consistent_with_activation_pass": localization_pass,
        "split_aware_authoritative_pass": split_aware_authoritative_pass,
        "observer_divergence_determinism_pass": observer_divergence_determinism_pass,
        "execution_determinism_pass": execution_determinism_pass,
        "envelope_match_prepare_execute_pass": envelope_match_prepare_execute_pass,
        "family_payload": family_payload,
        "run_summary_focus": {
            "prepare_dt_policy": run_prepare.get("dt_policy"),
            "execute_r1_dt_policy": run_execute_r1.get("dt_policy"),
            "execute_r1_feedback_core_coupling_applied_fraction": run_execute_r1.get(
                "appendix_c_split_feedback_core_coupling_applied_fraction"
            ),
            "execute_r1_split_status_counts_json": run_execute_r1.get(
                "appendix_c_split_status_counts_json"
            ),
            "execute_r1_divergence_report_id_hash": run_execute_r1.get(
                "appendix_c_instrumentation_divergence_report_id_hash"
            ),
        },
        "case_pass": case_pass,
    }


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 J6 Post-Feedback Divergence Validation",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- all_pass: `{summary['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Cases",
            "",
            "| case | cell | split->activation | first exceed | post family pass | pre tolerance pass | localization pass | observer pass | determinism pass |",
            "|---|---|---:|---:|---|---|---|---|---|",
        ]
    )
    for row in summary["rows"]:
        split_act = f"{row['split_step']}->{row['activation_step']}"
        lines.append(
            f"| {row['case']} | {row['cell']} | {split_act} | {row['first_any_exceed_step']} | "
            f"{row['any_pinned_family_post_activation_pass']} | "
            f"{row['all_pinned_family_pre_activation_tolerance_pass']} | "
            f"{row['localization_consistent_with_activation_pass']} | "
            f"{row['split_aware_authoritative_pass']} | "
            f"{row['execution_determinism_pass']} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--feedback-policy-path", default=DEFAULT_FEEDBACK_POLICY_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. Use immutable root or pass --allow-overwrite."
        )
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    policy_path = (ROOT / args.feedback_policy_path).resolve()
    policy = _read_json(policy_path)
    thresholds, min_post, max_pre = _family_thresholds(policy)

    rows = [_resolve_case(case, thresholds, min_post, max_pre) for case in CASES]

    checks: dict[str, bool] = {
        "all_cases_basic_pass": all(bool(r["case_pass"]) for r in rows),
        "matched_envelope_comparator_lanes_pass": all(
            bool(r["envelope_match_prepare_execute_pass"]) for r in rows
        ),
        "post_activation_divergence_pinned_family_pass": all(
            bool(r["any_pinned_family_post_activation_pass"]) for r in rows
        ),
        "pre_activation_tolerance_pass": all(
            bool(r["all_pinned_family_pre_activation_tolerance_pass"]) for r in rows
        ),
        "localization_consistent_with_activation_pass": all(
            bool(r["localization_consistent_with_activation_pass"]) for r in rows
        ),
        "observer_truth_discipline_pass": all(bool(r["split_aware_authoritative_pass"]) for r in rows),
        "observer_divergence_determinism_pass": all(
            bool(r["observer_divergence_determinism_pass"]) for r in rows
        ),
        "execution_determinism_pass": all(bool(r["execution_determinism_pass"]) for r in rows),
    }
    checks["all_pass"] = all(checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "checks": checks,
        "policy_contract": {
            "feedback_policy_id": policy.get("policy_id"),
            "feedback_policy_path": _rel(policy_path),
            "feedback_policy_sha256": _sha256(policy_path),
            "divergence_threshold_contract_id": policy["policy_contract"]["divergence_threshold_contract"][
                "policy_id"
            ],
            "pinned_non_split_field_families": policy["policy_contract"]["divergence_threshold_contract"][
                "pinned_non_split_field_families"
            ],
            "minimum_post_activation_exceedance_fraction": min_post,
            "maximum_pre_activation_exceedance_fraction": max_pre,
        },
        "rows": rows,
    }

    rows_doc = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": summary["generated_at_utc"],
        "rows": rows,
    }

    summary_path = reports / f"{SUMMARY_SCHEMA_ID}.json"
    rows_path = reports / f"{ROWS_SCHEMA_ID}.json"
    md_path = reports / f"{SUMMARY_SCHEMA_ID}.md"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    rows_path.write_text(json.dumps(rows_doc, indent=2), encoding="utf-8")
    md_path.write_text(_summary_md(summary), encoding="utf-8")

    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "phase": "appendix_je_j6_post_feedback_divergence_validation",
        "generated_at_utc": summary["generated_at_utc"],
        "root": _rel(out_root),
        "artifacts": {
            "summary_json": _rel(summary_path),
            "summary_md": _rel(md_path),
            "rows_json": _rel(rows_path),
        },
        "checks": checks,
    }
    (out_root / "p22_root_manifest_v1.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(json.dumps({"out_root": _rel(out_root), "all_pass": checks["all_pass"]}, indent=2))


if __name__ == "__main__":
    main()

