#!/usr/bin/env python3
"""P30 Step 59S: classify on-time relation gating for CM4 composition."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59s-on-time-relation-gate-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59s_on_time_relation_gate_classifier_summary_v1.json"
SOURCE_59R = (
    ROOT
    / "outputs/p30/step59r-cm4-edge-trajectory-timing-audit-v1"
    / "p30_step59r_cm4_edge_trajectory_timing_audit_summary.json"
)


INTRO = """\
Step 59S reclassifies the 59R timing result.

59R showed that some near misses reach the full counterbalanced relation in a
later window. That means the difference between CM4 compatible edges and
near misses is not simply whether the relation ever appears. The key question
is whether the relation is active on time, at the recovery-relevant window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59S on-time relation gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59r", type=Path, default=SOURCE_59R)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59s_on_time_relation_gate_classifier")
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


def _classify(row: dict[str, Any], gate_step: int) -> dict[str, Any]:
    relation_steps = [int(step) for step in row.get("relation_steps") or []]
    actual_cm4 = row.get("boundary_class") == "cm4_reference_edge"
    relation_at_gate = int(gate_step) in relation_steps
    if actual_cm4 and relation_at_gate:
        gate_class = "cm4_on_time_relation"
    elif relation_steps and not relation_at_gate:
        gate_class = "late_relation_without_cm4_recovery"
    elif actual_cm4:
        gate_class = "cm4_without_detected_gate_relation"
    else:
        gate_class = "no_relation_window"
    return {
        "row_id": row.get("row_id"),
        "boundary_class": row.get("boundary_class"),
        "route_class": row.get("route_class"),
        "actual_cm4_reference": actual_cm4,
        "relation_steps": relation_steps,
        "relation_at_gate": relation_at_gate,
        "first_relation_step": row.get("first_relation_step"),
        "last_relation_step": row.get("last_relation_step"),
        "max_relation_run": row.get("max_relation_run"),
        "timing_gate_class": gate_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59r = _load_json(args.source_59r)
    p59r = _post(source_59r)
    rows = [_classify(row, int(args.gate_step)) for row in p59r.get("trajectory_rows") or []]
    cm4_rows = [row for row in rows if row["actual_cm4_reference"]]
    on_time_rows = [row for row in rows if row["relation_at_gate"]]
    late_relation_rows = [row for row in rows if row["timing_gate_class"] == "late_relation_without_cm4_recovery"]
    false_on_time = [row for row in on_time_rows if not row["actual_cm4_reference"]]
    missing_on_time_cm4 = [row for row in cm4_rows if not row["relation_at_gate"]]
    if cm4_rows and len(on_time_rows) == len(cm4_rows) and not false_on_time and not missing_on_time_cm4:
        overall_class = "cm4_composition_requires_on_time_counterbalanced_relation"
        verdict = "step59s_on_time_relation_gate_classified_non_promoting"
    else:
        overall_class = "on_time_relation_gate_incomplete"
        verdict = "step59s_on_time_relation_gate_incomplete_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59r_loaded": bool(p59r.get("trajectory_rows")),
        "cm4_rows_present": len(cm4_rows) == 3,
        "all_cm4_on_time": not missing_on_time_cm4,
        "no_false_on_time_near_misses": not false_on_time,
        "late_relation_near_misses_present": bool(late_relation_rows),
    }
    result = {
        "schema_name": "P30Step59SOnTimeRelationGateClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_timing_gate",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "gate_step": int(args.gate_step),
            "timing_rows": rows,
            "cm4_on_time_count": len(on_time_rows),
            "late_relation_near_miss_count": len(late_relation_rows),
            "interpretation": (
                "The CM4 material/balance composition is not selected by eventual relation availability. "
                "Near misses can reach the full counterbalanced relation after the recovery-relevant window, "
                "but they are not CM4 compatible edges. The reusable property is on-time temporal overlap."
            ),
            "next_step": {
                "step_id": "59T",
                "title": "On-Time Edge Generator Boundary",
                "mode": "analysis_first",
                "purpose": (
                    "Define what could shift or preserve the counterbalanced relation at the recovery-relevant "
                    "window without using additive balance or mass repair."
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
        "source_artifacts": {"source_59r": _rel(args.source_59r)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_timing_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59S - On-Time Relation Gate Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                f"Gate step: {int(args.gate_step)}",
                "",
                f"CM4 on-time count: {len(on_time_rows)}",
                f"Late relation near-miss count: {len(late_relation_rows)}",
                "",
                "CUDA: none; analysis-only.",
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
                "next_step": "59T",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
