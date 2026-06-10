#!/usr/bin/env python3
"""Validate Paper-15 LandscapeSpec files or fixture arrays."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, List, Mapping

from landscape_schema import SUPPORTED_SCHEMA_VERSIONS, validate_specs


DEFAULT_GLOB = "configs/landscapes/*.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--spec",
        type=Path,
        action="append",
        default=[],
        help="Path to one LandscapeSpec JSON file. Can be passed multiple times.",
    )
    parser.add_argument(
        "--spec-glob",
        type=str,
        default=DEFAULT_GLOB,
        help="Glob used when --spec is not provided.",
    )
    parser.add_argument(
        "--non-strict-version",
        action="store_true",
        help="Allow schema_version mismatch while validating structure/types.",
    )
    return parser.parse_args()


def _load_json(path: Path) -> Mapping[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    if not isinstance(payload, dict):
        raise ValueError(f"{path}: expected top-level JSON object")
    return payload


def _resolve_paths(args: argparse.Namespace) -> List[Path]:
    if args.spec:
        return [p.resolve() for p in args.spec]
    return sorted(Path(".").glob(args.spec_glob))


def main() -> int:
    args = parse_args()
    paths = _resolve_paths(args)
    if not paths:
        raise ValueError("No spec files found. Pass --spec or adjust --spec-glob.")

    specs: List[Mapping[str, Any]] = []
    for path in paths:
        specs.append(_load_json(path))

    errors = validate_specs(
        specs,
        strict_schema_version=not args.non_strict_version,
    )

    if errors:
        print(f"[FAIL] {len(errors)} validation error(s)")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"[OK] validated {len(specs)} spec file(s) "
        f"against supported schema_version set={sorted(SUPPORTED_SCHEMA_VERSIONS)!r}"
    )
    for path in paths:
        print(f"  - {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
