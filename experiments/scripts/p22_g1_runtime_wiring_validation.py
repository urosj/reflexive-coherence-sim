#!/usr/bin/env python3
"""G1 runtime wiring validation for Appendix G-A seedable action layer."""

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
ACTION_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_action"
    / "p22_appendix_c_action_policy_bifurcation_seedable_v1.json"
)
SUMMARY_SCHEMA_ID = "p22_g1_runtime_wiring_validation_summary_v1"
POLICY_ID = "p22_g1_runtime_wiring_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S066-e030-i14-appendixga-g1-runtime-wiring-2026-03-20-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--headless-steps",
    "20",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "100",
    "--no-vispy",
    "--seed",
    "1",
    "--normal-form-witness-enabled",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--normal-form-witness-every-n-steps",
    "1",
    "--appendix-c-event-enabled",
    "--appendix-c-event-policy-id",
    "p22_appendix_c_event_policy_report_only_v1",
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


def _read_jsonl_rows(path: Path, stage: str) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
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
                rows.append(payload)
    return rows


def _action_status_rank(status: str) -> int:
    order = {
        "none": 0,
        "candidate": 1,
        "bifurcation_preview_only": 2,
        "bifurcation_seedable_only": 3,
    }
    return int(order.get(status, -1))


def _event_status_rank(status: str) -> int:
    order = {
        "none": 0,
        "candidate": 1,
        "semantic_event_report_only": 2,
    }
    return int(order.get(status, -1))


def _select_decisive_step(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not rows:
        return None
    return max(
        rows,
        key=lambda row: (
            _action_status_rank(str(row.get("appendix_c_action_status") or "none")),
            _event_status_rank(str(row.get("appendix_c_event_status") or "none")),
            int(row.get("normal_form_step") or row.get("step") or 0),
        ),
    )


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
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-g1")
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
    sampled_rows = _read_jsonl_rows(telemetry_path, "post_core_pre_closure") if telemetry_path else []
    step_payload = _select_decisive_step(sampled_rows)
    error_contains = (
        case.expect_error_substring in out if case.expect_error_substring is not None else True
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
        "sampled_row_count": int(len(sampled_rows)),
    }


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    disabled = cases["action_disabled"]
    stable = cases["seedable_enabled_stable_packet"]
    prohibited = cases["seedable_enabled_prohibited_tranche_packet"]
    negative = cases["seedable_enabled_negative_control_packet"]

    rs_disabled = disabled.get("run_summary") or {}
    rs_stable = stable.get("run_summary") or {}
    sp_disabled = disabled.get("step_payload") or {}
    sp_stable = stable.get("step_payload") or {}
    sp_prohibited = prohibited.get("step_payload") or {}
    sp_negative = negative.get("step_payload") or {}

    checks: dict[str, bool] = {}
    checks["action_disabled_basic_pass"] = bool(disabled.get("pass_basic"))
    checks["stable_basic_pass"] = bool(stable.get("pass_basic"))
    checks["prohibited_basic_pass"] = bool(prohibited.get("pass_basic"))
    checks["negative_basic_pass"] = bool(negative.get("pass_basic"))

    checks["seedable_fields_emitted_pass"] = bool(
        str(sp_stable.get("appendix_c_action_status") or "") == "bifurcation_seedable_only"
        and str(sp_stable.get("appendix_c_action_runtime_action") or "")
        == "bifurcation_seedable_only"
        and int(sp_stable.get("appendix_c_action_support_seed_count") or 0) >= 2
        and isinstance(sp_stable.get("appendix_c_action_support_seed_footprints"), list)
        and isinstance(sp_stable.get("appendix_c_action_support_seed_strengths"), list)
        and str(sp_stable.get("appendix_c_action_support_seed_budget_policy_id") or "")
        == "p22_appendix_c_action_support_seed_budget_policy_v1"
    )

    checks["boundedness_vs_neutrality_semantics_pass"] = bool(
        str(sp_stable.get("appendix_c_action_mechanical_neutrality_semantics") or "")
        == "split_transition_neutrality_only"
        and bool(sp_stable.get("appendix_c_action_boundedness_expected")) is True
        and bool(sp_stable.get("appendix_c_action_boundedness_observed")) is True
    )

    checks["event_non_override_pass"] = bool(
        str(sp_disabled.get("appendix_c_event_status") or "")
        == str(sp_stable.get("appendix_c_event_status") or "")
        and str(sp_disabled.get("appendix_c_event_reason") or "")
        == str(sp_stable.get("appendix_c_event_reason") or "")
        and str(sp_disabled.get("appendix_c_event_runtime_action") or "")
        == str(sp_stable.get("appendix_c_event_runtime_action") or "")
    )

    checks["action_layer_additive_pass"] = bool(
        str(rs_disabled.get("shadow_partition_policy_id") or "")
        == str(rs_stable.get("shadow_partition_policy_id") or "")
        and str(rs_disabled.get("shadow_split_semantics") or "")
        == str(rs_stable.get("shadow_split_semantics") or "")
        and str(rs_disabled.get("appendix_c_event_status_counts_json") or "")
        == str(rs_stable.get("appendix_c_event_status_counts_json") or "")
        and str(rs_disabled.get("appendix_c_event_reason_counts_json") or "")
        == str(rs_stable.get("appendix_c_event_reason_counts_json") or "")
    )

    checks["primary_secondary_target_discipline_pass"] = bool(
        str(sp_stable.get("appendix_c_action_primary_target_kind") or "")
        == "later_daughter_support_centroids"
        and str(sp_stable.get("appendix_c_action_secondary_target_kind") or "")
        == "local_extrema_supplemental_only"
        and bool(sp_stable.get("appendix_c_action_secondary_cannot_override_primary")) is True
    )

    checks["non_admissible_seedable_rows_remain_none_pass"] = bool(
        str(sp_prohibited.get("appendix_c_action_status") or "none") == "none"
        and str(sp_prohibited.get("appendix_c_action_runtime_action") or "none") == "none"
        and int(sp_prohibited.get("appendix_c_action_support_seed_count") or 0) == 0
        and str(sp_negative.get("appendix_c_action_status") or "none") == "none"
        and str(sp_negative.get("appendix_c_action_runtime_action") or "none") == "none"
        and int(sp_negative.get("appendix_c_action_support_seed_count") or 0) == 0
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 G1 Runtime Wiring Validation",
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
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_stable_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                "--appendix-c-action-policy-path",
                str(ACTION_POLICY_PATH),
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_prohibited_tranche_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "interface_replacement_split_adjacent",
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                "--appendix-c-action-policy-path",
                str(ACTION_POLICY_PATH),
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_negative_control_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "negative_control",
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                "--appendix-c-action-policy-path",
                str(ACTION_POLICY_PATH),
                "--appendix-c-action-packet-id",
                "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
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
            "phase": "appendix_ga_g1_runtime_wiring_validation",
        },
        "checks": checks,
        "cases": results,
    }

    summary_json = reports / "p22_g1_runtime_wiring_validation_summary_v1.json"
    summary_md = reports / "p22_g1_runtime_wiring_validation_summary_v1.md"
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
            "phase": "appendix_ga_g1_runtime_wiring_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
