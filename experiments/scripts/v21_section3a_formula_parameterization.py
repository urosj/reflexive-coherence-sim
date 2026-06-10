#!/usr/bin/env python3
"""Paper-21 Section-3A spark-threshold formula parameterization audit."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulations.helpers.v21_spark_threshold_formula import (
    CANONICALIZATION,
    DEFAULT_BASE,
    DEFAULT_CLOSURE_SLOPE,
    FORMULA_EXPRESSION,
    POLICY_ID,
    SCHEMA_ID as FORMULA_SCHEMA_ID,
    build_policy_payload,
    canonical_hash,
    compute_threshold,
    validate_coefficients,
)

SCHEMA_ID = "v21_section3a_formula_parameterization_v1"
POLICY_ID_REPORT = "v21_section3a_formula_parameterization_audit_v1"

SOURCE_REQUIRED_TOKENS: tuple[str, ...] = (
    '"--spark-threshold-base",',
    '"--spark-threshold-closure-slope",',
    "validate_spark_threshold_coefficients(",
    "spark_threshold_base   = float(ARGS.spark_threshold_base)",
    "spark_threshold_closure_slope = float(ARGS.spark_threshold_closure_slope)",
    "spark_threshold = compute_spark_threshold(",
)

RUN_SUMMARY_PROVENANCE_TOKENS: tuple[str, ...] = (
    '"spark_threshold_policy_id": SPARK_THRESHOLD_FORMULA_POLICY_ID,',
    '"spark_threshold_policy_hash": SPARK_THRESHOLD_FORMULA_POLICY_HASH,',
    '"spark_threshold_policy_hash_canonicalization": SPARK_THRESHOLD_FORMULA_CANONICALIZATION,',
    '"spark_threshold_formula": SPARK_THRESHOLD_FORMULA_EXPRESSION,',
    '"spark_threshold_base": float(spark_threshold_base),',
    '"spark_threshold_closure_slope": float(spark_threshold_closure_slope),',
)

SNAPSHOT_META_PROVENANCE_TOKENS: tuple[str, ...] = (
    "'spark_threshold_policy_id': SPARK_THRESHOLD_FORMULA_POLICY_ID,",
    "'spark_threshold_policy_hash': SPARK_THRESHOLD_FORMULA_POLICY_HASH,",
    "'spark_threshold_policy_hash_canonicalization': SPARK_THRESHOLD_FORMULA_CANONICALIZATION,",
    "'spark_threshold_formula': SPARK_THRESHOLD_FORMULA_EXPRESSION,",
    "'spark_threshold_base': spark_threshold_base,",
    "'spark_threshold_closure_slope': spark_threshold_closure_slope,",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _find_missing_tokens(source_text: str, tokens: tuple[str, ...]) -> list[str]:
    return [token for token in tokens if token not in source_text]


def _check_invalid_coefficients_fail_closed() -> tuple[bool, list[str]]:
    failures: list[str] = []
    bad_cases = (
        {"base": -0.1, "closure_slope": 0.35},
        {"base": 1.1, "closure_slope": 0.35},
        {"base": 0.5, "closure_slope": -0.1},
        {"base": 0.2, "closure_slope": 0.4},
    )
    for case in bad_cases:
        try:
            validate_coefficients(base=float(case["base"]), closure_slope=float(case["closure_slope"]))
        except ValueError:
            continue
        failures.append(f"expected_fail_missing_for_case:{case}")
    return len(failures) == 0, failures


def _default_equivalence() -> dict[str, Any]:
    points = [0.0, 0.25, 0.6, 1.0]
    rows: list[dict[str, Any]] = []
    max_abs_delta = 0.0
    for x in points:
        legacy = 0.5 - 0.35 * x
        parameterized = compute_threshold(
            closure_softness_local=x,
            base=DEFAULT_BASE,
            closure_slope=DEFAULT_CLOSURE_SLOPE,
        )
        delta = abs(parameterized - legacy)
        max_abs_delta = max(max_abs_delta, delta)
        rows.append(
            {
                "closure_softness_local": x,
                "legacy_threshold": legacy,
                "parameterized_threshold": parameterized,
                "abs_delta": delta,
            }
        )
    return {
        "points": rows,
        "max_abs_delta": max_abs_delta,
        "equivalent_within_tol": max_abs_delta <= 1.0e-12,
    }


def build_report(*, sim_source_text: str, formula_policy_payload: dict[str, Any], sim_source_path: str, formula_policy_path: str) -> dict[str, Any]:
    missing_source_tokens = _find_missing_tokens(sim_source_text, SOURCE_REQUIRED_TOKENS)
    missing_run_summary_tokens = _find_missing_tokens(sim_source_text, RUN_SUMMARY_PROVENANCE_TOKENS)
    missing_snapshot_meta_tokens = _find_missing_tokens(sim_source_text, SNAPSHOT_META_PROVENANCE_TOKENS)

    expected_policy_payload = build_policy_payload(base=DEFAULT_BASE, closure_slope=DEFAULT_CLOSURE_SLOPE)
    expected_policy_hash = canonical_hash(expected_policy_payload)
    observed_policy_hash = canonical_hash(
        {
            "schema_id": formula_policy_payload.get("schema_id"),
            "policy_id": formula_policy_payload.get("policy_id"),
            "formula_kind": formula_policy_payload.get("formula_kind"),
            "formula_expression": formula_policy_payload.get("formula_expression"),
            "spark_threshold_base": ((formula_policy_payload.get("resolved_defaults") or {}).get("spark_threshold_base")),
            "spark_threshold_closure_slope": (
                (formula_policy_payload.get("resolved_defaults") or {}).get("spark_threshold_closure_slope")
            ),
        }
    )
    eq = _default_equivalence()
    invalid_fail_closed_ok, invalid_fail_closed_failures = _check_invalid_coefficients_fail_closed()

    hard_checks = {
        "source_formula_parameterization_tokens_hard_check_pass": len(missing_source_tokens) == 0,
        "run_summary_provenance_tokens_hard_check_pass": len(missing_run_summary_tokens) == 0,
        "snapshot_meta_provenance_tokens_hard_check_pass": len(missing_snapshot_meta_tokens) == 0,
        "formula_policy_schema_hard_check_pass": str(formula_policy_payload.get("schema_id") or "") == FORMULA_SCHEMA_ID,
        "formula_policy_id_hard_check_pass": str(formula_policy_payload.get("policy_id") or "") == POLICY_ID,
        "formula_policy_expression_hard_check_pass": (
            str(formula_policy_payload.get("formula_expression") or "") == FORMULA_EXPRESSION
        ),
        "formula_policy_defaults_hard_check_pass": (
            float((formula_policy_payload.get("resolved_defaults") or {}).get("spark_threshold_base", -1.0)) == DEFAULT_BASE
            and float(
                (formula_policy_payload.get("resolved_defaults") or {}).get("spark_threshold_closure_slope", -1.0)
            )
            == DEFAULT_CLOSURE_SLOPE
        ),
        "formula_policy_canonical_hash_hard_check_pass": observed_policy_hash == expected_policy_hash,
        "baseline_default_equivalence_hard_check_pass": bool(eq["equivalent_within_tol"]),
        "invalid_coefficients_fail_closed_hard_check_pass": invalid_fail_closed_ok,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID_REPORT,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section3a_formula_parameterization",
        },
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "runtime_parameterization_hardening",
            "non_promotion": True,
        },
        "inputs": {
            "sim_source_path": sim_source_path,
            "formula_policy_path": formula_policy_path,
        },
        "summary": {
            "formula_policy_id": POLICY_ID,
            "formula_canonicalization": CANONICALIZATION,
            "legacy_default_preservation_max_abs_delta": float(eq["max_abs_delta"]),
            "legacy_default_preservation_equivalent_within_tol": bool(eq["equivalent_within_tol"]),
            "invalid_coefficients_fail_closed_ok": bool(invalid_fail_closed_ok),
            "section3a_status": "implemented",
        },
        "equivalence_points": eq["points"],
        "missing_source_tokens": {
            "formula_parameterization": missing_source_tokens,
            "run_summary_provenance": missing_run_summary_tokens,
            "snapshot_meta_provenance": missing_snapshot_meta_tokens,
        },
        "invalid_coefficients_failures": invalid_fail_closed_failures,
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    summary = payload.get("summary") or {}
    hard = payload.get("hard_checks") or {}
    lines = [
        "# Paper-21 Section-3A Formula Parameterization",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- formula_policy_id: `{summary.get('formula_policy_id')}`",
        f"- formula_canonicalization: `{summary.get('formula_canonicalization')}`",
        (
            "- legacy_default_preservation_equivalent_within_tol: "
            f"`{summary.get('legacy_default_preservation_equivalent_within_tol')}`"
        ),
        (
            "- legacy_default_preservation_max_abs_delta: "
            f"`{summary.get('legacy_default_preservation_max_abs_delta')}`"
        ),
        f"- invalid_coefficients_fail_closed_ok: `{summary.get('invalid_coefficients_fail_closed_ok')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-3A hardening only; no claim-lane widening or Level-C promotion is performed.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-3A formula-parameterization audit report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--sim-source", type=Path, default=Path("simulations/active/simulation-v21-cuda.py"))
    p.add_argument(
        "--formula-policy",
        type=Path,
        default=Path("experiments/policies/v21/spark/spark_threshold_affine_formula_v1.json"),
    )
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    sim_source = _resolve(args.sim_source, repo_root=repo_root)
    formula_policy = _resolve(args.formula_policy, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    payload = build_report(
        sim_source_text=sim_source.read_text(encoding="utf-8"),
        formula_policy_payload=_load_json(formula_policy),
        sim_source_path=str(sim_source),
        formula_policy_path=str(formula_policy),
    )
    _write_json(out_dir / "reports" / "v21_section3a_formula_parameterization_v1.json", payload)
    _write_text(
        out_dir / "reports" / "v21_section3a_formula_parameterization_v1.md",
        _build_markdown(payload),
    )
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
