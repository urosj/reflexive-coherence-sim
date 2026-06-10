#!/usr/bin/env python3
"""24B-9 conformance matrix runner for governed campaign orchestrator.

Runs a compact required matrix:
- positive campaign cases across adapt3/adapt50 roots,
- fail-closed negative cases for hash mismatch / missing comparator / invalid prior / unavailable windows,
- deterministic replay parity for governance outputs and failure reason-code surfaces.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
ORCHESTRATOR_PATH = REPO_ROOT / "experiments/scripts/run_p24_governed_campaign.py"

ADAPT50_STARTUP = REPO_ROOT / "experiments/configs/p24_stage_ab_startup_packet_s213_bothcells_adapt50_v1.json"
ADAPT3_STARTUP = REPO_ROOT / "experiments/configs/p24_stage_ab_startup_packet_s202_bothcells_adapt3_v1.json"

ADAPT50_INPUTS = {
    "row_id": "s213_cell1_execute_r1",
    "taxonomy_rows_path": "outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.jsonl",
    "primitive_rows_path": "outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl",
    "reinforcement_rows_path": "outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl",
    "reinforcement_regime_summary_path": "outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json",
}

ADAPT3_INPUTS = {
    "row_id": "s202_cell1_execute_r1",
    "taxonomy_rows_path": "outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.jsonl",
    "primitive_rows_path": "outputs/p23/S233-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r7/reports/p23_primitive_composition_observer_v3_rows_v1.jsonl",
    "reinforcement_rows_path": "outputs/p23/S226-p1f-a-reinforcement-observer-adapt3-s202-bothcells1000-2026-03-30-r1/reports/p23_p1f_reinforcement_observer_rows_v1.jsonl",
    "reinforcement_regime_summary_path": "outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json",
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256_hex_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_startup_fixture(base_startup: Path, fixture_path: Path, patch: dict[str, Any]) -> Path:
    payload = _read_json(base_startup)
    payload.update(patch)
    _write_json(fixture_path, payload)
    return fixture_path


def _extract_governance_signature(stage_plan_path: Path) -> dict[str, Any]:
    payload = _read_json(stage_plan_path)
    return {
        "reached_stage_sequence": payload.get("reached_stage_sequence") or [],
        "highest_reached_stage_id": str(payload.get("highest_reached_stage_id") or ""),
        "governance_action": str(payload.get("governance_action") or ""),
        "governance_branch_status": str(payload.get("governance_branch_status") or ""),
        "governance_stop_trigger_reason_codes": sorted(str(v) for v in (payload.get("governance_stop_trigger_reason_codes") or [])),
        "governance_widening_stop_force_rule_passed": bool(payload.get("governance_widening_stop_force_rule_passed")),
        "branch_status_transitions": payload.get("branch_status_transitions") or [],
    }


def _build_base_cmd(
    *,
    python_bin: str,
    campaign_id: str,
    out_root: Path,
    startup_packet_path: Path,
    target_stage_depth: str,
    mode: str,
    emit_log_payload: bool,
    row_id: str,
    taxonomy_rows_path: str,
    primitive_rows_path: str,
    reinforcement_rows_path: str,
    reinforcement_regime_summary_path: str,
) -> list[str]:
    cmd = [
        python_bin,
        str(ORCHESTRATOR_PATH),
        "--campaign-id",
        campaign_id,
        "--out-root",
        str(out_root),
        "--mode",
        mode,
        "--target-stage-depth",
        target_stage_depth,
        "--startup-packet-path",
        str(startup_packet_path),
        "--row-id",
        row_id,
        "--taxonomy-rows-path",
        taxonomy_rows_path,
        "--primitive-rows-path",
        primitive_rows_path,
        "--reinforcement-rows-path",
        reinforcement_rows_path,
        "--reinforcement-regime-summary-path",
        reinforcement_regime_summary_path,
        "--allow-overwrite",
    ]
    if emit_log_payload:
        cmd.append("--emit-log-payload")
    return cmd


def _run_case(
    *,
    case_id: str,
    case_kind: str,
    description: str,
    cmd: list[str],
    out_root: Path,
    expected_failure: bool,
    expected_primary_reason_code: str = "",
    expect_partial_completion: bool = False,
    expect_probe_containment: bool = False,
) -> dict[str, Any]:
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    preflight_path = out_root / "p24_campaign_preflight_report_v1.json"
    summary_path = out_root / "p24_campaign_summary_v1.json"
    manifest_path = out_root / "p24_manifest_v1.json"
    stage_plan_path = out_root / "p24_campaign_stage_execution_plan_v1.json"
    audit_path = out_root / "reports/p24_campaign_audit_report_v1.json"

    observed_reason_codes: list[str] = []
    preflight_status = ""
    completion_status = ""
    completion_reason_code = ""
    summary_payload: dict[str, Any] = {}
    manifest_payload: dict[str, Any] = {}
    audit_payload: dict[str, Any] = {}
    if preflight_path.exists():
        preflight = _read_json(preflight_path)
        observed_reason_codes = sorted(str(v) for v in (preflight.get("reason_codes") or []))
        preflight_status = str(preflight.get("preflight_status") or "")
        completion_status = str(preflight.get("campaign_completion_status") or "")
        completion_reason_code = str(preflight.get("completion_reason_code") or "")
    if summary_path.exists():
        summary_payload = _read_json(summary_path)
    if manifest_path.exists():
        manifest_payload = _read_json(manifest_path)
    if audit_path.exists():
        audit_payload = _read_json(audit_path)

    pass_checks: list[dict[str, Any]] = []
    pass_checks.append(
        {
            "check_id": "subprocess_exit_zero",
            "passed": proc.returncode == 0,
            "detail": f"returncode={proc.returncode}",
        }
    )
    pass_checks.append(
        {
            "check_id": "preflight_report_present",
            "passed": preflight_path.exists(),
            "detail": str(preflight_path),
        }
    )
    pass_checks.append(
        {
            "check_id": "campaign_summary_present",
            "passed": summary_path.exists(),
            "detail": str(summary_path),
        }
    )
    pass_checks.append(
        {
            "check_id": "manifest_present",
            "passed": manifest_path.exists(),
            "detail": str(manifest_path),
        }
    )

    if expected_failure:
        pass_checks.extend(
            [
                {
                    "check_id": "preflight_status_blocked",
                    "passed": preflight_status == "blocked",
                    "detail": preflight_status,
                },
                {
                    "check_id": "completion_failed_preflight",
                    "passed": completion_status == "failed_preflight",
                    "detail": completion_status,
                },
            ]
        )
        if expected_primary_reason_code:
            pass_checks.append(
                {
                    "check_id": "expected_reason_code_present",
                    "passed": expected_primary_reason_code in observed_reason_codes,
                    "detail": f"{expected_primary_reason_code} in {observed_reason_codes}",
                }
            )
    else:
        pass_checks.extend(
            [
                {
                    "check_id": "preflight_status_pass",
                    "passed": preflight_status == "pass",
                    "detail": preflight_status,
                },
                {
                    "check_id": "completion_not_failed_preflight",
                    "passed": completion_status in {"completed", "partial"},
                    "detail": completion_status,
                },
            ]
        )
        if expect_partial_completion:
            pass_checks.append(
                {
                    "check_id": "completion_is_partial",
                    "passed": completion_status == "partial",
                    "detail": completion_status,
                }
            )

    if expect_probe_containment:
        summary_authoritativeness = str(summary_payload.get("authoritativeness") or "")
        summary_probe_policy = str(summary_payload.get("probe_verdict_policy") or "")
        summary_ladder_block = bool(summary_payload.get("authoritative_ladder_claims_blocked"))
        summary_conversion_required = bool(summary_payload.get("campaign_conversion_required"))
        summary_rerun_required = bool(summary_payload.get("rerun_under_campaign_required"))
        summary_probe_result_class = str((summary_payload.get("verdict_summary") or {}).get("probe_result_class") or "")
        manifest_authoritativeness = str(manifest_payload.get("authoritativeness") or "")
        manifest_probe_policy = str(manifest_payload.get("probe_verdict_policy") or "")
        manifest_conversion_required = bool(manifest_payload.get("campaign_conversion_required"))
        manifest_rerun_required = bool(manifest_payload.get("rerun_under_campaign_required"))
        output_files = [str(v) for v in (manifest_payload.get("output_files") or [])]
        manifest_verdict_refs = len([x for x in output_files if "p24_verdict_rows_v1.jsonl" in x])
        manifest_stage_authority_refs = len(
            [
                x
                for x in output_files
                if "/stage_" in x
                and (
                    x.endswith("/p24_campaign_summary_v1.json")
                    or x.endswith("/p24_manifest_v1.json")
                    or x.endswith("/p24_verdict_rows_v1.jsonl")
                )
            ]
        )
        pass_checks.extend(
            [
                {
                    "check_id": "probe_summary_non_authoritative",
                    "passed": summary_authoritativeness == "non_authoritative_probe",
                    "detail": summary_authoritativeness,
                },
                {
                    "check_id": "probe_summary_conversion_markers",
                    "passed": summary_conversion_required and summary_rerun_required,
                    "detail": f"conversion={summary_conversion_required},rerun={summary_rerun_required}",
                },
                {
                    "check_id": "probe_summary_ladder_blocked",
                    "passed": summary_ladder_block and summary_probe_policy == "verdict_rows_omitted",
                    "detail": f"blocked={summary_ladder_block},policy={summary_probe_policy}",
                },
                {
                    "check_id": "probe_summary_result_class",
                    "passed": summary_probe_result_class == "non_authoritative_probe_result",
                    "detail": summary_probe_result_class,
                },
                {
                    "check_id": "probe_manifest_non_authoritative",
                    "passed": manifest_authoritativeness == "non_authoritative_probe",
                    "detail": manifest_authoritativeness,
                },
                {
                    "check_id": "probe_manifest_conversion_markers",
                    "passed": manifest_conversion_required and manifest_rerun_required,
                    "detail": f"conversion={manifest_conversion_required},rerun={manifest_rerun_required}",
                },
                {
                    "check_id": "probe_manifest_verdict_policy",
                    "passed": manifest_probe_policy == "verdict_rows_omitted",
                    "detail": manifest_probe_policy,
                },
                {
                    "check_id": "probe_manifest_omits_verdict_refs",
                    "passed": manifest_verdict_refs == 0,
                    "detail": f"verdict_refs={manifest_verdict_refs}",
                },
                {
                    "check_id": "probe_manifest_omits_stage_authority_byproducts",
                    "passed": manifest_stage_authority_refs == 0,
                    "detail": f"stage_authority_refs={manifest_stage_authority_refs}",
                },
            ]
        )

    if audit_payload:
        pass_checks.append(
            {
                "check_id": "audit_reason_codes_surface_present",
                "passed": isinstance(audit_payload.get("reason_codes"), list),
                "detail": str(audit_payload.get("reason_codes")),
            }
        )

    case_pass = all(bool(c.get("passed")) for c in pass_checks)
    return {
        "case_id": case_id,
        "case_kind": case_kind,
        "description": description,
        "command": cmd,
        "out_root": str(out_root),
        "subprocess_exit_code": int(proc.returncode),
        "subprocess_stdout_tail": "\n".join(proc.stdout.splitlines()[-20:]),
        "subprocess_stderr_tail": "\n".join(proc.stderr.splitlines()[-20:]),
        "preflight_status": preflight_status,
        "campaign_completion_status": completion_status,
        "completion_reason_code": completion_reason_code,
        "observed_reason_codes": observed_reason_codes,
        "expected_failure": bool(expected_failure),
        "expected_primary_reason_code": expected_primary_reason_code,
        "passed": case_pass,
        "pass_checks": pass_checks,
        "evidence_paths": {
            "preflight_report": str(preflight_path),
            "campaign_summary": str(summary_path),
            "manifest": str(manifest_path),
            "stage_execution_plan": str(stage_plan_path),
            "campaign_audit_report": str(audit_path),
        },
    }


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-root",
        default="outputs/p24/S081-p24b9-governed-campaign-conformance-2026-04-01-r1",
        help="Matrix output root.",
    )
    ap.add_argument(
        "--python-bin",
        default=sys.executable,
        help="Python executable used to invoke orchestrator.",
    )
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (REPO_ROOT / args.out_root).resolve()
    cases_root = out_root / "cases"
    fixtures_root = out_root / "fixtures"
    reports_root = out_root / "reports"
    cases_root.mkdir(parents=True, exist_ok=True)
    fixtures_root.mkdir(parents=True, exist_ok=True)
    reports_root.mkdir(parents=True, exist_ok=True)

    current_policy_bundle_hash = _sha256_hex_file(REPO_ROOT / "experiments/policies/p24/p24_policy_bundle_v1.json")

    # Hash-aligned startup fixtures used by positive/replay and non-hash negatives.
    adapt50_aligned_startup = _make_startup_fixture(
        ADAPT50_STARTUP,
        fixtures_root / "startup_adapt50_hash_aligned_v1.json",
        {
            "policy_bundle_hash": current_policy_bundle_hash,
        },
    )
    adapt3_aligned_startup = _make_startup_fixture(
        ADAPT3_STARTUP,
        fixtures_root / "startup_adapt3_hash_aligned_v1.json",
        {
            "policy_bundle_hash": current_policy_bundle_hash,
        },
    )

    # Fixtures for fail-closed negative cases.
    hash_mismatch_startup = _make_startup_fixture(
        adapt50_aligned_startup,
        fixtures_root / "startup_hash_mismatch_v1.json",
        {
            "policy_bundle_hash": "0000000000000000000000000000000000000000000000000000000000000000",
        },
    )
    missing_comparator_startup = _make_startup_fixture(
        adapt50_aligned_startup,
        fixtures_root / "startup_missing_comparator_v1.json",
        {
            "selected_comparator_package": "experiments/configs/p24_comparator_package_missing_v1.json",
        },
    )
    invalid_prior_startup = _make_startup_fixture(
        adapt50_aligned_startup,
        fixtures_root / "startup_invalid_prior_band_v1.json",
        {
            "selected_prior_band": "p24_axis1_prior_band_does_not_exist",
        },
    )
    unavailable_window_startup = _make_startup_fixture(
        adapt50_aligned_startup,
        fixtures_root / "startup_unavailable_window_profile_v1.json",
        {
            "selected_window_profile": "p24_window_checkpoint_contract_missing_v1",
            "selected_checkpoint_profile": "p24_window_checkpoint_contract_missing_v1",
        },
    )

    case_rows: list[dict[str, Any]] = []

    # Positive adapt3 / adapt50.
    case_rows.append(
        _run_case(
            case_id="positive_adapt3_ab",
            case_kind="positive",
            description="campaign AB positive case (adapt3 root)",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-positive-adapt3-ab-s081-r1",
                out_root=cases_root / "positive_adapt3_ab",
                startup_packet_path=adapt3_aligned_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT3_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT3_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT3_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT3_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT3_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "positive_adapt3_ab",
            expected_failure=False,
        )
    )
    case_rows.append(
        _run_case(
            case_id="positive_adapt50_ab",
            case_kind="positive",
            description="campaign AB positive case (adapt50 root)",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-positive-adapt50-ab-s081-r2",
                out_root=cases_root / "positive_adapt50_ab",
                startup_packet_path=adapt50_aligned_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "positive_adapt50_ab",
            expected_failure=False,
        )
    )
    case_rows.append(
        _run_case(
            case_id="positive_partial_adapt50_f",
            case_kind="partial",
            description="campaign F-depth partial case to exercise integrated routing/handoff path",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-positive-partial-adapt50-f-s081-r2b",
                out_root=cases_root / "positive_partial_adapt50_f",
                startup_packet_path=adapt50_aligned_startup,
                target_stage_depth="F",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "positive_partial_adapt50_f",
            expected_failure=False,
            expect_partial_completion=True,
        )
    )
    case_rows.append(
        _run_case(
            case_id="probe_containment_adapt50_ab",
            case_kind="probe",
            description="probe-mode containment case; must remain non-authoritative with rerun-required markers",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-probe-containment-adapt50-ab-s081-r2c",
                out_root=cases_root / "probe_containment_adapt50_ab",
                startup_packet_path=adapt50_aligned_startup,
                target_stage_depth="AB",
                mode="probe",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "probe_containment_adapt50_ab",
            expected_failure=False,
            expect_probe_containment=True,
        )
    )

    # Required fail-closed negatives.
    case_rows.append(
        _run_case(
            case_id="negative_hash_mismatch",
            case_kind="negative",
            description="startup policy bundle hash mismatch fails closed",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-negative-hash-mismatch-s081-r3",
                out_root=cases_root / "negative_hash_mismatch",
                startup_packet_path=hash_mismatch_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "negative_hash_mismatch",
            expected_failure=True,
            expected_primary_reason_code="POLICY_BUNDLE_HASH_MISMATCH",
        )
    )
    case_rows.append(
        _run_case(
            case_id="negative_missing_comparator",
            case_kind="negative",
            description="missing comparator package path fails closed",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-negative-missing-comparator-s081-r4",
                out_root=cases_root / "negative_missing_comparator",
                startup_packet_path=missing_comparator_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "negative_missing_comparator",
            expected_failure=True,
            expected_primary_reason_code="SELECTED_COMPARATOR_PACKAGE_PATH_MISSING",
        )
    )
    case_rows.append(
        _run_case(
            case_id="negative_invalid_prior_band_r1",
            case_kind="negative",
            description="invalid prior band fails closed (replay #1)",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-negative-invalid-prior-s081-r5",
                out_root=cases_root / "negative_invalid_prior_band_r1",
                startup_packet_path=invalid_prior_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "negative_invalid_prior_band_r1",
            expected_failure=True,
            expected_primary_reason_code="SELECTED_PRIOR_BAND_NOT_IN_REGISTRY",
        )
    )
    case_rows.append(
        _run_case(
            case_id="negative_invalid_prior_band_r2",
            case_kind="negative",
            description="invalid prior band fails closed (replay #2)",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-negative-invalid-prior-s081-r6",
                out_root=cases_root / "negative_invalid_prior_band_r2",
                startup_packet_path=invalid_prior_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "negative_invalid_prior_band_r2",
            expected_failure=True,
            expected_primary_reason_code="SELECTED_PRIOR_BAND_NOT_IN_REGISTRY",
        )
    )
    case_rows.append(
        _run_case(
            case_id="negative_unavailable_windows",
            case_kind="negative",
            description="unavailable window/checkpoint profile fails closed",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-negative-unavailable-windows-s081-r7",
                out_root=cases_root / "negative_unavailable_windows",
                startup_packet_path=unavailable_window_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "negative_unavailable_windows",
            expected_failure=True,
            expected_primary_reason_code="WINDOW_CHECKPOINT_PROFILE_MISMATCH",
        )
    )

    # Governance deterministic replay (same inputs twice).
    case_rows.append(
        _run_case(
            case_id="determinism_governance_replay_r1",
            case_kind="replay",
            description="governance replay deterministic case #1",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-determinism-governance-s081-r8",
                out_root=cases_root / "determinism_governance_replay_r1",
                startup_packet_path=adapt50_aligned_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "determinism_governance_replay_r1",
            expected_failure=False,
        )
    )
    case_rows.append(
        _run_case(
            case_id="determinism_governance_replay_r2",
            case_kind="replay",
            description="governance replay deterministic case #2",
            cmd=_build_base_cmd(
                python_bin=args.python_bin,
                campaign_id="p24b9-determinism-governance-s081-r9",
                out_root=cases_root / "determinism_governance_replay_r2",
                startup_packet_path=adapt50_aligned_startup,
                target_stage_depth="AB",
                mode="campaign",
                emit_log_payload=True,
                row_id=ADAPT50_INPUTS["row_id"],
                taxonomy_rows_path=ADAPT50_INPUTS["taxonomy_rows_path"],
                primitive_rows_path=ADAPT50_INPUTS["primitive_rows_path"],
                reinforcement_rows_path=ADAPT50_INPUTS["reinforcement_rows_path"],
                reinforcement_regime_summary_path=ADAPT50_INPUTS["reinforcement_regime_summary_path"],
            ),
            out_root=cases_root / "determinism_governance_replay_r2",
            expected_failure=False,
        )
    )

    by_case_id = {str(row["case_id"]): row for row in case_rows}
    failures: list[str] = []

    governance_left = _extract_governance_signature(Path(by_case_id["determinism_governance_replay_r1"]["evidence_paths"]["stage_execution_plan"]))
    governance_right = _extract_governance_signature(Path(by_case_id["determinism_governance_replay_r2"]["evidence_paths"]["stage_execution_plan"]))
    governance_mismatch_fields = sorted(
        k for k in governance_left.keys() if governance_left.get(k) != governance_right.get(k)
    )
    governance_replay_passed = len(governance_mismatch_fields) == 0
    if not governance_replay_passed:
        failures.append(f"governance_replay_mismatch:{','.join(governance_mismatch_fields)}")

    invalid_prior_reasons_r1 = by_case_id["negative_invalid_prior_band_r1"]["observed_reason_codes"]
    invalid_prior_reasons_r2 = by_case_id["negative_invalid_prior_band_r2"]["observed_reason_codes"]
    failure_reason_replay_passed = invalid_prior_reasons_r1 == invalid_prior_reasons_r2
    if not failure_reason_replay_passed:
        failures.append("failure_reason_replay_mismatch:negative_invalid_prior_band")

    required_case_ids = [
        "positive_adapt3_ab",
        "positive_adapt50_ab",
        "negative_hash_mismatch",
        "negative_missing_comparator",
        "negative_invalid_prior_band_r1",
        "negative_unavailable_windows",
        "determinism_governance_replay_r1",
        "determinism_governance_replay_r2",
    ]
    required_cases_present = all(cid in by_case_id for cid in required_case_ids)
    required_cases_passed = required_cases_present and all(bool(by_case_id[cid].get("passed")) for cid in required_case_ids)
    if not required_cases_present:
        failures.append("required_cases_missing")
    if required_cases_present and not required_cases_passed:
        failures.append("required_cases_not_all_passed")

    negatives_reason_surface_present = True
    for cid in [
        "negative_hash_mismatch",
        "negative_missing_comparator",
        "negative_invalid_prior_band_r1",
        "negative_unavailable_windows",
    ]:
        reasons = by_case_id.get(cid, {}).get("observed_reason_codes") or []
        if len(reasons) == 0:
            negatives_reason_surface_present = False
            failures.append(f"negative_reason_surface_missing:{cid}")

    all_case_rows_passed = all(bool(row.get("passed")) for row in case_rows)
    all_pass = bool(
        all_case_rows_passed
        and required_cases_passed
        and negatives_reason_surface_present
        and governance_replay_passed
        and failure_reason_replay_passed
    )

    report = {
        "schema_id": "p24_governed_campaign_conformance_report_v1",
        "policy_id": "p24_governed_campaign_conformance_runner_v1",
        "generated_at_utc": _now_utc(),
        "matrix_root": str(out_root),
        "runner": {
            "script_path": str(Path(__file__).resolve()),
            "python_bin": str(args.python_bin),
            "orchestrator_path": str(ORCHESTRATOR_PATH),
        },
        "required_case_ids": required_case_ids,
        "case_rows": case_rows,
        "deterministic_replay": {
            "governance_replay": {
                "left_case_id": "determinism_governance_replay_r1",
                "right_case_id": "determinism_governance_replay_r2",
                "left_signature": governance_left,
                "right_signature": governance_right,
                "mismatched_fields": governance_mismatch_fields,
                "passed": governance_replay_passed,
            },
            "failure_reason_replay": {
                "left_case_id": "negative_invalid_prior_band_r1",
                "right_case_id": "negative_invalid_prior_band_r2",
                "left_reason_codes": invalid_prior_reasons_r1,
                "right_reason_codes": invalid_prior_reasons_r2,
                "passed": failure_reason_replay_passed,
            },
        },
        "checks": {
            "required_case_count": len(required_case_ids),
            "executed_case_count": len(case_rows),
            "passed_case_count": len([r for r in case_rows if bool(r.get("passed"))]),
            "required_cases_present": required_cases_present,
            "required_cases_passed": required_cases_passed,
            "negatives_reason_surface_present": negatives_reason_surface_present,
            "governance_replay_passed": governance_replay_passed,
            "failure_reason_replay_passed": failure_reason_replay_passed,
            "all_case_rows_passed": all_case_rows_passed,
            "all_pass": all_pass,
        },
        "failures": sorted(set(failures)),
    }

    report_path = reports_root / "p24_governed_campaign_conformance_report_v1.json"
    _write_json(report_path, report)
    print(str(report_path))
    print(f"all_pass={str(all_pass).lower()}")

    if not all_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
