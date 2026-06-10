from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section5_levela_diagnostics as s5  # noqa: E402


def _run_summary_base() -> dict:
    row: dict[str, object] = {
        "spark_semantics": "proxy_instability",
        "split_semantics": "none",
        "sim_family": "v21",
        "sim_script_name": "simulation-v21-cuda.py",
        "sim_device": "cuda",
        "spark_proxy_feedback_surface_separation_active": True,
        "spark_proxy_feedback_direct_surface_step_witness_stage": "post_core_pre_closure",
        "spark_proxy_feedback_indirect_surface_step_witness_stage": "post_closure",
        "coherence_projection_step_witness_stage": "post_core_pre_closure",
        "coherence_conservation_error_source": "abs((mass-target_mass0)/target_mass0)",
        "coherence_projection_restoration_logged": True,
    }
    for key in s5.REQUIRED_NUMERIC_FIELDS:
        row[key] = 1.0
    row["coherence_conservation_error_abs_p95"] = 1.0e-3
    row["coherence_projection_applied_fraction"] = 1.0
    row["spark_proxy_active_run_count"] = 3
    row["spark_proxy_active_run_length_max"] = 5
    return row


def test_build_report_all_pass() -> None:
    payload = s5.build_report(
        run_summary=_run_summary_base(),
        coherence_drift_threshold=0.02,
        telemetry_jsonl="outputs/fake/telemetry.jsonl",
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["sim_device_cuda_hard_check_pass"] is True
    assert payload["interpretation_scope"]["level"] == "A"
    assert payload["interpretation_scope"]["target"] == 1
    assert payload["inference"]["projection_observability_only_not_innocuousness_claim"] is True
    assert payload["inference"]["small_packet_plumbing_witness_only_not_phenomenology_summary"] is True


def test_build_report_fails_on_missing_required_field() -> None:
    row = _run_summary_base()
    row.pop("spark_proxy_pixels_mean")
    payload = s5.build_report(
        run_summary=row,
        coherence_drift_threshold=0.02,
        telemetry_jsonl="outputs/fake/telemetry.jsonl",
    )
    hard = payload["hard_checks"]
    assert hard["required_levela_fields_present_hard_check_pass"] is False
    assert hard["all_pass"] is False
    assert "spark_proxy_pixels_mean" in payload["missing_fields"]


def test_build_report_fails_on_high_drift_without_projection_logging() -> None:
    row = _run_summary_base()
    row["coherence_conservation_error_abs_p95"] = 0.2
    row["coherence_projection_applied_fraction"] = 0.0
    row["coherence_projection_restoration_logged"] = False
    payload = s5.build_report(
        run_summary=row,
        coherence_drift_threshold=0.02,
        telemetry_jsonl="outputs/fake/telemetry.jsonl",
    )
    hard = payload["hard_checks"]
    assert hard["conservation_projection_observability_hard_check_pass"] is False
    assert hard["all_pass"] is False


def test_load_run_summary_from_telemetry(tmp_path: Path) -> None:
    telemetry = tmp_path / "telemetry.jsonl"
    telemetry.write_text(
        "\n".join(
            [
                json.dumps({"record_type": "hook_stream_metadata", "schema_id": "v1"}),
                json.dumps({"stage": "post_core_pre_closure", "step": 1, "foo": 1}),
                json.dumps({"stage": "run_summary", "step": 10, "sim_family": "v21"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    row = s5._load_run_summary_from_telemetry(telemetry)
    assert row["sim_family"] == "v21"
    assert "stage" not in row
    assert "step" not in row
