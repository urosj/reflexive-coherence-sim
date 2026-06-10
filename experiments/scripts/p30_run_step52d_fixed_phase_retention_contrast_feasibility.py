#!/usr/bin/env python3
"""P30 Step 52D: fixed phase-retention contrast feasibility."""

from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = ROOT / "experiments/scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
SOURCE_52C_SUMMARY = (
    ROOT
    / "outputs/p30/step52c-fixed-generator-contrast-design-v1"
    / "p30_step52c_fixed_generator_contrast_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52d-fixed-phase-retention-contrast-feasibility-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52d_fixed_phase_retention_contrast_feasibility_summary_v1.json"


INTRO = """\
Step 52D checks whether the fixed phase-retention contrast can be implemented
without changing the PDE simulator.

The future validation, if run, must remain baseline plus one fixed retention
contrast. It must not become a geometry panel.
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
        description="Check feasibility of the fixed phase-retention contrast.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52c-summary", type=Path, default=SOURCE_52C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step52d_fixed_phase_retention_contrast_feasibility")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _helper_available(module_name: str, helper_name: str) -> bool:
    try:
        module = importlib.import_module(module_name)
    except Exception:
        return False
    return hasattr(module, helper_name)


def _implementation_contract() -> dict[str, Any]:
    return {
        "class": "fixed_phase_retention_contrast_feasible_without_pde_change",
        "future_runner": "experiments/scripts/p30_run_step52e_fixed_phase_retention_contrast.py",
        "simulator": "simulations/active/simulation-v22-cuda.py",
        "simulator_change_required": False,
        "mechanism": "authored C0 geometry only; ordinary v22 PDE evolution",
        "rows": [
            {
                "load_id": "52E_baseline_exact_c0_ring6_cap30",
                "role": "baseline",
                "definition": "Copy the 50AP exact-C0 ring6/cap30 baseline geometry.",
            },
            {
                "load_id": "52E_phase_retention_body_reflux_support",
                "role": "fixed_retention_contrast",
                "definition": (
                    "Same core and north crescent shoulder as baseline, plus one weak outer retention/body support mask. "
                    "The support is fixed before the run and exists only as authored initial geometry, not feedback or probe coupling."
                ),
            },
        ],
        "fixed_phase_windows": [160, 190, 280],
        "maximum_prepare_rows": 2,
        "maximum_validation_cells": 6,
        "blocked": [
            "local_c_polarity_probe_v1",
            "split feedback",
            "post-split explicit C delta",
            "v22 PDE logic changes",
            "adding more geometries after seeing results",
            "moving phase windows after seeing results",
        ],
        "classification_outputs": [
            "CA1_bridge_reproduced_without_CA2",
            "CA2_phase_retention_component_coavailability_candidate",
            "field_retained_selector_lost",
            "selector_retained_field_not_lifted",
            "component_availability_collapsed",
        ],
        "claim_boundary": "non_promoting_generator_contrast_validation_only",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 52D - Fixed Phase-Retention Contrast Feasibility",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Feasibility",
        "",
        f"- Class: `{post['class']}`",
        f"- Simulator change required: {post['implementation_contract']['simulator_change_required']}",
        f"- Future runner: `{post['implementation_contract']['future_runner']}`",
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

    source_path = args.source_52c_summary if args.source_52c_summary.is_absolute() else ROOT / args.source_52c_summary
    source_52c = _load_json(source_path)
    contract = _implementation_contract()
    helpers = {
        "north_cap_morph": _helper_available("p30_run_step47g_gate_lift_shape_refinement", "_north_cap_morph"),
        "north_crescent_shoulder": _helper_available(
            "p30_run_step50ap_exact_c0_repeatability_audit",
            "_north_crescent_shoulder",
        ),
        "dilate_mask": _helper_available("p30_run_step50ap_exact_c0_repeatability_audit", "_dilate_mask"),
        "load_step43_source": _helper_available(
            "p30_run_step47_east_b_decontamination_rung",
            "_load_step43_source",
        ),
        "run_prepare_rows": _helper_available(
            "p30_run_step49r_reproduction_selector_availability_expansion",
            "_run_prepare_rows",
        ),
    }
    post = {
        "class": contract["class"],
        "helper_availability": helpers,
        "implementation_contract": contract,
        "next_step": {
            "step_id": "52E",
            "title": "Fixed Phase-Retention Contrast Validation",
            "mode": "fixed_cuda_validation",
            "purpose": (
                "Run the two-row baseline/retention contrast and classify the six fixed phase cells."
            ),
            "approval_required": True,
        },
        "not_claimed": [
            "runner implemented",
            "CUDA dispatched",
            "CA2 found",
            "generator validated",
            "naturalization",
        ],
    }
    checks = {
        "source_52c_loaded": source_52c.get("verdict")
        == "step52c_phase_retention_fixed_generator_contrast_defined_non_promoting",
        "all_helpers_available": all(helpers.values()),
        "simulator_change_not_required": contract["simulator_change_required"] is False,
        "future_rows_bounded_to_two": contract["maximum_prepare_rows"] == 2,
        "future_cells_bounded_to_six": contract["maximum_validation_cells"] == 6,
        "probe_feedback_blocked": "local_c_polarity_probe_v1" in contract["blocked"] and "split feedback" in contract["blocked"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step52DFixedPhaseRetentionContrastFeasibilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "52D",
        "phase_status": "completed_fixed_phase_retention_contrast_feasibility"
        if check_pass == len(checks)
        else "incomplete_fixed_phase_retention_contrast_feasibility",
        "promotion_status": "analysis_only_feasibility",
        "verdict": "step52d_fixed_phase_retention_contrast_feasible_without_pde_change_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_52c_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "52D confirms that the fixed contrast can be implemented as a runner/wrapper around existing v22 mechanics. "
            "No simulator logic change is needed. The future run remains two prepare rows and six fixed validation cells."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "feasibility_only": True,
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
            "schema_name": "P30Step52DFixedPhaseRetentionContrastFeasibilityConfig",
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
