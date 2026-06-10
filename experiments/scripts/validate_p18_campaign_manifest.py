#!/usr/bin/env python3
"""Validate Paper-18 campaign manifest (Sub-Iteration 1A contract)."""

from __future__ import annotations

import argparse
from pathlib import Path

from p18_manifest import P18Error, load_json, validate_manifest_payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        required=True,
        help="Path to campaign manifest JSON.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        payload = load_json(args.manifest)
        errors = validate_manifest_payload(payload)
    except P18Error as exc:
        print(f"[FAIL] {exc.failure_code}: {exc.message}")
        return 1
    except Exception as exc:  # pragma: no cover - defensive normalization
        print(f"[FAIL] failed_manifest_validation: {exc}")
        return 1

    if errors:
        print(f"[FAIL] failed_manifest_validation ({len(errors)} error(s))")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"[OK] manifest is valid: {args.manifest.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
