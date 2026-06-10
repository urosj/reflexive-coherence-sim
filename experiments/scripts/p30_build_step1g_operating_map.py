#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "outputs/p30/step1g-selected-shape-operating-map-v1"
P30_ROOT = ROOT / "outputs/p30"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _mean_bool_downsample(mask: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    mask = np.asarray(mask).astype(bool)
    if mask.shape == shape:
        return mask
    sy = mask.shape[0] // shape[0]
    sx = mask.shape[1] // shape[1]
    if sy <= 0 or sx <= 0 or mask.shape[0] % shape[0] or mask.shape[1] % shape[1]:
        raise ValueError(f"cannot block-downsample mask {mask.shape} to {shape}")
    block = mask.reshape(shape[0], sy, shape[1], sx)
    return block.mean(axis=(1, 3)) > 0.25


def _dilate(mask: np.ndarray, iterations: int) -> np.ndarray:
    out = np.asarray(mask).astype(bool)
    for _ in range(iterations):
        m = out
        out = (
            m
            | np.roll(m, 1, axis=0)
            | np.roll(m, -1, axis=0)
            | np.roll(m, 1, axis=1)
            | np.roll(m, -1, axis=1)
            | np.roll(np.roll(m, 1, axis=0), 1, axis=1)
            | np.roll(np.roll(m, 1, axis=0), -1, axis=1)
            | np.roll(np.roll(m, -1, axis=0), 1, axis=1)
            | np.roll(np.roll(m, -1, axis=0), -1, axis=1)
        )
        out[0, :] = out[-1, :] = out[:, 0] = out[:, -1] = False
    return out


def _erode(mask: np.ndarray, iterations: int) -> np.ndarray:
    return ~_dilate(~np.asarray(mask).astype(bool), iterations)


def _safe_mean(arr: np.ndarray, mask: np.ndarray) -> float:
    if not np.any(mask):
        return float("nan")
    return float(np.nanmean(arr[mask]))


def _centroid(arr: np.ndarray, mask: np.ndarray) -> list[float] | None:
    if not np.any(mask):
        return None
    vals = np.where(mask, arr, 0.0).astype(np.float64)
    mass = float(vals.sum())
    if not np.isfinite(mass) or mass <= 0.0:
        return None
    yy, xx = np.indices(arr.shape, dtype=np.float64)
    return [float((xx * vals).sum() / mass), float((yy * vals).sum() / mass)]


def _dist(a: list[float] | None, b: list[float] | None) -> float | None:
    if a is None or b is None:
        return None
    return float(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5)


def _target_concentration(arr: np.ndarray, mask: np.ndarray) -> float | None:
    vals = arr[mask]
    if vals.size < 4:
        return None
    mean = float(np.nanmean(vals))
    if not np.isfinite(mean) or abs(mean) < 1e-12:
        return None
    top_n = max(1, int(round(vals.size * 0.10)))
    top = np.partition(vals, vals.size - top_n)[-top_n:]
    return float(np.nanmean(top) / mean)


def _classify(row: dict[str, Any]) -> str:
    final_contrast = row["final_contrast"]
    target_ret = row["target_retention_ratio"]
    spill_ratio = row["near_ring_to_target_final_ratio"]
    concentration = row.get("target_top10_over_mean_final")
    if final_contrast <= 0.0:
        return "suppression_or_contrast_reversal"
    if target_ret < 1.0:
        return "target_depletion"
    if concentration is not None and concentration >= 2.5:
        return "basin_bottom_concentration"
    if spill_ratio is not None and spill_ratio >= 0.75:
        return "spill_or_background_lane_competition"
    if target_ret >= 1.5 and final_contrast >= 0.03:
        return "viable_target_lane"
    return "weak_positive_or_transition"


def _candidate_class(row: dict[str, Any]) -> str:
    lane = row["lane_class"]
    if lane == "viable_target_lane" and row["background_value"] >= 0.15 and row["background_value"] <= 0.30:
        return "stable_candidate_core"
    if lane in {"weak_positive_or_transition", "target_depletion"}:
        return "transition_candidate"
    if lane in {"suppression_or_contrast_reversal", "spill_or_background_lane_competition"}:
        return "suppression_candidate"
    if lane == "basin_bottom_concentration":
        return "pocket_candidate_requires_separate_tracking"
    return "incomparable_candidate"


def _field_dump_from_manifest_run(run: dict[str, Any], run_root: Path) -> Path | None:
    field = run.get("field_dump")
    if isinstance(field, str) and field:
        path = ROOT / field
        if path.exists():
            return path
    telemetry = run_root / str(run.get("regime", "")) / "run" / "telemetry"
    matches = sorted(telemetry.glob("*.fields.npz"), key=lambda p: p.stat().st_mtime)
    return matches[-1] if matches else None


def _analyze_run(run_root: Path, manifest: dict[str, Any], run: dict[str, Any]) -> dict[str, Any] | None:
    regime = str(run.get("regime") or "B1_matched_background")
    sidecar_ref = run.get("init_sidecar")
    if isinstance(sidecar_ref, str) and sidecar_ref:
        sidecar_path = ROOT / sidecar_ref
    else:
        sidecar_path = run_root / regime / "init" / "init_field.json"
    if not sidecar_path.exists():
        return None
    sidecar = _load_json(sidecar_path)
    field_path = _field_dump_from_manifest_run(run, run_root)
    if field_path is None or not field_path.exists():
        return None
    mask_path = ROOT / str(sidecar["foreground_mask_npz"])
    if not mask_path.exists():
        return None

    with np.load(field_path) as fields:
        c = fields["post_core_pre_closure__C_field"].astype(np.float64)
        steps = fields["post_core_pre_closure__C_field__steps"].astype(int).tolist()
    with np.load(mask_path) as masks:
        mask_native = masks["mask"].astype(bool)

    target = _mean_bool_downsample(mask_native, c.shape[1:])
    core = _erode(target, 1)
    if not np.any(core):
        core = target
    near = _dilate(target, 3) & ~target
    far = ~_dilate(target, 10)
    first = c[0]
    final = c[-1]
    target_first = _safe_mean(first, target)
    target_final = _safe_mean(final, target)
    far_first = _safe_mean(first, far)
    far_final = _safe_mean(final, far)
    near_first = _safe_mean(first, near)
    near_final = _safe_mean(final, near)
    core_final = _safe_mean(final, core)
    final_contrast = target_final - far_final
    first_contrast = target_first - far_first
    target_ret = target_final / target_first if abs(target_first) > 1e-12 else float("nan")
    contrast_ret = final_contrast / first_contrast if abs(first_contrast) > 1e-12 else float("nan")
    near_ratio = near_final / target_final if abs(target_final) > 1e-12 else None
    cent_first = _centroid(first, target)
    cent_final = _centroid(final, target)
    row: dict[str, Any] = {
        "run_id": run_root.name if run_root.name.startswith(("bg", "nx")) else regime,
        "campaign_id": manifest.get("campaign_id", run_root.name),
        "step_source": manifest.get("step_id", "unknown"),
        "regime": regime,
        "shape_id": sidecar.get("target_region"),
        "resolution": int(sidecar.get("nx", c.shape[-1])),
        "window_length": int(manifest.get("runtime", {}).get("steps", steps[-1] if steps else 0)),
        "sampled_steps": steps,
        "field_dump": _rel(field_path),
        "background_value": float(sidecar.get("background_value", 0.0)),
        "foreground_delta": float(sidecar.get("foreground_delta", 0.0)),
        "local_foreground_background_ratio": sidecar.get("foreground_to_local_background_ratio"),
        "total_background_mass": sidecar.get("background_C_mass"),
        "foreground_added_mass": sidecar.get("foreground_added_C_mass"),
        "mask_support_size_native": int(sidecar.get("primitive", {}).get("mask_cells", int(mask_native.sum()))),
        "mask_support_size_sampled": int(target.sum()),
        "saturation_headroom": float(1.0 - float(sidecar.get("C0_max", 0.0))),
        "target_mean_first_sample": target_first,
        "target_mean_final": target_final,
        "far_background_mean_first_sample": far_first,
        "far_background_mean_final": far_final,
        "near_ring_mean_first_sample": near_first,
        "near_ring_mean_final": near_final,
        "core_mean_final": core_final,
        "target_retention_ratio": target_ret,
        "contrast_retention_ratio": contrast_ret,
        "final_contrast": final_contrast,
        "near_ring_to_target_final_ratio": near_ratio,
        "target_centroid_shift_sampled_px": _dist(cent_first, cent_final),
        "target_top10_over_mean_final": _target_concentration(final, target),
    }
    row["lane_class"] = _classify(row)
    row["stability_search_class"] = _candidate_class(row)
    return row


def _collect_rows() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for manifest_path in sorted(P30_ROOT.glob("step1*/**/p30_step1b_run_manifest.json")):
        manifest = _load_json(manifest_path)
        run_root = manifest_path.parent
        for run in manifest.get("runs", []):
            row = _analyze_run(run_root, manifest, run)
            if row is None:
                continue
            key = row["field_dump"]
            if key in seen:
                continue
            seen.add(key)
            rows.append(row)
    rows.sort(
        key=lambda r: (
            int(r["window_length"]),
            int(r["resolution"]),
            float(r["background_value"]),
            float(r["foreground_delta"]),
            str(r["field_dump"]),
        )
    )
    return rows


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return dict(sorted(out.items()))


def _top(rows: list[dict[str, Any]], key: str, limit: int = 10, reverse: bool = True) -> list[dict[str, Any]]:
    good = [r for r in rows if isinstance(r.get(key), (int, float)) and np.isfinite(float(r[key]))]
    good.sort(key=lambda r: float(r[key]), reverse=reverse)
    keep = []
    for row in good[:limit]:
        keep.append(
            {
                "run_id": row["run_id"],
                "resolution": row["resolution"],
                "background_value": row["background_value"],
                "foreground_delta": row["foreground_delta"],
                "target_retention_ratio": row["target_retention_ratio"],
                "final_contrast": row["final_contrast"],
                "lane_class": row["lane_class"],
                "stability_search_class": row["stability_search_class"],
            }
        )
    return keep


def _write_md(out_dir: Path, summary: dict[str, Any]) -> None:
    rows = summary["rows"]
    top_core = [r for r in rows if r["stability_search_class"] == "stable_candidate_core"][:12]
    suppression = [r for r in rows if r["stability_search_class"] == "suppression_candidate"][:12]
    pockets = [r for r in rows if r["stability_search_class"] == "pocket_candidate_requires_separate_tracking"]
    transition = [r for r in rows if r["stability_search_class"] == "transition_candidate"][:12]
    lines = [
        "# P30 Step 1G - Selected-Shape Operating Map",
        "",
        "Date: 2026-05-19",
        "",
        "## Purpose",
        "",
        "Step 1G converts the Step 1B-1F probes into an operating map for later stability search.",
        "It is an ecology-method artifact, not a new simulation campaign and not a learning/aftereffect claim.",
        "",
        "## Counts",
        "",
        f"- rows analyzed: `{len(rows)}`",
        f"- lane classes: `{summary['lane_class_counts']}`",
        f"- stability-search classes: `{summary['stability_search_class_counts']}`",
        "",
        "## Current Stable-Candidate Core",
        "",
        "| run | nx | bg | fg | target ret | final contrast | lane |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in top_core:
        lines.append(
            f"| {row['run_id']} | {row['resolution']} | {row['background_value']:.3f} | "
            f"{row['foreground_delta']:.4f} | {row['target_retention_ratio']:.3f} | "
            f"{row['final_contrast']:.5f} | {row['lane_class']} |"
        )
    lines.extend(
        [
            "",
            "## Suppression / Failure Candidates",
            "",
            "| run | nx | bg | fg | target ret | final contrast | lane |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for row in suppression:
        lines.append(
            f"| {row['run_id']} | {row['resolution']} | {row['background_value']:.3f} | "
            f"{row['foreground_delta']:.4f} | {row['target_retention_ratio']:.3f} | "
            f"{row['final_contrast']:.5f} | {row['lane_class']} |"
        )
    lines.extend(
        [
            "",
        "## Interpretation",
        "",
        "The first operating map supports the earlier boundary: stability is not a scalar statistic.",
        "The candidate middle band is a regime where target retention and target/background contrast remain positive without immediate contrast reversal.",
        "Suppression rows, especially high per-cell backgrounds and matched-total-mass low-resolution rows, should be used as failure-mode comparators.",
        "",
        "## Lane-Audit Findings",
        "",
        "### Good-Middle Candidate",
        "",
        "The strongest current middle-band candidate is not simply the row with largest retention.",
        "It is the set where the target remains brighter than far background while the immediate near-ring does not fully catch up to the target.",
        "In this first map, that mostly means `512x512` rows around `bg=0.25-0.30`, plus a `256x256 bg=0.30` row.",
        "",
        "Diagnostic signature:",
        "",
        "```text",
        "target_retention > 1.5",
        "final_contrast > 0.03",
        "near_ring_to_target_final_ratio mostly about 0.58-0.70",
        "target concentration not extreme for the best rows",
        "```",
        "",
        "Interpretation: the target lane remains distinguishable from background and near-ring spill, without becoming purely a narrow pocket.",
        "",
        "### Spill / Background-Lane Competition",
        "",
        "Several rows retain positive target contrast but the near ring becomes too competitive with the target.",
        "These are not clean stable-mask rows; they indicate spreading into the surrounding lane or background-supported competition.",
        "",
        "Diagnostic signature:",
        "",
        "```text",
        "final_contrast positive",
        "near_ring_to_target_final_ratio >= 0.75",
        "target may retain but not remain locally distinct enough",
        "```",
        "",
        "This explains why some rows look statistically decent but should not yet be treated as stable authored-mask support.",
        "",
        "### Suppression / Contrast Reversal",
        "",
        "High-background rows around `bg=0.45-0.50`, and the matched-total-mass `128x128 bg=0.80` row, suppress or reverse foreground contrast.",
        "The target no longer remains a distinct foreground lane.",
        "",
        "Diagnostic signature:",
        "",
        "```text",
        "final_contrast <= 0",
        "target_retention < 1",
        "near ring approximately equals target",
        "```",
        "",
        "Interpretation: local overfilling or low headroom swallows the foreground distinction.",
        "",
        "### Pocket-Collapse Candidates",
        "",
        "Rows with `bg=0.30` and higher ratios (`0.20`, `0.40`) show target-positive behavior but elevated target concentration.",
        "Those are not necessarily bad; they may be evolved-pocket candidates rather than authored-mask stability candidates.",
        "",
        "Diagnostic signature:",
        "",
        "```text",
        "target_top10_over_mean_final >= 2.5",
        "positive contrast remains",
        "support may be concentrated into a smaller substructure",
        "```",
        "",
        "These rows should be tracked with pocket-fingerprint methods before using them for stability claims.",
        "",
        "## Transition Candidates",
        "",
        "| run | nx | bg | fg | target ret | final contrast | lane |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for row in transition:
        lines.append(
            f"| {row['run_id']} | {row['resolution']} | {row['background_value']:.3f} | "
            f"{row['foreground_delta']:.4f} | {row['target_retention_ratio']:.3f} | "
            f"{row['final_contrast']:.5f} | {row['lane_class']} |"
        )
    lines.extend(
        [
            "",
            "## Pocket Candidates",
            "",
            "| run | nx | bg | fg | target ret | final contrast | concentration | near/target |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in pockets:
        lines.append(
            f"| {row['run_id']} | {row['resolution']} | {row['background_value']:.3f} | "
            f"{row['foreground_delta']:.4f} | {row['target_retention_ratio']:.3f} | "
            f"{row['final_contrast']:.5f} | {row['target_top10_over_mean_final']:.3f} | "
            f"{row['near_ring_to_target_final_ratio']:.3f} |"
        )
    lines.extend(
        [
            "",
            "The lane audit here is coarse. It uses target mask, near-ring, far-background, centroid shift, and target concentration.",
            "It is sufficient for selecting the next qualitative inspection rows, but not for final landscape design rules.",
            "",
            "## Boundary",
            "",
            "Single seed, E1-only, selected baffle shape. No final scaling law, no aftereffect claim, no learning claim.",
            "",
        ]
    )
    (out_dir / "p30_step1g_operating_map.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    out_dir = DEFAULT_OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = _collect_rows()
    summary = {
        "schema_name": "P30Step1GSelectedShapeOperatingMap",
        "schema_version": "1.0.0",
        "scope": "existing_step1b_to_step1f_artifacts_single_seed_e1_selected_baffle",
        "rows": rows,
        "lane_class_counts": _counts(rows, "lane_class"),
        "stability_search_class_counts": _counts(rows, "stability_search_class"),
        "top_by_final_contrast": _top(rows, "final_contrast"),
        "top_by_target_retention": _top(rows, "target_retention_ratio"),
        "claim_boundary": {
            "single_seed_e1_only": True,
            "selected_shape_only": True,
            "no_final_scaling_law": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
        },
    }
    (out_dir / "p30_step1g_operating_map.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _write_md(out_dir, summary)
    print(f"rows={len(rows)}")
    print(f"lane_class_counts={summary['lane_class_counts']}")
    print(f"stability_search_class_counts={summary['stability_search_class_counts']}")
    print(_rel(out_dir / "p30_step1g_operating_map.md"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
