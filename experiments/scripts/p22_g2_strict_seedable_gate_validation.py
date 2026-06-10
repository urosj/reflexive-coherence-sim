#!/usr/bin/env python3
"""G2 strict seedable activation-gate validation for Appendix G-A."""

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
SEEDABLE_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_action"
    / "p22_appendix_c_action_policy_bifurcation_seedable_v1.json"
)
SUMMARY_SCHEMA_ID = "p22_g2_strict_seedable_gate_validation_summary_v1"
POLICY_ID = "p22_g2_strict_seedable_gate_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S067-e031-i14-appendixga-g2-strict-seedable-gate-2026-03-20-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"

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


def _focus_run_summary(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keys = [
        "appendix_c_event_policy_id",
        "normal_form_witness_policy_id",
        "appendix_c_action_policy_id",
        "appendix_c_action_packet_id",
        "appendix_c_action_packet_level_preview_required",
        "appendix_c_action_packet_level_seedable_required",
        "appendix_c_action_requires_preview_admissibility_under_preview_lineage",
        "appendix_c_action_preview_gate_precedes_seedable_gate",
        "appendix_c_action_seedable_gate_self_referential_forbidden",
        "appendix_c_action_seedable_gate_requires_preview_admissible",
        "appendix_c_action_allowed_failure_codes",
        "appendix_c_action_failure_code_strict_for_authoritative",
        "appendix_c_action_support_seed_budget_policy_id",
        "appendix_c_action_support_seed_cumulative_bounded",
        "appendix_c_action_support_seed_require_nonleaking",
        "appendix_c_action_status_counts_json",
        "appendix_c_action_reason_counts_json",
        "appendix_c_action_seedable_action_fraction",
    ]
    return {k: run.get(k) for k in keys}


def _focus_step_payload(step: dict[str, Any] | None) -> dict[str, Any] | None:
    if step is None:
        return None
    keys = [
        "appendix_c_event_status",
        "appendix_c_event_reason",
        "appendix_c_event_runtime_action",
        "appendix_c_event_witness_positive",
        "appendix_c_event_routeb_support_present",
        "appendix_c_event_window_stability_present",
        "appendix_c_event_topology_compatible",
        "appendix_c_event_primary_target_admissible",
        "appendix_c_action_status",
        "appendix_c_action_reason",
        "appendix_c_action_runtime_action",
        "appendix_c_action_packet_admissible",
        "appendix_c_action_packet_admissibility_reason",
        "appendix_c_action_failure_uncertainty_code",
        "appendix_c_action_regime_tranche",
        "appendix_c_action_support_seed_count",
        "appendix_c_action_support_seed_footprints",
        "appendix_c_action_support_seed_strengths",
        "appendix_c_action_support_seed_nonleaking",
        "appendix_c_action_support_seed_budget",
        "appendix_c_action_support_seed_budget_policy_id",
        "appendix_c_action_seedable_build_reason",
        "appendix_c_action_preview_build_reason",
        "appendix_c_action_primary_target_kind",
        "appendix_c_action_secondary_target_kind",
        "appendix_c_action_secondary_cannot_override_primary",
    ]
    return {k: step.get(k) for k in keys}


def _run_case(case: CaseDef) -> dict[str, Any]:
    cmd = COMMON_ARGS + case.extra_args
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-g2")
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
        "run_summary": _focus_run_summary(run_summary),
        "step_payload": _focus_step_payload(step_payload),
        "sampled_row_count": int(len(sampled_rows)),
    }


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    stable = cases["seedable_enabled_stable_packet"]
    interface_case = cases["seedable_enabled_interface_replacement_packet"]
    blocked_case = cases["seedable_enabled_blocked_partial_packet"]
    negative = cases["seedable_enabled_negative_control_packet"]
    unknown = cases["seedable_enabled_unknown_packet_id"]
    fallback = cases["seedable_fallback_preview_only_case"]
    wrong_event = cases["preflight_wrong_event_policy_id"]
    wrong_witness = cases["preflight_wrong_witness_policy_id"]

    rs_stable = stable.get("run_summary") or {}
    sp_stable = stable.get("step_payload") or {}
    sp_interface = interface_case.get("step_payload") or {}
    sp_blocked = blocked_case.get("step_payload") or {}
    sp_negative = negative.get("step_payload") or {}
    sp_unknown = unknown.get("step_payload") or {}
    sp_fallback = fallback.get("step_payload") or {}

    checks: dict[str, bool] = {}
    checks["stable_case_basic_pass"] = bool(stable.get("pass_basic"))
    checks["interface_case_basic_pass"] = bool(interface_case.get("pass_basic"))
    checks["blocked_case_basic_pass"] = bool(blocked_case.get("pass_basic"))
    checks["negative_case_basic_pass"] = bool(negative.get("pass_basic"))
    checks["unknown_packet_case_basic_pass"] = bool(unknown.get("pass_basic"))
    checks["fallback_case_basic_pass"] = bool(fallback.get("pass_basic"))
    checks["preflight_wrong_event_fail_fast_pass"] = bool(wrong_event.get("pass_basic"))
    checks["preflight_wrong_witness_fail_fast_pass"] = bool(wrong_witness.get("pass_basic"))

    checks["strict_gate_seedable_pass_path"] = bool(
        str(sp_stable.get("appendix_c_action_status") or "") == "bifurcation_seedable_only"
        and str(sp_stable.get("appendix_c_action_runtime_action") or "")
        == "bifurcation_seedable_only"
        and bool(sp_stable.get("appendix_c_event_witness_positive")) is True
        and str(sp_stable.get("appendix_c_event_status") or "") == "semantic_event_report_only"
        and bool(sp_stable.get("appendix_c_event_routeb_support_present")) is True
        and bool(sp_stable.get("appendix_c_event_window_stability_present")) is True
        and bool(sp_stable.get("appendix_c_event_topology_compatible")) is True
        and bool(sp_stable.get("appendix_c_event_primary_target_admissible")) is True
        and str(sp_stable.get("appendix_c_action_failure_uncertainty_code") or "") == "none"
        and bool(sp_stable.get("appendix_c_action_packet_admissible")) is True
        and str(sp_stable.get("appendix_c_action_packet_admissibility_reason") or "")
        == "packet_admissible_seedable"
    )

    budget = sp_stable.get("appendix_c_action_support_seed_budget") or {}
    checks["seed_budget_bounds_pass"] = bool(
        int(sp_stable.get("appendix_c_action_support_seed_count") or 0) >= 2
        and bool(sp_stable.get("appendix_c_action_support_seed_nonleaking")) is True
        and str(sp_stable.get("appendix_c_action_support_seed_budget_policy_id") or "")
        == "p22_appendix_c_action_support_seed_budget_policy_v1"
        and str(budget.get("policy_id") or "") == "p22_appendix_c_action_support_seed_budget_policy_v1"
        and bool(budget.get("cumulative_bounded")) is True
        and bool(budget.get("require_nonleaking")) is True
    )

    checks["policy_pin_and_resolution_contract_pass"] = bool(
        str(rs_stable.get("appendix_c_event_policy_id") or "")
        == "p22_appendix_c_event_policy_report_only_v1"
        and str(rs_stable.get("normal_form_witness_policy_id") or "")
        == "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"
        and str(rs_stable.get("appendix_c_action_policy_id") or "")
        == "p22_appendix_c_action_policy_bifurcation_seedable_v1"
        and bool(rs_stable.get("appendix_c_action_requires_preview_admissibility_under_preview_lineage"))
        is True
        and bool(rs_stable.get("appendix_c_action_preview_gate_precedes_seedable_gate")) is True
        and bool(rs_stable.get("appendix_c_action_seedable_gate_self_referential_forbidden")) is True
        and bool(rs_stable.get("appendix_c_action_seedable_gate_requires_preview_admissible")) is True
    )

    checks["prohibited_tranches_and_negative_fail_closed_pass"] = bool(
        str(sp_interface.get("appendix_c_action_status") or "none") == "none"
        and str(sp_interface.get("appendix_c_action_runtime_action") or "none") == "none"
        and str(sp_blocked.get("appendix_c_action_status") or "none") == "none"
        and str(sp_blocked.get("appendix_c_action_runtime_action") or "none") == "none"
        and str(sp_negative.get("appendix_c_action_status") or "none") == "none"
        and str(sp_negative.get("appendix_c_action_runtime_action") or "none") == "none"
        and str(sp_negative.get("appendix_c_action_reason") or "") == "fatal_fail_closed"
    )

    checks["unknown_packet_fail_closed_pass"] = bool(
        str(sp_unknown.get("appendix_c_action_status") or "none") == "none"
        and str(sp_unknown.get("appendix_c_action_runtime_action") or "none") == "none"
        and str(sp_unknown.get("appendix_c_action_reason") or "") == "fatal_fail_closed"
    )

    checks["downgrade_preview_fallback_pass"] = bool(
        str(sp_fallback.get("appendix_c_action_status") or "") == "bifurcation_preview_only"
        and str(sp_fallback.get("appendix_c_action_runtime_action") or "") == "bifurcation_preview_only"
        and str(sp_fallback.get("appendix_c_action_reason") or "")
        == "seedable_blocked_preview_fallback"
        and str(sp_fallback.get("appendix_c_action_seedable_build_reason") or "")
        == "seedable_blocked_preview_fallback"
        and bool(sp_fallback.get("appendix_c_action_packet_admissible")) is True
        and str(sp_fallback.get("appendix_c_action_packet_admissibility_reason") or "")
        == "packet_admissible_preview"
        and int(sp_fallback.get("appendix_c_action_support_seed_count") or 0) == 0
    )

    checks["fallback_preserves_event_semantics_pass"] = bool(
        str(sp_fallback.get("appendix_c_event_status") or "") == "semantic_event_report_only"
        and str(sp_fallback.get("appendix_c_event_runtime_action") or "") == "emit_only"
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 G2 Strict Seedable Gate Validation",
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


def _build_fallback_probe_policy(out_root: Path) -> tuple[str, Path, bool]:
    base = json.loads(SEEDABLE_POLICY_PATH.read_text(encoding="utf-8"))
    fallback_id = "p22_appendix_c_action_policy_bifurcation_seedable_g2_fallback_probe_v1"
    base["policy_id"] = fallback_id
    base["probe_metadata"] = {
        "non_authoritative_probe": True,
        "authoritative_lineage_replacement_allowed": False,
        "purpose": "g2_downgrade_behavior_validation_only",
    }
    contract = base.setdefault("policy_contract", {})
    support_seed_budget = contract.setdefault("support_seed_budget_contract", {})
    support_seed_budget["budget_policy_id"] = ""
    support_seed_budget["cumulative_bounded"] = True
    support_seed_budget["require_nonleaking"] = True
    path = out_root / "policies" / f"{fallback_id}.json"
    _write_json(path, base)
    return fallback_id, path, bool(base["probe_metadata"]["non_authoritative_probe"])


def _seedable_action_args(policy_id: str, policy_path: Path, packet_id: str) -> list[str]:
    return [
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        policy_id,
        "--appendix-c-action-policy-path",
        str(policy_path),
        "--appendix-c-action-packet-id",
        packet_id,
    ]


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    fallback_policy_id, fallback_policy_path, fallback_non_authoritative = _build_fallback_probe_policy(out_root)

    cases = [
        CaseDef(
            name="seedable_enabled_stable_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    STABLE_PACKET,
                ),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_interface_replacement_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "interface_replacement_split_adjacent",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    STABLE_PACKET,
                ),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_blocked_partial_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "blocked_split_adjacent",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    STABLE_PACKET,
                ),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_negative_control_packet",
            extra_args=[
                "--appendix-c-event-regime-label",
                "negative_control",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    STABLE_PACKET,
                ),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_enabled_unknown_packet_id",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    "unknown::packet",
                ),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="seedable_fallback_preview_only_case",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                *_seedable_action_args(
                    fallback_policy_id,
                    fallback_policy_path,
                    STABLE_PACKET,
                ),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="preflight_wrong_event_policy_id",
            extra_args=[
                "--appendix-c-event-policy-id",
                "p22_wrong_event_policy",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    STABLE_PACKET,
                ),
            ],
            expect_success=False,
            expect_error_substring="is not allowed by action policy",
        ),
        CaseDef(
            name="preflight_wrong_witness_policy_id",
            extra_args=[
                "--normal-form-witness-policy-id",
                "p22_normal_form_witness_policy_v1",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                *_seedable_action_args(
                    "p22_appendix_c_action_policy_bifurcation_seedable_v1",
                    SEEDABLE_POLICY_PATH,
                    STABLE_PACKET,
                ),
            ],
            expect_success=False,
            expect_error_substring="is not allowed by action policy",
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
            "phase": "appendix_ga_g2_strict_seedable_gate_validation",
        },
        "policy_probe_artifacts": {
            "fallback_probe_policy_id": fallback_policy_id,
            "fallback_probe_policy_path": _rel(fallback_policy_path),
            "fallback_probe_non_authoritative": bool(fallback_non_authoritative),
        },
        "checks": checks,
        "cases": results,
    }

    summary_json = reports / "p22_g2_strict_seedable_gate_validation_summary_v1.json"
    summary_md = reports / "p22_g2_strict_seedable_gate_validation_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md, fallback_policy_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g2_strict_seedable_gate_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
