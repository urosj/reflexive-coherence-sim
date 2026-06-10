#!/usr/bin/env python3
"""Compile a LandscapeSpec into a compiled init-field artifact (`init_field.npz`)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from landscape_compiler_core import compile_from_spec_path, save_compiled_artifact


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True, help="Path to LandscapeSpec JSON file")
    parser.add_argument("--nx", type=int, required=True, help="Grid size in x")
    parser.add_argument("--ny", type=int, required=True, help="Grid size in y")
    parser.add_argument("--dx", type=float, default=0.1, help="Grid spacing")
    parser.add_argument("--out", type=Path, required=True, help="Output directory")
    parser.add_argument("--preview", action="store_true", help="Write debug-only preview PNG")
    parser.add_argument(
        "--representation-adequacy-config",
        type=Path,
        help="Optional P26 representation-adequacy opt-in JSON sidecar request",
    )
    return parser.parse_args()


def _write_preview(path: Path, c0: np.ndarray, ridge: np.ndarray, valley: np.ndarray) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return

    fig, axes = plt.subplots(1, 3, figsize=(12, 4), constrained_layout=True)
    axes[0].imshow(c0, cmap="viridis")
    axes[0].set_title("C0")
    axes[0].axis("off")

    axes[1].imshow(ridge, cmap="gray")
    axes[1].set_title("ridge_mask")
    axes[1].axis("off")

    axes[2].imshow(valley, cmap="gray")
    axes[2].set_title("valley_mask")
    axes[2].axis("off")

    fig.savefig(path, dpi=120)
    plt.close(fig)


def main() -> int:
    args = parse_args()
    if args.nx <= 0 or args.ny <= 0:
        raise ValueError("--nx and --ny must be > 0")
    if args.dx <= 0:
        raise ValueError("--dx must be > 0")

    payload = compile_from_spec_path(args.spec, nx=args.nx, ny=args.ny, dx=args.dx)
    compiled = payload["compiled"]
    representation_adequacy = None
    if args.representation_adequacy_config is not None:
        representation_adequacy = json.loads(
            args.representation_adequacy_config.read_text(encoding="utf-8")
        )

    meta = save_compiled_artifact(
        out_dir=args.out,
        spec_path=args.spec,
        spec_sha256=payload["spec_sha256"],
        nx=args.nx,
        ny=args.ny,
        dx=args.dx,
        compiled=compiled,
        compile_seconds=payload["compile_seconds"],
        representation_adequacy=representation_adequacy,
    )

    if args.preview:
        _write_preview(
            args.out / "preview.png",
            np.asarray(compiled["C0"], dtype=np.float32),
            np.asarray(compiled["ridge_mask"], dtype=np.uint8),
            np.asarray(compiled["valley_mask"], dtype=np.uint8),
        )

    print(f"[OK] compiled spec={args.spec}")
    print(f"[OK] init_field={args.out / 'init_field.npz'}")
    print(f"[OK] meta={args.out / 'meta.json'}")
    if meta.get("representation_adequacy", {}).get("sidecar_path"):
        print(f"[OK] p26_adequacy={meta['representation_adequacy']['sidecar_path']}")
    print(f"[OK] compile_seconds={meta['compile_seconds']:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
