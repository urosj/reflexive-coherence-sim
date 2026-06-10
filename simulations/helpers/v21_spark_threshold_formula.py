"""Section-3A spark-threshold affine formula helpers for v21."""

from __future__ import annotations

import hashlib
import json
from typing import Any

POLICY_ID = "v21_spark_threshold_affine_formula_v1"
SCHEMA_ID = "v21_spark_threshold_affine_formula_v1"
CANONICALIZATION = "json_sorted_keys_no_whitespace_utf8_sha256"
FORMULA_EXPRESSION = "spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local"
DEFAULT_BASE = 0.5
DEFAULT_CLOSURE_SLOPE = 0.35


def validate_coefficients(*, base: float, closure_slope: float) -> None:
    if not (0.0 <= float(base) <= 1.0):
        raise ValueError("--spark-threshold-base must be in [0, 1]")
    if float(closure_slope) < 0.0:
        raise ValueError("--spark-threshold-closure-slope must be >= 0")
    # Require full closure-softness sweep to stay in [0,1] for fail-closed stability.
    if not (0.0 <= float(base) - float(closure_slope) <= 1.0):
        raise ValueError(
            "--spark-threshold-base - --spark-threshold-closure-slope must be in [0, 1] "
            "to keep threshold valid at closure_softness_local=1"
        )


def compute_threshold(*, closure_softness_local: float, base: float, closure_slope: float) -> float:
    return float(base) - float(closure_slope) * float(closure_softness_local)


def build_policy_payload(*, base: float, closure_slope: float) -> dict[str, Any]:
    return {
        "schema_id": SCHEMA_ID,
        "policy_id": POLICY_ID,
        "formula_kind": "affine_closure_softness",
        "formula_expression": FORMULA_EXPRESSION,
        "spark_threshold_base": float(base),
        "spark_threshold_closure_slope": float(closure_slope),
    }


def canonical_hash(payload: dict[str, Any]) -> str:
    canonical = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
