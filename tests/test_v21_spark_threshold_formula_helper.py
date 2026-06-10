from __future__ import annotations

from simulations.helpers.v21_spark_threshold_formula import (
    DEFAULT_BASE,
    DEFAULT_CLOSURE_SLOPE,
    build_policy_payload,
    canonical_hash,
    compute_threshold,
    validate_coefficients,
)


def test_default_formula_matches_legacy_affine_threshold() -> None:
    for closure_softness_local in (0.0, 0.25, 0.6, 1.0):
        legacy = 0.5 - 0.35 * closure_softness_local
        resolved = compute_threshold(
            closure_softness_local=closure_softness_local,
            base=DEFAULT_BASE,
            closure_slope=DEFAULT_CLOSURE_SLOPE,
        )
        assert abs(legacy - resolved) <= 1.0e-12


def test_validate_coefficients_fail_closed_invalid_cases() -> None:
    invalid_cases = (
        {"base": -0.1, "closure_slope": 0.35},
        {"base": 1.1, "closure_slope": 0.35},
        {"base": 0.5, "closure_slope": -0.1},
        {"base": 0.2, "closure_slope": 0.4},
    )
    for case in invalid_cases:
        try:
            validate_coefficients(base=case["base"], closure_slope=case["closure_slope"])
        except ValueError:
            continue
        raise AssertionError(f"Expected invalid coefficient case to fail: {case}")


def test_policy_hash_is_canonical_and_stable() -> None:
    payload = build_policy_payload(base=DEFAULT_BASE, closure_slope=DEFAULT_CLOSURE_SLOPE)
    h1 = canonical_hash(payload)
    h2 = canonical_hash(dict(reversed(list(payload.items()))))
    assert h1 == h2
