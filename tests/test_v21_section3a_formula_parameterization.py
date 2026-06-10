from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section3a_formula_parameterization as s3a  # noqa: E402


def _policy_payload() -> dict:
    return {
        "schema_id": "v21_spark_threshold_affine_formula_v1",
        "policy_id": "v21_spark_threshold_affine_formula_v1",
        "formula_kind": "affine_closure_softness",
        "formula_expression": "spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local",
        "resolved_defaults": {
            "spark_threshold_base": 0.5,
            "spark_threshold_closure_slope": 0.35,
        },
    }


def test_build_report_passes_for_current_source_and_policy_defaults() -> None:
    sim_source_path = ROOT / "simulations" / "active" / "simulation-v21-cuda.py"
    payload = s3a.build_report(
        sim_source_text=sim_source_path.read_text(encoding="utf-8"),
        formula_policy_payload=_policy_payload(),
        sim_source_path=str(sim_source_path),
        formula_policy_path="experiments/policies/v21/spark/spark_threshold_affine_formula_v1.json",
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["baseline_default_equivalence_hard_check_pass"] is True
    assert hard["formula_policy_defaults_hard_check_pass"] is True
    assert hard["source_formula_parameterization_tokens_hard_check_pass"] is True


def test_build_report_fails_when_policy_defaults_drift() -> None:
    sim_source_path = ROOT / "simulations" / "active" / "simulation-v21-cuda.py"
    bad_policy = _policy_payload()
    bad_policy["resolved_defaults"]["spark_threshold_base"] = 0.51
    payload = s3a.build_report(
        sim_source_text=sim_source_path.read_text(encoding="utf-8"),
        formula_policy_payload=bad_policy,
        sim_source_path=str(sim_source_path),
        formula_policy_path="x.json",
    )
    assert payload["hard_checks"]["formula_policy_defaults_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_formula_wiring_token_missing() -> None:
    fake_source = '\n'.join(
        [
            'parser.add_argument("--spark-threshold-base", type=float, default=0.5)',
            'parser.add_argument("--spark-threshold-closure-slope", type=float, default=0.35)',
            "validate_spark_threshold_coefficients(base=0.5, closure_slope=0.35)",
            # Intentionally omit compute_spark_threshold token and provenance echoes.
        ]
    )
    payload = s3a.build_report(
        sim_source_text=fake_source,
        formula_policy_payload=_policy_payload(),
        sim_source_path="fake.py",
        formula_policy_path="x.json",
    )
    assert payload["hard_checks"]["source_formula_parameterization_tokens_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_markdown_scope_guard_present() -> None:
    sim_source_path = ROOT / "simulations" / "active" / "simulation-v21-cuda.py"
    payload = s3a.build_report(
        sim_source_text=sim_source_path.read_text(encoding="utf-8"),
        formula_policy_payload=_policy_payload(),
        sim_source_path=str(sim_source_path),
        formula_policy_path="experiments/policies/v21/spark/spark_threshold_affine_formula_v1.json",
    )
    md = s3a._build_markdown(payload)
    assert "Section-3A hardening only" in md
    # Keep output JSON serializable in test context.
    json.dumps(payload, sort_keys=True)
