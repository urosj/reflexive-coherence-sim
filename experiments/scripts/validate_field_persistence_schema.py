#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from field_persistence_schema import (
    REQUIRED_SERIES_KEYS,
    SCHEMA_VERSION,
    validate_field_scores_packet,
)


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Validate Paper-13B field persistence packet.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--scores-json", type=Path, help="Path to field_scores.json")
    g.add_argument("--artifact-dir", type=Path, help="Run directory containing field_scores.json")
    ap.add_argument(
        "--check-series",
        action="store_true",
        help="Also validate required arrays in field_series.npz (if path exists in packet).",
    )
    return ap.parse_args()


def _resolve_scores_path(args: argparse.Namespace) -> Path:
    if args.scores_json is not None:
        return args.scores_json.expanduser().resolve()
    return (args.artifact_dir.expanduser().resolve() / "field_scores.json")


def _validate_series(series_path: Path) -> list[str]:
    errors: list[str] = []
    if not series_path.exists():
        return [f"field_series missing: {series_path}"]
    try:
        with np.load(series_path) as data:
            for key in REQUIRED_SERIES_KEYS:
                if key not in data:
                    errors.append(f"missing series key: {key}")
    except Exception as exc:
        errors.append(f"field_series load error: {exc}")
    return errors


def main() -> int:
    args = _parse_args()
    scores_path = _resolve_scores_path(args)
    if not scores_path.exists():
        print(f"[FAIL] field_scores not found: {scores_path}")
        return 1

    try:
        payload: Any = json.loads(scores_path.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[FAIL] field_scores parse error: {exc}")
        return 1

    if not isinstance(payload, dict):
        print("[FAIL] field_scores must be a JSON object")
        return 1

    errors = validate_field_scores_packet(payload)
    if args.check_series:
        series_path_raw = payload.get("paths", {}).get("field_series_npz")
        if isinstance(series_path_raw, str) and series_path_raw:
            errors.extend(_validate_series(Path(series_path_raw)))
        else:
            errors.append("paths.field_series_npz missing or invalid")

    if errors:
        print(f"[FAIL] {len(errors)} validation error(s)")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"[OK] validated field persistence packet "
        f"(schema_version={SCHEMA_VERSION}, scores={scores_path})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
