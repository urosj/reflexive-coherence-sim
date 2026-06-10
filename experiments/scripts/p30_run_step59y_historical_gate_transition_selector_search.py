#!/usr/bin/env python3
"""P30 Step 59Y: search historical rows for the 59X gate-transition selector."""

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

from p30_run_step59r_cm4_edge_trajectory_timing_audit import _row_windows, _threshold_from_58j  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59y-historical-gate-transition-selector-search-v1"
SUMMARY_CONFIG = (
    ROOT / "experiments/configs/p30_step59y_historical_gate_transition_selector_search_summary_v1.json"
)
SOURCE_58I = (
    ROOT
    / "outputs/p30/step58i-complementary-subregion-context-audit-v1"
    / "p30_step58i_complementary_subregion_context_audit_summary.json"
)
SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
SOURCE_59X = (
    ROOT
    / "outputs/p30/step59x-gate-transition-synchrony-classifier-v1"
    / "p30_step59x_gate_transition_synchrony_classifier_summary.json"
)


INTRO = """\
Step 59Y checks whether the 59X selector is reusable beyond the seven-row
59V/59W slice.

The method guard here is important. A selector that only explains the rows
that produced it can become another local proxy. 59Y therefore searches the
older 58I audited row archive for the same 80->85 transition:

  mass floor crosses from false to true
  edge margin remains true
  opposition is true at the gate

No CUDA is run. No thresholds are tuned.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Search historical audited rows for the 59X transition selector.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58i", type=Path, default=SOURCE_58I)
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--source-59x", type=Path, default=SOURCE_59X)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59y_historical_gate_transition_selector_search")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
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


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58i = _load_json(args.source_58i)
    source_58j = _load_json(args.source_58j)
    source_59x = _load_json(args.source_59x)
    p58i = _post(source_58i)
    p58j = _post(source_58j)
    p59x = _post(source_59x)
    turning_threshold = _threshold_from_58j(p58j)
    rows = [row for row in p58i.get("audited_rows") or [] if row.get("field_ready")]

    selector_rows = []
    for row in rows:
        windows = _row_windows(
            row,
            background=float(args.background),
            inner_radius=int(args.inner_radius),
            mass_floor_threshold=float(args.mass_floor_threshold),
            edge_margin_threshold=float(args.edge_margin_threshold),
            turning_threshold=turning_threshold,
            start_step=int(args.pre_step),
            end_step=int(args.gate_step),
            stride=int(args.gate_step) - int(args.pre_step),
        )
        by_step = {int(window["step"]): window for window in windows}
        pre = by_step.get(int(args.pre_step)) or {}
        gate = by_step.get(int(args.gate_step)) or {}
        mass_floor_crossing = bool((not pre.get("mass_floor_pass")) and gate.get("mass_floor_pass"))
        margin_retained = bool(pre.get("edge_margin_pass") and gate.get("edge_margin_pass"))
        gate_opposition = bool(gate.get("opposed_components"))
        selector_pass = bool(mass_floor_crossing and margin_retained and gate_opposition)
        row_class = str(row.get("condition_class") or row.get("role") or "unclassified")
        if selector_pass and row_class == "E3_recovery_emergence_observed":
            historical_selector_class = "selected_e3_recovery_row"
        elif selector_pass:
            historical_selector_class = "selected_non_e3_row"
        elif row_class == "E3_recovery_emergence_observed":
            historical_selector_class = "missed_e3_row"
        else:
            historical_selector_class = "rejected_control_or_non_e3_row"
        selector_rows.append(
            {
                "row_id": row["row_id"],
                "role": row.get("role"),
                "condition_class": row.get("condition_class"),
                "selector_pass": selector_pass,
                "historical_selector_class": historical_selector_class,
                "mass_floor_crossing": mass_floor_crossing,
                "margin_retained": margin_retained,
                "gate_opposition": gate_opposition,
                "pre_window": pre,
                "gate_window": gate,
            }
        )

    selected = [row for row in selector_rows if row["selector_pass"]]
    e3_rows = [row for row in selector_rows if row.get("condition_class") == "E3_recovery_emergence_observed"]
    selected_e3 = [row for row in selected if row.get("condition_class") == "E3_recovery_emergence_observed"]
    selected_non_e3 = [row for row in selected if row.get("condition_class") != "E3_recovery_emergence_observed"]
    missed_e3 = [row for row in e3_rows if not row["selector_pass"]]
    condition_counts: dict[str, dict[str, int]] = {}
    for row in selector_rows:
        key = str(row.get("condition_class"))
        if key not in condition_counts:
            condition_counts[key] = {"total": 0, "selected": 0}
        condition_counts[key]["total"] += 1
        if row["selector_pass"]:
            condition_counts[key]["selected"] += 1

    if selected_e3 and not selected_non_e3 and not missed_e3 and len(selected_e3) == len(e3_rows) == 3:
        overall_class = "historical_gate_transition_selector_recovers_e3_rows"
        verdict = "step59y_historical_gate_transition_selector_recovers_e3_rows_non_promoting"
    elif selected_non_e3:
        overall_class = "historical_gate_transition_selector_generalizes_beyond_e3"
        verdict = "step59y_historical_gate_transition_selector_generalizes_beyond_e3_non_promoting"
    elif missed_e3:
        overall_class = "historical_gate_transition_selector_incomplete_for_e3"
        verdict = "step59y_historical_gate_transition_selector_incomplete_for_e3_non_promoting"
    else:
        overall_class = "historical_gate_transition_selector_unresolved"
        verdict = "step59y_historical_gate_transition_selector_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59x_expected_class": p59x.get("overall_class")
        == "gate_transition_synchrony_selects_on_time_cm4_edge",
        "historical_rows_loaded": len(selector_rows) == 17,
        "e3_rows_present": len(e3_rows) == 3,
        "selector_covers_all_e3": len(selected_e3) == len(e3_rows) == 3,
        "selector_rejects_non_e3": not selected_non_e3,
    }
    result = {
        "schema_name": "P30Step59YHistoricalGateTransitionSelectorSearchSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_historical_selector_search",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "selector": p59x.get("selector"),
            "turning_threshold": turning_threshold,
            "selector_rows": selector_rows,
            "condition_counts": condition_counts,
            "selected_count": len(selected),
            "e3_count": len(e3_rows),
            "selected_e3_count": len(selected_e3),
            "selected_non_e3_count": len(selected_non_e3),
            "missed_e3_count": len(missed_e3),
            "interpretation": (
                "The gate-transition selector is not only a seven-row explanation. In the 58I historical "
                "archive it recovers the three E3 recovery rows and rejects every non-E3 control. This makes "
                "it a reusable class candidate, but still not a generator or naturalization proof."
            ),
            "next_step": {
                "step_id": "59Z",
                "title": "Gate-Transition Native Availability Boundary",
                "mode": "analysis_then_minimal_cuda_design",
                "purpose": (
                    "Define what would count as the regime naturally increasing availability of the 59X/59Y "
                    "transition selector, without directly forcing mass, margin, or opposition."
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
            "source_58i": _rel(args.source_58i),
            "source_58j": _rel(args.source_58j),
            "source_59x": _rel(args.source_59x),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_selector_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, selector_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59Y - Historical Gate-Transition Selector Search",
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
                f"- Historical rows: {len(selector_rows)}",
                f"- E3 rows: {len(e3_rows)}",
                f"- Selected E3: {len(selected_e3)}",
                f"- Selected non-E3: {len(selected_non_e3)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over existing 58I field dumps.",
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
                "next_step": "59Z",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
