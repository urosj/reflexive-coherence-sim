#!/usr/bin/env python3
"""P30 Step 56D: audit event/phase coupling around material-turn coformation."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
import shutil
import sys
from statistics import mean
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53J_SUMMARY = (
    ROOT
    / "outputs/p30/step53j-fixed-context-role-availability-gate-v1"
    / "p30_step53j_fixed_context_role_availability_gate_summary.json"
)
SOURCE_53P_SUMMARY = (
    ROOT
    / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
    / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
)
SOURCE_54F_SUMMARY = (
    ROOT
    / "outputs/p30/step54f-early-route-availability-gate-v1"
    / "p30_step54f_early_route_availability_gate_summary.json"
)
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55J_SUMMARY = (
    ROOT
    / "outputs/p30/step55j-interface-capture-lip-design-probe-v1"
    / "p30_step55j_interface_capture_lip_design_probe_summary.json"
)
SOURCE_55N_SUMMARY = (
    ROOT
    / "outputs/p30/step55n-dynamic-turn-material-coformation-classifier-v1"
    / "p30_step55n_dynamic_turn_material_coformation_classifier_summary.json"
)
SOURCE_55P_SUMMARY = (
    ROOT
    / "outputs/p30/step55p-minimal-synchrony-conversion-probe-v1"
    / "p30_step55p_minimal_synchrony_conversion_probe_summary.json"
)
SOURCE_56B_SUMMARY = (
    ROOT
    / "outputs/p30/step56b-core-funded-lip-synchrony-conversion-probe-v1"
    / "p30_step56b_core_funded_lip_synchrony_conversion_probe_summary.json"
)
SOURCE_56C_SUMMARY = (
    ROOT
    / "outputs/p30/step56c-core-funded-lip-evidence-classifier-v1"
    / "p30_step56c_core_funded_lip_evidence_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56d-event-phase-coupling-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56d_event_phase_coupling_audit_summary_v1.json"


INTRO = """\
Step 56D audits live event/phase telemetry after static lip designs failed.

56C demoted static inner-lip rebalance as a material-retaining turn generator.
The natural TM4 rows still exist in the baseline regime, so 56D asks whether
the difference is visible in v22's live event telemetry: Appendix-C report-only
event status, split eligibility, normal-form witness signals, sparks, closure
births, and domain/homeostat phase around the step70-100 material/turn window.

This is analysis-only. It does not treat Appendix-C events as semantic basins;
it asks whether live event-phase timing is the next boundary object.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 56D event-phase coupling.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--source-55n-summary", type=Path, default=SOURCE_55N_SUMMARY)
    parser.add_argument("--source-55p-summary", type=Path, default=SOURCE_55P_SUMMARY)
    parser.add_argument("--source-56b-summary", type=Path, default=SOURCE_56B_SUMMARY)
    parser.add_argument("--source-56c-summary", type=Path, default=SOURCE_56C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56d_event_phase_coupling_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _run_map(*sources: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out = {}
    for source in sources:
        for run in source.get("prepare_runs") or []:
            if run.get("row_id") and run.get("hook_stream"):
                out[str(run["row_id"])] = run
    return out


def _selected_rows(source_55n: dict[str, Any], source_55p: dict[str, Any], source_56b: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in (source_55n.get("post_result_classification") or {}).get("coformation_rows") or []:
        if row.get("coformation_class") in {
            "TM1_material_without_turn",
            "TM2_turn_without_material",
            "TM4_turn_material_coformed_capture",
        }:
            item = dict(row)
            item["probe_family"] = "baseline_or_55j_existing"
            rows.append(item)
    for source, family in [(source_55p, "55p_shoulder_funded_lip"), (source_56b, "56b_core_funded_lip")]:
        for row in (source.get("post_result_classification") or {}).get("design_rows") or []:
            item = {
                "row_id": row.get("row_id"),
                "seed": row.get("seed"),
                "coformation_class": row.get("coformation_class"),
                "ladder_rung": row.get("ladder_rung"),
                "inner_capture": row.get("inner_capture"),
                "probe_family": family,
            }
            rows.append(item)
    return rows


def _summarize_hook(path: Path) -> dict[str, Any]:
    windows = {
        "early_1_69": lambda step: 1 <= step <= 69,
        "material_turn_70_100": lambda step: 70 <= step <= 100,
        "late_80_100": lambda step: 80 <= step <= 100,
        "post_101_160": lambda step: 101 <= step <= 160,
    }
    acc: dict[str, dict[str, list[float]]] = {
        name: defaultdict(list) for name in windows
    }
    closure_birth_steps = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            rec = json.loads(line)
            stage = rec.get("stage")
            step = int(rec.get("step") or 0)
            for name, pred in windows.items():
                if not pred(step):
                    continue
                if stage == "post_core_pre_closure":
                    bucket = acc[name]
                    for key in [
                        "appendix_c_event_witness_positive",
                        "appendix_c_event_admissibility_pass",
                        "appendix_c_event_routeb_support_present",
                        "appendix_c_event_window_stability_present",
                        "appendix_c_event_topology_compatible",
                        "appendix_c_split_execution_eligible",
                        "normal_form_sigma080_candidate_present",
                        "normal_form_sigma080_fit_ok",
                        "normal_form_sigma080_mu_positive",
                    ]:
                        value = rec.get(key)
                        if value is not None:
                            bucket[key].append(float(bool(value)))
                    for key in [
                        "normal_form_comparison_candidate_count",
                        "spark_proxy_interface_concentration",
                        "spark_proxy_direct_force_l1",
                        "C_mass",
                        "Rg_C",
                        "p2r_C",
                        "dt",
                    ]:
                        value = rec.get(key)
                        if value is not None:
                            bucket[key].append(float(value))
                elif stage == "post_closure":
                    births = float(rec.get("closure_births") or 0.0)
                    acc[name]["closure_births"].append(births)
                    if births > 0.0:
                        closure_birth_steps.append(step)
    summary = {"closure_birth_steps": closure_birth_steps}
    for name, bucket in acc.items():
        summary[name] = {}
        for key, values in bucket.items():
            if values:
                summary[name][key] = float(mean(values))
    return summary


def _class_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["coformation_class"])].append(row)
    out = {}
    for cls, cls_rows in sorted(grouped.items()):
        out[cls] = {"count": len(cls_rows), "row_ids": [row["row_id"] for row in cls_rows]}
        for window in ["material_turn_70_100", "late_80_100"]:
            keys = sorted(set().union(*(row.get("event_phase_summary", {}).get(window, {}).keys() for row in cls_rows)))
            out[cls][window] = {}
            for key in keys:
                vals = [row["event_phase_summary"][window][key] for row in cls_rows if key in row["event_phase_summary"].get(window, {})]
                if vals:
                    out[cls][window][key] = float(mean(vals))
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_54f = _load_json(args.source_54f_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55j = _load_json(args.source_55j_summary)
    source_55n = _load_json(args.source_55n_summary)
    source_55p = _load_json(args.source_55p_summary)
    source_56b = _load_json(args.source_56b_summary)
    source_56c = _load_json(args.source_56c_summary)
    run_by_id = _run_map(source_53f, source_53j, source_53p, source_54f, source_54s, source_55j, source_55p, source_56b)
    rows = []
    for row in _selected_rows(source_55n, source_55p, source_56b):
        run = run_by_id.get(str(row["row_id"]))
        if not run:
            continue
        item = dict(row)
        item["hook_stream"] = run.get("hook_stream")
        item["event_phase_summary"] = _summarize_hook(ROOT / str(run["hook_stream"]))
        rows.append(item)
    class_summary = _class_summary(rows)
    tm4 = class_summary.get("TM4_turn_material_coformed_capture", {})
    tm1 = class_summary.get("TM1_material_without_turn", {})
    tm2 = class_summary.get("TM2_turn_without_material", {})
    tm4_late_event = float((tm4.get("late_80_100") or {}).get("appendix_c_event_admissibility_pass") or 0.0)
    control_late_event = max(
        float((tm1.get("late_80_100") or {}).get("appendix_c_event_admissibility_pass") or 0.0),
        float((tm2.get("late_80_100") or {}).get("appendix_c_event_admissibility_pass") or 0.0),
    )
    if tm4 and tm4_late_event > control_late_event:
        overall_class = "late_event_phase_coupling_candidate_for_coformation"
        verdict = "step56d_late_event_phase_coupling_candidate_for_coformation_non_promoting"
    elif rows:
        overall_class = "event_phase_coupling_not_yet_discriminative"
        verdict = "step56d_event_phase_coupling_not_yet_discriminative_non_promoting"
    else:
        overall_class = "event_phase_coupling_audit_incomplete"
        verdict = "step56d_event_phase_coupling_audit_incomplete_non_promoting"
    checks = {
        "source_56c_expected_object": (source_56c.get("post_result_classification") or {}).get("retained_missing_object")
        == "live_event_phase_material_retaining_turn_coupling",
        "relevant_rows_loaded": len(rows) >= 7,
        "tm1_tm2_tm4_present": all(key in class_summary for key in ["TM1_material_without_turn", "TM2_turn_without_material", "TM4_turn_material_coformed_capture"]),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56DEventPhaseCouplingAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "event_phase_rows": rows,
            "class_summary": class_summary,
            "interpretation": (
                "56D tests whether live Appendix-C/witness/spark/closure telemetry separates TM4 from the "
                "material-only and turn-only controls. A positive result would make event-phase coupling the next "
                "candidate generator; a negative result means the live boundary is still not captured by these "
                "available telemetry axes."
            ),
            "next_step": {
                "step_id": "56E",
                "title": "Event-Phase Boundary Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether event-phase telemetry should become the next generator boundary or be demoted.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_56c_summary": _rel(args.source_56c_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_event_phase_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56D - Event-Phase Coupling Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Rows loaded: {len(rows)}",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "rows_loaded": len(rows),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
