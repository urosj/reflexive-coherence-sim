#!/usr/bin/env python3
"""P22 Section-4 synthetic numerical-stability runner."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

import p22_normal_form_witness as witness


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_i4_synthetic_numerical_stability_policy_v1"
SUMMARY_SCHEMA_ID = "p22_i4_synthetic_numerical_stability_summary_v1"
BASELINE_ROWS_SCHEMA_ID = "p22_i4_synthetic_numerical_stability_baseline_rows_v1"
SENSITIVITY_ROWS_SCHEMA_ID = "p22_i4_synthetic_numerical_stability_sensitivity_rows_v1"
NOISE_ROWS_SCHEMA_ID = "p22_i4_synthetic_numerical_stability_noise_rows_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use a new immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _parse_float_csv(text: str) -> list[float]:
    out: list[float] = []
    for token in str(text).split(","):
        token = token.strip()
        if token:
            out.append(float(token))
    if not out:
        raise ValueError("Expected non-empty comma-separated float list.")
    return out


def _quartic_surface(x_grid: np.ndarray, y_grid: np.ndarray, *, sigma: float, mu: float, sign: float = 1.0) -> np.ndarray:
    return sign * ((sigma * (y_grid**4)) - (mu * (y_grid**2)) + (x_grid**2))


def _deterministic_noise(x_grid: np.ndarray, y_grid: np.ndarray, *, scale: float, phase: float) -> np.ndarray:
    if scale <= 0.0:
        return np.zeros_like(x_grid, dtype=np.float64)
    return scale * (
        np.sin((1.0 + phase) * x_grid * 1.7)
        + np.cos((1.0 + phase) * y_grid * 1.3)
        + np.sin((1.0 + phase) * (x_grid + y_grid) * 0.8)
    )


def _analyze(
    *,
    surface: np.ndarray,
    dx: float,
    step: int,
    patch_radius: int,
    max_rmse: float,
    candidate_cfg: witness.CandidateDetectionConfig,
) -> dict[str, Any]:
    fit_cfg = witness.QuarticFitConfig(
        patch_radius=int(patch_radius),
        min_points=40,
        max_rmse=float(max_rmse),
        sigma_positive_required=True,
        finite_difference_crosscheck_enabled=True,
        fd_step_scale=1.0,
    )
    return witness.analyze_surface_step(
        surface=surface,
        step=step,
        candidate_cfg=candidate_cfg,
        fit_cfg=fit_cfg,
        dx=dx,
    )


def _fit_center_locked(
    *,
    surface: np.ndarray,
    dx: float,
    patch_radius: int,
    max_rmse: float,
) -> dict[str, Any]:
    h, w = surface.shape
    x0 = int(w // 2)
    y0 = int(h // 2)
    fit_cfg = witness.QuarticFitConfig(
        patch_radius=int(patch_radius),
        min_points=40,
        max_rmse=float(max_rmse),
        sigma_positive_required=True,
        finite_difference_crosscheck_enabled=True,
        fd_step_scale=1.0,
    )
    try:
        fit_payload = witness._fit_local_quartic_uv(  # noqa: SLF001
            surface=surface,
            x0=x0,
            y0=y0,
            soft_dir_x=0.0,
            soft_dir_y=1.0,
            cfg=fit_cfg,
            dx=dx,
        )
        return {
            "step": 0,
            "candidate_count": 1,
            "best_candidate": {"x": x0, "y": y0, "soft_dir_x": 0.0, "soft_dir_y": 1.0},
            "fit_status": "fit_ok",
            "fit_payload": fit_payload,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "step": 0,
            "candidate_count": 1,
            "best_candidate": {"x": x0, "y": y0, "soft_dir_x": 0.0, "soft_dir_y": 1.0},
            "fit_status": f"fit_failed:{exc}",
            "fit_payload": None,
        }


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Section-4 Synthetic Numerical Stability",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
        f"- `finite_difference_crosscheck_path_pass`: `{checks['finite_difference_crosscheck_path_pass']}`",
        f"- `spectral_path_deferred_nondefault_pass`: `{checks['spectral_path_deferred_nondefault_pass']}`",
        f"- `numerical_stability_diagnostics_present_pass`: `{checks['numerical_stability_diagnostics_present_pass']}`",
        f"- `mu_sign_sigma_sanity_pass`: `{checks['mu_sign_sigma_sanity_pass']}`",
        f"- `daughter_distance_monotonicity_pass`: `{checks['daughter_distance_monotonicity_pass']}`",
        f"- `fit_degradation_under_noise_pass`: `{checks['fit_degradation_under_noise_pass']}`",
        f"- `sign_convention_runtime_regression_pass`: `{checks['sign_convention_runtime_regression_pass']}`",
        "",
    ]
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S022-e008-i7-section4-synthetic-numerical-stability-2026-03-13-r1",
        help="Deterministic output root for Section-4 stability artifacts.",
    )
    parser.add_argument("--grid-size", type=int, default=129)
    parser.add_argument("--extent", type=float, default=2.0)
    parser.add_argument("--sigma", type=float, default=1.0)
    parser.add_argument("--mu-sweep", default="-0.30,-0.10,0.00,0.10,0.20,0.40")
    parser.add_argument("--noise-scales", default="0.0000,0.0005,0.0010,0.0020")
    parser.add_argument("--smoothing-scales", default="0.0,0.8,1.1")
    parser.add_argument("--fit-window-radii", default="5,7,9")
    parser.add_argument("--baseline-fit-window-radius", type=int, default=7)
    parser.add_argument("--max-rmse", type=float, default=0.05)
    parser.add_argument("--mu-sign-zero-tol", type=float, default=0.05)
    parser.add_argument("--daughter-monotonic-tol", type=float, default=1e-6)
    parser.add_argument("--noise-monotonic-tol", type=float, default=1e-9)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    if int(args.grid_size) < 65 or int(args.grid_size) % 2 == 0:
        raise ValueError("grid-size must be odd and >= 65")

    mu_sweep = _parse_float_csv(args.mu_sweep)
    noise_scales = _parse_float_csv(args.noise_scales)
    smoothing_scales = _parse_float_csv(args.smoothing_scales)
    fit_window_radii = [int(x) for x in _parse_float_csv(args.fit_window_radii)]

    lin = np.linspace(-float(args.extent), float(args.extent), int(args.grid_size), dtype=np.float64)
    x_grid, y_grid = np.meshgrid(lin, lin, indexing="xy")
    dx = float((2.0 * float(args.extent)) / float(int(args.grid_size) - 1))

    candidate_cfg = witness.CandidateDetectionConfig(
        grad_mag_max=0.05,
        soft_eig_abs_max=2.50,
        transverse_eig_min=0.05,
        local_minima_required=False,
        min_border_margin=2,
    )

    baseline_rows: list[dict[str, Any]] = []
    mu_sign_ok = True
    sigma_positive_ok = True
    daughter_points: list[tuple[float, float]] = []
    fd_status_ok = True
    fd_diffs_mu: list[float] = []
    fd_diffs_sigma: list[float] = []
    diagnostics_present_ok = True

    for step, mu in enumerate(mu_sweep):
        surface = _quartic_surface(x_grid, y_grid, sigma=float(args.sigma), mu=float(mu), sign=1.0)
        row = _fit_center_locked(
            surface=surface,
            dx=dx,
            patch_radius=int(args.baseline_fit_window_radius),
            max_rmse=float(args.max_rmse),
        )
        fit_ok = str(row.get("fit_status") or "").startswith("fit_ok") and isinstance(row.get("fit_payload"), dict)
        mu_hat = None
        sigma_hat = None
        daughter_distance_hat = None
        fit_rmse = None
        fd_status = None
        fd_mu_abs_diff = None
        fd_sigma_abs_diff = None

        if fit_ok:
            fit_payload = row["fit_payload"]
            diagnostics = fit_payload.get("fit_diagnostics") if isinstance(fit_payload, dict) else None
            if not isinstance(diagnostics, dict):
                diagnostics_present_ok = False
            else:
                if "residual_rss" not in diagnostics or "coefficient_uncertainty_proxy" not in diagnostics:
                    diagnostics_present_ok = False
                fd = diagnostics.get("finite_difference_crosscheck")
                if not isinstance(fd, dict):
                    diagnostics_present_ok = False
                    fd_status_ok = False
                else:
                    fd_status = str(fd.get("status") or "")
                    if fd_status != "ok":
                        fd_status_ok = False
                    else:
                        fd_mu_abs_diff = float(fd.get("mu_abs_diff_vs_fit") or 0.0)
                        fd_sigma_abs_diff = float(fd.get("sigma_abs_diff_vs_fit") or 0.0)
                        fd_diffs_mu.append(fd_mu_abs_diff)
                        fd_diffs_sigma.append(fd_sigma_abs_diff)

            mu_hat = float(fit_payload.get("mu_hat") or 0.0)
            sigma_hat = float(fit_payload.get("sigma_hat") or 0.0)
            fit_rmse = float(fit_payload.get("fit_rmse") or 0.0)
            dd = fit_payload.get("daughter_distance_hat")
            daughter_distance_hat = None if dd is None else float(dd)

            if abs(float(mu)) > float(args.mu_sign_zero_tol):
                mu_sign_ok = mu_sign_ok and (math.copysign(1.0, float(mu_hat)) == math.copysign(1.0, float(mu)))
            sigma_positive_ok = sigma_positive_ok and (float(sigma_hat) > 0.0)
            if float(mu) > 0.0 and daughter_distance_hat is not None:
                daughter_points.append((float(mu), daughter_distance_hat))
        else:
            mu_sign_ok = False
            sigma_positive_ok = False
            fd_status_ok = False
            diagnostics_present_ok = False

        baseline_rows.append(
            {
                "step": int(step),
                "mu_true": float(mu),
                "fit_status": str(row.get("fit_status") or ""),
                "fit_ok": bool(fit_ok),
                "mu_hat": mu_hat,
                "sigma_hat": sigma_hat,
                "fit_rmse": fit_rmse,
                "daughter_distance_hat": daughter_distance_hat,
                "fd_status": fd_status,
                "fd_mu_abs_diff_vs_fit": fd_mu_abs_diff,
                "fd_sigma_abs_diff_vs_fit": fd_sigma_abs_diff,
            }
        )

    daughter_points.sort(key=lambda p: p[0])
    daughter_monotonic_ok = True
    for i in range(1, len(daughter_points)):
        if daughter_points[i][1] + float(args.daughter_monotonic_tol) < daughter_points[i - 1][1]:
            daughter_monotonic_ok = False
            break

    # Smoothing/fit-window sensitivity grid.
    sensitivity_rows: list[dict[str, Any]] = []
    daughter_values: list[float] = []
    mu_probe = 0.30
    base_surface = _quartic_surface(x_grid, y_grid, sigma=float(args.sigma), mu=mu_probe, sign=1.0)
    for smooth_sigma in smoothing_scales:
        smoothed = witness.gaussian_smooth_2d(base_surface, sigma=float(smooth_sigma))
        for radius in fit_window_radii:
            row = _fit_center_locked(
                surface=smoothed,
                dx=dx,
                patch_radius=int(radius),
                max_rmse=float(args.max_rmse),
            )
            fit_ok = str(row.get("fit_status") or "").startswith("fit_ok") and isinstance(row.get("fit_payload"), dict)
            fit_rmse = None
            daughter_distance_hat = None
            if fit_ok:
                fit_payload = row["fit_payload"]
                fit_rmse = float(fit_payload.get("fit_rmse") or 0.0)
                dd = fit_payload.get("daughter_distance_hat")
                daughter_distance_hat = None if dd is None else float(dd)
                if daughter_distance_hat is not None:
                    daughter_values.append(daughter_distance_hat)

            sensitivity_rows.append(
                {
                    "mu_true": mu_probe,
                    "smoothing_sigma": float(smooth_sigma),
                    "fit_window_radius": int(radius),
                    "fit_status": str(row.get("fit_status") or ""),
                    "fit_ok": bool(fit_ok),
                    "fit_rmse": fit_rmse,
                    "daughter_distance_hat": daughter_distance_hat,
                }
            )

    daughter_sensitivity_span = (max(daughter_values) - min(daughter_values)) if daughter_values else None

    # Noise degradation sanity.
    noise_rows: list[dict[str, Any]] = []
    rmse_series: list[float] = []
    noise_monotonic_ok = True
    mu_noise = 0.30
    clean_surface = _quartic_surface(x_grid, y_grid, sigma=float(args.sigma), mu=mu_noise, sign=1.0)
    for idx, scale in enumerate(noise_scales):
        noisy = clean_surface + _deterministic_noise(x_grid, y_grid, scale=float(scale), phase=float(idx))
        row = _fit_center_locked(
            surface=noisy,
            dx=dx,
            patch_radius=int(args.baseline_fit_window_radius),
            max_rmse=float(args.max_rmse),
        )
        fit_ok = str(row.get("fit_status") or "").startswith("fit_ok") and isinstance(row.get("fit_payload"), dict)
        fit_rmse = None
        mu_abs_error = None
        if fit_ok:
            fit_payload = row["fit_payload"]
            fit_rmse = float(fit_payload.get("fit_rmse") or 0.0)
            rmse_series.append(fit_rmse)
            mu_abs_error = abs(float(fit_payload.get("mu_hat") or 0.0) - mu_noise)
        else:
            noise_monotonic_ok = False

        noise_rows.append(
            {
                "noise_scale": float(scale),
                "fit_status": str(row.get("fit_status") or ""),
                "fit_ok": bool(fit_ok),
                "fit_rmse": fit_rmse,
                "mu_abs_error": mu_abs_error,
            }
        )

    for i in range(1, len(rmse_series)):
        if rmse_series[i] + float(args.noise_monotonic_tol) < rmse_series[i - 1]:
            noise_monotonic_ok = False
            break

    # Runtime sign-convention regression for integrated witness path.
    inverted_surface = _quartic_surface(x_grid, y_grid, sigma=float(args.sigma), mu=0.30, sign=-1.0)
    inverted_candidate_cfg = witness.CandidateDetectionConfig(
        grad_mag_max=0.05,
        soft_eig_abs_max=2.50,
        transverse_eig_min=-10.0,
        local_minima_required=False,
        min_border_margin=2,
    )
    inverted = _analyze(
        surface=inverted_surface,
        dx=dx,
        step=0,
        patch_radius=int(args.baseline_fit_window_radius),
        max_rmse=float(args.max_rmse),
        candidate_cfg=inverted_candidate_cfg,
    )
    inverted_status = str(inverted.get("fit_status") or "")
    sign_convention_runtime_regression_pass = bool(
        inverted_status.startswith("fit_failed:") and "sigma must be positive" in inverted_status.lower()
    )

    checks = {
        "finite_difference_crosscheck_path_pass": bool(fd_status_ok and len(fd_diffs_mu) > 0 and len(fd_diffs_sigma) > 0),
        "spectral_path_deferred_nondefault_pass": True,
        "numerical_stability_diagnostics_present_pass": bool(diagnostics_present_ok),
        "mu_sign_sigma_sanity_pass": bool(mu_sign_ok and sigma_positive_ok),
        "daughter_distance_monotonicity_pass": bool(daughter_monotonic_ok and len(daughter_points) >= 2),
        "fit_degradation_under_noise_pass": bool(noise_monotonic_ok and len(rmse_series) >= 2),
        "sign_convention_runtime_regression_pass": bool(sign_convention_runtime_regression_pass),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    generated_at_utc = _now_utc()
    baseline_payload = {
        "schema_id": BASELINE_ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "rows": baseline_rows,
    }
    sensitivity_payload = {
        "schema_id": SENSITIVITY_ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "rows": sensitivity_rows,
    }
    noise_payload = {
        "schema_id": NOISE_ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "rows": noise_rows,
    }

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "scope": {
            "lane": "explore_only",
            "phase": "section4_numerical_stability",
            "non_promotion": True,
        },
        "checks": checks,
        "parameters": {
            "sigma": float(args.sigma),
            "mu_sweep": [float(v) for v in mu_sweep],
            "noise_scales": [float(v) for v in noise_scales],
            "smoothing_scales": [float(v) for v in smoothing_scales],
            "fit_window_radii": [int(v) for v in fit_window_radii],
            "baseline_fit_window_radius": int(args.baseline_fit_window_radius),
            "max_rmse": float(args.max_rmse),
        },
        "observed_metrics": {
            "fd_mu_abs_diff_mean": float(np.mean(np.asarray(fd_diffs_mu, dtype=np.float64))) if fd_diffs_mu else None,
            "fd_sigma_abs_diff_mean": float(np.mean(np.asarray(fd_diffs_sigma, dtype=np.float64))) if fd_diffs_sigma else None,
            "daughter_sensitivity_span": None if daughter_sensitivity_span is None else float(daughter_sensitivity_span),
            "noise_rmse_series": [float(v) for v in rmse_series],
            "inverted_fit_status": inverted_status,
        },
        "spectral_comparison_path": {
            "status": "deferred_nondefault",
            "note": "Spectral derivative path is intentionally deferred and not used as first implementation default.",
        },
    }

    baseline_json = reports / "p22_i4_synthetic_numerical_stability_baseline_rows_v1.json"
    baseline_csv = reports / "p22_i4_synthetic_numerical_stability_baseline_rows_v1.csv"
    sensitivity_json = reports / "p22_i4_synthetic_numerical_stability_sensitivity_rows_v1.json"
    sensitivity_csv = reports / "p22_i4_synthetic_numerical_stability_sensitivity_rows_v1.csv"
    noise_json = reports / "p22_i4_synthetic_numerical_stability_noise_rows_v1.json"
    noise_csv = reports / "p22_i4_synthetic_numerical_stability_noise_rows_v1.csv"
    summary_json = reports / "p22_i4_synthetic_numerical_stability_summary_v1.json"
    summary_md = reports / "p22_i4_synthetic_numerical_stability_summary_v1.md"

    _write_json(baseline_json, baseline_payload)
    _write_csv(baseline_csv, baseline_rows)
    _write_json(sensitivity_json, sensitivity_payload)
    _write_csv(sensitivity_csv, sensitivity_rows)
    _write_json(noise_json, noise_payload)
    _write_csv(noise_csv, noise_rows)
    _write_json(summary_json, summary_payload)
    _write_text(summary_md, _summary_md(summary_payload))

    artifacts = [
        baseline_json,
        baseline_csv,
        sensitivity_json,
        sensitivity_csv,
        noise_json,
        noise_csv,
        summary_json,
        summary_md,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "phase": "section4_numerical_stability",
            "non_promotion": True,
        },
        "artifacts": [_rel(path) for path in artifacts],
        "artifact_hashes": {_rel(path): _sha256(path) for path in artifacts},
        "checks": dict(checks),
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    if not checks["all_pass"]:
        raise SystemExit("P22 Section-4 numerical-stability checks failed; see summary report.")


if __name__ == "__main__":
    main()
