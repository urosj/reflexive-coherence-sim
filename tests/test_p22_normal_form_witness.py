from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import p22_normal_form_witness as witness  # noqa: E402


def _quartic_surface(*, grid_size: int = 129, extent: float = 2.0, mu: float = 0.0, sigma: float = 1.0) -> np.ndarray:
    lin = np.linspace(-extent, extent, grid_size, dtype=np.float64)
    xg, yg = np.meshgrid(lin, lin, indexing="xy")
    return (sigma * (yg**4)) - (mu * (yg**2)) + (xg**2)


def test_gaussian_smooth_sigma_zero_returns_same_surface() -> None:
    surface = _quartic_surface(grid_size=65, mu=0.0)
    smoothed = witness.gaussian_smooth_2d(surface, sigma=0.0)
    assert np.allclose(surface, smoothed)


def test_detect_critical_candidates_finds_center_soft_mode() -> None:
    surface = _quartic_surface(grid_size=129, mu=0.0)
    cfg = witness.CandidateDetectionConfig(
        grad_mag_max=0.02,
        soft_eig_abs_max=0.08,
        transverse_eig_min=0.10,
        local_minima_required=True,
        min_border_margin=2,
    )
    dx = float(4.0 / 128.0)
    rows = witness.detect_critical_candidates(surface, cfg=cfg, dx=dx)
    assert rows
    best = rows[0]
    assert abs(int(best["x"]) - 64) <= 1
    assert abs(int(best["y"]) - 64) <= 1
    assert abs(float(best["soft_eig"])) <= 0.08
    assert float(best["transverse_eig"]) >= 0.10


def test_analyze_surface_step_returns_fit_ok_for_degenerate_quartic() -> None:
    surface = _quartic_surface(grid_size=129, mu=0.0)
    c_cfg = witness.CandidateDetectionConfig()
    f_cfg = witness.QuarticFitConfig(patch_radius=6, min_points=40, max_rmse=0.03)
    dx = float(4.0 / 128.0)
    row = witness.analyze_surface_step(
        surface=surface,
        step=0,
        candidate_cfg=c_cfg,
        fit_cfg=f_cfg,
        dx=dx,
    )
    assert row["fit_status"] == "fit_ok"
    fit_payload = row["fit_payload"]
    assert isinstance(fit_payload, dict)
    assert float(fit_payload["sigma_hat"]) > 0.0
    assert abs(float(fit_payload["mu_hat"])) < 0.05
    diagnostics = fit_payload.get("fit_diagnostics")
    assert isinstance(diagnostics, dict)
    assert float(diagnostics["residual_rss"]) >= 0.0
    uncertainty = diagnostics.get("coefficient_uncertainty_proxy")
    assert isinstance(uncertainty, dict)
    assert float(uncertainty["u2_std_err"]) >= 0.0
    fd = diagnostics.get("finite_difference_crosscheck")
    assert isinstance(fd, dict)
    assert fd.get("status") == "ok"
    assert float(fd["sigma_abs_diff_vs_fit"]) < 0.2


def test_compare_two_surfaces_detects_row_mismatch() -> None:
    a = [{"step": 0, "candidate_count": 1, "fit_payload": None, "best_candidate": None}]
    b: list[dict[str, object]] = []
    try:
        witness.compare_two_surfaces(a, b)
    except ValueError as exc:
        assert "row count mismatch" in str(exc).lower()
    else:
        raise AssertionError("Expected mismatch error.")


def test_persistence_score_tracks_linked_candidates() -> None:
    rows: list[dict[str, object]] = []
    for step in range(5):
        rows.append(
            {
                "step": step,
                "best_candidate": {
                    "x": 30 + step,
                    "y": 40,
                    "soft_dir_x": 0.0,
                    "soft_dir_y": 1.0,
                },
                "fit_status": "fit_ok",
                "fit_payload": {"mu_hat": 0.1 + (0.01 * step)},
            }
        )
    result = witness.evaluate_temporal_persistence(rows, cfg=witness.PersistenceConfig())
    assert math.isclose(float(result["candidate_present_fraction"]), 1.0)
    assert math.isclose(float(result["fit_ok_fraction"]), 1.0)
    assert float(result["persistence_score"]) > 0.0


def test_inverted_surface_hits_sigma_positive_fail_closed() -> None:
    surface = -_quartic_surface(grid_size=129, mu=0.2)
    c_cfg = witness.CandidateDetectionConfig(
        grad_mag_max=0.05,
        soft_eig_abs_max=0.2,
        transverse_eig_min=-10.0,
        local_minima_required=False,
        min_border_margin=2,
    )
    f_cfg = witness.QuarticFitConfig(patch_radius=6, min_points=40, max_rmse=0.05, sigma_positive_required=True)
    dx = float(4.0 / 128.0)
    row = witness.analyze_surface_step(
        surface=surface,
        step=0,
        candidate_cfg=c_cfg,
        fit_cfg=f_cfg,
        dx=dx,
    )
    status = str(row["fit_status"])
    assert status.startswith("fit_failed:")
    assert "sigma must be positive" in status.lower()
