from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section1_compat_contract as s1  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _hook_stream_with_required_stages(path: Path) -> Path:
    rows = [
        {"stage": "post_core_pre_closure", "step": 1},
        {"stage": "post_g_postblend", "step": 1},
        {"stage": "post_K_raw", "step": 1},
        {
            "stage": "run_summary",
            "sim_family": "v21",
            "sim_version": "v21",
            "sim_script": "simulations/active/simulation-v21-cuda.py",
            "sim_script_name": "simulation-v21-cuda.py",
            "sim_script_hash": "abc123",
            "rb_term_metric_update_norm_tail200_mean": 1.0e-6,
            "rb_term_metric_update_norm_early200_mean": 1.2e-6,
            "rb_injection_norm_tail200_mean": 1.1e-6,
            "sim_device": "cuda",
            "guard_schema_version": "v19_guard_v1",
            "metric_reg_mode": "relative_spd",
            "K_reg_mode": "relative_trace",
            "spark_threshold_policy_id": "v21_spark_threshold_affine_formula_v1",
            "spark_threshold_policy_hash": "sha256:test",
            "spark_threshold_policy_hash_canonicalization": "canonical_json_sorted_keys",
            "spark_threshold_formula": "spark_threshold = base - slope * closure_softness_local",
            "spark_threshold_base": 0.5,
            "spark_threshold_closure_slope": 0.35,
            "spark_semantics": "proxy_instability",
            "split_semantics": "none",
        },
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")
    return path


def _routeb_payload(source_path: str) -> dict:
    base_window = {
        "summary_path": "x",
        "source_kind": "hook_stream",
        "source_path": source_path,
        "source_path_hash_sha256": "sha256:deadbeef",
        "selected_range": {
            "dt_collapse_ratio_baseline_over_min": 1.0,
            "first_dip_step": None,
            "duration_below_threshold_steps": 0,
        },
        "section11_checks": {
            "rows_nonempty_hard_check_pass": True,
            "dt_source_present_hard_check_pass": True,
            "dt_policy_fail_closed_hard_check_pass": True,
        },
        "section12_watchlist": {"metric_spike_overlap_detected": "ok"},
    }
    windows = [
        {"window_id": "cell1_dip_500_600", **base_window, "selected_range": {"dt_collapse_ratio_baseline_over_min": 12.0, "first_dip_step": 549, "duration_below_threshold_steps": 6}},
        {"window_id": "cell1_control_300_400", **base_window},
        {"window_id": "cell1_shift_600_700", **base_window},
        {"window_id": "cell4_dip_400_500", **base_window, "selected_range": {"dt_collapse_ratio_baseline_over_min": 8.0, "first_dip_step": 429, "duration_below_threshold_steps": 7}},
        {"window_id": "cell4_control_250_350", **base_window},
        {"window_id": "cell4_shift_500_600", **base_window},
    ]
    return {
        "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
        "windows": windows,
        "pair_evaluations": [
            {"pair_label": "cell1_dip_vs_control", "informative_axis": True},
            {"pair_label": "cell1_dip_vs_shift", "informative_axis": True},
            {"pair_label": "cell4_dip_vs_control", "informative_axis": True},
            {"pair_label": "cell4_dip_vs_shift", "informative_axis": True},
        ],
    }


def _stability_payload(source_path: str) -> dict:
    rows = []
    for cell in ("cell1", "cell4"):
        for family in ("dip", "control", "shift"):
            for off in (-20, -10, 0, 10, 20):
                rows.append(
                    {
                        "cell": cell,
                        "family": family,
                        "offset_steps": off,
                        "dt_ratio": 1.0 if family != "dip" else 8.0,
                        "source_kind": "hook_stream",
                        "source_path": source_path,
                    }
                )
    return {"schema_id": "v20_dt_collapse_routeb_window_stability_v1", "rows": rows}


def test_emit_contract_writes_expected_payload(tmp_path: Path) -> None:
    out_dir = tmp_path / "contract"
    emitted = s1.emit_contract(out_dir=out_dir)
    payload = json.loads(Path(emitted["json_out"]).read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v21_explore_compatibility_contract_v1"
    assert "post_core_pre_closure" in payload["required_stage_surfaces"]
    assert payload["field_name_policy"]["alias_allowed_fields"] == []


def test_run_gate_passes_with_valid_inputs(tmp_path: Path) -> None:
    hook = _hook_stream_with_required_stages(tmp_path / "hooks" / "run.jsonl")
    routeb_path = _write_json(tmp_path / "routeb.json", _routeb_payload(str(hook)))
    stability_path = _write_json(tmp_path / "stability.json", _stability_payload(str(hook)))

    meta_payload = {
        "schema_id": "v20_dt_collapse_meta_synthesis_v1",
        "meta_findings": {"window_policy_dependency_confirmed": True, "regime_dependency_confirmed": True},
        "non_promotion_and_scope": {"no_switch_events_regime": "warn"},
        "routeb_branch": {
            "evaluability": {"cell1_routeb_informative": True, "cell4_routeb_informative": True},
            "window_stability": {
                "dip_positive_stable": {"cell1": True, "cell4": True},
                "control_negative_stable": {"cell1": True, "cell4": True},
                "shift_negative_stable": {"cell1": True, "cell4": True},
            },
        },
    }
    confidence_payload = {
        "schema_id": "v20_dt_collapse_confidence_layer_v1",
        "pair_confidence_rows": [{"cell": "cell1", "pair_label": "cell1_dip_vs_control", "confidence_label": "strong_descriptive"}],
    }
    hypothesis_payload = {
        "schema_id": "v20_dt_collapse_hypothesis_assessment_v1",
        "pair_rows": [{"packet_a": "cell1_t500", "packet_b": "cell1_t600", "label": "PF-E1", "hypothesis_tag": "insufficient"}],
    }
    meta_path = _write_json(tmp_path / "meta.json", meta_payload)
    confidence_path = _write_json(tmp_path / "confidence.json", confidence_payload)
    hypothesis_path = _write_json(tmp_path / "hypothesis.json", hypothesis_payload)

    report = s1.run_gate(
        hook_stream_paths=[hook],
        routeb_report_path=routeb_path,
        stability_report_path=stability_path,
        meta_report_path=meta_path,
        confidence_report_path=confidence_path,
        hypothesis_report_path=hypothesis_path,
        context_witness_report_path=None,
    )
    assert report["schema_id"] == "v21_explore_compatibility_gate_v1"
    assert report["hard_checks"]["all_pass"] is True


def test_run_gate_blocks_cross_family_compare_by_default(tmp_path: Path) -> None:
    hook = _hook_stream_with_required_stages(tmp_path / "hooks" / "run.jsonl")
    routeb_path = _write_json(
        tmp_path / "outputs" / "v20-reference-routeb" / "reports" / "routeb.json",
        _routeb_payload(str(hook)),
    )
    stability_path = _write_json(
        tmp_path / "outputs" / "v21-campaign-stability" / "reports" / "stability.json",
        _stability_payload(str(hook)),
    )
    with pytest.raises(ValueError, match="failed_cross_family_compare_blocked"):
        s1.run_gate(
            hook_stream_paths=[hook],
            routeb_report_path=routeb_path,
            stability_report_path=stability_path,
            meta_report_path=None,
            confidence_report_path=None,
            hypothesis_report_path=None,
            context_witness_report_path=None,
        )


def test_run_gate_allows_cross_family_compare_with_exact_opt_in_policy(tmp_path: Path) -> None:
    hook = _hook_stream_with_required_stages(tmp_path / "hooks" / "run.jsonl")
    routeb_path = _write_json(
        tmp_path / "outputs" / "v20-reference-routeb" / "reports" / "routeb.json",
        _routeb_payload(str(hook)),
    )
    stability_path = _write_json(
        tmp_path / "outputs" / "v21-campaign-stability" / "reports" / "stability.json",
        _stability_payload(str(hook)),
    )
    report = s1.run_gate(
        hook_stream_paths=[hook],
        routeb_report_path=routeb_path,
        stability_report_path=stability_path,
        meta_report_path=None,
        confidence_report_path=None,
        hypothesis_report_path=None,
        context_witness_report_path=None,
        allow_cross_family_compare=True,
        cross_family_compare_policy_id=s1.CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID,
    )
    cross = report["cross_family_compare"]
    assert cross["cross_family_detected"] is True
    assert cross["cross_family_opt_in_effective"] is True
    assert report["hard_checks"]["cross_family_compare_policy_hard_check_pass"] is True
