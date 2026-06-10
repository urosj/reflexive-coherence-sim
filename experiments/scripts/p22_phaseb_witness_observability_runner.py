#!/usr/bin/env python3
"""Run P22 Phase-B normal-form witness observability on deterministic synthetic packet surfaces."""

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

import p22_guardrails as guardrails
import p22_normal_form_witness as witness


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_ID = "p22_phaseb_normal_form_observability_summary_v1"
AUTH_ROWS_SCHEMA_ID = "p22_phaseb_authoritative_per_step_rows_v1"
COMP_ROWS_SCHEMA_ID = "p22_phaseb_comparison_per_step_rows_v1"
PERSISTENCE_SCHEMA_ID = "p22_phaseb_temporal_persistence_report_v1"
DISAGREEMENT_SCHEMA_ID = "p22_phaseb_dual_surface_disagreement_v1"
DEBUG_SCHEMA_ID = "p22_phaseb_witness_debug_layers_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
POLICY_ID = "p22_phaseb_normal_form_witness_observability_policy_v1"
AUTHORITATIVE_SURFACE_POLICY_ID = "p22_authoritative_fitting_surface_lock_v1"
NORMAL_FORM_WITNESS_POLICY_ID = "p22_normal_form_witness_policy_v1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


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


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def _build_surface(
    *,
    x_grid: np.ndarray,
    y_grid: np.ndarray,
    mu: float,
    sigma: float,
    angle_rad: float,
    transverse_gain: float,
) -> np.ndarray:
    cos_t = math.cos(angle_rad)
    sin_t = math.sin(angle_rad)
    u = (x_grid * cos_t) + (y_grid * sin_t)
    v = (-x_grid * sin_t) + (y_grid * cos_t)
    return (sigma * (u**4)) - (mu * (u**2)) + (transverse_gain * (v**2))


def _make_step_surfaces(
    *,
    step: int,
    step_count: int,
    x_grid: np.ndarray,
    y_grid: np.ndarray,
    sigma: float,
    mu_start: float,
    mu_end: float,
    comparison_delta_scale: float,
    comparison_noise_scale: float,
) -> tuple[np.ndarray, np.ndarray]:
    frac = 0.0 if step_count <= 1 else float(step) / float(step_count - 1)
    mu = float(mu_start + ((mu_end - mu_start) * frac))
    angle = float((-0.15) + (0.30 * frac))

    auth = _build_surface(
        x_grid=x_grid,
        y_grid=y_grid,
        mu=mu,
        sigma=sigma,
        angle_rad=angle,
        transverse_gain=1.0,
    )

    comp = _build_surface(
        x_grid=x_grid,
        y_grid=y_grid,
        mu=(mu + (0.03 * math.sin(2.0 * math.pi * frac))),
        sigma=(sigma * (1.0 + (0.04 * math.cos(2.0 * math.pi * frac)))),
        angle_rad=(angle + 0.07),
        transverse_gain=1.0,
    )
    comp += comparison_delta_scale * (x_grid * y_grid)

    # Deterministic pseudo-noise texture; avoids RNG dependence while testing fit robustness.
    noise = comparison_noise_scale * (
        np.sin((step + 1) * x_grid * 1.7)
        + np.cos((step + 1) * y_grid * 1.3)
        + np.sin((step + 1) * (x_grid + y_grid) * 0.8)
    )
    comp += noise
    return auth, comp


def _flatten_step_row(
    *,
    step_row: dict[str, Any],
    row_schema_id: str,
    row_surface_name: str,
    row_surface_kind: str,
    authoritative_fitting_surface: str,
    packet_id: str,
) -> dict[str, Any]:
    best = step_row.get("best_candidate")
    fit_payload = step_row.get("fit_payload")

    out: dict[str, Any] = {
        "schema_id": row_schema_id,
        "policy_id": POLICY_ID,
        "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
        "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
        "authoritative_fitting_surface": authoritative_fitting_surface,
        "row_surface_name": row_surface_name,
        "row_surface_kind": row_surface_kind,
        "witness_non_promotion": True,
        "additive_only_fields": True,
        "packet_id": packet_id,
        "step": int(step_row["step"]),
        "candidate_count": int(step_row.get("candidate_count") or 0),
        "fit_status": str(step_row.get("fit_status") or ""),
        "best_candidate_x": None,
        "best_candidate_y": None,
        "best_candidate_grad_mag": None,
        "best_candidate_soft_eig": None,
        "best_candidate_transverse_eig": None,
        "best_candidate_soft_dir_x": None,
        "best_candidate_soft_dir_y": None,
        "fit_rmse": None,
        "mu_hat": None,
        "sigma_hat": None,
        "daughter_distance_hat": None,
        "predicted_daughter_count": 0,
    }

    if isinstance(best, dict):
        out["best_candidate_x"] = int(best.get("x") or 0)
        out["best_candidate_y"] = int(best.get("y") or 0)
        out["best_candidate_grad_mag"] = float(best.get("grad_mag") or 0.0)
        out["best_candidate_soft_eig"] = float(best.get("soft_eig") or 0.0)
        out["best_candidate_transverse_eig"] = float(best.get("transverse_eig") or 0.0)
        out["best_candidate_soft_dir_x"] = float(best.get("soft_dir_x") or 0.0)
        out["best_candidate_soft_dir_y"] = float(best.get("soft_dir_y") or 0.0)

    if isinstance(fit_payload, dict):
        out["fit_rmse"] = float(fit_payload.get("fit_rmse") or 0.0)
        out["mu_hat"] = float(fit_payload.get("mu_hat") or 0.0)
        out["sigma_hat"] = float(fit_payload.get("sigma_hat") or 0.0)
        dd = fit_payload.get("daughter_distance_hat")
        out["daughter_distance_hat"] = None if dd is None else float(dd)
        daughters = fit_payload.get("predicted_daughters")
        if isinstance(daughters, list):
            out["predicted_daughter_count"] = int(len(daughters))

    return out


def _step_rows_with_metadata(
    *,
    rows: list[dict[str, Any]],
    row_schema_id: str,
    row_surface_name: str,
    row_surface_kind: str,
    authoritative_fitting_surface: str,
    packet_id: str,
) -> list[dict[str, Any]]:
    return [
        _flatten_step_row(
            step_row=row,
            row_schema_id=row_schema_id,
            row_surface_name=row_surface_name,
            row_surface_kind=row_surface_kind,
            authoritative_fitting_surface=authoritative_fitting_surface,
            packet_id=packet_id,
        )
        for row in rows
    ]


def _build_debug_layers(
    *,
    auth_rows: list[dict[str, Any]],
    comp_rows: list[dict[str, Any]],
    auth_smoothed: list[np.ndarray],
    comp_smoothed: list[np.ndarray],
    authoritative_fitting_surface: str,
    comparison_surface: str,
) -> dict[str, Any]:
    layers: list[dict[str, Any]] = []
    for idx, (a, b) in enumerate(zip(auth_rows, comp_rows)):
        ab = a.get("best_candidate")
        bb = b.get("best_candidate")
        afit = a.get("fit_payload") if isinstance(a.get("fit_payload"), dict) else None
        bfit = b.get("fit_payload") if isinstance(b.get("fit_payload"), dict) else None
        layers.append(
            {
                "step": idx,
                "authoritative_fitting_surface": authoritative_fitting_surface,
                "comparison_surface": comparison_surface,
                "surface_ranges": {
                    "authoritative_min": float(np.min(auth_smoothed[idx])),
                    "authoritative_max": float(np.max(auth_smoothed[idx])),
                    "comparison_min": float(np.min(comp_smoothed[idx])),
                    "comparison_max": float(np.max(comp_smoothed[idx])),
                },
                "authoritative_overlay": {
                    "critical_candidate": None
                    if not isinstance(ab, dict)
                    else {
                        "x": int(ab.get("x") or 0),
                        "y": int(ab.get("y") or 0),
                        "soft_dir_x": float(ab.get("soft_dir_x") or 0.0),
                        "soft_dir_y": float(ab.get("soft_dir_y") or 0.0),
                    },
                    "predicted_daughters": [] if not afit else list(afit.get("predicted_daughters") or []),
                },
                "comparison_overlay": {
                    "critical_candidate": None
                    if not isinstance(bb, dict)
                    else {
                        "x": int(bb.get("x") or 0),
                        "y": int(bb.get("y") or 0),
                        "soft_dir_x": float(bb.get("soft_dir_x") or 0.0),
                        "soft_dir_y": float(bb.get("soft_dir_y") or 0.0),
                    },
                    "predicted_daughters": [] if not bfit else list(bfit.get("predicted_daughters") or []),
                },
            }
        )
    return {
        "schema_id": DEBUG_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
        "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
        "authoritative_fitting_surface": authoritative_fitting_surface,
        "comparison_surface": comparison_surface,
        "step_count": len(layers),
        "layers": layers,
    }


def _validate_row_metadata(
    *,
    rows: list[dict[str, Any]],
    authoritative_fitting_surface: str,
) -> None:
    required_keys = (
        "schema_id",
        "policy_id",
        "normal_form_witness_policy_id",
        "authoritative_fitting_surface_policy_id",
        "authoritative_fitting_surface",
        "witness_non_promotion",
        "additive_only_fields",
        "step",
    )
    for idx, row in enumerate(rows):
        missing = [k for k in required_keys if k not in row]
        if missing:
            raise ValueError(f"Per-step row metadata missing keys at index={idx}: {missing}")
        if str(row.get("authoritative_fitting_surface") or "") != authoritative_fitting_surface:
            raise ValueError(
                "Per-step row metadata mismatch: authoritative_fitting_surface "
                f"expected={authoritative_fitting_surface!r} observed={row.get('authoritative_fitting_surface')!r}"
            )


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Phase-B Normal-Form Witness Observability",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- authoritative_fitting_surface: `{payload['authoritative_fitting_surface']}`",
        f"- comparison_surface: `{payload['comparison_surface']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
        f"- `metadata_present_from_first_packet`: `{checks['metadata_present_from_first_packet']}`",
        f"- `authoritative_fitting_surface_lock_pass`: `{checks['authoritative_fitting_surface_lock_pass']}`",
        f"- `additive_only_contract_declared`: `{checks['additive_only_contract_declared']}`",
        f"- `authoritative_rows_non_empty`: `{checks['authoritative_rows_non_empty']}`",
        f"- `comparison_rows_non_empty`: `{checks['comparison_rows_non_empty']}`",
        f"- `authoritative_fit_success_fraction`: `{checks['authoritative_fit_success_fraction']}`",
        f"- `comparison_fit_success_fraction`: `{checks['comparison_fit_success_fraction']}`",
        "",
    ]
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S012-e003-i3-phaseb-normal-form-observability-2026-03-13-r1",
        help="Deterministic output root for Phase-B witness observability artifacts.",
    )
    parser.add_argument(
        "--packet-id",
        default="p22_phaseb_synthetic_packet_v1",
        help="Identifier stamped into per-step witness rows.",
    )
    parser.add_argument(
        "--authoritative-fitting-surface",
        "--authoritative-fittingsurface",
        dest="authoritative_fitting_surface",
        default="smoothed_C",
        help="Authoritative fitting surface name for Phase-B packet rows.",
    )
    parser.add_argument(
        "--comparison-surface",
        default="phi",
        help="Comparison surface name for dual-surface disagreement output.",
    )
    parser.add_argument("--step-count", type=int, default=25)
    parser.add_argument("--grid-size", type=int, default=129)
    parser.add_argument("--extent", type=float, default=2.0)
    parser.add_argument("--sigma", type=float, default=1.0)
    parser.add_argument("--mu-start", type=float, default=-0.015)
    parser.add_argument("--mu-end", type=float, default=0.015)
    parser.add_argument("--auth-smoothing-sigma", type=float, default=1.1)
    parser.add_argument("--comp-smoothing-sigma", type=float, default=1.1)
    parser.add_argument("--comparison-delta-scale", type=float, default=0.002)
    parser.add_argument("--comparison-noise-scale", type=float, default=0.0)
    parser.add_argument("--candidate-grad-mag-max", type=float, default=0.020)
    parser.add_argument("--candidate-soft-eig-abs-max", type=float, default=0.085)
    parser.add_argument("--candidate-transverse-eig-min", type=float, default=0.10)
    parser.add_argument("--fit-patch-radius", type=int, default=6)
    parser.add_argument("--fit-max-rmse", type=float, default=0.050)
    parser.add_argument("--persistence-max-step-link-distance", type=float, default=4.0)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    if args.step_count < 3:
        raise ValueError("step-count must be >= 3")
    if args.grid_size < 65 or args.grid_size % 2 == 0:
        raise ValueError("grid-size must be odd and >= 65")

    authoritative_fitting_surface = str(args.authoritative_fitting_surface).strip()
    comparison_surface = str(args.comparison_surface).strip()
    if not authoritative_fitting_surface or authoritative_fitting_surface == "none":
        raise ValueError("authoritative fitting surface must be non-empty and not 'none' in Phase B")

    guardrails.assert_v22_authoritative_fitting_surface_lock(
        {
            "normal_form_witness_enabled": True,
            "authoritative_fitting_surface": authoritative_fitting_surface,
            "comparison_surfaces": [comparison_surface],
            "mixed_surface_summary": True,
            "disagreement_field_present": True,
        }
    )

    lin = np.linspace(-float(args.extent), float(args.extent), int(args.grid_size), dtype=np.float64)
    x_grid, y_grid = np.meshgrid(lin, lin, indexing="xy")

    candidate_cfg = witness.CandidateDetectionConfig(
        grad_mag_max=float(args.candidate_grad_mag_max),
        soft_eig_abs_max=float(args.candidate_soft_eig_abs_max),
        transverse_eig_min=float(args.candidate_transverse_eig_min),
        local_minima_required=True,
        min_border_margin=2,
    )
    fit_cfg = witness.QuarticFitConfig(
        patch_radius=int(args.fit_patch_radius),
        min_points=40,
        max_rmse=float(args.fit_max_rmse),
        sigma_positive_required=True,
    )
    persistence_cfg = witness.PersistenceConfig(
        max_step_link_distance_px=float(args.persistence_max_step_link_distance),
        soft_direction_alignment_min_abs=0.80,
    )

    auth_rows_raw: list[dict[str, Any]] = []
    comp_rows_raw: list[dict[str, Any]] = []
    auth_smoothed: list[np.ndarray] = []
    comp_smoothed: list[np.ndarray] = []

    for step in range(int(args.step_count)):
        auth_surface, comp_surface = _make_step_surfaces(
            step=step,
            step_count=int(args.step_count),
            x_grid=x_grid,
            y_grid=y_grid,
            sigma=float(args.sigma),
            mu_start=float(args.mu_start),
            mu_end=float(args.mu_end),
            comparison_delta_scale=float(args.comparison_delta_scale),
            comparison_noise_scale=float(args.comparison_noise_scale),
        )

        auth_s = witness.gaussian_smooth_2d(auth_surface, sigma=float(args.auth_smoothing_sigma))
        comp_s = witness.gaussian_smooth_2d(comp_surface, sigma=float(args.comp_smoothing_sigma))

        auth_smoothed.append(auth_s)
        comp_smoothed.append(comp_s)

        auth_rows_raw.append(
            witness.analyze_surface_step(
                surface=auth_s,
                step=step,
                candidate_cfg=candidate_cfg,
                fit_cfg=fit_cfg,
                dx=float(lin[1] - lin[0]),
            )
        )
        comp_rows_raw.append(
            witness.analyze_surface_step(
                surface=comp_s,
                step=step,
                candidate_cfg=candidate_cfg,
                fit_cfg=fit_cfg,
                dx=float(lin[1] - lin[0]),
            )
        )

    auth_rows = _step_rows_with_metadata(
        rows=auth_rows_raw,
        row_schema_id=AUTH_ROWS_SCHEMA_ID,
        row_surface_name=authoritative_fitting_surface,
        row_surface_kind="authoritative",
        authoritative_fitting_surface=authoritative_fitting_surface,
        packet_id=str(args.packet_id),
    )
    comp_rows = _step_rows_with_metadata(
        rows=comp_rows_raw,
        row_schema_id=COMP_ROWS_SCHEMA_ID,
        row_surface_name=comparison_surface,
        row_surface_kind="comparison",
        authoritative_fitting_surface=authoritative_fitting_surface,
        packet_id=str(args.packet_id),
    )

    _validate_row_metadata(rows=auth_rows, authoritative_fitting_surface=authoritative_fitting_surface)
    _validate_row_metadata(rows=comp_rows, authoritative_fitting_surface=authoritative_fitting_surface)

    persistence = {
        "schema_id": PERSISTENCE_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
        "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
        "authoritative_fitting_surface": authoritative_fitting_surface,
        "comparison_surface": comparison_surface,
        "authoritative_surface": witness.evaluate_temporal_persistence(auth_rows_raw, cfg=persistence_cfg),
        "comparison_surface_metrics": witness.evaluate_temporal_persistence(comp_rows_raw, cfg=persistence_cfg),
    }

    disagreement = witness.compare_two_surfaces(auth_rows_raw, comp_rows_raw)
    disagreement_report = {
        "schema_id": DISAGREEMENT_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
        "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
        "authoritative_fitting_surface": authoritative_fitting_surface,
        "comparison_surface": comparison_surface,
        "mixed_surface_summary": True,
        "disagreement_field_present": True,
        "report": disagreement,
    }

    debug_layers = _build_debug_layers(
        auth_rows=auth_rows_raw,
        comp_rows=comp_rows_raw,
        auth_smoothed=auth_smoothed,
        comp_smoothed=comp_smoothed,
        authoritative_fitting_surface=authoritative_fitting_surface,
        comparison_surface=comparison_surface,
    )

    reports.mkdir(parents=True, exist_ok=True)
    auth_rows_json = reports / "p22_phaseb_authoritative_per_step_rows_v1.json"
    auth_rows_csv = reports / "p22_phaseb_authoritative_per_step_rows_v1.csv"
    comp_rows_json = reports / "p22_phaseb_comparison_per_step_rows_v1.json"
    comp_rows_csv = reports / "p22_phaseb_comparison_per_step_rows_v1.csv"
    persistence_json = reports / "p22_phaseb_temporal_persistence_report_v1.json"
    dual_surface_json = reports / "p22_phaseb_dual_surface_disagreement_v1.json"
    debug_json = reports / "p22_phaseb_witness_debug_layers_v1.json"

    _write_json(
        auth_rows_json,
        {
            "schema_id": AUTH_ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
            "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
            "authoritative_fitting_surface": authoritative_fitting_surface,
            "row_surface_name": authoritative_fitting_surface,
            "rows": auth_rows,
        },
    )
    _write_csv(auth_rows_csv, auth_rows)

    _write_json(
        comp_rows_json,
        {
            "schema_id": COMP_ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
            "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
            "authoritative_fitting_surface": authoritative_fitting_surface,
            "row_surface_name": comparison_surface,
            "rows": comp_rows,
        },
    )
    _write_csv(comp_rows_csv, comp_rows)

    _write_json(persistence_json, persistence)
    _write_json(dual_surface_json, disagreement_report)
    _write_json(debug_json, debug_layers)

    auth_fit_ok = float(persistence["authoritative_surface"]["fit_ok_fraction"])
    comp_fit_ok = float(persistence["comparison_surface_metrics"]["fit_ok_fraction"])

    checks = {
        "metadata_present_from_first_packet": bool(
            len(auth_rows) > 0
            and auth_rows[0].get("authoritative_fitting_surface") == authoritative_fitting_surface
            and auth_rows[0].get("policy_id") == POLICY_ID
            and auth_rows[0].get("normal_form_witness_policy_id") == NORMAL_FORM_WITNESS_POLICY_ID
            and auth_rows[0].get("authoritative_fitting_surface_policy_id") == AUTHORITATIVE_SURFACE_POLICY_ID
        ),
        "authoritative_fitting_surface_lock_pass": True,
        "additive_only_contract_declared": bool(
            all(bool(r.get("additive_only_fields")) for r in auth_rows)
            and all(bool(r.get("additive_only_fields")) for r in comp_rows)
        ),
        "authoritative_rows_non_empty": bool(len(auth_rows) > 0),
        "comparison_rows_non_empty": bool(len(comp_rows) > 0),
        "authoritative_fit_success_fraction": auth_fit_ok,
        "comparison_fit_success_fraction": comp_fit_ok,
    }
    checks["all_pass"] = bool(
        checks["metadata_present_from_first_packet"]
        and checks["authoritative_fitting_surface_lock_pass"]
        and checks["additive_only_contract_declared"]
        and checks["authoritative_rows_non_empty"]
        and checks["comparison_rows_non_empty"]
        and checks["authoritative_fit_success_fraction"] >= 0.80
        and checks["comparison_fit_success_fraction"] >= 0.70
    )

    summary = {
        "schema_id": SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseB_normal_form_witness_observability",
        },
        "authoritative_fitting_surface": authoritative_fitting_surface,
        "comparison_surface": comparison_surface,
        "authoritative_fitting_surface_policy_id": AUTHORITATIVE_SURFACE_POLICY_ID,
        "normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID,
        "packet_id": str(args.packet_id),
        "step_count": int(args.step_count),
        "checks": checks,
        "artifacts": {
            "authoritative_rows_json": _rel(auth_rows_json),
            "authoritative_rows_csv": _rel(auth_rows_csv),
            "comparison_rows_json": _rel(comp_rows_json),
            "comparison_rows_csv": _rel(comp_rows_csv),
            "persistence_report": _rel(persistence_json),
            "dual_surface_disagreement_report": _rel(dual_surface_json),
            "witness_debug_layers": _rel(debug_json),
        },
    }

    summary_json = reports / "p22_phaseb_normal_form_observability_summary_v1.json"
    summary_md = reports / "p22_phaseb_normal_form_observability_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifact_paths = [
        auth_rows_json,
        auth_rows_csv,
        comp_rows_json,
        comp_rows_csv,
        persistence_json,
        dual_surface_json,
        debug_json,
        summary_json,
        summary_md,
    ]

    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseB_normal_form_witness_observability",
        },
        "checks": checks,
        "artifacts": [_rel(p) for p in artifact_paths],
        "artifact_hashes": {_rel(p): _sha256(p) for p in artifact_paths},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)


if __name__ == "__main__":
    main()
