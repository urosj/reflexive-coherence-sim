from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest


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


@pytest.mark.parametrize("family", ["cell-0", "cell-1", "cell-2", "cell-3", "cell-4"])
def test_detectability_gate_passes_for_canonical_families(tmp_path: Path, family: str) -> None:
    out_dir = tmp_path / family
    _build(f"{family}.json", out_dir)

    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "check_landscape_detectability.py"),
        "--init-field",
        str(out_dir / "init_field.npz"),
        "--spec",
        str(ROOT / "configs" / "landscapes" / f"{family}.json"),
        "--family",
        family,
        "--strict",
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    report = json.loads((out_dir / "detectability_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["metrics"]["basin_count"] >= 1


def test_detectability_gate_passes_for_cell4(tmp_path: Path) -> None:
    out_dir = tmp_path / "cell4"
    _build("cell-4.json", out_dir)

    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "check_landscape_detectability.py"),
        "--init-field",
        str(out_dir / "init_field.npz"),
        "--spec",
        str(ROOT / "configs" / "landscapes" / "cell-4.json"),
        "--family",
        "cell-4",
        "--strict",
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    report = json.loads((out_dir / "detectability_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["metrics"]["junction_count"] >= 1


def test_detectability_gate_fails_on_wrong_family(tmp_path: Path) -> None:
    out_dir = tmp_path / "cell0"
    _build("cell-0.json", out_dir)

    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "check_landscape_detectability.py"),
        "--init-field",
        str(out_dir / "init_field.npz"),
        "--spec",
        str(ROOT / "configs" / "landscapes" / "cell-0.json"),
        "--family",
        "cell-4",
        "--strict",
    ]
    proc = subprocess.run(cmd, check=False, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert proc.returncode != 0

    report = json.loads((out_dir / "detectability_report.json").read_text(encoding="utf-8"))
    assert report["passed"] is False
    assert report["failures"]
