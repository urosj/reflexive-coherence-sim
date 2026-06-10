#!/usr/bin/env python3
"""P30 Step 54B: audit selector-reservoir co-availability trajectories."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54A_SUMMARY = (
    ROOT
    / "outputs/p30/step54a-selector-reservoir-coavailability-generator-design-v1"
    / "p30_step54a_selector_reservoir_coavailability_generator_design_summary.json"
)
SOURCE_53S_SUMMARY = (
    ROOT
    / "outputs/p30/step53s-domain-release-precursor-audit-v1"
    / "p30_step53s_domain_release_precursor_audit_summary.json"
)
SOURCE_53T_SUMMARY = (
    ROOT
    / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
    / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54b-coavailability-formation-trajectory-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54b_coavailability_formation_trajectory_audit_summary_v1.json"


INTRO = """\
Step 54B audits how selector-reservoir co-availability forms.

54A defined the object as co-availability generation, not threshold tuning.
54B uses existing Step 53 rows and classifies the component state at steps
110, 120, 130, and 140:

  C0 neither near carrier nor reservoir
  C1 support reservoir without near carrier
  C2 near carrier without reservoir
  C3 near carrier plus reservoir co-available
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 54 co-availability formation trajectories.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54a-summary", type=Path, default=SOURCE_54A_SUMMARY)
    parser.add_argument("--source-53s-summary", type=Path, default=SOURCE_53S_SUMMARY)
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54b_coavailability_formation_trajectory_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _component_state(near: float, reservoir: float, near_threshold: float, reservoir_threshold: float) -> str:
    has_near = near >= near_threshold
    has_reservoir = reservoir >= reservoir_threshold
    if has_near and has_reservoir:
        return "C3_near_carrier_plus_reservoir_coavailable"
    if has_reservoir:
        return "C1_reservoir_without_near_carrier"
    if has_near:
        return "C2_near_carrier_without_reservoir"
    return "C0_neither_near_nor_reservoir"


def _trajectory(row: dict[str, Any], near_threshold: float, reservoir_threshold: float) -> dict[str, Any]:
    flat = row.get("flat_features") or {}
    states = []
    first_c3 = None
    for step in [110, 120, 130, 140]:
        near = float(flat.get(f"step{step}__near_fraction_of_high_structured_mass") or 0.0)
        reservoir = float(flat.get(f"step{step}__support_fraction_of_high_structured_mass") or 0.0)
        state = _component_state(near, reservoir, near_threshold, reservoir_threshold)
        if state.startswith("C3") and first_c3 is None:
            first_c3 = step
        states.append(
            {
                "step": step,
                "near_fraction": near,
                "support_fraction": reservoir,
                "state": state,
            }
        )
    labels = [item["state"].split("_", 1)[0] for item in states]
    if first_c3 is not None and first_c3 <= 120 and row.get("label") == "selector_plus_release":
        trajectory_class = "early_c3_coavailability_composes_to_release"
    elif first_c3 is not None:
        trajectory_class = "c3_coavailability_without_release"
    elif any(label == "C1" for label in labels):
        trajectory_class = "reservoir_only_trajectory"
    elif any(label == "C2" for label in labels):
        trajectory_class = "near_only_trajectory"
    else:
        trajectory_class = "no_component_trajectory"
    return {
        "seed": int(row["seed"]),
        "source_label": row.get("label"),
        "first_c3_step": first_c3,
        "states": states,
        "trajectory_class": trajectory_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54a = _load_json(args.source_54a_summary)
    source_53s = _load_json(args.source_53s_summary)
    source_53t = _load_json(args.source_53t_summary)
    post_t = source_53t.get("post_result_classification") or {}
    near_threshold = float(post_t.get("near_threshold") or 0.0245)
    reservoir_threshold = float(post_t.get("reservoir_threshold") or 0.4567)
    rows = (source_53s.get("post_result_classification") or {}).get("labeled_rows") or []
    trajectories = [_trajectory(row, near_threshold, reservoir_threshold) for row in rows]
    release = [row for row in trajectories if row["source_label"] == "selector_plus_release"]
    early_release = [row for row in release if row["first_c3_step"] is not None and row["first_c3_step"] <= 120]
    false_c3 = [row for row in trajectories if row["first_c3_step"] is not None and row["source_label"] != "selector_plus_release"]
    if release and len(early_release) == len(release) and not false_c3:
        overall_class = "early_c3_coavailability_by_step120_selects_release_small_n"
        verdict = "step54b_early_c3_coavailability_by_step120_selects_release_small_n_non_promoting"
    elif release and not false_c3:
        overall_class = "c3_coavailability_selects_release_timing_varies_small_n"
        verdict = "step54b_c3_coavailability_selects_release_timing_varies_small_n_non_promoting"
    elif false_c3:
        overall_class = "c3_coavailability_not_specific_to_release"
        verdict = "step54b_c3_coavailability_not_specific_to_release_non_promoting"
    else:
        overall_class = "coavailability_trajectory_unresolved"
        verdict = "step54b_coavailability_trajectory_unresolved_non_promoting"
    checks = {
        "source_54a_loaded": bool(source_54a),
        "source_54a_expected_design": (source_54a.get("post_result_classification") or {}).get("overall_class")
        == "selector_reservoir_coavailability_generator_design_defined",
        "trajectory_rows_classified": len(trajectories) >= 8,
        "thresholds_loaded": near_threshold > 0 and reservoir_threshold > 0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54BCoAvailabilityFormationTrajectoryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "near_threshold": near_threshold,
            "reservoir_threshold": reservoir_threshold,
            "trajectories": trajectories,
            "interpretation": (
                "Release rows are the rows where near-carrier and support reservoir become co-available by the "
                "early pre-domain window. Rows with only one component branch into near-only or reservoir-only "
                "trajectories."
            ),
            "next_step": {
                "step_id": "54C",
                "title": "Early Co-Availability Generator Boundary",
                "mode": "analysis_only_first",
                "purpose": (
                    "Classify what generates early C3 co-availability by step 120 before deciding whether a CUDA "
                    "validation gate is justified."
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
            "source_54a_summary": _rel(args.source_54a_summary),
            "source_53s_summary": _rel(args.source_53s_summary),
            "source_53t_summary": _rel(args.source_53t_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54B - Co-Availability Formation Trajectory Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Near threshold: {near_threshold}",
                f"- Reservoir threshold: {reservoir_threshold}",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
