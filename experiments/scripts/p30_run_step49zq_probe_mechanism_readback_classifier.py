#!/usr/bin/env python3
"""P30 Step 49ZQ: classify what the local C/polarity probe exploited."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    SIM_V22,
    SIM_V23,
    _load_json,
    _rel,
    _sha256,
    _write_json,
    _write_jsonl,
    _write_text,
)


SOURCE_49ZP_ROOT = ROOT / "outputs/p30/step49zp-local-c-polarity-probe-validation-v1"
SOURCE_49ZP_SUMMARY = SOURCE_49ZP_ROOT / "p30_step49zp_local_c_polarity_probe_validation_summary.json"
SOURCE_49ZP_ROW_AUDITS = SOURCE_49ZP_ROOT / "p30_step49zp_local_c_polarity_probe_validation_row_audits.jsonl"
SOURCE_49ZP_CLASSIFIED = SOURCE_49ZP_ROOT / "p30_step49zp_local_c_polarity_probe_validation_classified_rows.jsonl"
SOURCE_49ZP_LADDER = SOURCE_49ZP_ROOT / "p30_step49zp_local_c_polarity_probe_validation_classification_ladder.json"
SOURCE_49ZN_SUMMARY = ROOT / "outputs/p30/step49zn-split-local-two-center-feedback-validation-v1/p30_step49zn_split_local_two_center_feedback_validation_summary.json"
SOURCE_49ZO_SUMMARY = ROOT / "outputs/p30/step49zo-mechanism-axis-refinement-v1/p30_step49zo_mechanism_axis_refinement_summary.json"

OUT_ROOT = ROOT / "outputs/p30/step49zq-probe-mechanism-readback-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zq_probe_mechanism_readback_classifier_summary_v1.json"


INTRO = """\
Step 49ZQ is the mechanism-readback classifier for the first successful H8/H9
local C/polarity probe.

49ZP showed that the v23 extension did its job: under explicit probe authority,
selected source rows expressed local-pair-like post-split geometry while the
previous J-coefficient feedback family had remained in the bounded
single-bipolar class.

That is still not native RC evidence. The policy ladder now requires asking
what the probe exploited before running a withdrawal ladder. 49ZQ therefore
does not search for a stronger probe. It classifies the observed mechanism
surface:

  Did the probe merely impose a local two-lobe template?
  Did the source state contain a susceptibility that made that template resolve
  as a local-pair object?
  Did controls respond as the same class or as a different scar class?

The output is a 49ZR design object: which probe authority should be weakened
or withdrawn first.
"""


CLASSES = [
    {
        "class_id": "step49zq_probe_mechanism_readback_classifier",
        "definition": "Classifies what 49ZP local C/polarity probe success exploited before withdrawal testing.",
        "introduced_by": "P30 Step 49ZQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "probe_exposes_checkpoint_pair_susceptibility",
        "definition": "Source rows with checkpoint scalar-pair proxy resolve the local C/polarity probe into local-pair-like delta geometry.",
        "introduced_by": "P30 Step 49ZQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_template_alone_insufficient",
        "definition": "A control row can receive the same local C/polarity probe support but resolves as single-bipolar scar rather than local-pair-like geometry.",
        "introduced_by": "P30 Step 49ZQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "source_control_response_split_by_lineage_state",
        "definition": "Probe response class separates by selected source lineage state versus premature-control state.",
        "introduced_by": "P30 Step 49ZQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "probe_imposes_difference_not_native_multiplication",
        "definition": "The probe is still an artificial bounded C delta and cannot be promoted as native recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZQ",
        "promotion_allowed": False,
    },
    {
        "class_id": "withdrawal_ladder_required",
        "definition": "The next admissible move is to weaken or withdraw probe authority and test whether the observed class survives.",
        "introduced_by": "P30 Step 49ZQ",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49ZP local C/polarity probe mechanism readback.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zp-summary", type=Path, default=SOURCE_49ZP_SUMMARY)
    parser.add_argument("--source-49zp-row-audits", type=Path, default=SOURCE_49ZP_ROW_AUDITS)
    parser.add_argument("--source-49zp-classified", type=Path, default=SOURCE_49ZP_CLASSIFIED)
    parser.add_argument("--source-49zp-ladder", type=Path, default=SOURCE_49ZP_LADDER)
    parser.add_argument("--source-49zn-summary", type=Path, default=SOURCE_49ZN_SUMMARY)
    parser.add_argument("--source-49zo-summary", type=Path, default=SOURCE_49ZO_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zq_probe_mechanism_readback_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with _repo(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out


def _metrics_from_audit(row: dict[str, Any]) -> dict[str, Any]:
    comp_metrics = ((row.get("component_pair_delta_classification") or {}).get("metrics") or {})
    pol_metrics = ((row.get("polarity_delta_classification") or {}).get("metrics") or {})
    telemetry = row.get("local_c_polarity_probe_telemetry") or {}
    endpoint = row.get("endpoint_scalar_pair_proxy") or {}
    pair = endpoint.get("selected_pair") or {}
    return {
        "row_id": row.get("row_id"),
        "candidate_id": row.get("candidate_id"),
        "mode": row.get("mode"),
        "h6_role": row.get("h6_role"),
        "selection_role": row.get("selection_role"),
        "seed": row.get("seed"),
        "split_step": row.get("split_step"),
        "runtime_class": row.get("runtime_class"),
        "delta_geometry_class": row.get("delta_geometry_class"),
        "field_delta_present": bool(row.get("field_delta_present")),
        "probe_applied": bool(telemetry.get("applied_steps")),
        "probe_applied_step_count": len(telemetry.get("applied_steps") or []),
        "probe_detected_step_count": len(telemetry.get("detected_steps") or []),
        "probe_support_pixel_count_max": int(telemetry.get("support_pixel_count_max") or 0),
        "probe_center_separation_px_max": telemetry.get("center_separation_px_max"),
        "probe_delta_abs_max": _safe_float(telemetry.get("delta_abs_max")),
        "probe_signed_lobe_delta_abs_max": _safe_float(telemetry.get("signed_lobe_delta_abs_max")),
        "local_pair_multiplicity": bool(comp_metrics.get("local_pair_multiplicity")),
        "local_pair_count_max": int(comp_metrics.get("local_pair_count_max") or 0),
        "local_pair_center_spread_max": _safe_float(comp_metrics.get("local_pair_center_spread_max")),
        "local_pair_paired_l1_fraction_max": _safe_float(
            comp_metrics.get("local_pair_paired_l1_fraction_max")
        ),
        "multiplicity_surfaces": list(comp_metrics.get("multiplicity_surfaces") or []),
        "bipolar_transform_candidate": bool(pol_metrics.get("bipolar_transform_candidate")),
        "polarity_multiplication_candidate": bool(pol_metrics.get("polarity_multiplication_candidate")),
        "raw_component_multiplicity": bool(pol_metrics.get("raw_component_multiplicity")),
        "projection_bipolar_resolved": bool(pol_metrics.get("projection_bipolar_resolved")),
        "source_sink_bipolar_resolved": bool(pol_metrics.get("source_sink_bipolar_resolved")),
        "peak_projection_lobe_separation_px": _safe_float(
            pol_metrics.get("peak_projection_lobe_separation_px")
        ),
        "peak_source_sink_lobe_separation_px": _safe_float(
            pol_metrics.get("peak_source_sink_lobe_separation_px")
        ),
        "endpoint_scalar_pair_proxy": bool(endpoint.get("pair_proxy")),
        "endpoint_component_count": int(endpoint.get("component_count") or 0),
        "endpoint_eligible_pair_count": int(endpoint.get("eligible_pair_count") or 0),
        "endpoint_selected_pair_separation_px": _safe_float(pair.get("separation_px")),
        "endpoint_selected_pair_balance": _safe_float(pair.get("balance")),
        "endpoint_selected_pair_score": _safe_float(pair.get("score")),
    }


def _attach_checkpoint_proxy(
    audit_metrics: list[dict[str, Any]], classified_rows: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    by_id = {str(row.get("row_id")): row for row in classified_rows}
    by_candidate_mode = {
        (str(row.get("candidate_id")), str(row.get("mode"))): row for row in classified_rows
    }
    out: list[dict[str, Any]] = []
    for row in audit_metrics:
        cls = by_id.get(str(row.get("row_id"))) or by_candidate_mode.get(
            (str(row.get("candidate_id")), str(row.get("mode")))
        )
        merged = dict(row)
        merged["checkpoint_scalar_pair_proxy"] = bool((cls or {}).get("checkpoint_scalar_pair_proxy"))
        merged["execute_reached"] = bool((cls or {}).get("execute_reached"))
        merged["execute_steps"] = list((cls or {}).get("execute_steps") or [])
        out.append(merged)
    return out


def _classify_rows(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    probe_rows = [row for row in rows if str(row.get("mode")) == "local_c_polarity_probe"]
    source = [row for row in probe_rows if row.get("h6_role") == "source_scalar_checkpoint_pair_proxy"]
    controls = [
        row for row in probe_rows if row.get("h6_role") == "premature_control_no_scalar_checkpoint_pair_proxy"
    ]
    applied_controls = [row for row in controls if row["probe_applied"]]
    source_local_pair = [row for row in source if row["local_pair_multiplicity"]]
    control_local_pair = [row for row in controls if row["local_pair_multiplicity"]]
    control_single_bipolar = [
        row for row in controls if row["delta_geometry_class"] == "resolved_single_bipolar_transform_without_pair_multiplication"
    ]
    source_checkpoint = [row for row in source if row["checkpoint_scalar_pair_proxy"]]
    control_checkpoint = [row for row in controls if row["checkpoint_scalar_pair_proxy"]]

    classified: list[dict[str, Any]] = []
    for row in probe_rows:
        classes = ["step49zq_probe_mechanism_readback_classifier", "probe_imposes_difference_not_native_multiplication"]
        if row["checkpoint_scalar_pair_proxy"]:
            classes.append("checkpoint_scalar_pair_proxy_present")
        else:
            classes.append("checkpoint_scalar_pair_proxy_absent")
        if row["probe_applied"]:
            classes.append("local_c_probe_applied")
        else:
            classes.append("local_c_probe_not_applied")
        if row["local_pair_multiplicity"]:
            classes.append("local_pair_like_delta_response")
        elif row["delta_geometry_class"] == "resolved_single_bipolar_transform_without_pair_multiplication":
            classes.append("single_bipolar_scar_response")
        elif row["field_delta_present"]:
            classes.append("field_delta_without_resolved_pair")
        if row["h6_role"] == "source_scalar_checkpoint_pair_proxy" and row["local_pair_multiplicity"]:
            classes.append("probe_exposes_checkpoint_pair_susceptibility")
        if (
            row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"
            and row["probe_applied"]
            and not row["local_pair_multiplicity"]
        ):
            classes.append("support_template_alone_insufficient")
        item = dict(row)
        item["assigned_row_classes"] = sorted(set(classes))
        classified.append(item)

    source_pair_rate = len(source_local_pair) / len(source) if source else 0.0
    control_pair_rate = len(control_local_pair) / len(controls) if controls else 0.0
    applied_control_pair_rate = len([row for row in applied_controls if row["local_pair_multiplicity"]]) / len(applied_controls) if applied_controls else 0.0
    source_checkpoint_rate = len(source_checkpoint) / len(source) if source else 0.0
    control_checkpoint_rate = len(control_checkpoint) / len(controls) if controls else 0.0
    same_support_control_not_pair = bool(applied_controls) and applied_control_pair_rate == 0.0

    if source_pair_rate == 1.0 and control_pair_rate == 0.0 and source_checkpoint_rate == 1.0:
        mechanism_class = "probe_exposes_checkpoint_pair_susceptibility_with_control_scar_response"
        verdict = "step49zq_source_state_susceptibility_classifier_supports_withdrawal_ladder"
    elif source_pair_rate > control_pair_rate:
        mechanism_class = "source_biased_probe_pair_response_unresolved_precondition"
        verdict = "step49zq_source_biased_probe_response_requires_more_readback"
    elif source_pair_rate > 0.0:
        mechanism_class = "probe_imposes_pair_template_without_source_specificity"
        verdict = "step49zq_probe_template_dominant_non_promoting"
    else:
        mechanism_class = "probe_pair_response_not_recovered"
        verdict = "step49zq_probe_mechanism_unresolved_non_promoting"

    aggregate = {
        "verdict": verdict,
        "mechanism_class": mechanism_class,
        "source_probe_rows": len(source),
        "control_probe_rows": len(controls),
        "source_checkpoint_proxy_rows": len(source_checkpoint),
        "control_checkpoint_proxy_rows": len(control_checkpoint),
        "source_local_pair_rows": len(source_local_pair),
        "control_local_pair_rows": len(control_local_pair),
        "control_single_bipolar_rows": len(control_single_bipolar),
        "applied_control_rows": len(applied_controls),
        "applied_control_local_pair_rows": len([row for row in applied_controls if row["local_pair_multiplicity"]]),
        "source_pair_rate": source_pair_rate,
        "control_pair_rate": control_pair_rate,
        "applied_control_pair_rate": applied_control_pair_rate,
        "source_checkpoint_rate": source_checkpoint_rate,
        "control_checkpoint_rate": control_checkpoint_rate,
        "same_support_control_not_pair": same_support_control_not_pair,
        "delta_geometry_class_counts": dict(sorted(Counter(row["delta_geometry_class"] for row in probe_rows).items())),
        "role_delta_geometry_class_counts": {
            role: dict(sorted(Counter(row["delta_geometry_class"] for row in role_rows).items()))
            for role, role_rows in [
                ("source_scalar_checkpoint_pair_proxy", source),
                ("premature_control_no_scalar_checkpoint_pair_proxy", controls),
            ]
        },
        "source_pair_metric_ranges": {
            "local_pair_count_max": [
                min((row["local_pair_count_max"] for row in source), default=0),
                max((row["local_pair_count_max"] for row in source), default=0),
            ],
            "local_pair_paired_l1_fraction_max": [
                min((row["local_pair_paired_l1_fraction_max"] for row in source), default=0.0),
                max((row["local_pair_paired_l1_fraction_max"] for row in source), default=0.0),
            ],
            "local_pair_center_spread_max": [
                min((row["local_pair_center_spread_max"] for row in source), default=0.0),
                max((row["local_pair_center_spread_max"] for row in source), default=0.0),
            ],
        },
        "control_pair_metric_ranges": {
            "local_pair_count_max": [
                min((row["local_pair_count_max"] for row in controls), default=0),
                max((row["local_pair_count_max"] for row in controls), default=0),
            ],
            "peak_projection_lobe_separation_px": [
                min((row["peak_projection_lobe_separation_px"] for row in controls), default=0.0),
                max((row["peak_projection_lobe_separation_px"] for row in controls), default=0.0),
            ],
        },
    }
    return classified, aggregate


def _build_ladder(source_ladder_path: Path, mechanism_class: str) -> dict[str, Any]:
    path = _repo(source_ladder_path)
    payload = _load_json(path) if path.exists() else {}
    out = dict(payload) if isinstance(payload, dict) else {}
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZQProbeMechanismReadbackClassifierLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zq_mechanism_classified"
    out["classes"] = classes
    out["step49zq_observed_mechanism_class"] = mechanism_class
    out["policy_ladder_position"] = [
        "probe_only_substrate_expressivity_established",
        "mechanism_readback_before_promotion",
        "withdrawal_or_weakening_required",
        "no_probe_naturalization_required_before_native_claim",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    mech = summary["mechanism_readback"]
    lines = [
        "# P30 Step 49ZQ - Probe Mechanism Readback Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Mechanism Class",
        "",
        f"`{mech['mechanism_class']}`",
        "",
        "## Result",
        "",
        f"- Source local-pair rows: {mech['source_local_pair_rows']} / {mech['source_probe_rows']}",
        f"- Control local-pair rows: {mech['control_local_pair_rows']} / {mech['control_probe_rows']}",
        f"- Applied control local-pair rows: {mech['applied_control_local_pair_rows']} / {mech['applied_control_rows']}",
        f"- Source checkpoint-proxy rows: {mech['source_checkpoint_proxy_rows']} / {mech['source_probe_rows']}",
        f"- Controls single-bipolar rows: {mech['control_single_bipolar_rows']} / {mech['control_probe_rows']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## 49ZR Design",
        "",
        summary["step49zr_design"],
        "",
        "## Boundary",
        "",
        "49ZQ is classification-only and promotes no native RC claim.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    if args.allow_overwrite and out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_49zp_summary = _load_json(args.source_49zp_summary)
    source_49zn_summary = _load_json(args.source_49zn_summary)
    source_49zo_summary = _load_json(args.source_49zo_summary)
    audits = _read_jsonl(args.source_49zp_row_audits)
    classified_source = _read_jsonl(args.source_49zp_classified)
    audit_metrics = [_metrics_from_audit(row) for row in audits if row.get("mode") == "local_c_polarity_probe"]
    merged_rows = _attach_checkpoint_proxy(audit_metrics, classified_source)
    classified_rows, mechanism = _classify_rows(merged_rows)

    checks = {
        "source_49zp_summary_loaded": bool(source_49zp_summary.get("verdict")),
        "source_49zp_non_promoting_probe_only": (
            (source_49zp_summary.get("claim_boundary") or {}).get("native_rc_evidence") is False
        ),
        "source_49zn_summary_loaded": bool(source_49zn_summary.get("verdict")),
        "source_49zo_summary_loaded": bool(source_49zo_summary.get("verdict")),
        "four_probe_rows_loaded": len(merged_rows) == 4,
        "source_rows_classified": mechanism["source_probe_rows"] == 2,
        "control_rows_classified": mechanism["control_probe_rows"] == 2,
        "source_local_pair_observed": mechanism["source_local_pair_rows"] == 2,
        "control_local_pair_rejected": mechanism["control_local_pair_rows"] == 0,
        "applied_control_did_not_pair": bool(mechanism["same_support_control_not_pair"]),
        "classification_rows_emitted": bool(classified_rows),
        "v23_exists": SIM_V23.exists(),
    }
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    verdict = str(mechanism["verdict"])
    step49zr_design = (
        "Run a withdrawal ladder on the same source/control panel. Reuse 49ZP full-probe and 49ZN "
        "no-feedback as anchors, then run weaker local C/polarity probes that reduce max_delta_C "
        "while keeping the detector/support surface fixed. If the source local-pair class survives "
        "amplitude withdrawal and controls remain scar/no-pair, the next rung can test support "
        "withdrawal. If it collapses immediately, 49ZP is classified as strong-probe substrate "
        "expressivity only."
    )
    interpretation = (
        "49ZQ classifies the 49ZP result as source-state susceptibility rather than mere support-template "
        "application. The decisive observation is that both selected source rows had the checkpoint scalar-pair "
        "proxy and resolved into local-pair-like delta geometry, while the premature-control rows did not. "
        "One control received the probe support but still resolved as a single-bipolar scar, so support placement "
        "alone is not sufficient. This makes 49ZR a probe-withdrawal test, not a stronger-probe search."
    )
    summary = {
        "schema_name": "P30Step49ZQProbeMechanismReadbackClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZQ",
        "phase_status": (
            "completed_probe_mechanism_readback_classification"
            if check_pass_count == len(checks)
            else "incomplete_probe_mechanism_readback_classification"
        ),
        "promotion_status": "non_promoting_classification_only",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {
            "source_49zp_summary": _rel(args.source_49zp_summary),
            "source_49zp_row_audits": _rel(args.source_49zp_row_audits),
            "source_49zp_classified": _rel(args.source_49zp_classified),
            "source_49zn_summary": _rel(args.source_49zn_summary),
            "source_49zo_summary": _rel(args.source_49zo_summary),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
        },
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "source_49zp_verdict": source_49zp_summary.get("verdict"),
        "source_49zp_observed_geometry_class": (
            source_49zp_summary.get("post_result_classification") or {}
        ).get("observed_geometry_class"),
        "source_49zn_observed_geometry_class": (
            source_49zn_summary.get("post_result_classification") or {}
        ).get("observed_geometry_class"),
        "source_49zo_observed_geometry_class": (
            source_49zo_summary.get("post_result_classification") or {}
        ).get("observed_geometry_class"),
        "mechanism_readback": mechanism,
        "classified_rows": classified_rows,
        "interpretation": interpretation,
        "step49zr_design": step49zr_design,
        "claim_boundary": {
            "classification_only": True,
            "probe_only_lineage": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "naturalization_required_before_native_claim": True,
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_jsonl(classified_path, classified_rows)
    _write_json(ladder_path, _build_ladder(args.source_49zp_ladder, str(mechanism["mechanism_class"])))
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "mechanism_class": mechanism["mechanism_class"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass_count == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
