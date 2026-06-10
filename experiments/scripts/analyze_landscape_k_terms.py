#!/usr/bin/env python3
"""Compute offline K-term proxy diagnostics for compiled coherence landscapes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from landscape_compiler_core import iso_utc_now, sha256_file


DIAG_SCHEMA_NAME = "LandscapeKTermDiagnostics"
DIAG_SCHEMA_VERSION = "1.0.0"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-field", type=Path, required=True, help="Path to compiled init_field.npz")
    parser.add_argument("--spec", type=Path, required=True, help="Path to LandscapeSpec JSON (for lambda/xi/zeta params)")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for diagnostics artifacts")
    parser.add_argument(
        "--hotspot-quantile",
        type=float,
        default=0.93,
        help="Quantile in (0,1) used to define map hotspots (default: 0.93)",
    )
    parser.add_argument(
        "--xi-overlap-min",
        type=float,
        default=0.80,
        help="Minimum xi-hotspot overlap-with-ridge threshold (default: 0.80)",
    )
    parser.add_argument("--strict", action="store_true", help="Exit non-zero when xi overlap gate fails")
    return parser.parse_args()


def _validate_quantile(name: str, q: float) -> float:
    qf = float(q)
    if not (0.0 < qf < 1.0):
        raise ValueError(f"{name} must be in (0,1), got {qf}")
    return qf


def _load_spec_params(spec_path: Path) -> dict[str, float]:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    params = spec.get("params")
    if not isinstance(params, dict):
        raise ValueError(f"Missing params object in spec: {spec_path}")

    required = ("lambda_C", "xi_C", "zeta_C")
    out: dict[str, float] = {}
    for key in required:
        if key not in params:
            raise ValueError(f"Missing params.{key} in spec: {spec_path}")
        value = params[key]
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"params.{key} must be numeric, got {type(value).__name__}")
        out[key] = float(value)
    return out


def _rms(arr: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(arr, dtype=np.float64), dtype=np.float64), dtype=np.float64))


def _hotspot(arr: np.ndarray, quantile: float) -> tuple[np.ndarray, float, float]:
    threshold = float(np.quantile(arr, quantile))
    mask = arr >= threshold
    frac = float(np.mean(mask, dtype=np.float64))
    return mask, threshold, frac


def _load_fields(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as data:
        if "C0" not in data:
            raise ValueError(f"Missing required key C0 in {path}")
        c0 = np.asarray(data["C0"], dtype=np.float32)

        fields: dict[str, np.ndarray] = {"C0": c0}
        if "ridge_mask" in data:
            fields["ridge_mask"] = np.asarray(data["ridge_mask"], dtype=bool)
        if "J0_hint_x" in data and "J0_hint_y" in data:
            fields["J0_hint_x"] = np.asarray(data["J0_hint_x"], dtype=np.float32)
            fields["J0_hint_y"] = np.asarray(data["J0_hint_y"], dtype=np.float32)

    if not np.isfinite(fields["C0"]).all():
        raise ValueError(f"Non-finite values found in C0: {path}")
    if "ridge_mask" in fields and fields["ridge_mask"].shape != fields["C0"].shape:
        raise ValueError("ridge_mask shape mismatch with C0")
    if "J0_hint_x" in fields and fields["J0_hint_x"].shape != fields["C0"].shape:
        raise ValueError("J0_hint_x shape mismatch with C0")
    if "J0_hint_y" in fields and fields["J0_hint_y"].shape != fields["C0"].shape:
        raise ValueError("J0_hint_y shape mismatch with C0")

    return fields


def main() -> int:
    args = _parse_args()

    q = _validate_quantile("--hotspot-quantile", args.hotspot_quantile)
    xi_overlap_min = float(args.xi_overlap_min)
    if not (0.0 <= xi_overlap_min <= 1.0):
        raise ValueError(f"--xi-overlap-min must be in [0,1], got {xi_overlap_min}")

    fields = _load_fields(args.init_field)
    params = _load_spec_params(args.spec)

    c0 = fields["C0"]
    lambda_map = (params["lambda_C"] * c0).astype(np.float32, copy=False)

    grad_y, grad_x = np.gradient(c0)
    grad_sq = grad_x * grad_x + grad_y * grad_y
    xi_map = (params["xi_C"] * grad_sq).astype(np.float32, copy=False)

    zeta_available = "J0_hint_x" in fields and "J0_hint_y" in fields
    zeta_map: np.ndarray | None = None
    if zeta_available:
        jx = fields["J0_hint_x"]
        jy = fields["J0_hint_y"]
        zeta_map = (params["zeta_C"] * (jx * jx + jy * jy)).astype(np.float32, copy=False)

    lambda_hotspot_mask, lambda_thresh, lambda_hotspot_frac = _hotspot(lambda_map, q)
    xi_hotspot_mask, xi_thresh, xi_hotspot_frac = _hotspot(xi_map, q)

    ridge_mask = fields.get("ridge_mask")
    ridge_present = ridge_mask is not None
    xi_hotspot_overlap_with_ridge: float | None = None
    xi_ridge_recall: float | None = None
    xi_ridge_jaccard: float | None = None
    xi_overlap_gate_pass: bool | None = None
    if ridge_present:
        assert ridge_mask is not None
        inter = int(np.count_nonzero(xi_hotspot_mask & ridge_mask))
        hotspot_count = int(np.count_nonzero(xi_hotspot_mask))
        ridge_count = int(np.count_nonzero(ridge_mask))
        union = hotspot_count + ridge_count - inter

        xi_hotspot_overlap_with_ridge = float(inter / max(1, hotspot_count))
        xi_ridge_recall = float(inter / max(1, ridge_count))
        xi_ridge_jaccard = float(inter / max(1, union))
        xi_overlap_gate_pass = xi_hotspot_overlap_with_ridge >= xi_overlap_min

    zeta_hotspot_mask: np.ndarray | None = None
    zeta_thresh: float | None = None
    zeta_hotspot_frac: float | None = None
    zeta_rms: float | None = None
    if zeta_map is not None:
        zeta_hotspot_mask, zeta_thresh, zeta_hotspot_frac = _hotspot(zeta_map, q)
        zeta_rms = _rms(zeta_map)

    args.out.mkdir(parents=True, exist_ok=True)

    map_payload: dict[str, Any] = {
        "lambda_map": lambda_map,
        "xi_map": xi_map,
        "lambda_hotspot_mask": lambda_hotspot_mask.astype(np.uint8),
        "xi_hotspot_mask": xi_hotspot_mask.astype(np.uint8),
    }
    if ridge_present:
        map_payload["ridge_mask"] = np.asarray(ridge_mask, dtype=np.uint8)
    if zeta_map is not None and zeta_hotspot_mask is not None:
        map_payload["zeta_map"] = zeta_map
        map_payload["zeta_hotspot_mask"] = zeta_hotspot_mask.astype(np.uint8)

    maps_path = args.out / "k_terms_maps.npz"
    np.savez_compressed(maps_path, **map_payload)

    summary: dict[str, Any] = {
        "schema_name": DIAG_SCHEMA_NAME,
        "schema_version": DIAG_SCHEMA_VERSION,
        "created_utc": iso_utc_now(),
        "init_field_path": str(args.init_field),
        "spec_path": str(args.spec),
        "spec_sha256": sha256_file(args.spec),
        "maps_path": str(maps_path),
        "hotspot_quantile": q,
        "xi_overlap_min": xi_overlap_min,
        "params": params,
        "lambda": {
            "rms": _rms(lambda_map),
            "hotspot_threshold": lambda_thresh,
            "hotspot_fraction": lambda_hotspot_frac,
        },
        "xi": {
            "rms": _rms(xi_map),
            "hotspot_threshold": xi_thresh,
            "hotspot_fraction": xi_hotspot_frac,
            "ridge_mask_present": bool(ridge_present),
            "hotspot_overlap_with_ridge": xi_hotspot_overlap_with_ridge,
            "ridge_recall": xi_ridge_recall,
            "ridge_jaccard": xi_ridge_jaccard,
            "overlap_gate_pass": xi_overlap_gate_pass,
        },
        "zeta": {
            "available": bool(zeta_available),
            "rms": zeta_rms,
            "hotspot_threshold": zeta_thresh,
            "hotspot_fraction": zeta_hotspot_frac,
        },
    }

    summary_path = args.out / "k_terms_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")

    print(f"[OK] k-term diagnostics written: {summary_path}")
    print(f"[OK] maps written: {maps_path}")

    if args.strict and xi_overlap_gate_pass is False:
        print(
            "[FAIL] xi hotspot overlap gate failed: "
            f"overlap={xi_hotspot_overlap_with_ridge:.4f} < min={xi_overlap_min:.4f}"
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
