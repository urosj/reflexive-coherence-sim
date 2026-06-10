from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section3b_guardrailB as s3b  # noqa: E402


def _assignments_fixture() -> dict:
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "alpha",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0"},
                    {"cluster_index": 1, "gic_id": "gic_1"},
                ],
            }
        ],
    }


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def test_build_terminology_compliance_defaults(tmp_path: Path) -> None:
    assignments = _assignments_fixture()
    assignments_path = tmp_path / "assignments.json"
    _write_json(assignments_path, assignments)

    payload = s3b.build_terminology_compliance_artifact(
        assignments_payload=assignments,
        assignments_path=assignments_path,
    )

    assert payload["schema_id"] == "v20_guardrailB_terminology_compliance_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["record_count"] == 2
    assert payload["n_evaluated"] == 0
    assert payload["missing_assets"] == ["no_label_records_supplied"]
    assert payload["section11_checks"]["default_basin_type_hard_check_pass"] is True
    assert payload["section11_checks"]["per_gic_default_coverage_hard_check_pass"] is True
    assert payload["spatial_evidence_policy_id"] == "v20_spatial_evidence_taxonomy_v1"
    assert payload["spatial_evidence_payload_schema_id"] == "v20_spatial_evidence_payload_v1"
    for row in payload["per_gic_defaults"]:
        assert row["basin_type"] == "geometric_identity_cluster"
        assert row["spatial_basin_evidence"] == "none"
        assert row["spatial_label_allowed"] is False


def test_spatial_label_without_evidence_hard_fails(tmp_path: Path) -> None:
    assignments = _assignments_fixture()
    assignments_path = tmp_path / "assignments.json"
    _write_json(assignments_path, assignments)

    label_payload = {
        "records": [
            {
                "landscape_id": "alpha",
                "gic_id": "gic_0",
                "label_text": "Spatial basin candidate",
                "basin_type": "geometric_identity_cluster",
                "spatial_basin_evidence": "none",
            }
        ]
    }
    label_path = tmp_path / "labels.json"
    _write_json(label_path, label_payload)
    try:
        _ = s3b.build_terminology_compliance_artifact(
            assignments_payload=assignments,
            assignments_path=assignments_path,
            label_records_payloads=[(label_path, label_payload)],
        )
    except ValueError as exc:
        assert "Spatial-basin wording requires explicit spatial evidence payload" in str(exc)
    else:
        raise AssertionError("Expected spatial label without evidence to fail hard.")


def test_spatial_label_with_evidence_passes(tmp_path: Path) -> None:
    assignments = _assignments_fixture()
    assignments_path = tmp_path / "assignments.json"
    _write_json(assignments_path, assignments)

    label_payload = {
        "records": [
            {
                "landscape_id": "alpha",
                "gic_id": "gic_0",
                "label_text": "Spatial basin candidate",
                "basin_type": "spatial_basin",
                "spatial_basin_evidence": "partial",
                "spatial_evidence_payload": {
                    "evidence_kind": "region_localization",
                    "artifact_ref": "outputs/v20-basin-cards-demo/evidence_alpha_gic0.json",
                    "method_id": "v20_spatial_probe_v1",
                },
            }
        ]
    }
    label_path = tmp_path / "labels.json"
    _write_json(label_path, label_payload)

    payload = s3b.build_terminology_compliance_artifact(
        assignments_payload=assignments,
        assignments_path=assignments_path,
        label_records_payloads=[(label_path, label_payload)],
    )
    assert payload["n_evaluated"] == 1
    assert payload["section11_checks"]["spatial_label_evidence_gate_hard_check_pass"] is True


def test_non_default_basin_type_without_spatial_evidence_fails_even_without_phrase(tmp_path: Path) -> None:
    assignments = _assignments_fixture()
    assignments_path = tmp_path / "assignments.json"
    _write_json(assignments_path, assignments)

    label_payload = {
        "records": [
            {
                "landscape_id": "alpha",
                "gic_id": "gic_0",
                "label_text": "Candidate basin tag",
                "basin_type": "spatial_basin",
                "spatial_basin_evidence": "none",
            }
        ]
    }
    label_path = tmp_path / "labels.json"
    _write_json(label_path, label_payload)

    try:
        _ = s3b.build_terminology_compliance_artifact(
            assignments_payload=assignments,
            assignments_path=assignments_path,
            label_records_payloads=[(label_path, label_payload)],
        )
    except ValueError as exc:
        assert "Non-default basin_type requires spatial_basin_evidence != none" in str(exc)
    else:
        raise AssertionError("Expected non-default basin_type without evidence to fail.")
