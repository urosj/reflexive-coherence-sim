from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA_ID = "p26f_evidence_attachment_v1"
SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")
EVIDENCE_FAMILIES = {
    "p20_perturb_return",
    "p21_spark_proxy_sensitivity",
    "p22_normal_form_witness",
    "p23_basin_split_validation",
    "p24_comparator_control",
}
SOURCE_PAPER_BY_FAMILY = {
    "p20_perturb_return": "paper_20",
    "p21_spark_proxy_sensitivity": "paper_21",
    "p22_normal_form_witness": "paper_22",
    "p23_basin_split_validation": "paper_23",
    "p24_comparator_control": "paper_24",
}
ATTACHMENT_MODES = {
    "direct_family_artifact",
    "adapter_record",
    "methodological_context_only",
    "negative_evidence_record",
    "scope_mismatch_record",
}
EVIDENCE_STATUSES = {
    "candidate_support",
    "partial_support",
    "negative",
    "scope_mismatch",
    "not_available",
}
P25_EVIDENCE_CLASSIFICATIONS = {
    "accepted",
    "strong_candidate",
    "candidate",
    "diagnostic",
    "superseded",
    "rejected",
    "needs_rerun",
    "not_available",
    "scope_mismatch",
}
P25_CLAIM_CEILINGS = {
    "not_available",
    "diagnostic_only",
    "descriptive_only",
    "candidate_event_only",
    "candidate_continuation_support_only",
    "bounded_claim_ready",
}
SCOPE_CHECK_KEYS = {
    "lane_id_match",
    "runtime_code_surface_match",
    "diagnostic_pack_match",
    "comparator_bundle_match",
    "descriptor_scope_match",
    "retained_negative_scope_match",
    "seed_replicate_scope_match",
}
BLOCKED_STRONGER_TERMS = {
    "semantic_transfer",
    "collapse",
    "commitment",
    "formal_spark",
    "pygrc_equivalent_graph_event",
}
REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "attachment_id",
    "evidence_family",
    "source_paper",
    "attachment_mode",
    "lane_id",
    "source_bundle_id",
    "matched_comparator_bundle_id",
    "runtime_code_surface",
    "diagnostic_pack_version",
    "descriptor_refs",
    "source_artifact_refs",
    "retained_negative_refs",
    "evidence_summary",
    "claim_boundary",
    "scope_compatibility",
}


def _require_string(name: str, value: Any, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{name} must be a non-empty string")
        return ""
    return value


def _require_bool(name: str, value: Any, errors: list[str]) -> bool:
    if not isinstance(value, bool):
        errors.append(f"{name} must be a boolean")
        return False
    return value


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_string_array(name: str, value: Any, errors: list[str], *, min_items: int = 0) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _resolve_ref(ref: str) -> Path:
    path_part = ref.split("#", 1)[0]
    path = Path(path_part)
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path


def _validate_json_ref(name: str, ref: str, errors: list[str]) -> None:
    path = _resolve_ref(ref)
    if not path.exists() or path.suffix.lower() != ".json":
        errors.append(f"{name} does not resolve to a readable JSON artifact")
        return
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{name} could not be parsed as JSON: {exc}")


def _validate_ref_array(name: str, value: Any, errors: list[str], *, min_items: int = 1) -> list[str]:
    refs = _require_string_array(name, value, errors, min_items=min_items)
    for idx, ref in enumerate(refs):
        _validate_json_ref(f"{name}[{idx}]", ref, errors)
    return refs


def _validate_evidence_summary(value: Any, errors: list[str]) -> dict[str, Any] | None:
    summary = _require_mapping("evidence_summary", value, errors)
    if summary is None:
        return None
    status = summary.get("status")
    if status not in EVIDENCE_STATUSES:
        errors.append("evidence_summary.status has invalid value")
    p25_class = summary.get("p25_evidence_classification")
    if p25_class not in P25_EVIDENCE_CLASSIFICATIONS:
        errors.append("evidence_summary.p25_evidence_classification has invalid value")
    p25_ceiling = summary.get("p25_claim_ceiling")
    if p25_ceiling not in P25_CLAIM_CEILINGS:
        errors.append("evidence_summary.p25_claim_ceiling has invalid value")
    holdout_class = summary.get("holdout_evidence_classification")
    if holdout_class not in P25_EVIDENCE_CLASSIFICATIONS:
        errors.append("evidence_summary.holdout_evidence_classification has invalid value")
    fixed_substrate_caution = _require_bool(
        "evidence_summary.fixed_substrate_caution", summary.get("fixed_substrate_caution"), errors
    )
    metrics = _require_mapping("evidence_summary.summary_metrics", summary.get("summary_metrics"), errors)
    if metrics is not None and not metrics:
        errors.append("evidence_summary.summary_metrics must not be empty")
    if status in {"candidate_support", "partial_support"} and fixed_substrate_caution is not True:
        errors.append("candidate/partial support requires evidence_summary.fixed_substrate_caution=true")
    if status == "candidate_support" and p25_class not in {"candidate", "strong_candidate", "accepted"}:
        errors.append("candidate_support requires candidate, strong_candidate, or accepted P25 evidence classification")
    return summary


def _validate_claim_boundary(value: Any, errors: list[str]) -> dict[str, Any] | None:
    boundary = _require_mapping("claim_boundary", value, errors)
    if boundary is None:
        return None
    claim_support_allowed = _require_bool(
        "claim_boundary.claim_support_allowed", boundary.get("claim_support_allowed"), errors
    )
    non_promoting = _require_bool("claim_boundary.non_promoting", boundary.get("non_promoting"), errors)
    _require_string("claim_boundary.allowed_claim_ceiling", boundary.get("allowed_claim_ceiling"), errors)
    _require_string("claim_boundary.non_promoting_note", boundary.get("non_promoting_note"), errors)
    blocked_terms = set(
        _require_string_array(
            "claim_boundary.blocked_stronger_terms", boundary.get("blocked_stronger_terms"), errors, min_items=1
        )
    )
    missing_terms = BLOCKED_STRONGER_TERMS - blocked_terms
    for term in sorted(missing_terms):
        errors.append(f"claim_boundary.blocked_stronger_terms must include {term}")
    if claim_support_allowed:
        errors.append("claim_boundary.claim_support_allowed must be false for Step-23 adapter records")
    if non_promoting is not True:
        errors.append("claim_boundary.non_promoting must be true for Step-23 adapter records")
    return boundary


def _validate_scope_compatibility(value: Any, errors: list[str]) -> dict[str, Any] | None:
    scope = _require_mapping("scope_compatibility", value, errors)
    if scope is None:
        return None
    all_pass = _require_bool(
        "scope_compatibility.all_required_scope_checks_pass",
        scope.get("all_required_scope_checks_pass"),
        errors,
    )
    checks = _require_mapping("scope_compatibility.scope_checks", scope.get("scope_checks"), errors)
    if checks is not None:
        missing = SCOPE_CHECK_KEYS - set(checks)
        extra = set(checks) - SCOPE_CHECK_KEYS
        for key in sorted(missing):
            errors.append(f"scope_compatibility.scope_checks missing {key}")
        for key in sorted(extra):
            errors.append(f"scope_compatibility.scope_checks has unknown key {key}")
        checked_values = []
        for key in sorted(SCOPE_CHECK_KEYS & set(checks)):
            checked_values.append(_require_bool(f"scope_compatibility.scope_checks.{key}", checks.get(key), errors))
        if all_pass and checked_values and not all(checked_values):
            errors.append("scope_compatibility.all_required_scope_checks_pass=true conflicts with failed scope checks")
    reason_codes = _require_string_array(
        "scope_compatibility.reason_codes", scope.get("reason_codes"), errors, min_items=0
    )
    if not all_pass and not reason_codes:
        errors.append("scope mismatch requires scope_compatibility.reason_codes")
    return scope


def validate_p26f_evidence_attachment(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_TOP_LEVEL_KEYS - set(payload)
    for key in sorted(missing):
        errors.append(f"missing required top-level key: {key}")

    if payload.get("schema_id") != SCHEMA_ID:
        errors.append(f"schema_id must be {SCHEMA_ID}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if payload.get("paper_id") != "paper_26":
        errors.append("paper_id must be paper_26")

    attachment_id = _require_string("attachment_id", payload.get("attachment_id"), errors)
    family = _require_string("evidence_family", payload.get("evidence_family"), errors)
    source_paper = _require_string("source_paper", payload.get("source_paper"), errors)
    mode = _require_string("attachment_mode", payload.get("attachment_mode"), errors)
    for key in (
        "lane_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "runtime_code_surface",
        "diagnostic_pack_version",
    ):
        _require_string(key, payload.get(key), errors)

    if family and family not in EVIDENCE_FAMILIES:
        errors.append(f"evidence_family has invalid value {family}")
    expected_paper = SOURCE_PAPER_BY_FAMILY.get(family)
    if expected_paper and source_paper != expected_paper:
        errors.append(f"source_paper must be {expected_paper} for {family}")
    if mode and mode not in ATTACHMENT_MODES:
        errors.append(f"attachment_mode has invalid value {mode}")
    if payload.get("diagnostic_pack_version") and not DIAGNOSTIC_PACK_VERSION_RE.match(str(payload["diagnostic_pack_version"])):
        errors.append("diagnostic_pack_version must match ^p26_diag_pack_v[0-9]+$")

    _validate_ref_array("descriptor_refs", payload.get("descriptor_refs"), errors)
    _validate_ref_array("source_artifact_refs", payload.get("source_artifact_refs"), errors)
    _validate_ref_array("retained_negative_refs", payload.get("retained_negative_refs"), errors)
    summary = _validate_evidence_summary(payload.get("evidence_summary"), errors)
    boundary = _validate_claim_boundary(payload.get("claim_boundary"), errors)
    scope = _validate_scope_compatibility(payload.get("scope_compatibility"), errors)

    if mode == "adapter_record" and summary and summary.get("status") == "not_available":
        errors.append("adapter_record cannot use evidence_summary.status=not_available")
    if mode == "scope_mismatch_record":
        if summary and summary.get("status") != "scope_mismatch":
            errors.append("scope_mismatch_record requires evidence_summary.status=scope_mismatch")
        if scope and scope.get("all_required_scope_checks_pass") is True:
            errors.append("scope_mismatch_record cannot have all_required_scope_checks_pass=true")
    if boundary and summary and boundary.get("allowed_claim_ceiling") != summary.get("p25_claim_ceiling"):
        errors.append("claim_boundary.allowed_claim_ceiling must match evidence_summary.p25_claim_ceiling")
    if attachment_id and source_paper.replace("paper_", "p") not in attachment_id:
        errors.append("attachment_id should include source paper prefix for traceability")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: p26f_evidence_attachment_contract.py <attachment.json> [...]", file=sys.stderr)
        return 2
    exit_code = 0
    for raw_path in argv[1:]:
        path = Path(raw_path)
        payload = json.loads(path.read_text(encoding="utf-8"))
        errors = validate_p26f_evidence_attachment(payload)
        if errors:
            exit_code = 1
            for error in errors:
                print(f"{path}: {error}")
        else:
            print(f"{path}: ok")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
