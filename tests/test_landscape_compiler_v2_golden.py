from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import compile_landscape  # noqa: E402


def _base_spec(primitives: list[dict], *, geometry: dict | None = None) -> dict:
    spec = {
        "schema_version": "2.0.0",
        "meta": {
            "name": "v2-golden",
            "author": "unit-test",
            "date": "2026-04-02",
            "description": "v2 strict fixture golden",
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
        "primitives": primitives,
    }
    if geometry is not None:
        spec["geometry"] = geometry
    return spec


def _sha256_array(arr: np.ndarray) -> str:
    payload = np.ascontiguousarray(arr).tobytes()
    return hashlib.sha256(payload).hexdigest()


EXPECTED_SHA256 = {
    "s5_strict": {
        "C0": "e6f6563ebf1cbcda54485f29cb22ead5954a11e72ab9ee68435bc25702592a99",
        "ridge_mask": "01c3949544105a40d91537139a27260b78af027c960198ce30105ebbe77e6be2",
        "valley_mask": "1c0273095382988333e2f2b5ae487cea460737ed9be65cbad9c5de537f95bf75",
        "basin_labels": "89908bc4c7111d9d926e7ea7f7e0ff8d29f892fdfcdc8a384c99ed6b71616f64",
    },
    "s6_euclidean": {
        "C0": "6a00bbba65644274bee3c8fb2675f3dd3c75028e5b75fa6ce8a3f68c65f31473",
        "ridge_mask": "1c0273095382988333e2f2b5ae487cea460737ed9be65cbad9c5de537f95bf75",
        "valley_mask": "d23363fa0d9a819757fbec1eee221c676423fbc867488f12cc482722bcd41fe9",
        "basin_labels": "3b60ba56290f8fdbf6ce5fe95a89ce6d56fd96557fc81846ea1327ff4fb52c61",
    },
    "s6_periodic": {
        "C0": "67284dbeaf941a3525b6ec4cb7c53ab559a2d1b8048cc444b4909ebef256346e",
        "ridge_mask": "1c0273095382988333e2f2b5ae487cea460737ed9be65cbad9c5de537f95bf75",
        "valley_mask": "77085d7bd39e7be2a1ff1ec5e26e6a6db3eeeb0dbe611f5e680bcdb1a1f97aa6",
        "basin_labels": "8c7f85f5655d9aec740e733448497b341a4c845d6adbf235f8e15bfc5f60b5b4",
    },
}


def _compile_fixture(name: str) -> dict:
    if name == "s5_strict":
        primitives = [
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
                "name": "asym_ring",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": 0.24,
                "outer_radius": 0.30,
                "interior_coherence": 0.86,
                "exterior_coherence": 0.16,
                "shape_mode": "elliptic",
                "anisotropy_ratio": 1.4,
                "orientation_deg": 35.0,
                "angular_modulation_amplitude": 0.2,
                "angular_modulation_phase_deg": 210.0,
            },
        ]
        return compile_landscape(_base_spec(primitives), nx=192, ny=192, dx=0.1)

    primitives = [
        {
            "type": "basin",
            "name": "left",
            "parent": None,
            "center": [0.95, 0.50],
            "radius": 0.08,
            "coherence": 0.82,
        },
        {
            "type": "basin",
            "name": "right",
            "parent": None,
            "center": [0.05, 0.50],
            "radius": 0.08,
            "coherence": 0.82,
        },
        {
            "type": "valley",
            "name": "seam_channel",
            "from": "left",
            "to": "right",
            "path_type": "straight",
            "width": 0.05,
            "coherence": 0.30,
        },
    ]
    geometry = None
    if name == "s6_periodic":
        geometry = {"distance_mode": "periodic_torus", "period_x": 1.0, "period_y": 1.0}
    return compile_landscape(_base_spec(primitives, geometry=geometry), nx=192, ny=192, dx=0.1)


def test_v2_strict_fixtures_match_golden_hashes() -> None:
    for fixture_name, expected in EXPECTED_SHA256.items():
        compiled = _compile_fixture(fixture_name)
        for key, expected_hash in expected.items():
            arr = np.asarray(compiled[key])
            if arr.dtype == bool:
                arr = arr.astype(np.uint8)
            got = _sha256_array(arr)
            assert got == expected_hash, f"{fixture_name}:{key} hash mismatch"
