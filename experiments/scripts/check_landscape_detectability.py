#!/usr/bin/env python3
"""Run pre-PDE detectability gate for compiled landscape seeds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from landscape_compiler_core import (
    detectability_metrics,
    dump_meta_json,
    evaluate_expectations,
    family_expectations,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-field", type=Path, required=True, help="Path to compiled init_field.npz")
    parser.add_argument("--spec", type=Path, default=None, help="Optional LandscapeSpec JSON to run declaration-aware detectors")
    parser.add_argument("--family", type=str, required=True, help="Family name (Cell-0..Cell-4)")
    parser.add_argument("--report-out", type=Path, default=None, help="Output JSON report path")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on detectability mismatch")
    return parser.parse_args()


def _load_npz(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as data:
        required = ["C0", "ridge_mask", "valley_mask", "basin_labels"]
        missing = [k for k in required if k not in data]
        if missing:
            raise ValueError(f"Missing required keys in {path}: {missing}")
        return {
            "C0": np.asarray(data["C0"], dtype=np.float32),
            "ridge_mask": np.asarray(data["ridge_mask"], dtype=bool),
            "valley_mask": np.asarray(data["valley_mask"], dtype=bool),
            "basin_labels": np.asarray(data["basin_labels"], dtype=np.int32),
        }


def main() -> int:
    args = parse_args()
    fields = _load_npz(args.init_field)
    spec_payload = None
    if args.spec is not None:
        spec_payload = json.loads(args.spec.read_text(encoding="utf-8"))

    metrics = detectability_metrics(
        fields["C0"],
        fields["ridge_mask"],
        fields["valley_mask"],
        fields["basin_labels"],
        spec=spec_payload,
    )
    expected = family_expectations(args.family)
    passed, failures = evaluate_expectations(metrics, expected)

    report: dict[str, Any] = {
        "family": args.family,
        "init_field": str(args.init_field),
        "passed": bool(passed),
        "expected": expected,
        "metrics": metrics,
        "failures": failures,
    }

    out_path = args.report_out
    if out_path is None:
        out_path = args.init_field.with_name("detectability_report.json")
    dump_meta_json(out_path, report)

    if passed:
        print(f"[OK] detectability pass: {args.family}")
        print(f"[OK] report={out_path}")
        return 0

    print(f"[FAIL] detectability mismatch: {args.family}")
    for line in failures:
        print(f"  - {line}")
    print(f"[FAIL] report={out_path}")
    if args.strict:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
