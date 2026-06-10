#!/usr/bin/env python3
"""Paper-21 Section-6 Level-B effective split report (fail-closed scaffolding)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section6_levelb_split_report_v1"
POLICY_ID = "v21_section6_levelb_split_report_gate_v2"
CONFIG_SCHEMA_ID = "level_b_split_config_v1"
ROUTEB_SCHEMA_ID = "v20_dt_collapse_routeb_evaluability_report_v1"
WINDOW_STABILITY_SCHEMA_ID = "v20_dt_collapse_routeb_window_stability_v1"
SECTION5_SCHEMA_ID = "v21_section5_levela_diagnostics_v1"
SECTION6_FAMILY_ORDER: tuple[str, ...] = (
    "persistent_two_lobe_organization",
    "neck_pinch_persistence",
    "side_specific_perturb_response_asymmetry",
    "interface_localized_spark_identity_concentration",
    "post_trigger_persistence_remerge_lifetime",
    "identity_mediated_stabilization_signatures",
)

TOP_LEVEL_CONFIG_REQUIRED_KEYS = {
    "schema_id",
    "config_id",
    "paper",
    "lane",
    "level",
    "target",
    "non_promotion",
    "operational_definition",
    "criteria",
    "non_goals",
    "fail_closed_rules",
}

CRITERIA_REQUIRED_KEYS = {
    "min_informative_pair_count",
    "require_cell1_routeb_informative",
    "require_cell4_routeb_informative",
    "require_timeshift_falsification_pass",
    "require_routeb_local_window_stability_pass",
    "min_identity_proxy_band_ratio_mean",
    "min_identity_births_step_total",
    "front_instability_proxy_active_step_fraction_threshold",
}

FAIL_CLOSED_RULES_REQUIRED_KEYS = {
    "missing_or_ambiguous_config_must_fail_closed",
    "front_instability_alone_must_not_be_labeled_effective_split",
}


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _require_schema(payload: Mapping[str, Any], expected: str, *, label: str) -> None:
    observed = str(payload.get("schema_id") or "")
    if observed != expected:
        raise ValueError(f"{label}: unexpected schema_id={observed!r}; expected={expected!r}")


def _criteria_bool(config: Mapping[str, Any], key: str) -> bool:
    criteria = config.get("criteria") or {}
    if key not in criteria:
        raise ValueError(f"levelb_config.criteria missing required key: {key}")
    value = criteria[key]
    if not isinstance(value, bool):
        raise ValueError(f"levelb_config.criteria[{key}] must be bool; observed={value!r}")
    return value


def _criteria_float(config: Mapping[str, Any], key: str) -> float:
    criteria = config.get("criteria") or {}
    if key not in criteria:
        raise ValueError(f"levelb_config.criteria missing required key: {key}")
    value = criteria[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Invalid float criteria value for {key}: {value!r}")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"Invalid float criteria value for {key}: non-finite {value!r}")
    return out


def _criteria_int(config: Mapping[str, Any], key: str) -> int:
    criteria = config.get("criteria") or {}
    if key not in criteria:
        raise ValueError(f"levelb_config.criteria missing required key: {key}")
    value = criteria[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"Invalid int criteria value for {key}: {value!r}")
    return value


def _require_exact_keys(*, payload: Mapping[str, Any], expected_keys: set[str], label: str) -> None:
    observed_keys = set(payload.keys())
    missing = sorted(expected_keys - observed_keys)
    extra = sorted(observed_keys - expected_keys)
    if missing:
        raise ValueError(f"{label} missing required keys: {missing}")
    if extra:
        raise ValueError(f"{label} has unexpected keys: {extra}")


def _validate_levelb_config(config: Mapping[str, Any]) -> None:
    _require_schema(config, CONFIG_SCHEMA_ID, label="levelb_config")
    _require_exact_keys(payload=config, expected_keys=TOP_LEVEL_CONFIG_REQUIRED_KEYS, label="levelb_config")

    config_id = config.get("config_id")
    if not isinstance(config_id, str) or not config_id.strip():
        raise ValueError("levelb_config.config_id must be non-empty string")
    if config.get("paper") != "paper21":
        raise ValueError(f"levelb_config.paper must be 'paper21'; observed={config.get('paper')!r}")
    if config.get("lane") != "explore_only":
        raise ValueError(f"levelb_config.lane must be 'explore_only'; observed={config.get('lane')!r}")
    if config.get("level") != "B":
        raise ValueError(f"levelb_config.level must be 'B'; observed={config.get('level')!r}")
    if config.get("target") != 1:
        raise ValueError(f"levelb_config.target must be 1; observed={config.get('target')!r}")
    if config.get("non_promotion") is not True:
        raise ValueError(f"levelb_config.non_promotion must be true; observed={config.get('non_promotion')!r}")
    operational_definition = config.get("operational_definition")
    if not isinstance(operational_definition, str) or not operational_definition.strip():
        raise ValueError("levelb_config.operational_definition must be non-empty string")

    non_goals = config.get("non_goals")
    if not isinstance(non_goals, list) or not non_goals or not all(isinstance(row, str) and row.strip() for row in non_goals):
        raise ValueError("levelb_config.non_goals must be non-empty list[str]")

    criteria = config.get("criteria")
    if not isinstance(criteria, Mapping):
        raise ValueError("levelb_config.criteria must be an object")
    _require_exact_keys(payload=criteria, expected_keys=CRITERIA_REQUIRED_KEYS, label="levelb_config.criteria")

    min_pair_count = _criteria_int(config, "min_informative_pair_count")
    if min_pair_count < 1:
        raise ValueError(f"levelb_config.criteria.min_informative_pair_count must be >=1; observed={min_pair_count!r}")

    min_identity_proxy_band_ratio = _criteria_float(config, "min_identity_proxy_band_ratio_mean")
    if min_identity_proxy_band_ratio < 0.0:
        raise ValueError(
            "levelb_config.criteria.min_identity_proxy_band_ratio_mean must be >=0; "
            f"observed={min_identity_proxy_band_ratio!r}"
        )

    min_identity_births = _criteria_float(config, "min_identity_births_step_total")
    if min_identity_births < 0.0:
        raise ValueError(
            "levelb_config.criteria.min_identity_births_step_total must be >=0; "
            f"observed={min_identity_births!r}"
        )

    front_instability_threshold = _criteria_float(config, "front_instability_proxy_active_step_fraction_threshold")
    if front_instability_threshold < 0.0 or front_instability_threshold > 1.0:
        raise ValueError(
            "levelb_config.criteria.front_instability_proxy_active_step_fraction_threshold must be in [0,1]; "
            f"observed={front_instability_threshold!r}"
        )

    _criteria_bool(config, "require_cell1_routeb_informative")
    _criteria_bool(config, "require_cell4_routeb_informative")
    _criteria_bool(config, "require_timeshift_falsification_pass")
    _criteria_bool(config, "require_routeb_local_window_stability_pass")

    fail_closed_rules = config.get("fail_closed_rules")
    if not isinstance(fail_closed_rules, Mapping):
        raise ValueError("levelb_config.fail_closed_rules must be an object")
    _require_exact_keys(
        payload=fail_closed_rules, expected_keys=FAIL_CLOSED_RULES_REQUIRED_KEYS, label="levelb_config.fail_closed_rules"
    )
    for key in sorted(FAIL_CLOSED_RULES_REQUIRED_KEYS):
        val = fail_closed_rules.get(key)
        if not isinstance(val, bool):
            raise ValueError(f"levelb_config.fail_closed_rules[{key}] must be bool; observed={val!r}")
    if fail_closed_rules.get("missing_or_ambiguous_config_must_fail_closed") is not True:
        raise ValueError("levelb_config.fail_closed_rules.missing_or_ambiguous_config_must_fail_closed must be true")
    if fail_closed_rules.get("front_instability_alone_must_not_be_labeled_effective_split") is not True:
        raise ValueError(
            "levelb_config.fail_closed_rules.front_instability_alone_must_not_be_labeled_effective_split must be true"
        )


def _bounded_fraction(numer: int, denom: int) -> float:
    if denom <= 0:
        return 0.0
    out = float(numer) / float(denom)
    if out < 0.0:
        return 0.0
    if out > 1.0:
        return 1.0
    return out


def _persistent_two_lobe_metrics(
    *,
    window_stability_payload: Mapping[str, Any],
    routeb_findings: Mapping[str, Any],
) -> dict[str, Any]:
    family_stability = window_stability_payload.get("family_stability") or {}
    out_cells: list[dict[str, Any]] = []
    for cell in ("cell1", "cell4"):
        dip = family_stability.get(f"{cell}_dip") or {}
        control = family_stability.get(f"{cell}_control") or {}
        shift = family_stability.get(f"{cell}_shift") or {}

        dip_count = int(dip.get("count") or 0)
        control_count = int(control.get("count") or 0)
        shift_count = int(shift.get("count") or 0)

        dip_positive_fraction = _bounded_fraction(int(dip.get("dip_positive_count") or 0), dip_count)
        control_negative_fraction = _bounded_fraction(int(control.get("dip_negative_count") or 0), control_count)
        shift_negative_fraction = _bounded_fraction(int(shift.get("dip_negative_count") or 0), shift_count)
        two_lobe_persistence_score = min(
            dip_positive_fraction,
            control_negative_fraction,
            shift_negative_fraction,
        )
        routeb_informative = bool(routeb_findings.get(f"{cell}_routeb_informative"))

        out_cells.append(
            {
                "cell": cell,
                "dip_positive_fraction": dip_positive_fraction,
                "control_negative_fraction": control_negative_fraction,
                "shift_negative_fraction": shift_negative_fraction,
                "two_lobe_persistence_score": two_lobe_persistence_score,
                "routeb_informative": routeb_informative,
                "window_counts": {
                    "dip": dip_count,
                    "control": control_count,
                    "shift": shift_count,
                },
                "persistent_two_lobe_organization_observed": bool(
                    routeb_informative and two_lobe_persistence_score >= 1.0
                ),
                "standalone_levelc_proxy_forbidden": True,
            }
        )

    scores = [float(row["two_lobe_persistence_score"]) for row in out_cells]
    means = sum(scores) / float(len(scores)) if scores else 0.0
    mins = min(scores) if scores else 0.0
    maxs = max(scores) if scores else 0.0
    return {
        "metric_semantics": "level_b_effective_split_phenomenology_non_levelc",
        "score_definition": "min(dip_positive_fraction, control_negative_fraction, shift_negative_fraction) per cell",
        "cells": out_cells,
        "aggregate": {
            "cell_count": len(out_cells),
            "two_lobe_persistence_score_mean": means,
            "two_lobe_persistence_score_min": mins,
            "two_lobe_persistence_score_max": maxs,
            "all_cells_persistent_two_lobe_observed": all(
                bool(row["persistent_two_lobe_organization_observed"]) for row in out_cells
            ),
            "timeshift_falsification_pass": bool(routeb_findings.get("timeshift_falsification_pass")),
            "standalone_levelc_proxy_forbidden": True,
        },
    }


def _neck_pinch_persistence_metrics(
    *,
    window_stability_payload: Mapping[str, Any],
    routeb_findings: Mapping[str, Any],
    two_lobe_metrics: Mapping[str, Any],
) -> dict[str, Any]:
    family_stability = window_stability_payload.get("family_stability") or {}
    rows = window_stability_payload.get("rows") or []
    two_lobe_by_cell: dict[str, bool] = {}
    for row in two_lobe_metrics.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        cell = str(row.get("cell") or "")
        if not cell:
            continue
        two_lobe_by_cell[cell] = bool(row.get("persistent_two_lobe_organization_observed"))

    out_cells: list[dict[str, Any]] = []
    for cell in ("cell1", "cell4"):
        dip_rows = [
            row
            for row in rows
            if isinstance(row, Mapping) and str(row.get("cell") or "") == cell and str(row.get("family") or "") == "dip"
        ]
        if dip_rows:
            dip_count = len(dip_rows)
            dip_positive_fraction = _bounded_fraction(
                sum(1 for row in dip_rows if bool(row.get("dt_dip_detected"))),
                dip_count,
            )
            duration_positive_fraction = _bounded_fraction(
                sum(1 for row in dip_rows if int(row.get("duration_below_threshold_steps") or 0) > 0),
                dip_count,
            )
            first_steps = [int(row.get("first_dip_step")) for row in dip_rows if isinstance(row.get("first_dip_step"), int)]
            first_dip_step_present_fraction = _bounded_fraction(len(first_steps), dip_count)
            first_dip_step_span = int(max(first_steps) - min(first_steps)) if first_steps else None
            first_dip_step_stable = bool(first_dip_step_span == 0) if first_dip_step_span is not None else False
            dip_low_dt_fraction_mean = sum(float(row.get("dt_fraction_below_0p8_baseline") or 0.0) for row in dip_rows) / float(
                dip_count
            )
        else:
            dip = family_stability.get(f"{cell}_dip") or {}
            dip_count = int(dip.get("count") or 0)
            dip_positive_fraction = _bounded_fraction(int(dip.get("dip_positive_count") or 0), dip_count)
            duration_positive_fraction = dip_positive_fraction
            first_dip_step_present_fraction = 0.0
            first_dip_step_span = None
            first_dip_step_stable = False
            dip_low_dt_fraction_mean = None

        neck_pinch_persistence_score = min(dip_positive_fraction, duration_positive_fraction)
        routeb_informative = bool(routeb_findings.get(f"{cell}_routeb_informative"))
        two_lobe_support_observed = bool(two_lobe_by_cell.get(cell, False))
        joint_support_present = bool(routeb_informative and two_lobe_support_observed)
        neck_pinch_persistence_observed = bool(
            joint_support_present and neck_pinch_persistence_score >= 1.0 and first_dip_step_stable
        )
        out_cells.append(
            {
                "cell": cell,
                "dip_row_count": dip_count,
                "dip_positive_fraction": dip_positive_fraction,
                "duration_positive_fraction": duration_positive_fraction,
                "first_dip_step_present_fraction": first_dip_step_present_fraction,
                "first_dip_step_span_steps": first_dip_step_span,
                "first_dip_step_stable": first_dip_step_stable,
                "dip_low_dt_fraction_mean": dip_low_dt_fraction_mean,
                "neck_pinch_persistence_score": neck_pinch_persistence_score,
                "routeb_informative": routeb_informative,
                "two_lobe_support_observed": two_lobe_support_observed,
                "joint_support_required": True,
                "neck_pinch_persistence_observed": neck_pinch_persistence_observed,
                "standalone_levelc_proxy_forbidden": True,
            }
        )

    scores = [float(row["neck_pinch_persistence_score"]) for row in out_cells]
    return {
        "metric_semantics": "level_b_effective_split_phenomenology_non_levelc",
        "score_definition": "min(dip_positive_fraction, duration_positive_fraction) per cell; requires joint two-lobe+routeb support",
        "cells": out_cells,
        "aggregate": {
            "cell_count": len(out_cells),
            "neck_pinch_persistence_score_mean": (sum(scores) / float(len(scores))) if scores else 0.0,
            "neck_pinch_persistence_score_min": min(scores) if scores else 0.0,
            "neck_pinch_persistence_score_max": max(scores) if scores else 0.0,
            "all_cells_neck_pinch_persistence_observed": all(
                bool(row["neck_pinch_persistence_observed"]) for row in out_cells
            ),
            "joint_two_lobe_and_neck_pinch_support_required": True,
            "standalone_levelc_proxy_forbidden": True,
        },
    }


def _safe_mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / float(len(values)))


def _side_specific_perturb_response_asymmetry_metrics(
    *,
    window_stability_payload: Mapping[str, Any],
    routeb_findings: Mapping[str, Any],
    two_lobe_metrics: Mapping[str, Any],
    neck_pinch_metrics: Mapping[str, Any],
) -> dict[str, Any]:
    rows = window_stability_payload.get("rows") or []
    two_lobe_by_cell: dict[str, bool] = {}
    neck_by_cell: dict[str, bool] = {}
    for row in two_lobe_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                two_lobe_by_cell[cell] = bool(row.get("persistent_two_lobe_organization_observed"))
    for row in neck_pinch_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                neck_by_cell[cell] = bool(row.get("neck_pinch_persistence_observed"))

    out_cells: list[dict[str, Any]] = []
    for cell in ("cell1", "cell4"):
        control_rows = [
            row
            for row in rows
            if isinstance(row, Mapping) and str(row.get("cell") or "") == cell and str(row.get("family") or "") == "control"
        ]
        shift_rows = [
            row
            for row in rows
            if isinstance(row, Mapping) and str(row.get("cell") or "") == cell and str(row.get("family") or "") == "shift"
        ]
        control_ratio_mean = _safe_mean([float(row.get("dt_ratio") or 0.0) for row in control_rows])
        shift_ratio_mean = _safe_mean([float(row.get("dt_ratio") or 0.0) for row in shift_rows])
        control_low_dt_fraction_mean = _safe_mean(
            [float(row.get("dt_fraction_below_0p8_baseline") or 0.0) for row in control_rows]
        )
        shift_low_dt_fraction_mean = _safe_mean(
            [float(row.get("dt_fraction_below_0p8_baseline") or 0.0) for row in shift_rows]
        )
        ratio_contrast = (
            float(shift_ratio_mean - control_ratio_mean)
            if shift_ratio_mean is not None and control_ratio_mean is not None
            else 0.0
        )
        low_dt_contrast = (
            float(shift_low_dt_fraction_mean - control_low_dt_fraction_mean)
            if shift_low_dt_fraction_mean is not None and control_low_dt_fraction_mean is not None
            else 0.0
        )
        routeb_informative = bool(routeb_findings.get(f"{cell}_routeb_informative"))
        two_lobe_support_observed = bool(two_lobe_by_cell.get(cell, False))
        neck_pinch_support_observed = bool(neck_by_cell.get(cell, False))
        joint_support_present = bool(routeb_informative and two_lobe_support_observed and neck_pinch_support_observed)
        asymmetry_signal_positive = bool(ratio_contrast > 0.0 and low_dt_contrast > 0.0)
        asymmetry_observed = bool(joint_support_present and asymmetry_signal_positive)
        out_cells.append(
            {
                "cell": cell,
                "control_row_count": len(control_rows),
                "shift_row_count": len(shift_rows),
                "control_ratio_mean": control_ratio_mean,
                "shift_ratio_mean": shift_ratio_mean,
                "shift_minus_control_ratio_contrast": ratio_contrast,
                "control_low_dt_fraction_mean": control_low_dt_fraction_mean,
                "shift_low_dt_fraction_mean": shift_low_dt_fraction_mean,
                "shift_minus_control_low_dt_fraction_contrast": low_dt_contrast,
                "routeb_informative": routeb_informative,
                "two_lobe_support_observed": two_lobe_support_observed,
                "neck_pinch_support_observed": neck_pinch_support_observed,
                "joint_support_required": True,
                "asymmetry_signal_positive": asymmetry_signal_positive,
                "side_specific_perturb_response_asymmetry_observed": asymmetry_observed,
                "standalone_levelc_proxy_forbidden": True,
            }
        )

    ratio_contrasts = [float(row["shift_minus_control_ratio_contrast"]) for row in out_cells]
    lowdt_contrasts = [float(row["shift_minus_control_low_dt_fraction_contrast"]) for row in out_cells]
    return {
        "metric_semantics": "level_b_effective_split_phenomenology_non_levelc",
        "score_definition": (
            "per-cell shift-control contrasts for dt_ratio and low-dt fraction; "
            "asymmetry observed requires joint routeb+two_lobe+neck_pinch support"
        ),
        "cells": out_cells,
        "aggregate": {
            "cell_count": len(out_cells),
            "shift_minus_control_ratio_contrast_mean": (_safe_mean(ratio_contrasts) or 0.0),
            "shift_minus_control_ratio_contrast_min": min(ratio_contrasts) if ratio_contrasts else 0.0,
            "shift_minus_control_ratio_contrast_max": max(ratio_contrasts) if ratio_contrasts else 0.0,
            "shift_minus_control_low_dt_fraction_contrast_mean": (_safe_mean(lowdt_contrasts) or 0.0),
            "shift_minus_control_low_dt_fraction_contrast_min": min(lowdt_contrasts) if lowdt_contrasts else 0.0,
            "shift_minus_control_low_dt_fraction_contrast_max": max(lowdt_contrasts) if lowdt_contrasts else 0.0,
            "inter_cell_ratio_contrast_span": (
                float(max(ratio_contrasts) - min(ratio_contrasts)) if len(ratio_contrasts) >= 2 else 0.0
            ),
            "all_cells_side_specific_asymmetry_observed": all(
                bool(row["side_specific_perturb_response_asymmetry_observed"]) for row in out_cells
            ),
            "joint_two_lobe_neck_pinch_and_asymmetry_support_required": True,
            "standalone_levelc_proxy_forbidden": True,
        },
    }


def _interface_localized_spark_identity_concentration_metrics(
    *,
    routeb_findings: Mapping[str, Any],
    two_lobe_metrics: Mapping[str, Any],
    neck_pinch_metrics: Mapping[str, Any],
    asymmetry_metrics: Mapping[str, Any],
    section5_metrics: Mapping[str, Any],
) -> dict[str, Any]:
    two_lobe_by_cell: dict[str, bool] = {}
    neck_by_cell: dict[str, bool] = {}
    asymmetry_by_cell: dict[str, bool] = {}
    for row in two_lobe_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                two_lobe_by_cell[cell] = bool(row.get("persistent_two_lobe_organization_observed"))
    for row in neck_pinch_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                neck_by_cell[cell] = bool(row.get("neck_pinch_persistence_observed"))
    for row in asymmetry_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                asymmetry_by_cell[cell] = bool(row.get("side_specific_perturb_response_asymmetry_observed"))

    spark_interface_concentration_mean = float(section5_metrics.get("spark_proxy_interface_concentration_mean") or 0.0)
    identity_proxy_band_ratio_mean = float(section5_metrics.get("identity_proxy_band_ratio_mean") or 0.0)
    spark_proxy_active_step_fraction = float(section5_metrics.get("spark_proxy_active_step_fraction") or 0.0)
    spark_interface_concentration_clamped = _bounded_fraction(max(0.0, spark_interface_concentration_mean), 1)
    identity_proxy_band_ratio_clamped = min(1.0, max(0.0, identity_proxy_band_ratio_mean))
    concentration_signal_strength = min(spark_interface_concentration_clamped, identity_proxy_band_ratio_clamped)

    out_cells: list[dict[str, Any]] = []
    for cell in ("cell1", "cell4"):
        routeb_informative = bool(routeb_findings.get(f"{cell}_routeb_informative"))
        two_lobe_support_observed = bool(two_lobe_by_cell.get(cell, False))
        neck_pinch_support_observed = bool(neck_by_cell.get(cell, False))
        asymmetry_support_observed = bool(asymmetry_by_cell.get(cell, False))
        joint_support_present = bool(
            routeb_informative and two_lobe_support_observed and neck_pinch_support_observed and asymmetry_support_observed
        )
        concentration_signal_positive = bool(
            spark_interface_concentration_mean > 0.0
            and identity_proxy_band_ratio_mean > 0.0
            and spark_proxy_active_step_fraction > 0.0
        )
        interface_localized_concentration_observed = bool(joint_support_present and concentration_signal_positive)
        out_cells.append(
            {
                "cell": cell,
                "routeb_informative": routeb_informative,
                "two_lobe_support_observed": two_lobe_support_observed,
                "neck_pinch_support_observed": neck_pinch_support_observed,
                "asymmetry_support_observed": asymmetry_support_observed,
                "joint_support_required": True,
                "spark_interface_concentration_mean": spark_interface_concentration_mean,
                "identity_proxy_band_ratio_mean": identity_proxy_band_ratio_mean,
                "spark_proxy_active_step_fraction": spark_proxy_active_step_fraction,
                "concentration_signal_strength": concentration_signal_strength,
                "concentration_signal_positive": concentration_signal_positive,
                "interface_localized_spark_identity_concentration_observed": interface_localized_concentration_observed,
                "standalone_levelc_proxy_forbidden": True,
            }
        )

    return {
        "metric_semantics": "level_b_effective_split_phenomenology_non_levelc",
        "score_definition": (
            "global spark-interface + identity-band concentration witness bound to per-cell joint support; "
            "not standalone evidence"
        ),
        "global_inputs": {
            "spark_proxy_interface_concentration_mean": spark_interface_concentration_mean,
            "identity_proxy_band_ratio_mean": identity_proxy_band_ratio_mean,
            "spark_proxy_active_step_fraction": spark_proxy_active_step_fraction,
            "concentration_signal_strength": concentration_signal_strength,
        },
        "cells": out_cells,
        "aggregate": {
            "cell_count": len(out_cells),
            "concentration_signal_strength": concentration_signal_strength,
            "all_cells_interface_localized_concentration_observed": all(
                bool(row["interface_localized_spark_identity_concentration_observed"]) for row in out_cells
            ),
            "joint_two_lobe_neck_pinch_asymmetry_and_interface_support_required": True,
            "standalone_levelc_proxy_forbidden": True,
        },
    }


def _post_trigger_persistence_remerge_lifetime_metrics(
    *,
    window_stability_payload: Mapping[str, Any],
    routeb_findings: Mapping[str, Any],
    two_lobe_metrics: Mapping[str, Any],
    neck_pinch_metrics: Mapping[str, Any],
    asymmetry_metrics: Mapping[str, Any],
    interface_concentration_metrics: Mapping[str, Any],
) -> dict[str, Any]:
    rows = window_stability_payload.get("rows") or []
    two_lobe_by_cell: dict[str, bool] = {}
    neck_by_cell: dict[str, bool] = {}
    asymmetry_by_cell: dict[str, bool] = {}
    interface_by_cell: dict[str, bool] = {}
    for row in two_lobe_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                two_lobe_by_cell[cell] = bool(row.get("persistent_two_lobe_organization_observed"))
    for row in neck_pinch_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                neck_by_cell[cell] = bool(row.get("neck_pinch_persistence_observed"))
    for row in asymmetry_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                asymmetry_by_cell[cell] = bool(row.get("side_specific_perturb_response_asymmetry_observed"))
    for row in interface_concentration_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                interface_by_cell[cell] = bool(row.get("interface_localized_spark_identity_concentration_observed"))

    out_cells: list[dict[str, Any]] = []
    for cell in ("cell1", "cell4"):
        dip_rows = [
            row
            for row in rows
            if isinstance(row, Mapping) and str(row.get("cell") or "") == cell and str(row.get("family") or "") == "dip"
        ]
        control_rows = [
            row
            for row in rows
            if isinstance(row, Mapping) and str(row.get("cell") or "") == cell and str(row.get("family") or "") == "control"
        ]
        shift_rows = [
            row
            for row in rows
            if isinstance(row, Mapping) and str(row.get("cell") or "") == cell and str(row.get("family") or "") == "shift"
        ]
        dip_durations = [
            int(row.get("duration_below_threshold_steps") or 0)
            for row in dip_rows
            if bool(row.get("dt_dip_detected"))
        ]
        control_durations = [int(row.get("duration_below_threshold_steps") or 0) for row in control_rows]
        shift_durations = [int(row.get("duration_below_threshold_steps") or 0) for row in shift_rows]

        dip_row_count = len(dip_rows)
        control_row_count = len(control_rows)
        shift_row_count = len(shift_rows)
        dip_duration_positive_fraction = _bounded_fraction(sum(1 for d in dip_durations if d > 0), dip_row_count)
        control_false_persistence_fraction = _bounded_fraction(sum(1 for d in control_durations if d > 0), control_row_count)
        shift_false_persistence_fraction = _bounded_fraction(sum(1 for d in shift_durations if d > 0), shift_row_count)
        persistence_discriminability_score = min(
            dip_duration_positive_fraction,
            1.0 - control_false_persistence_fraction,
            1.0 - shift_false_persistence_fraction,
        )

        dip_duration_mean = _safe_mean([float(d) for d in dip_durations]) or 0.0
        dip_duration_min = float(min(dip_durations)) if dip_durations else 0.0
        dip_duration_max = float(max(dip_durations)) if dip_durations else 0.0
        routeb_informative = bool(routeb_findings.get(f"{cell}_routeb_informative"))
        two_lobe_support_observed = bool(two_lobe_by_cell.get(cell, False))
        neck_pinch_support_observed = bool(neck_by_cell.get(cell, False))
        asymmetry_support_observed = bool(asymmetry_by_cell.get(cell, False))
        interface_support_observed = bool(interface_by_cell.get(cell, False))
        joint_support_present = bool(
            routeb_informative
            and two_lobe_support_observed
            and neck_pinch_support_observed
            and asymmetry_support_observed
            and interface_support_observed
        )
        post_trigger_persistence_remerge_observed = bool(
            joint_support_present and persistence_discriminability_score >= 1.0 and dip_duration_mean > 0.0
        )
        out_cells.append(
            {
                "cell": cell,
                "dip_row_count": dip_row_count,
                "control_row_count": control_row_count,
                "shift_row_count": shift_row_count,
                "dip_duration_positive_fraction": dip_duration_positive_fraction,
                "control_false_persistence_fraction": control_false_persistence_fraction,
                "shift_false_persistence_fraction": shift_false_persistence_fraction,
                "persistence_discriminability_score": persistence_discriminability_score,
                "post_trigger_persistence_lifetime_steps_mean": dip_duration_mean,
                "post_trigger_persistence_lifetime_steps_min": dip_duration_min,
                "post_trigger_persistence_lifetime_steps_max": dip_duration_max,
                "routeb_informative": routeb_informative,
                "two_lobe_support_observed": two_lobe_support_observed,
                "neck_pinch_support_observed": neck_pinch_support_observed,
                "asymmetry_support_observed": asymmetry_support_observed,
                "interface_support_observed": interface_support_observed,
                "joint_support_required": True,
                "post_trigger_persistence_remerge_lifetime_observed": post_trigger_persistence_remerge_observed,
                "standalone_levelc_proxy_forbidden": True,
            }
        )

    score_values = [float(row["persistence_discriminability_score"]) for row in out_cells]
    lifetime_values = [float(row["post_trigger_persistence_lifetime_steps_mean"]) for row in out_cells]
    return {
        "metric_semantics": "level_b_effective_split_phenomenology_non_levelc",
        "score_definition": (
            "dip-duration persistence vs control/shift false-persistence fractions; "
            "observed requires joint support across prior metric families"
        ),
        "cells": out_cells,
        "aggregate": {
            "cell_count": len(out_cells),
            "persistence_discriminability_score_mean": (_safe_mean(score_values) or 0.0),
            "persistence_discriminability_score_min": min(score_values) if score_values else 0.0,
            "persistence_discriminability_score_max": max(score_values) if score_values else 0.0,
            "post_trigger_persistence_lifetime_steps_mean": (_safe_mean(lifetime_values) or 0.0),
            "post_trigger_persistence_lifetime_steps_min": min(lifetime_values) if lifetime_values else 0.0,
            "post_trigger_persistence_lifetime_steps_max": max(lifetime_values) if lifetime_values else 0.0,
            "all_cells_post_trigger_persistence_remerge_observed": all(
                bool(row["post_trigger_persistence_remerge_lifetime_observed"]) for row in out_cells
            ),
            "joint_support_required": True,
            "standalone_levelc_proxy_forbidden": True,
        },
    }


def _identity_mediated_stabilization_signatures_metrics(
    *,
    routeb_findings: Mapping[str, Any],
    two_lobe_metrics: Mapping[str, Any],
    neck_pinch_metrics: Mapping[str, Any],
    asymmetry_metrics: Mapping[str, Any],
    interface_concentration_metrics: Mapping[str, Any],
    persistence_remerge_metrics: Mapping[str, Any],
    section5_metrics: Mapping[str, Any],
) -> dict[str, Any]:
    two_lobe_by_cell: dict[str, bool] = {}
    neck_by_cell: dict[str, bool] = {}
    asymmetry_by_cell: dict[str, bool] = {}
    interface_by_cell: dict[str, bool] = {}
    persistence_by_cell: dict[str, bool] = {}
    for row in two_lobe_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                two_lobe_by_cell[cell] = bool(row.get("persistent_two_lobe_organization_observed"))
    for row in neck_pinch_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                neck_by_cell[cell] = bool(row.get("neck_pinch_persistence_observed"))
    for row in asymmetry_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                asymmetry_by_cell[cell] = bool(row.get("side_specific_perturb_response_asymmetry_observed"))
    for row in interface_concentration_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                interface_by_cell[cell] = bool(row.get("interface_localized_spark_identity_concentration_observed"))
    for row in persistence_remerge_metrics.get("cells") or []:
        if isinstance(row, Mapping):
            cell = str(row.get("cell") or "")
            if cell:
                persistence_by_cell[cell] = bool(row.get("post_trigger_persistence_remerge_lifetime_observed"))

    identity_births_step_total = float(section5_metrics.get("identity_births_step_total") or 0.0)
    identity_prunes_step_total = float(section5_metrics.get("identity_prunes_step_total") or 0.0)
    identity_proxy_band_ratio_mean = float(section5_metrics.get("identity_proxy_band_ratio_mean") or 0.0)
    births_plus_prunes = max(0.0, identity_births_step_total) + max(0.0, identity_prunes_step_total)
    birth_balance_fraction = (max(0.0, identity_births_step_total) / births_plus_prunes) if births_plus_prunes > 0.0 else 0.0
    identity_ratio_clamped = min(1.0, max(0.0, identity_proxy_band_ratio_mean))
    stabilization_signal_strength = min(identity_ratio_clamped, birth_balance_fraction)
    stabilization_signal_positive = bool(
        identity_births_step_total > 0.0
        and identity_proxy_band_ratio_mean > 1.0
        and identity_births_step_total >= identity_prunes_step_total
    )

    out_cells: list[dict[str, Any]] = []
    for cell in ("cell1", "cell4"):
        routeb_informative = bool(routeb_findings.get(f"{cell}_routeb_informative"))
        two_lobe_support_observed = bool(two_lobe_by_cell.get(cell, False))
        neck_pinch_support_observed = bool(neck_by_cell.get(cell, False))
        asymmetry_support_observed = bool(asymmetry_by_cell.get(cell, False))
        interface_support_observed = bool(interface_by_cell.get(cell, False))
        persistence_remerge_support_observed = bool(persistence_by_cell.get(cell, False))
        joint_support_present = bool(
            routeb_informative
            and two_lobe_support_observed
            and neck_pinch_support_observed
            and asymmetry_support_observed
            and interface_support_observed
            and persistence_remerge_support_observed
        )
        identity_mediated_stabilization_observed = bool(joint_support_present and stabilization_signal_positive)
        out_cells.append(
            {
                "cell": cell,
                "routeb_informative": routeb_informative,
                "two_lobe_support_observed": two_lobe_support_observed,
                "neck_pinch_support_observed": neck_pinch_support_observed,
                "asymmetry_support_observed": asymmetry_support_observed,
                "interface_support_observed": interface_support_observed,
                "persistence_remerge_support_observed": persistence_remerge_support_observed,
                "joint_support_required": True,
                "identity_births_step_total": identity_births_step_total,
                "identity_prunes_step_total": identity_prunes_step_total,
                "identity_proxy_band_ratio_mean": identity_proxy_band_ratio_mean,
                "birth_balance_fraction": birth_balance_fraction,
                "stabilization_signal_strength": stabilization_signal_strength,
                "stabilization_signal_positive": stabilization_signal_positive,
                "identity_mediated_stabilization_observed": identity_mediated_stabilization_observed,
                "standalone_levelc_proxy_forbidden": True,
            }
        )

    return {
        "metric_semantics": "level_b_effective_split_phenomenology_non_levelc",
        "score_definition": (
            "identity birth-prune balance and identity/proxy band support treated as stabilization signatures; "
            "observed requires joint support across all prior diagnostic families"
        ),
        "global_inputs": {
            "identity_births_step_total": identity_births_step_total,
            "identity_prunes_step_total": identity_prunes_step_total,
            "identity_proxy_band_ratio_mean": identity_proxy_band_ratio_mean,
            "birth_balance_fraction": birth_balance_fraction,
            "stabilization_signal_strength": stabilization_signal_strength,
            "stabilization_signal_positive": stabilization_signal_positive,
        },
        "cells": out_cells,
        "aggregate": {
            "cell_count": len(out_cells),
            "stabilization_signal_strength": stabilization_signal_strength,
            "all_cells_identity_mediated_stabilization_observed": all(
                bool(row["identity_mediated_stabilization_observed"]) for row in out_cells
            ),
            "joint_support_required": True,
            "standalone_levelc_proxy_forbidden": True,
        },
    }


def build_report(
    *,
    routeb_payload: Mapping[str, Any],
    routeb_report_path: Path,
    window_stability_payload: Mapping[str, Any],
    window_stability_report_path: Path,
    section5_payload: Mapping[str, Any],
    section5_report_path: Path,
    config_payload: Mapping[str, Any],
    config_path: Path,
) -> dict[str, Any]:
    _require_schema(routeb_payload, ROUTEB_SCHEMA_ID, label="routeb_report")
    _require_schema(window_stability_payload, WINDOW_STABILITY_SCHEMA_ID, label="window_stability_report")
    _require_schema(section5_payload, SECTION5_SCHEMA_ID, label="section5_report")
    _validate_levelb_config(config_payload)

    routeb_findings = routeb_payload.get("key_findings") or {}
    routeb_pairs = routeb_payload.get("pair_evaluations") or []
    routeb_informative_pair_count = sum(
        1 for row in routeb_pairs if isinstance(row, Mapping) and bool(row.get("informative_axis"))
    )
    window_findings = window_stability_payload.get("key_findings") or {}
    two_lobe_metrics = _persistent_two_lobe_metrics(
        window_stability_payload=window_stability_payload,
        routeb_findings=routeb_findings,
    )
    neck_pinch_metrics = _neck_pinch_persistence_metrics(
        window_stability_payload=window_stability_payload,
        routeb_findings=routeb_findings,
        two_lobe_metrics=two_lobe_metrics,
    )
    asymmetry_metrics = _side_specific_perturb_response_asymmetry_metrics(
        window_stability_payload=window_stability_payload,
        routeb_findings=routeb_findings,
        two_lobe_metrics=two_lobe_metrics,
        neck_pinch_metrics=neck_pinch_metrics,
    )
    section5_metrics = section5_payload.get("key_metrics") or {}
    interface_concentration_metrics = _interface_localized_spark_identity_concentration_metrics(
        routeb_findings=routeb_findings,
        two_lobe_metrics=two_lobe_metrics,
        neck_pinch_metrics=neck_pinch_metrics,
        asymmetry_metrics=asymmetry_metrics,
        section5_metrics=section5_metrics,
    )
    persistence_remerge_metrics = _post_trigger_persistence_remerge_lifetime_metrics(
        window_stability_payload=window_stability_payload,
        routeb_findings=routeb_findings,
        two_lobe_metrics=two_lobe_metrics,
        neck_pinch_metrics=neck_pinch_metrics,
        asymmetry_metrics=asymmetry_metrics,
        interface_concentration_metrics=interface_concentration_metrics,
    )
    identity_stabilization_metrics = _identity_mediated_stabilization_signatures_metrics(
        routeb_findings=routeb_findings,
        two_lobe_metrics=two_lobe_metrics,
        neck_pinch_metrics=neck_pinch_metrics,
        asymmetry_metrics=asymmetry_metrics,
        interface_concentration_metrics=interface_concentration_metrics,
        persistence_remerge_metrics=persistence_remerge_metrics,
        section5_metrics=section5_metrics,
    )

    min_pair_count = _criteria_int(config_payload, "min_informative_pair_count")
    min_identity_proxy_band_ratio = _criteria_float(config_payload, "min_identity_proxy_band_ratio_mean")
    min_identity_births = _criteria_float(config_payload, "min_identity_births_step_total")
    front_instability_threshold = _criteria_float(config_payload, "front_instability_proxy_active_step_fraction_threshold")

    cell1_ok = bool(routeb_findings.get("cell1_routeb_informative"))
    cell4_ok = bool(routeb_findings.get("cell4_routeb_informative"))
    timeshift_ok = bool(routeb_findings.get("timeshift_falsification_pass"))
    window_stability_ok = bool(window_findings.get("routeb_local_window_stability_pass"))
    pair_count_ok = int(routeb_informative_pair_count) >= int(min_pair_count)
    identity_proxy_band_ratio_mean = float(section5_metrics.get("identity_proxy_band_ratio_mean") or 0.0)
    identity_births_step_total = float(section5_metrics.get("identity_births_step_total") or 0.0)
    spark_proxy_active_step_fraction = float(section5_metrics.get("spark_proxy_active_step_fraction") or 0.0)
    identity_support_ok = bool(
        identity_proxy_band_ratio_mean >= min_identity_proxy_band_ratio
        and identity_births_step_total >= min_identity_births
    )

    routeb_support_ok = bool(
        (cell1_ok if _criteria_bool(config_payload, "require_cell1_routeb_informative") else True)
        and (cell4_ok if _criteria_bool(config_payload, "require_cell4_routeb_informative") else True)
        and (timeshift_ok if _criteria_bool(config_payload, "require_timeshift_falsification_pass") else True)
        and pair_count_ok
    )
    window_support_ok = bool(
        (window_stability_ok if _criteria_bool(config_payload, "require_routeb_local_window_stability_pass") else True)
    )

    effective_split_candidate = bool(routeb_support_ok and window_support_ok and identity_support_ok)
    front_instability_only = bool(
        spark_proxy_active_step_fraction >= front_instability_threshold
        and (not effective_split_candidate)
    )
    effective_split_status = "computed_effective_split_level_b" if effective_split_candidate else "insufficient"
    effective_split_behavior_status = (
        "criteria_met_effective_split_behavior"
        if effective_split_candidate
        else "criteria_not_met_effective_split_behavior"
    )
    failure_reasons: list[str] = []
    if not routeb_support_ok:
        failure_reasons.append("routeb_support_insufficient")
    if not window_support_ok:
        failure_reasons.append("window_stability_insufficient")
    if not identity_support_ok:
        failure_reasons.append("identity_support_insufficient")
    if front_instability_only:
        failure_reasons.append("front_instability_only_fail_closed")

    config_hash_canonical = _canonical_sha256(config_payload)
    config_hash_file = _sha256_path(config_path)
    section11 = {
        "config_schema_hard_check_pass": True,
        "config_identity_echo_hard_check_pass": bool(config_hash_canonical and config_hash_file),
        "routeb_schema_hard_check_pass": True,
        "window_stability_schema_hard_check_pass": True,
        "section5_schema_hard_check_pass": True,
        "effective_split_requires_config_hard_check_pass": True,
        "front_instability_fail_closed_hard_check_pass": not (
            front_instability_only and effective_split_status == "computed_effective_split_level_b"
        ),
        "non_levelc_language_hard_check_pass": True,
        "persistent_two_lobe_metrics_present_hard_check_pass": bool(
            (two_lobe_metrics.get("aggregate") or {}).get("cell_count") == 2
        ),
        "neck_pinch_metrics_present_hard_check_pass": bool(
            (neck_pinch_metrics.get("aggregate") or {}).get("cell_count") == 2
        ),
        "asymmetry_metrics_present_hard_check_pass": bool(
            (asymmetry_metrics.get("aggregate") or {}).get("cell_count") == 2
        ),
        "interface_concentration_metrics_present_hard_check_pass": bool(
            (interface_concentration_metrics.get("aggregate") or {}).get("cell_count") == 2
        ),
        "persistence_remerge_metrics_present_hard_check_pass": bool(
            (persistence_remerge_metrics.get("aggregate") or {}).get("cell_count") == 2
        ),
        "identity_stabilization_metrics_present_hard_check_pass": bool(
            (identity_stabilization_metrics.get("aggregate") or {}).get("cell_count") == 2
        ),
    }
    section11["all_pass"] = all(bool(v) for v in section11.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section6_levelb_effective_split_scaffold",
        },
        "interpretation_scope": {
            "level": "B",
            "target": 1,
            "scope": "effective_split_phenomenology_non_levelc",
            "non_promotion": True,
        },
        "operational_definition": str(config_payload.get("operational_definition") or ""),
        "config_provenance": {
            "config_path": str(config_path),
            "config_schema_id": str(config_payload.get("schema_id") or ""),
            "config_id": str(config_payload.get("config_id") or ""),
            "config_hash_identity_basis": "canonical_json_sorted_keys",
            "config_hash_sha256_identity": f"sha256:{config_hash_canonical}",
            "config_hash_sha256_file": f"sha256:{config_hash_file}",
            "config_hash_sha256_canonical_json": f"sha256:{config_hash_canonical}",
            "config_required_by_levelb_report": True,
        },
        "inputs": {
            "routeb_report_path": str(routeb_report_path),
            "routeb_report_hash_sha256": f"sha256:{_sha256_path(routeb_report_path)}",
            "window_stability_report_path": str(window_stability_report_path),
            "window_stability_report_hash_sha256": f"sha256:{_sha256_path(window_stability_report_path)}",
            "section5_report_path": str(section5_report_path),
            "section5_report_hash_sha256": f"sha256:{_sha256_path(section5_report_path)}",
        },
        "criteria_evaluation": {
            "routeb_informative_pair_count": int(routeb_informative_pair_count),
            "routeb_informative_pair_count_min_required": int(min_pair_count),
            "routeb_support_ok": routeb_support_ok,
            "window_stability_ok": window_support_ok,
            "identity_support_ok": identity_support_ok,
            "identity_proxy_band_ratio_mean": float(identity_proxy_band_ratio_mean),
            "identity_proxy_band_ratio_min_required": float(min_identity_proxy_band_ratio),
            "identity_births_step_total": float(identity_births_step_total),
            "identity_births_step_total_min_required": float(min_identity_births),
            "spark_proxy_active_step_fraction": float(spark_proxy_active_step_fraction),
            "front_instability_proxy_active_step_fraction_threshold": float(front_instability_threshold),
        },
        "levelb_split_metrics": {
            "persistent_two_lobe_organization": two_lobe_metrics,
            "neck_pinch_persistence": neck_pinch_metrics,
            "side_specific_perturb_response_asymmetry": asymmetry_metrics,
            "interface_localized_spark_identity_concentration": interface_concentration_metrics,
            "post_trigger_persistence_remerge_lifetime": persistence_remerge_metrics,
            "identity_mediated_stabilization_signatures": identity_stabilization_metrics,
            "joint_support_contract": {
                "required_families_in_order": list(SECTION6_FAMILY_ORDER),
                "standalone_family_proxy_forbidden": True,
                "scope": "level_b_effective_split_phenomenology_non_levelc",
            },
        },
        "levelb_verdict": {
            "effective_split_behavior_status": effective_split_behavior_status,
            "effective_split_status": effective_split_status,
            "effective_split_candidate": bool(effective_split_candidate),
            "front_instability_only": bool(front_instability_only),
            "failure_reasons": failure_reasons,
            "vocabulary_contract": "operational_non_ontological",
        },
        "non_promotion_contract": {
            "formal_spark_or_basin_birth_claim_made": False,
            "level_c_certification_required_for_formal_claims": True,
            "status": "active",
        },
        "section11_checks": section11,
        "section12_watchlist": {
            "front_instability_only_risk": "warn" if front_instability_only else "ok",
            "levelc_promotion_language_risk": "ok",
            "small_packet_interpretation_risk": "warn",
            "persistent_two_lobe_not_observed_any_cell": (
                "warn"
                if not bool((two_lobe_metrics.get("aggregate") or {}).get("all_cells_persistent_two_lobe_observed"))
                else "ok"
            ),
            "neck_pinch_not_observed_any_cell": (
                "warn"
                if not bool((neck_pinch_metrics.get("aggregate") or {}).get("all_cells_neck_pinch_persistence_observed"))
                else "ok"
            ),
            "asymmetry_not_observed_any_cell": (
                "warn"
                if not bool((asymmetry_metrics.get("aggregate") or {}).get("all_cells_side_specific_asymmetry_observed"))
                else "ok"
            ),
            "interface_concentration_not_observed_any_cell": (
                "warn"
                if not bool(
                    (interface_concentration_metrics.get("aggregate") or {}).get(
                        "all_cells_interface_localized_concentration_observed"
                    )
                )
                else "ok"
            ),
            "persistence_remerge_not_observed_any_cell": (
                "warn"
                if not bool(
                    (persistence_remerge_metrics.get("aggregate") or {}).get(
                        "all_cells_post_trigger_persistence_remerge_observed"
                    )
                )
                else "ok"
            ),
            "identity_stabilization_not_observed_any_cell": (
                "warn"
                if not bool(
                    (identity_stabilization_metrics.get("aggregate") or {}).get(
                        "all_cells_identity_mediated_stabilization_observed"
                    )
                )
                else "ok"
            ),
        },
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    verdict = payload.get("levelb_verdict") or {}
    checks = payload.get("section11_checks") or {}
    watchlist = payload.get("section12_watchlist") or {}
    cfg = payload.get("config_provenance") or {}
    criteria = payload.get("criteria_evaluation") or {}
    two_lobe = ((payload.get("levelb_split_metrics") or {}).get("persistent_two_lobe_organization")) or {}
    two_lobe_agg = two_lobe.get("aggregate") or {}
    neck_pinch = ((payload.get("levelb_split_metrics") or {}).get("neck_pinch_persistence")) or {}
    neck_pinch_agg = neck_pinch.get("aggregate") or {}
    asymmetry = ((payload.get("levelb_split_metrics") or {}).get("side_specific_perturb_response_asymmetry")) or {}
    asymmetry_agg = asymmetry.get("aggregate") or {}
    interface_conc = (
        (payload.get("levelb_split_metrics") or {}).get("interface_localized_spark_identity_concentration")
    ) or {}
    interface_conc_agg = interface_conc.get("aggregate") or {}
    persistence_remerge = (
        (payload.get("levelb_split_metrics") or {}).get("post_trigger_persistence_remerge_lifetime")
    ) or {}
    persistence_remerge_agg = persistence_remerge.get("aggregate") or {}
    identity_stabilization = (
        (payload.get("levelb_split_metrics") or {}).get("identity_mediated_stabilization_signatures")
    ) or {}
    identity_stabilization_agg = identity_stabilization.get("aggregate") or {}
    joint_support_contract = ((payload.get("levelb_split_metrics") or {}).get("joint_support_contract")) or {}
    lines = [
        "# Paper-21 Section-6 Level-B Effective Split Scaffold",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{checks.get('all_pass')}`",
        f"- effective_split_behavior_status: `{verdict.get('effective_split_behavior_status')}`",
        f"- effective_split_status: `{verdict.get('effective_split_status')}`",
        "",
        "## Config Provenance",
        f"- config_id: `{cfg.get('config_id')}`",
        f"- config_path: `{cfg.get('config_path')}`",
        f"- config_hash_sha256_identity: `{cfg.get('config_hash_sha256_identity')}`",
        f"- config_hash_identity_basis: `{cfg.get('config_hash_identity_basis')}`",
        f"- config_hash_sha256_file: `{cfg.get('config_hash_sha256_file')}`",
        "",
        "## Interpretation Scope",
        f"- level: `{(payload.get('interpretation_scope') or {}).get('level')}`",
        f"- target: `{(payload.get('interpretation_scope') or {}).get('target')}`",
        f"- non_promotion: `{(payload.get('interpretation_scope') or {}).get('non_promotion')}`",
        "",
        "## Criteria",
        f"- routeb_support_ok: `{criteria.get('routeb_support_ok')}`",
        f"- window_stability_ok: `{criteria.get('window_stability_ok')}`",
        f"- identity_support_ok: `{criteria.get('identity_support_ok')}`",
        f"- front_instability_threshold: `{criteria.get('front_instability_proxy_active_step_fraction_threshold')}`",
        f"- front_instability_only: `{verdict.get('front_instability_only')}`",
        "",
        "## Watchlist",
        f"- small_packet_interpretation_risk: `{watchlist.get('small_packet_interpretation_risk')}`",
        f"- front_instability_only_risk: `{watchlist.get('front_instability_only_risk')}`",
        "",
        "## Diagnostic Family Rollup",
        f"- two_lobe_all_cells_observed: `{two_lobe_agg.get('all_cells_persistent_two_lobe_observed')}`",
        f"- neck_pinch_all_cells_observed: `{neck_pinch_agg.get('all_cells_neck_pinch_persistence_observed')}`",
        f"- asymmetry_all_cells_observed: `{asymmetry_agg.get('all_cells_side_specific_asymmetry_observed')}`",
        f"- interface_concentration_all_cells_observed: `{interface_conc_agg.get('all_cells_interface_localized_concentration_observed')}`",
        f"- persistence_remerge_all_cells_observed: `{persistence_remerge_agg.get('all_cells_post_trigger_persistence_remerge_observed')}`",
        f"- identity_stabilization_all_cells_observed: `{identity_stabilization_agg.get('all_cells_identity_mediated_stabilization_observed')}`",
        "",
        "## Persistent Two-Lobe Organization Metrics",
        f"- two_lobe_persistence_score_mean: `{two_lobe_agg.get('two_lobe_persistence_score_mean')}`",
        f"- two_lobe_persistence_score_min: `{two_lobe_agg.get('two_lobe_persistence_score_min')}`",
        f"- all_cells_persistent_two_lobe_observed: `{two_lobe_agg.get('all_cells_persistent_two_lobe_observed')}`",
        "",
        "## Neck / Pinch Persistence Metrics",
        f"- neck_pinch_persistence_score_mean: `{neck_pinch_agg.get('neck_pinch_persistence_score_mean')}`",
        f"- neck_pinch_persistence_score_min: `{neck_pinch_agg.get('neck_pinch_persistence_score_min')}`",
        f"- all_cells_neck_pinch_persistence_observed: `{neck_pinch_agg.get('all_cells_neck_pinch_persistence_observed')}`",
        "",
        "## Side-Specific Perturb-Response Asymmetry Metrics",
        f"- shift_minus_control_ratio_contrast_mean: `{asymmetry_agg.get('shift_minus_control_ratio_contrast_mean')}`",
        f"- shift_minus_control_low_dt_fraction_contrast_mean: `{asymmetry_agg.get('shift_minus_control_low_dt_fraction_contrast_mean')}`",
        f"- all_cells_side_specific_asymmetry_observed: `{asymmetry_agg.get('all_cells_side_specific_asymmetry_observed')}`",
        "",
        "## Interface-Localized Spark/Identity Concentration Metrics",
        f"- concentration_signal_strength: `{interface_conc_agg.get('concentration_signal_strength')}`",
        f"- all_cells_interface_localized_concentration_observed: `{interface_conc_agg.get('all_cells_interface_localized_concentration_observed')}`",
        "",
        "## Post-Trigger Persistence / Re-Merge Lifetime Metrics",
        f"- persistence_discriminability_score_mean: `{persistence_remerge_agg.get('persistence_discriminability_score_mean')}`",
        f"- post_trigger_persistence_lifetime_steps_mean: `{persistence_remerge_agg.get('post_trigger_persistence_lifetime_steps_mean')}`",
        f"- all_cells_post_trigger_persistence_remerge_observed: `{persistence_remerge_agg.get('all_cells_post_trigger_persistence_remerge_observed')}`",
        "",
        "## Identity-Mediated Stabilization Signatures",
        f"- stabilization_signal_strength: `{identity_stabilization_agg.get('stabilization_signal_strength')}`",
        f"- all_cells_identity_mediated_stabilization_observed: `{identity_stabilization_agg.get('all_cells_identity_mediated_stabilization_observed')}`",
        "",
        "## Joint Support Contract",
        f"- required_families_in_order: `{joint_support_contract.get('required_families_in_order')}`",
        f"- standalone_family_proxy_forbidden: `{joint_support_contract.get('standalone_family_proxy_forbidden')}`",
        "",
        "## Per-Cell Diagnostic Lines (Family-Prefixed)",
    ]
    for row in two_lobe.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- two_lobe_{row.get('cell')}: score=`{row.get('two_lobe_persistence_score')}`, "
            f"observed=`{row.get('persistent_two_lobe_organization_observed')}`"
        )
    for row in neck_pinch.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- neck_pinch_{row.get('cell')}: neck_score=`{row.get('neck_pinch_persistence_score')}`, "
            f"stable_first_dip=`{row.get('first_dip_step_stable')}`, "
            f"observed=`{row.get('neck_pinch_persistence_observed')}`"
        )
    for row in asymmetry.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- asymmetry_{row.get('cell')}: ratio_contrast=`{row.get('shift_minus_control_ratio_contrast')}`, "
            f"low_dt_contrast=`{row.get('shift_minus_control_low_dt_fraction_contrast')}`, "
            f"observed=`{row.get('side_specific_perturb_response_asymmetry_observed')}`"
        )
    for row in interface_conc.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- interface_concentration_{row.get('cell')}: signal_strength=`{row.get('concentration_signal_strength')}`, "
            f"observed=`{row.get('interface_localized_spark_identity_concentration_observed')}`"
        )
    for row in persistence_remerge.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- persistence_remerge_{row.get('cell')}: score=`{row.get('persistence_discriminability_score')}`, "
            f"lifetime_mean=`{row.get('post_trigger_persistence_lifetime_steps_mean')}`, "
            f"observed=`{row.get('post_trigger_persistence_remerge_lifetime_observed')}`"
        )
    for row in identity_stabilization.get("cells") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- identity_stabilization_{row.get('cell')}: signal_strength=`{row.get('stabilization_signal_strength')}`, "
            f"observed=`{row.get('identity_mediated_stabilization_observed')}`"
        )
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Level-B effective split phenomenology only; no Level-C certification claim.",
            "- Front instability alone is fail-closed and cannot be labeled effective split.",
            "- Persistent two-lobe metrics are operational diagnostics and not Level-C certification.",
            "- Two-lobe and neck/pinch are joint supporting diagnostics; neither is a standalone proxy for Level-C semantics.",
            "- Asymmetry metrics are joint-support diagnostics and not standalone Level-C proxies.",
            "- Interface concentration metrics are joint-support diagnostics and not standalone Level-C proxies.",
            "- Persistence/re-merge metrics are joint-support diagnostics and not standalone Level-C proxies.",
            "- Identity-mediated stabilization signatures are joint-support diagnostics and not standalone Level-C proxies.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-6 Level-B effective split scaffold report.")
    p.add_argument("--routeb-evaluability-report", type=Path, required=True)
    p.add_argument("--routeb-window-stability-report", type=Path, required=True)
    p.add_argument("--section5-levela-report", type=Path, required=True)
    p.add_argument("--levelb-config", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    routeb_report = _resolve(args.routeb_evaluability_report, repo_root=repo_root)
    window_stability_report = _resolve(args.routeb_window_stability_report, repo_root=repo_root)
    section5_report = _resolve(args.section5_levela_report, repo_root=repo_root)
    levelb_config = _resolve(args.levelb_config, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    payload = build_report(
        routeb_payload=_load_json(routeb_report),
        routeb_report_path=routeb_report,
        window_stability_payload=_load_json(window_stability_report),
        window_stability_report_path=window_stability_report,
        section5_payload=_load_json(section5_report),
        section5_report_path=section5_report,
        config_payload=_load_json(levelb_config),
        config_path=levelb_config,
    )
    _write_json(out_dir / "reports" / "v21_section6_levelb_split_report_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section6_levelb_split_report_v1.md", _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("section11_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
