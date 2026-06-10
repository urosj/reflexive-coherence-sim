from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section3_spark_path_inventory as s3  # noqa: E402


def test_build_inventory_passes_on_current_v21_source() -> None:
    source_path = ROOT / "simulations" / "active" / "simulation-v21-cuda.py"
    payload = s3.build_inventory(
        source_text=source_path.read_text(encoding="utf-8"),
        sim_source_path=str(source_path),
    )
    hard = payload["hard_checks"]
    assert hard["all_inventory_tokens_present_hard_check_pass"] is True
    assert hard["all_classifications_nonempty_hard_check_pass"] is True
    assert hard["no_unknown_top_level_spark_numeric_assignments_hard_check_pass"] is True
    assert hard["all_pass"] is True
    future = payload["future_work_3a"]
    assert future["scope"] == "implemented_s30"
    assert (
        future["parameterized_formula_current"]
        == "spark_threshold = spark_threshold_base - spark_threshold_closure_slope * closure_softness_local"
    )
    assert future["proposed_parameterization"]["spark_threshold_base"] == 0.5
    assert future["proposed_parameterization"]["spark_threshold_closure_slope"] == 0.35


def test_build_inventory_fails_when_required_tokens_missing() -> None:
    fake_source = """
spark_rel_det_thresh  = 0.15
spark_rel_grad_thresh = 0.30
"""
    payload = s3.build_inventory(source_text=fake_source, sim_source_path="fake.py")
    assert payload["hard_checks"]["all_inventory_tokens_present_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
