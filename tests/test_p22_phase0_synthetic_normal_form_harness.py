from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import p22_phase0_synthetic_normal_form_harness as harness  # noqa: E402


def test_local_fit_recovers_mu_sigma_soft_direction() -> None:
    sigma = 1.0
    mu = 0.3
    lin = np.linspace(-2.0, 2.0, 129, dtype=np.float64)
    xg, yg = np.meshgrid(lin, lin, indexing="xy")
    zg = harness._surface_values(xg, yg, sigma=sigma, mu=mu, sign=1.0)

    coeffs = harness._fit_polynomial_patch(
        x_grid=xg,
        y_grid=yg,
        z_grid=zg,
        fit_window_radius=7,
    )
    w = harness._recover_witness_from_fit(coeffs)

    assert abs(float(w["mu_hat"]) - mu) < 1e-8
    assert abs(float(w["sigma_hat"]) - sigma) < 1e-8
    assert float(w["soft_direction_alignment_abs"]) > 0.999999
    assert w["daughter_distance_hat"] is not None
    expected_d = harness._expected_daughter_distance(sigma=sigma, mu=mu)
    assert abs(float(w["daughter_distance_hat"]) - float(expected_d)) < 1e-8


def test_sign_convention_inversion_is_detected() -> None:
    sigma = 1.0
    mu = 0.3
    lin = np.linspace(-2.0, 2.0, 129, dtype=np.float64)
    xg, yg = np.meshgrid(lin, lin, indexing="xy")
    zg = harness._surface_values(xg, yg, sigma=sigma, mu=mu, sign=-1.0)
    coeffs = harness._fit_polynomial_patch(
        x_grid=xg,
        y_grid=yg,
        z_grid=zg,
        fit_window_radius=7,
    )
    w = harness._recover_witness_from_fit(coeffs)

    assert float(w["sigma_hat"]) < 0.0
    assert float(w["mu_hat"]) < 0.0
    assert w["daughter_distance_hat"] is None


def test_phase0_harness_script_emits_all_pass(tmp_path: Path) -> None:
    out_root = tmp_path / "p22-phase0"
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_phase0_synthetic_normal_form_harness.py"),
        "--out-root",
        str(out_root),
        "--grid-size",
        "129",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout

    summary_path = out_root / "reports" / "p22_phase0_synthetic_normal_form_summary_v1.json"
    payload = json.loads(summary_path.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "p22_phase0_synthetic_normal_form_summary_v1"
    assert payload["checks"]["all_pass"] is True
