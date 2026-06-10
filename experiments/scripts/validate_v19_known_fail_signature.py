#!/usr/bin/env python3
"""Validate the expected robustness-fail signature for the v19 known fail corner.

This validator is intentionally strict and exits non-zero when the expected
signature changes, so Section-5 matrix runs can treat the corner as a stable
known-bad envelope rather than silent drift.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _bool_str(value: bool) -> str:
    return "pass" if value else "fail"


def _validate(args: argparse.Namespace) -> tuple[bool, dict[str, Any]]:
    run_root = args.run_root.resolve()
    reports = run_root / "campaign" / "reports"
    verdict_path = reports / "2A.robustness_verdict.json"
    seed_matrix_path = reports / "2A.seed_matrix.json"
    if not verdict_path.exists():
        return False, {"error": f"missing {verdict_path}"}
    if not seed_matrix_path.exists():
        return False, {"error": f"missing {seed_matrix_path}"}

    verdict = _load_json(verdict_path)
    seed_matrix = _load_json(seed_matrix_path)

    checks: dict[str, Any] = {}
    checks["failure_code"] = verdict.get("failure_code")
    checks["expected_failure_code"] = "failed_robustness_pass_rate"
    checks["failure_code_ok"] = verdict.get("failure_code") == "failed_robustness_pass_rate"

    row_results: list[dict[str, Any]] = []
    for row in seed_matrix.get("rows", []):
        if str(row.get("row_kind")) != "sweep":
            continue
        row_path = Path(str(row.get("row_result_path", "")))
        if not row_path.exists():
            row_results.append(
                {
                    "row_id": row.get("row_id"),
                    "seed": row.get("seed"),
                    "status_reason_code": row.get("status_reason_code"),
                    "error": f"missing_row_result:{row_path}",
                }
            )
            continue
        payload = _load_json(row_path)
        metrics = payload.get("metrics", {})
        dt_fb = float(metrics.get("dt_adv_fallback_fraction", 0.0) or 0.0)
        emergency_fb = float(metrics.get("C_emergency_fallback_frac", 0.0) or 0.0)
        row_results.append(
            {
                "row_id": row.get("row_id"),
                "seed": row.get("seed"),
                "status": row.get("status"),
                "status_reason_code": row.get("status_reason_code"),
                "readback_guard_pass": metrics.get("readback_guard_pass"),
                "operator_shift_flag": metrics.get("operator_shift_flag"),
                "dt_adv_fallback_fraction": dt_fb,
                "C_emergency_fallback_frac": emergency_fb,
                "expectations_ok": (
                    str(row.get("status")) == "fail"
                    and str(row.get("status_reason_code")) == "robustness_core_gate_fail"
                    and metrics.get("readback_guard_pass") is False
                    and metrics.get("operator_shift_flag") is True
                    and dt_fb >= float(args.min_dt_fallback_fraction)
                    and emergency_fb <= float(args.max_emergency_fallback_fraction)
                ),
            }
        )

    sweep_count = len(row_results)
    checks["sweep_row_count"] = sweep_count
    checks["all_rows_present"] = all("error" not in row for row in row_results)
    checks["all_rows_match_signature"] = all(bool(row.get("expectations_ok")) for row in row_results)
    checks["rows"] = row_results
    checks["overall_ok"] = bool(
        checks["failure_code_ok"] and checks["all_rows_present"] and checks["all_rows_match_signature"]
    )

    report = {
        "schema_id": "v19_known_fail_signature_check_v1",
        "run_root": str(run_root),
        "expected_signature": {
            "2A_failure_code": "failed_robustness_pass_rate",
            "status_reason_code": "robustness_core_gate_fail",
            "readback_guard_pass": False,
            "operator_shift_flag": True,
            "min_dt_adv_fallback_fraction": float(args.min_dt_fallback_fraction),
            "max_C_emergency_fallback_frac": float(args.max_emergency_fallback_fraction),
        },
        "checks": checks,
    }
    return bool(checks["overall_ok"]), report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", type=Path, required=True, help="Nightly run root path.")
    parser.add_argument("--report-out", type=Path, required=True, help="Output JSON report path.")
    parser.add_argument("--min-dt-fallback-fraction", type=float, default=1.0)
    parser.add_argument("--max-emergency-fallback-fraction", type=float, default=0.0)
    args = parser.parse_args()

    ok, report = _validate(args)
    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    args.report_out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[{_bool_str(ok)}] report={args.report_out}")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
