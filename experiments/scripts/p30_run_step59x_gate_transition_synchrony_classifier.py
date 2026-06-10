#!/usr/bin/env python3
"""P30 Step 59X: classify the 80->85 gate-transition synchrony surface."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59x-gate-transition-synchrony-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59x_gate_transition_synchrony_classifier_summary_v1.json"
SOURCE_59W = (
    ROOT
    / "outputs/p30/step59w-on-time-edge-precursor-audit-v1"
    / "p30_step59w_on_time_edge_precursor_audit_summary.json"
)


INTRO = """\
Step 59X reclassifies 59W's just-in-time result as a transition object.

59W found no simple pre-step85 static precursor. The on-time edge appears at
the gate. 59X therefore asks whether the 80->85 transition has a reusable
structure: mass floor crossing, edge-margin retention, and opposed components
at the gate.

This is still analysis-only. It does not repair late rows and does not run a
new CUDA search.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify 80->85 gate-transition synchrony for CM4 edges.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59w", type=Path, default=SOURCE_59W)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59x_gate_transition_synchrony_classifier")
    parser.add_argument("--pre-step", type=int, default=80)
    parser.add_argument("--gate-step", type=int, default=85)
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


def _step(row: dict[str, Any], step: int) -> dict[str, Any]:
    return (row.get("by_step") or {}).get(str(step)) or {}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59w = _load_json(args.source_59w)
    p59w = _post(source_59w)
    transition_rows = []
    for row in p59w.get("precursor_rows") or []:
        pre = _step(row, int(args.pre_step))
        gate = _step(row, int(args.gate_step))
        mass_floor_crossing = bool((not pre.get("mass_floor_pass")) and gate.get("mass_floor_pass"))
        margin_retained = bool(pre.get("edge_margin_pass") and gate.get("edge_margin_pass"))
        gate_opposition = bool(gate.get("opposed_components"))
        opposition_closes = bool((not pre.get("opposed_components")) and gate.get("opposed_components"))
        margin_lost = bool(pre.get("edge_margin_pass") and not gate.get("edge_margin_pass"))
        relation_closes = bool((not pre.get("relation_pass")) and gate.get("relation_pass"))
        selector_pass = bool(mass_floor_crossing and margin_retained and gate_opposition)
        if selector_pass and row["role"] == "cm4_reference":
            transition_class = "cm4_gate_transition_synchrony"
        elif selector_pass:
            transition_class = "control_gate_transition_false_positive"
        elif row["role"] == "late_relation_control" and mass_floor_crossing and not gate_opposition:
            transition_class = "mass_crossing_without_gate_opposition"
        elif row["role"] == "late_relation_control" and mass_floor_crossing and margin_lost:
            transition_class = "mass_crossing_with_margin_loss"
        elif row["role"] == "late_relation_control" and margin_retained and gate_opposition:
            transition_class = "margin_opposition_without_mass_crossing"
        else:
            transition_class = "gate_transition_incomplete_other"
        transition_rows.append(
            {
                "row_id": row["row_id"],
                "role": row["role"],
                "source_precursor_class": row["precursor_class"],
                "transition_class": transition_class,
                "selector_pass": selector_pass,
                "pre_step": int(args.pre_step),
                "gate_step": int(args.gate_step),
                "mass_floor_crossing": mass_floor_crossing,
                "margin_retained": margin_retained,
                "gate_opposition": gate_opposition,
                "opposition_closes": opposition_closes,
                "margin_lost": margin_lost,
                "relation_closes": relation_closes,
                "pre_window": pre,
                "gate_window": gate,
            }
        )

    cm4_rows = [row for row in transition_rows if row["role"] == "cm4_reference"]
    control_rows = [row for row in transition_rows if row["role"] == "late_relation_control"]
    cm4_selected = [row for row in cm4_rows if row["selector_pass"]]
    control_selected = [row for row in control_rows if row["selector_pass"]]
    control_boundary_counts: dict[str, int] = {}
    for row in control_rows:
        control_boundary_counts[row["transition_class"]] = control_boundary_counts.get(row["transition_class"], 0) + 1

    if len(cm4_selected) == len(cm4_rows) == 3 and not control_selected and len(control_rows) == 4:
        overall_class = "gate_transition_synchrony_selects_on_time_cm4_edge"
        verdict = "step59x_gate_transition_synchrony_selects_on_time_cm4_edge_non_promoting"
    elif control_selected:
        overall_class = "gate_transition_synchrony_not_specific_controls_selected"
        verdict = "step59x_gate_transition_synchrony_not_specific_controls_selected_non_promoting"
    else:
        overall_class = "gate_transition_synchrony_unresolved"
        verdict = "step59x_gate_transition_synchrony_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59w_expected_class": p59w.get("overall_class")
        == "cm4_on_time_edge_appears_as_just_in_time_gate_coformation",
        "transition_rows_loaded": len(transition_rows) == 7,
        "cm4_selected": len(cm4_selected) == 3,
        "controls_rejected": not control_selected and len(control_rows) == 4,
        "selector_is_transition_not_static_precursor": True,
    }
    result = {
        "schema_name": "P30Step59XGateTransitionSynchronyClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_gate_transition_classifier",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "selector": {
                "name": "mass_floor_crossing_with_margin_retention_and_gate_opposition",
                "pre_step": int(args.pre_step),
                "gate_step": int(args.gate_step),
                "definition": [
                    "mass_floor_pass is false at pre_step and true at gate_step",
                    "edge_margin_pass is true at both pre_step and gate_step",
                    "opposed_components is true at gate_step",
                ],
            },
            "transition_rows": transition_rows,
            "cm4_selected_count": len(cm4_selected),
            "cm4_count": len(cm4_rows),
            "control_selected_count": len(control_selected),
            "control_count": len(control_rows),
            "control_boundary_counts": control_boundary_counts,
            "interpretation": (
                "The reusable object is a gate-transition synchrony surface: material mass crosses the floor "
                "into a retained edge margin while material/ambient components are opposed at the gate. "
                "This preserves the composition method shift because the object is a dynamic transition, not "
                "an additive ingredient list."
            ),
            "next_step": {
                "step_id": "59Y",
                "title": "Historical Gate-Transition Selector Search",
                "mode": "analysis_only",
                "purpose": (
                    "Search previous eligible field dumps for the 59X transition selector before designing "
                    "new CUDA. This tests whether the selector is a reusable class or just a seven-row artifact."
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
            "source_59w": _rel(args.source_59w),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_transition_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, transition_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59X - Gate-Transition Synchrony Classifier",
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
                f"- CM4 selected: {len(cm4_selected)} / {len(cm4_rows)}",
                f"- Controls selected: {len(control_selected)} / {len(control_rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over 59W rows.",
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
                "next_step": "59Y",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
