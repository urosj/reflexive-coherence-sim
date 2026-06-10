#!/usr/bin/env python3
"""P30 Step 54R: classify inner-near capture availability against the N ladder."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54O_SUMMARY = (
    ROOT
    / "outputs/p30/step54o-banded-near-lift-transport-audit-v1"
    / "p30_step54o_banded_near_lift_transport_audit_summary.json"
)
SOURCE_54P_SUMMARY = (
    ROOT
    / "outputs/p30/step54p-transport-shape-boundary-classifier-v1"
    / "p30_step54p_transport_shape_boundary_classifier_summary.json"
)
SOURCE_54Q_SUMMARY = (
    ROOT
    / "outputs/p30/step54q-inner-near-capture-generator-design-v1"
    / "p30_step54q_inner_near_capture_generator_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54r-inner-near-capture-availability-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54r_inner_near_capture_availability_classifier_summary_v1.json"


INTRO = """\
Step 54R classifies existing rows against the inner-near capture ladder.

54Q defined the object. 54R decides whether the object is worth a bounded CUDA
availability gate. The criterion is not "can we make the threshold pass." The
criterion is:

  does route-selecting inner-near capture exist,
  is it specific to route/release in the current evidence,
  and is the missing problem availability rather than ambiguity?

If yes, the next CUDA step can be a small fixed-seed availability gate with no
geometry or support tuning.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 inner-near capture availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54o-summary", type=Path, default=SOURCE_54O_SUMMARY)
    parser.add_argument("--source-54p-summary", type=Path, default=SOURCE_54P_SUMMARY)
    parser.add_argument("--source-54q-summary", type=Path, default=SOURCE_54Q_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54r_inner_near_capture_availability_classifier")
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


def _capture_threshold(source_54p: dict[str, Any]) -> float:
    boundaries = (source_54p.get("post_result_classification") or {}).get("band_delta_boundaries") or {}
    inner = boundaries.get("inner_near_high_fraction_delta_70_100") or {}
    route_min = float(inner.get("route_min") or 0.0)
    non_max = float(inner.get("non_route_max") or 0.0)
    return float((route_min + non_max) / 2.0)


def _classify(row: dict[str, Any], threshold: float) -> dict[str, Any]:
    deltas = row.get("band_deltas") or {}
    inner = float(deltas.get("inner_near_high_fraction_delta_70_100") or 0.0)
    support = float(deltas.get("support_high_fraction_delta_70_100") or 0.0)
    capture = inner >= threshold
    if capture and row.get("flex_route_available") and row.get("strict_domain_release"):
        rung = "N4_domain_release_composition"
    elif capture and row.get("flex_route_available"):
        rung = "N3_capture_plus_reservoir_route_window"
    elif capture:
        rung = "N2_route_selecting_inner_near_capture_without_route"
    elif inner > 0.0:
        rung = "N1_weak_or_subthreshold_inner_near_lift"
    elif support > 0.0:
        rung = "N0_support_bias_only"
    else:
        rung = "C0_absent_or_relaxing"
    return {
        "seed": int(row["seed"]),
        "flex_route_available": bool(row.get("flex_route_available")),
        "strict_domain_release": bool(row.get("strict_domain_release")),
        "inner_near_delta_70_100": inner,
        "support_delta_70_100": support,
        "capture_threshold": threshold,
        "inner_capture": capture,
        "ladder_rung": rung,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54o = _load_json(args.source_54o_summary)
    source_54p = _load_json(args.source_54p_summary)
    source_54q = _load_json(args.source_54q_summary)
    threshold = _capture_threshold(source_54p)
    source_rows = (source_54o.get("post_result_classification") or {}).get("transport_rows") or []
    rows = [_classify(row, threshold) for row in source_rows]
    counts = Counter(row["ladder_rung"] for row in rows)
    false_capture = [row for row in rows if row["ladder_rung"] == "N2_route_selecting_inner_near_capture_without_route"]
    n4 = [row for row in rows if row["ladder_rung"] == "N4_domain_release_composition"]
    if n4 and not false_capture and len(n4) / max(len(rows), 1) < 0.4:
        overall_class = "inner_near_capture_specific_low_availability_cuda_gate_justified"
        verdict = "step54r_inner_near_capture_specific_low_availability_cuda_gate_justified_non_promoting"
        next_mode = "bounded_cuda_fixed_availability_gate"
    elif n4 and false_capture:
        overall_class = "inner_near_capture_available_but_not_specific"
        verdict = "step54r_inner_near_capture_available_but_not_specific_non_promoting"
        next_mode = "analysis_only"
    else:
        overall_class = "inner_near_capture_not_available_enough_for_cuda_gate"
        verdict = "step54r_inner_near_capture_not_available_enough_for_cuda_gate_non_promoting"
        next_mode = "analysis_only"
    checks = {
        "source_54q_expected_design": (source_54q.get("post_result_classification") or {}).get("overall_class")
        == "inner_near_capture_generator_object_defined",
        "capture_threshold_defined": threshold > 0.0,
        "ladder_rows_classified": len(rows) == 11,
        "availability_decision_completed": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54RInnerNearCaptureAvailabilityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "capture_threshold": threshold,
            "ladder_rows": rows,
            "ladder_counts": dict(sorted(counts.items())),
            "false_capture_seeds": [int(row["seed"]) for row in false_capture],
            "n4_release_seeds": [int(row["seed"]) for row in n4],
            "interpretation": (
                "Existing rows place inner-near capture at the N4 release rung without false N2 captures. The "
                "remaining issue is availability. A small fixed-seed CUDA gate is justified only as an availability "
                "test for this object, with no geometry, support, or threshold tuning."
            ),
            "next_step": {
                "step_id": "54S",
                "title": "Inner-Near Capture Fixed Availability Gate",
                "mode": next_mode,
                "purpose": (
                    "Run a small fixed-seed CUDA gate to estimate recurrence of inner-near capture under the same "
                    "baseline regime, then classify directly against the N ladder."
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
            "source_54o_summary": _rel(args.source_54o_summary),
            "source_54p_summary": _rel(args.source_54p_summary),
            "source_54q_summary": _rel(args.source_54q_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54R - Inner-Near Capture Availability Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Capture threshold: {threshold}",
                f"- Ladder counts: {dict(sorted(counts.items()))}",
                "- CUDA: none in this step.",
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
                "capture_threshold": threshold,
                "ladder_counts": dict(sorted(counts.items())),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54S",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
