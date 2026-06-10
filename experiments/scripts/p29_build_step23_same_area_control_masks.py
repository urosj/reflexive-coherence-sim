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
        description="Build P29 Step 23 same-area pocket selection-bias control masks.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-state-npz", type=Path, required=True)
    parser.add_argument("--source-state-key", default="C0")
    parser.add_argument("--landscape", type=Path, default=ROOT / "configs/landscapes/cell-4-stable-withtransit.json")
    parser.add_argument("--target-region", required=True)
    parser.add_argument("--reference-pocket-npz", type=Path, required=True)
    parser.add_argument("--reference-pocket-key", default="mask")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--random-seed", type=int, default=29023)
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
            raise KeyError(f"{path} does not contain key {key!r}; keys={list(data.keys())}")
        return np.asarray(data[key])


def _same_area_low_c(c: np.ndarray, region_mask: np.ndarray, area: int) -> np.ndarray:
    ys, xs = np.where(region_mask)
    if area > ys.size:
        raise ValueError(f"requested area {area} exceeds region area {ys.size}")
    order = np.argsort(c[ys, xs], kind="mergesort")
    chosen = order[:area]
    out = np.zeros_like(region_mask, dtype=bool)
    out[ys[chosen], xs[chosen]] = True
    return out


def _same_area_random(region_mask: np.ndarray, area: int, *, seed: int) -> np.ndarray:
    ys, xs = np.where(region_mask)
    if area > ys.size:
        raise ValueError(f"requested area {area} exceeds region area {ys.size}")
    rng = np.random.default_rng(seed)
    chosen = rng.choice(np.arange(ys.size), size=area, replace=False)
    out = np.zeros_like(region_mask, dtype=bool)
    out[ys[chosen], xs[chosen]] = True
    return out


def _overlap_fraction(mask: np.ndarray, reference: np.ndarray) -> float:
    denom = max(float(np.sum(mask)), 1.0)
    return float(np.sum(mask & reference) / denom)


def _metrics(c: np.ndarray, region_mask: np.ndarray, mask: np.ndarray, reference: np.ndarray) -> dict[str, Any]:
    region_mass = float(np.sum(c[region_mask]))
    mask_mass = float(np.sum(c[mask]))
    area = int(np.sum(mask))
    return {
        "mask_area": area,
        "region_area": int(np.sum(region_mask)),
        "mask_area_fraction_of_region": float(area / max(float(np.sum(region_mask)), 1.0)),
        "mask_mass": mask_mass,
        "region_mass": region_mass,
        "mask_mass_fraction_of_region": float(mask_mass / max(region_mass, 1e-12)),
        "mask_mean_C": float(np.mean(c[mask])) if area else 0.0,
        "region_mean_C": float(np.mean(c[region_mask])) if np.any(region_mask) else 0.0,
        "overlap_fraction_with_reference_pocket": _overlap_fraction(mask, reference),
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
    source_path = _repo_path(args.source_state_npz)
    reference_path = _repo_path(args.reference_pocket_npz)
    landscape_path = _repo_path(args.landscape)
    out_dir = _repo_path(args.out_dir)

    c = _load_npz_array(source_path, args.source_state_key).astype(np.float64)
    reference = _load_npz_array(reference_path, args.reference_pocket_key).astype(bool)
    if c.shape != reference.shape:
        raise ValueError(f"shape mismatch: source {c.shape}, reference pocket {reference.shape}")

    region = _masks(landscape_path, ny=c.shape[0], nx=c.shape[1], region_ids={args.target_region}).get(args.target_region)
    if region is None:
        raise ValueError(f"could not reconstruct target region {args.target_region!r}")
    area = int(np.sum(reference))
    masks = {
        "same_area_random_authored": _same_area_random(region, area, seed=args.random_seed),
        "same_area_lowC_authored": _same_area_low_c(c, region, area),
    }

    artifacts = {}
    for control_id, mask in masks.items():
        metadata = {
            "schema_name": "P29Step23SameAreaControlMask",
            "schema_version": "1.0.0",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "label": args.label,
            "control_id": control_id,
            "target_region": args.target_region,
            "source_state_npz": _rel(source_path),
            "source_state_key": args.source_state_key,
            "reference_pocket_npz": _rel(reference_path),
            "reference_pocket_key": args.reference_pocket_key,
            "random_seed": args.random_seed if "random" in control_id else None,
            "selection_policy": (
                "uniform random same-area subset of authored target mask"
                if "random" in control_id
                else "lowest-C same-area subset of authored target mask"
            ),
            "metrics": _metrics(c, region, mask, reference),
            "claim_boundary": {
                "candidate_geometric_learning_claim_emitted": False,
                "size_neutrality_claim_emitted": False,
                "purpose": "control for evolved-pocket size and high-C selection bias",
            },
        }
        artifacts[control_id] = _save_mask(out_dir / f"{args.label}__{control_id}.npz", mask, metadata)

    summary = {
        "schema_name": "P29Step23SameAreaControlMaskSummary",
        "schema_version": "1.0.0",
        "step": "29A_step23",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "label": args.label,
        "target_region": args.target_region,
        "source_state_npz": _rel(source_path),
        "reference_pocket_npz": _rel(reference_path),
        "reference_pocket_area": area,
        "artifacts": artifacts,
    }
    summary_path = out_dir / f"{args.label}__same_area_control_masks_summary_v1.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[P29_STEP23_MASKS] summary={_rel(summary_path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
