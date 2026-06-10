from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from p26_adequacy_certificate_contract import validate_p26_landscape_adequacy_certificate
from p26_canonical_lane_bundle_contract import validate_p26_canonical_lane_bundle
from p26_claim_readiness_audit_contract import validate_p26_claim_readiness_audit
from p26_compiled_field_adequacy_report_contract import validate_p26_compiled_field_adequacy_report
from p26_descriptor_event_evidence_bridge_contract import validate_p26_descriptor_event_evidence_bridge
from p26_e2e_pipeline_verification_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_e2e_pipeline_verification,
)
from p26_event_artifact_package_contract import validate_p26_event_artifact_package
from p26_event_lifecycle_contract import validate_p26_event_lifecycle_summary
from p26_representation_failure_audit_contract import validate_p26_representation_failure_audit
from p26_rich_region_descriptor_contract import validate_p26_rich_region_descriptor
from p26_runtime_geometry_diagnostics_contract import validate_p26_runtime_geometry_diagnostics_package


REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_CODE_SURFACE = "simulations/active/simulation-v22-cuda.py"
DIAGNOSTIC_PACK_VERSION = "p26_diag_pack_v1"
SOURCE_BUNDLE_ID = "p26_canonical_source_bundle_v1"
MATCHED_COMPARATOR_BUNDLE_ID = "p26_canonical_bundle_v1"

STEP_VALIDATORS = {
    "step_3_adequacy_certificate_ref": validate_p26_landscape_adequacy_certificate,
    "step_6_compiled_field_report_ref": validate_p26_compiled_field_adequacy_report,
    "step_7_runtime_diagnostics_ref": validate_p26_runtime_geometry_diagnostics_package,
    "step_8_event_lifecycle_ref": validate_p26_event_lifecycle_summary,
    "step_8_event_artifact_package_ref": validate_p26_event_artifact_package,
    "step_9_canonical_lane_bundle_ref": validate_p26_canonical_lane_bundle,
    "step_10_representation_failure_audit_ref": validate_p26_representation_failure_audit,
    "step_11_claim_readiness_audit_ref": validate_p26_claim_readiness_audit,
    "step_14_rich_region_descriptor_ref": validate_p26_rich_region_descriptor,
    "step_15_descriptor_event_bridge_ref": validate_p26_descriptor_event_evidence_bridge,
}

LANES = {
    "positive": {
        "verification_id": "p26_e2e_pipeline_canonical_positive_v1",
        "lane_id": "p26_spindle_transfer_mediation_lane",
        "out_name": "p26_e2e_pipeline_canonical_positive_v1.json",
        "step_chain_refs": {
            "step_3_adequacy_certificate_ref": "experiments/configs/p26_landscape_adequacy_certificate_canonical_positive_v1.json",
            "step_6_compiled_field_report_ref": "experiments/configs/p26_compiled_field_adequacy_report_canonical_positive_rich_descriptor_v1.json",
            "step_7_runtime_diagnostics_ref": "experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_rich_descriptor_v1.json",
            "step_8_event_lifecycle_ref": "experiments/configs/p26_event_lifecycle_summary_canonical_positive_v1.json",
            "step_8_event_artifact_package_ref": "experiments/configs/p26_event_artifact_package_canonical_positive_v1.json",
            "step_9_canonical_lane_bundle_ref": "experiments/configs/p26_canonical_lane_bundle_minimum_v1.json",
            "step_10_representation_failure_audit_ref": "experiments/configs/p26_representation_failure_audit_minimum_v1.json",
            "step_11_claim_readiness_audit_ref": "experiments/configs/p26_claim_readiness_audit_minimum_v1.json",
            "step_14_rich_region_descriptor_ref": "experiments/configs/p26_rich_region_descriptor_canonical_positive_v1.json",
            "step_15_descriptor_event_bridge_ref": "experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_v1.json",
        },
    },
    "positive_step19_2_unblocked": {
        "verification_id": "p26_e2e_pipeline_canonical_positive_after_step19_2_positive_unblocked_v1",
        "lane_id": "p26_spindle_transfer_mediation_lane",
        "out_name": "p26_e2e_pipeline_canonical_positive_after_step19_2_positive_unblocked_v1.json",
        "step_chain_refs": {
            "step_3_adequacy_certificate_ref": "experiments/configs/p26_landscape_adequacy_certificate_canonical_positive_after_step19_2_v1.json",
            "step_6_compiled_field_report_ref": "experiments/configs/p26_compiled_field_adequacy_report_canonical_positive_rich_descriptor_v1.json",
            "step_7_runtime_diagnostics_ref": "experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_positive_rich_descriptor_v1.json",
            "step_8_event_lifecycle_ref": "experiments/configs/p26_event_lifecycle_summary_canonical_positive_after_step19_2_v1.json",
            "step_8_event_artifact_package_ref": "experiments/configs/p26_event_artifact_package_canonical_positive_after_step19_2_v1.json",
            "step_9_canonical_lane_bundle_ref": "experiments/configs/p26_canonical_lane_bundle_after_step19_2_positive_unblocked_v1.json",
            "step_10_representation_failure_audit_ref": "experiments/configs/p26_representation_failure_audit_after_step19_2_positive_unblocked_v1.json",
            "step_11_claim_readiness_audit_ref": "experiments/configs/p26_claim_readiness_audit_after_step19_2_positive_unblocked_v1.json",
            "step_14_rich_region_descriptor_ref": "experiments/configs/p26_rich_region_descriptor_canonical_positive_v1.json",
            "step_15_descriptor_event_bridge_ref": "experiments/configs/p26_descriptor_event_evidence_bridge_canonical_positive_after_step19_2_artifact_unblocked_v1.json",
        },
    },
    "holdout": {
        "verification_id": "p26_e2e_pipeline_canonical_holdout_v1",
        "lane_id": "p26_spindle_center_coupling_blocked_lane",
        "out_name": "p26_e2e_pipeline_canonical_holdout_v1.json",
        "step_chain_refs": {
            "step_3_adequacy_certificate_ref": "experiments/configs/p26_landscape_adequacy_certificate_canonical_holdout_v1.json",
            "step_6_compiled_field_report_ref": "experiments/configs/p26_compiled_field_adequacy_report_canonical_holdout_rich_descriptor_v1.json",
            "step_7_runtime_diagnostics_ref": "experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_holdout_rich_descriptor_v1.json",
            "step_8_event_lifecycle_ref": "experiments/configs/p26_event_lifecycle_summary_canonical_holdout_v1.json",
            "step_8_event_artifact_package_ref": "experiments/configs/p26_event_artifact_package_canonical_holdout_v1.json",
            "step_9_canonical_lane_bundle_ref": "experiments/configs/p26_canonical_lane_bundle_minimum_v1.json",
            "step_10_representation_failure_audit_ref": "experiments/configs/p26_representation_failure_audit_minimum_v1.json",
            "step_11_claim_readiness_audit_ref": "experiments/configs/p26_claim_readiness_audit_minimum_v1.json",
            "step_14_rich_region_descriptor_ref": "experiments/configs/p26_rich_region_descriptor_canonical_holdout_v1.json",
            "step_15_descriptor_event_bridge_ref": "experiments/configs/p26_descriptor_event_evidence_bridge_canonical_holdout_v1.json",
        },
    },
}


def _repo_path(ref: str) -> Path:
    path = Path(ref.split("#", 1)[0])
    return path if path.is_absolute() else REPO_ROOT / path


def _load_json(ref: str) -> dict[str, Any]:
    return json.loads(_repo_path(ref).read_text(encoding="utf-8"))


def _descriptor_ids(descriptor_payload: dict[str, Any]) -> set[str]:
    ids: set[str] = set()
    for item in descriptor_payload.get("basin_descriptors", []):
        if isinstance(item, dict) and isinstance(item.get("descriptor_id"), str):
            ids.add(item["descriptor_id"])
    for item in descriptor_payload.get("region_roles", []):
        if isinstance(item, dict) and isinstance(item.get("role_id"), str):
            ids.add(item["role_id"])
    for item in descriptor_payload.get("transport_corridor_descriptors", []):
        if isinstance(item, dict) and isinstance(item.get("corridor_id"), str):
            ids.add(item["corridor_id"])
    for item in descriptor_payload.get("compatibility_descriptors", []):
        if isinstance(item, dict) and isinstance(item.get("compatibility_id"), str):
            ids.add(item["compatibility_id"])
    return ids


def _bridge_descriptor_ids(bridge_payload: dict[str, Any]) -> set[str]:
    ids: set[str] = set()
    for record in bridge_payload.get("descriptor_event_evidence_records", []):
        if isinstance(record, dict):
            ids.update(item for item in record.get("descriptor_ids", []) if isinstance(item, str))
    return ids


def _lane_claim(claim_payload: dict[str, Any], lane_id: str) -> dict[str, Any] | None:
    for lane in claim_payload.get("lane_claim_audits", []):
        if isinstance(lane, dict) and lane.get("lane_id") == lane_id:
            return lane
    return None


def _lane_failure(failure_payload: dict[str, Any], lane_id: str) -> dict[str, Any] | None:
    for lane in failure_payload.get("lane_audits", []):
        if isinstance(lane, dict) and lane.get("lane_id") == lane_id:
            return lane
    return None


def _check(status: bool, check_id: str, details: str) -> dict[str, str]:
    return {"check_id": check_id, "status": "pass" if status else "fail", "details": details}


def _artifact_validation_results(step_chain_refs: dict[str, str]) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    results: list[dict[str, Any]] = []
    loaded: dict[str, dict[str, Any]] = {}
    for step_key, ref in step_chain_refs.items():
        errors: list[str] = []
        path = _repo_path(ref)
        if not path.exists():
            errors = [f"{ref} does not exist"]
        else:
            try:
                payload = _load_json(ref)
                loaded[step_key] = payload
                errors = STEP_VALIDATORS[step_key](payload)
            except Exception as exc:
                errors = [f"{ref} could not be loaded or validated: {exc}"]
        results.append(
            {
                "step_key": step_key,
                "artifact_ref": ref,
                "status": "pass" if not errors else "fail",
                "error_count": len(errors),
                "errors": errors,
            }
        )
    return results, loaded


def _cross_checks(lane_id: str, loaded: dict[str, dict[str, Any]]) -> tuple[list[dict[str, str]], bool, list[str], bool]:
    checks: list[dict[str, str]] = []
    mismatch_reasons: list[str] = []

    def add_identity_check(check_id: str, actual: Any, expected: str | None) -> None:
        if actual in (None, ""):
            checks.append(_check(True, check_id, "field absent from artifact; checked by linked artifact contract where applicable"))
            return
        ok = actual == expected
        if not ok:
            mismatch_reasons.append(check_id)
        checks.append(_check(ok, check_id, f"actual={actual!r}, expected={expected!r}"))

    for step_key, payload in loaded.items():
        add_identity_check(f"{step_key}.lane_id", payload.get("lane_id"), lane_id)
        add_identity_check(f"{step_key}.source_bundle_id", payload.get("source_bundle_id"), SOURCE_BUNDLE_ID)
        add_identity_check(f"{step_key}.matched_comparator_bundle_id", payload.get("matched_comparator_bundle_id"), MATCHED_COMPARATOR_BUNDLE_ID)
        add_identity_check(f"{step_key}.diagnostic_pack_version", payload.get("diagnostic_pack_version"), DIAGNOSTIC_PACK_VERSION)
        runtime_code_surface = payload.get("runtime_code_surface")
        if runtime_code_surface is None and isinstance(payload.get("runtime_code"), dict):
            runtime_code_surface = payload["runtime_code"].get("sim_script")
        add_identity_check(f"{step_key}.runtime_code_surface", runtime_code_surface, RUNTIME_CODE_SURFACE)

    descriptor = loaded.get("step_14_rich_region_descriptor_ref", {})
    bridge = loaded.get("step_15_descriptor_event_bridge_ref", {})
    missing_descriptor_ids = sorted(_bridge_descriptor_ids(bridge) - _descriptor_ids(descriptor))
    descriptor_localization_pass = not missing_descriptor_ids
    checks.append(
        _check(
            descriptor_localization_pass,
            "step15_descriptor_ids_exist_in_step14",
            "all Step-15 descriptor ids resolve" if descriptor_localization_pass else ", ".join(missing_descriptor_ids),
        )
    )

    bridge_links = bridge.get("paper20_24_evidence_links", [])
    placeholder_or_out_of_scope = all(
        isinstance(link, dict)
        and link.get("availability_status") in {"placeholder_not_yet_available", "out_of_scope", "available"}
        for link in bridge_links
    )
    placeholder_families = [
        link.get("evidence_family")
        for link in bridge_links
        if isinstance(link, dict) and link.get("availability_status") == "placeholder_not_yet_available"
    ]
    checks.append(
        _check(
            placeholder_or_out_of_scope,
            "p20_p24_unavailable_families_explicit",
            "placeholder families: " + ", ".join(str(item) for item in placeholder_families),
        )
    )

    boundary = bridge.get("paper25_claim_boundary", {}) if isinstance(bridge, dict) else {}
    paper25_status = boundary.get("paper25_envelope_status")
    no_claim_support = boundary.get("claim_support_allowed") is False and boundary.get("stronger_event_language_allowed") is False
    checks.append(_check(no_claim_support, "paper25_missing_blocks_bridge_claim_support", f"paper25_envelope_status={paper25_status}"))

    claim = loaded.get("step_11_claim_readiness_audit_ref", {})
    lane_claim = _lane_claim(claim, lane_id)
    claim_consistency = lane_claim is not None and lane_claim.get("audit_outcome") in {
        "downgrade_required",
        "representation_ready_but_claim_unresolved",
    }
    checks.append(
        _check(
            claim_consistency,
            "step11_non_promoting_outcome_consistent",
            f"audit_outcome={None if lane_claim is None else lane_claim.get('audit_outcome')}",
        )
    )

    failure = loaded.get("step_10_representation_failure_audit_ref", {})
    lane_failure = _lane_failure(failure, lane_id)
    source_or_translation_failure_ignored = False
    if lane_failure is not None:
        for failure_check in lane_failure.get("failure_checks", []):
            if (
                isinstance(failure_check, dict)
                and failure_check.get("check_id") in {"source_result_smuggling", "translation_authority_boundary"}
                and failure_check.get("status") == "fail"
            ):
                source_or_translation_failure_ignored = True
    checks.append(
        _check(
            not source_or_translation_failure_ignored,
            "step10_source_translation_failures_not_ignored",
            "no source_result_smuggling or translation_authority_boundary failure present",
        )
    )

    provenance_match = not mismatch_reasons
    return checks, provenance_match, mismatch_reasons, descriptor_localization_pass


def build_verification(lane_key: str, replay_command: str) -> dict[str, Any]:
    lane = LANES[lane_key]
    step_chain_refs = dict(lane["step_chain_refs"])
    artifact_results, loaded = _artifact_validation_results(step_chain_refs)
    cross_checks, provenance_match, mismatch_reasons, descriptor_localization_pass = _cross_checks(str(lane["lane_id"]), loaded)
    artifact_errors = any(result["status"] != "pass" for result in artifact_results)
    cross_check_errors = any(result["status"] != "pass" for result in cross_checks)

    bridge = loaded.get("step_15_descriptor_event_bridge_ref", {})
    boundary = bridge.get("paper25_claim_boundary", {}) if isinstance(bridge, dict) else {}
    paper25_envelope_status = boundary.get("paper25_envelope_status") or "missing"
    final_blockers = ["placeholder_p20_p24_evidence_families"]
    if paper25_envelope_status == "missing":
        final_blockers.extend(
            [
                "paper25_envelope_missing",
                "missing_same_seed_control_positive_holdout_panel",
                "missing_seed_replicate_panel",
                "missing_closure_functional_or_ambiguity_to_selection_proxy",
            ]
        )
    elif paper25_envelope_status == "present_and_aligned_runtime_evidence_negative":
        final_blockers.extend(
            [
                "appendix_c_witness_not_positive_on_sampled_steps",
                "appendix_c_action_fail_closed",
                "appendix_c_split_nonpersistent_candidate_not_allowed",
            ]
        )
    elif paper25_envelope_status == "present_and_aligned_candidate_evidence_audit_pending":
        final_blockers.append("candidate_event_evidence_non_promoting")
    if artifact_errors:
        final_blockers.append("validation_error")
    if not provenance_match:
        final_blockers.append("provenance_mismatch")
    if cross_check_errors:
        final_blockers.append("claim_overread")

    if artifact_errors:
        verification_status = "blocked_validation_error"
    elif not provenance_match:
        verification_status = "blocked_provenance_mismatch"
    elif cross_check_errors:
        verification_status = "blocked_claim_overread"
    else:
        verification_status = "pass_non_promoting"

    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "paper_id": "paper_26",
        "verification_id": lane["verification_id"],
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "lane_id": lane["lane_id"],
        "source_bundle_id": SOURCE_BUNDLE_ID,
        "matched_comparator_bundle_id": MATCHED_COMPARATOR_BUNDLE_ID,
        "runtime_code_surface": RUNTIME_CODE_SURFACE,
        "diagnostic_pack_version": DIAGNOSTIC_PACK_VERSION,
        "step_chain_refs": step_chain_refs,
        "artifact_validation_results": artifact_results,
        "cross_check_results": cross_checks,
        "provenance_match": provenance_match,
        "provenance_mismatch_reason_codes": mismatch_reasons,
        "descriptor_localization_pass": descriptor_localization_pass,
        "paper25_envelope_status": paper25_envelope_status,
        "final_blocker_summary": final_blockers,
        "verification_status": verification_status,
        "replay_command": replay_command,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify canonical P26 pipeline artifacts end-to-end without rerunning simulation.")
    parser.add_argument("--lane", choices=["positive", "holdout", "positive_step19_2_unblocked", "all"], default="all")
    parser.add_argument("--out", help="Output file. Valid only with --lane positive or --lane holdout.")
    parser.add_argument("--out-dir", default="experiments/configs", help="Output directory for --lane all or default lane outputs.")
    parser.add_argument("--replay-command", help="Exact command to record in emitted verification artifact(s).")
    args = parser.parse_args()

    lanes = ["positive", "holdout"] if args.lane == "all" else [args.lane]
    if args.out and len(lanes) != 1:
        parser.error("--out can only be used with --lane positive or --lane holdout")

    failures: list[str] = []
    for lane_key in lanes:
        if args.out:
            out_path = Path(args.out)
        else:
            out_path = Path(args.out_dir) / str(LANES[lane_key]["out_name"])
        if not out_path.is_absolute():
            out_path = REPO_ROOT / out_path
        replay_command = args.replay_command
        if replay_command is None:
            if args.out:
                replay_command = f"./venv/bin/python experiments/scripts/p26_verify_end_to_end_pipeline.py --lane {lane_key} --out {args.out}"
            else:
                replay_command = f"./venv/bin/python experiments/scripts/p26_verify_end_to_end_pipeline.py --lane {lane_key} --out-dir {args.out_dir}"
        payload = build_verification(lane_key, replay_command)
        validation_errors = validate_p26_e2e_pipeline_verification(payload)
        if validation_errors:
            failures.append(f"{lane_key}: " + "; ".join(validation_errors))
        _write_json(out_path, payload)

    if failures:
        for failure in failures:
            print(failure, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
