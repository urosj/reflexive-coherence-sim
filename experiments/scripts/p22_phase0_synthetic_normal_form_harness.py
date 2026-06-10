#!/usr/bin/env python3
"""Run P22 Phase-0 synthetic quartic normal-form sanity harness."""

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


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_phase0_synthetic_normal_form_sanity_v1"
SUMMARY_SCHEMA_ID = "p22_phase0_synthetic_normal_form_summary_v1"
ROWS_SCHEMA_ID = "p22_phase0_synthetic_normal_form_rows_v1"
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
        if not token:
            continue
        out.append(float(token))
    if not out:
        raise ValueError("Expected non-empty comma-separated float list.")
    return out


def _surface_values(x: np.ndarray, y: np.ndarray, *, sigma: float, mu: float, sign: float = 1.0) -> np.ndarray:
    return sign * (sigma * (y**4) - mu * (y**2) + (x**2))


def _fit_polynomial_patch(
    *,
    x_grid: np.ndarray,
    y_grid: np.ndarray,
    z_grid: np.ndarray,
    fit_window_radius: int,
) -> dict[str, float]:
    n = int(x_grid.shape[0])
    c = n // 2
    lo = max(0, c - fit_window_radius)
    hi = min(n, c + fit_window_radius + 1)
    xv = x_grid[lo:hi, lo:hi].reshape(-1)
    yv = y_grid[lo:hi, lo:hi].reshape(-1)
    zv = z_grid[lo:hi, lo:hi].reshape(-1)

    terms = np.column_stack(
        [
            np.ones_like(xv),
            xv,
            yv,
            xv**2,
            xv * yv,
            yv**2,
            xv**3,
            (xv**2) * yv,
            xv * (yv**2),
            yv**3,
            xv**4,
            (xv**3) * yv,
            (xv**2) * (yv**2),
            xv * (yv**3),
            yv**4,
        ]
    )
    coef, *_ = np.linalg.lstsq(terms, zv, rcond=None)
    names = (
        "c0",
        "x",
        "y",
        "x2",
        "xy",
        "y2",
        "x3",
        "x2y",
        "xy2",
        "y3",
        "x4",
        "x3y",
        "x2y2",
        "xy3",
        "y4",
    )
    return {name: float(value) for name, value in zip(names, coef)}


def _recover_witness_from_fit(coeffs: dict[str, float]) -> dict[str, Any]:
    d2_xx = 2.0 * float(coeffs["x2"])
    d2_yy = 2.0 * float(coeffs["y2"])
    d2_xy = float(coeffs["xy"])
    hessian = np.array([[d2_xx, d2_xy], [d2_xy, d2_yy]], dtype=np.float64)
    eigvals, eigvecs = np.linalg.eigh(hessian)
    soft_idx = int(np.argmin(np.abs(eigvals)))
    soft_vec = eigvecs[:, soft_idx]
    soft_vec = soft_vec / np.linalg.norm(soft_vec)
    soft_direction_alignment_abs = float(abs(np.dot(soft_vec, np.array([0.0, 1.0], dtype=np.float64))))

    mu_hat = -0.5 * d2_yy
    sigma_hat = float(coeffs["y4"])
    daughter_distance_hat = None
    if mu_hat > 0.0 and sigma_hat > 0.0:
        daughter_distance_hat = float(math.sqrt(mu_hat / (2.0 * sigma_hat)))

    return {
        "mu_hat": float(mu_hat),
        "sigma_hat": float(sigma_hat),
        "soft_direction_alignment_abs": soft_direction_alignment_abs,
        "daughter_distance_hat": daughter_distance_hat,
        "hessian_eigenvalues": [float(x) for x in eigvals.tolist()],
    }


def _expected_daughter_distance(*, sigma: float, mu: float) -> float | None:
    if mu <= 0.0:
        return None
    return float(math.sqrt(mu / (2.0 * sigma)))


def _expected_minima_count(mu: float) -> int:
    return 1 if mu <= 0.0 else 2


def _recovered_minima_count(*, mu_hat: float, sigma_hat: float) -> int:
    if sigma_hat <= 0.0:
        return 0
    return 1 if mu_hat <= 0.0 else 2


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Phase-0 Synthetic Normal-Form Sanity",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Core Checks",
        "",
        f"- `mu_sign_recovery_pass`: `{checks['mu_sign_recovery_pass']}`",
        f"- `sigma_positive_recovery_pass`: `{checks['sigma_positive_recovery_pass']}`",
        f"- `soft_direction_recovery_pass`: `{checks['soft_direction_recovery_pass']}`",
        f"- `daughter_prediction_tolerance_pass`: `{checks['daughter_prediction_tolerance_pass']}`",
        f"- `minima_transition_recovery_pass`: `{checks['minima_transition_recovery_pass']}`",
        f"- `sign_convention_guard_pass`: `{checks['sign_convention_guard_pass']}`",
        "",
        "## Tolerances",
        "",
        f"- `mu_abs_error_max`: `{payload['tolerances']['mu_abs_error_max']}`",
        f"- `sigma_abs_error_max`: `{payload['tolerances']['sigma_abs_error_max']}`",
        f"- `daughter_distance_abs_error_max`: `{payload['tolerances']['daughter_distance_abs_error_max']}`",
        f"- `soft_direction_alignment_min`: `{payload['tolerances']['soft_direction_alignment_min']}`",
        "",
    ]
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S009-e001-i1-phase0-synthetic-normal-form-2026-03-13-r1",
        help="Deterministic output root for Phase-0 synthetic sanity artifacts.",
    )
    parser.add_argument("--sigma", type=float, default=1.0, help="Ground-truth sigma > 0 for the quartic.")
    parser.add_argument(
        "--mu-values",
        default="-0.60,-0.30,-0.10,0.00,0.10,0.30,0.60",
        help="Comma-separated mu sequence for transition sweep.",
    )
    parser.add_argument("--grid-size", type=int, default=257, help="Odd grid size for centered fitting.")
    parser.add_argument("--extent", type=float, default=2.0, help="Spatial half-extent for synthetic grid.")
    parser.add_argument("--fit-window-radius", type=int, default=8, help="Patch radius (in pixels) for local fit.")
    parser.add_argument("--mu-abs-error-max", type=float, default=1e-8)
    parser.add_argument("--sigma-abs-error-max", type=float, default=1e-8)
    parser.add_argument("--daughter-distance-abs-error-max", type=float, default=1e-8)
    parser.add_argument("--soft-direction-alignment-min", type=float, default=0.999999)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    if args.sigma <= 0.0:
        raise ValueError("sigma must be > 0 for synthetic quartic sanity.")
    if args.grid_size < 33 or args.grid_size % 2 == 0:
        raise ValueError("grid-size must be odd and >= 33.")
    if args.fit_window_radius < 3:
        raise ValueError("fit-window-radius must be >= 3.")

    sigma_true = float(args.sigma)
    mu_values = _parse_float_csv(args.mu_values)

    lin = np.linspace(-float(args.extent), float(args.extent), int(args.grid_size), dtype=np.float64)
    x_grid, y_grid = np.meshgrid(lin, lin, indexing="xy")

    rows: list[dict[str, Any]] = []
    mu_errors: list[float] = []
    sigma_errors: list[float] = []
    daughter_errors: list[float] = []
    soft_alignments: list[float] = []
    minima_transition_ok = True

    for mu_true in mu_values:
        z = _surface_values(x_grid, y_grid, sigma=sigma_true, mu=float(mu_true), sign=1.0)
        coeffs = _fit_polynomial_patch(
            x_grid=x_grid,
            y_grid=y_grid,
            z_grid=z,
            fit_window_radius=int(args.fit_window_radius),
        )
        witness = _recover_witness_from_fit(coeffs)

        mu_hat = float(witness["mu_hat"])
        sigma_hat = float(witness["sigma_hat"])
        daughter_hat = witness["daughter_distance_hat"]
        daughter_true = _expected_daughter_distance(sigma=sigma_true, mu=float(mu_true))

        mu_abs_err = abs(mu_hat - float(mu_true))
        sigma_abs_err = abs(sigma_hat - sigma_true)
        mu_errors.append(mu_abs_err)
        sigma_errors.append(sigma_abs_err)
        soft_alignments.append(float(witness["soft_direction_alignment_abs"]))

        daughter_abs_err = None
        if daughter_true is not None and daughter_hat is not None:
            daughter_abs_err = abs(float(daughter_hat) - float(daughter_true))
            daughter_errors.append(daughter_abs_err)
        elif daughter_true is not None and daughter_hat is None:
            daughter_abs_err = float("inf")
            daughter_errors.append(daughter_abs_err)

        expected_minima = _expected_minima_count(float(mu_true))
        recovered_minima = _recovered_minima_count(mu_hat=mu_hat, sigma_hat=sigma_hat)
        minima_transition_ok = minima_transition_ok and (expected_minima == recovered_minima)

        rows.append(
            {
                "mu_true": float(mu_true),
                "sigma_true": sigma_true,
                "mu_hat": mu_hat,
                "sigma_hat": sigma_hat,
                "mu_sign_match": (math.copysign(1.0, mu_hat) == math.copysign(1.0, float(mu_true)))
                if abs(float(mu_true)) > 1e-12
                else abs(mu_hat) <= 1e-10,
                "sigma_positive": bool(sigma_hat > 0.0),
                "soft_direction_alignment_abs": float(witness["soft_direction_alignment_abs"]),
                "daughter_distance_true": daughter_true,
                "daughter_distance_hat": daughter_hat,
                "daughter_distance_abs_error": daughter_abs_err,
                "expected_minima_count": expected_minima,
                "recovered_minima_count": recovered_minima,
                "mu_abs_error": mu_abs_err,
                "sigma_abs_error": sigma_abs_err,
                "hessian_eig_0": float(witness["hessian_eigenvalues"][0]),
                "hessian_eig_1": float(witness["hessian_eigenvalues"][1]),
            }
        )

    # Sign-convention inversion control: fit -C and verify sigma flips sign / witness rejects minima interpretation.
    mu_probe = 0.30
    z_inv = _surface_values(x_grid, y_grid, sigma=sigma_true, mu=mu_probe, sign=-1.0)
    coeffs_inv = _fit_polynomial_patch(
        x_grid=x_grid,
        y_grid=y_grid,
        z_grid=z_inv,
        fit_window_radius=int(args.fit_window_radius),
    )
    witness_inv = _recover_witness_from_fit(coeffs_inv)
    sign_convention_guard_pass = bool(
        witness_inv["sigma_hat"] < 0.0 and witness_inv["mu_hat"] < 0.0 and witness_inv["daughter_distance_hat"] is None
    )

    mu_sign_pass = all(bool(r["mu_sign_match"]) for r in rows)
    sigma_positive_pass = all(bool(r["sigma_positive"]) for r in rows)
    soft_direction_pass = min(soft_alignments) >= float(args.soft_direction_alignment_min)
    daughter_pass = (
        max(daughter_errors) <= float(args.daughter_distance_abs_error_max)
        if daughter_errors
        else False
    )
    mu_abs_error_pass = max(mu_errors) <= float(args.mu_abs_error_max)
    sigma_abs_error_pass = max(sigma_errors) <= float(args.sigma_abs_error_max)

    checks = {
        "mu_sign_recovery_pass": bool(mu_sign_pass and mu_abs_error_pass),
        "sigma_positive_recovery_pass": bool(sigma_positive_pass and sigma_abs_error_pass),
        "soft_direction_recovery_pass": bool(soft_direction_pass),
        "daughter_prediction_tolerance_pass": bool(daughter_pass),
        "minima_transition_recovery_pass": bool(minima_transition_ok),
        "sign_convention_guard_pass": bool(sign_convention_guard_pass),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    generated_at_utc = _now_utc()
    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "rows": rows,
    }
    summary_payload: dict[str, Any] = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phase0_synthetic_sanity",
        },
        "synthetic_surface": {
            "formula": "C(x,y,t)=sigma*y^4-mu(t)*y^2+x^2",
            "sigma_true": sigma_true,
            "mu_values": [float(v) for v in mu_values],
            "grid_size": int(args.grid_size),
            "extent": float(args.extent),
            "fit_window_radius": int(args.fit_window_radius),
        },
        "checks": checks,
        "tolerances": {
            "mu_abs_error_max": float(args.mu_abs_error_max),
            "sigma_abs_error_max": float(args.sigma_abs_error_max),
            "daughter_distance_abs_error_max": float(args.daughter_distance_abs_error_max),
            "soft_direction_alignment_min": float(args.soft_direction_alignment_min),
        },
        "observed_metrics": {
            "mu_abs_error_max_observed": max(mu_errors),
            "sigma_abs_error_max_observed": max(sigma_errors),
            "daughter_distance_abs_error_max_observed": max(daughter_errors) if daughter_errors else None,
            "soft_direction_alignment_min_observed": min(soft_alignments),
            "sign_convention_probe": {
                "mu_probe": mu_probe,
                "mu_hat": float(witness_inv["mu_hat"]),
                "sigma_hat": float(witness_inv["sigma_hat"]),
                "daughter_distance_hat": witness_inv["daughter_distance_hat"],
            },
        },
        "rows_count": len(rows),
    }

    rows_json = reports / "p22_phase0_synthetic_normal_form_rows_v1.json"
    rows_csv = reports / "p22_phase0_synthetic_normal_form_rows_v1.csv"
    summary_json = reports / "p22_phase0_synthetic_normal_form_summary_v1.json"
    summary_md = reports / "p22_phase0_synthetic_normal_form_summary_v1.md"

    _write_json(rows_json, rows_payload)
    _write_csv(rows_csv, rows)
    _write_json(summary_json, summary_payload)
    _write_text(summary_md, _summary_md(summary_payload))

    artifacts = [rows_json, rows_csv, summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "phase": "phase0_synthetic_sanity",
            "non_promotion": True,
        },
        "artifacts": [_rel(path) for path in artifacts],
        "artifact_hashes": {_rel(path): _sha256(path) for path in artifacts},
        "checks": dict(checks),
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    if not checks["all_pass"]:
        raise SystemExit("Phase-0 synthetic sanity failed; see summary report.")


if __name__ == "__main__":
    main()
