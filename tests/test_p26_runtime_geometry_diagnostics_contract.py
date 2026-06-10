from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import compile_from_spec_path, save_compiled_artifact  # noqa: E402
from p26_runtime_geometry_diagnostics_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_runtime_geometry_diagnostics_package,
)


VENV_PYTHON = ROOT / "venv" / "bin" / "python"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_runtime_geometry_diagnostics_package_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_minimum_v1.json"
RICH_FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_runtime_geometry_diagnostics_package_canonical_positive_rich_descriptor_v1.json"
OPTIN_PATH = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _build_with_p26_optin(spec: str, out_dir: Path, *, nx: int = 128, ny: int = 128) -> Path:
    adequacy = _load_json(OPTIN_PATH)
    spec_path = ROOT / "configs" / "landscapes" / spec
    payload = compile_from_spec_path(spec_path, nx=nx, ny=ny, dx=0.1)
    save_compiled_artifact(
        out_dir=out_dir,
        spec_path=spec_path,
        spec_sha256=payload["spec_sha256"],
        nx=nx,
        ny=ny,
        dx=0.1,
        compiled=payload["compiled"],
        compile_seconds=payload["compile_seconds"],
        representation_adequacy=adequacy,
    )
    return out_dir / "p26_compiled_field_adequacy_report.json"


def _run_k_diag(init_field: Path, spec: str, out_dir: Path) -> Path:
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "analyze_landscape_k_terms.py"),
        "--init-field",
        str(init_field),
        "--spec",
        str(ROOT / "configs" / "landscapes" / spec),
        "--out",
        str(out_dir),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return out_dir / "k_terms_summary.json"


def _run_builder(
    *,
    compiled_report: Path,
    k_terms_summary: Path,
    package_path: Path,
    transition_window_summary: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_runtime_geometry_diagnostics_package.py"),
        "--lane-id",
        "p26_test_lane",
        "--compiled-field-report",
        str(compiled_report),
        "--k-terms-summary",
        str(k_terms_summary),
        "--out",
        str(package_path),
    ]
    if transition_window_summary is not None:
        cmd.extend(["--transition-window-summary", str(transition_window_summary)])
    return subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def test_p26_runtime_geometry_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert errors == []


def test_p26_runtime_geometry_rich_descriptor_fixture_validates_with_non_authority_blocker() -> None:
    fixture = _load_json(RICH_FIXTURE_PATH)
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert errors == []
    summary = fixture["diagnostics"]["rich_region_descriptor_proxies"]["summary"]
    assert summary["source_authority"] is False
    assert summary["region_proxy_count"] > 0
    assert any("non-authoritative source precondition" in blocker for blocker in fixture["claim_readiness_blockers"])


def test_p26_runtime_geometry_builder_outputs_valid_package_with_placeholder_transition(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    package_path = tmp_path / "runtime_geometry_package.json"
    compiled_report = _build_with_p26_optin("cell-3.json", build_dir, nx=96, ny=96)
    k_terms_summary = _run_k_diag(build_dir / "init_field.npz", "cell-3.json", diag_dir)

    _run_builder(compiled_report=compiled_report, k_terms_summary=k_terms_summary, package_path=package_path)

    package = _load_json(package_path)
    errors = validate_p26_runtime_geometry_diagnostics_package(package)
    assert errors == []
    assert package["diagnostics"]["transition_window_summary"]["diagnostic_type"] == "open_target_placeholder"
    assert any("transition-window" in blocker for blocker in package["claim_readiness_blockers"])


def test_p26_runtime_geometry_cross_validates_compiled_report_provenance(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    package_path = tmp_path / "runtime_geometry_package.json"
    compiled_report = _build_with_p26_optin("cell-3.json", build_dir, nx=96, ny=96)
    k_terms_summary = _run_k_diag(build_dir / "init_field.npz", "cell-3.json", diag_dir)

    _run_builder(compiled_report=compiled_report, k_terms_summary=k_terms_summary, package_path=package_path)

    package = _load_json(package_path)
    package["provenance"]["translation_mode"] = "direct_translation"
    errors = validate_p26_runtime_geometry_diagnostics_package(package)
    assert any("translation_mode" in err for err in errors)


def test_p26_runtime_geometry_rejects_invalid_placeholder_status() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostics"]["transition_window_summary"]["status"] = "available"
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert any("open_target_placeholder entries must use status=placeholder" in err for err in errors)


def test_p26_runtime_geometry_rejects_bad_diagnostic_pack_version() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostic_pack_version"] = "diag-v1"
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert any("diagnostic_pack_version must match p26_diag_pack_vN" in err for err in errors)


def test_p26_runtime_geometry_rejects_out_of_range_effective_measure() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostics"]["effective_measure"]["summary"]["area_fraction"] = 1.5
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert any("area_fraction must satisfy 0 <= value <= 1" in err for err in errors)


def test_p26_runtime_geometry_requires_blocker_for_placeholder_diagnostic() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["claim_readiness_blockers"] = []
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert any("transition-window blocker" in err for err in errors)


def test_p26_runtime_geometry_rejects_invalid_artifact_pointer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostics"]["effective_measure"]["artifact_ref"] = (
        "experiments/configs/p26_compiled_field_adequacy_report_minimum_v1.json#/reports/missing_proxy"
    )
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert any("JSON pointer does not resolve" in err for err in errors)


def test_p26_runtime_geometry_rejects_missing_compiled_field_report_ref() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["compiled_field_adequacy_report_ref"] = "outputs/p26/missing/p26_compiled_field_adequacy_report.json"
    errors = validate_p26_runtime_geometry_diagnostics_package(fixture)
    assert any("does not resolve to a readable JSON artifact" in err for err in errors)


def test_p26_runtime_geometry_builder_outputs_placeholder_readback_when_zeta_unavailable(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    package_path = tmp_path / "runtime_geometry_package.json"
    compiled_report = _build_with_p26_optin("cell-3.json", build_dir, nx=96, ny=96)
    k_terms_summary = _run_k_diag(build_dir / "init_field.npz", "cell-3.json", diag_dir)

    k_payload = _load_json(k_terms_summary)
    k_payload["zeta"]["available"] = False
    k_payload["zeta"]["rms"] = None
    k_terms_summary.write_text(json.dumps(k_payload, indent=2), encoding="utf-8")

    _run_builder(compiled_report=compiled_report, k_terms_summary=k_terms_summary, package_path=package_path)

    package = _load_json(package_path)
    assert package["diagnostics"]["readback_flux"]["diagnostic_type"] == "open_target_placeholder"
    assert any("readback/flux" in blocker for blocker in package["claim_readiness_blockers"])


def test_p26_runtime_geometry_builder_outputs_direct_transition_when_summary_present(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    package_path = tmp_path / "runtime_geometry_package.json"
    transition_path = tmp_path / "transition_window_summary.json"
    compiled_report = _build_with_p26_optin("cell-3.json", build_dir, nx=96, ny=96)
    k_terms_summary = _run_k_diag(build_dir / "init_field.npz", "cell-3.json", diag_dir)
    transition_path.write_text(
        json.dumps({"measurement_source": "runtime_window_summary", "window_count": 2}, indent=2),
        encoding="utf-8",
    )

    _run_builder(
        compiled_report=compiled_report,
        k_terms_summary=k_terms_summary,
        package_path=package_path,
        transition_window_summary=transition_path,
    )

    package = _load_json(package_path)
    assert package["diagnostics"]["transition_window_summary"]["diagnostic_type"] == "direct_measurement"
    assert not any("transition-window" in blocker for blocker in package["claim_readiness_blockers"])


def test_p26_runtime_geometry_builder_rejects_malformed_k_terms_summary(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    package_path = tmp_path / "runtime_geometry_package.json"
    compiled_report = _build_with_p26_optin("cell-3.json", build_dir, nx=96, ny=96)
    k_terms_summary = _run_k_diag(build_dir / "init_field.npz", "cell-3.json", diag_dir)

    k_payload = _load_json(k_terms_summary)
    del k_payload["xi"]["rms"]
    k_terms_summary.write_text(json.dumps(k_payload, indent=2), encoding="utf-8")

    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_runtime_geometry_diagnostics_package.py"),
        "--lane-id",
        "p26_test_lane",
        "--compiled-field-report",
        str(compiled_report),
        "--k-terms-summary",
        str(k_terms_summary),
        "--out",
        str(package_path),
    ]
    result = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert result.returncode != 0
    assert "k_terms_summary.xi.rms" in result.stdout


def test_p26_runtime_geometry_builder_rejects_compiled_report_without_required_proxy_reports(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    package_path = tmp_path / "runtime_geometry_package.json"
    compiled_report = _build_with_p26_optin("cell-3.json", build_dir, nx=96, ny=96)
    k_terms_summary = _run_k_diag(build_dir / "init_field.npz", "cell-3.json", diag_dir)

    compiled_payload = _load_json(compiled_report)
    del compiled_payload["reports"]["effective_measure_proxy_report"]
    compiled_report.write_text(json.dumps(compiled_payload, indent=2), encoding="utf-8")

    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_build_runtime_geometry_diagnostics_package.py"),
        "--lane-id",
        "p26_test_lane",
        "--compiled-field-report",
        str(compiled_report),
        "--k-terms-summary",
        str(k_terms_summary),
        "--out",
        str(package_path),
    ]
    result = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert result.returncode != 0
    assert "compiled-field adequacy report" in result.stdout.lower()
