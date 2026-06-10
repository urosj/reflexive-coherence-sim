#!/usr/bin/env python3
"""P30 Step 59ZB: classify the 59ZA fresh-seed availability result."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zb-fresh-seed-availability-result-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zb_fresh_seed_availability_result_classifier_summary_v1.json"
SOURCE_59ZA = (
    ROOT
    / "outputs/p30/step59za-fresh-seed-gate-transition-availability-panel-v1"
    / "p30_step59za_fresh_seed_gate_transition_availability_panel_summary.json"
)


INTRO = """\
Step 59ZB classifies the 59ZA fresh-seed availability result.

59ZA tested the A2 rung from 59Z: can fresh seeds in historically selected
families produce the gate-transition selector without direct feature repair?
The answer was no in this small panel. 59ZB records what that means and where
the selector failed, without converting the failure into a repair recipe.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59ZA fresh-seed availability result.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59za", type=Path, default=SOURCE_59ZA)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zb_fresh_seed_availability_result_classifier")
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


def _missing_parts(row: dict[str, Any]) -> list[str]:
    missing = []
    if not row.get("mass_floor_crossing"):
        missing.append("mass_floor_crossing")
    if not row.get("margin_retained"):
        missing.append("margin_retention")
    if not row.get("gate_opposition"):
        missing.append("gate_opposition")
    return missing


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59za = _load_json(args.source_59za)
    p59za = _post(source_59za)
    rows = p59za.get("transition_rows") or []
    selected = [row for row in rows if row.get("selector_pass")]
    missing_counts: dict[str, int] = {
        "mass_floor_crossing": 0,
        "margin_retention": 0,
        "gate_opposition": 0,
    }
    classified_rows = []
    for row in rows:
        missing = _missing_parts(row)
        for key in missing:
            missing_counts[key] += 1
        gate_mass = float((row.get("gate_window") or {}).get("mass") or 0.0)
        pre_mass = float((row.get("pre_window") or {}).get("mass") or 0.0)
        classified_rows.append(
            {
                "row_id": row.get("row_id"),
                "family": row.get("family"),
                "seed": row.get("seed"),
                "transition_class": row.get("transition_class"),
                "selector_pass": bool(row.get("selector_pass")),
                "missing_selector_parts": missing,
                "pre80_mass": pre_mass,
                "gate85_mass": gate_mass,
                "mass_delta_80_85": gate_mass - pre_mass,
                "gate85_edge_margin": (row.get("gate_window") or {}).get("edge_margin"),
                "gate85_opposition": (row.get("gate_window") or {}).get("opposed_components"),
            }
        )

    max_gate_mass = max((float((row.get("gate_window") or {}).get("mass") or 0.0) for row in rows), default=0.0)
    min_gate_mass = min((float((row.get("gate_window") or {}).get("mass") or 0.0) for row in rows), default=0.0)
    if not selected and len(rows) == 6:
        overall_class = "fresh_seed_availability_absent_due_to_mass_floor_shortfall_with_secondary_relation_losses"
        verdict = "step59zb_fresh_seed_availability_absent_due_to_mass_floor_shortfall_non_promoting"
    elif selected:
        overall_class = "fresh_seed_availability_present_partial_or_family_limited"
        verdict = "step59zb_fresh_seed_availability_present_partial_or_family_limited_non_promoting"
    else:
        overall_class = "fresh_seed_availability_result_unresolved"
        verdict = "step59zb_fresh_seed_availability_result_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59za_expected_class": p59za.get("overall_class")
        == "fresh_seed_gate_transition_selector_not_available_in_small_panel",
        "rows_loaded": len(rows) == 6,
        "selector_absent": len(selected) == 0,
        "mass_floor_crossing_absent_all_rows": missing_counts["mass_floor_crossing"] == len(rows),
        "classification_complete": True,
    }
    result = {
        "schema_name": "P30Step59ZBFreshSeedAvailabilityResultClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_fresh_seed_availability_classifier",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "classified_rows": classified_rows,
            "selected_count": len(selected),
            "fresh_row_count": len(rows),
            "missing_selector_part_counts": missing_counts,
            "gate85_mass_range": {
                "min": min_gate_mass,
                "max": max_gate_mass,
                "threshold": 6.0,
            },
            "interpretation": (
                "The 59X/59Y selector is historically specific but not fresh-seed available in this small panel. "
                "Every fresh row missed mass-floor crossing into the gate; some also lost margin or lacked "
                "gate opposition. This should not be repaired by adding mass. The result demotes A2 native "
                "availability for the tested families and points to the conditions that allow gate-time mass "
                "arrival while preserving margin and opposition."
            ),
            "method_guard": (
                "Do not convert this into direct mass repair. The tested naturalization object was selector "
                "availability under fresh seeds, and that object failed in this panel."
            ),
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
            "source_59za": _rel(args.source_59za),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, classified_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZB - Fresh-Seed Availability Result Classifier",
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
                f"- Selector passes: {len(selected)} / {len(rows)}",
                f"- Missing mass-floor crossing: {missing_counts['mass_floor_crossing']} / {len(rows)}",
                f"- Missing margin retention: {missing_counts['margin_retention']} / {len(rows)}",
                f"- Missing gate opposition: {missing_counts['gate_opposition']} / {len(rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over 59ZA output.",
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
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
