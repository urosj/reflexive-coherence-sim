from __future__ import annotations

import copy
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section6_levelb_split_report as s6  # noqa: E402
import v21_section6_summary_coherence_gate as gate  # noqa: E402


def _config_payload() -> dict:
    return {
        "schema_id": "level_b_split_config_v1",
        "config_id": "v21_level_b_split_config_default_explore_v1",
        "paper": "paper21",
        "lane": "explore_only",
        "level": "B",
        "target": 1,
        "non_promotion": True,
        "operational_definition": "Level-B effective split is non-Level-C and fail-closed.",
        "criteria": {
            "min_informative_pair_count": 4,
            "require_cell1_routeb_informative": True,
            "require_cell4_routeb_informative": True,
            "require_timeshift_falsification_pass": True,
            "require_routeb_local_window_stability_pass": True,
            "min_identity_proxy_band_ratio_mean": 1.0,
            "min_identity_births_step_total": 1.0,
            "front_instability_proxy_active_step_fraction_threshold": 0.5,
        },
        "non_goals": [
            "No Level-C spark or basin-birth certification is implied.",
            "No attractor-count claim is implied.",
        ],
        "fail_closed_rules": {
            "missing_or_ambiguous_config_must_fail_closed": True,
            "front_instability_alone_must_not_be_labeled_effective_split": True,
        },
    }


def _build_section6_payload() -> dict:
    routeb_payload = {
        "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
        "key_findings": {
            "cell1_routeb_informative": True,
            "cell4_routeb_informative": True,
            "timeshift_falsification_pass": True,
        },
        "pair_evaluations": [{"pair_label": f"p{i}", "informative_axis": i < 4} for i in range(6)],
    }
    rows = []
    for offset in (-20, -10, 0, 10, 20):
        rows.extend(
            [
                {
                    "cell": "cell1",
                    "family": "control",
                    "offset_steps": offset,
                    "dt_ratio": 1.0,
                    "dt_dip_detected": False,
                    "duration_below_threshold_steps": 0,
                    "first_dip_step": None,
                    "dt_fraction_below_0p8_baseline": 0.0,
                },
                {
                    "cell": "cell1",
                    "family": "dip",
                    "offset_steps": offset,
                    "dt_ratio": 12.0,
                    "dt_dip_detected": True,
                    "duration_below_threshold_steps": 6,
                    "first_dip_step": 549,
                    "dt_fraction_below_0p8_baseline": 0.3,
                },
                {
                    "cell": "cell1",
                    "family": "shift",
                    "offset_steps": offset,
                    "dt_ratio": 9.0,
                    "dt_dip_detected": False,
                    "duration_below_threshold_steps": 0,
                    "first_dip_step": None,
                    "dt_fraction_below_0p8_baseline": 1.0,
                },
                {
                    "cell": "cell4",
                    "family": "control",
                    "offset_steps": offset,
                    "dt_ratio": 1.0,
                    "dt_dip_detected": False,
                    "duration_below_threshold_steps": 0,
                    "first_dip_step": None,
                    "dt_fraction_below_0p8_baseline": 0.0,
                },
                {
                    "cell": "cell4",
                    "family": "dip",
                    "offset_steps": offset,
                    "dt_ratio": 8.7,
                    "dt_dip_detected": True,
                    "duration_below_threshold_steps": 7,
                    "first_dip_step": 429,
                    "dt_fraction_below_0p8_baseline": 0.55,
                },
                {
                    "cell": "cell4",
                    "family": "shift",
                    "offset_steps": offset,
                    "dt_ratio": 5.6,
                    "dt_dip_detected": False,
                    "duration_below_threshold_steps": 0,
                    "first_dip_step": None,
                    "dt_fraction_below_0p8_baseline": 1.0,
                },
            ]
        )
    window_payload = {
        "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
        "key_findings": {"routeb_local_window_stability_pass": True},
        "family_stability": {
            "cell1_dip": {"count": 5, "dip_positive_count": 5, "dip_negative_count": 0},
            "cell1_control": {"count": 5, "dip_positive_count": 0, "dip_negative_count": 5},
            "cell1_shift": {"count": 5, "dip_positive_count": 0, "dip_negative_count": 5},
            "cell4_dip": {"count": 5, "dip_positive_count": 5, "dip_negative_count": 0},
            "cell4_control": {"count": 5, "dip_positive_count": 0, "dip_negative_count": 5},
            "cell4_shift": {"count": 5, "dip_positive_count": 0, "dip_negative_count": 5},
        },
        "rows": rows,
    }
    section5_payload = {
        "schema_id": "v21_section5_levela_diagnostics_v1",
        "key_metrics": {
            "identity_proxy_band_ratio_mean": 1.5,
            "identity_births_step_total": 3.0,
            "identity_prunes_step_total": 0.0,
            "spark_proxy_active_step_fraction": 1.0,
            "spark_proxy_interface_concentration_mean": 0.4,
        },
    }
    fake_path = ROOT / "experiments" / "policies" / "v21" / "level_b" / "level_b_split_config_v1.json"
    return s6.build_report(
        routeb_payload=routeb_payload,
        routeb_report_path=fake_path,
        window_stability_payload=window_payload,
        window_stability_report_path=fake_path,
        section5_payload=section5_payload,
        section5_report_path=fake_path,
        config_payload=_config_payload(),
        config_path=fake_path,
    )


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_build_report_passes_on_balanced_section6_surface(tmp_path: Path) -> None:
    section6_payload = _build_section6_payload()
    section6_md = s6._build_markdown(section6_payload)
    json_path = _write_json(tmp_path / "section6.json", section6_payload)
    md_path = _write_text(tmp_path / "section6.md", section6_md)
    payload = gate.build_report(
        section6_payload=section6_payload,
        section6_report_path=json_path,
        section6_markdown=section6_md,
        section6_markdown_path=md_path,
    )
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["json_joint_support_family_order_hard_check_pass"] is True
    assert hard["markdown_per_family_line_balance_hard_check_pass"] is True
    assert hard["markdown_required_narrative_tokens_hard_check_pass"] is True


def test_build_report_fail_closed_when_json_family_order_drifts(tmp_path: Path) -> None:
    section6_payload = _build_section6_payload()
    section6_md = s6._build_markdown(section6_payload)
    drifted = copy.deepcopy(section6_payload)
    drifted["levelb_split_metrics"]["joint_support_contract"]["required_families_in_order"] = [
        "neck_pinch_persistence",
        "persistent_two_lobe_organization",
        "side_specific_perturb_response_asymmetry",
        "interface_localized_spark_identity_concentration",
        "post_trigger_persistence_remerge_lifetime",
        "identity_mediated_stabilization_signatures",
    ]
    json_path = _write_json(tmp_path / "section6.json", drifted)
    md_path = _write_text(tmp_path / "section6.md", section6_md)
    payload = gate.build_report(
        section6_payload=drifted,
        section6_report_path=json_path,
        section6_markdown=section6_md,
        section6_markdown_path=md_path,
    )
    hard = payload["hard_checks"]
    assert hard["json_joint_support_family_order_hard_check_pass"] is False
    assert hard["all_pass"] is False


def test_build_report_fail_closed_when_markdown_prefix_drifted(tmp_path: Path) -> None:
    section6_payload = _build_section6_payload()
    section6_md = s6._build_markdown(section6_payload).replace(
        "- identity_stabilization_cell1:",
        "- identity_cell1:",
    )
    json_path = _write_json(tmp_path / "section6.json", section6_payload)
    md_path = _write_text(tmp_path / "section6.md", section6_md)
    payload = gate.build_report(
        section6_payload=section6_payload,
        section6_report_path=json_path,
        section6_markdown=section6_md,
        section6_markdown_path=md_path,
    )
    hard = payload["hard_checks"]
    assert hard["markdown_family_prefixed_per_cell_lines_only_hard_check_pass"] is False
    assert hard["markdown_per_family_line_balance_hard_check_pass"] is False
    assert hard["all_pass"] is False
