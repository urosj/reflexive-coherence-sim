from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import torch

from simulations.helpers.init_field_loader import load_compiled_init_field


def test_load_compiled_field_with_matching_shape(tmp_path: Path) -> None:
    npz = tmp_path / "init_field.npz"
    arr = np.arange(12, dtype=np.float32).reshape(3, 4)
    np.savez(npz, C0=arr)

    c, provenance, hints = load_compiled_init_field(
        init_field_path=str(npz),
        key="C0",
        nx=3,
        ny=4,
        device=torch.device("cpu"),
        c_min=0.0,
        c_max=100.0,
        init_flux_hints="off",
    )
    assert tuple(c.shape) == (3, 4)
    assert provenance["init_source"] == "compiled_field"
    assert provenance["init_field_layout"] == "nx_ny"
    assert hints == {}


def test_load_compiled_field_transposes_ny_nx_layout(tmp_path: Path) -> None:
    npz = tmp_path / "init_field.npz"
    arr_ny_nx = np.arange(12, dtype=np.float32).reshape(4, 3)
    np.savez(npz, C0=arr_ny_nx)

    c, provenance, _ = load_compiled_init_field(
        init_field_path=str(npz),
        key="C0",
        nx=3,
        ny=4,
        device=torch.device("cpu"),
        c_min=0.0,
        c_max=100.0,
        init_flux_hints="off",
    )
    assert tuple(c.shape) == (3, 4)
    assert provenance["init_field_layout"] == "ny_nx_transposed"


def test_load_compiled_field_rejects_bad_shape(tmp_path: Path) -> None:
    npz = tmp_path / "init_field.npz"
    np.savez(npz, C0=np.zeros((5, 5), dtype=np.float32))

    with pytest.raises(ValueError, match="shape mismatch"):
        load_compiled_init_field(
            init_field_path=str(npz),
            key="C0",
            nx=3,
            ny=4,
            device=torch.device("cpu"),
            c_min=0.0,
            c_max=1.0,
            init_flux_hints="off",
        )


def test_load_compiled_field_reads_manifest_and_flux_hints(tmp_path: Path) -> None:
    npz = tmp_path / "init_field.npz"
    arr = np.ones((3, 4), dtype=np.float32)
    np.savez(
        npz,
        C0=arr,
        J0_hint_x=np.full((3, 4), 0.1, dtype=np.float32),
        J0_hint_y=np.full((3, 4), -0.2, dtype=np.float32),
    )
    meta = {
        "spec_sha256": "abc",
        "compiler_version": "x",
        "schema_version": "1.0.0",
    }
    (tmp_path / "meta.json").write_text(json.dumps(meta), encoding="utf-8")

    _, provenance, hints = load_compiled_init_field(
        init_field_path=str(npz),
        key="C0",
        nx=3,
        ny=4,
        device=torch.device("cpu"),
        c_min=0.0,
        c_max=1.0,
        init_flux_hints="on",
    )

    assert provenance["init_flux_hints_loaded"] is True
    assert provenance["init_field_manifest_summary"]["spec_sha256"] == "abc"
    assert "J0_hint_x" in hints and "J0_hint_y" in hints
