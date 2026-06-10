#!/usr/bin/env python3
"""P30 Step 51G: support object extractor requirements."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51F_SUMMARY = (
    ROOT
    / "outputs/p30/step51f-existing-artifact-support-pool-surface-inventory-v1"
    / "p30_step51f_existing_artifact_support_pool_surface_inventory_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51g-support-object-extractor-requirements-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51g_support_object_extractor_requirements_summary_v1.json"


INTRO = """\
Step 51G defines the extractor requirements for an A2 support-pool audit.

This is still analysis-only. The goal is not to implement another detector
sweep. The goal is to define the minimum object-level contract needed before
existing dumps or new CUDA runs can be classified as support-pool evidence.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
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
        description="Define the P30 Step 51 support object extractor requirements.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51f-summary", type=Path, default=SOURCE_51F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51g_support_object_extractor_requirements")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _detector_contract() -> dict[str, Any]:
    return {
        "contract_class": "locked_object_level_support_pool_extractor_contract",
        "principles": [
            "detector parameters are declared before classifying rows",
            "the same detector is applied to source, active-null, local-null, and no-probe controls",
            "objects are connected components or declared local neighborhoods, not chosen winners",
            "thresholds may be regime-scoped but may not be row-tuned to pass A2",
            "active-null and local-null objects are classified as support objects first, then judged on quality axes",
        ],
        "required_inputs": [
            "declared_regime_id",
            "row_id",
            "role",
            "seed",
            "load_id",
            "surface_time_or_prepare_step",
            "C_surface_or_checkpoint_field",
            "target_mask_or_target_center_if_available",
            "active_null_masks_or_centers_if_available",
            "local_null_masks_or_centers_if_available",
        ],
        "required_outputs": [
            "object_table",
            "pool_summary_table",
            "detector_parameters",
            "quality_axis_table",
            "a_rung_classification",
        ],
    }


def _object_table_schema() -> list[dict[str, str]]:
    return [
        {"field": "object_id", "meaning": "stable id within row"},
        {"field": "object_family", "meaning": "peak, body, peak_body_union, active_null_body, local_null_body, carrier_body, polarity_pair, or background_split"},
        {"field": "support_function_labels", "meaning": "localization, contrast, phase_timing, polarity, abundance"},
        {"field": "area_px", "meaning": "component size"},
        {"field": "centroid_xy", "meaning": "component centroid"},
        {"field": "peak_C", "meaning": "maximum C inside object"},
        {"field": "mean_C", "meaning": "mean C inside object"},
        {"field": "integrated_C", "meaning": "sum C inside object"},
        {"field": "local_contrast", "meaning": "object contrast against declared local background"},
        {"field": "polarity_proxy", "meaning": "declared polarity or two-lobe score when relevant"},
        {"field": "distance_to_authored_target", "meaning": "distance to target reference, if present"},
        {"field": "distance_to_active_null", "meaning": "distance to active-null reference, if present"},
        {"field": "source_relation", "meaning": "source, active-null, local-null, background, or unresolved"},
    ]


def _quality_axes() -> list[dict[str, str]]:
    return [
        {
            "axis": "spatial_distinctness",
            "question": "Are counted objects non-overlapping and separated enough to be independent support objects?",
        },
        {
            "axis": "source_specificity",
            "question": "Does the pool remain distinguishable from active-null and local-null support objects?",
        },
        {
            "axis": "endpoint_interpretability",
            "question": "Does the object class preserve meaningful endpoint semantics rather than becoming a generic scar?",
        },
        {
            "axis": "cross_row_availability",
            "question": "Does the object family recur across seeds, sources, load families, or matched initial surfaces?",
        },
        {
            "axis": "withdrawal_resilience",
            "question": "Does availability survive when explicit support is weakened or removed?",
        },
    ]


def _non_goals() -> list[str]:
    return [
        "do not optimize detector thresholds to produce two objects",
        "do not require source specificity before classifying availability",
        "do not promote row count as object count",
        "do not treat probe-only object formation as native abundance",
        "do not infer identity, basin objecthood, agency, learning, collapse, or reproduction",
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51H",
        "title": "Support Object Extractor Dry Run Feasibility",
        "mode": "analysis_only_or_existing_dump_only",
        "purpose": (
            "Check whether existing Step 49Z/50 artifacts contain enough field dumps to run the locked extractor without new CUDA."
        ),
        "cuda_gate": (
            "If dumps are absent or insufficient, define the smallest dump-only CUDA run; do not run it until the feasibility check says why."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 51G - Support Object Extractor Requirements",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Contract",
        "",
    ]
    for principle in summary["detector_contract"]["principles"]:
        lines.append(f"- {principle}")
    lines.extend(["", "## Required Object Fields", ""])
    for field in summary["object_table_schema"]:
        lines.append(f"- `{field['field']}`: {field['meaning']}")
    lines.extend(
        [
            "",
            "## Next",
            "",
            f"{summary['post_result_classification']['next_step']['step_id']} - {summary['post_result_classification']['next_step']['title']}",
            "",
            summary["interpretation"],
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51f_summary if args.source_51f_summary.is_absolute() else ROOT / args.source_51f_summary
    source = _load_json(source_path)
    contract = _detector_contract()
    object_schema = _object_table_schema()
    quality_axes = _quality_axes()
    non_goals = _non_goals()
    next_step = _next_step()
    post = {
        "class": "support_object_extractor_requirements_defined",
        "first_possible_support_pool_rung": "A2_local_support_pool_candidate",
        "missing_implementation": "locked_existing_dump_extractor_or_dump_only_cuda_capture",
        "next_step": next_step,
    }
    checks = {
        "source_51f_loaded": source.get("verdict") == "step51f_existing_artifacts_do_not_reach_a2_support_pool_surface_non_promoting",
        "contract_locks_detector_before_classification": any("declared before" in item for item in contract["principles"]),
        "object_schema_has_spatial_and_function_fields": {"object_family", "support_function_labels", "centroid_xy"}.issubset({item["field"] for item in object_schema}),
        "quality_axes_include_specificity_and_withdrawal": {"source_specificity", "withdrawal_resilience"}.issubset({item["axis"] for item in quality_axes}),
        "next_step_keeps_cuda_gated": "do not run" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51GSupportObjectExtractorRequirementsSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51G",
        "phase_status": "completed_support_object_extractor_requirements"
        if check_pass == len(checks)
        else "incomplete_support_object_extractor_requirements",
        "promotion_status": "analysis_only_extractor_contract",
        "verdict": "step51g_support_object_extractor_requirements_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51f_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "detector_contract": contract,
        "object_table_schema": object_schema,
        "quality_axes": quality_axes,
        "non_goals": non_goals,
        "post_result_classification": post,
        "interpretation": (
            "Step 51G closes the current analysis loop by naming the missing instrument. Step 51 can only move toward CUDA after "
            "existing dumps are checked against this contract or a minimal dump-only capture is justified."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "no_a2_support_pool_evidence": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51GSupportObjectExtractorRequirementsConfig",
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
                "class": post["class"],
                "next_step": next_step["step_id"],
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
