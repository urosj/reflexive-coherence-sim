#!/usr/bin/env python3
"""P30 Step 51K: contextual carrier support object extractor design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51J_SUMMARY = (
    ROOT
    / "outputs/p30/step51j-a2-dry-run-quality-classifier-v1"
    / "p30_step51j_a2_dry_run_quality_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51k-contextual-carrier-support-object-extractor-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51k_contextual_carrier_support_object_extractor_design_summary_v1.json"


INTRO = """\
Step 51K designs the contextual carrier support-object extractor.

Step 51I/51J showed that object extraction is operational, but generic top-C
islands are too broad. 51K therefore defines a detector family tied to the P30
object ladder: peak, body, peak/body union, authored target, local-null body,
active-null body, carrier body, and background relation.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        pass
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
        description="Define a contextual carrier support-object extractor design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51j-summary", type=Path, default=SOURCE_51J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51k_contextual_carrier_support_object_extractor_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _contextual_detector() -> dict[str, Any]:
    return {
        "detector_family": "contextual_carrier_peak_body_v1",
        "purpose": "count support objects that are interpretable in P30 carrier-ecology terms, not generic high-C fragments",
        "stages": [
            {
                "stage": "anchor_context_loading",
                "requires": [
                    "authored target mask or center",
                    "active-null mask or center when available",
                    "local-null mask or center when available",
                    "role/source label kept out of segmentation but used for classification",
                ],
                "output": "declared anchor contexts",
            },
            {
                "stage": "peak_seed_detection",
                "requires": [
                    "C field",
                    "local background estimate",
                    "locked seed threshold declared before row classification",
                ],
                "output": "candidate carrier peaks",
            },
            {
                "stage": "body_expansion",
                "requires": [
                    "peak seed",
                    "local contrast shell",
                    "locked body threshold or contour rule",
                ],
                "output": "carrier body component linked to peak seed",
            },
            {
                "stage": "object_family_assignment",
                "requires": [
                    "distance to authored target context",
                    "distance to active-null context",
                    "distance to local-null context",
                    "overlap with detected body/peak masks",
                ],
                "output": "peak, body, peak_body_union, active_null_body, local_null_body, carrier_body, or unanchored_fragment",
            },
            {
                "stage": "support_function_annotation",
                "requires": [
                    "localization score",
                    "contrast score",
                    "polarity proxy if available",
                    "phase/time label if available",
                ],
                "output": "support function labels and A-rung input fields",
            },
        ],
    }


def _demotion_rules() -> list[dict[str, str]]:
    return [
        {
            "rule": "generic_top_c_demoted",
            "meaning": "A top-C component with no anchor/body/context relation is an unanchored_fragment, not support-pool evidence.",
        },
        {
            "rule": "control_first_classification",
            "meaning": "Active-null and local-null components are classified as support objects first; they become controls only on quality axes.",
        },
        {
            "rule": "pool_count_not_quality",
            "meaning": "A2 count starts availability classification but does not imply source specificity or native abundance.",
        },
        {
            "rule": "threshold_lock",
            "meaning": "Detector thresholds are locked before row classification and cannot be swept inside the same step.",
        },
    ]


def _required_metadata() -> list[dict[str, str]]:
    return [
        {"field": "target_anchor", "reason": "distinguish authored-target relation from carrier-body availability"},
        {"field": "active_null_anchor", "reason": "classify active nulls as support objects and comparators"},
        {"field": "local_null_anchor", "reason": "detect local support regimes without collapsing them into target failure"},
        {"field": "surface_time", "reason": "avoid mixing prepare, execute, and endpoint semantics"},
        {"field": "regime_id", "reason": "support pools are regime-scoped, not universal"},
        {"field": "load_family", "reason": "distinguish geometry/load family effects from generic field fragments"},
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51L",
        "title": "Context Metadata Availability Audit",
        "mode": "analysis_only_existing_artifacts",
        "purpose": (
            "Check whether existing Step 49Z/50 artifacts expose the anchor metadata needed for the contextual extractor."
        ),
        "cuda_gate": (
            "No CUDA until existing artifacts either support a contextual dry run or prove that a minimal metadata/dump capture is needed."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 51K - Contextual Carrier Support Object Extractor Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Detector Stages",
        "",
    ]
    for stage in summary["contextual_detector"]["stages"]:
        lines.append(f"- `{stage['stage']}` -> {stage['output']}")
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

    source_path = args.source_51j_summary if args.source_51j_summary.is_absolute() else ROOT / args.source_51j_summary
    source = _load_json(source_path)
    detector = _contextual_detector()
    demotion_rules = _demotion_rules()
    required_metadata = _required_metadata()
    next_step = _next_step()
    post = {
        "class": "contextual_carrier_support_object_extractor_design_defined",
        "replaces": "generic_top_c_a2_detector",
        "first_possible_a_rung": "A2_local_support_pool_candidate",
        "cuda_allowed_next": False,
        "next_step": next_step,
    }
    checks = {
        "source_51j_loaded": source.get("verdict") == "step51j_top_c_a2_detector_operational_but_semantically_generic_non_promoting",
        "detector_has_anchor_and_body_stages": {"anchor_context_loading", "body_expansion"}.issubset({stage["stage"] for stage in detector["stages"]}),
        "generic_top_c_demoted": any(rule["rule"] == "generic_top_c_demoted" for rule in demotion_rules),
        "required_metadata_includes_null_anchors": {"active_null_anchor", "local_null_anchor"}.issubset({row["field"] for row in required_metadata}),
        "next_step_no_cuda": "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51KContextualCarrierSupportObjectExtractorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51K",
        "phase_status": "completed_contextual_carrier_support_object_extractor_design"
        if check_pass == len(checks)
        else "incomplete_contextual_carrier_support_object_extractor_design",
        "promotion_status": "analysis_only_detector_design",
        "verdict": "step51k_contextual_carrier_support_object_extractor_design_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51j_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "contextual_detector": detector,
        "demotion_rules": demotion_rules,
        "required_metadata": required_metadata,
        "post_result_classification": post,
        "interpretation": (
            "Step 51K converts the dry-run result into a reusable detector design. The next issue is metadata: existing dumps must expose "
            "target/null anchors and regime/load context before contextual support-pool extraction can be run."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "detector_design_only": True,
            "no_a2_support_pool_evidence": True,
            "no_native_abundance_claim": True,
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
            "schema_name": "P30Step51KContextualCarrierSupportObjectExtractorDesignConfig",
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
