from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import compile_landscape  # noqa: E402
from p26_canonical_lane_bundle_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_canonical_lane_bundle,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_canonical_lane_bundle_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_canonical_lane_bundle_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_p26_canonical_lane_bundle_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_canonical_lane_bundle(fixture) == []


def test_p26_canonical_spindle_landscapes_validate_and_compile() -> None:
    for rel_path in (
        "configs/landscapes/p26-spindle-transfer-mediation.json",
        "configs/landscapes/p26-spindle-center-coupling-blocked.json",
    ):
        payload = _load_json(ROOT / rel_path)
        compiled = compile_landscape(payload, nx=96, ny=96, dx=0.1)
        assert compiled["C0"].shape == (96, 96)
        assert compiled["primitive_pixel_counts"]


def test_p26_canonical_bundle_requires_matched_semantic_annotations() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lanes"][1]["diagnostic_pack_version"] = "p26_diag_pack_v2"
    errors = validate_p26_canonical_lane_bundle(fixture)
    assert any("diagnostic_pack_version" in err for err in errors)


def test_p26_canonical_bundle_cross_validates_authorability_lane_ids() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["positive_lane_id"] = "wrong_positive_lane"
    errors = validate_p26_canonical_lane_bundle(fixture)
    assert any("authorability_check_ref positive_lane.lane_id" in err for err in errors)


def test_p26_canonical_bundle_requires_explicit_comparator_linkage() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lanes"][2]["comparator_lane_ids"] = ["p26_cell_1_control_lane"]
    errors = validate_p26_canonical_lane_bundle(fixture)
    assert any("comparator-link" in err or "comparator_lane_ids" in err for err in errors)


def test_p26_canonical_bundle_rejects_incomplete_status_when_all_lanes_are_ready() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["bundle_status"] = "artifact_incomplete"
    for lane in fixture["lanes"]:
        lane["lane_status"] = "representation_ready_for_claim_audit"
        lane["artifact_refs"] = {
            "representation_optin_ref": lane["artifact_refs"]["representation_optin_ref"],
            "adequacy_certificate_ref": "experiments/configs/p26_landscape_adequacy_certificate_canonical_control_v1.json",
            "compiled_field_adequacy_report_ref": "experiments/configs/p26_compiled_field_adequacy_report_canonical_control_v1.json",
            "runtime_geometry_diagnostics_package_ref": "experiments/configs/p26_runtime_geometry_diagnostics_package_canonical_control_v1.json",
            "event_lifecycle_summary_ref": "experiments/configs/p26_event_lifecycle_summary_canonical_control_v1.json",
            "event_artifact_package_ref": "experiments/configs/p26_event_artifact_package_canonical_control_v1.json",
        }
    errors = validate_p26_canonical_lane_bundle(fixture)
    assert any("bundle_status=artifact_incomplete" in err for err in errors)


def test_p26_canonical_bundle_surfaces_landscape_validation_failures(tmp_path: Path) -> None:
    fixture = _load_json(FIXTURE_PATH)
    invalid_landscape = {
        "schema_version": "2.0.0",
        "meta": {
            "name": "invalid spindle",
            "author": "unit-test",
            "date": "2026-04-22",
            "description": "invalid by construction",
            "domain": "2d"
        },
        "params": {
            "lambda_C": 1.0,
            "xi_C": 1.5,
            "zeta_C": 0.8,
            "kappa_C": 1.0,
            "dt": 0.001
        },
        "potential": {
            "type": "double_well",
            "params": {"a": 1.0, "b": 1.2},
            "compile_policy": {"profile_transform": "none"}
        },
        "compile": {
            "composition_mode": "blend",
            "value_range": {"mode": "clamp", "min": 0.0, "max": 1.0},
            "mass_normalization": {"mode": "none"}
        },
        "initial_flux": {
            "enabled": False,
            "direction": "none",
            "magnitude": 0.0,
            "channels": []
        },
        "primitives": [
            {
                "type": "valley",
                "name": "broken",
                "from": "missing_a",
                "to": "missing_b",
                "path_type": "straight",
                "width": 0.02,
                "coherence": 0.1
            }
        ]
    }
    invalid_path = tmp_path / "invalid_p26_landscape.json"
    _write_json(invalid_path, invalid_landscape)
    fixture["lanes"][1]["landscape_path"] = str(invalid_path)
    errors = validate_p26_canonical_lane_bundle(fixture)
    assert any("landscape_path" in err and "fails LandscapeSpec validation" in err for err in errors)


def test_p26_canonical_bundle_rejects_authorability_policy_mismatch(tmp_path: Path) -> None:
    fixture = _load_json(FIXTURE_PATH)
    authorability = _load_json(ROOT / "experiments" / "configs" / "p26_authorability_check_canonical_bundle_v1.json")
    authorability["scope"]["policy_readback_condition_id"] = "mismatched_policy_v2"
    authorability_path = tmp_path / "authorability_mismatch.json"
    _write_json(authorability_path, authorability)
    fixture["authorability_check_ref"] = str(authorability_path)
    errors = validate_p26_canonical_lane_bundle(fixture)
    assert any("authorability_check_ref scope.policy_readback_condition_id" in err for err in errors)
