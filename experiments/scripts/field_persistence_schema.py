"""Schema contract for Paper-13B field persistence packets."""

from __future__ import annotations

from typing import Any, Dict, List, Mapping


SCHEMA_NAME = "FieldPersistenceSample"
SCHEMA_VERSION = "13B.1.1"


REQUIRED_TOP_LEVEL: Dict[str, str] = {
    "schema_name": "str",
    "schema_version": "str",
    "source_field": "str",
    "fp_mask_available": "bool",
    "fp_mask_is_synthetic": "bool",
    "fp_mask_evidence_source": "str",
    "support_mode": "str",
    "tail_fraction": "float",
    "fp_tail_samples": "int",
    "boundary_radius": "int",
    "n_frames": "int",
    "steps_first": "int",
    "steps_last": "int",
    "metrics_full": "dict",
    "metrics_tail": "dict",
    "classifier": "dict",
    "paths": "dict",
}


REQUIRED_METRICS = [
    "Rg_median",
    "Aq_median",
    "perimeter_median",
    "p2r_median",
    "Hn_median",
    "ring_median",
]


REQUIRED_CLASSIFIER_KEYS = [
    "mode",
    "corr_RM_Rg_tail",
    "delta_Rg_tail",
    "delta_RM_tail",
    "delta_p2r_tail",
    "delta_Hn_tail",
]


REQUIRED_PATH_KEYS = [
    "artifact_dir",
    "fields_npz",
    "telemetry_jsonl",
    "field_series_npz",
    "field_scores_json",
    "field_report_md",
]


REQUIRED_SERIES_KEYS = [
    "step",
    "Rg",
    "Aq",
    "perimeter",
    "p2r",
    "Hn",
    "ring",
    "cortexJ",
    "A_M",
    "R_M",
    "mask_churn",
]


def _is_type(value: Any, dtype: str) -> bool:
    if dtype == "str":
        return isinstance(value, str)
    if dtype == "bool":
        return isinstance(value, bool)
    if dtype == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if dtype == "float":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if dtype == "dict":
        return isinstance(value, dict)
    return False


def validate_field_scores_packet(packet: Mapping[str, Any]) -> List[str]:
    errors: List[str] = []

    for key, dtype in REQUIRED_TOP_LEVEL.items():
        if key not in packet:
            errors.append(f"missing required key: {key}")
            continue
        if not _is_type(packet[key], dtype):
            errors.append(f"type mismatch for {key}: expected {dtype}, got {type(packet[key]).__name__}")

    schema_name = packet.get("schema_name")
    schema_version = packet.get("schema_version")
    if schema_name != SCHEMA_NAME:
        errors.append(f"schema_name mismatch: expected {SCHEMA_NAME!r}, got {schema_name!r}")
    if schema_version != SCHEMA_VERSION:
        errors.append(f"schema_version mismatch: expected {SCHEMA_VERSION!r}, got {schema_version!r}")

    source_field = packet.get("source_field")
    if source_field not in {"C_direct", "J_proxy"}:
        errors.append(f"invalid source_field: {source_field!r}")

    support_mode = packet.get("support_mode")
    if support_mode not in {"topq", "tau"}:
        errors.append(f"invalid support_mode: {support_mode!r}")

    for block_name in ("metrics_full", "metrics_tail"):
        block = packet.get(block_name)
        if not isinstance(block, dict):
            continue
        for key in REQUIRED_METRICS:
            if key not in block:
                errors.append(f"missing {block_name}.{key}")

    classifier = packet.get("classifier")
    if isinstance(classifier, dict):
        for key in REQUIRED_CLASSIFIER_KEYS:
            if key not in classifier:
                errors.append(f"missing classifier.{key}")

    paths = packet.get("paths")
    if isinstance(paths, dict):
        for key in REQUIRED_PATH_KEYS:
            if key not in paths:
                errors.append(f"missing paths.{key}")

    return errors
    if dtype == "bool":
        return isinstance(value, bool)
