#!/usr/bin/env python3
"""Core utilities for P22 Phase-B normal-form witness observability."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class CandidateDetectionConfig:
    grad_mag_max: float = 0.020
    soft_eig_abs_max: float = 0.080
    transverse_eig_min: float = 0.10
    local_minima_required: bool = True
    min_border_margin: int = 2


@dataclass(frozen=True)
class QuarticFitConfig:
    patch_radius: int = 6
    min_points: int = 40
    max_rmse: float = 0.05
    sigma_positive_required: bool = True
    finite_difference_crosscheck_enabled: bool = True
    fd_step_scale: float = 1.0


@dataclass(frozen=True)
class PersistenceConfig:
    max_step_link_distance_px: float = 4.0
    soft_direction_alignment_min_abs: float = 0.80


def gaussian_smooth_2d(surface: np.ndarray, *, sigma: float) -> np.ndarray:
    if sigma <= 0.0:
        return np.asarray(surface, dtype=np.float64)
    s = np.asarray(surface, dtype=np.float64)
    radius = max(1, int(math.ceil(3.0 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=np.float64)
    k = np.exp(-(x**2) / (2.0 * sigma * sigma))
    k = k / np.sum(k)

    tmp = np.pad(s, ((0, 0), (radius, radius)), mode="reflect")
    out_x = np.zeros_like(s, dtype=np.float64)
    for row in range(s.shape[0]):
        out_x[row, :] = np.convolve(tmp[row, :], k, mode="valid")

    tmp2 = np.pad(out_x, ((radius, radius), (0, 0)), mode="reflect")
    out = np.zeros_like(s, dtype=np.float64)
    for col in range(s.shape[1]):
        out[:, col] = np.convolve(tmp2[:, col], k, mode="valid")
    return out


def _is_local_minimum(surface: np.ndarray, y: int, x: int) -> bool:
    c = float(surface[y, x])
    patch = surface[y - 1 : y + 2, x - 1 : x + 2]
    if patch.shape != (3, 3):
        return False
    if not np.all(c <= patch):
        return False
    # Avoid flat-grid artifacts: require strict inequality vs at least one neighbor.
    return bool(np.any(c < patch))


def _hessian_at(surface: np.ndarray, *, y: int, x: int, dx: float = 1.0) -> np.ndarray:
    s = surface
    d2xx = (float(s[y, x + 1]) - 2.0 * float(s[y, x]) + float(s[y, x - 1])) / (dx * dx)
    d2yy = (float(s[y + 1, x]) - 2.0 * float(s[y, x]) + float(s[y - 1, x])) / (dx * dx)
    d2xy = (
        float(s[y + 1, x + 1])
        - float(s[y + 1, x - 1])
        - float(s[y - 1, x + 1])
        + float(s[y - 1, x - 1])
    ) / (4.0 * dx * dx)
    return np.array([[d2xx, d2xy], [d2xy, d2yy]], dtype=np.float64)


def _sample_bilinear(surface: np.ndarray, *, x: float, y: float) -> float:
    h, w = surface.shape
    if x < 0.0 or y < 0.0 or x > float(w - 1) or y > float(h - 1):
        raise ValueError("Bilinear sample out of bounds.")
    x0 = int(math.floor(x))
    y0 = int(math.floor(y))
    x1 = min(x0 + 1, w - 1)
    y1 = min(y0 + 1, h - 1)
    tx = float(x - float(x0))
    ty = float(y - float(y0))
    v00 = float(surface[y0, x0])
    v10 = float(surface[y0, x1])
    v01 = float(surface[y1, x0])
    v11 = float(surface[y1, x1])
    v0 = ((1.0 - tx) * v00) + (tx * v10)
    v1 = ((1.0 - tx) * v01) + (tx * v11)
    return float(((1.0 - ty) * v0) + (ty * v1))


def _finite_difference_crosscheck(
    *,
    surface: np.ndarray,
    x0: int,
    y0: int,
    soft_dir_x: float,
    soft_dir_y: float,
    dx: float,
    fit_mu_hat: float,
    fit_sigma_hat: float,
    fit_daughter_distance_hat: float | None,
    fd_step_scale: float,
) -> dict[str, Any]:
    if fd_step_scale <= 0.0:
        return {
            "status": "fd_unavailable_invalid_step_scale",
            "fd_step_scale": float(fd_step_scale),
        }
    e1 = np.array([float(soft_dir_x), float(soft_dir_y)], dtype=np.float64)
    n = float(np.linalg.norm(e1))
    if n <= 0.0:
        return {
            "status": "fd_unavailable_invalid_soft_direction",
            "fd_step_scale": float(fd_step_scale),
        }
    e1 = e1 / n
    s = float(fd_step_scale)
    p2 = (float(x0) + (2.0 * s * e1[0]), float(y0) + (2.0 * s * e1[1]))
    p1 = (float(x0) + (1.0 * s * e1[0]), float(y0) + (1.0 * s * e1[1]))
    p0 = (float(x0), float(y0))
    m1 = (float(x0) - (1.0 * s * e1[0]), float(y0) - (1.0 * s * e1[1]))
    m2 = (float(x0) - (2.0 * s * e1[0]), float(y0) - (2.0 * s * e1[1]))
    try:
        f2 = _sample_bilinear(surface, x=p2[0], y=p2[1])
        f1 = _sample_bilinear(surface, x=p1[0], y=p1[1])
        f0 = _sample_bilinear(surface, x=p0[0], y=p0[1])
        fm1 = _sample_bilinear(surface, x=m1[0], y=m1[1])
        fm2 = _sample_bilinear(surface, x=m2[0], y=m2[1])
    except ValueError:
        return {
            "status": "fd_unavailable_out_of_bounds",
            "fd_step_scale": float(fd_step_scale),
        }

    h = float(dx * s)
    if h <= 0.0:
        return {
            "status": "fd_unavailable_invalid_dx",
            "fd_step_scale": float(fd_step_scale),
        }
    d2 = ((-f2) + (16.0 * f1) - (30.0 * f0) + (16.0 * fm1) - fm2) / (12.0 * h * h)
    d4 = (fm2 - (4.0 * fm1) + (6.0 * f0) - (4.0 * f1) + f2) / (h**4)
    mu_hat_fd = float(-0.5 * d2)
    sigma_hat_fd = float(d4 / 24.0)

    daughter_distance_hat_fd = None
    if mu_hat_fd > 0.0 and sigma_hat_fd > 0.0:
        daughter_distance_hat_fd = float(math.sqrt(mu_hat_fd / (2.0 * sigma_hat_fd)))

    out = {
        "status": "ok",
        "fd_step_scale": float(fd_step_scale),
        "mu_hat_fd": mu_hat_fd,
        "sigma_hat_fd": sigma_hat_fd,
        "mu_abs_diff_vs_fit": float(abs(mu_hat_fd - float(fit_mu_hat))),
        "sigma_abs_diff_vs_fit": float(abs(sigma_hat_fd - float(fit_sigma_hat))),
        "daughter_distance_hat_fd": daughter_distance_hat_fd,
    }
    if daughter_distance_hat_fd is not None and fit_daughter_distance_hat is not None:
        out["daughter_distance_abs_diff_vs_fit"] = float(abs(daughter_distance_hat_fd - fit_daughter_distance_hat))
    else:
        out["daughter_distance_abs_diff_vs_fit"] = None
    return out


def detect_critical_candidates(
    surface: np.ndarray,
    *,
    cfg: CandidateDetectionConfig,
    dx: float = 1.0,
) -> list[dict[str, Any]]:
    s = np.asarray(surface, dtype=np.float64)
    gy, gx = np.gradient(s, dx)
    grad_mag = np.sqrt(gx * gx + gy * gy)
    out: list[dict[str, Any]] = []
    h, w = s.shape
    m = max(int(cfg.min_border_margin), 2)
    for y in range(m, h - m):
        for x in range(m, w - m):
            if cfg.local_minima_required and not _is_local_minimum(s, y, x):
                continue
            gm = float(grad_mag[y, x])
            if gm > float(cfg.grad_mag_max):
                continue
            hess = _hessian_at(s, y=y, x=x, dx=dx)
            eigvals, eigvecs = np.linalg.eigh(hess)
            i_soft = int(np.argmin(np.abs(eigvals)))
            soft = float(eigvals[i_soft])
            transverse = float(eigvals[1 - i_soft])
            if abs(soft) > float(cfg.soft_eig_abs_max):
                continue
            if transverse < float(cfg.transverse_eig_min):
                continue
            e1 = eigvecs[:, i_soft]
            e1 = e1 / np.linalg.norm(e1)
            out.append(
                {
                    "x": int(x),
                    "y": int(y),
                    "value": float(s[y, x]),
                    "grad_mag": gm,
                    "soft_eig": soft,
                    "transverse_eig": transverse,
                    # Hessian is ordered as [x, y], so eigenvector components map directly.
                    "soft_dir_x": float(e1[0]),
                    "soft_dir_y": float(e1[1]),
                }
            )
    # Rank deterministic: strongest near-critical first.
    out.sort(key=lambda r: (abs(float(r["soft_eig"])), float(r["grad_mag"]), float(r["value"])))
    return out


def _fit_local_quartic_uv(
    *,
    surface: np.ndarray,
    x0: int,
    y0: int,
    soft_dir_x: float,
    soft_dir_y: float,
    cfg: QuarticFitConfig,
    dx: float = 1.0,
) -> dict[str, Any]:
    r = int(cfg.patch_radius)
    if r < 2:
        raise ValueError("patch_radius must be >= 2")
    h, w = surface.shape
    x_lo = max(0, x0 - r)
    x_hi = min(w, x0 + r + 1)
    y_lo = max(0, y0 - r)
    y_hi = min(h, y0 + r + 1)

    e1 = np.array([float(soft_dir_x), float(soft_dir_y)], dtype=np.float64)
    n = np.linalg.norm(e1)
    if n <= 0.0:
        raise ValueError("Soft direction norm is zero.")
    e1 = e1 / n
    e2 = np.array([-e1[1], e1[0]], dtype=np.float64)

    rows: list[list[float]] = []
    zvals: list[float] = []
    for yy in range(y_lo, y_hi):
        for xx in range(x_lo, x_hi):
            dpx = float(xx - x0) * dx
            dpy = float(yy - y0) * dx
            u = dpx * e1[0] + dpy * e1[1]
            v = dpx * e2[0] + dpy * e2[1]
            rows.append(
                [
                    1.0,
                    u,
                    v,
                    u * u,
                    u * v,
                    v * v,
                    u**3,
                    (u * u) * v,
                    u * (v * v),
                    v**3,
                    u**4,
                    (u**3) * v,
                    (u * u) * (v * v),
                    u * (v**3),
                    v**4,
                ]
            )
            zvals.append(float(surface[yy, xx]))

    if len(rows) < int(cfg.min_points):
        raise ValueError(f"Insufficient patch points for fit: {len(rows)} < {int(cfg.min_points)}")
    A = np.asarray(rows, dtype=np.float64)
    z = np.asarray(zvals, dtype=np.float64)
    coef, *_ = np.linalg.lstsq(A, z, rcond=None)
    residual = z - (A @ coef)
    rmse = float(np.sqrt(np.mean(residual * residual)))
    if rmse > float(cfg.max_rmse):
        raise ValueError(f"Fit RMSE too large: {rmse:.6g} > {float(cfg.max_rmse):.6g}")
    rss = float(np.sum(residual * residual))
    dof = max(1, int(A.shape[0] - A.shape[1]))
    resid_var = float(rss / float(dof))
    gram = A.T @ A
    gram_cond = float(np.linalg.cond(gram))
    if not math.isfinite(gram_cond):
        gram_cond = None
    cov = np.linalg.pinv(gram) * resid_var
    std_err = np.sqrt(np.maximum(np.diag(cov), 0.0))

    names = (
        "c0",
        "u",
        "v",
        "u2",
        "uv",
        "v2",
        "u3",
        "u2v",
        "uv2",
        "v3",
        "u4",
        "u3v",
        "u2v2",
        "uv3",
        "v4",
    )
    c = {name: float(vv) for name, vv in zip(names, coef)}
    # For C(u, v) = ... + c_u2 * u^2 + ..., local normal-form convention uses mu = -c_u2.
    mu_hat = -c["u2"]
    sigma_hat = c["u4"]
    if bool(cfg.sigma_positive_required) and sigma_hat <= 0.0:
        raise ValueError(f"Sigma must be positive under current fit policy, observed={sigma_hat:.6g}")

    daughter_distance = None
    daughters: list[dict[str, float]] = []
    if mu_hat > 0.0 and sigma_hat > 0.0:
        daughter_distance = float(math.sqrt(mu_hat / (2.0 * sigma_hat)))
        for sgn in (-1.0, 1.0):
            px = float(x0) + (sgn * daughter_distance * e1[0] / dx)
            py = float(y0) + (sgn * daughter_distance * e1[1] / dx)
            daughters.append({"x": px, "y": py})

    i_u2 = names.index("u2")
    i_u4 = names.index("u4")
    u2_std = float(std_err[i_u2])
    u4_std = float(std_err[i_u4])
    mu_std_proxy = float(0.5 * u2_std)
    sigma_std_proxy = float(u4_std)

    fd_crosscheck = None
    if bool(cfg.finite_difference_crosscheck_enabled):
        fd_crosscheck = _finite_difference_crosscheck(
            surface=surface,
            x0=x0,
            y0=y0,
            soft_dir_x=float(e1[0]),
            soft_dir_y=float(e1[1]),
            dx=dx,
            fit_mu_hat=float(mu_hat),
            fit_sigma_hat=float(sigma_hat),
            fit_daughter_distance_hat=daughter_distance,
            fd_step_scale=float(cfg.fd_step_scale),
        )

    return {
        "fit_rmse": rmse,
        "mu_hat": float(mu_hat),
        "sigma_hat": float(sigma_hat),
        "daughter_distance_hat": daughter_distance,
        "predicted_daughters": daughters,
        "coefficients": c,
        "fit_diagnostics": {
            "residual_rss": rss,
            "residual_variance_proxy": resid_var,
            "gram_condition_number": gram_cond,
            "coefficient_uncertainty_proxy": {
                "u2_std_err": u2_std,
                "u4_std_err": u4_std,
                "mu_std_proxy": mu_std_proxy,
                "sigma_std_proxy": sigma_std_proxy,
                "mu_signal_to_noise_proxy": float(abs(mu_hat) / (mu_std_proxy + 1e-12)),
                "sigma_signal_to_noise_proxy": float(abs(sigma_hat) / (sigma_std_proxy + 1e-12)),
            },
            "finite_difference_crosscheck": fd_crosscheck,
        },
    }


def analyze_surface_step(
    *,
    surface: np.ndarray,
    step: int,
    candidate_cfg: CandidateDetectionConfig,
    fit_cfg: QuarticFitConfig,
    dx: float = 1.0,
) -> dict[str, Any]:
    candidates = detect_critical_candidates(surface, cfg=candidate_cfg, dx=dx)
    best = candidates[0] if candidates else None
    fit_payload: dict[str, Any] | None = None
    fit_status = "not_attempted_no_candidate"
    if best is not None:
        try:
            fit_payload = _fit_local_quartic_uv(
                surface=surface,
                x0=int(best["x"]),
                y0=int(best["y"]),
                soft_dir_x=float(best["soft_dir_x"]),
                soft_dir_y=float(best["soft_dir_y"]),
                cfg=fit_cfg,
                dx=dx,
            )
            fit_status = "fit_ok"
        except Exception as exc:  # noqa: BLE001
            fit_status = f"fit_failed:{exc}"
    return {
        "step": int(step),
        "candidate_count": len(candidates),
        "best_candidate": best,
        "fit_status": fit_status,
        "fit_payload": fit_payload,
        "all_candidates": candidates,
    }


def evaluate_temporal_persistence(
    rows: list[dict[str, Any]],
    *,
    cfg: PersistenceConfig,
) -> dict[str, Any]:
    if not rows:
        return {
            "candidate_present_fraction": 0.0,
            "fit_ok_fraction": 0.0,
            "mu_positive_fraction": 0.0,
            "soft_direction_stability_fraction": 0.0,
            "position_link_fraction": 0.0,
            "persistence_score": 0.0,
        }
    n = float(len(rows))
    present = sum(1 for r in rows if isinstance(r.get("best_candidate"), dict))
    fit_ok = sum(1 for r in rows if str(r.get("fit_status") or "").startswith("fit_ok"))
    mu_positive = sum(
        1
        for r in rows
        if isinstance(r.get("fit_payload"), dict) and float((r["fit_payload"] or {}).get("mu_hat") or 0.0) > 0.0
    )

    align_checks = 0
    align_pass = 0
    pos_checks = 0
    pos_pass = 0
    prev = None
    for row in rows:
        cur = row.get("best_candidate")
        if not isinstance(cur, dict):
            prev = None
            continue
        if isinstance(prev, dict):
            dot = (
                float(cur.get("soft_dir_x") or 0.0) * float(prev.get("soft_dir_x") or 0.0)
                + float(cur.get("soft_dir_y") or 0.0) * float(prev.get("soft_dir_y") or 0.0)
            )
            align_checks += 1
            if abs(dot) >= float(cfg.soft_direction_alignment_min_abs):
                align_pass += 1

            dx = float(cur.get("x") or 0.0) - float(prev.get("x") or 0.0)
            dy = float(cur.get("y") or 0.0) - float(prev.get("y") or 0.0)
            d = math.sqrt(dx * dx + dy * dy)
            pos_checks += 1
            if d <= float(cfg.max_step_link_distance_px):
                pos_pass += 1
        prev = cur

    out = {
        "candidate_present_fraction": float(present / n),
        "fit_ok_fraction": float(fit_ok / n),
        "mu_positive_fraction": float(mu_positive / n),
        "soft_direction_stability_fraction": float(align_pass / align_checks) if align_checks > 0 else 0.0,
        "position_link_fraction": float(pos_pass / pos_checks) if pos_checks > 0 else 0.0,
    }
    out["persistence_score"] = float(
        out["candidate_present_fraction"]
        * out["fit_ok_fraction"]
        * max(out["soft_direction_stability_fraction"], 1e-9)
        * max(out["position_link_fraction"], 1e-9)
    )
    return out


def compare_two_surfaces(
    auth_rows: list[dict[str, Any]],
    comp_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    if len(auth_rows) != len(comp_rows):
        raise ValueError("Authoritative/comparison row count mismatch.")
    n = len(auth_rows)
    if n == 0:
        return {
            "step_count": 0,
            "candidate_count_diff_mean_abs": 0.0,
            "mu_sign_mismatch_fraction": 0.0,
            "best_candidate_distance_mean_px": None,
            "daughter_distance_diff_mean_abs": None,
            "disagreement_rows": [],
        }

    count_diffs: list[float] = []
    mu_sign_mismatch = 0
    pos_dists: list[float] = []
    daughter_diffs: list[float] = []
    disagreement_rows: list[dict[str, Any]] = []

    for a, b in zip(auth_rows, comp_rows):
        step = int(a["step"])
        ca = int(a.get("candidate_count") or 0)
        cb = int(b.get("candidate_count") or 0)
        count_diffs.append(abs(float(ca - cb)))

        a_mu = None
        b_mu = None
        if isinstance(a.get("fit_payload"), dict):
            a_mu = float((a["fit_payload"] or {}).get("mu_hat") or 0.0)
        if isinstance(b.get("fit_payload"), dict):
            b_mu = float((b["fit_payload"] or {}).get("mu_hat") or 0.0)
        if a_mu is not None and b_mu is not None:
            if math.copysign(1.0, a_mu) != math.copysign(1.0, b_mu):
                mu_sign_mismatch += 1

        a_best = a.get("best_candidate")
        b_best = b.get("best_candidate")
        d_pos = None
        if isinstance(a_best, dict) and isinstance(b_best, dict):
            dx = float(a_best.get("x") or 0.0) - float(b_best.get("x") or 0.0)
            dy = float(a_best.get("y") or 0.0) - float(b_best.get("y") or 0.0)
            d_pos = math.sqrt(dx * dx + dy * dy)
            pos_dists.append(float(d_pos))

        a_dd = None
        b_dd = None
        if isinstance(a.get("fit_payload"), dict):
            a_dd = (a["fit_payload"] or {}).get("daughter_distance_hat")
        if isinstance(b.get("fit_payload"), dict):
            b_dd = (b["fit_payload"] or {}).get("daughter_distance_hat")
        d_dd = None
        if isinstance(a_dd, (int, float)) and isinstance(b_dd, (int, float)):
            d_dd = abs(float(a_dd) - float(b_dd))
            daughter_diffs.append(float(d_dd))

        disagreement_rows.append(
            {
                "step": step,
                "candidate_count_auth": ca,
                "candidate_count_comp": cb,
                "best_candidate_distance_px": d_pos,
                "mu_sign_auth": None if a_mu is None else int(math.copysign(1.0, a_mu)),
                "mu_sign_comp": None if b_mu is None else int(math.copysign(1.0, b_mu)),
                "daughter_distance_abs_diff": d_dd,
            }
        )

    return {
        "step_count": n,
        "candidate_count_diff_mean_abs": float(np.mean(np.asarray(count_diffs, dtype=np.float64))),
        "mu_sign_mismatch_fraction": float(mu_sign_mismatch / float(n)),
        "best_candidate_distance_mean_px": float(np.mean(np.asarray(pos_dists, dtype=np.float64)))
        if pos_dists
        else None,
        "daughter_distance_diff_mean_abs": float(np.mean(np.asarray(daughter_diffs, dtype=np.float64)))
        if daughter_diffs
        else None,
        "disagreement_rows": disagreement_rows,
    }
