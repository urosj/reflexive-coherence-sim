#!/usr/bin/env python3
"""P30 Step 52C: fixed generator contrast design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52B_SUMMARY = (
    ROOT
    / "outputs/p30/step52b-existing-component-retention-acceleration-audit-v1"
    / "p30_step52b_existing_component_retention_acceleration_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52c-fixed-generator-contrast-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52c_fixed_generator_contrast_design_summary_v1.json"


INTRO = """\
Step 52C defines one fixed generator contrast from the CA1 bridge found in 52B.

The design does not ask how to improve a metric. It asks which endogenous
function is missing between CA1 and CA2:

  field/near support reaches the threshold-selector bridge;
  selector competence appears later;
  field support has decayed by then.

The contrast is therefore phase retention, not a broad parameter panel.
"""


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(p.resolve().relative_to(ROOT))
    except (OSError, ValueError):
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define fixed generator contrast from the Step52B CA1 bridge.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52b-summary", type=Path, default=SOURCE_52B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step52c_fixed_generator_contrast_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _contrast_design(source_52b: dict[str, Any]) -> dict[str, Any]:
    post_52b = source_52b.get("post_result_classification") or {}
    best = post_52b.get("best_two_component") or {}
    return {
        "class": "phase_retention_fixed_generator_contrast_defined",
        "source_bridge": {
            "load_id": best.get("load_id"),
            "prepare_step": best.get("prepare_step"),
            "source_family": best.get("source_family"),
            "field_focus_fraction": best.get("field_focus_fraction"),
            "selector_fraction": best.get("selector_fraction"),
            "component_class": best.get("component_availability_class"),
        },
        "missing_function": (
            "retain field/near support from the CA1 bridge into the later selector-competent phase without explicit probe support"
        ),
        "preferred_generator": {
            "generator_id": "phase_retention_body_reflux_support",
            "description": (
                "A fixed topology contrast that adds a weak carrier/body retention support around the exact-C0 ring6/cap30 anchor, intended to preserve the field/near component into the selector-rich window."
            ),
            "allowed_mechanism": "authored initial geometry / ordinary PDE evolution only",
            "blocked_mechanisms": [
                "local_c_polarity_probe_v1",
                "split feedback",
                "post-split explicit C delta",
                "moving phase windows after seeing results",
                "adding geometry variants inside the validation step",
            ],
        },
        "baseline_anchor": {
            "family": "50AP / 50AI exact-C0-compatible ring6/cap30 anchor",
            "bridge_step": 190,
            "selector_step": 280,
            "observed_boundary": "CA1 at bridge, selector-rich later, no CA2",
        },
        "future_minimal_validation_if_accepted": {
            "row_shape": "baseline + one fixed retention contrast",
            "phase_windows": [160, 190, 280],
            "maximum_prepare_rows": 2,
            "maximum_validation_cells": 6,
            "success_class": "CA2_phase_retention_component_coavailability_candidate",
            "failure_classes": [
                "field_retained_selector_lost",
                "selector_retained_field_not_lifted",
                "CA1_bridge_reproduced_without_CA2",
                "component_availability_collapsed",
            ],
        },
        "next_step": {
            "step_id": "52D",
            "title": "Fixed Phase-Retention Contrast Feasibility",
            "mode": "analysis_only_feasibility",
            "purpose": (
                "Check whether the fixed retention contrast can be implemented with existing v22 runner/geometry helpers without changing PDE logic."
            ),
        },
        "not_claimed": [
            "generator implemented",
            "CUDA validation dispatched",
            "CA2 found",
            "naturalization",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 52C - Fixed Generator Contrast Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Contrast",
        "",
        f"`{post['preferred_generator']['generator_id']}`",
        "",
        post["missing_function"],
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_52b_summary if args.source_52b_summary.is_absolute() else ROOT / args.source_52b_summary
    source_52b = _load_json(source_path)
    post = _contrast_design(source_52b)
    checks = {
        "source_52b_loaded": source_52b.get("verdict") == "step52b_two_component_coavailability_precursor_present_non_promoting",
        "ca1_bridge_available": bool(post["source_bridge"].get("load_id")) and post["source_bridge"].get("component_class")
        == "CA1_two_component_coavailability_precursor",
        "preferred_generator_is_phase_retention": post["preferred_generator"]["generator_id"]
        == "phase_retention_body_reflux_support",
        "future_validation_bounded": post["future_minimal_validation_if_accepted"]["maximum_prepare_rows"] == 2,
        "probe_and_feedback_blocked": "local_c_polarity_probe_v1" in post["preferred_generator"]["blocked_mechanisms"]
        and "split feedback" in post["preferred_generator"]["blocked_mechanisms"],
        "next_step_is_feasibility_before_cuda": post["next_step"]["mode"] == "analysis_only_feasibility",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step52CFixedGeneratorContrastDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "52C",
        "phase_status": "completed_fixed_generator_contrast_design"
        if check_pass == len(checks)
        else "incomplete_fixed_generator_contrast_design",
        "promotion_status": "analysis_only_design",
        "verdict": "step52c_phase_retention_fixed_generator_contrast_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_52b_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "52C selects one generator contrast: phase retention around the CA1 bridge. The future test, if feasible, is not a panel. It is baseline versus one fixed retention contrast at the same three phase windows."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "design_only": True,
            "no_generator_validation_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step52CFixedGeneratorContrastDesignConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "class": post["class"],
                "next_step": post["next_step"]["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
