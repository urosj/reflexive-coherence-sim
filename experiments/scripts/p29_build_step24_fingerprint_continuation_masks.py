#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "experiments/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments/scripts"))

from p29_analyze_step9_g3_g4_region_gates import _masks  # noqa: E402


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P29 Step 24 geometric-fingerprint continuation masks.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--s0-state-npz", type=Path, default=ROOT / "outputs/p26/p26h-stage-a-fields-512/cell_4_stable_withtransit/init_field.npz")
    parser.add_argument("--s0-key", default="C0")
    parser.add_argument("--later-state-npz", type=Path, required=True)
    parser.add_argument("--later-key", default="C0")
    parser.add_argument("--landscape", type=Path, default=ROOT / "configs/landscapes/cell-4-stable-withtransit.json")
    parser.add_argument("--target-region", required=True)
    parser.add_argument("--reference-pocket-npz", type=Path)
    parser.add_argument("--reference-area", type=int)
    parser.add_argument("--reference-pocket-key", default="mask")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--regularization", type=float, default=1e-5)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_npz_array(path: Path, key: str) -> np.ndarray:
    with np.load(path) as data:
        if key not in data:
            raise KeyError(f"{path} missing key {key!r}; keys={list(data.keys())}")
        return np.asarray(data[key])


def _xy_grid(shape: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    ny, nx = shape
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _weighted_fingerprint(c0: np.ndarray, mask: np.ndarray, *, regularization: float) -> dict[str, Any]:
    x, y = _xy_grid(c0.shape)
    coords = np.stack([x[mask], y[mask]], axis=1)
    raw_weights = np.clip(c0[mask].astype(np.float64), 0.0, None)
    if float(np.sum(raw_weights)) <= 0.0:
        weights = np.ones(coords.shape[0], dtype=np.float64) / max(coords.shape[0], 1)
    else:
        weights = raw_weights / float(np.sum(raw_weights))
    centroid = np.sum(coords * weights[:, None], axis=0)
    centered = coords - centroid[None, :]
    cov = (centered * weights[:, None]).T @ centered
    cov = cov + np.eye(2, dtype=np.float64) * regularization
    eigvals, eigvecs = np.linalg.eigh(cov)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    return {
        "centroid": centroid,
        "covariance": cov,
        "eigvals": eigvals,
        "eigvecs": eigvecs,
        "mass": float(np.sum(c0[mask])),
        "mean_C": float(np.mean(c0[mask])) if np.any(mask) else 0.0,
        "area": int(np.sum(mask)),
    }


def _geometry_affinity(shape: tuple[int, int], fp: dict[str, Any]) -> np.ndarray:
    x, y = _xy_grid(shape)
    coords = np.stack([x.ravel(), y.ravel()], axis=1)
    centered = coords - fp["centroid"][None, :]
    inv_cov = np.linalg.inv(fp["covariance"])
    d2 = np.einsum("ij,jk,ik->i", centered, inv_cov, centered)
    return np.exp(-0.5 * d2).reshape(shape)


def _top_k(score: np.ndarray, region_mask: np.ndarray, k: int) -> np.ndarray:
    ys, xs = np.where(region_mask)
    if k > ys.size:
        raise ValueError(f"requested area {k} exceeds region area {ys.size}")
    values = score[ys, xs]
    order = np.argsort(values, kind="mergesort")[::-1]
    chosen = order[:k]
    out = np.zeros_like(region_mask, dtype=bool)
    out[ys[chosen], xs[chosen]] = True
    return out


def _overlap(mask: np.ndarray, reference: np.ndarray) -> float:
    return float(np.sum(mask & reference) / max(float(np.sum(mask)), 1.0))


def _metrics(c0: np.ndarray, later: np.ndarray, region: np.ndarray, mask: np.ndarray, reference: np.ndarray, affinity: np.ndarray) -> dict[str, Any]:
    area = int(np.sum(mask))
    region_mass_later = float(np.sum(later[region]))
    mask_mass_later = float(np.sum(later[mask]))
    return {
        "mask_area": area,
        "region_area": int(np.sum(region)),
        "overlap_fraction_with_reference_pocket": _overlap(mask, reference),
        "S0_mask_mass": float(np.sum(c0[mask])),
        "S0_region_mass": float(np.sum(c0[region])),
        "S3_mask_mass": mask_mass_later,
        "S3_region_mass": region_mass_later,
        "S3_mask_mass_fraction_of_region": float(mask_mass_later / max(region_mass_later, 1e-12)),
        "S3_mask_mean_C": float(np.mean(later[mask])) if area else 0.0,
        "S3_region_mean_C": float(np.mean(later[region])) if np.any(region) else 0.0,
        "fingerprint_affinity_mean": float(np.mean(affinity[mask])) if area else 0.0,
        "fingerprint_affinity_region_mean": float(np.mean(affinity[region])) if np.any(region) else 0.0,
    }


def _save_mask(path: Path, mask: np.ndarray, metadata: dict[str, Any]) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, mask=mask.astype(np.uint8))
    meta_path = path.with_suffix(".json")
    meta_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "mask_npz": _rel(path),
        "mask_npz_sha256": _sha256(path),
        "metadata_json": _rel(meta_path),
        "metadata_json_sha256": _sha256(meta_path),
    }


def main() -> int:
    args = _parse_args()
    s0_path = _repo_path(args.s0_state_npz)
    later_path = _repo_path(args.later_state_npz)
    reference_path = _repo_path(args.reference_pocket_npz) if args.reference_pocket_npz else None
    landscape_path = _repo_path(args.landscape)
    out_dir = _repo_path(args.out_dir)

    c0 = _load_npz_array(s0_path, args.s0_key).astype(np.float64)
    later = _load_npz_array(later_path, args.later_key).astype(np.float64)
    if reference_path is not None:
        reference = _load_npz_array(reference_path, args.reference_pocket_key).astype(bool)
        if c0.shape != later.shape or c0.shape != reference.shape:
            raise ValueError(f"shape mismatch: S0={c0.shape}, later={later.shape}, reference={reference.shape}")
    else:
        if args.reference_area is None or args.reference_area <= 0:
            raise ValueError("provide --reference-pocket-npz or positive --reference-area")
        if c0.shape != later.shape:
            raise ValueError(f"shape mismatch: S0={c0.shape}, later={later.shape}")
        reference = np.zeros(c0.shape, dtype=bool)

    region = _masks(landscape_path, ny=c0.shape[0], nx=c0.shape[1], region_ids={args.target_region}).get(args.target_region)
    if region is None:
        raise ValueError(f"could not reconstruct target region {args.target_region!r}")
    area = int(np.sum(reference)) if reference_path is not None else int(args.reference_area)
    fp = _weighted_fingerprint(c0, region, regularization=args.regularization)
    affinity = _geometry_affinity(c0.shape, fp)
    later_nonnegative = np.clip(later, 0.0, None)
    if float(np.max(later_nonnegative[region])) > 0.0:
        later_scaled = later_nonnegative / float(np.max(later_nonnegative[region]))
    else:
        later_scaled = later_nonnegative

    scores = {
        "fingerprint_geometry_only": affinity,
        "fingerprint_geometry_times_laterC": affinity * later_scaled,
    }
    artifacts = {}
    for control_id, score in scores.items():
        mask = _top_k(score, region, area)
        metadata = {
            "schema_name": "P29Step24FingerprintContinuationMask",
            "schema_version": "1.0.0",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "label": args.label,
            "control_id": control_id,
            "target_region": args.target_region,
            "S0_state_npz": _rel(s0_path),
            "S0_key": args.s0_key,
            "later_state_npz": _rel(later_path),
            "later_key": args.later_key,
            "reference_pocket_npz": _rel(reference_path) if reference_path is not None else None,
            "reference_pocket_key": args.reference_pocket_key,
            "reference_pocket_area": area,
            "reference_area_source": "reference_pocket_npz" if reference_path is not None else "explicit_reference_area",
            "fingerprint": {
                "centroid_xy": [float(v) for v in fp["centroid"]],
                "covariance": fp["covariance"].tolist(),
                "eigvals": fp["eigvals"].tolist(),
                "eigvecs": fp["eigvecs"].tolist(),
                "S0_region_mass": fp["mass"],
                "S0_region_mean_C": fp["mean_C"],
                "S0_region_area": fp["area"],
            },
            "selection_policy": (
                "top-K cells by S0 authored-region geometry affinity"
                if control_id == "fingerprint_geometry_only"
                else "top-K cells by S0 geometry affinity multiplied by later-state C"
            ),
            "metrics": _metrics(c0, later, region, mask, reference, affinity),
            "claim_boundary": {
                "candidate_geometric_learning_claim_emitted": False,
                "geometric_identity_claim_emitted": False,
                "purpose": "test fingerprint-compatible continuation without response-based selection",
            },
        }
        artifacts[control_id] = _save_mask(out_dir / f"{args.label}__{control_id}.npz", mask, metadata)

    summary = {
        "schema_name": "P29Step24FingerprintContinuationMaskSummary",
        "schema_version": "1.0.0",
        "step": "29A_step24",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "label": args.label,
        "target_region": args.target_region,
        "reference_pocket_area": area,
        "artifacts": artifacts,
    }
    summary_path = out_dir / f"{args.label}__fingerprint_continuation_masks_summary_v1.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[P29_STEP24_MASKS] summary={_rel(summary_path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
