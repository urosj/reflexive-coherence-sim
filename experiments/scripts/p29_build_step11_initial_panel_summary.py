#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/p29_step7_replay_harness_manifest_v1.json"
DEFAULT_STEP8 = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/step8-g0-g2/p29_step8_g0_g2_summary_v1.json"
DEFAULT_STEP9 = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/step9-g3-g4/p29_step9_g3_g4_summary_v1.json"
DEFAULT_STEP10 = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1/step10-g5-g6/p29_step10_g5_g6_summary_v1.json"
DEFAULT_SCHEMA = ROOT / "experiments/schemas/p29/p29_geometric_aftereffect_report_schema_v1.json"
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step11-initial-aftereffect-panel-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p29_step11_initial_aftereffect_panel_summary_v1.json"

REQUIRED_BLOCKED_CLAIMS = {
    "cognitive_learning",
    "semantic_learning",
    "memory_module",
    "understanding",
    "agency",
    "choice",
    "formal_collapse",
    "formal_spark",
    "pygrc_equivalent_event_semantics",
    "subjective_experience",
    "operator_state_claim_from_C_only_replay",
    "G4_without_active_nulls",
    "G5_or_G6_selected_region_claim_without_G4",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the Paper 29 Step 11 initial-panel audit and bounded summary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--step8-summary", type=Path, default=DEFAULT_STEP8)
    parser.add_argument("--step9-summary", type=Path, default=DEFAULT_STEP9)
    parser.add_argument("--step10-summary", type=Path, default=DEFAULT_STEP10)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-path", type=Path, default=DEFAULT_SUMMARY)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _check(check_id: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"check_id": check_id, "passed": bool(passed), "detail": detail}


def _validate_reports(step8: dict[str, Any], schema_path: Path) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    try:
        import jsonschema  # type: ignore
    except Exception as exc:  # pragma: no cover - environment-dependent
        return [_check("schema_validator_available", False, f"jsonschema unavailable: {exc}")]

    schema = _load_json(schema_path)
    validator = jsonschema.Draft202012Validator(schema)
    for report_ref in step8.get("reports", []):
        report_path = _repo_path(report_ref)
        report = _load_json(report_path)
        errors = sorted(validator.iter_errors(report), key=lambda err: list(err.path))
        checks.append(
            _check(
                f"schema_valid::{report_ref}",
                not errors,
                "valid" if not errors else "; ".join(f"{list(err.path)}: {err.message}" for err in errors[:5]),
            )
        )
        blocked = set(report.get("blocked_claims", []))
        checks.append(
            _check(
                f"blocked_claims_present::{report_ref}",
                REQUIRED_BLOCKED_CLAIMS.issubset(blocked),
                f"missing={sorted(REQUIRED_BLOCKED_CLAIMS - blocked)}",
            )
        )
        states = report.get("states", {})
        checks.append(
            _check(
                f"authority_c_initialized_only::{report_ref}",
                states.get("state_replay_mode") == "C_only"
                and states.get("replay_authority") == "C_initialized_replay_only"
                and states.get("operator_state_available") is False
                and states.get("domain_state_available") is False
                and states.get("random_state_available") is False,
                "C_only/C_initialized_replay_only with unsupported operator/domain/random restore",
            )
        )
        for rung, payload in report.get("g_ladder_status", {}).items():
            emitted = payload.get("status") == "emitted"
            checks.append(
                _check(
                    f"emitted_rung_has_evidence::{report_ref}::{rung}",
                    (not emitted) or bool(payload.get("evidence_refs")),
                    payload.get("status", "missing"),
                )
            )
    return checks


def _rung_status(step8: dict[str, Any], step9: dict[str, Any], step10: dict[str, Any]) -> dict[str, dict[str, Any]]:
    g3_failed = any(
        (row.get("shifted_local_null") or {}).get("G3_gate_status") == "failed_margin"
        for row in step9.get("rows", [])
    )
    g4_failed = any(row.get("G4_gate_status") == "failed_margin" for row in step9.get("rows", []))
    return {
        "G0": {
            "status": "emitted" if step8.get("aggregate", {}).get("G0_emitted_count", 0) else "unavailable",
            "source": "step8",
            "count": step8.get("aggregate", {}).get("G0_emitted_count", 0),
        },
        "G1": {
            "status": "emitted" if step8.get("aggregate", {}).get("G1_emitted_count", 0) else "unavailable",
            "source": "step8",
            "count": step8.get("aggregate", {}).get("G1_emitted_count", 0),
        },
        "G2": {
            "status": "emitted" if step8.get("aggregate", {}).get("G2_emitted_count", 0) else "blocked",
            "source": "step8",
            "count": step8.get("aggregate", {}).get("G2_emitted_count", 0),
        },
        "G3": {
            "status": "emitted" if step9.get("aggregate", {}).get("G3_emitted_count", 0) else "failed" if g3_failed else "unavailable",
            "source": "step9",
            "count": step9.get("aggregate", {}).get("G3_emitted_count", 0),
        },
        "G4": {
            "status": "emitted" if step9.get("aggregate", {}).get("G4_emitted_count", 0) else "failed" if g4_failed else "unavailable",
            "source": "step9",
            "count": step9.get("aggregate", {}).get("G4_emitted_count", 0),
        },
        "G5": {
            "status": "emitted" if step10.get("aggregate", {}).get("G5_emitted_count", 0) else "unavailable",
            "source": "step10",
            "count": step10.get("aggregate", {}).get("G5_emitted_count", 0),
        },
        "G6": {
            "status": "emitted" if step10.get("aggregate", {}).get("G6_emitted_count", 0) else "unavailable",
            "source": "step10",
            "count": step10.get("aggregate", {}).get("G6_emitted_count", 0),
        },
        "G7": {
            "status": "unavailable",
            "source": "step11_audit",
            "count": 0,
            "reason_codes": ["not_applicable_for_first_panel"],
        },
    }


def _audit_manifest(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    checks = [
        _check(
            "manifest_authority_c_initialized_only",
            manifest.get("execution_authority") == "C_initialized_replay_only"
            and manifest.get("state_replay_mode") == "C_only",
            f"authority={manifest.get('execution_authority')} state={manifest.get('state_replay_mode')}",
        ),
        _check(
            "unsupported_state_restore_not_upgraded",
            manifest.get("exact_native_snapshot_replay") == "unsupported"
            and manifest.get("operator_runtime_state_restore") == "unsupported"
            and manifest.get("domain_homeostat_dynamic_state_restore") == "unsupported"
            and manifest.get("random_state_restore") == "unsupported"
            and manifest.get("identity_tensor_restore") == "unsupported",
            "native/operator/domain/random/identity restore remain unsupported",
        ),
    ]
    for run in manifest.get("runs", []):
        for stage, payload in run.get("runs", {}).items():
            checks.append(
                _check(
                    f"stage_pass::{run.get('seed')}::{stage}",
                    payload.get("status") == "pass" and payload.get("returncode") == 0,
                    f"status={payload.get('status')} rc={payload.get('returncode')}",
                )
            )
            checks.append(
                _check(
                    f"stage_artifacts_present::{run.get('seed')}::{stage}",
                    bool(payload.get("hook_stream") and payload.get("field_dump") and payload.get("checkpoint_npz") and payload.get("checkpoint_sidecar")),
                    "hook_stream, field_dump, checkpoint_npz, checkpoint_sidecar required",
                )
            )
    return checks


def _audit_gates(step9: dict[str, Any], step10: dict[str, Any]) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    for row in step9.get("rows", []):
        if row.get("G4_gate_status") == "emitted":
            checks.append(
                _check(
                    f"G4_margin::{row.get('seed')}::{row.get('target_region')}",
                    (row.get("target_minus_max_active_null_C_response_delta") or 0.0) >= 0.05,
                    f"target_minus_max_active_null={row.get('target_minus_max_active_null_C_response_delta')}",
                )
            )
            eligible = [item for item in row.get("active_nulls", []) if item.get("eligibility_status") == "eligible"]
            checks.append(
                _check(
                    f"G4_has_eligible_active_null::{row.get('seed')}::{row.get('target_region')}",
                    bool(eligible),
                    f"eligible_count={len(eligible)}",
                )
            )
        if row.get("G4_gate_status") in {"failed_margin", "emitted"}:
            eligible_values = [
                item.get("active_null_C_response_delta")
                for item in row.get("active_nulls", [])
                if item.get("eligibility_status") == "eligible"
            ]
            max_active = max(eligible_values, default=None)
            expected = None if max_active is None else row.get("target_metrics", {}).get("C_response_delta") - max_active
            actual = row.get("target_minus_max_active_null_C_response_delta")
            checks.append(
                _check(
                    f"G4_uses_max_active_null::{row.get('seed')}::{row.get('target_region')}",
                    expected is None or abs(float(actual) - float(expected)) < 1e-9,
                    f"expected={expected} actual={actual}",
                )
            )
    for row in step10.get("rows", []):
        if row.get("G5_status") == "computed" or row.get("G6_status") == "computed":
            checks.append(
                _check(
                    f"G5_G6_require_G4::{row.get('seed')}::{row.get('target_region')}",
                    bool(row.get("G4_available")) and bool(row.get("full_recovery_window_satisfied")),
                    f"G4_available={row.get('G4_available')} full_recovery={row.get('full_recovery_window_satisfied')}",
                )
            )
    return checks


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    rung_lines = [
        f"- {rung}: `{row['status']}` (`{row['count']}` from {row['source']})"
        for rung, row in payload["g_ladder_status"].items()
    ]
    failed = [row for row in payload["acceptance_checks"] if not row["passed"]]
    lines = [
        "# P29 Step 11 - Initial Aftereffect Panel",
        "",
        "## Verdict",
        "",
        f"`{payload['verdict']['status']}`",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## G-Ladder Status",
        "",
        *rung_lines,
        "",
        "## Claim Ceiling",
        "",
        f"`{payload['claim_ceiling']}`",
        "",
        "No cognitive/semantic learning, memory-module, agency, spark/collapse, or exact native-replay claim is emitted.",
        "",
        "## Acceptance Audit",
        "",
        f"- checks: `{len(payload['acceptance_checks'])}`",
        f"- failed: `{len(failed)}`",
    ]
    if failed:
        lines.extend(["", "Failed checks:"])
        lines.extend(f"- `{row['check_id']}`: {row['detail']}" for row in failed[:20])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    manifest_path = _repo_path(args.manifest)
    step8_path = _repo_path(args.step8_summary)
    step9_path = _repo_path(args.step9_summary)
    step10_path = _repo_path(args.step10_summary)
    schema_path = _repo_path(args.schema)
    out_dir = _repo_path(args.out_dir)
    summary_path = _repo_path(args.summary_path)

    manifest = _load_json(manifest_path)
    step8 = _load_json(step8_path)
    step9 = _load_json(step9_path)
    step10 = _load_json(step10_path)

    checks = []
    checks.extend(_audit_manifest(manifest))
    checks.extend(_validate_reports(step8, schema_path))
    checks.extend(_audit_gates(step9, step10))
    all_passed = all(row["passed"] for row in checks)
    g_status = _rung_status(step8, step9, step10)

    if g_status["G4"]["status"] == "emitted":
        claim_ceiling = "active_null_replicated_candidate"
    elif g_status["G1"]["status"] == "emitted":
        claim_ceiling = "diagnostic_response_only"
    elif g_status["G0"]["status"] == "emitted":
        claim_ceiling = "diagnostic_state_only"
    else:
        claim_ceiling = "design_protocol_only"

    emitted = [rung for rung, row in g_status.items() if row["status"] == "emitted"]
    verdict_status = "step11_initial_panel_audit_passed_non_promoting" if all_passed else "step11_initial_panel_audit_failed"
    interpretation = (
        "The full Step 11 panel is machine-audited against Steps 3-10 contracts. "
        f"Emitted rungs: {', '.join(emitted) if emitted else 'none'}. "
        "The result remains bounded to candidate geometric-aftereffect diagnostics and emits no cognitive/semantic learning claim."
        if all_passed
        else "One or more Step 11 acceptance checks failed; do not interpret panel results until fixed."
    )
    payload = {
        "schema_name": "P29Step11InitialAftereffectPanelSummary",
        "schema_version": "1.0.0",
        "step": "29A_step11",
        "date": "2026-05-13",
        "verdict": {
            "status": verdict_status,
            "interpretation": interpretation,
        },
        "manifest_ref": _rel(manifest_path),
        "step8_summary_ref": _rel(step8_path),
        "step9_summary_ref": _rel(step9_path),
        "step10_summary_ref": _rel(step10_path),
        "artifact_hashes": {
            _rel(manifest_path): _sha256(manifest_path),
            _rel(step8_path): _sha256(step8_path),
            _rel(step9_path): _sha256(step9_path),
            _rel(step10_path): _sha256(step10_path),
            _rel(schema_path): _sha256(schema_path),
        },
        "authority": {
            "state_replay_mode": "C_only",
            "replay_authority": "C_initialized_replay_only",
            "native_snapshot_restore": False,
            "operator_runtime_state_restored": False,
            "domain_homeostat_dynamic_state_restored": False,
            "random_state_restored": False,
            "identity_tensor_restored": False,
        },
        "g_ladder_status": g_status,
        "claim_ceiling": claim_ceiling,
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "cognitive_learning_claim_emitted": False,
            "semantic_learning_claim_emitted": False,
            "memory_module_claim_emitted": False,
            "agency_claim_emitted": False,
            "spark_or_collapse_claim_emitted": False,
            "exact_native_replay_claim_emitted": False,
        },
        "acceptance_checks": checks,
        "acceptance_passed": all_passed,
    }
    _write_json(summary_path, payload)
    _write_json(out_dir / "p29_step11_initial_aftereffect_panel_summary_v1.json", payload)
    _write_markdown(out_dir / "p29_step11_initial_aftereffect_panel_summary.md", payload)
    print(f"[P29_STEP11] summary={_rel(summary_path)} status={verdict_status}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
