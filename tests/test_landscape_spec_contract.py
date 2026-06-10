from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_schema import SCHEMA_VERSION, normalize_and_validate_spec, validate_spec  # noqa: E402


LANDSCAPE_DIR = ROOT / "configs" / "landscapes"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _base_valid_spec() -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "meta": {
            "name": "test",
            "author": "unit-test",
            "date": "2026-02-16",
            "description": "valid base",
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
        "initial_flux": {
            "enabled": False,
            "direction": "none",
            "magnitude": 0.0,
            "channels": [],
        },
        "primitives": [
            {
                "type": "basin",
                "name": "cytoplasm",
                "parent": None,
                "center": [0.5, 0.5],
                "radius": 0.3,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "outer",
                "parent": "cytoplasm",
                "ridge_type": "boundary",
                "inner_radius": 0.3,
                "outer_radius": 0.35,
                "interior_coherence": 0.8,
                "exterior_coherence": 0.2,
            },
        ],
    }


def test_canonical_cell_family_specs_validate_cleanly() -> None:
    specs = [LANDSCAPE_DIR / f"cell-{idx}.json" for idx in range(5)]
    assert all(p.exists() for p in specs), "Expected canonical Cell family specs cell-0..cell-4"

    for path in specs:
        errors = validate_spec(_load(path))
        assert not errors, f"{path.name} has schema errors: {errors}"


def test_strict_v2_canonical_defaults_validate_cleanly() -> None:
    specs = [
        LANDSCAPE_DIR / "s5-asymmetric-annulus.json",
        LANDSCAPE_DIR / "s6-periodic-seam-ring.json",
    ]
    assert all(p.exists() for p in specs), "Expected strict v2 canonical default fixtures (S5/S6)"

    for path in specs:
        errors = validate_spec(_load(path))
        assert not errors, f"{path.name} has schema errors: {errors}"


def test_strict_v2_cell_bridge_variants_validate_cleanly() -> None:
    specs = [
        LANDSCAPE_DIR / "cell-1-s5-asymmetric-annulus.json",
        LANDSCAPE_DIR / "cell-1-s6-periodic-seam-ring.json",
        LANDSCAPE_DIR / "cell-4-s5-asymmetric-annulus.json",
        LANDSCAPE_DIR / "cell-4-s6-periodic-seam-ring.json",
    ]
    assert all(p.exists() for p in specs), "Expected strict v2 cell-anchored bridge fixtures"

    for path in specs:
        errors = validate_spec(_load(path))
        assert not errors, f"{path.name} has schema errors: {errors}"


def test_unknown_parent_reference_fails() -> None:
    spec = _base_valid_spec()
    spec["primitives"][1]["parent"] = "missing_basin"

    errors = validate_spec(spec)
    assert any("unknown primitive" in err for err in errors)


def test_flux_enabled_requires_non_none_direction() -> None:
    spec = _base_valid_spec()
    spec["initial_flux"]["enabled"] = True
    spec["initial_flux"]["direction"] = "none"

    errors = validate_spec(spec)
    assert any("must not be 'none'" in err for err in errors)


def test_potential_type_requires_params_contract() -> None:
    spec = _base_valid_spec()
    spec["potential"] = {
        "type": "steep_single",
        "params": {"k": 2.0},
        "compile_policy": {"profile_transform": "none"},
    }

    errors = validate_spec(spec)
    assert any("potential.params.C0" in err for err in errors)


def test_basin_parent_cycle_is_rejected() -> None:
    spec = _base_valid_spec()
    spec["primitives"].append(
        {
            "type": "basin",
            "name": "child",
            "parent": "cytoplasm",
            "center": [0.45, 0.5],
            "radius": 0.1,
            "coherence": 0.9,
        }
    )
    spec["primitives"][0]["parent"] = "child"

    errors = validate_spec(spec)
    assert any("cycle" in err for err in errors)


def test_schema_v2_geometry_contract_validates() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["geometry"] = {
        "distance_mode": "periodic_torus",
        "period_x": 1.0,
        "period_y": 1.0,
    }
    spec["primitives"][1]["distance_mode_override"] = "inherit"
    spec["primitives"][1]["shape_mode"] = "elliptic"
    spec["primitives"][1]["anisotropy_ratio"] = 1.2
    spec["primitives"][1]["orientation_deg"] = 30.0
    spec["primitives"][1]["angular_modulation_amplitude"] = 0.2
    spec["primitives"][1]["angular_modulation_phase_deg"] = 150.0

    errors = validate_spec(spec)
    assert not errors, f"v2 geometry contract should validate cleanly: {errors}"


def test_invalid_geometry_distance_mode_is_rejected() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["geometry"] = {"distance_mode": "cylindrical"}

    errors = validate_spec(spec)
    assert any("geometry.distance_mode: unsupported value" in err for err in errors)


def test_invalid_distance_mode_override_is_rejected() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["primitives"][0]["distance_mode_override"] = "torus_only"

    errors = validate_spec(spec)
    assert any("distance_mode_override: unsupported value" in err for err in errors)


def test_ridge_angular_modulation_upper_bound_is_enforced() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["primitives"][1]["angular_modulation_amplitude"] = 0.9

    errors = validate_spec(spec)
    assert any("angular_modulation_amplitude: must be <= 0.7" in err for err in errors)


def test_invalid_geometry_periods_are_rejected() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["geometry"] = {"distance_mode": "periodic_torus", "period_x": 0.0, "period_y": -1.0}

    errors = validate_spec(spec)
    assert any("geometry.period_x: must be >=" in err for err in errors)
    assert any("geometry.period_y: must be >=" in err for err in errors)


def test_distance_mode_override_inherit_is_valid_without_top_level_geometry() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["primitives"][0]["distance_mode_override"] = "inherit"

    errors = validate_spec(spec)
    assert not errors, f"inherit override should validate without explicit geometry block: {errors}"


def test_ridge_v2_fields_on_non_ridge_primitive_are_rejected() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["primitives"][0]["shape_mode"] = "elliptic"  # primitive[0] is a basin

    errors = validate_spec(spec)
    assert any("shape_mode: only supported for ridge primitives" in err for err in errors)


def test_circular_shape_requires_unit_anisotropy() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["primitives"][1]["shape_mode"] = "circular"
    spec["primitives"][1]["anisotropy_ratio"] = 1.1

    errors = validate_spec(spec)
    assert any("anisotropy_ratio: must be 1.0 when shape_mode is not 'elliptic'" in err for err in errors)


def test_v1_normalization_does_not_inject_v2_fields() -> None:
    spec = _base_valid_spec()
    normalized, errors = normalize_and_validate_spec(spec)
    assert not errors
    assert "geometry" not in normalized
    ridge = normalized["primitives"][1]
    assert "shape_mode" not in ridge
    assert "anisotropy_ratio" not in ridge
    assert "distance_mode_override" not in ridge


def test_v2_normalization_preserves_geometry_block() -> None:
    spec = _base_valid_spec()
    spec["schema_version"] = "2.0.0"
    spec["geometry"] = {
        "distance_mode": "periodic_torus",
        "period_x": 2.0,
        "period_y": 3.0,
    }
    normalized, errors = normalize_and_validate_spec(spec)
    assert not errors
    assert normalized["geometry"] == {
        "distance_mode": "periodic_torus",
        "period_x": 2.0,
        "period_y": 3.0,
    }
