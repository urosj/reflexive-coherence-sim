from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import compile_from_spec_path, save_compiled_artifact  # noqa: E402


P26_ADEQUACY_FIXTURE = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_minimum_v1.json"
P26_RICH_ADEQUACY_FIXTURE = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_rich_descriptor_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_compiler_emits_required_keys_and_shapes(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-3.json"
    payload = compile_from_spec_path(spec_path, nx=128, ny=128, dx=0.1)
    compiled = payload["compiled"]

    assert set(["C0", "ridge_mask", "valley_mask", "basin_labels"]).issubset(compiled.keys())

    c0 = np.asarray(compiled["C0"])
    ridge = np.asarray(compiled["ridge_mask"])
    valley = np.asarray(compiled["valley_mask"])
    labels = np.asarray(compiled["basin_labels"])

    assert c0.shape == (128, 128)
    assert ridge.shape == c0.shape
    assert valley.shape == c0.shape
    assert labels.shape == c0.shape
    assert c0.dtype == np.float32

    out_dir = tmp_path / "artifact"
    meta = save_compiled_artifact(
        out_dir=out_dir,
        spec_path=spec_path,
        spec_sha256=payload["spec_sha256"],
        nx=128,
        ny=128,
        dx=0.1,
        compiled=compiled,
        compile_seconds=payload["compile_seconds"],
    )

    assert (out_dir / "init_field.npz").exists()
    assert (out_dir / "meta.json").exists()
    assert meta["channels"] == ["C0", "ridge_mask", "valley_mask", "basin_labels"]
    assert "representation_adequacy" not in meta


def test_compiler_is_deterministic_for_fixed_inputs() -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-4.json"
    first = compile_from_spec_path(spec_path, nx=96, ny=96, dx=0.1)["compiled"]
    second = compile_from_spec_path(spec_path, nx=96, ny=96, dx=0.1)["compiled"]

    assert np.array_equal(first["C0"], second["C0"])
    assert np.array_equal(first["ridge_mask"], second["ridge_mask"])
    assert np.array_equal(first["valley_mask"], second["valley_mask"])
    assert np.array_equal(first["basin_labels"], second["basin_labels"])


def test_meta_contains_spec_hash_and_compiler_version(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-0.json"
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)

    out_dir = tmp_path / "artifact"
    save_compiled_artifact(
        out_dir=out_dir,
        spec_path=spec_path,
        spec_sha256=payload["spec_sha256"],
        nx=64,
        ny=64,
        dx=0.1,
        compiled=payload["compiled"],
        compile_seconds=payload["compile_seconds"],
    )

    meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert "spec_sha256" in meta and meta["spec_sha256"]
    assert "compiler_version" in meta and meta["compiler_version"]
    assert meta["nx"] == 64 and meta["ny"] == 64


def test_meta_includes_v2_geometry_and_primitive_provenance(tmp_path: Path) -> None:
    spec = {
        "schema_version": "2.0.0",
        "meta": {
            "name": "v2-meta-test",
            "author": "unit-test",
            "date": "2026-04-02",
            "description": "v2 provenance contract",
            "domain": "2d",
        },
        "params": {
            "lambda_C": 1.0,
            "xi_C": 1.0,
            "zeta_C": 0.5,
            "kappa_C": 1.0,
            "dt": 0.001,
        },
        "potential": {
            "type": "double_well",
            "params": {"a": 1.0, "b": 1.2},
            "compile_policy": {"profile_transform": "none"},
        },
        "compile": {
            "composition_mode": "blend",
            "value_range": {"mode": "clamp", "min": 0.0, "max": 1.0},
            "mass_normalization": {"mode": "none"},
        },
        "initial_flux": {"enabled": False, "direction": "none", "magnitude": 0.0, "channels": []},
        "geometry": {"distance_mode": "periodic_torus", "period_x": 1.0, "period_y": 1.0},
        "primitives": [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": [0.50, 0.50],
                "radius": 0.22,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "r0",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": 0.24,
                "outer_radius": 0.30,
                "interior_coherence": 0.85,
                "exterior_coherence": 0.15,
                "shape_mode": "elliptic",
                "anisotropy_ratio": 1.4,
                "orientation_deg": 30.0,
                "angular_modulation_amplitude": 0.2,
                "angular_modulation_phase_deg": 180.0,
            },
            {
                "type": "valley",
                "name": "v0",
                "from": "b0",
                "to": "b0",
                "path_type": "straight",
                "width": 0.05,
                "coherence": 0.3,
                "distance_mode_override": "euclidean",
            },
        ],
    }
    # Keep valley graph valid by using a second basin.
    spec["primitives"][2]["to"] = "b1"
    spec["primitives"].insert(
        1,
        {
            "type": "basin",
            "name": "b1",
            "parent": None,
            "center": [0.20, 0.20],
            "radius": 0.10,
            "coherence": 0.7,
        },
    )

    spec_path = tmp_path / "v2-spec.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    payload = compile_from_spec_path(spec_path, nx=96, ny=96, dx=0.1)

    out_dir = tmp_path / "artifact-v2"
    save_compiled_artifact(
        out_dir=out_dir,
        spec_path=spec_path,
        spec_sha256=payload["spec_sha256"],
        nx=96,
        ny=96,
        dx=0.1,
        compiled=payload["compiled"],
        compile_seconds=payload["compile_seconds"],
    )

    meta = json.loads((out_dir / "meta.json").read_text(encoding="utf-8"))
    assert meta["landscape_spec_schema_version"] == "2.0.0"
    assert meta["landscape_geometry"]["distance_mode"] == "periodic_torus"
    assert meta["landscape_geometry"]["period_x"] == 1.0
    assert meta["landscape_geometry"]["period_y"] == 1.0
    assert meta["primitive_distance_mode_overrides"] == {"v0": "euclidean"}
    assert "r0" in meta["ridge_asymmetry_primitives"]
    assert meta["ridge_asymmetry_primitives"]["r0"]["shape_mode"] == "elliptic"


def test_compiler_emits_p26_compiled_field_sidecar_when_opted_in(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-3.json"
    adequacy = _load_json(P26_ADEQUACY_FIXTURE)
    payload = compile_from_spec_path(spec_path, nx=96, ny=96, dx=0.1)

    out_dir = tmp_path / "artifact-p26"
    meta = save_compiled_artifact(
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

    sidecar_path = out_dir / "p26_compiled_field_adequacy_report.json"
    assert sidecar_path.exists()
    sidecar = _load_json(sidecar_path)
    assert sidecar["translation_mode"] == adequacy["translation_mode"]
    assert sidecar["lowering_lane"] == adequacy["lowering_lane"]
    assert sidecar["semantic_authority"] == adequacy["semantic_authority"]
    assert sidecar["required_diagnostic_channels_emitted"] is True
    assert "basin_assignment_seed_report" in sidecar["reports"]
    assert "compatibility_hints_report" in sidecar["reports"]
    assert "effective_measure_proxy_report" in sidecar["reports"]
    assert "geometry_summary_report" in sidecar["reports"]
    assert meta["representation_adequacy"]["sidecar_path"] == str(sidecar_path)


def test_compiler_rejects_invalid_p26_optin_request(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-1.json"
    adequacy = _load_json(P26_ADEQUACY_FIXTURE)
    adequacy["fail_closed"] = False
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)

    out_dir = tmp_path / "artifact-invalid-p26"
    try:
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
    except ValueError as exc:
        assert "fail_closed must be true" in str(exc)
    else:
        raise AssertionError("expected invalid adequacy opt-in to raise ValueError")


def test_compiler_rejects_invalid_translation_authority_combo(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-1.json"
    adequacy = _load_json(P26_ADEQUACY_FIXTURE)
    adequacy["translation_mode"] = "direct_translation"
    adequacy["semantic_authority"] = "explicit_enrichment"
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)

    out_dir = tmp_path / "artifact-invalid-translation"
    try:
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
    except ValueError as exc:
        assert "direct_translation" in str(exc)
    else:
        raise AssertionError("expected invalid translation/authority combo to raise ValueError")


def test_compiler_rejects_duplicate_requested_artifacts_in_optin(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-1.json"
    adequacy = _load_json(P26_ADEQUACY_FIXTURE)
    adequacy["requested_artifacts"] = [
        "geometry_summary_report",
        "geometry_summary_report"
    ]
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)

    out_dir = tmp_path / "artifact-invalid-duplicates"
    try:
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
    except ValueError as exc:
        assert "duplicates" in str(exc)
    else:
        raise AssertionError("expected duplicate requested_artifacts to raise ValueError")


def test_compiler_emits_explicit_enrichment_caution_in_sidecar(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-3.json"
    adequacy = _load_json(P26_ADEQUACY_FIXTURE)
    adequacy["translation_mode"] = "explicit_enrichment"
    adequacy["semantic_authority"] = "explicit_enrichment"
    payload = compile_from_spec_path(spec_path, nx=96, ny=96, dx=0.1)

    out_dir = tmp_path / "artifact-explicit-enrichment"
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

    sidecar = _load_json(out_dir / "p26_compiled_field_adequacy_report.json")
    assert sidecar["translation_mode"] == "explicit_enrichment"
    assert sidecar["semantic_authority"] == "explicit_enrichment"
    assert "explicit_enrichment_not_direct_source" in sidecar["interpretation_cautions"]


def test_compiler_emits_p26_rich_region_descriptor_report_when_requested(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-1.json"
    adequacy = _load_json(P26_RICH_ADEQUACY_FIXTURE)
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)

    out_dir = tmp_path / "artifact-rich-descriptor"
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
    report = sidecar["reports"]["rich_region_descriptor_report"]
    assert "rich_region_descriptor_report" in sidecar["emitted_artifacts"]
    assert report["descriptor_bundle_id"] == "p26_rich_region_descriptor_minimum_v1"
    assert report["source_authority"] is False
    assert report["lowering_status"] == "descriptor_attached_precondition_only"
    assert "cell1_cytoplasm_control_region" in report["descriptor_ids"]


def test_compiler_fails_closed_when_requested_rich_descriptor_is_missing(tmp_path: Path) -> None:
    spec_path = ROOT / "configs" / "landscapes" / "cell-1.json"
    adequacy = _load_json(P26_RICH_ADEQUACY_FIXTURE)
    adequacy["rich_region_descriptor_ref"] = "experiments/configs/missing_p26_descriptor.json"
    payload = compile_from_spec_path(spec_path, nx=64, ny=64, dx=0.1)

    out_dir = tmp_path / "artifact-missing-rich-descriptor"
    try:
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
    except ValueError as exc:
        assert "rich_region_descriptor_ref does not exist" in str(exc)
    else:
        raise AssertionError("expected missing rich descriptor to raise ValueError")


def test_named_v2_default_landscapes_compile_cleanly() -> None:
    specs = [
        ROOT / "configs" / "landscapes" / "s5-asymmetric-annulus.json",
        ROOT / "configs" / "landscapes" / "s6-periodic-seam-ring.json",
        ROOT / "configs" / "landscapes" / "cell-1-s5-asymmetric-annulus.json",
        ROOT / "configs" / "landscapes" / "cell-1-s6-periodic-seam-ring.json",
        ROOT / "configs" / "landscapes" / "cell-4-s5-asymmetric-annulus.json",
        ROOT / "configs" / "landscapes" / "cell-4-s6-periodic-seam-ring.json",
    ]
    for spec in specs:
        payload = compile_from_spec_path(spec, nx=96, ny=96, dx=0.1)
        compiled = payload["compiled"]
        c0 = np.asarray(compiled["C0"])
        ridge = np.asarray(compiled["ridge_mask"])
        valley = np.asarray(compiled["valley_mask"])
        labels = np.asarray(compiled["basin_labels"])
        assert c0.shape == (96, 96), f"{spec.name}: unexpected C0 shape"
        assert ridge.shape == c0.shape, f"{spec.name}: ridge shape mismatch"
        assert valley.shape == c0.shape, f"{spec.name}: valley shape mismatch"
        assert labels.shape == c0.shape, f"{spec.name}: label shape mismatch"
