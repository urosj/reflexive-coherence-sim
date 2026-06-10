#!/usr/bin/env python3
"""Reusable P30 context sidecar writer/validator.

This helper is intentionally outside simulation-v22/v23. It validates and
normalizes context sidecars used by P30 Step 51 contextual support-pool audits.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


AUTHORITY_VALUES = {
    "declared_in_artifact",
    "reconstructed_from_summary",
    "reconstructed_from_policy",
    "reconstructed_from_filename_only_non_admissible",
    "missing_future_capture_required",
}
REQUIRED_SECTIONS_V1 = {
    "row_identity",
    "regime_context",
    "surface_context",
    "anchor_context",
    "null_context",
    "reconstruction_authority",
    "missing_fields",
}
REQUIRED_SECTIONS_V1_1 = {
    "row_identity",
    "regime_context",
    "surface_context",
    "primary_anchor",
    "comparator_anchor_set",
    "reconstruction_authority",
    "missing_fields",
}
FIELD_PAYLOAD_SECTIONS = {
    "row_identity",
    "regime_context",
    "surface_context",
    "anchor_context",
    "null_context",
    "primary_anchor",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def field_authorities(sidecar: dict[str, Any]) -> dict[str, str]:
    authorities: dict[str, str] = {}
    for section_name in FIELD_PAYLOAD_SECTIONS:
        section = sidecar.get(section_name) or {}
        if not isinstance(section, dict):
            continue
        for field_name, payload in section.items():
            if isinstance(payload, dict):
                authorities[f"{section_name}.{field_name}"] = str(payload.get("authority"))
    return authorities


def _payload(value: Any, authority: str, note: str = "") -> dict[str, Any]:
    return {"value": value, "authority": authority, "note": note}


def _old_local_null_payload(sidecar: dict[str, Any]) -> Any:
    null_context = sidecar.get("null_context") or {}
    local_null = null_context.get("local_null_mask_refs") or {}
    if isinstance(local_null, dict):
        return local_null.get("value")
    return None


def _old_local_null_authority(sidecar: dict[str, Any]) -> str:
    null_context = sidecar.get("null_context") or {}
    local_null = null_context.get("local_null_mask_refs") or {}
    if isinstance(local_null, dict):
        return str(local_null.get("authority"))
    return "missing_future_capture_required"


def _old_authored_target_payload(sidecar: dict[str, Any]) -> tuple[Any, Any, str]:
    anchor_context = sidecar.get("anchor_context") or {}
    mask_payload = anchor_context.get("authored_target_mask_ref") or {}
    center_payload = anchor_context.get("authored_target_center_xy") or {}
    mask = mask_payload.get("value") if isinstance(mask_payload, dict) else None
    center = center_payload.get("value") if isinstance(center_payload, dict) else None
    authority = (
        str(mask_payload.get("authority"))
        if isinstance(mask_payload, dict) and mask is not None
        else str(center_payload.get("authority"))
        if isinstance(center_payload, dict) and center is not None
        else "missing_future_capture_required"
    )
    return mask, center, authority


def _derive_primary_anchor(sidecar: dict[str, Any]) -> dict[str, Any]:
    if isinstance(sidecar.get("primary_anchor"), dict):
        return sidecar["primary_anchor"]
    local_null_refs = _old_local_null_payload(sidecar)
    local_null_authority = _old_local_null_authority(sidecar)
    if local_null_refs and local_null_authority != "missing_future_capture_required":
        return {
            "role": _payload("local_null_body", local_null_authority),
            "mask_ref_or_center": _payload(local_null_refs, local_null_authority),
            "reconstruction_authority": _payload(local_null_authority, local_null_authority),
        }
    target_mask, target_center, target_authority = _old_authored_target_payload(sidecar)
    if target_mask or target_center:
        return {
            "role": _payload("authored_target", target_authority),
            "mask_ref_or_center": _payload(target_mask or target_center, target_authority),
            "reconstruction_authority": _payload(target_authority, target_authority),
        }
    return {
        "role": _payload(None, "missing_future_capture_required"),
        "mask_ref_or_center": _payload(None, "missing_future_capture_required"),
        "reconstruction_authority": _payload("missing_future_capture_required", "missing_future_capture_required"),
    }


def _derive_comparator_anchor_set(sidecar: dict[str, Any], primary_anchor: dict[str, Any]) -> list[dict[str, Any]]:
    if isinstance(sidecar.get("comparator_anchor_set"), list):
        return sidecar["comparator_anchor_set"]
    null_context = sidecar.get("null_context") or {}
    comparators: list[dict[str, Any]] = []
    primary_role = None
    if isinstance(primary_anchor.get("role"), dict):
        primary_role = primary_anchor["role"].get("value")
    for role, field_name in (
        ("active_null_comparator", "active_null_mask_refs"),
        ("local_null_comparator", "local_null_mask_refs"),
    ):
        if primary_role == "local_null_body" and role == "local_null_comparator":
            continue
        if primary_role == "active_null_body" and role == "active_null_comparator":
            continue
        payload = null_context.get(field_name) or {}
        if not isinstance(payload, dict):
            continue
        if payload.get("value") is None or payload.get("authority") == "missing_future_capture_required":
            continue
        comparators.append(
            {
                "role": role,
                "mask_ref_or_center": payload.get("value"),
                "reconstruction_authority": payload.get("authority"),
            }
        )
    return comparators


def normalize_sidecar(sidecar: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(sidecar)
    normalized["sidecar_schema_version"] = "1.1.0"
    normalized["primary_anchor"] = _derive_primary_anchor(normalized)
    normalized["comparator_anchor_set"] = _derive_comparator_anchor_set(normalized, normalized["primary_anchor"])
    authorities = field_authorities(normalized)
    missing_fields = sorted(field for field, authority in authorities.items() if authority == "missing_future_capture_required")
    normalized["reconstruction_authority"] = authorities
    normalized["missing_fields"] = missing_fields
    primary_anchor = normalized["primary_anchor"]
    primary_role = primary_anchor.get("role", {}).get("value") if isinstance(primary_anchor.get("role"), dict) else None
    primary_ref = (
        primary_anchor.get("mask_ref_or_center", {}).get("value")
        if isinstance(primary_anchor.get("mask_ref_or_center"), dict)
        else None
    )
    normalized["contextual_extractor_admissible"] = bool(primary_role and primary_ref)
    normalized["quality_comparator_admissible"] = bool(normalized["comparator_anchor_set"])
    normalized["sidecar_class"] = (
        "context_sidecar_complete_for_contextual_extraction"
        if normalized["contextual_extractor_admissible"]
        else "context_sidecar_partial_future_capture_required"
    )
    return normalized


def validate_sidecar(sidecar: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    has_v1 = REQUIRED_SECTIONS_V1.issubset(set(sidecar))
    has_v1_1 = REQUIRED_SECTIONS_V1_1.issubset(set(sidecar))
    if not has_v1 and not has_v1_1:
        errors.append(
            f"missing_sections_v1={sorted(REQUIRED_SECTIONS_V1 - set(sidecar))}; "
            f"missing_sections_v1_1={sorted(REQUIRED_SECTIONS_V1_1 - set(sidecar))}"
        )
    authorities = field_authorities(sidecar)
    unknown = sorted({authority for authority in authorities.values() if authority not in AUTHORITY_VALUES})
    if unknown:
        errors.append(f"unknown_authorities={unknown}")
    if "contextual_extractor_admissible" not in sidecar:
        errors.append("missing_contextual_extractor_admissible")
    if "sidecar_class" not in sidecar:
        errors.append("missing_sidecar_class")
    return {
        "valid": not errors,
        "errors": errors,
        "authority_counts": dict(Counter(authorities.values())),
        "missing_field_count": len(sidecar.get("missing_fields") or []),
        "contextual_extractor_admissible": bool(sidecar.get("contextual_extractor_admissible")),
        "quality_comparator_admissible": bool(sidecar.get("quality_comparator_admissible")),
    }


def validate_sidecars(sidecars: list[dict[str, Any]]) -> dict[str, Any]:
    normalized = [normalize_sidecar(sidecar) for sidecar in sidecars]
    validations = [validate_sidecar(sidecar) for sidecar in normalized]
    authority_counts: Counter[str] = Counter()
    for validation in validations:
        authority_counts.update(validation["authority_counts"])
    return {
        "sidecar_count": len(normalized),
        "valid_sidecar_count": sum(1 for validation in validations if validation["valid"]),
        "contextual_extractor_admissible_count": sum(
            1 for validation in validations if validation["contextual_extractor_admissible"]
        ),
        "quality_comparator_admissible_count": sum(
            1 for validation in validations if validation["quality_comparator_admissible"]
        ),
        "authority_counts": dict(authority_counts),
        "missing_field_count": sum(validation["missing_field_count"] for validation in validations),
        "validations": validations,
        "normalized_sidecars": normalized,
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate and normalize P30 context sidecars.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--input-sidecars", type=Path, required=True)
    parser.add_argument("--out-root", type=Path, required=True)
    parser.add_argument("--artifact-stem", default="p30_context_sidecar_writer")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    sidecars = load_jsonl(args.input_sidecars)
    result = validate_sidecars(sidecars)
    out_root = args.out_root
    out_root.mkdir(parents=True, exist_ok=True)
    normalized_path = out_root / f"{args.artifact_stem}_normalized_sidecars.jsonl"
    summary_path = out_root / f"{args.artifact_stem}_validation_summary.json"
    write_jsonl(normalized_path, result["normalized_sidecars"])
    summary = {
        "schema_name": "P30ContextSidecarWriterValidationSummary",
        "schema_version": "1.0.0",
        "input_sidecars": str(args.input_sidecars),
        "normalized_sidecars": str(normalized_path),
        "sidecar_count": result["sidecar_count"],
        "valid_sidecar_count": result["valid_sidecar_count"],
        "contextual_extractor_admissible_count": result["contextual_extractor_admissible_count"],
        "quality_comparator_admissible_count": result["quality_comparator_admissible_count"],
        "authority_counts": result["authority_counts"],
        "missing_field_count": result["missing_field_count"],
        "validations": result["validations"],
    }
    write_json(summary_path, summary)
    print(
        json.dumps(
            {
                "sidecar_count": summary["sidecar_count"],
                "valid_sidecar_count": summary["valid_sidecar_count"],
                "contextual_extractor_admissible_count": summary["contextual_extractor_admissible_count"],
                "quality_comparator_admissible_count": summary["quality_comparator_admissible_count"],
                "summary": str(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if summary["valid_sidecar_count"] == summary["sidecar_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
