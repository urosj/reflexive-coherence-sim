from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from p26_adequacy_certificate_contract import validate_p26_landscape_adequacy_certificate
from p26_event_lifecycle_contract import validate_p26_event_lifecycle_summary

SCHEMA_ID = "p26_event_artifact_package_v1"
SCHEMA_VERSION = "1.0.0"
EVENT_ARTIFACT_PACKAGE_VERSION = "1.0.0"
RUNTIME_DIAGNOSTICS_SCHEMA_ID = "p26_runtime_geometry_diagnostics_package_v1"
RUNTIME_DIAGNOSTICS_SCHEMA_VERSION = "1.0.0"
EVENT_LIFECYCLE_SCHEMA_ID = "p26_event_lifecycle_summary_v1"
EVENT_LIFECYCLE_SCHEMA_VERSION = "1.0.0"
CERTIFICATE_SCHEMA_ID = "p26_landscape_adequacy_certificate_v1"
CERTIFICATE_SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

TRANSLATION_MODES = {
    "lossless_source_normalization",
    "direct_translation",
    "explicit_enrichment",
}
LOWERING_LANES = {"pde_native", "compatibility", "mixed"}
SEMANTIC_AUTHORITIES = {"direct_source", "explicit_enrichment", "runtime_only"}
REVIEW_STATUSES = {"exploratory_only", "review_required", "ready_for_claim_audit"}
RECONSTRUCTION_STEP_AXES = {"simulation_step", "event_relative_step"}
ARTIFACT_CLASS_KEYS = {
    "time_resolved_field_dumps",
    "basin_compatibility",
    "aligned_diagnostic_summaries",
    "event_lifecycle",
    "retained_negative",
    "structured_snapshot_sidecars",
    "concentration_cautions",
}
SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array_of_strings(name: str, value: Any, errors: list[str]) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    return value


def _candidate_local_ref_path(ref: str) -> Path | None:
    if "/" not in ref and not Path(ref).is_absolute():
        return None
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    return candidate


def _resolve_local_json_ref(ref: str) -> Path | None:
    candidate = _candidate_local_ref_path(ref)
    if candidate is not None and candidate.exists() and candidate.suffix.lower() == ".json":
        return candidate
    return None


def _validate_local_path_exists(name: str, ref: str, errors: list[str]) -> None:
    if not isinstance(ref, str) or not ref.strip():
        errors.append(f"{name} must be a non-empty string")
        return
    candidate = _candidate_local_ref_path(ref)
    if candidate is not None and not candidate.exists():
        errors.append(f"{name} does not resolve to an existing artifact")


def validate_p26_event_artifact_package(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_top = {
        "schema_id",
        "schema_version",
        "paper_id",
        "event_artifact_package_version",
        "generated_at_utc",
        "lane_id",
        "runtime_diagnostics_package_ref",
        "runtime_diagnostics_package_schema_id",
        "runtime_diagnostics_package_schema_version",
        "event_lifecycle_summary_ref",
        "event_lifecycle_summary_schema_id",
        "event_lifecycle_summary_schema_version",
        "certificate_ref",
        "certificate_schema_id",
        "certificate_schema_version",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "translation_mode",
        "lowering_lane",
        "semantic_authority",
        "diagnostic_pack_version",
        "runtime_code",
        "artifact_review_status",
        "artifact_review_completed",
        "claim_boundary_note",
        "declared_artifacts",
        "artifact_hashes",
        "artifact_proof_roles",
        "artifact_classes",
        "reconstruction_metadata",
        "concentration_caution_annotations",
        "evidence_index",
        "claim_readiness_blockers",
    }
    missing = sorted(required_top - payload.keys())
    if missing:
        errors.append(f"missing top-level keys: {', '.join(missing)}")
        return errors

    if payload.get("schema_id") != SCHEMA_ID:
        errors.append(f"schema_id must be {SCHEMA_ID}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if payload.get("paper_id") != "paper_26":
        errors.append("paper_id must be paper_26")
    if payload.get("event_artifact_package_version") != EVENT_ARTIFACT_PACKAGE_VERSION:
        errors.append(f"event_artifact_package_version must be {EVENT_ARTIFACT_PACKAGE_VERSION}")
    for key in (
        "generated_at_utc",
        "lane_id",
        "runtime_diagnostics_package_ref",
        "event_lifecycle_summary_ref",
        "certificate_ref",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "diagnostic_pack_version",
        "claim_boundary_note",
    ):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            errors.append(f"{key} must be a non-empty string")
    if payload.get("runtime_diagnostics_package_schema_id") != RUNTIME_DIAGNOSTICS_SCHEMA_ID:
        errors.append(f"runtime_diagnostics_package_schema_id must be {RUNTIME_DIAGNOSTICS_SCHEMA_ID}")
    if payload.get("runtime_diagnostics_package_schema_version") != RUNTIME_DIAGNOSTICS_SCHEMA_VERSION:
        errors.append(f"runtime_diagnostics_package_schema_version must be {RUNTIME_DIAGNOSTICS_SCHEMA_VERSION}")
    if payload.get("event_lifecycle_summary_schema_id") != EVENT_LIFECYCLE_SCHEMA_ID:
        errors.append(f"event_lifecycle_summary_schema_id must be {EVENT_LIFECYCLE_SCHEMA_ID}")
    if payload.get("event_lifecycle_summary_schema_version") != EVENT_LIFECYCLE_SCHEMA_VERSION:
        errors.append(f"event_lifecycle_summary_schema_version must be {EVENT_LIFECYCLE_SCHEMA_VERSION}")
    if payload.get("certificate_schema_id") != CERTIFICATE_SCHEMA_ID:
        errors.append(f"certificate_schema_id must be {CERTIFICATE_SCHEMA_ID}")
    if payload.get("certificate_schema_version") != CERTIFICATE_SCHEMA_VERSION:
        errors.append(f"certificate_schema_version must be {CERTIFICATE_SCHEMA_VERSION}")
    if payload.get("translation_mode") not in TRANSLATION_MODES:
        errors.append("translation_mode has invalid value")
    if payload.get("lowering_lane") not in LOWERING_LANES:
        errors.append("lowering_lane has invalid value")
    if payload.get("semantic_authority") not in SEMANTIC_AUTHORITIES:
        errors.append("semantic_authority has invalid value")
    if payload.get("artifact_review_status") not in REVIEW_STATUSES:
        errors.append("artifact_review_status has invalid value")
    if not isinstance(payload.get("artifact_review_completed"), bool):
        errors.append("artifact_review_completed must be boolean")
    runtime_code = _require_mapping("runtime_code", payload.get("runtime_code"), errors)
    if runtime_code is not None:
        sim_script = runtime_code.get("sim_script")
        sim_script_name = runtime_code.get("sim_script_name")
        if not isinstance(sim_script, str) or not sim_script.strip():
            errors.append("runtime_code.sim_script must be a non-empty string")
        else:
            _validate_local_path_exists("runtime_code.sim_script", sim_script, errors)
        if not isinstance(sim_script_name, str) or not sim_script_name.strip():
            errors.append("runtime_code.sim_script_name must be a non-empty string")
        elif isinstance(sim_script, str) and sim_script.strip() and Path(sim_script).name != sim_script_name:
            errors.append("runtime_code.sim_script_name must match basename(runtime_code.sim_script)")

    declared_artifacts = _require_array_of_strings("declared_artifacts", payload.get("declared_artifacts"), errors)
    declared_set = set(declared_artifacts)

    artifact_hashes = _require_mapping("artifact_hashes", payload.get("artifact_hashes"), errors)
    if artifact_hashes is not None:
        if set(artifact_hashes.keys()) != declared_set:
            errors.append("artifact_hashes keys must match declared_artifacts exactly")
        for key, value in artifact_hashes.items():
            if key in declared_set and (not isinstance(value, str) or SHA256_RE.fullmatch(value) is None):
                errors.append(f"artifact_hashes[{key!r}] must be a sha256:<hex> string")

    artifact_proof_roles = _require_mapping("artifact_proof_roles", payload.get("artifact_proof_roles"), errors)
    if artifact_proof_roles is not None:
        if set(artifact_proof_roles.keys()) != declared_set:
            errors.append("artifact_proof_roles keys must match declared_artifacts exactly")
        for key, value in artifact_proof_roles.items():
            if key in declared_set and (not isinstance(value, str) or not value.strip()):
                errors.append(f"artifact_proof_roles[{key!r}] must be a non-empty string")

    artifact_classes = _require_mapping("artifact_classes", payload.get("artifact_classes"), errors)
    if artifact_classes is not None:
        missing_classes = sorted(ARTIFACT_CLASS_KEYS - artifact_classes.keys())
        if missing_classes:
            errors.append(f"artifact_classes missing keys: {', '.join(missing_classes)}")
        for key in sorted(ARTIFACT_CLASS_KEYS & artifact_classes.keys()):
            values = _require_array_of_strings(f"artifact_classes.{key}", artifact_classes.get(key), errors)
            unknown = sorted(set(values) - declared_set)
            if unknown:
                errors.append(f"artifact_classes.{key} contains undeclared artifacts: {', '.join(unknown)}")
            if isinstance(artifact_proof_roles, dict):
                missing_roles = sorted(item for item in set(values) if item not in artifact_proof_roles)
                if missing_roles:
                    errors.append(f"artifact_classes.{key} contains artifacts without proof roles: {', '.join(missing_roles)}")

    reconstruction = _require_mapping("reconstruction_metadata", payload.get("reconstruction_metadata"), errors)
    if reconstruction is not None:
        if reconstruction.get("step_axis_kind") not in RECONSTRUCTION_STEP_AXES:
            errors.append("reconstruction_metadata.step_axis_kind has invalid value")
        interval = reconstruction.get("snapshot_interval_steps")
        if not isinstance(interval, int) or interval <= 0:
            errors.append("reconstruction_metadata.snapshot_interval_steps must be a positive integer")
        if not isinstance(reconstruction.get("field_dump_format"), str) or not reconstruction["field_dump_format"].strip():
            errors.append("reconstruction_metadata.field_dump_format must be a non-empty string")
        if not isinstance(reconstruction.get("requires_external_replayer"), bool):
            errors.append("reconstruction_metadata.requires_external_replayer must be boolean")

    caution_annotations = payload.get("concentration_caution_annotations")
    if not isinstance(caution_annotations, list):
        errors.append("concentration_caution_annotations must be an array")
    else:
        for idx, entry in enumerate(caution_annotations):
            caution = _require_mapping(f"concentration_caution_annotations[{idx}]", entry, errors)
            if caution is None:
                continue
            artifact_path = caution.get("artifact_path")
            if artifact_path not in declared_set:
                errors.append(f"concentration_caution_annotations[{idx}].artifact_path must reference a declared artifact")
            if not isinstance(caution.get("note"), str) or not caution["note"].strip():
                errors.append(f"concentration_caution_annotations[{idx}].note must be a non-empty string")

    evidence_index = payload.get("evidence_index")
    if not isinstance(evidence_index, list):
        errors.append("evidence_index must be an array")
    else:
        seen_paths: set[str] = set()
        for idx, entry in enumerate(evidence_index):
            item = _require_mapping(f"evidence_index[{idx}]", entry, errors)
            if item is None:
                continue
            artifact_path = item.get("artifact_path")
            if artifact_path not in declared_set:
                errors.append(f"evidence_index[{idx}].artifact_path must reference a declared artifact")
                continue
            seen_paths.add(str(artifact_path))
            expected_hash = artifact_hashes.get(artifact_path) if isinstance(artifact_hashes, dict) else None
            expected_role = artifact_proof_roles.get(artifact_path) if isinstance(artifact_proof_roles, dict) else None
            if item.get("artifact_hash_sha256") != expected_hash:
                errors.append(f"evidence_index[{idx}].artifact_hash_sha256 must match artifact_hashes[{artifact_path!r}]")
            if item.get("proof_role") != expected_role:
                errors.append(f"evidence_index[{idx}].proof_role must match artifact_proof_roles[{artifact_path!r}]")
        if seen_paths != declared_set:
            errors.append("evidence_index must cover each declared artifact exactly once")

    claim_blockers = _require_array_of_strings("claim_readiness_blockers", payload.get("claim_readiness_blockers"), errors)
    for artifact_path in declared_artifacts:
        _validate_local_path_exists(f"declared_artifacts[{artifact_path}]", artifact_path, errors)

    runtime_ref = payload.get("runtime_diagnostics_package_ref")
    runtime_payload: dict[str, Any] | None = None
    if isinstance(runtime_ref, str) and runtime_ref.strip():
        runtime_path = _resolve_local_json_ref(runtime_ref)
        if runtime_path is not None:
            try:
                runtime_payload = json.loads(runtime_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append("runtime_diagnostics_package_ref could not be parsed as JSON: " + str(exc))
            else:
                if runtime_payload.get("schema_id") != payload.get("runtime_diagnostics_package_schema_id"):
                    errors.append("runtime_diagnostics_package_ref schema_id does not match runtime_diagnostics_package_schema_id")
                if runtime_payload.get("schema_version") != payload.get("runtime_diagnostics_package_schema_version"):
                    errors.append("runtime_diagnostics_package_ref schema_version does not match runtime_diagnostics_package_schema_version")
                provenance = runtime_payload.get("provenance")
                if isinstance(provenance, dict):
                    for src_key, dst_key in (
                        ("source_bundle_id", "source_bundle_id"),
                        ("matched_comparator_bundle_id", "matched_comparator_bundle_id"),
                        ("translation_mode", "translation_mode"),
                        ("lowering_lane", "lowering_lane"),
                        ("semantic_authority", "semantic_authority"),
                    ):
                        if provenance.get(src_key) != payload.get(dst_key):
                            errors.append(f"runtime_diagnostics_package_ref provenance.{src_key} does not match {dst_key}")
                if runtime_payload.get("diagnostic_pack_version") != payload.get("diagnostic_pack_version"):
                    errors.append("runtime_diagnostics_package_ref diagnostic_pack_version does not match artifact package diagnostic_pack_version")

    lifecycle_ref = payload.get("event_lifecycle_summary_ref")
    lifecycle_payload: dict[str, Any] | None = None
    if isinstance(lifecycle_ref, str) and lifecycle_ref.strip():
        lifecycle_path = _resolve_local_json_ref(lifecycle_ref)
        if lifecycle_path is not None:
            try:
                lifecycle_payload = json.loads(lifecycle_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append("event_lifecycle_summary_ref could not be parsed as JSON: " + str(exc))
            else:
                lifecycle_errors = validate_p26_event_lifecycle_summary(lifecycle_payload)
                if lifecycle_errors:
                    errors.append(
                        "event_lifecycle_summary_ref failed validation: "
                        + "; ".join(lifecycle_errors)
                    )
                if lifecycle_payload.get("schema_id") != payload.get("event_lifecycle_summary_schema_id"):
                    errors.append("event_lifecycle_summary_ref schema_id does not match event_lifecycle_summary_schema_id")
                if lifecycle_payload.get("schema_version") != payload.get("event_lifecycle_summary_schema_version"):
                    errors.append("event_lifecycle_summary_ref schema_version does not match event_lifecycle_summary_schema_version")
                for key in ("source_bundle_id", "matched_comparator_bundle_id", "translation_mode", "lowering_lane", "semantic_authority", "diagnostic_pack_version"):
                    if lifecycle_payload.get(key) != payload.get(key):
                        errors.append(f"event_lifecycle_summary_ref {key} does not match artifact package {key}")

    certificate_ref = payload.get("certificate_ref")
    certificate_payload: dict[str, Any] | None = None
    if isinstance(certificate_ref, str) and certificate_ref.strip():
        certificate_path = _resolve_local_json_ref(certificate_ref)
        if certificate_path is not None:
            try:
                certificate_payload = json.loads(certificate_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append("certificate_ref could not be parsed as JSON: " + str(exc))
            else:
                certificate_errors = validate_p26_landscape_adequacy_certificate(certificate_payload)
                if certificate_errors:
                    errors.append(
                        "certificate_ref failed validation: "
                        + "; ".join(certificate_errors)
                    )
                if certificate_payload.get("schema_id") != payload.get("certificate_schema_id"):
                    errors.append("certificate_ref schema_id does not match certificate_schema_id")
                if certificate_payload.get("schema_version") != payload.get("certificate_schema_version"):
                    errors.append("certificate_ref schema_version does not match certificate_schema_version")
                provenance = certificate_payload.get("provenance")
                if isinstance(provenance, dict):
                    if provenance.get("matched_comparator_bundle_id") != payload.get("matched_comparator_bundle_id"):
                        errors.append("certificate_ref provenance.matched_comparator_bundle_id does not match matched_comparator_bundle_id")
                    if provenance.get("translation_mode") != payload.get("translation_mode"):
                        errors.append("certificate_ref provenance.translation_mode does not match translation_mode")
                    if provenance.get("lowering_lane") != payload.get("lowering_lane"):
                        errors.append("certificate_ref provenance.lowering_lane does not match lowering_lane")
                    if provenance.get("semantic_authority") != payload.get("semantic_authority"):
                        errors.append("certificate_ref provenance.semantic_authority does not match semantic_authority")
                    if provenance.get("diagnostic_pack_version") != payload.get("diagnostic_pack_version"):
                        errors.append("certificate_ref provenance.diagnostic_pack_version does not match diagnostic_pack_version")
                source_surface = ((certificate_payload.get("surfaces") or {}).get("source_adequacy") or {})
                if source_surface.get("source_adequacy_contract_bundle_id") != payload.get("source_bundle_id"):
                    errors.append("certificate_ref source_adequacy contract bundle does not match source_bundle_id")

    if runtime_ref not in declared_set:
        errors.append("runtime_diagnostics_package_ref must appear in declared_artifacts")
    if lifecycle_ref not in declared_set:
        errors.append("event_lifecycle_summary_ref must appear in declared_artifacts")
    if certificate_ref not in declared_set:
        errors.append("certificate_ref must appear in declared_artifacts")

    if payload.get("artifact_review_status") == "ready_for_claim_audit":
        if payload.get("artifact_review_completed") is not True:
            errors.append("artifact_review_status=ready_for_claim_audit requires artifact_review_completed=true")
        if isinstance(artifact_classes, dict):
            if not artifact_classes.get("time_resolved_field_dumps"):
                errors.append("artifact_review_status=ready_for_claim_audit requires time_resolved_field_dumps artifacts")
            if not artifact_classes.get("event_lifecycle"):
                errors.append("artifact_review_status=ready_for_claim_audit requires event_lifecycle artifacts")
            if not artifact_classes.get("aligned_diagnostic_summaries"):
                errors.append("artifact_review_status=ready_for_claim_audit requires aligned_diagnostic_summaries artifacts")
            retained_negative_required = bool(((lifecycle_payload or {}).get("retained_negative") or {}).get("required"))
            if retained_negative_required and not artifact_classes.get("retained_negative"):
                errors.append("artifact_review_status=ready_for_claim_audit requires retained_negative artifacts when the lifecycle summary marks them required")
        if lifecycle_payload is not None and lifecycle_payload.get("event_status") == "placeholder_only":
            errors.append("artifact_review_status=ready_for_claim_audit is incompatible with placeholder_only event lifecycle status")
        if lifecycle_payload is not None:
            lifecycle_blockers = lifecycle_payload.get("claim_readiness_blockers")
            if isinstance(lifecycle_blockers, list) and lifecycle_blockers:
                errors.append(
                    "artifact_review_status=ready_for_claim_audit requires referenced event lifecycle claim_readiness_blockers to be empty"
                )
        if certificate_payload is not None:
            if certificate_payload.get("certificate_status") != "pass":
                errors.append("artifact_review_status=ready_for_claim_audit requires certificate_ref certificate_status=pass")
            claim_surface = ((certificate_payload.get("surfaces") or {}).get("claim_control_compatibility") or {})
            if claim_surface.get("surface_status") != "pass":
                errors.append(
                    "artifact_review_status=ready_for_claim_audit requires certificate_ref claim_control_compatibility.surface_status=pass"
                )
        if claim_blockers:
            errors.append("artifact_review_status=ready_for_claim_audit requires empty claim_readiness_blockers")

    return errors
