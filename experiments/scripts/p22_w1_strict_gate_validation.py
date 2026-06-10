#!/usr/bin/env python3
"""W1 strict-gate validation matrix for Appendix F-A action-layer wiring."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
PYTHON = ROOT / "venv" / "bin" / "python"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_w1_strict_gate_validation_summary_v1"
POLICY_ID = "p22_w1_strict_gate_validation_policy_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S054-e024-i13-w1-strict-gate-validation-2026-03-20-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--headless-steps",
    "1",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "10",
    "--no-vispy",
    "--seed",
    "1",
    "--normal-form-witness-enabled",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--appendix-c-event-enabled",
]


@dataclass
class CaseDef:
    name: str
    extra_args: list[str]
    expect_success: bool
    expect_error_substring: str | None = None


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_jsonl_last(path: Path, stage: str) -> dict[str, Any] | None:
    if not path.exists():
        return None
    last: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(payload.get("stage") or "") == stage:
                last = payload
    return last


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def _run_case(case: CaseDef) -> dict[str, Any]:
    cmd = COMMON_ARGS + case.extra_args
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-w1")
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout + proc.stderr
    telemetry_path = _extract_telemetry_path(out)
    run_summary = _read_jsonl_last(telemetry_path, "run_summary") if telemetry_path else None
    step_payload = _read_jsonl_last(telemetry_path, "post_core_pre_closure") if telemetry_path else None
    error_contains = (
        case.expect_error_substring in out
        if case.expect_error_substring is not None
        else True
    )
    pass_basic = (proc.returncode == 0) if case.expect_success else (proc.returncode != 0)
    return {
        "name": case.name,
        "command": cmd,
        "returncode": int(proc.returncode),
        "expect_success": bool(case.expect_success),
        "expect_error_substring": case.expect_error_substring,
        "error_contains_expected_substring": bool(error_contains),
        "pass_basic": bool(pass_basic and error_contains),
        "telemetry_path": str(telemetry_path) if telemetry_path is not None else None,
        "run_summary": run_summary,
        "step_payload": step_payload,
    }


def _series_from_counts_json(raw: Any) -> dict[str, int]:
    if isinstance(raw, dict):
        return {str(k): int(v) for k, v in raw.items()}
    if isinstance(raw, str):
        try:
            payload = json.loads(raw)
            if isinstance(payload, dict):
                return {str(k): int(v) for k, v in payload.items()}
        except json.JSONDecodeError:
            pass
    return {}


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    action_disabled = cases["action_disabled"]
    missing_policy = cases["action_enabled_missing_policy_path"]
    wrong_lineage = cases["policy_present_wrong_event_lineage"]
    stable_enabled = cases["admissible_stable_packet"]
    prohibited = cases["prohibited_tranche_packet"]
    negative = cases["negative_control_packet"]
    unknown_packet = cases["unknown_packet_id"]

    checks: dict[str, bool] = {}
    checks["action_disabled_basic_pass"] = bool(action_disabled["pass_basic"])
    checks["missing_policy_fail_closed_pass"] = bool(missing_policy["pass_basic"])
    checks["wrong_lineage_fail_closed_pass"] = bool(wrong_lineage["pass_basic"])

    rs_disabled = action_disabled.get("run_summary") or {}
    rs_stable = stable_enabled.get("run_summary") or {}
    sp_stable = stable_enabled.get("step_payload") or {}
    rs_prohibited = prohibited.get("run_summary") or {}
    rs_negative = negative.get("run_summary") or {}
    sp_unknown = unknown_packet.get("step_payload") or {}

    checks["stable_enabled_basic_pass"] = bool(stable_enabled["pass_basic"])
    checks["prohibited_basic_pass"] = bool(prohibited["pass_basic"])
    checks["negative_control_basic_pass"] = bool(negative["pass_basic"])
    checks["unknown_packet_basic_pass"] = bool(unknown_packet["pass_basic"])

    # Event/action non-override check: event aggregates should remain equal with and without action layer.
    checks["event_non_override_aggregate_pass"] = (
        str(rs_disabled.get("appendix_c_event_status_counts_json") or "")
        == str(rs_stable.get("appendix_c_event_status_counts_json") or "")
        and str(rs_disabled.get("appendix_c_event_reason_counts_json") or "")
        == str(rs_stable.get("appendix_c_event_reason_counts_json") or "")
    )

    # Strict fail-closed on policy/lineage mismatch is process-level error.
    checks["policy_lineage_fail_fast_pass"] = bool(
        missing_policy["returncode"] != 0 and wrong_lineage["returncode"] != 0
    )

    # Non-admissible rows keep action runtime bounded to none.
    checks["non_admissible_runtime_none_pass"] = bool(
        float(rs_prohibited.get("appendix_c_action_preview_action_fraction") or 0.0) == 0.0
        and float(rs_negative.get("appendix_c_action_preview_action_fraction") or 0.0) == 0.0
        and str(sp_unknown.get("appendix_c_action_runtime_action") or "none") == "none"
    )

    # Unknown packet id must fail closed at action layer.
    checks["unknown_packet_fail_closed_reason_pass"] = bool(
        str(sp_unknown.get("appendix_c_action_status") or "none") == "none"
        and str(sp_unknown.get("appendix_c_action_reason") or "").startswith("fatal_fail_closed")
    )

    # Preview payload bounded/non-leaking in non-admissible rows.
    checks["preview_payload_bounded_non_admissible_pass"] = bool(
        int(sp_stable.get("appendix_c_action_primary_daughter_count") or 0) >= 0
        and (sp_unknown.get("appendix_c_action_primary_daughter_count") in (0, None))
        and sp_unknown.get("appendix_c_action_preview_support_bbox") in (None, [])
    )

    # Baseline id deterministic population from policy lineage.
    checks["matched_baseline_deterministic_pass"] = bool(
        str(sp_stable.get("appendix_c_action_matched_baseline_id") or "")
        == "p22_appendix_e_runtime_expected_set_v3_stable_broadening_fullmatrix"
    )

    # Primary/secondary semantics lock.
    checks["primary_secondary_target_lock_pass"] = bool(
        str(sp_stable.get("appendix_c_action_primary_target_kind") or "")
        == "later_daughter_support_centroids"
        and bool(sp_stable.get("appendix_c_action_secondary_cannot_override_primary")) is True
    )

    # Mechanical neutrality observed flag present and true when enabled.
    checks["mechanical_neutrality_flag_pass"] = bool(
        bool(sp_stable.get("appendix_c_action_mechanical_neutrality_expected")) is True
        and bool(sp_stable.get("appendix_c_action_mechanical_neutrality_observed")) is True
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 W1 Strict Gate Validation",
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
    lines.extend(["", "## Cases", ""])
    for case in summary["cases"]:
        lines.append(
            f"- `{case['name']}`: rc={case['returncode']} pass_basic={case['pass_basic']} "
            f"telemetry={case['telemetry_path'] or 'none'}"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return __import__("hashlib").sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    cases = [
        CaseDef(
            name="action_disabled",
            extra_args=["--appendix-c-event-regime-label", "routeb_legible_split_support"],
            expect_success=True,
        ),
        CaseDef(
            name="action_enabled_missing_policy_path",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-path",
                "/tmp/p22_missing_action_policy.json",
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=False,
            expect_error_substring="Action policy file not found",
        ),
        CaseDef(
            name="policy_present_wrong_event_lineage",
            extra_args=[
                "--appendix-c-event-policy-id",
                "p22_wrong_event_policy",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-enabled",
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=False,
            expect_error_substring="is not allowed by action policy",
        ),
        CaseDef(
            name="admissible_stable_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-enabled",
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="prohibited_tranche_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "interface_replacement_split_adjacent",
                "--appendix-c-action-enabled",
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="negative_control_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "negative_control",
                "--appendix-c-action-enabled",
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="unknown_packet_id",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-enabled",
                "--appendix-c-action-packet-id",
                "unknown::packet",
            ],
            expect_success=True,
        ),
    ]

    results = [_run_case(case) for case in cases]
    by_name = {entry["name"]: entry for entry in results}
    checks = _build_checks(by_name)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w1_strict_gate_validation",
        },
        "checks": checks,
        "cases": results,
    }

    summary_json = reports / "p22_w1_strict_gate_validation_summary_v1.json"
    summary_md = reports / "p22_w1_strict_gate_validation_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w1_strict_gate_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
