#!/usr/bin/env python3
"""P30 Step 59T: define the on-time CM4 edge generator boundary."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59t-on-time-edge-generator-boundary-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59t_on_time_edge_generator_boundary_summary_v1.json"
SOURCE_59S = (
    ROOT
    / "outputs/p30/step59s-on-time-relation-gate-classifier-v1"
    / "p30_step59s_on_time_relation_gate_classifier_summary.json"
)
SOURCE_59Q = (
    ROOT
    / "outputs/p30/step59q-counterbalanced-edge-near-miss-boundary-v1"
    / "p30_step59q_counterbalanced_edge_near_miss_boundary_summary.json"
)


INTRO = """\
Step 59T defines the generator boundary after the on-time relation result.

59S showed that the CM4 material/balance edge is not selected by eventual
relation availability. Several near misses reach the relation late. The next
valid generator question must therefore preserve or create the relation at the
recovery-relevant phase, not merely add the missing ingredient or improve the
relation sometime later.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 59T on-time edge generator boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59s", type=Path, default=SOURCE_59S)
    parser.add_argument("--source-59q", type=Path, default=SOURCE_59Q)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59t_on_time_edge_generator_boundary")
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

    source_59s = _load_json(args.source_59s)
    source_59q = _load_json(args.source_59q)
    p59s = _post(source_59s)
    p59q = _post(source_59q)
    timing_rows = p59s.get("timing_rows") or []
    cm4_rows = [row for row in timing_rows if row.get("timing_gate_class") == "cm4_on_time_relation"]
    late_rows = [row for row in timing_rows if row.get("timing_gate_class") == "late_relation_without_cm4_recovery"]
    boundary_counts = p59q.get("boundary_class_counts") or {}
    candidate_paths = [
        {
            "candidate_id": "repair_high_mass_margin_deficit",
            "basis": "margin-deficit rows have mass and opposition but fail the edge margin at step85",
            "status": "rejected_for_now",
            "reason": (
                "59K already tried an additive balance-context repair on this family and converted it to "
                "balance-only compensation. A phase-aware analysis is required before any repair attempt."
            ),
        },
        {
            "candidate_id": "repair_low_mass_balance_edge",
            "basis": "low-mass rows have opposition and balance margin but lack the material floor",
            "status": "deferred",
            "reason": (
                "Adding material would repeat additive composability unless the intervention preserves timing "
                "and route opposition. This is not the smallest next test."
            ),
        },
        {
            "candidate_id": "force_route_opposition",
            "basis": "one row has mass and balance edge but both subregions collapse at step85",
            "status": "deferred",
            "reason": (
                "This targets route-ownership formation directly, but the evidence base is single-row and "
                "would likely become a new local optimization branch."
            ),
        },
        {
            "candidate_id": "cm4_on_time_edge_preservation",
            "basis": "three rows already express the relation at the recovery-relevant window",
            "status": "selected_next",
            "reason": (
                "This asks whether the observed relation can be preserved or reproduced. It tests composition "
                "as timing/role compatibility instead of repairing missing ingredients."
            ),
        },
    ]
    selected = [row for row in candidate_paths if row["status"] == "selected_next"]
    if len(cm4_rows) == 3 and late_rows and selected:
        overall_class = "on_time_edge_generator_boundary_prefers_preservation_before_repair"
        verdict = "step59t_on_time_edge_generator_boundary_defined_non_promoting"
    else:
        overall_class = "on_time_edge_generator_boundary_incomplete"
        verdict = "step59t_on_time_edge_generator_boundary_incomplete_non_promoting"
    checks = {
        "analysis_only": True,
        "source_59s_expected_class": p59s.get("overall_class")
        == "cm4_composition_requires_on_time_counterbalanced_relation",
        "cm4_on_time_rows_present": len(cm4_rows) == 3,
        "late_relation_rows_present": bool(late_rows),
        "candidate_path_selected": bool(selected),
    }
    result = {
        "schema_name": "P30Step59TOnTimeEdgeGeneratorBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_generator_boundary",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "cm4_on_time_rows": cm4_rows,
            "late_relation_rows": late_rows,
            "boundary_class_counts": boundary_counts,
            "candidate_paths": candidate_paths,
            "selected_next_object": "cm4_on_time_edge_preservation",
            "generator_boundary": (
                "Do not attempt ingredient repair until the on-time CM4 edge relation has been tested as "
                "a preservation/reproduction object. The required object is phase-aligned counterbalance, "
                "not mass, margin, or route opposition in isolation."
            ),
            "next_step": {
                "step_id": "59U",
                "title": "CM4 On-Time Edge Preservation Test Design",
                "mode": "analysis_design_before_cuda",
                "purpose": (
                    "Define a minimal CUDA gate that perturbs or repeats CM4 reference rows and evaluates "
                    "whether the on-time relation survives. Include matched late-relation and ingredient-only "
                    "controls."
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
            "source_59s": _rel(args.source_59s),
            "source_59q": _rel(args.source_59q),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59T - On-Time Edge Generator Boundary",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Selected Next Object",
                "",
                "cm4_on_time_edge_preservation",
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
                "next_step": "59U",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
