#!/usr/bin/env python3
"""P30 Step 50BA: selector-floor loss and phase-window classifier."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _repo_path, _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_50AZ_SUMMARY = (
    ROOT
    / "outputs/p30/step50az-cross-stratum-selector-floor-design-v1"
    / "p30_step50az_cross_stratum_selector_floor_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step50ba-selector-floor-loss-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ba_selector_floor_loss_classifier_summary_v1.json"


INTRO = """\
Step 50BA classifies the Step 50AZ selector-floor result before any further
CUDA.

50AZ did not repair the hardware boundary, but it sharpened the mechanism. The
selector floor did not simply vanish on the RTX 3060 stratum. It appeared at a
different shoulder-dose phase: weak selector-floor rows appeared for
core04820/s00470 on RTX 3060, while selector-floor or strict-selector rows
appeared on RTX 5060 Ti for the lower/higher sampled shoulder phases. This
means the next design should not treat one GPU as merely weaker. The runtime
strata appear to occupy shifted selector windows.

50BA names that class. The next CUDA design should try to create a shoulder
surface whose selector window is broad or composite enough to cover both
strata, while still avoiding focus caps, split feedback, and coupling.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AZ selector-floor loss.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50az-summary", type=Path, default=SOURCE_50AZ_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50ba_selector_floor_loss_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _model_selector_class(row: dict[str, Any]) -> str:
    if int(row.get("strict_selector_rows") or 0) > 0:
        return "strict_selector_floor"
    if int(row.get("selector_pool_rows") or 0) > 0:
        return "weak_selector_floor"
    return "selector_floor_absent"


def _classify_loads(post_50az: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for load_id, load in sorted((post_50az.get("by_load") or {}).items()):
        model_classes: dict[str, str] = {}
        model_scores: dict[str, dict[str, Any]] = {}
        for model, model_row in sorted((load.get("by_model") or {}).items()):
            model_classes[str(model)] = _model_selector_class(dict(model_row))
            model_scores[str(model)] = {
                "best_selector_score": model_row.get("best_selector_score"),
                "best_selector_fraction": model_row.get("best_selector_fraction"),
                "selector_pool_rows": model_row.get("selector_pool_rows"),
                "strict_selector_rows": model_row.get("strict_selector_rows"),
                "high_focus_rows": model_row.get("high_focus_rows"),
                "branch_counts": model_row.get("branch_counts"),
            }
        classes = set(model_classes.values())
        if classes <= {"selector_floor_absent"}:
            boundary_class = "selector_absent_all_strata"
        elif "selector_floor_absent" not in classes:
            boundary_class = "selector_present_all_strata"
        else:
            boundary_class = "selector_window_runtime_shifted"
        rows.append(
            {
                "load_id": load_id,
                "source_load_class": load.get("load_class"),
                "boundary_class": boundary_class,
                "model_selector_classes": model_classes,
                "model_scores": model_scores,
            }
        )
    return rows


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50BA - Selector-Floor Loss Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Boundary counts: `{post['boundary_counts']}`",
        f"- Next step: `{post['next_step']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source = _load_json(args.source_50az_summary)
    post_50az = source.get("post_result_classification") or {}
    load_rows = _classify_loads(post_50az)
    counts = Counter(str(row.get("boundary_class")) for row in load_rows)
    shifted = [row for row in load_rows if row.get("boundary_class") == "selector_window_runtime_shifted"]
    present_all = [row for row in load_rows if row.get("boundary_class") == "selector_present_all_strata"]
    if present_all:
        overall = "selector_floor_present_all_strata_requires_strength_classification"
        verdict = "step50ba_selector_floor_present_all_strata_requires_strength_classification_non_promoting"
        next_step = "step50bb_selector_strength_margin_classifier_defined_not_run"
        interpretation = (
            "50BA found selector-floor presence on all strata for at least one load, but strength and specificity still need classification."
        )
    elif shifted:
        overall = "runtime_stratum_phase_shifted_selector_floor_windows"
        verdict = "step50ba_runtime_stratum_phase_shifted_selector_windows_non_promoting"
        next_step = "step50bb_dual_shoulder_selector_window_bridge_defined_not_run"
        interpretation = (
            "50BA classifies 50AZ as phase-shifted selector windows. The 3060 stratum is not simply weaker; it expressed a weak "
            "selector floor at a shoulder phase where the 5060 Ti did not. The next design should create a broader or composite "
            "shoulder window rather than increasing focus or continuing scalar core-dose repair."
        )
    else:
        overall = "selector_floor_absent_or_unresolved_across_strata"
        verdict = "step50ba_selector_floor_absent_or_unresolved_non_promoting"
        next_step = "step50bb_selector_floor_family_pivot_defined_not_run"
        interpretation = (
            "50BA did not find a shifted selector window. The lower-core/lower-shoulder family should be pivoted before more CUDA."
        )
    post = {
        "verdict": verdict,
        "overall_class": overall,
        "source_50az_verdict": source.get("verdict"),
        "source_50az_class": post_50az.get("overall_class"),
        "load_rows": load_rows,
        "boundary_counts": dict(sorted(counts.items())),
        "shifted_selector_window_loads": [row["load_id"] for row in shifted],
        "present_all_strata_loads": [row["load_id"] for row in present_all],
        "next_step": next_step,
    }
    checks = {
        "source_50az_loaded": source.get("verdict") == "step50az_selector_floor_still_runtime_stratified_non_promoting",
        "source_50az_completed": source.get("phase_status") == "completed_cross_stratum_selector_floor_design",
        "load_rows_classified": len(load_rows) > 0,
        "next_step_defined": bool(next_step),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50BASelectorFloorLossClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50BA",
        "phase_status": "completed_selector_floor_loss_classifier"
        if check_pass == len(checks)
        else "incomplete_selector_floor_loss_classifier",
        "promotion_status": "non_promoting_cpu_classifier",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {"source_50az_summary": _rel(args.source_50az_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": (
            "Run 50BB only as a capped no-probe selector-window bridge: broaden or compose the shoulder phase window, with focus, "
            "coupling, split feedback, and local C/polarity probes still deferred."
        ),
        "claim_boundary": {
            "cpu_classifier_only": True,
            "coupling_validation_deferred": True,
            "focus_margin_deferred": True,
            "native_rc_evidence": False,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo_path(args.summary_config),
        {
            "schema_name": "P30Step50BASelectorFloorLossClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": verdict,
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": verdict,
                "overall_class": overall,
                "boundary_counts": post["boundary_counts"],
                "shifted_selector_window_loads": post["shifted_selector_window_loads"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
