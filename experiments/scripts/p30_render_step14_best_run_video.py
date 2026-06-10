#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step13_reservoir_shoulder_refinement import (  # noqa: E402
    ROOT,
    _dilate,
    _load_json,
    _mean_bool_downsample,
)


STEP13C_ROOT = ROOT / "outputs/p30/step13c-rescue-on-failure-refinement-v1"
MANIFEST = STEP13C_ROOT / "p30_step13_run_manifest.json"
OUT_ROOT = ROOT / "outputs/p30/step14-condition-specific-rescue-mechanism-audit-v1/video"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a P30 Step 14 side-by-side C-field video for a selected rescue case.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--envelope-short", default="e2")
    parser.add_argument("--baseline-variant", default="baseline_target_only")
    parser.add_argument("--comparison-variant", default="gap_separated_reservoir_0p25x")
    parser.add_argument("--fps", type=int, default=3)
    parser.add_argument("--dpi", type=int, default=140)
    parser.add_argument("--keep-frames", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _select_run(manifest: dict[str, Any], *, seed: int, envelope_short: str, variant: str) -> dict[str, Any]:
    matches = [
        row
        for row in manifest["runs"]
        if int(row["seed"]) == seed
        and str(row.get("envelope_short")) == envelope_short
        and str(row["variant"]) == variant
    ]
    if len(matches) != 1:
        raise ValueError(f"expected one run for seed={seed} envelope={envelope_short} variant={variant}, got {len(matches)}")
    return matches[0]


def _load_c(run: dict[str, Any]) -> tuple[np.ndarray, list[int]]:
    with np.load(ROOT / str(run["field_dump"])) as z:
        c = np.asarray(z["post_core_pre_closure__C_field"], dtype=np.float64)
        steps = [int(step) for step in np.asarray(z["post_core_pre_closure__C_field__steps"]).tolist()]
    return c, steps


def _load_masks(run: dict[str, Any], shape: tuple[int, int]) -> dict[str, np.ndarray]:
    sidecar = _load_json(ROOT / str(run["init_sidecar"]))
    with np.load(ROOT / str(sidecar["masks_npz"])) as z:
        native = {key: np.asarray(z[key]).astype(bool) for key in z.files}
    target = _mean_bool_downsample(native["target_mask"], shape)
    reservoir = _mean_bool_downsample(native["reservoir_mask"], shape)
    near_ring = _dilate(target, 2) & ~target
    return {"target": target, "reservoir": reservoir, "near_ring": near_ring}


def _mean(frame: np.ndarray, mask: np.ndarray) -> float:
    if not np.any(mask):
        return float("nan")
    return float(np.nanmean(frame[mask]))


def _draw_contour(ax: Any, mask: np.ndarray, *, color: str, label: str, linewidth: float = 1.0) -> None:
    if not np.any(mask):
        return
    ax.contour(mask.astype(float), levels=[0.5], colors=[color], linewidths=linewidth)
    ax.plot([], [], color=color, label=label, linewidth=linewidth)


def _render_frame(
    *,
    out_path: Path,
    frame_index: int,
    step: int,
    baseline_frame: np.ndarray,
    comparison_frame: np.ndarray,
    masks: dict[str, np.ndarray],
    vmin: float,
    vmax: float,
    seed: int,
    envelope_short: str,
    baseline_variant: str,
    comparison_variant: str,
    dpi: int,
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.3), constrained_layout=True)
    panels = [
        (axes[0], baseline_frame, baseline_variant),
        (axes[1], comparison_frame, comparison_variant),
    ]
    for ax, frame, title in panels:
        im = ax.imshow(frame, cmap="magma", vmin=vmin, vmax=vmax, interpolation="nearest")
        _draw_contour(ax, masks["near_ring"], color="white", label="near ring", linewidth=0.7)
        _draw_contour(ax, masks["target"], color="cyan", label="target", linewidth=1.2)
        _draw_contour(ax, masks["reservoir"], color="lime", label="gap reservoir", linewidth=1.0)
        target_mean = _mean(frame, masks["target"])
        near_mean = _mean(frame, masks["near_ring"])
        reservoir_mean = _mean(frame, masks["reservoir"])
        near_ratio = near_mean / target_mean if np.isfinite(target_mean) and abs(target_mean) > 1e-12 else float("nan")
        reservoir_ratio = (
            reservoir_mean / target_mean if np.isfinite(reservoir_mean) and np.isfinite(target_mean) and abs(target_mean) > 1e-12 else float("nan")
        )
        ax.set_title(
            f"{title}\nC_target={target_mean:.4f}  near/target={near_ratio:.3f}  reservoir/target={reservoir_ratio:.3f}",
            fontsize=9,
        )
        ax.set_xticks([])
        ax.set_yticks([])
    fig.colorbar(im, ax=axes, shrink=0.82, label="C")
    axes[1].legend(loc="lower right", fontsize=7, framealpha=0.75)
    fig.suptitle(f"P30 Step 14 best rescue case: seed {seed}, {envelope_short.upper()}, sampled step {step}", fontsize=12)
    fig.savefig(out_path, dpi=dpi)
    plt.close(fig)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    frames_dir = out_root / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((args.manifest if args.manifest.is_absolute() else ROOT / args.manifest).read_text(encoding="utf-8"))
    baseline = _select_run(
        manifest,
        seed=args.seed,
        envelope_short=args.envelope_short,
        variant=args.baseline_variant,
    )
    comparison = _select_run(
        manifest,
        seed=args.seed,
        envelope_short=args.envelope_short,
        variant=args.comparison_variant,
    )
    baseline_c, baseline_steps = _load_c(baseline)
    comparison_c, comparison_steps = _load_c(comparison)
    if baseline_steps != comparison_steps:
        raise ValueError("baseline and comparison sampled steps differ")
    masks = _load_masks(comparison, baseline_c.shape[1:])
    vmin = float(np.nanpercentile(np.concatenate([baseline_c.ravel(), comparison_c.ravel()]), 1.0))
    vmax = float(np.nanpercentile(np.concatenate([baseline_c.ravel(), comparison_c.ravel()]), 99.5))
    frame_paths: list[Path] = []
    for index, step in enumerate(baseline_steps):
        frame_path = frames_dir / f"frame_{index:04d}.png"
        _render_frame(
            out_path=frame_path,
            frame_index=index,
            step=step,
            baseline_frame=baseline_c[index],
            comparison_frame=comparison_c[index],
            masks=masks,
            vmin=vmin,
            vmax=vmax,
            seed=args.seed,
            envelope_short=args.envelope_short,
            baseline_variant=args.baseline_variant,
            comparison_variant=args.comparison_variant,
            dpi=args.dpi,
        )
        frame_paths.append(frame_path)
    video_path = out_root / f"p30_step14_best_rescue_seed{args.seed}_{args.envelope_short}_{args.comparison_variant}.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(args.fps),
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(video_path),
    ]
    subprocess.run(cmd, cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    manifest_out = {
        "schema_name": "P30Step14BestRunVideoManifest",
        "schema_version": "1.0.0",
        "video_ref": _rel(video_path),
        "frame_count": len(frame_paths),
        "sampled_steps": baseline_steps,
        "baseline_run": baseline["row_id"],
        "comparison_run": comparison["row_id"],
        "claim_boundary": {
            "visualization_only": True,
            "no_p29_readiness_claim": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
        },
    }
    manifest_path = out_root / "p30_step14_best_rescue_video_manifest.json"
    manifest_path.write_text(json.dumps(manifest_out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if not args.keep_frames:
        shutil.rmtree(frames_dir)
    print(json.dumps(manifest_out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
