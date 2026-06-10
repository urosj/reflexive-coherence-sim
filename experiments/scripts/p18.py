#!/usr/bin/env python3
"""Paper-18 CLI (Sub-Iteration 1A: manifest lock + hash artifacts)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from p18_manifest import P18Error, load_json, lock_manifest, validate_manifest_payload


def _emit_error(exc: P18Error) -> int:
    print(
        json.dumps(
            {
                "status": "error",
                "failure_code": exc.failure_code,
                "message": exc.message,
            },
            sort_keys=True,
        )
    )
    return 2


def cmd_validate_manifest(args: argparse.Namespace) -> int:
    try:
        payload = load_json(args.manifest)
        errors = validate_manifest_payload(payload)
        if errors:
            raise P18Error(
                "failed_manifest_validation",
                "; ".join(errors),
            )
    except P18Error as exc:
        return _emit_error(exc)
    except Exception as exc:  # pragma: no cover - defensive normalization
        return _emit_error(P18Error("failed_manifest_validation", str(exc)))

    print(
        json.dumps(
            {
                "status": "ok",
                "command": "validate-manifest",
                "manifest": str(args.manifest.resolve()),
            },
            sort_keys=True,
        )
    )
    return 0


def cmd_lock_manifest(args: argparse.Namespace) -> int:
    try:
        result = lock_manifest(
            manifest_path=args.manifest.resolve(),
            out_root=args.out.resolve(),
            policy_bundle_path=(args.policy_bundle.resolve() if args.policy_bundle else None),
            threshold_bundle_path=(
                args.threshold_bundle.resolve() if args.threshold_bundle else None
            ),
        )
    except P18Error as exc:
        return _emit_error(exc)
    except Exception as exc:  # pragma: no cover - defensive normalization
        return _emit_error(P18Error("failed_lock_generation", str(exc)))

    print(
        json.dumps(
            {
                "status": "ok",
                "command": "lock-manifest",
                **result,
            },
            sort_keys=True,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_validate = sub.add_parser(
        "validate-manifest",
        help="Validate campaign manifest schema + required fields.",
    )
    p_validate.add_argument("--manifest", type=Path, required=True)
    p_validate.set_defaults(func=cmd_validate_manifest)

    p_lock = sub.add_parser(
        "lock-manifest",
        help="Validate and lock campaign manifest; emit hash artifacts + 1A.done.json.",
    )
    p_lock.add_argument("--manifest", type=Path, required=True)
    p_lock.add_argument(
        "--out",
        type=Path,
        required=True,
        help="Campaign output root (writes manifest/ and reports/ under this path).",
    )
    p_lock.add_argument(
        "--policy-bundle",
        type=Path,
        default=None,
        help="Optional explicit policy bundle path override; otherwise resolved by bundle_id.",
    )
    p_lock.add_argument(
        "--threshold-bundle",
        type=Path,
        default=None,
        help="Optional explicit threshold bundle path override; otherwise resolved by bundle_id.",
    )
    p_lock.set_defaults(func=cmd_lock_manifest)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
