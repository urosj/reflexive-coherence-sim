from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p26_event_artifact_package_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_event_artifact_package,
)


VENV_PYTHON = ROOT / "venv" / "bin" / "python"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_event_artifact_package_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_event_artifact_package_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_p26_event_artifact_package_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_event_artifact_package(fixture) == []


def test_p26_event_artifact_package_requires_evidence_index_coverage() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["evidence_index"] = fixture["evidence_index"][:-1]
    errors = validate_p26_event_artifact_package(fixture)
    assert any("evidence_index must cover" in err for err in errors)


def test_p26_event_artifact_package_rejects_ready_review_with_placeholder_lifecycle() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["artifact_review_status"] = "ready_for_claim_audit"
    fixture["artifact_review_completed"] = True
    fixture["claim_readiness_blockers"] = []
    errors = validate_p26_event_artifact_package(fixture)
    assert any("placeholder_only" in err for err in errors)


def test_p26_event_artifact_package_rejects_ready_review_with_lifecycle_blockers(tmp_path: Path) -> None:
    fixture = _load_json(FIXTURE_PATH)
    lifecycle = _load_json(ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_minimum_v1.json")
    lifecycle["event_status"] = "windowed_measurement"
    lifecycle["claim_readiness_blockers"] = [
        "runtime windows are high-flux relaxation evidence, not semantic transfer evidence"
    ]
    lifecycle["transition_window"] = {
        "status": "available",
        "artifact_ref": "experiments/configs/p26_event_window_bundle_minimum_v1.json#/transition_window",
        "interpretation_boundary": "Transition window is supported by an explicit event-window artifact.",
        "start_step": 480,
        "end_step": 520,
        "placeholder_reason": None,
        "relative_to_matched_alternatives": False,
        "matched_alternative_ids": [],
        "ambiguity_basis": "matched_alternative_boundary_probe",
    }
    lifecycle["post_event_persistence"] = {
        "status": "available",
        "artifact_ref": "experiments/configs/p26_event_window_bundle_minimum_v1.json#/post_event_persistence",
        "interpretation_boundary": "Post-event persistence is backed by the explicit persistence window artifact.",
        "start_step": 521,
        "end_step": 620,
        "placeholder_reason": None,
        "relative_to_matched_alternatives": False,
        "matched_alternative_ids": [],
        "ambiguity_basis": "matched_alternative_boundary_probe",
        "persistence_observed": True,
    }
    lifecycle["retained_negative"] = {
        "required": False,
        "status": "not_required",
        "artifact_refs": [],
        "blocked_inference": "Retained negative is not required for this test fixture."
    }
    lifecycle_path = tmp_path / "p26_event_lifecycle_with_blockers.json"
    _write_json(lifecycle_path, lifecycle)
    old_ref = fixture["event_lifecycle_summary_ref"]
    new_ref = str(lifecycle_path)
    fixture["event_lifecycle_summary_ref"] = new_ref
    fixture["declared_artifacts"] = [
        new_ref if item == old_ref else item for item in fixture["declared_artifacts"]
    ]
    fixture["artifact_hashes"][new_ref] = fixture["artifact_hashes"].pop(old_ref)
    fixture["artifact_proof_roles"][new_ref] = fixture["artifact_proof_roles"].pop(old_ref)
    fixture["artifact_classes"]["event_lifecycle"] = [
        new_ref if item == old_ref else item for item in fixture["artifact_classes"]["event_lifecycle"]
    ]
    for item in fixture["evidence_index"]:
        if item["artifact_path"] == old_ref:
            item["artifact_path"] = new_ref
    assert validate_p26_event_artifact_package(fixture) == []
    fixture["artifact_review_status"] = "ready_for_claim_audit"
    fixture["artifact_review_completed"] = True
    fixture["claim_readiness_blockers"] = []
    errors = validate_p26_event_artifact_package(fixture)
    assert any("event lifecycle claim_readiness_blockers" in err for err in errors)


def test_p26_event_artifact_package_requires_runtime_code_basename_match() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["runtime_code"]["sim_script_name"] = "simulation-v21-cuda.py"
    errors = validate_p26_event_artifact_package(fixture)
    assert any("basename" in err for err in errors)


def test_p26_event_artifact_package_rejects_short_sha256_hash() -> None:
    fixture = _load_json(FIXTURE_PATH)
    artifact_path = fixture["declared_artifacts"][0]
    fixture["artifact_hashes"][artifact_path] = "sha256:1234"
    fixture["evidence_index"][0]["artifact_hash_sha256"] = "sha256:1234"
    errors = validate_p26_event_artifact_package(fixture)
    assert any("sha256:<hex>" in err or "artifact_hash_sha256" in err for err in errors)


def test_p26_event_artifact_package_builder_outputs_exploratory_only_without_time_resolved_artifacts(
    tmp_path: Path,
) -> None:
    out_path = tmp_path / "p26_event_artifact_package_exploratory.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_event_artifact_package.py"),
        "--runtime-diagnostics-package",
        str(ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_minimum_v1.json"),
        "--event-lifecycle-summary",
        str(ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_minimum_v1.json"),
        "--certificate",
        str(ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_minimum_v1.json"),
        "--out",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    payload = _load_json(out_path)
    assert validate_p26_event_artifact_package(payload) == []
    assert payload["artifact_review_status"] == "exploratory_only"


def test_p26_event_artifact_package_builder_outputs_valid_manifest(tmp_path: Path) -> None:
    out_path = tmp_path / "p26_event_artifact_package.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_event_artifact_package.py"),
        "--runtime-diagnostics-package",
        str(ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_minimum_v1.json"),
        "--event-lifecycle-summary",
        str(ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_minimum_v1.json"),
        "--certificate",
        str(ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_minimum_v1.json"),
        "--compiled-field-report",
        str(ROOT / "experiments" / "configs" / "p26_compiled_field_adequacy_report_minimum_v1.json"),
        "--aligned-diagnostic-summary",
        str(ROOT / "experiments" / "configs" / "p26_k_terms_summary_minimum_v1.json"),
        "--time-resolved-artifact",
        str(ROOT / "experiments" / "configs" / "p26_time_resolved_field_dump_manifest_minimum_v1.json"),
        "--event-artifact",
        str(ROOT / "experiments" / "configs" / "p26_event_window_bundle_minimum_v1.json"),
        "--snapshot-sidecar",
        str(ROOT / "experiments" / "configs" / "p26_structured_snapshot_sidecar_minimum_v1.json"),
        "--concentration-caution-artifact",
        str(ROOT / "experiments" / "configs" / "p26_time_resolved_field_dump_manifest_minimum_v1.json"),
        "--out",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    payload = _load_json(out_path)
    assert validate_p26_event_artifact_package(payload) == []
    assert payload["artifact_review_status"] == "review_required"


def test_p26_event_artifact_package_builder_outputs_ready_for_claim_audit(tmp_path: Path) -> None:
    lifecycle = _load_json(ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_minimum_v1.json")
    lifecycle["event_status"] = "counterexample_attached"
    lifecycle["claim_readiness_blockers"] = []
    lifecycle["transition_window"] = {
        "status": "available",
        "artifact_ref": "experiments/configs/p26_event_window_bundle_minimum_v1.json#/transition_window",
        "interpretation_boundary": "Transition window is supported by an explicit event-window artifact.",
        "start_step": 480,
        "end_step": 520,
        "placeholder_reason": None,
        "relative_to_matched_alternatives": False,
        "matched_alternative_ids": [],
        "ambiguity_basis": "matched_alternative_boundary_probe",
    }
    lifecycle["post_event_persistence"] = {
        "status": "available",
        "artifact_ref": "experiments/configs/p26_event_window_bundle_minimum_v1.json#/post_event_persistence",
        "interpretation_boundary": "Post-event persistence is backed by the explicit persistence window artifact.",
        "start_step": 521,
        "end_step": 620,
        "placeholder_reason": None,
        "relative_to_matched_alternatives": False,
        "matched_alternative_ids": [],
        "ambiguity_basis": "matched_alternative_boundary_probe",
        "persistence_observed": True,
    }
    lifecycle["retained_negative"] = {
        "required": True,
        "status": "attached",
        "artifact_refs": [
            "experiments/configs/p26_structured_snapshot_sidecar_minimum_v1.json"
        ],
        "blocked_inference": "Retained negative evidence is attached and no longer blocks claim-audit review."
    }
    lifecycle_path = tmp_path / "p26_event_lifecycle_ready.json"
    _write_json(lifecycle_path, lifecycle)

    out_path = tmp_path / "p26_event_artifact_package_ready.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_event_artifact_package.py"),
        "--runtime-diagnostics-package",
        str(ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_minimum_v1.json"),
        "--event-lifecycle-summary",
        str(lifecycle_path),
        "--certificate",
        str(ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_minimum_v1.json"),
        "--compiled-field-report",
        str(ROOT / "experiments" / "configs" / "p26_compiled_field_adequacy_report_minimum_v1.json"),
        "--aligned-diagnostic-summary",
        str(ROOT / "experiments" / "configs" / "p26_k_terms_summary_minimum_v1.json"),
        "--time-resolved-artifact",
        str(ROOT / "experiments" / "configs" / "p26_time_resolved_field_dump_manifest_minimum_v1.json"),
        "--event-artifact",
        str(ROOT / "experiments" / "configs" / "p26_event_window_bundle_minimum_v1.json"),
        "--retained-negative-artifact",
        str(ROOT / "experiments" / "configs" / "p26_structured_snapshot_sidecar_minimum_v1.json"),
        "--snapshot-sidecar",
        str(ROOT / "experiments" / "configs" / "p26_structured_snapshot_sidecar_minimum_v1.json"),
        "--concentration-caution-artifact",
        str(ROOT / "experiments" / "configs" / "p26_time_resolved_field_dump_manifest_minimum_v1.json"),
        "--artifact-review-completed",
        "--out",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    payload = _load_json(out_path)
    assert validate_p26_event_artifact_package(payload) == []
    assert payload["artifact_review_status"] == "ready_for_claim_audit"
    assert payload["claim_readiness_blockers"] == []


def test_p26_event_artifact_package_builder_keeps_review_required_for_downgraded_certificate(
    tmp_path: Path,
) -> None:
    out_path = tmp_path / "p26_event_artifact_package_positive_review_required.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_event_artifact_package.py"),
        "--runtime-diagnostics-package",
        str(ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_canonical_positive_v1.json"),
        "--event-lifecycle-summary",
        str(ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_canonical_positive_v1.json"),
        "--certificate",
        str(ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_canonical_positive_v1.json"),
        "--compiled-field-report",
        str(ROOT / "experiments" / "configs" / "p26_compiled_field_adequacy_report_canonical_positive_v1.json"),
        "--aligned-diagnostic-summary",
        str(ROOT / "experiments" / "configs" / "p26_k_terms_summary_canonical_positive_v1.json"),
        "--aligned-diagnostic-summary",
        str(ROOT / "experiments" / "configs" / "p26_canonical_positive_runtime_telemetry_evidence_v1.json"),
        "--time-resolved-artifact",
        str(ROOT / "experiments" / "configs" / "p26_canonical_positive_time_resolved_field_dump_manifest_v1.json"),
        "--event-artifact",
        str(ROOT / "experiments" / "configs" / "p26_canonical_positive_event_window_bundle_v1.json"),
        "--retained-negative-artifact",
        str(ROOT / "experiments" / "configs" / "p26_canonical_spindle_retained_negative_comparison_v1.json"),
        "--snapshot-sidecar",
        str(ROOT / "experiments" / "configs" / "p26_canonical_positive_structured_snapshot_sidecar_v1.json"),
        "--concentration-caution-artifact",
        str(ROOT / "experiments" / "configs" / "p26_canonical_positive_time_resolved_field_dump_manifest_v1.json"),
        "--artifact-review-completed",
        "--out",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    payload = _load_json(out_path)
    assert validate_p26_event_artifact_package(payload) == []
    assert payload["artifact_review_status"] == "review_required"
    assert "adequacy certificate status is not pass" in payload["claim_readiness_blockers"]
    assert any("high-flux relaxation evidence" in item for item in payload["claim_readiness_blockers"])


def test_p26_event_artifact_package_builder_fails_closed_on_missing_runtime_provenance(
    tmp_path: Path,
) -> None:
    runtime = _load_json(ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_minimum_v1.json")
    runtime.pop("provenance")
    runtime_path = tmp_path / "runtime_no_provenance.json"
    _write_json(runtime_path, runtime)
    out_path = tmp_path / "unused.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_event_artifact_package.py"),
        "--runtime-diagnostics-package",
        str(runtime_path),
        "--event-lifecycle-summary",
        str(ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_minimum_v1.json"),
        "--certificate",
        str(ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_minimum_v1.json"),
        "--out",
        str(out_path),
    ]
    result = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert result.returncode != 0
    assert "Invalid runtime diagnostics package" in result.stdout
