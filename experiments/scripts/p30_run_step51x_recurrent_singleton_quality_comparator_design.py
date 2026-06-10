#!/usr/bin/env python3
"""P30 Step 51X: recurrent singleton support quality comparator design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51W_SUMMARY = (
    ROOT
    / "outputs/p30/step51w-a1-singleton-support-class-integration-v1"
    / "p30_step51w_a1_singleton_support_class_integration_summary.json"
)
SOURCE_51S_SUMMARY = (
    ROOT
    / "outputs/p30/step51s-sidecar-schema-v11-anchor-role-update-v1"
    / "p30_step51s_sidecar_schema_v11_anchor_role_update_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51x-recurrent-singleton-quality-comparator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51x_recurrent_singleton_quality_comparator_design_summary_v1.json"


INTRO = """\
Step 51X does not ask whether the observed A1r singleton support is already
abundance or naturalization. It asks what would make recurrent singleton
support meaningful enough to compare.

The Step 51W class is reusable because it says the regime repeatedly forms one
contextual local-null support object. That is better than another local proxy
search, but recurrence alone can still be generic. The missing object is a
quality comparator: a way to distinguish a contextual support singleton from a
generic one-object detector result.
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
        description="Define the quality comparator design for recurrent A1 singleton support.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51w-summary", type=Path, default=SOURCE_51W_SUMMARY)
    parser.add_argument("--source-51s-summary", type=Path, default=SOURCE_51S_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51x_recurrent_singleton_quality_comparator_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _quality_ladder() -> list[dict[str, Any]]:
    return [
        {
            "rung": "A1r",
            "class": "recurrent_singleton_support",
            "meaning": "A declared contextual anchor repeatedly forms one support object across a regime family.",
            "current_status": "observed_in_51w",
        },
        {
            "rung": "A1q0",
            "class": "recurrent_singleton_uncompared",
            "meaning": "The singleton recurs, but comparator anchors are unavailable or inadmissible.",
            "current_status": "current_step51_boundary",
        },
        {
            "rung": "A1q1",
            "class": "comparator_admissible_singleton_support",
            "meaning": "The primary singleton and declared comparator anchors can be extracted with the same detector and surface context.",
            "current_status": "requires_sidecar_comparator_anchors",
        },
        {
            "rung": "A1q2",
            "class": "quality_separated_singleton_support",
            "meaning": "The primary singleton is separated from comparators by object quality, not only by recurrence.",
            "current_status": "future_classification",
        },
        {
            "rung": "A1q3",
            "class": "recurrence_separated_singleton_support",
            "meaning": "The quality-separated singleton recurs across rows while comparator classes remain lower, generic, or absent.",
            "current_status": "future_classification",
        },
        {
            "rung": "A1q4",
            "class": "function_relevant_singleton_support",
            "meaning": "The singleton quality tracks a declared support function such as localization, contrast, phase, or downstream consequence.",
            "current_status": "future_classification",
        },
        {
            "rung": "A1g",
            "class": "singleton_support_generator_candidate",
            "meaning": "The regime regenerates quality-bounded singleton support without explicit probe support.",
            "current_status": "future_naturalization_candidate",
        },
        {
            "rung": "A2",
            "class": "local_support_pool_candidate",
            "meaning": "Multiple spatially distinct support objects appear in a declared row or local family.",
            "current_status": "not_observed_in_51v",
        },
    ]


def _comparator_design() -> dict[str, Any]:
    return {
        "primary_anchor": {
            "role": "declared_primary_anchor",
            "required_fields": [
                "anchor_role",
                "mask_npz",
                "mask_key",
                "center_xy",
                "surface_frame",
                "surface_key",
            ],
            "note": "The primary anchor is not required to be an authored target.",
        },
        "comparator_anchor_set": {
            "minimum_roles": 2,
            "allowed_roles": [
                "same_family_shifted_local_null_body",
                "active_null_body",
                "authored_target_body",
                "carrier_body",
                "background_region",
                "no_load_matched_region",
            ],
            "required_match": [
                "same detector",
                "same surface key",
                "same time/frame",
                "same region construction authority",
                "declared mask authority, not filename-only authority",
            ],
        },
        "quality_metrics": [
            "object_count_class",
            "integrated_C",
            "peak_C",
            "mean_C",
            "area_px",
            "compactness_or_bbox_fill",
            "centroid_distance_to_anchor",
            "primary_rank_among_anchors",
            "primary_minus_best_comparator_margin",
            "row_family_recurrence_rate",
        ],
        "quality_classes": [
            "recurrent_singleton_uncompared",
            "generic_singleton_detector_result",
            "comparator_equivalent_singleton_family",
            "comparator_dominant_singleton_family",
            "primary_separated_singleton_support",
            "recurrence_separated_singleton_support",
            "function_relevant_singleton_support",
        ],
    }


def _gate_contract() -> dict[str, Any]:
    return {
        "not_a_prediction_gate": True,
        "classification_order": [
            "extract primary and comparator objects with one locked detector",
            "classify each anchor by object-count class",
            "rank singleton quality within each row",
            "classify row-level relation: primary separated, equivalent, comparator dominant, generic, or unstable",
            "only after row classification, decide whether a higher-rung transition test is justified",
        ],
        "minimum_for_A1q1": [
            "declared primary anchor is contextual-extractor admissible",
            "at least two declared comparator anchor roles are quality-comparator admissible",
            "primary and comparators share detector/surface/time authority",
        ],
        "minimum_for_A1q2": [
            "primary remains singleton",
            "best comparator is absent, lower-quality, or different object-count class",
            "primary-minus-best-comparator margin is reported, not silently thresholded",
        ],
        "freeze_conditions": [
            "comparator anchors are missing or filename-only",
            "primary and comparator surfaces differ",
            "quality improves only by changing detector parameters",
            "classification narrows to a row-specific proxy without reusable class value",
        ],
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51Y",
        "title": "A1 Singleton Comparator Anchor Availability Audit",
        "mode": "analysis_only",
        "purpose": (
            "Audit existing 50AI/51 sidecars and manifests for declared comparator anchors before any fixed-row capture."
        ),
        "cuda_gate": (
            "Only if existing artifacts lack comparator anchors should CUDA be considered, and then only as fixed-row context capture."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51X - Recurrent Singleton Support Quality Comparator Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
        "",
        "## Design Boundary",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51w_path = args.source_51w_summary if args.source_51w_summary.is_absolute() else ROOT / args.source_51w_summary
    source_51s_path = args.source_51s_summary if args.source_51s_summary.is_absolute() else ROOT / args.source_51s_summary
    source_51w = _load_json(source_51w_path)
    source_51s = _load_json(source_51s_path)

    ladder = _quality_ladder()
    comparator_design = _comparator_design()
    gate_contract = _gate_contract()
    next_step = _next_step()

    source_51w_class = (
        source_51w.get("post_result_classification", {}).get("class")
        or source_51w.get("verdict")
    )
    contextual_count = source_51s.get("post_result_classification", {}).get("contextual_extractor_admissible_count")
    quality_count = source_51s.get("post_result_classification", {}).get("quality_comparator_admissible_count")
    if contextual_count is None:
        contextual_count = source_51s.get("sidecar_stats", {}).get("contextual_extractor_admissible_count")
    if quality_count is None:
        quality_count = source_51s.get("sidecar_stats", {}).get("quality_comparator_admissible_count")

    post = {
        "class": "recurrent_singleton_quality_comparator_design_defined",
        "observed_input_class": source_51w_class,
        "current_boundary": "A1r_recurrent_singleton_support_without_quality_comparator",
        "quality_ladder_entry": "A1q0_recurrent_singleton_uncompared",
        "next_step": next_step,
        "not_claimed": [
            "A1q quality-separated singleton support",
            "A2 support pool",
            "native abundance",
            "naturalization",
        ],
    }

    checks = {
        "source_51w_loaded": source_51w.get("verdict") == "step51w_recurrent_contextual_local_null_singleton_support_class_integrated_non_promoting",
        "a1r_is_observed_input": source_51w.get("post_result_classification", {}).get("a_rung") == "A1r_recurrent_singleton_support",
        "quality_ladder_preserves_recurrence_before_quality": ladder[0]["rung"] == "A1r" and ladder[1]["rung"] == "A1q0",
        "comparator_design_requires_declared_anchors": "declared mask authority, not filename-only authority"
        in comparator_design["comparator_anchor_set"]["required_match"],
        "current_comparator_deficit_recognized": quality_count in (0, "0", None),
        "next_step_is_availability_audit_not_cuda_search": next_step["mode"] == "analysis_only",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))

    summary = {
        "schema_name": "P30Step51XRecurrentSingletonQualityComparatorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51X",
        "phase_status": "completed_recurrent_singleton_quality_comparator_design"
        if check_pass == len(checks)
        else "incomplete_recurrent_singleton_quality_comparator_design",
        "promotion_status": "analysis_only_design",
        "verdict": "step51x_recurrent_singleton_quality_comparator_design_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51w_summary": _rel(source_51w_path),
            "source_51s_summary": _rel(source_51s_path),
        },
        "source_counts": {
            "contextual_extractor_admissible_count_51s": contextual_count,
            "quality_comparator_admissible_count_51s": quality_count,
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "quality_ladder": ladder,
        "comparator_design": comparator_design,
        "gate_contract": gate_contract,
        "post_result_classification": post,
        "interpretation": (
            "Step 51X keeps the A1r singleton result generative by adding a quality-comparison layer before new capture. "
            "The observed object is recurrent, but it remains A1q0/uncompared until declared comparator anchors can be audited."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "comparator_design_defined": True,
            "quality_comparator_evidence_present": False,
            "no_native_abundance_claim": True,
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
            "schema_name": "P30Step51XRecurrentSingletonQualityComparatorDesignConfig",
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
                "current_boundary": post["current_boundary"],
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
