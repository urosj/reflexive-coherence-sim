#!/usr/bin/env python3
"""P30 Step 59W: audit pre-step85 precursors for CM4 on-time edges."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step59r_cm4_edge_trajectory_timing_audit import _row_windows  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59w-on-time-edge-precursor-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59w_on_time_edge_precursor_audit_summary_v1.json"
SOURCE_59V = (
    ROOT
    / "outputs/p30/step59v-cm4-on-time-edge-reproduction-gate-v1"
    / "p30_step59v_cm4_on_time_edge_reproduction_gate_summary.json"
)


INTRO = """\
Step 59W follows the 59V preservation result.

59V showed that the CM4 material/balance compatible edge reproduces on time
at step85 while late-relation controls remain off-time. That is a clean
preservation result, but it is not yet a generator. The next useful question is
not how to repair late rows. It is what precursor makes the relation arrive on
time in the rows where it is preserved.

59W therefore audits the same field dumps before step85. It classifies whether
the on-time edge is selected by an early single feature, by a pre-gate joint
surface, or by just-in-time dynamic co-formation at the gate.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit pre-step85 precursors for CM4 on-time edge rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59v", type=Path, default=SOURCE_59V)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59w_on_time_edge_precursor_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--start-step", type=int, default=65)
    parser.add_argument("--gate-step", type=int, default=85)
    parser.add_argument("--step-stride", type=int, default=5)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _load_component_runs(post_59v: dict[str, Any]) -> dict[str, dict[str, Any]]:
    runs: dict[str, dict[str, Any]] = {}
    for component in post_59v.get("component_runs") or []:
        path = component.get("summary_path")
        if not path:
            continue
        summary_path = _repo(str(path))
        if not summary_path.exists():
            continue
        summary = _load_json(summary_path)
        for run in summary.get("prepare_runs") or []:
            if run.get("row_id"):
                runs[str(run["row_id"])] = run
    return runs


def _first_step(windows: list[dict[str, Any]], key: str) -> int | None:
    for row in windows:
        if row.get(key):
            return int(row["step"])
    return None


def _row_at(windows: list[dict[str, Any]], step: int) -> dict[str, Any] | None:
    return next((row for row in windows if int(row["step"]) == int(step)), None)


def _feature_counts(rows: list[dict[str, Any]], step: int) -> dict[str, int]:
    keys = ["mass_floor_pass", "opposed_components", "edge_margin_pass", "relation_pass"]
    counts = dict.fromkeys(keys, 0)
    for row in rows:
        w = (row.get("by_step") or {}).get(str(step)) or {}
        for key in keys:
            if w.get(key):
                counts[key] += 1
    return counts


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59v = _load_json(args.source_59v)
    p59v = _post(source_59v)
    gate_rows = p59v.get("gate_rows") or []
    runs_by_id = _load_component_runs(p59v)
    turning_threshold = float(p59v.get("turning_threshold"))
    precursor_rows: list[dict[str, Any]] = []
    window_rows: list[dict[str, Any]] = []
    for gate_row in gate_rows:
        run = runs_by_id.get(str(gate_row["row_id"]))
        if not run:
            continue
        windows = _row_windows(
            run,
            background=float(args.background),
            inner_radius=int(args.inner_radius),
            mass_floor_threshold=float(args.mass_floor_threshold),
            edge_margin_threshold=float(args.edge_margin_threshold),
            turning_threshold=turning_threshold,
            start_step=int(args.start_step),
            end_step=int(args.gate_step),
            stride=int(args.step_stride),
        )
        relation_steps = [int(row["step"]) for row in windows if row["relation_pass"]]
        gate_window = _row_at(windows, int(args.gate_step))
        pre_gate_steps = [int(row["step"]) for row in windows if int(row["step"]) < int(args.gate_step)]
        pre_gate_relation_steps = [step for step in relation_steps if step < int(args.gate_step)]
        pre_gate_joint_count = max(
            (
                int(row["mass_floor_pass"])
                + int(row["opposed_components"])
                + int(row["edge_margin_pass"])
                for row in windows
                if int(row["step"]) < int(args.gate_step)
            ),
            default=0,
        )
        if gate_row["role"] == "cm4_reference" and gate_row["relation_at_gate"] and pre_gate_relation_steps:
            precursor_class = "pre_gate_relation_already_available"
        elif gate_row["role"] == "cm4_reference" and gate_row["relation_at_gate"] and pre_gate_joint_count >= 2:
            precursor_class = "pre_gate_partial_joint_surface_to_on_time_relation"
        elif gate_row["role"] == "cm4_reference" and gate_row["relation_at_gate"]:
            precursor_class = "just_in_time_gate_coformation"
        elif gate_row["role"] != "cm4_reference" and gate_row["relation_at_gate"]:
            precursor_class = "control_on_time_false_positive"
        elif relation_steps:
            precursor_class = "late_or_absent_control_relation"
        else:
            precursor_class = "no_relation_through_gate_window"
        row = {
            "row_id": gate_row["row_id"],
            "role": gate_row["role"],
            "gate_class": gate_row["gate_class"],
            "precursor_class": precursor_class,
            "first_mass_step": _first_step(windows, "mass_floor_pass"),
            "first_opposition_step": _first_step(windows, "opposed_components"),
            "first_margin_step": _first_step(windows, "edge_margin_pass"),
            "first_relation_step": relation_steps[0] if relation_steps else None,
            "relation_steps_through_gate": relation_steps,
            "pre_gate_relation_steps": pre_gate_relation_steps,
            "pre_gate_joint_count_max": pre_gate_joint_count,
            "gate_window": gate_window,
            "by_step": {str(int(window["step"])): window for window in windows},
        }
        precursor_rows.append(row)
        window_rows.extend({**window, "role": gate_row["role"], "gate_class": gate_row["gate_class"]} for window in windows)

    cm4_rows = [row for row in precursor_rows if row["role"] == "cm4_reference"]
    control_rows = [row for row in precursor_rows if row["role"] == "late_relation_control"]
    cm4_pre_relation = [row for row in cm4_rows if row["pre_gate_relation_steps"]]
    cm4_partial_joint = [row for row in cm4_rows if row["pre_gate_joint_count_max"] >= 2]
    control_on_time = [row for row in control_rows if row["gate_window"] and row["gate_window"]["relation_pass"]]
    feature_summary = {
        str(step): {
            "cm4": _feature_counts(cm4_rows, step),
            "controls": _feature_counts(control_rows, step),
        }
        for step in range(int(args.start_step), int(args.gate_step) + 1, int(args.step_stride))
    }
    pre_gate_feature_discriminants = []
    for step_text, counts in feature_summary.items():
        for feature in ["mass_floor_pass", "opposed_components", "edge_margin_pass", "relation_pass"]:
            if counts["cm4"][feature] == len(cm4_rows) and counts["controls"][feature] == 0:
                pre_gate_feature_discriminants.append({"step": int(step_text), "feature": feature})

    if len(cm4_rows) == 3 and len(control_rows) == 4 and len(cm4_pre_relation) == 3 and not control_on_time:
        overall_class = "cm4_on_time_edge_has_pre_gate_relation_precursor"
        verdict = "step59w_cm4_on_time_edge_has_pre_gate_relation_precursor_non_promoting"
    elif len(cm4_rows) == 3 and len(control_rows) == 4 and len(cm4_partial_joint) == 3 and not control_on_time:
        overall_class = "cm4_on_time_edge_has_pre_gate_partial_joint_precursor"
        verdict = "step59w_cm4_on_time_edge_has_pre_gate_partial_joint_precursor_non_promoting"
    elif len(cm4_rows) == 3 and len(control_rows) == 4 and not control_on_time:
        overall_class = "cm4_on_time_edge_appears_as_just_in_time_gate_coformation"
        verdict = "step59w_cm4_on_time_edge_appears_as_just_in_time_gate_coformation_non_promoting"
    else:
        overall_class = "cm4_on_time_edge_precursor_unresolved"
        verdict = "step59w_cm4_on_time_edge_precursor_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59v_expected_class": p59v.get("overall_class") == "cm4_on_time_edge_reproduced_with_controls_off_time",
        "all_gate_rows_loaded": len(precursor_rows) == len(gate_rows) == 7,
        "cm4_rows_loaded": len(cm4_rows) == 3,
        "control_rows_loaded": len(control_rows) == 4,
        "no_control_on_time_at_gate": not control_on_time,
        "precursor_rows_classified": all(row.get("precursor_class") for row in precursor_rows),
    }
    result = {
        "schema_name": "P30Step59WOnTimeEdgePrecursorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_precursor_audit",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "turning_threshold": turning_threshold,
            "precursor_rows": precursor_rows,
            "feature_summary": feature_summary,
            "pre_gate_feature_discriminants": pre_gate_feature_discriminants,
            "interpretation": (
                "59W tests whether the 59V preserved edge has an observable precursor before step85. "
                "This keeps the arc pointed at a reusable generator condition rather than repairing late rows."
            ),
            "next_step": {
                "step_id": "59X",
                "title": "On-Time Edge Generator Candidate Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Use the 59W precursor class to define the smallest generator candidate, or stop if the "
                    "precursor is just-in-time and not decomposable into a reusable condition."
                ),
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
            "source_59v": _rel(args.source_59v),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    row_path = out_root / f"{args.artifact_stem}_precursor_rows.jsonl"
    window_path = out_root / f"{args.artifact_stem}_window_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(row_path, precursor_rows)
    _write_jsonl(window_path, window_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59W - On-Time Edge Precursor Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Counts",
                "",
                f"- CM4 rows: {len(cm4_rows)}",
                f"- Control rows: {len(control_rows)}",
                f"- CM4 pre-gate relation rows: {len(cm4_pre_relation)}",
                f"- CM4 pre-gate partial-joint rows: {len(cm4_partial_joint)}",
                f"- Controls on-time at gate: {len(control_on_time)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over 59V field dumps.",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "59X",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
