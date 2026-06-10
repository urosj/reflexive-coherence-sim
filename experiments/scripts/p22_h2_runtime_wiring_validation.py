#!/usr/bin/env python3
"""Appendix H-A H2 runtime wiring validation."""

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
SEEDABLE_POLICY_ID = "p22_appendix_c_action_policy_bifurcation_seedable_v1"
SEEDABLE_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_action" / f"{SEEDABLE_POLICY_ID}.json"
)
INSTRUMENTATION_POLICY_ID = "p22_appendix_c_instrumentation_policy_split_era_validation_v1"
INSTRUMENTATION_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_instrumentation"
    / f"{INSTRUMENTATION_POLICY_ID}.json"
)

SUMMARY_SCHEMA_ID = "p22_h2_runtime_wiring_validation_summary_v1"
POLICY_ID = "p22_h2_runtime_wiring_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S076-e037-i15-appendixha-h2-runtime-wiring-2026-03-20-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
NEGATIVE_PACKET = "negative_control::cell1"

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
    "--appendix-c-action-enabled",
    "--appendix-c-action-policy-id",
    SEEDABLE_POLICY_ID,
    "--appendix-c-action-policy-path",
    str(SEEDABLE_POLICY_PATH),
]

INSTRUMENTATION_STEP_KEYS = [
    "appendix_c_instrumentation_status",
    "appendix_c_instrumentation_reason",
    "appendix_c_instrumentation_runtime_action",
    "appendix_c_instrumentation_validation_path",
    "appendix_c_instrumentation_authoritative_case",
    "appendix_c_instrumentation_non_authoritative_probe_case",
    "appendix_c_instrumentation_legacy_observer_emitted",
    "appendix_c_instrumentation_split_aware_observer_emitted",
    "appendix_c_instrumentation_observer_agreement_class",
    "appendix_c_instrumentation_observer_divergence_count",
    "appendix_c_instrumentation_observer_divergence_report_id",
    "appendix_c_instrumentation_sample_denominator_kind",
    "appendix_c_instrumentation_route_semantics_status",
    "appendix_c_instrumentation_window_semantics_status",
    "appendix_c_instrumentation_topology_semantics_status",
    "appendix_c_instrumentation_blocked_semantics_status",
    "appendix_c_instrumentation_acceptance_eligible",
    "appendix_c_instrumentation_classification_determinism_pass",
    "appendix_c_instrumentation_semantic_projection_determinism_pass",
]

INSTRUMENTATION_RUN_KEYS = [
    "appendix_c_instrumentation_enabled",
    "appendix_c_instrumentation_policy_id",
    "appendix_c_instrumentation_policy_path",
    "appendix_c_instrumentation_policy_sha256",
    "appendix_c_instrumentation_mode",
    "appendix_c_instrumentation_validation_path",
    "appendix_c_instrumentation_sample_denominator_kind",
    "appendix_c_instrumentation_reinterpretation_status_enum_lock",
    "appendix_c_instrumentation_status_counts_json",
    "appendix_c_instrumentation_reason_counts_json",
    "appendix_c_instrumentation_validation_path_counts_json",
    "appendix_c_instrumentation_route_status_counts_json",
    "appendix_c_instrumentation_window_status_counts_json",
    "appendix_c_instrumentation_topology_status_counts_json",
    "appendix_c_instrumentation_blocked_status_counts_json",
    "appendix_c_instrumentation_divergence_report_id_hash",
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


def _focus_step(step: dict[str, Any] | None) -> dict[str, Any] | None:
    if step is None:
        return None
    keep = list(INSTRUMENTATION_STEP_KEYS) + [
        "appendix_c_event_status",
        "appendix_c_event_reason",
        "appendix_c_event_runtime_action",
        "appendix_c_action_status",
        "appendix_c_action_reason",
        "appendix_c_action_runtime_action",
    ]
    return {k: step.get(k) for k in keep}


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keep = list(INSTRUMENTATION_RUN_KEYS) + [
        "shadow_partition_policy_id",
        "shadow_split_semantics",
        "appendix_c_event_status_counts_json",
        "appendix_c_event_reason_counts_json",
        "appendix_c_action_status_counts_json",
        "appendix_c_action_reason_counts_json",
        "appendix_c_action_preview_policy_id_lineage",
    ]
    return {k: run.get(k) for k in keep}


def _run_case(case: CaseDef) -> dict[str, Any]:
    cmd = COMMON_ARGS + case.extra_args
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-h2")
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
        "run_summary": _focus_run(run_summary),
        "step_payload": _focus_step(step_payload),
    }


def _read_sim_text() -> str:
    return SIM.read_text(encoding="utf-8")


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    base = cases["instrumentation_disabled_baseline"]
    auth1 = cases["instrumentation_enabled_authoritative_r1"]
    auth2 = cases["instrumentation_enabled_authoritative_r2"]
    probe = cases["instrumentation_enabled_probe"]

    rs_base = base.get("run_summary") or {}
    rs_auth1 = auth1.get("run_summary") or {}
    rs_auth2 = auth2.get("run_summary") or {}
    rs_probe = probe.get("run_summary") or {}
    sp_base = base.get("step_payload") or {}
    sp_auth1 = auth1.get("step_payload") or {}
    sp_auth2 = auth2.get("step_payload") or {}
    sp_probe = probe.get("step_payload") or {}

    enum_lock = rs_auth1.get("appendix_c_instrumentation_reinterpretation_status_enum_lock") or []
    enum_set = set(str(x) for x in enum_lock)
    route_status = str(sp_auth1.get("appendix_c_instrumentation_route_semantics_status") or "")
    window_status = str(sp_auth1.get("appendix_c_instrumentation_window_semantics_status") or "")
    topology_status = str(sp_auth1.get("appendix_c_instrumentation_topology_semantics_status") or "")
    blocked_status = str(sp_auth1.get("appendix_c_instrumentation_blocked_semantics_status") or "")

    sim_text = _read_sim_text()

    checks: dict[str, bool] = {}
    checks["baseline_case_basic_pass"] = bool(base.get("pass_basic"))
    checks["authoritative_r1_case_basic_pass"] = bool(auth1.get("pass_basic"))
    checks["authoritative_r2_case_basic_pass"] = bool(auth2.get("pass_basic"))
    checks["probe_case_basic_pass"] = bool(probe.get("pass_basic"))

    checks["instrumentation_fields_emitted_pass"] = bool(
        all(key in sp_auth1 for key in INSTRUMENTATION_STEP_KEYS)
        and all(key in rs_auth1 for key in INSTRUMENTATION_RUN_KEYS)
        and str(rs_auth1.get("appendix_c_instrumentation_policy_id") or "") == INSTRUMENTATION_POLICY_ID
    )
    checks["authoritative_probe_case_tags_pass"] = bool(
        bool(sp_auth1.get("appendix_c_instrumentation_authoritative_case")) is True
        and bool(sp_auth1.get("appendix_c_instrumentation_non_authoritative_probe_case")) is False
        and bool(sp_probe.get("appendix_c_instrumentation_authoritative_case")) is False
        and bool(sp_probe.get("appendix_c_instrumentation_non_authoritative_probe_case")) is True
    )
    checks["validation_path_emitted_pass"] = bool(
        str(sp_auth1.get("appendix_c_instrumentation_validation_path") or "") == "authoritative_acceptance"
        and str(sp_probe.get("appendix_c_instrumentation_validation_path") or "") == "comparator_probe"
        and str(rs_auth1.get("appendix_c_instrumentation_validation_path") or "") == "authoritative_acceptance"
        and str(rs_probe.get("appendix_c_instrumentation_validation_path") or "") == "comparator_probe"
    )
    checks["sample_denominator_emitted_pass"] = bool(
        str(sp_auth1.get("appendix_c_instrumentation_sample_denominator_kind") or "")
        == "sampled_witness_steps_only"
        and str(rs_auth1.get("appendix_c_instrumentation_sample_denominator_kind") or "")
        == "sampled_witness_steps_only"
    )
    checks["hardcoded_preview_lineage_constant_removed_pass"] = bool(
        "expected_preview_policy_id =" not in sim_text
    )
    checks["reinterpretation_enum_lock_and_values_pass"] = bool(
        enum_set == {"preserved", "drifted", "replaced", "transitional"}
        and route_status in enum_set
        and window_status in enum_set
        and topology_status in enum_set
        and blocked_status in enum_set
    )
    checks["instrumentation_additive_non_override_pass"] = bool(
        str(sp_base.get("appendix_c_event_status") or "") == str(sp_auth1.get("appendix_c_event_status") or "")
        and str(sp_base.get("appendix_c_event_reason") or "") == str(sp_auth1.get("appendix_c_event_reason") or "")
        and str(sp_base.get("appendix_c_event_runtime_action") or "")
        == str(sp_auth1.get("appendix_c_event_runtime_action") or "")
        and str(sp_base.get("appendix_c_action_status") or "") == str(sp_auth1.get("appendix_c_action_status") or "")
        and str(sp_base.get("appendix_c_action_reason") or "") == str(sp_auth1.get("appendix_c_action_reason") or "")
        and str(sp_base.get("appendix_c_action_runtime_action") or "")
        == str(sp_auth1.get("appendix_c_action_runtime_action") or "")
        and str(rs_base.get("shadow_partition_policy_id") or "")
        == str(rs_auth1.get("shadow_partition_policy_id") or "")
        and str(rs_base.get("shadow_split_semantics") or "") == str(rs_auth1.get("shadow_split_semantics") or "")
    )
    checks["divergence_report_id_deterministic_pass"] = bool(
        str(sp_auth1.get("appendix_c_instrumentation_observer_divergence_report_id") or "")
        == str(sp_auth2.get("appendix_c_instrumentation_observer_divergence_report_id") or "")
        and str(sp_auth1.get("appendix_c_instrumentation_status") or "")
        == str(sp_auth2.get("appendix_c_instrumentation_status") or "")
        and str(sp_auth1.get("appendix_c_instrumentation_observer_agreement_class") or "")
        == str(sp_auth2.get("appendix_c_instrumentation_observer_agreement_class") or "")
    )
    checks["classification_projection_determinism_flags_pass"] = bool(
        bool(sp_auth1.get("appendix_c_instrumentation_classification_determinism_pass")) is True
        and bool(sp_auth1.get("appendix_c_instrumentation_semantic_projection_determinism_pass")) is True
        and bool(sp_auth2.get("appendix_c_instrumentation_classification_determinism_pass")) is True
        and bool(sp_auth2.get("appendix_c_instrumentation_semantic_projection_determinism_pass")) is True
    )
    checks["probe_path_non_authoritative_acceptance_pass"] = bool(
        bool(sp_probe.get("appendix_c_instrumentation_acceptance_eligible")) is False
        and str(sp_probe.get("appendix_c_instrumentation_validation_path") or "") == "comparator_probe"
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 H2 Runtime Wiring Validation",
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

    case_defs = [
        CaseDef(
            name="instrumentation_disabled_baseline",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
            ],
            expect_success=True,
        ),
        CaseDef(
            name="instrumentation_enabled_authoritative_r1",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-enabled",
                "--appendix-c-instrumentation-policy-id",
                INSTRUMENTATION_POLICY_ID,
                "--appendix-c-instrumentation-policy-path",
                str(INSTRUMENTATION_POLICY_PATH),
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="instrumentation_enabled_authoritative_r2",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-enabled",
                "--appendix-c-instrumentation-policy-id",
                INSTRUMENTATION_POLICY_ID,
                "--appendix-c-instrumentation-policy-path",
                str(INSTRUMENTATION_POLICY_PATH),
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="instrumentation_enabled_probe",
            extra_args=[
                "--appendix-c-event-regime-label",
                "negative_control",
                "--appendix-c-action-packet-id",
                NEGATIVE_PACKET,
                "--appendix-c-instrumentation-enabled",
                "--appendix-c-instrumentation-policy-id",
                INSTRUMENTATION_POLICY_ID,
                "--appendix-c-instrumentation-policy-path",
                str(INSTRUMENTATION_POLICY_PATH),
                "--appendix-c-instrumentation-validation-path",
                "comparator_probe",
            ],
            expect_success=True,
        ),
    ]

    case_results = [_run_case(case) for case in case_defs]
    case_map = {row["name"]: row for row in case_results}
    checks = _build_checks(case_map)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h2_runtime_wiring_validation",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "seedable_policy_path": _rel(SEEDABLE_POLICY_PATH),
            "seedable_policy_sha256": _sha256(SEEDABLE_POLICY_PATH),
            "instrumentation_policy_path": _rel(INSTRUMENTATION_POLICY_PATH),
            "instrumentation_policy_sha256": _sha256(INSTRUMENTATION_POLICY_PATH),
        },
        "checks": checks,
        "cases": case_results,
    }

    summary_json = reports / "p22_h2_runtime_wiring_validation_summary_v1.json"
    summary_md = reports / "p22_h2_runtime_wiring_validation_summary_v1.md"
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
            "phase": "appendix_ha_h2_runtime_wiring_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()

