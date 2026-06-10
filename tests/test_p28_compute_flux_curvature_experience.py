from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
VENV_PYTHON = ROOT / "venv" / "bin" / "python"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p28_compute_flux_curvature_experience import _hessian_layer_data  # noqa: E402


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p28_l0_analyzer_emits_valid_report_for_30ac_anchor(tmp_path: Path) -> None:
    out = tmp_path / "report.json"
    summary = tmp_path / "summary.md"
    field_dump = (
        ROOT
        / "outputs/p26/p26g-step30ac-pressure-lobe-circularized-screen-v1/plus000-control-seed-2701/telemetry/"
        / "simulation-v22-cuda-seed-2701-1778336043-90788.fields.npz"
    )
    if not field_dump.exists():
        raise AssertionError(f"required fixture field dump missing: {field_dump}")

    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments/scripts/p28_compute_flux_curvature_experience.py"),
        "--field-dump",
        str(field_dump),
        "--landscape",
        str(ROOT / "configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json"),
        "--campaign-ref",
        "outputs/p26/p26g-step30ac-pressure-lobe-circularized-screen-v1",
        "--out",
        str(out),
        "--summary-out",
        str(summary),
    ]
    subprocess.run(cmd, cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    report = _load_json(out)
    assert report["claim_ceiling"] == "diagnostic"
    assert report["metric_layers"]["L0_flux_gradient"]["status"] == "emitted"
    assert "L1d_structure_tensor_direction_proxy" in report["metric_layers"]
    assert report["analysis_provenance"]["flux_source"] == "stored"
    assert report["analysis_provenance"]["compatible_alignment_sign"] == -1
    assert len(report["regions"]) > 1
    whole = next(region for region in report["regions"] if region["region_id"] == "whole_field")
    assert whole["alignment_mean"] > 0.98
    assert whole["tension_fraction"] < 0.01
    assert whole["persistence_fraction"] > 0.95
    assert whole["l1d_emission_status"] in {"emitted", "unavailable"}
    if report["metric_layers"]["L1d_structure_tensor_direction_proxy"]["status"] == "emitted":
        assert whole["l1d_tensor_direction_alignment_mean"] is not None
        assert 0.0 <= whole["l1d_adjacent_scale_stability_mean"] <= 1.0
    assert whole["null_mask_results"][0]["status"] == "not_applicable"
    primitive = next(region for region in report["regions"] if region["region_id"] != "whole_field")
    assert primitive["null_mask_results"][0]["null_type"] == "shifted_mask_same_area"
    assert primitive["null_mask_results"][0]["status"] == "pass"
    assert summary.exists()


def test_p28_l0_analyzer_fails_closed_for_missing_flux(tmp_path: Path) -> None:
    bad_npz = tmp_path / "bad.fields.npz"

    np.savez_compressed(
        bad_npz,
        post_core_pre_closure__C_field=np.zeros((1, 4, 4), dtype=np.float32),
        post_core_pre_closure__C_field__steps=np.asarray([10], dtype=np.int64),
    )
    out = tmp_path / "report.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments/scripts/p28_compute_flux_curvature_experience.py"),
        "--field-dump",
        str(bad_npz),
        "--landscape",
        str(ROOT / "configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json"),
        "--out",
        str(out),
    ]
    result = subprocess.run(cmd, cwd=ROOT, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert result.returncode != 0
    assert "missing required field keys" in result.stdout
    assert not out.exists()


def test_p28_hessian_layer_passes_on_smooth_periodic_field() -> None:
    ny = 64
    nx = 64
    x = (np.arange(nx, dtype=np.float64) + 0.5) / nx
    y = (np.arange(ny, dtype=np.float64) + 0.5) / ny
    xx, yy = np.meshgrid(x, y)
    c0 = np.cos(2.0 * np.pi * xx) + 0.5 * np.cos(2.0 * np.pi * yy)
    c = np.stack([c0 for _ in range(4)], axis=0)
    jx = np.ones_like(c) * 0.2
    jy = np.ones_like(c) * 0.1

    hessian = _hessian_layer_data(c, jx, jy, eps=1e-8)

    assert hessian["status"] == "pass"
    assert hessian["class_agreement_weighted"] > 0.95
    assert hessian["eig_alignment_weighted"] > 0.95
    assert hessian["principal_alignment"].shape == c.shape
    assert hessian["hessian_shape_class"].shape == c.shape
