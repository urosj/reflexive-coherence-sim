"""Shared compiled-init-field loader for v12-v16 simulators."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Tuple

import numpy as np
import torch


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _normalize_field_shape(arr: np.ndarray, nx: int, ny: int) -> Tuple[np.ndarray, str]:
    if arr.ndim != 2:
        raise ValueError(f"Compiled init field must be rank-2; got shape={arr.shape}")

    if arr.shape == (nx, ny):
        return arr, "nx_ny"

    if arr.shape == (ny, nx):
        return arr.T, "ny_nx_transposed"

    raise ValueError(
        "Compiled init field shape mismatch: "
        f"expected {(nx, ny)} (sim layout) or {(ny, nx)} (artifact layout), got {arr.shape}"
    )


def _load_manifest_summary(init_field_path: Path) -> tuple[dict[str, Any], str | None]:
    meta_path = init_field_path.with_name("meta.json")
    if not meta_path.exists():
        return {}, None

    payload = json.loads(meta_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        return {}, str(meta_path)

    summary = {
        "spec_sha256": payload.get("spec_sha256"),
        "compiler_version": payload.get("compiler_version"),
        "schema_version": payload.get("schema_version"),
    }
    return summary, str(meta_path)


def load_compiled_init_field(
    *,
    init_field_path: str,
    key: str,
    nx: int,
    ny: int,
    device: torch.device,
    c_min: float,
    c_max: float,
    init_flux_hints: str = "off",
) -> tuple[torch.Tensor, Dict[str, Any], Dict[str, torch.Tensor]]:
    """Load compiled init field and provenance/hints.

    Returns `(C_tensor, provenance, hints)` where `hints` may contain `J0_hint_x` and
    `J0_hint_y` only when requested and present.
    """
    path = Path(init_field_path).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"--init-field path does not exist: {path}")

    with np.load(path) as data:
        if key not in data:
            raise KeyError(f"--init-field-key {key!r} not found in {path}; keys={list(data.files)}")

        raw = np.asarray(data[key], dtype=np.float32)
        raw, layout = _normalize_field_shape(raw, nx=nx, ny=ny)

        if not np.isfinite(raw).all():
            raise ValueError(f"Compiled init field contains non-finite values: {path}")

        np.clip(raw, c_min, c_max, out=raw)
        c_tensor = torch.from_numpy(raw).to(device=device, dtype=torch.float32)

        hints: Dict[str, torch.Tensor] = {}
        if init_flux_hints == "on":
            for hint_key in ("J0_hint_x", "J0_hint_y"):
                if hint_key not in data:
                    continue
                hint_raw = np.asarray(data[hint_key], dtype=np.float32)
                hint_raw, _ = _normalize_field_shape(hint_raw, nx=nx, ny=ny)
                if not np.isfinite(hint_raw).all():
                    raise ValueError(f"{hint_key} contains non-finite values: {path}")
                hints[hint_key] = torch.from_numpy(hint_raw).to(device=device, dtype=torch.float32)

    manifest_summary, meta_path = _load_manifest_summary(path)
    provenance = {
        "init_source": "compiled_field",
        "init_field_path": str(path),
        "init_field_sha256": _sha256_file(path),
        "init_field_key": key,
        "init_field_layout": layout,
        "init_flux_hints_mode": init_flux_hints,
        "init_flux_hints_loaded": bool("J0_hint_x" in hints and "J0_hint_y" in hints),
        "init_field_manifest_summary": manifest_summary,
        "init_field_meta_path": meta_path,
    }
    return c_tensor, provenance, hints
