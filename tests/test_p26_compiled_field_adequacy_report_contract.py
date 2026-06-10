from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import compile_from_spec_path, save_compiled_artifact  # noqa: E402
from p26_compiled_field_adequacy_report_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_compiled_field_adequacy_report,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_compiled_field_adequacy_report_schema_v1.json"
OPTIN_PATH = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_minimum_v1.json"
RICH_OPTIN_PATH = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_rich_descriptor_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _build_sidecar(tmp_path: Path, *, translation_mode: str = "lossless_source_normalization", semantic_authority: str = "direct_source") -> dict:
    spec_path = ROOT / "configs" / "landscapes" / "cell-3.json"
    adequacy = _load_json(OPTIN_PATH)
    adequacy["translation_mode"] = translation_mode
    adequacy["semantic_authority"] = semantic_authority
    payload = compile_from_spec_path(spec_path, nx=96, ny=96, dx=0.1)
    out_dir = tmp_path / "artifact"
    save_compiled_artifact(
        out_dir=out_dir,
        spec_path=spec_path,
        spec_sha256=payload["spec_sha256"],
        nx=96,
        ny=96,
        dx=0.1,
        compiled=payload["compiled"],
        compile_seconds=payload["compile_seconds"],
        representation_adequacy=adequacy,
    )
    return _load_json(out_dir / "p26_compiled_field_adequacy_report.json")


def test_p26_compiled_field_adequacy_report_validates(tmp_path: Path) -> None:
    schema = _load_json(SCHEMA_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    sidecar = _build_sidecar(tmp_path)
    errors = validate_p26_compiled_field_adequacy_report(sidecar)
    assert errors == []


def test_p26_compiled_field_adequacy_report_requires_matching_emission_flag(tmp_path: Path) -> None:
    sidecar = _build_sidecar(tmp_path)
    sidecar["required_diagnostic_channels_emitted"] = False
    errors = validate_p26_compiled_field_adequacy_report(sidecar)
    assert any("required_diagnostic_channels_emitted" in err for err in errors)


def test_p26_compiled_field_adequacy_report_rejects_bad_diagnostic_pack_version(tmp_path: Path) -> None:
    sidecar = _build_sidecar(tmp_path)
    sidecar["diagnostic_pack_version"] = "pack-x"
    errors = validate_p26_compiled_field_adequacy_report(sidecar)
    assert "diagnostic_pack_version must match p26_diag_pack_vN" in errors


def test_p26_compiled_field_adequacy_report_explicit_enrichment_requires_caution(tmp_path: Path) -> None:
    sidecar = _build_sidecar(
        tmp_path,
        translation_mode="explicit_enrichment",
        semantic_authority="explicit_enrichment",
    )
    errors = validate_p26_compiled_field_adequacy_report(sidecar)
    assert errors == []
    assert "explicit_enrichment_not_direct_source" in sidecar["interpretation_cautions"]


def test_p26_compiled_field_adequacy_report_validates_rich_descriptor_report(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-1.json"
    adequacy = _load_json(RICH_OPTIN_PATH)
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)
    out_dir = tmp_path / "rich-artifact"
    save_compiled_artifact(
        out_dir=out_dir,
        spec_path=spec_path,
        spec_sha256=payload["spec_sha256"],
        nx=64,
        ny=64,
        dx=0.1,
        compiled=payload["compiled"],
        compile_seconds=payload["compile_seconds"],
        representation_adequacy=adequacy,
    )
    sidecar = _load_json(out_dir / "p26_compiled_field_adequacy_report.json")
    errors = validate_p26_compiled_field_adequacy_report(sidecar)
    assert errors == []
    assert sidecar["reports"]["rich_region_descriptor_report"]["source_authority"] is False
