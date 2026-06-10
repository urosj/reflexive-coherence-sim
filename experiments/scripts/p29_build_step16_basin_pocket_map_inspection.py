#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import deque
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

from p29_analyze_step9_g3_g4_region_gates import (  # noqa: E402
    _control_candidates,
    _load_json,
    _masks,
)
from p29_build_step14_late_effect_decomposition import (  # noqa: E402
    DEFAULT_CONTROL_POLICY,
    DEFAULT_MANIFESTS,
    _load_npz_c,
    _repo_path,
    _rel,
    _state_sources,
    _top_mask,
)


DEFAULT_OUT_DIR = ROOT / "outputs/p29/step16-basin-pocket-map-inspection-v1"
SUMMARY_JSON = DEFAULT_OUT_DIR / "p29_step16_basin_pocket_map_inspection_summary_v1.json"
SUMMARY_MD = DEFAULT_OUT_DIR / "p29_step16_basin_pocket_map_inspection.md"
MASK_DIR = DEFAULT_OUT_DIR / "masks"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build Paper 29 Step 16 basin-pocket vs authored-mask map inspection.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifests", type=Path, nargs="*", default=DEFAULT_MANIFESTS)
    parser.add_argument("--control-policy", type=Path, default=DEFAULT_CONTROL_POLICY)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-json", type=Path, default=SUMMARY_JSON)
    parser.add_argument("--summary-md", type=Path, default=SUMMARY_MD)
    parser.add_argument("--mask-dir", type=Path, default=MASK_DIR)
    parser.add_argument("--top-pocket-fraction", type=float, default=0.10)
    return parser.parse_args()


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _state_key(state: str) -> int:
    return int(state[1:]) if state.startswith("S") and state[1:].isdigit() else -1


def _centroid(mask: np.ndarray) -> dict[str, float] | None:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return None
    return {
        "x_cell": float(np.mean(xs)),
        "y_cell": float(np.mean(ys)),
        "x_norm": float((np.mean(xs) + 0.5) / mask.shape[1]),
        "y_norm": float((np.mean(ys) + 0.5) / mask.shape[0]),
    }


def _bbox(mask: np.ndarray) -> dict[str, int] | None:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return None
    return {
        "x0": int(xs.min()),
        "x1": int(xs.max()),
        "y0": int(ys.min()),
        "y1": int(ys.max()),
        "width": int(xs.max() - xs.min() + 1),
        "height": int(ys.max() - ys.min() + 1),
    }


def _largest_component_fraction(mask: np.ndarray) -> float:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return 0.0
    seen = np.zeros(mask.shape, dtype=bool)
    total = int(np.sum(mask))
    best = 0
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if seen[y0, x0]:
            continue
        q: deque[tuple[int, int]] = deque([(y0, x0)])
        seen[y0, x0] = True
        count = 0
        while q:
            y, x = q.popleft()
            count += 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy = y + dy
                xx = x + dx
                if 0 <= yy < mask.shape[0] and 0 <= xx < mask.shape[1] and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    q.append((yy, xx))
        best = max(best, count)
    return float(best / max(total, 1))


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = np.logical_or(a, b)
    if not np.any(union):
        return 0.0
    return float(np.sum(np.logical_and(a, b)) / np.sum(union))


def _region_mass(c: np.ndarray, mask: np.ndarray) -> float:
    if c.shape != mask.shape:
        raise ValueError(f"shape mismatch: C {c.shape}, mask {mask.shape}")
    return float(np.sum(c[mask]))


def _pocket_metrics(
    *,
    c: np.ndarray,
    region_mask: np.ndarray,
    reference_pocket: np.ndarray | None,
    top_fraction: float,
) -> tuple[np.ndarray, dict[str, Any]]:
    pocket = _top_mask(c, region_mask, top_fraction)
    pocket_area = int(np.sum(pocket))
    region_area = int(np.sum(region_mask))
    region_mass = _region_mass(c, region_mask)
    pocket_mass = _region_mass(c, pocket)
    bbox = _bbox(pocket)
    bbox_area = int(bbox["width"] * bbox["height"]) if bbox else 0
    metrics = {
        "region_area": region_area,
        "pocket_area": pocket_area,
        "pocket_area_fraction": float(pocket_area / max(region_area, 1)),
        "region_mass": region_mass,
        "pocket_mass": pocket_mass,
        "pocket_mass_fraction": float(pocket_mass / max(region_mass, 1e-12)),
        "region_mean_C": float(np.mean(c[region_mask])) if region_area else 0.0,
        "pocket_mean_C": float(np.mean(c[pocket])) if pocket_area else 0.0,
        "pocket_to_region_mean_C_ratio": float(np.mean(c[pocket]) / max(float(np.mean(c[region_mask])), 1e-12)) if pocket_area and region_area else None,
        "centroid": _centroid(pocket),
        "bbox": bbox,
        "bbox_fill_fraction": float(pocket_area / max(bbox_area, 1)) if bbox_area else 0.0,
        "largest_component_fraction": _largest_component_fraction(pocket),
        "reference_pocket_jaccard": _jaccard(pocket, reference_pocket) if reference_pocket is not None else None,
    }
    return pocket, metrics


def _load_manifest(path: Path) -> dict[str, Any]:
    return json.loads(_repo_path(path).read_text(encoding="utf-8"))


def _chain_label(manifest: dict[str, Any]) -> str:
    return f"{manifest['inputs']['pulse_profile']}__{manifest['schedule']}"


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


def _analyze_chain(
    manifest_path: Path,
    control_policy: dict[str, Any],
    *,
    top_fraction: float,
    mask_dir: Path,
) -> dict[str, Any]:
    manifest = _load_manifest(manifest_path)
    profile = str(manifest["inputs"]["pulse_profile"])
    schedule = str(manifest["schedule"])
    target_region = str(manifest["inputs"]["target_region"])
    landscape_path = _repo_path(manifest["inputs"]["landscape"])
    states = _state_sources(manifest)
    state_c = {state: _load_npz_c(path) for state, path in states.items()}
    shape = next(iter(state_c.values())).shape

    candidates = _control_candidates(control_policy, target_region)
    active_nulls = []
    for candidate in candidates:
        rid = str(candidate.get("region_id", ""))
        if rid and rid not in active_nulls:
            active_nulls.append(rid)
    region_ids = set([target_region, "east_organelle_moderate_membrane", *active_nulls])
    masks = _masks(landscape_path, ny=shape[0], nx=shape[1], region_ids=region_ids)

    target_mask = masks[target_region]
    s0_target_pocket, s0_metrics = _pocket_metrics(
        c=state_c["S0"],
        region_mask=target_mask,
        reference_pocket=None,
        top_fraction=top_fraction,
    )

    target_rows = []
    active_rows: dict[str, list[dict[str, Any]]] = {rid: [] for rid in active_nulls if rid in masks}
    saved_masks = []
    saved_active_masks: dict[str, list[dict[str, Any]]] = {rid: [] for rid in active_rows}
    for state in sorted(state_c, key=_state_key):
        c = state_c[state]
        pocket, metrics = _pocket_metrics(
            c=c,
            region_mask=target_mask,
            reference_pocket=s0_target_pocket,
            top_fraction=top_fraction,
        )
        metrics["state"] = state
        target_rows.append(metrics)
        if state in {"S3", "S4"}:
            artifact = _save_mask(
                mask_dir / f"{profile}__{schedule}__{target_region}__{state}__dynamic_top{int(top_fraction * 100):02d}.npz",
                pocket,
                {
                    "schema_name": "P29Step16PocketMask",
                    "schema_version": "1.0.0",
                    "pulse_profile": profile,
                    "schedule": schedule,
                    "region_id": target_region,
                    "state": state,
                    "top_pocket_fraction": top_fraction,
                    "source_manifest": _rel(manifest_path),
                    "source_state_npz": _rel(states[state]),
                    "metrics": metrics,
                },
            )
            saved_masks.append(artifact)
        for rid in active_rows:
            active_pocket, active_metrics = _pocket_metrics(
                c=c,
                region_mask=masks[rid],
                reference_pocket=None,
                top_fraction=top_fraction,
            )
            active_metrics["state"] = state
            active_rows[rid].append(active_metrics)
            if state in {"S3", "S4"}:
                artifact = _save_mask(
                    mask_dir / f"{profile}__{schedule}__{rid}__{state}__active_null_top{int(top_fraction * 100):02d}.npz",
                    active_pocket,
                    {
                        "schema_name": "P29Step16ActiveNullPocketMask",
                        "schema_version": "1.0.0",
                        "pulse_profile": profile,
                        "schedule": schedule,
                        "region_id": rid,
                        "target_region": target_region,
                        "state": state,
                        "top_pocket_fraction": top_fraction,
                        "source_manifest": _rel(manifest_path),
                        "source_state_npz": _rel(states[state]),
                        "metrics": active_metrics,
                    },
                )
                saved_active_masks[rid].append(artifact)

    s3_target = next((row for row in target_rows if row["state"] == "S3"), {})
    s3_active_fractions = [
        row["pocket_mass_fraction"]
        for rows in active_rows.values()
        for row in rows
        if row["state"] == "S3"
    ]
    max_s3_active_fraction = max(s3_active_fractions) if s3_active_fractions else None

    return {
        "manifest_path": _rel(manifest_path),
        "manifest_sha256": _sha256(_repo_path(manifest_path)),
        "pulse_profile": profile,
        "schedule": schedule,
        "target_region": target_region,
        "top_pocket_fraction": top_fraction,
        "target_S0_pocket_metrics": s0_metrics,
        "target_pocket_rows": target_rows,
        "active_null_pocket_rows": active_rows,
        "S3_target_pocket_mass_fraction": s3_target.get("pocket_mass_fraction"),
        "S3_target_reference_jaccard": s3_target.get("reference_pocket_jaccard"),
        "S3_max_active_null_pocket_mass_fraction": max_s3_active_fraction,
        "S3_target_minus_max_active_pocket_fraction": (
            float(s3_target["pocket_mass_fraction"] - max_s3_active_fraction)
            if max_s3_active_fraction is not None and "pocket_mass_fraction" in s3_target
            else None
        ),
        "saved_target_masks": saved_masks,
        "saved_active_null_masks": saved_active_masks,
    }


def _pair_chains(chains: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_profile: dict[str, dict[str, dict[str, Any]]] = {}
    for chain in chains:
        by_profile.setdefault(chain["pulse_profile"], {})[chain["schedule"]] = chain
    out = []
    for profile, schedules in sorted(by_profile.items()):
        fixed = schedules.get("13E.1_fixed_absolute")
        relative = schedules.get("13E.2_relative_mass")
        if not fixed or not relative:
            continue
        out.append({
            "pulse_profile": profile,
            "fixed_S3_pocket_mass_fraction": fixed["S3_target_pocket_mass_fraction"],
            "relative_S3_pocket_mass_fraction": relative["S3_target_pocket_mass_fraction"],
            "fixed_minus_relative_S3_pocket_fraction": (
                fixed["S3_target_pocket_mass_fraction"] - relative["S3_target_pocket_mass_fraction"]
            ),
            "fixed_S3_reference_jaccard": fixed["S3_target_reference_jaccard"],
            "relative_S3_reference_jaccard": relative["S3_target_reference_jaccard"],
            "fixed_target_minus_max_active_S3_pocket_fraction": fixed["S3_target_minus_max_active_pocket_fraction"],
            "relative_target_minus_max_active_S3_pocket_fraction": relative["S3_target_minus_max_active_pocket_fraction"],
            "fixed_saved_masks": fixed["saved_target_masks"],
            "relative_saved_masks": relative["saved_target_masks"],
        })
    return out


def _classify(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    fixed_exceeds_relative = all(row["fixed_minus_relative_S3_pocket_fraction"] > 0.05 for row in pairs)
    target_beats_active = [
        row["fixed_target_minus_max_active_S3_pocket_fraction"]
        for row in pairs
        if row["fixed_target_minus_max_active_S3_pocket_fraction"] is not None
    ]
    active_competitive = any(delta <= 0.0 for delta in target_beats_active)
    ready = fixed_exceeds_relative and not active_competitive
    if ready:
        verdict = "basin_pocket_target_ready_non_promoting"
    elif fixed_exceeds_relative:
        verdict = "basin_pocket_present_active_null_competitive_non_promoting"
    else:
        verdict = "basin_pocket_not_separable_non_promoting"
    return {
        "verdict": verdict,
        "fixed_exceeds_relative_S3_pocket_fraction_all_profiles": fixed_exceeds_relative,
        "active_null_pockets_competitive": active_competitive,
        "candidate_geometric_learning_emitted": False,
        "pocket_perturbation_authorized": bool(ready),
        "recommended_next_branch": (
            "run_controlled_basin_pocket_vs_authored_mask_micro_panel"
            if ready
            else "inspect_active_null_pocket_maps_before_pocket_perturbation"
        ),
        "blocked_claims": [
            "candidate_geometric_learning_from_map_inspection",
            "basin_pocket_learning_claim_without_perturbation",
            "mechanism_closure_without_pocket_vs_mask_run",
            "cognitive_or_semantic_learning",
        ],
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _fmt(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    c = payload["classification"]
    lines = [
        "# P29 Step 16 - Basin-Pocket vs Authored-Mask Map Inspection",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{c['verdict']}`",
        "",
        "Step 16 inspects high-C pocket localization and emits mask artifacts for possible follow-up perturbation. It does not emit G-rung evidence or candidate learning.",
        "",
        "## Fixed vs Relative S3 Pocket Comparison",
        "",
        "| profile | fixed S3 pocket fraction | relative S3 pocket fraction | fixed-relative | fixed target-active | relative target-active |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in payload["paired_profiles"]:
        lines.append(
            f"| {row['pulse_profile']} | {_fmt(row['fixed_S3_pocket_mass_fraction'])} | "
            f"{_fmt(row['relative_S3_pocket_mass_fraction'])} | "
            f"{_fmt(row['fixed_minus_relative_S3_pocket_fraction'])} | "
            f"{_fmt(row['fixed_target_minus_max_active_S3_pocket_fraction'])} | "
            f"{_fmt(row['relative_target_minus_max_active_S3_pocket_fraction'])} |"
        )
    lines.extend([
        "",
        "## Mask Artifacts",
        "",
    ])
    for row in payload["paired_profiles"]:
        lines.append(f"Profile `{row['pulse_profile']}`:")
        for artifact in row["fixed_saved_masks"] + row["relative_saved_masks"]:
            lines.append(f"- `{artifact['mask_npz']}`")
    lines.extend([
        "",
        "Active-null pocket artifacts are emitted in each chain row under `saved_active_null_masks`.",
    ])
    lines.extend([
        "",
        "## Boundary",
        "",
        f"Pocket perturbation authorized: `{c['pocket_perturbation_authorized']}`",
        "",
        "Blocked claims:",
        "",
    ])
    for claim in c["blocked_claims"]:
        lines.append(f"- `{claim}`")
    lines.extend([
        "",
        "Recommended next branch:",
        "",
        f"`{c['recommended_next_branch']}`",
    ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    control_policy = _load_json(args.control_policy)
    chains = [
        _analyze_chain(_repo_path(path), control_policy, top_fraction=args.top_pocket_fraction, mask_dir=args.mask_dir)
        for path in args.manifests
    ]
    paired = _pair_chains(chains)
    payload = {
        "schema_name": "P29Step16BasinPocketMapInspection",
        "schema_version": "1.0.0",
        "step": "29A_step16",
        "date": datetime.now(timezone.utc).isoformat(),
        "analyzer_version": "p29_step16_basin_pocket_map_inspection_v1",
        "top_pocket_fraction": args.top_pocket_fraction,
        "chains": chains,
        "paired_profiles": paired,
        "classification": _classify(paired),
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "G_rung_evidence_emitted": False,
            "perturbation_executed": False,
            "state_replay_authority": "C_initialized_replay_only",
        },
    }
    _write_json(args.summary_json, payload)
    _write_markdown(args.summary_md, payload)
    print(f"[P29_STEP16] summary={_rel(args.summary_json)} markdown={_rel(args.summary_md)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
