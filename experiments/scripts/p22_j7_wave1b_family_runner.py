#!/usr/bin/env python3
"""Wave 1B family source runner based on P22 J7 surfaces (CUDA-first, no prepare-hash gate).

This emits P22-compatible summary/rows/manifest artifacts suitable for P23 import.
It intentionally keeps the same simulation flags/policy surfaces as the J7 runner,
but runs family execute lanes directly for substrate-family diagnostics.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import p22_j7_conservation_observer_closure_runner as j7


SUMMARY_SCHEMA_ID = "p22_j7_wave1b_family_source_summary_v1"
ROWS_SCHEMA_ID = "p22_j7_wave1b_family_source_rows_v1"
POLICY_ID = "p22_j7_wave1b_family_source_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S214-e090-i17-wave1b-family-source-2026-04-03-r1"


@dataclass(frozen=True)
class FamilyCase:
    name: str
    cell: str
    packet_id: str
    init_field: Path
    spark_threshold_closure_slope: float
    split_mode: str
    regime_label: str
    validation_path: str
    action_packet_id: str = ""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    p.add_argument("--allow-overwrite", action="store_true")
    p.add_argument("--cuda-devices", default="0,1,2,3")
    p.add_argument("--headless-steps", type=int, default=1000)
    p.add_argument("--domain-adapt-interval", type=int, default=3)
    p.add_argument("--readback-field-dump", action="store_true")
    p.add_argument("--readback-field-interval", type=int, default=1)
    p.add_argument("--readback-field-downsample", type=int, default=4)
    p.add_argument("--no-video", action="store_true")

    p.add_argument(
        "--baseline-init-field",
        default="outputs/landscapes/cell-1-nx512/init_field.npz",
    )
    p.add_argument(
        "--s5-init-field",
        default="outputs/landscapes/s5-asymmetric-annulus-nx512/init_field.npz",
    )
    p.add_argument(
        "--s6-init-field",
        default="outputs/landscapes/s6-periodic-seam-ring-nx512/init_field.npz",
    )
    p.add_argument(
        "--bridge-init-field",
        default="outputs/landscapes/cell-4-s5-asymmetric-annulus-nx512/init_field.npz",
    )
    return p.parse_args()


def _build_cases(args: argparse.Namespace) -> list[FamilyCase]:
    baseline = (j7.ROOT / str(args.baseline_init_field)).resolve()
    s5 = (j7.ROOT / str(args.s5_init_field)).resolve()
    s6 = (j7.ROOT / str(args.s6_init_field)).resolve()
    bridge = (j7.ROOT / str(args.bridge_init_field)).resolve()
    for p in (baseline, s5, s6, bridge):
        if not p.exists():
            raise FileNotFoundError(f"Missing init field: {p}")

    return [
        FamilyCase(
            name="wave1b_baseline_cell1_execute_r1",
            cell="cell1",
            packet_id=j7.CELL1_PACKET,
            init_field=baseline,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
        ),
        FamilyCase(
            name="wave1b_s5_execute_r1",
            cell="cell1",
            packet_id=j7.CELL1_PACKET,
            init_field=s5,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
        ),
        FamilyCase(
            name="wave1b_s6_execute_r1",
            cell="cell4",
            packet_id=j7.CELL4_PACKET,
            init_field=s6,
            spark_threshold_closure_slope=0.50,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
        ),
        FamilyCase(
            name="wave1b_bridge_cell4s5_execute_r1",
            cell="cell4",
            packet_id=j7.CELL4_PACKET,
            init_field=bridge,
            spark_threshold_closure_slope=0.50,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
        ),
        FamilyCase(
            name="wave1b_negative_control_execute",
            cell="cell1",
            packet_id=j7.CELL1_PACKET,
            init_field=baseline,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="negative_control",
            validation_path="authoritative_acceptance",
            action_packet_id=j7.NEGATIVE_PACKET,
        ),
    ]


def main() -> None:
    args = parse_args()
    if int(args.headless_steps) <= 0:
        raise ValueError("--headless-steps must be > 0")
    if int(args.domain_adapt_interval) <= 0:
        raise ValueError("--domain-adapt-interval must be > 0")
    if int(args.readback_field_interval) <= 0:
        raise ValueError("--readback-field-interval must be > 0")
    if int(args.readback_field_downsample) <= 0:
        raise ValueError("--readback-field-downsample must be > 0")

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
    cases = _build_cases(args)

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
            expected_hash="",
            action_packet_id=case.action_packet_id,
        )
        device = devices[idx % len(devices)]
        jobs.append((cdef, device, logs_dir / f"{case.name}.log"))

    results = j7._run_jobs(
        jobs,
        domain_adapt_interval=int(args.domain_adapt_interval),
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
            "phase": "appendix_je_j7_wave1b_family_source_runner",
        },
        "inputs": {
            "sim_path": j7._rel(j7.SIM),
            "split_policy_path": j7._rel(j7.SPLIT_POLICY_PATH),
            "split_policy_sha256": j7._sha256(j7.SPLIT_POLICY_PATH),
            "feedback_policy_path": j7._rel(j7.FEEDBACK_POLICY_PATH),
            "feedback_policy_sha256": j7._sha256(j7.FEEDBACK_POLICY_PATH),
            "cuda_devices": list(devices),
            "headless_steps": int(args.headless_steps),
            "domain_adapt_interval": int(args.domain_adapt_interval),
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
            "phase": "appendix_je_j7_wave1b_family_source_runner",
        },
        "artifacts": [j7._rel(p) for p in artifacts],
        "artifacts_sha256": {j7._rel(p): j7._sha256(p) for p in artifacts},
    }
    j7._write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(j7._rel(summary_json))


if __name__ == "__main__":
    main()
