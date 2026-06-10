#!/usr/bin/env python3
"""Custom family source runner based on P22 J7 surfaces (CUDA-first).

This runner executes a caller-provided case list and emits:
- summary artifact with run-level telemetry focus fields,
- rows artifact compatible with P23 import and P24 CD activation-evidence inputs.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import p22_j7_conservation_observer_closure_runner as j7


SUMMARY_SCHEMA_ID = "p22_j7_custom_family_source_summary_v1"
ROWS_SCHEMA_ID = "p22_j7_conservation_observer_closure_rows_v1"
POLICY_ID = "p22_j7_conservation_observer_closure_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S265-e091-i17-wave11x-family-source-2026-04-03-r1"


@dataclass(frozen=True)
class CaseSpec:
    name: str
    cell: str
    packet_id: str
    init_field: Path
    spark_threshold_closure_slope: float
    split_mode: str
    regime_label: str
    validation_path: str
    expected_hash: str = ""
    action_packet_id: str = ""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    p.add_argument("--case-config-path", required=True)
    p.add_argument("--allow-overwrite", action="store_true")
    p.add_argument("--cuda-devices", default="0,1,2,3")
    p.add_argument("--headless-steps", type=int, default=1000)
    p.add_argument("--domain-adapt-interval", type=int, default=3)
    p.add_argument("--domain-mode", choices=("fixed", "adaptive"), default="adaptive")
    p.add_argument("--domain-adapt-strength", type=float, default=0.30)
    p.add_argument("--homeostat-mode", choices=("domain", "off"), default="domain")
    p.add_argument("--readback-field-dump", action="store_true")
    p.add_argument("--readback-field-interval", type=int, default=1)
    p.add_argument("--readback-field-downsample", type=int, default=4)
    p.add_argument("--no-video", action="store_true")
    return p.parse_args()


def _load_cases(path: Path) -> list[CaseSpec]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases_raw = payload.get("cases")
    if not isinstance(cases_raw, list) or not cases_raw:
        raise ValueError("case-config 'cases' must be a non-empty list")
    out: list[CaseSpec] = []
    for idx, raw in enumerate(cases_raw):
        if not isinstance(raw, dict):
            raise ValueError(f"case[{idx}] must be an object")
        name = str(raw.get("name") or "").strip()
        cell = str(raw.get("cell") or "").strip()
        packet_id = str(raw.get("packet_id") or "").strip()
        init_field_raw = str(raw.get("init_field") or "").strip()
        split_mode = str(raw.get("split_mode") or "").strip()
        regime_label = str(raw.get("regime_label") or "").strip()
        validation_path = str(raw.get("validation_path") or "").strip()
        if not (name and cell and packet_id and init_field_raw and split_mode and regime_label and validation_path):
            raise ValueError(f"case[{idx}] missing required fields")
        init_field = (j7.ROOT / init_field_raw).resolve()
        if not init_field.exists():
            raise FileNotFoundError(f"Missing init field for case[{idx}] {name}: {init_field}")
        slope = float(raw.get("spark_threshold_closure_slope"))
        out.append(
            CaseSpec(
                name=name,
                cell=cell,
                packet_id=packet_id,
                init_field=init_field,
                spark_threshold_closure_slope=slope,
                split_mode=split_mode,
                regime_label=regime_label,
                validation_path=validation_path,
                expected_hash=str(raw.get("expected_hash") or "").strip(),
                action_packet_id=str(raw.get("action_packet_id") or "").strip(),
            )
        )
    return out


def main() -> None:
    args = parse_args()
    if int(args.headless_steps) <= 0:
        raise ValueError("--headless-steps must be > 0")
    if int(args.domain_adapt_interval) <= 0:
        raise ValueError("--domain-adapt-interval must be > 0")
    if float(args.domain_adapt_strength) < 0.0:
        raise ValueError("--domain-adapt-strength must be >= 0")
    if int(args.readback_field_interval) <= 0:
        raise ValueError("--readback-field-interval must be > 0")
    if int(args.readback_field_downsample) <= 0:
        raise ValueError("--readback-field-downsample must be > 0")

    case_config_path = (j7.ROOT / str(args.case_config_path)).resolve()
    if not case_config_path.exists():
        raise FileNotFoundError(f"Missing --case-config-path: {case_config_path}")
    cases = _load_cases(case_config_path)

    out_root = (j7.ROOT / str(args.out_root)).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not bool(args.allow_overwrite):
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. Use immutable root or pass --allow-overwrite."
        )
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    logs_dir = out_root / "logs"
    telemetry_dir = out_root / "telemetry"
    reports.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    telemetry_dir.mkdir(parents=True, exist_ok=True)

    devices = j7._parse_devices(args.cuda_devices)
    jobs: list[tuple[j7.CaseDef, str, Path]] = []
    for idx, case in enumerate(cases):
        cdef = j7.CaseDef(
            name=case.name,
            cell=case.cell,
            packet_id=case.packet_id,
            init_field=case.init_field,
            spark_threshold_closure_slope=float(case.spark_threshold_closure_slope),
            split_mode=case.split_mode,
            regime_label=case.regime_label,
            validation_path=case.validation_path,
            cadence=10,
            headless_steps=int(args.headless_steps),
            expected_hash=case.expected_hash,
            action_packet_id=case.action_packet_id,
        )
        device = devices[idx % len(devices)]
        jobs.append((cdef, device, logs_dir / f"{case.name}.log"))

    results = j7._run_jobs(
        jobs,
        domain_adapt_interval=int(args.domain_adapt_interval),
        domain_mode=str(args.domain_mode),
        domain_adapt_strength=float(args.domain_adapt_strength),
        homeostat_mode=str(args.homeostat_mode),
        telemetry_base_dir=str(telemetry_dir),
        readback_field_dump=bool(args.readback_field_dump),
        readback_field_interval=int(args.readback_field_interval),
        readback_field_downsample=int(args.readback_field_downsample),
        emit_video=(not bool(args.no_video)),
    )

    all_pass = all(bool(r.pass_basic) for r in results)
    checks = {
        "all_cases_basic_pass": all_pass,
        "all_rows_have_dt_hash": all(bool((r.run_summary or {}).get("dt_hash")) for r in results),
        "all_rows_have_divergence_report_id_hash": all(
            bool((r.run_summary or {}).get("appendix_c_instrumentation_divergence_report_id_hash"))
            for r in results
        ),
        "all_pass": all_pass,
    }

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": j7._now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_custom_family_source_runner",
        },
        "inputs": {
            "sim_path": j7._rel(j7.SIM),
            "split_policy_path": j7._rel(j7.SPLIT_POLICY_PATH),
            "split_policy_sha256": j7._sha256(j7.SPLIT_POLICY_PATH),
            "feedback_policy_path": j7._rel(j7.FEEDBACK_POLICY_PATH),
            "feedback_policy_sha256": j7._sha256(j7.FEEDBACK_POLICY_PATH),
            "case_config_path": j7._rel(case_config_path),
            "case_config_sha256": j7._sha256(case_config_path),
            "cuda_devices": list(devices),
            "headless_steps": int(args.headless_steps),
            "domain_adapt_interval": int(args.domain_adapt_interval),
            "domain_mode": str(args.domain_mode),
            "domain_adapt_strength": float(args.domain_adapt_strength),
            "homeostat_mode": str(args.homeostat_mode),
            "readback_field_dump": bool(args.readback_field_dump),
            "readback_field_interval": int(args.readback_field_interval),
            "readback_field_downsample": int(args.readback_field_downsample),
            "emit_video": bool(not args.no_video),
            "telemetry_base_dir": j7._rel(telemetry_dir),
        },
        "checks": checks,
        "cases": [
            {
                "name": res.case.name,
                "cuda_device": res.cuda_device,
                "command": res.command,
                "returncode": res.returncode,
                "pass_basic": res.pass_basic,
                "telemetry_path": res.telemetry_path,
                "field_dump_path": res.field_dump_path,
                "stdout_stderr_log": res.stdout_stderr_log,
                "run_summary_focus": {
                    "dt_policy": (res.run_summary or {}).get("dt_policy"),
                    "steps_total": (res.run_summary or {}).get("steps_total"),
                    "appendix_c_split_status_counts": (res.run_summary or {}).get("appendix_c_split_status_counts"),
                    "appendix_c_split_execute_action_fraction": (res.run_summary or {}).get(
                        "appendix_c_split_execute_action_fraction"
                    ),
                    "appendix_c_split_feedback_active_fraction": (res.run_summary or {}).get(
                        "appendix_c_split_feedback_active_fraction"
                    ),
                    "appendix_c_split_feedback_core_coupling_applied_fraction": (
                        (res.run_summary or {}).get("appendix_c_split_feedback_core_coupling_applied_fraction")
                    ),
                    "appendix_c_split_cumulative_support_budget_used_max": (
                        (res.run_summary or {}).get("appendix_c_split_cumulative_support_budget_used_max")
                    ),
                    "appendix_c_split_cumulative_daughter_count_max": (
                        (res.run_summary or {}).get("appendix_c_split_cumulative_daughter_count_max")
                    ),
                    "appendix_c_instrumentation_probe_excluded_by_rule": (
                        (res.run_summary or {}).get("appendix_c_instrumentation_probe_excluded_by_rule")
                    ),
                },
            }
            for res in results
        ],
    }

    rows_doc = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": summary["generated_at_utc"],
        "rows": [
            {
                "name": res.case.name,
                "cell": res.case.cell,
                "split_executed_count": j7._status_count(res.run_summary, "split_executed"),
                "feedback_active_fraction": j7._float_get(res.run_summary, "appendix_c_split_feedback_active_fraction"),
                "feedback_core_coupling_applied_fraction": j7._float_get(
                    res.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction"
                ),
                "cumulative_support_budget_used_max": j7._float_get(
                    res.run_summary, "appendix_c_split_cumulative_support_budget_used_max"
                ),
                "cumulative_daughter_count_max": j7._float_get(
                    res.run_summary, "appendix_c_split_cumulative_daughter_count_max"
                ),
                "dt_hash": (res.run_summary or {}).get("dt_hash"),
                "divergence_report_id_hash": (res.run_summary or {}).get(
                    "appendix_c_instrumentation_divergence_report_id_hash"
                ),
            }
            for res in results
        ],
    }

    summary_json = reports / f"{SUMMARY_SCHEMA_ID}.json"
    summary_md = reports / f"{SUMMARY_SCHEMA_ID}.md"
    rows_json = reports / f"{ROWS_SCHEMA_ID}.json"
    j7._write_json(summary_json, summary)
    j7._write_text(summary_md, j7._summary_md(summary))
    j7._write_json(rows_json, rows_doc)

    artifacts = [summary_json, summary_md, rows_json]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": j7._now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_custom_family_source_runner",
        },
        "artifacts": [j7._rel(p) for p in artifacts],
        "artifacts_sha256": {j7._rel(p): j7._sha256(p) for p in artifacts},
    }
    j7._write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(j7._rel(summary_json))


if __name__ == "__main__":
    main()
