from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
VENV_PYTHON = ROOT / "venv" / "bin" / "python"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable


def _build(spec: str, out_dir: Path, nx: int = 128, ny: int = 128) -> None:
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "build_coherence_landscape.py"),
        "--spec",
        str(ROOT / "configs" / "landscapes" / spec),
        "--nx",
        str(nx),
        "--ny",
        str(ny),
        "--dx",
        "0.1",
        "--out",
        str(out_dir),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def _run_k_diag(init_field: Path, spec: str, out_dir: Path, strict: bool = False) -> Path:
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
    if strict:
        cmd.append("--strict")

    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    summary = out_dir / "k_terms_summary.json"
    assert summary.exists()
    return summary


def test_k_diagnostics_smoke_cell4_reports_overlap_metrics(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    _build("cell-4.json", build_dir, nx=128, ny=128)

    summary_path = _run_k_diag(build_dir / "init_field.npz", "cell-4.json", diag_dir, strict=True)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    assert summary["lambda"]["rms"] > 0.0
    assert summary["xi"]["rms"] > 0.0
    assert summary["xi"]["ridge_mask_present"] is True
    assert summary["xi"]["hotspot_overlap_with_ridge"] is not None
    assert summary["xi"]["hotspot_overlap_with_ridge"] >= 0.80
    assert summary["xi"]["overlap_gate_pass"] is True


def test_k_diagnostics_zeta_is_unavailable_without_flux_hints(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    diag_dir = tmp_path / "diag"
    _build("cell-0.json", build_dir)

    summary_path = _run_k_diag(build_dir / "init_field.npz", "cell-0.json", diag_dir)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    assert summary["zeta"]["available"] is False
    assert summary["zeta"]["rms"] is None

    with np.load(diag_dir / "k_terms_maps.npz") as data:
        assert "zeta_map" not in data


def test_k_diagnostics_zeta_is_reported_when_flux_hints_exist(tmp_path: Path) -> None:
    build_dir = tmp_path / "build"
    hinted_dir = tmp_path / "hinted"
    diag_dir = tmp_path / "diag"
    hinted_dir.mkdir(parents=True, exist_ok=True)

    _build("cell-0.json", build_dir)

    with np.load(build_dir / "init_field.npz") as data:
        c0 = np.asarray(data["C0"], dtype=np.float32)
        ridge_mask = np.asarray(data["ridge_mask"], dtype=np.uint8)
        valley_mask = np.asarray(data["valley_mask"], dtype=np.uint8)
        basin_labels = np.asarray(data["basin_labels"], dtype=np.int32)

    gy, gx = np.gradient(c0)
    np.savez_compressed(
        hinted_dir / "init_field_with_hints.npz",
        C0=c0,
        ridge_mask=ridge_mask,
        valley_mask=valley_mask,
        basin_labels=basin_labels,
        J0_hint_x=gx.astype(np.float32),
        J0_hint_y=gy.astype(np.float32),
    )

    summary_path = _run_k_diag(hinted_dir / "init_field_with_hints.npz", "cell-0.json", diag_dir)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    assert summary["zeta"]["available"] is True
    assert summary["zeta"]["rms"] is not None
    assert summary["zeta"]["rms"] > 0.0

    with np.load(diag_dir / "k_terms_maps.npz") as data:
        assert "zeta_map" in data
