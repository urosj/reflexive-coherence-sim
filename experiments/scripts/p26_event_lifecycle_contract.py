from __future__ import annotations

import json
from pathlib import Path
from typing import Any


SCHEMA_ID = "p26_event_lifecycle_summary_v1"
SCHEMA_VERSION = "1.0.0"
EVENT_LIFECYCLE_VERSION = "1.0.0"
RUNTIME_DIAGNOSTICS_SCHEMA_ID = "p26_runtime_geometry_diagnostics_package_v1"
RUNTIME_DIAGNOSTICS_SCHEMA_VERSION = "1.0.0"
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
EVENT_STATUSES = {"placeholder_only", "windowed_measurement", "counterexample_attached"}
WINDOW_STATUSES = {"available", "placeholder"}
RETAINED_NEGATIVE_STATUSES = {"attached", "not_required", "missing"}
AMBIGUITY_BASES = {
    "matched_alternative_overlap",
    "matched_alternative_boundary_probe",
    "placeholder_only",
}
CAUTION_TYPES = {
    "fixed_grid_intensity",
    "concentration_peak_overread",
    "endpoint_only_snapshot_risk",
}
PLACEHOLDER_BLOCKER_TOKENS = {
    "pre_event_ambiguity": "pre-event ambiguity",
    "transition_window": "transition window",
    "post_event_persistence": "post-event persistence",
    "retained_negative": "retained negative",
}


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
    if "/" not in ref and not ref.endswith(".json"):
        return None
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    return candidate


def _resolve_local_json_ref(ref: str) -> Path | None:
    candidate = _candidate_local_ref_path(ref)
    if candidate is not None and candidate.exists():
        return candidate
    return None


def _split_artifact_ref(ref: str) -> tuple[str, str | None]:
    base, sep, fragment = ref.partition("#")
    if not sep:
        return ref, None
    return base, fragment


def _resolve_json_pointer(payload: Any, pointer: str) -> Any:
    current = payload
    for token in pointer.split("/")[1:]:
        key = token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            if key not in current:
                raise KeyError(key)
            current = current[key]
        elif isinstance(current, list):
            current = current[int(key)]
        else:
            raise KeyError(key)
    return current


def _validate_artifact_ref(name: str, ref: str, errors: list[str]) -> None:
    if not isinstance(ref, str) or not ref.strip():
        errors.append(f"{name} must be a non-empty string")
        return
    base_ref, fragment = _split_artifact_ref(ref)
    if fragment is not None and fragment and not fragment.startswith("/"):
        errors.append(f"{name} JSON pointer fragments must start with '/'")
        return
    candidate = _candidate_local_ref_path(base_ref)
    if candidate is None:
        return
    if not candidate.exists():
        errors.append(f"{name} base artifact does not resolve to an existing file")
        return
    if fragment is None or candidate.suffix.lower() != ".json":
        return
    try:
        payload = json.loads(candidate.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{name} base artifact could not be parsed as JSON: {exc}")
        return
    if fragment:
        try:
            _resolve_json_pointer(payload, fragment)
        except Exception:
            errors.append(f"{name} JSON pointer does not resolve within {candidate}")


def _validate_window(
    name: str,
    value: Any,
    *,
    require_relative_match: bool,
    errors: list[str],
) -> dict[str, Any] | None:
    window = _require_mapping(name, value, errors)
    if window is None:
        return None
    if window.get("status") not in WINDOW_STATUSES:
        errors.append(f"{name}.status has invalid value")
    if not isinstance(window.get("interpretation_boundary"), str) or not window["interpretation_boundary"].strip():
        errors.append(f"{name}.interpretation_boundary must be a non-empty string")
    _validate_artifact_ref(f"{name}.artifact_ref", window.get("artifact_ref"), errors)
    if window.get("ambiguity_basis") not in AMBIGUITY_BASES:
        errors.append(f"{name}.ambiguity_basis has invalid value")
    matched_ids = _require_array_of_strings(f"{name}.matched_alternative_ids", window.get("matched_alternative_ids"), errors)
    if not isinstance(window.get("relative_to_matched_alternatives"), bool):
        errors.append(f"{name}.relative_to_matched_alternatives must be boolean")

    status = window.get("status")
    start_step = window.get("start_step")
    end_step = window.get("end_step")
    if status == "available":
        for field_name, field_value in ((f"{name}.start_step", start_step), (f"{name}.end_step", end_step)):
            if not isinstance(field_value, int) or field_value < 0:
                errors.append(f"{field_name} must be a non-negative integer when status=available")
        if isinstance(start_step, int) and isinstance(end_step, int) and end_step < start_step:
            errors.append(f"{name}.end_step must be >= start_step")
        if require_relative_match:
            if window.get("relative_to_matched_alternatives") is not True:
                errors.append(f"{name}.available entries must be relative_to_matched_alternatives=true")
            if not matched_ids:
                errors.append(f"{name}.available entries must declare matched_alternative_ids")
        if window.get("placeholder_reason") not in (None, ""):
            errors.append(f"{name}.placeholder_reason must be null/empty when status=available")
    else:
        if window.get("placeholder_reason") is None or not str(window.get("placeholder_reason")).strip():
            errors.append(f"{name}.placeholder_reason must be a non-empty string when status=placeholder")
        if start_step is not None or end_step is not None:
            errors.append(f"{name}.placeholder entries must use null start_step/end_step")
    return window


def validate_p26_event_lifecycle_summary(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_top = {
        "schema_id",
        "schema_version",
        "paper_id",
        "event_lifecycle_version",
        "generated_at_utc",
        "lane_id",
        "runtime_diagnostics_package_ref",
        "runtime_diagnostics_package_schema_id",
        "runtime_diagnostics_package_schema_version",
        "certificate_ref",
        "certificate_schema_id",
        "certificate_schema_version",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "translation_mode",
        "lowering_lane",
        "semantic_authority",
        "diagnostic_pack_version",
        "event_status",
        "claim_readiness_blockers",
        "pre_event_ambiguity",
        "transition_window",
        "post_event_persistence",
        "retained_negative",
        "concentration_cautions",
        "structured_snapshot_sidecars",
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
    if payload.get("event_lifecycle_version") != EVENT_LIFECYCLE_VERSION:
        errors.append(f"event_lifecycle_version must be {EVENT_LIFECYCLE_VERSION}")
    for key in (
        "generated_at_utc",
        "lane_id",
        "runtime_diagnostics_package_ref",
        "certificate_ref",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "diagnostic_pack_version",
    ):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            errors.append(f"{key} must be a non-empty string")
    if payload.get("runtime_diagnostics_package_schema_id") != RUNTIME_DIAGNOSTICS_SCHEMA_ID:
        errors.append(f"runtime_diagnostics_package_schema_id must be {RUNTIME_DIAGNOSTICS_SCHEMA_ID}")
    if payload.get("runtime_diagnostics_package_schema_version") != RUNTIME_DIAGNOSTICS_SCHEMA_VERSION:
        errors.append(
            f"runtime_diagnostics_package_schema_version must be {RUNTIME_DIAGNOSTICS_SCHEMA_VERSION}"
        )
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
    if payload.get("event_status") not in EVENT_STATUSES:
        errors.append("event_status has invalid value")

    claim_readiness_blockers = _require_array_of_strings(
        "claim_readiness_blockers",
        payload.get("claim_readiness_blockers"),
        errors,
    )
    pre_event = _validate_window(
        "pre_event_ambiguity",
        payload.get("pre_event_ambiguity"),
        require_relative_match=True,
        errors=errors,
    )
    transition = _validate_window(
        "transition_window",
        payload.get("transition_window"),
        require_relative_match=False,
        errors=errors,
    )
    post_event = _validate_window(
        "post_event_persistence",
        payload.get("post_event_persistence"),
        require_relative_match=False,
        errors=errors,
    )
    if post_event is not None:
        persistence_observed = post_event.get("persistence_observed")
        if persistence_observed is not None and not isinstance(persistence_observed, bool):
            errors.append("post_event_persistence.persistence_observed must be boolean or null")

    retained = _require_mapping("retained_negative", payload.get("retained_negative"), errors)
    if retained is not None:
        required = retained.get("required")
        if not isinstance(required, bool):
            errors.append("retained_negative.required must be boolean")
        if retained.get("status") not in RETAINED_NEGATIVE_STATUSES:
            errors.append("retained_negative.status has invalid value")
        refs = _require_array_of_strings("retained_negative.artifact_refs", retained.get("artifact_refs"), errors)
        for idx, ref in enumerate(refs):
            _validate_artifact_ref(f"retained_negative.artifact_refs[{idx}]", ref, errors)
        if not isinstance(retained.get("blocked_inference"), str) or not retained["blocked_inference"].strip():
            errors.append("retained_negative.blocked_inference must be a non-empty string")
        if required is True:
            if retained.get("status") == "not_required":
                errors.append("retained_negative.required=true is incompatible with status=not_required")
            if retained.get("status") == "attached" and not refs:
                errors.append("retained_negative.status=attached requires artifact_refs")
            if retained.get("status") == "missing" and refs:
                errors.append("retained_negative.status=missing should not carry artifact_refs")
        elif required is False:
            if retained.get("status") != "not_required":
                errors.append("retained_negative.required=false requires status=not_required")
            if refs:
                errors.append("retained_negative.required=false requires empty artifact_refs")

    cautions = payload.get("concentration_cautions")
    if not isinstance(cautions, list):
        errors.append("concentration_cautions must be an array")
    else:
        for idx, entry in enumerate(cautions):
            caution = _require_mapping(f"concentration_cautions[{idx}]", entry, errors)
            if caution is None:
                continue
            _validate_artifact_ref(f"concentration_cautions[{idx}].artifact_ref", caution.get("artifact_ref"), errors)
            caution_type = caution.get("caution_type")
            if caution_type not in CAUTION_TYPES:
                errors.append(f"concentration_cautions[{idx}].caution_type has invalid value")
            if not isinstance(caution.get("note"), str) or not caution["note"].strip():
                errors.append(f"concentration_cautions[{idx}].note must be a non-empty string")

    sidecars = payload.get("structured_snapshot_sidecars")
    if not isinstance(sidecars, list):
        errors.append("structured_snapshot_sidecars must be an array")
    else:
        for idx, entry in enumerate(sidecars):
            sidecar = _require_mapping(f"structured_snapshot_sidecars[{idx}]", entry, errors)
            if sidecar is None:
                continue
            _validate_artifact_ref(f"structured_snapshot_sidecars[{idx}].artifact_ref", sidecar.get("artifact_ref"), errors)
            if not isinstance(sidecar.get("purpose"), str) or not sidecar["purpose"].strip():
                errors.append(f"structured_snapshot_sidecars[{idx}].purpose must be a non-empty string")
            if not isinstance(sidecar.get("required_for_honest_reconstruction"), bool):
                errors.append(
                    f"structured_snapshot_sidecars[{idx}].required_for_honest_reconstruction must be boolean"
                )

    descriptor_links = payload.get("descriptor_artifact_links", [])
    if not isinstance(descriptor_links, list):
        errors.append("descriptor_artifact_links must be an array when present")
    else:
        for idx, entry in enumerate(descriptor_links):
            link = _require_mapping(f"descriptor_artifact_links[{idx}]", entry, errors)
            if link is None:
                continue
            for key in (
                "descriptor_bundle_ref",
                "compiled_descriptor_report_ref",
                "runtime_descriptor_diagnostic_ref",
            ):
                _validate_artifact_ref(f"descriptor_artifact_links[{idx}].{key}", link.get(key), errors)
            ids = _require_array_of_strings(
                f"descriptor_artifact_links[{idx}].linked_descriptor_ids",
                link.get("linked_descriptor_ids"),
                errors,
            )
            window_refs = _require_array_of_strings(
                f"descriptor_artifact_links[{idx}].linked_event_window_refs",
                link.get("linked_event_window_refs"),
                errors,
            )
            for ref_idx, ref in enumerate(window_refs):
                _validate_artifact_ref(
                    f"descriptor_artifact_links[{idx}].linked_event_window_refs[{ref_idx}]",
                    ref,
                    errors,
                )
            if link.get("evidence_role") != "source_precondition_link":
                errors.append(f"descriptor_artifact_links[{idx}].evidence_role must be source_precondition_link")
            if not isinstance(link.get("interpretation_boundary"), str) or not link["interpretation_boundary"].strip():
                errors.append(f"descriptor_artifact_links[{idx}].interpretation_boundary must be a non-empty string")
            if not ids:
                errors.append(f"descriptor_artifact_links[{idx}].linked_descriptor_ids must not be empty")

    event_status = payload.get("event_status")
    if event_status == "placeholder_only":
        for name, block in (("transition_window", transition), ("post_event_persistence", post_event)):
            if isinstance(block, dict) and block.get("status") != "placeholder":
                errors.append(f"event_status=placeholder_only requires {name}.status=placeholder")
    elif event_status == "windowed_measurement":
        for name, block in (
            ("pre_event_ambiguity", pre_event),
            ("transition_window", transition),
            ("post_event_persistence", post_event),
        ):
            if isinstance(block, dict) and block.get("status") != "available":
                errors.append(f"event_status=windowed_measurement requires {name}.status=available")
    elif event_status == "counterexample_attached":
        for name, block in (
            ("pre_event_ambiguity", pre_event),
            ("transition_window", transition),
            ("post_event_persistence", post_event),
        ):
            if isinstance(block, dict) and block.get("status") != "available":
                errors.append(f"event_status=counterexample_attached requires {name}.status=available")
        if isinstance(retained, dict) and retained.get("status") != "attached":
            errors.append("event_status=counterexample_attached requires retained_negative.status=attached")

    if isinstance(pre_event, dict) and pre_event.get("status") == "placeholder":
        if not any(PLACEHOLDER_BLOCKER_TOKENS["pre_event_ambiguity"] in item.lower() for item in claim_readiness_blockers):
            errors.append("claim_readiness_blockers must mention pre-event ambiguity when it remains placeholder")
    if isinstance(transition, dict) and transition.get("status") == "placeholder":
        if not any(PLACEHOLDER_BLOCKER_TOKENS["transition_window"] in item.lower() for item in claim_readiness_blockers):
            errors.append("claim_readiness_blockers must mention transition window when it remains placeholder")
    if isinstance(post_event, dict) and post_event.get("status") == "placeholder":
        if not any(PLACEHOLDER_BLOCKER_TOKENS["post_event_persistence"] in item.lower() for item in claim_readiness_blockers):
            errors.append("claim_readiness_blockers must mention post-event persistence when it remains placeholder")
    if isinstance(retained, dict) and retained.get("required") is True and retained.get("status") == "missing":
        if not any(PLACEHOLDER_BLOCKER_TOKENS["retained_negative"] in item.lower() for item in claim_readiness_blockers):
            errors.append("claim_readiness_blockers must mention retained negative when it remains missing")

    runtime_ref = payload.get("runtime_diagnostics_package_ref")
    if isinstance(runtime_ref, str) and runtime_ref.strip():
        runtime_candidate = _candidate_local_ref_path(runtime_ref)
        if runtime_candidate is not None and not runtime_candidate.exists():
            errors.append("runtime_diagnostics_package_ref does not resolve to a readable JSON artifact")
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
                if runtime_payload.get("diagnostic_pack_version") != payload.get("diagnostic_pack_version"):
                    errors.append("runtime_diagnostics_package_ref diagnostic_pack_version does not match event lifecycle diagnostic_pack_version")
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

    certificate_ref = payload.get("certificate_ref")
    if isinstance(certificate_ref, str) and certificate_ref.strip():
        certificate_candidate = _candidate_local_ref_path(certificate_ref)
        if certificate_candidate is not None and not certificate_candidate.exists():
            errors.append("certificate_ref does not resolve to a readable JSON artifact")
        certificate_path = _resolve_local_json_ref(certificate_ref)
        if certificate_path is not None:
            try:
                certificate_payload = json.loads(certificate_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append("certificate_ref could not be parsed as JSON: " + str(exc))
            else:
                if certificate_payload.get("schema_id") != payload.get("certificate_schema_id"):
                    errors.append("certificate_ref schema_id does not match certificate_schema_id")
                if certificate_payload.get("schema_version") != payload.get("certificate_schema_version"):
                    errors.append("certificate_ref schema_version does not match certificate_schema_version")
                provenance = certificate_payload.get("provenance")
                if isinstance(provenance, dict):
                    for src_key, dst_key in (
                        ("matched_comparator_bundle_id", "matched_comparator_bundle_id"),
                        ("translation_mode", "translation_mode"),
                        ("lowering_lane", "lowering_lane"),
                        ("semantic_authority", "semantic_authority"),
                        ("diagnostic_pack_version", "diagnostic_pack_version"),
                    ):
                        if provenance.get(src_key) != payload.get(dst_key):
                            errors.append(f"certificate_ref provenance.{src_key} does not match {dst_key}")
                source_surface = ((certificate_payload.get("surfaces") or {}).get("source_adequacy") or {})
                if source_surface.get("source_adequacy_contract_bundle_id") != payload.get("source_bundle_id"):
                    errors.append("certificate_ref source_adequacy contract bundle does not match source_bundle_id")

    return errors
