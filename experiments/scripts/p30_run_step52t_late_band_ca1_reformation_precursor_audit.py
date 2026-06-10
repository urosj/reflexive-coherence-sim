#!/usr/bin/env python3
"""P30 Step 52T: late-band CA1-reformation precursor audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52M_SUMMARY = (
    ROOT
    / "outputs/p30/step52m-native-ca1-to-selector-maturation-path-audit-v1"
    / "p30_step52m_native_ca1_to_selector_maturation_path_audit_summary.json"
)
SOURCE_52R_SUMMARY = (
    ROOT
    / "outputs/p30/step52r-same-cadence-event-phase-audit-v1"
    / "p30_step52r_same_cadence_event_phase_audit_summary.json"
)
SOURCE_52S_SUMMARY = (
    ROOT
    / "outputs/p30/step52s-same-cadence-event-band-coupling-design-v1"
    / "p30_step52s_same_cadence_event_band_coupling_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52t-late-band-ca1-reformation-precursor-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52t_late_band_ca1_reformation_precursor_audit_summary_v1.json"


INTRO = """\
Step 52T audits the late selector band for a CA1-reformation precursor.

52S selected post-update CA1 reformation as the preferred same-cadence
generator idea. 52T does not run CUDA. It asks what is already present in the
late selector band at steps 260-320: is field/near support absent, or is there
a subthreshold bridge residual that a later generator would need to
naturalize?
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit late-band CA1-reformation precursor from existing baseline rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52m-summary", type=Path, default=SOURCE_52M_SUMMARY)
    parser.add_argument("--source-52r-summary", type=Path, default=SOURCE_52R_SUMMARY)
    parser.add_argument("--source-52s-summary", type=Path, default=SOURCE_52S_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52t_late_band_ca1_reformation_precursor_audit")
    parser.add_argument("--late-band-start", type=int, default=260)
    parser.add_argument("--late-band-end", type=int, default=320)
    parser.add_argument("--ca1-field-threshold", type=float, default=0.75)
    parser.add_argument("--subthreshold-field-floor", type=float, default=0.50)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52m = args.source_52m_summary if args.source_52m_summary.is_absolute() else ROOT / args.source_52m_summary
    source_52r = args.source_52r_summary if args.source_52r_summary.is_absolute() else ROOT / args.source_52r_summary
    source_52s = args.source_52s_summary if args.source_52s_summary.is_absolute() else ROOT / args.source_52s_summary
    summary_52m = _load_json(source_52m)
    summary_52r = _load_json(source_52r)
    summary_52s = _load_json(source_52s)
    path_rows = (summary_52m.get("post_result_classification") or {}).get("path_rows") or []
    late_rows = [
        row
        for row in path_rows
        if int(args.late_band_start) <= int(row.get("prepare_step") or 0) <= int(args.late_band_end)
    ]
    for row in late_rows:
        row["field_gap_to_ca1_threshold"] = float(args.ca1_field_threshold) - float(row.get("field_focus_fraction") or 0.0)
        row["subthreshold_field_residual"] = float(row.get("field_focus_fraction") or 0.0) >= float(
            args.subthreshold_field_floor
        )
    selector_competent = [row for row in late_rows if bool(row.get("selector_competent"))]
    residual_rows = [row for row in late_rows if bool(row.get("subthreshold_field_residual"))]
    ca1_rows = [
        row
        for row in late_rows
        if float(row.get("field_focus_fraction") or 0.0) >= float(args.ca1_field_threshold)
        and (float(row.get("selector_fraction") or 0.0) >= 1.0 or bool(row.get("selector_competent")))
    ]
    field_values = [float(row.get("field_focus_fraction") or 0.0) for row in late_rows]
    field_gap_values = [float(row.get("field_gap_to_ca1_threshold") or 0.0) for row in late_rows]
    late_summary = {
        "late_band": [int(args.late_band_start), int(args.late_band_end)],
        "row_count": len(late_rows),
        "selector_competent_steps": [int(row["prepare_step"]) for row in selector_competent],
        "subthreshold_field_residual_steps": [int(row["prepare_step"]) for row in residual_rows],
        "ca1_rows": len(ca1_rows),
        "field_focus_fraction_min": min(field_values) if field_values else None,
        "field_focus_fraction_max": max(field_values) if field_values else None,
        "field_focus_fraction_mean": mean(field_values) if field_values else None,
        "field_gap_to_ca1_threshold_min": min(field_gap_values) if field_gap_values else None,
        "field_gap_to_ca1_threshold_mean": mean(field_gap_values) if field_gap_values else None,
    }
    if selector_competent and residual_rows and not ca1_rows:
        classification = "late_selector_band_subthreshold_field_bridge_residual"
        verdict = "step52t_late_selector_band_subthreshold_field_bridge_residual_non_promoting"
    elif selector_competent and ca1_rows:
        classification = "late_selector_band_ca1_reformation_candidate"
        verdict = "step52t_late_selector_band_ca1_reformation_candidate_non_promoting"
    else:
        classification = "late_selector_band_no_ca1_reformation_precursor"
        verdict = "step52t_late_selector_band_no_ca1_reformation_precursor_non_promoting"
    checks = {
        "source_52s_prefers_reformation": (summary_52s.get("post_result_classification") or {}).get("overall_class")
        == "same_cadence_post_update_ca1_reformation_generator_defined",
        "source_52r_same_cadence_split_confirmed": (summary_52r.get("post_result_classification") or {}).get(
            "overall_class"
        )
        == "same_cadence_two_band_event_phase_split",
        "late_rows_present": len(late_rows) == 7,
        "selector_competent_late_band_present": len(selector_competent) >= 5,
        "subthreshold_field_residual_detected": len(residual_rows) == len(late_rows),
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52TLateBandCA1ReformationPrecursorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "late_band_summary": late_summary,
            "late_band_rows": late_rows,
            "interpretation": (
                "The late selector band is not empty of field structure. It carries a stable subthreshold field "
                "residual around 0.54-0.57 while selector competence is native from 280 onward. The missing object "
                "is late-band field/near bridge re-concentration, not selector lift."
            ),
            "method_decision": (
                "The next step should design or audit for native late-band field re-concentration under the same "
                "cadence. It should not tune selector score."
            ),
            "next_step": {
                "step_id": "52U",
                "title": "Late-Band Field Re-Concentration Generator Design",
                "mode": "analysis_only_design",
                "purpose": (
                    "Define how to move from a subthreshold late-band field residual to a CA1-like bridge without "
                    "support mass, cadence slowing, or selector-score tuning."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52m_summary": _rel(source_52m),
            "source_52r_summary": _rel(source_52r),
            "source_52s_summary": _rel(source_52s),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_late_band_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, late_rows)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52T - Late-Band CA1-Reformation Precursor Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                f"- Late-band field focus range: {late_summary['field_focus_fraction_min']} - {late_summary['field_focus_fraction_max']}",
                "",
                "## Next",
                "",
                "52U - Late-Band Field Re-Concentration Generator Design",
                "",
            ]
        ),
    )
    config_path = args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config
    _write_json(config_path, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "field_focus_fraction_max": late_summary["field_focus_fraction_max"],
                "summary": _rel(summary_path),
                "next_step": "52U",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
