from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section6_levelb_split_report as s6  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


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


def _routeb_payload(*, c1: bool, c4: bool, timeshift: bool, informative_count: int) -> dict:
    rows = [{"pair_label": f"p{i}", "informative_axis": i < informative_count} for i in range(6)]
    return {
        "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
        "key_findings": {
            "cell1_routeb_informative": c1,
            "cell4_routeb_informative": c4,
            "timeshift_falsification_pass": timeshift,
        },
        "pair_evaluations": rows,
    }


def _window_payload(*, pass_ok: bool) -> dict:
    rows = []
    for offset in (-20, -10, 0, 10, 20):
        rows.append(
            {
                "cell": "cell1",
                "family": "control",
                "offset_steps": offset,
                "dt_ratio": 1.0,
                "dt_dip_detected": False,
                "duration_below_threshold_steps": 0,
                "first_dip_step": None,
                "dt_fraction_below_0p8_baseline": 0.0,
            }
        )
        rows.append(
            {
                "cell": "cell1",
                "family": "dip",
                "offset_steps": offset,
                "dt_ratio": 12.0,
                "dt_dip_detected": True,
                "duration_below_threshold_steps": 6,
                "first_dip_step": 549,
                "dt_fraction_below_0p8_baseline": 0.3,
            }
        )
        rows.append(
            {
                "cell": "cell1",
                "family": "shift",
                "offset_steps": offset,
                "dt_ratio": 9.0,
                "dt_dip_detected": False,
                "duration_below_threshold_steps": 0,
                "first_dip_step": None,
                "dt_fraction_below_0p8_baseline": 1.0,
            }
        )
        rows.append(
            {
                "cell": "cell4",
                "family": "control",
                "offset_steps": offset,
                "dt_ratio": 1.0,
                "dt_dip_detected": False,
                "duration_below_threshold_steps": 0,
                "first_dip_step": None,
                "dt_fraction_below_0p8_baseline": 0.0,
            }
        )
        rows.append(
            {
                "cell": "cell4",
                "family": "dip",
                "offset_steps": offset,
                "dt_ratio": 8.7,
                "dt_dip_detected": True,
                "duration_below_threshold_steps": 7,
                "first_dip_step": 429,
                "dt_fraction_below_0p8_baseline": 0.55,
            }
        )
        rows.append(
            {
                "cell": "cell4",
                "family": "shift",
                "offset_steps": offset,
                "dt_ratio": 5.6,
                "dt_dip_detected": False,
                "duration_below_threshold_steps": 0,
                "first_dip_step": None,
                "dt_fraction_below_0p8_baseline": 1.0,
            }
        )
    return {
        "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
        "key_findings": {"routeb_local_window_stability_pass": pass_ok},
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


def _section5_payload(
    *,
    ratio: float,
    births: float,
    active_frac: float,
    interface_concentration: float = 0.4,
    prunes: float = 0.0,
) -> dict:
    return {
        "schema_id": "v21_section5_levela_diagnostics_v1",
        "key_metrics": {
            "identity_proxy_band_ratio_mean": ratio,
            "identity_births_step_total": births,
            "identity_prunes_step_total": prunes,
            "spark_proxy_active_step_fraction": active_frac,
            "spark_proxy_interface_concentration_mean": interface_concentration,
        },
    }


def test_build_report_passes_when_levelb_criteria_met(tmp_path: Path) -> None:
    routeb = _write_json(tmp_path / "routeb.json", _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4))
    window = _write_json(tmp_path / "window.json", _window_payload(pass_ok=True))
    section5 = _write_json(tmp_path / "section5.json", _section5_payload(ratio=1.5, births=3.0, active_frac=1.0))
    config = _write_json(tmp_path / "levelb_config.json", _config_payload())
    payload = s6.build_report(
        routeb_payload=json.loads(routeb.read_text(encoding="utf-8")),
        routeb_report_path=routeb,
        window_stability_payload=json.loads(window.read_text(encoding="utf-8")),
        window_stability_report_path=window,
        section5_payload=json.loads(section5.read_text(encoding="utf-8")),
        section5_report_path=section5,
        config_payload=json.loads(config.read_text(encoding="utf-8")),
        config_path=config,
    )
    checks = payload["section11_checks"]
    assert checks["all_pass"] is True
    assert payload["levelb_verdict"]["effective_split_status"] == "computed_effective_split_level_b"
    assert (
        payload["levelb_verdict"]["effective_split_behavior_status"]
        == "criteria_met_effective_split_behavior"
    )
    assert payload["config_provenance"]["config_id"] == "v21_level_b_split_config_default_explore_v1"
    assert payload["config_provenance"]["config_hash_identity_basis"] == "canonical_json_sorted_keys"
    assert payload["config_provenance"]["config_hash_sha256_identity"].startswith("sha256:")
    two_lobe = payload["levelb_split_metrics"]["persistent_two_lobe_organization"]
    assert two_lobe["aggregate"]["all_cells_persistent_two_lobe_observed"] is True
    assert two_lobe["aggregate"]["two_lobe_persistence_score_mean"] == 1.0
    neck = payload["levelb_split_metrics"]["neck_pinch_persistence"]
    assert neck["aggregate"]["all_cells_neck_pinch_persistence_observed"] is True
    assert neck["aggregate"]["joint_two_lobe_and_neck_pinch_support_required"] is True
    asym = payload["levelb_split_metrics"]["side_specific_perturb_response_asymmetry"]
    assert asym["aggregate"]["all_cells_side_specific_asymmetry_observed"] is True
    assert asym["aggregate"]["joint_two_lobe_neck_pinch_and_asymmetry_support_required"] is True
    interface_conc = payload["levelb_split_metrics"]["interface_localized_spark_identity_concentration"]
    assert interface_conc["aggregate"]["all_cells_interface_localized_concentration_observed"] is True
    assert (
        interface_conc["aggregate"]["joint_two_lobe_neck_pinch_asymmetry_and_interface_support_required"] is True
    )
    persistence = payload["levelb_split_metrics"]["post_trigger_persistence_remerge_lifetime"]
    assert persistence["aggregate"]["all_cells_post_trigger_persistence_remerge_observed"] is True
    assert persistence["aggregate"]["joint_support_required"] is True
    identity = payload["levelb_split_metrics"]["identity_mediated_stabilization_signatures"]
    assert identity["aggregate"]["all_cells_identity_mediated_stabilization_observed"] is True
    assert identity["aggregate"]["joint_support_required"] is True
    assert identity["aggregate"]["standalone_levelc_proxy_forbidden"] is True
    contract = payload["levelb_split_metrics"]["joint_support_contract"]
    assert contract["required_families_in_order"] == [
        "persistent_two_lobe_organization",
        "neck_pinch_persistence",
        "side_specific_perturb_response_asymmetry",
        "interface_localized_spark_identity_concentration",
        "post_trigger_persistence_remerge_lifetime",
        "identity_mediated_stabilization_signatures",
    ]
    assert contract["standalone_family_proxy_forbidden"] is True
    assert payload["section11_checks"]["persistent_two_lobe_metrics_present_hard_check_pass"] is True
    assert payload["section11_checks"]["neck_pinch_metrics_present_hard_check_pass"] is True
    assert payload["section11_checks"]["asymmetry_metrics_present_hard_check_pass"] is True
    assert payload["section11_checks"]["interface_concentration_metrics_present_hard_check_pass"] is True
    assert payload["section11_checks"]["persistence_remerge_metrics_present_hard_check_pass"] is True
    assert payload["section11_checks"]["identity_stabilization_metrics_present_hard_check_pass"] is True


def test_build_report_fail_closed_front_instability_only_not_labeled_levelb(tmp_path: Path) -> None:
    routeb = _write_json(tmp_path / "routeb.json", _routeb_payload(c1=False, c4=False, timeshift=False, informative_count=1))
    window = _write_json(tmp_path / "window.json", _window_payload(pass_ok=False))
    section5 = _write_json(tmp_path / "section5.json", _section5_payload(ratio=0.2, births=0.0, active_frac=1.0))
    config = _write_json(tmp_path / "levelb_config.json", _config_payload())
    payload = s6.build_report(
        routeb_payload=json.loads(routeb.read_text(encoding="utf-8")),
        routeb_report_path=routeb,
        window_stability_payload=json.loads(window.read_text(encoding="utf-8")),
        window_stability_report_path=window,
        section5_payload=json.loads(section5.read_text(encoding="utf-8")),
        section5_report_path=section5,
        config_payload=json.loads(config.read_text(encoding="utf-8")),
        config_path=config,
    )
    verdict = payload["levelb_verdict"]
    assert verdict["effective_split_status"] == "insufficient"
    assert verdict["effective_split_behavior_status"] == "criteria_not_met_effective_split_behavior"
    assert verdict["front_instability_only"] is True
    assert "front_instability_only_fail_closed" in verdict["failure_reasons"]
    assert payload["section11_checks"]["front_instability_fail_closed_hard_check_pass"] is True


def test_persistent_two_lobe_metrics_warn_when_window_stability_missing(tmp_path: Path) -> None:
    routeb = _write_json(tmp_path / "routeb.json", _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4))
    window = _write_json(
        tmp_path / "window.json",
        {
            "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
            "key_findings": {"routeb_local_window_stability_pass": True},
            "family_stability": {},
        },
    )
    section5 = _write_json(tmp_path / "section5.json", _section5_payload(ratio=1.5, births=3.0, active_frac=1.0))
    config = _write_json(tmp_path / "levelb_config.json", _config_payload())
    payload = s6.build_report(
        routeb_payload=json.loads(routeb.read_text(encoding="utf-8")),
        routeb_report_path=routeb,
        window_stability_payload=json.loads(window.read_text(encoding="utf-8")),
        window_stability_report_path=window,
        section5_payload=json.loads(section5.read_text(encoding="utf-8")),
        section5_report_path=section5,
        config_payload=json.loads(config.read_text(encoding="utf-8")),
        config_path=config,
    )
    agg = payload["levelb_split_metrics"]["persistent_two_lobe_organization"]["aggregate"]
    assert agg["all_cells_persistent_two_lobe_observed"] is False
    assert payload["section12_watchlist"]["persistent_two_lobe_not_observed_any_cell"] == "warn"
    neck = payload["levelb_split_metrics"]["neck_pinch_persistence"]["aggregate"]
    assert neck["all_cells_neck_pinch_persistence_observed"] is False
    assert payload["section12_watchlist"]["neck_pinch_not_observed_any_cell"] == "warn"
    asym = payload["levelb_split_metrics"]["side_specific_perturb_response_asymmetry"]["aggregate"]
    assert asym["all_cells_side_specific_asymmetry_observed"] is False
    assert payload["section12_watchlist"]["asymmetry_not_observed_any_cell"] == "warn"
    interface_conc = payload["levelb_split_metrics"]["interface_localized_spark_identity_concentration"]["aggregate"]
    assert interface_conc["all_cells_interface_localized_concentration_observed"] is False
    assert payload["section12_watchlist"]["interface_concentration_not_observed_any_cell"] == "warn"
    persistence = payload["levelb_split_metrics"]["post_trigger_persistence_remerge_lifetime"]["aggregate"]
    assert persistence["all_cells_post_trigger_persistence_remerge_observed"] is False
    assert payload["section12_watchlist"]["persistence_remerge_not_observed_any_cell"] == "warn"
    identity = payload["levelb_split_metrics"]["identity_mediated_stabilization_signatures"]["aggregate"]
    assert identity["all_cells_identity_mediated_stabilization_observed"] is False
    assert payload["section12_watchlist"]["identity_stabilization_not_observed_any_cell"] == "warn"


def test_neck_pinch_requires_joint_two_lobe_support(tmp_path: Path) -> None:
    routeb = _write_json(tmp_path / "routeb.json", _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4))
    window_payload = _window_payload(pass_ok=True)
    # Break two-lobe support for cell1 while keeping dip rows present.
    window_payload["family_stability"]["cell1_control"]["dip_negative_count"] = 4
    window = _write_json(tmp_path / "window.json", window_payload)
    section5 = _write_json(tmp_path / "section5.json", _section5_payload(ratio=1.5, births=3.0, active_frac=1.0))
    config = _write_json(tmp_path / "levelb_config.json", _config_payload())
    payload = s6.build_report(
        routeb_payload=json.loads(routeb.read_text(encoding="utf-8")),
        routeb_report_path=routeb,
        window_stability_payload=json.loads(window.read_text(encoding="utf-8")),
        window_stability_report_path=window,
        section5_payload=json.loads(section5.read_text(encoding="utf-8")),
        section5_report_path=section5,
        config_payload=json.loads(config.read_text(encoding="utf-8")),
        config_path=config,
    )
    cells = payload["levelb_split_metrics"]["neck_pinch_persistence"]["cells"]
    by_cell = {str(row["cell"]): row for row in cells}
    assert by_cell["cell1"]["two_lobe_support_observed"] is False
    assert by_cell["cell1"]["neck_pinch_persistence_observed"] is False
    assert by_cell["cell1"]["joint_support_required"] is True
    asym_cells = payload["levelb_split_metrics"]["side_specific_perturb_response_asymmetry"]["cells"]
    asym_by_cell = {str(row["cell"]): row for row in asym_cells}
    assert asym_by_cell["cell1"]["two_lobe_support_observed"] is False
    assert asym_by_cell["cell1"]["side_specific_perturb_response_asymmetry_observed"] is False
    assert asym_by_cell["cell1"]["joint_support_required"] is True
    interface_cells = payload["levelb_split_metrics"]["interface_localized_spark_identity_concentration"]["cells"]
    interface_by_cell = {str(row["cell"]): row for row in interface_cells}
    assert interface_by_cell["cell1"]["two_lobe_support_observed"] is False
    assert interface_by_cell["cell1"]["asymmetry_support_observed"] is False
    assert interface_by_cell["cell1"]["interface_localized_spark_identity_concentration_observed"] is False
    assert interface_by_cell["cell1"]["joint_support_required"] is True
    persistence_cells = payload["levelb_split_metrics"]["post_trigger_persistence_remerge_lifetime"]["cells"]
    persistence_by_cell = {str(row["cell"]): row for row in persistence_cells}
    assert persistence_by_cell["cell1"]["two_lobe_support_observed"] is False
    assert persistence_by_cell["cell1"]["post_trigger_persistence_remerge_lifetime_observed"] is False
    assert persistence_by_cell["cell1"]["joint_support_required"] is True
    identity_cells = payload["levelb_split_metrics"]["identity_mediated_stabilization_signatures"]["cells"]
    identity_by_cell = {str(row["cell"]): row for row in identity_cells}
    assert identity_by_cell["cell1"]["two_lobe_support_observed"] is False
    assert identity_by_cell["cell1"]["identity_mediated_stabilization_observed"] is False
    assert identity_by_cell["cell1"]["joint_support_required"] is True


def test_build_report_rejects_wrong_config_schema(tmp_path: Path) -> None:
    routeb_payload = _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4)
    window_payload = _window_payload(pass_ok=True)
    section5_payload = _section5_payload(ratio=1.5, births=2.0, active_frac=1.0)
    bad_config = {"schema_id": "wrong_schema_id", "criteria": {}}
    p = tmp_path / "fake.json"
    p.write_text("{}\n", encoding="utf-8")
    try:
        s6.build_report(
            routeb_payload=routeb_payload,
            routeb_report_path=p,
            window_stability_payload=window_payload,
            window_stability_report_path=p,
            section5_payload=section5_payload,
            section5_report_path=p,
            config_payload=bad_config,
            config_path=p,
        )
    except ValueError as exc:
        assert "unexpected schema_id" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected ValueError for wrong config schema.")


def test_build_report_rejects_missing_required_config_key(tmp_path: Path) -> None:
    routeb_payload = _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4)
    window_payload = _window_payload(pass_ok=True)
    section5_payload = _section5_payload(ratio=1.5, births=2.0, active_frac=1.0)
    bad_config = _config_payload()
    bad_config.pop("criteria")
    p = tmp_path / "fake.json"
    p.write_text("{}\n", encoding="utf-8")
    try:
        s6.build_report(
            routeb_payload=routeb_payload,
            routeb_report_path=p,
            window_stability_payload=window_payload,
            window_stability_report_path=p,
            section5_payload=section5_payload,
            section5_report_path=p,
            config_payload=bad_config,
            config_path=p,
        )
    except ValueError as exc:
        assert "missing required keys" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected ValueError for missing required config key.")


def test_build_report_rejects_unexpected_top_level_config_key(tmp_path: Path) -> None:
    routeb_payload = _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4)
    window_payload = _window_payload(pass_ok=True)
    section5_payload = _section5_payload(ratio=1.5, births=2.0, active_frac=1.0)
    bad_config = _config_payload()
    bad_config["unexpected"] = 7
    p = tmp_path / "fake.json"
    p.write_text("{}\n", encoding="utf-8")
    try:
        s6.build_report(
            routeb_payload=routeb_payload,
            routeb_report_path=p,
            window_stability_payload=window_payload,
            window_stability_report_path=p,
            section5_payload=section5_payload,
            section5_report_path=p,
            config_payload=bad_config,
            config_path=p,
        )
    except ValueError as exc:
        assert "unexpected keys" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected ValueError for unexpected top-level config key.")


def test_build_report_rejects_unexpected_criteria_key(tmp_path: Path) -> None:
    routeb_payload = _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4)
    window_payload = _window_payload(pass_ok=True)
    section5_payload = _section5_payload(ratio=1.5, births=2.0, active_frac=1.0)
    bad_config = _config_payload()
    bad_config["criteria"]["extra_field"] = 123
    p = tmp_path / "fake.json"
    p.write_text("{}\n", encoding="utf-8")
    try:
        s6.build_report(
            routeb_payload=routeb_payload,
            routeb_report_path=p,
            window_stability_payload=window_payload,
            window_stability_report_path=p,
            section5_payload=section5_payload,
            section5_report_path=p,
            config_payload=bad_config,
            config_path=p,
        )
    except ValueError as exc:
        assert "criteria has unexpected keys" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected ValueError for unexpected criteria key.")


def test_build_report_rejects_wrong_criteria_type(tmp_path: Path) -> None:
    routeb_payload = _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4)
    window_payload = _window_payload(pass_ok=True)
    section5_payload = _section5_payload(ratio=1.5, births=2.0, active_frac=1.0)
    bad_config = _config_payload()
    bad_config["criteria"]["require_cell1_routeb_informative"] = "yes"
    p = tmp_path / "fake.json"
    p.write_text("{}\n", encoding="utf-8")
    try:
        s6.build_report(
            routeb_payload=routeb_payload,
            routeb_report_path=p,
            window_stability_payload=window_payload,
            window_stability_report_path=p,
            section5_payload=section5_payload,
            section5_report_path=p,
            config_payload=bad_config,
            config_path=p,
        )
    except ValueError as exc:
        assert "must be bool" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected ValueError for wrong criteria type.")


def test_build_report_rejects_impossible_threshold_range(tmp_path: Path) -> None:
    routeb_payload = _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4)
    window_payload = _window_payload(pass_ok=True)
    section5_payload = _section5_payload(ratio=1.5, births=2.0, active_frac=1.0)
    bad_config = _config_payload()
    bad_config["criteria"]["front_instability_proxy_active_step_fraction_threshold"] = 1.5
    p = tmp_path / "fake.json"
    p.write_text("{}\n", encoding="utf-8")
    try:
        s6.build_report(
            routeb_payload=routeb_payload,
            routeb_report_path=p,
            window_stability_payload=window_payload,
            window_stability_report_path=p,
            section5_payload=section5_payload,
            section5_report_path=p,
            config_payload=bad_config,
            config_path=p,
        )
    except ValueError as exc:
        assert "must be in [0,1]" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected ValueError for impossible threshold range.")


def test_markdown_echoes_provenance_and_non_promotion_markers(tmp_path: Path) -> None:
    routeb = _write_json(tmp_path / "routeb.json", _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4))
    window = _write_json(tmp_path / "window.json", _window_payload(pass_ok=True))
    section5 = _write_json(tmp_path / "section5.json", _section5_payload(ratio=1.5, births=3.0, active_frac=1.0))
    config = _write_json(tmp_path / "levelb_config.json", _config_payload())
    payload = s6.build_report(
        routeb_payload=json.loads(routeb.read_text(encoding="utf-8")),
        routeb_report_path=routeb,
        window_stability_payload=json.loads(window.read_text(encoding="utf-8")),
        window_stability_report_path=window,
        section5_payload=json.loads(section5.read_text(encoding="utf-8")),
        section5_report_path=section5,
        config_payload=json.loads(config.read_text(encoding="utf-8")),
        config_path=config,
    )
    md = s6._build_markdown(payload)
    assert "config_hash_sha256_identity" in md
    assert "config_hash_identity_basis" in md
    assert "level: `B`" in md
    assert "target: `1`" in md
    assert "non_promotion: `True`" in md
    assert "small_packet_interpretation_risk: `warn`" in md
    assert "Front instability alone is fail-closed" in md
    assert "Persistent Two-Lobe Organization Metrics" in md
    assert "Neck / Pinch Persistence Metrics" in md
    assert "Side-Specific Perturb-Response Asymmetry Metrics" in md
    assert "Interface-Localized Spark/Identity Concentration Metrics" in md
    assert "Post-Trigger Persistence / Re-Merge Lifetime Metrics" in md
    assert "Identity-Mediated Stabilization Signatures" in md
    assert "Joint Support Contract" in md
    assert "Diagnostic Family Rollup" in md
    assert "all_cells_persistent_two_lobe_observed" in md
    assert "all_cells_neck_pinch_persistence_observed" in md
    assert "all_cells_side_specific_asymmetry_observed" in md
    assert "all_cells_interface_localized_concentration_observed" in md
    assert "all_cells_post_trigger_persistence_remerge_observed" in md
    assert "all_cells_identity_mediated_stabilization_observed" in md
    assert "asymmetry_cell1" in md
    assert "interface_concentration_cell1" in md
    assert "persistence_remerge_cell1" in md
    assert "identity_stabilization_cell1" in md
    assert "joint supporting diagnostics" in md


def test_canonical_hash_stable_across_key_order_variants() -> None:
    base = _config_payload()
    reordered = {
        "criteria": dict(reversed(list(base["criteria"].items()))),
        "schema_id": base["schema_id"],
        "target": base["target"],
        "level": base["level"],
        "lane": base["lane"],
        "paper": base["paper"],
        "config_id": base["config_id"],
        "operational_definition": base["operational_definition"],
        "non_goals": list(base["non_goals"]),
        "non_promotion": base["non_promotion"],
        "fail_closed_rules": dict(base["fail_closed_rules"]),
    }
    assert s6._canonical_sha256(base) == s6._canonical_sha256(reordered)


def test_summary_surface_coherence_contract_is_pinned(tmp_path: Path) -> None:
    routeb = _write_json(tmp_path / "routeb.json", _routeb_payload(c1=True, c4=True, timeshift=True, informative_count=4))
    window = _write_json(tmp_path / "window.json", _window_payload(pass_ok=True))
    section5 = _write_json(tmp_path / "section5.json", _section5_payload(ratio=1.5, births=3.0, prunes=0.0, active_frac=1.0))
    config = _write_json(tmp_path / "levelb_config.json", _config_payload())
    payload = s6.build_report(
        routeb_payload=json.loads(routeb.read_text(encoding="utf-8")),
        routeb_report_path=routeb,
        window_stability_payload=json.loads(window.read_text(encoding="utf-8")),
        window_stability_report_path=window,
        section5_payload=json.loads(section5.read_text(encoding="utf-8")),
        section5_report_path=section5,
        config_payload=json.loads(config.read_text(encoding="utf-8")),
        config_path=config,
    )
    metrics = payload["levelb_split_metrics"]
    expected_order = [
        "persistent_two_lobe_organization",
        "neck_pinch_persistence",
        "side_specific_perturb_response_asymmetry",
        "interface_localized_spark_identity_concentration",
        "post_trigger_persistence_remerge_lifetime",
        "identity_mediated_stabilization_signatures",
    ]
    contract = metrics["joint_support_contract"]
    assert contract["required_families_in_order"] == expected_order
    assert contract["standalone_family_proxy_forbidden"] is True
    assert contract["scope"] == "level_b_effective_split_phenomenology_non_levelc"
    for family in expected_order:
        assert family in metrics
        fam = metrics[family]
        assert fam["metric_semantics"] == "level_b_effective_split_phenomenology_non_levelc"
        assert fam["aggregate"]["standalone_levelc_proxy_forbidden"] is True

    md = s6._build_markdown(payload)
    assert md.count("## Diagnostic Family Rollup") == 1
    assert md.count("## Per-Cell Diagnostic Lines (Family-Prefixed)") == 1
    assert md.count("## Joint Support Contract") == 1
    assert md.count("effective_split_behavior_status") == 1
    assert md.count("small_packet_interpretation_risk") == 1
    for heading in (
        "## Persistent Two-Lobe Organization Metrics",
        "## Neck / Pinch Persistence Metrics",
        "## Side-Specific Perturb-Response Asymmetry Metrics",
        "## Interface-Localized Spark/Identity Concentration Metrics",
        "## Post-Trigger Persistence / Re-Merge Lifetime Metrics",
        "## Identity-Mediated Stabilization Signatures",
    ):
        assert md.count(heading) == 1

    lines = md.splitlines()
    start = lines.index("## Per-Cell Diagnostic Lines (Family-Prefixed)") + 1
    end = lines.index("## Scope Guard")
    per_cell_lines = [line for line in lines[start:end] if line.strip()]
    expected_prefixes = (
        "- two_lobe_",
        "- neck_pinch_",
        "- asymmetry_",
        "- interface_concentration_",
        "- persistence_remerge_",
        "- identity_stabilization_",
    )
    for line in per_cell_lines:
        assert line.startswith("- ")
        assert any(line.startswith(prefix) for prefix in expected_prefixes)
        assert "effective_split_status" not in line
        assert "criteria_met_effective_split_behavior" not in line

    assert sum(1 for line in per_cell_lines if line.startswith("- two_lobe_")) == 2
    assert sum(1 for line in per_cell_lines if line.startswith("- neck_pinch_")) == 2
    assert sum(1 for line in per_cell_lines if line.startswith("- asymmetry_")) == 2
    assert sum(1 for line in per_cell_lines if line.startswith("- interface_concentration_")) == 2
    assert sum(1 for line in per_cell_lines if line.startswith("- persistence_remerge_")) == 2
    assert sum(1 for line in per_cell_lines if line.startswith("- identity_stabilization_")) == 2
    assert "- Level-B effective split phenomenology only; no Level-C certification claim." in md
    assert "- Identity-mediated stabilization signatures are joint-support diagnostics and not standalone Level-C proxies." in md
