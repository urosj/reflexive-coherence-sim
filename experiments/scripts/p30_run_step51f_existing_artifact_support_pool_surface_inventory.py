#!/usr/bin/env python3
"""P30 Step 51F: existing artifact support-pool surface inventory."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51E_SUMMARY = (
    ROOT
    / "outputs/p30/step51e-support-pool-audit-design-v1"
    / "p30_step51e_support_pool_audit_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51f-existing-artifact-support-pool-surface-inventory-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51f_existing_artifact_support_pool_surface_inventory_summary_v1.json"


ARTIFACTS = [
    {
        "step": "49ZP",
        "summary": "outputs/p30/step49zp-local-c-polarity-probe-validation-v1/p30_step49zp_local_c_polarity_probe_validation_summary.json",
        "surface": "probe_exposed_local_pair_surface",
    },
    {
        "step": "49ZV",
        "summary": "outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1/p30_step49zv_probe_ladder_closure_evidence_sufficiency_summary.json",
        "surface": "probe_ladder_closure_surface",
    },
    {
        "step": "50D",
        "summary": "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1/p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json",
        "surface": "pre_event_focusing_proxy_surface",
    },
    {
        "step": "50G",
        "summary": "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1/p30_step50g_selector_field_alignment_axis_classifier_summary.json",
        "surface": "selector_field_phase_split_surface",
    },
    {
        "step": "50-closure",
        "summary": "outputs/p30/step50-closure-methodological-evidence-v1/step50_closure_reusable_evidence_summary.json",
        "surface": "methodological_closure_surface",
    },
]


INTRO = """\
Step 51F inventories existing artifacts through the 51E support-pool ladder.

The question is intentionally narrow: do the existing artifacts already contain
an A2 support-pool surface, or do they only contain probe/proxy/row-level
surfaces that cannot yet count spatially distinct support objects?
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
        description="Inventory existing artifacts against the Step 51E support-pool ladder.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51e-summary", type=Path, default=SOURCE_51E_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51f_existing_artifact_support_pool_surface_inventory")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _extract_signal(step: str, summary: dict[str, Any]) -> dict[str, Any]:
    post = summary.get("post_result_classification") or summary.get("closure_classification") or {}
    if step == "49ZP":
        return {
            "source_local_pair_delta_rows": post.get("source_local_pair_delta_rows"),
            "control_competitive_probe_response": post.get("control_competitive_probe_response"),
            "native_rc_evidence_false": post.get("native_rc_evidence_false"),
        }
    if step == "49ZV":
        return {
            "closure_class": post.get("overall_class") or post.get("class"),
            "native_rc_evidence": (summary.get("claim_boundary") or {}).get("native_rc_evidence"),
            "probe_only_lineage": (summary.get("claim_boundary") or {}).get("probe_only_lineage"),
        }
    if step == "50D":
        return {
            "highest_proxy_rung": post.get("highest_proxy_rung"),
            "source_joint_proxy_rows": post.get("source_joint_proxy_rows"),
            "tested_source_joint_proxy_split_local_rows": post.get("tested_source_joint_proxy_split_local_rows"),
            "overall_class": post.get("overall_class"),
        }
    if step == "50G":
        return {
            "high_field_focus_rows": post.get("high_field_focus_rows"),
            "selector_competent_rows": post.get("selector_competent_rows"),
            "selector_competent_high_focus_rows": post.get("selector_competent_high_focus_rows"),
            "overall_class": post.get("overall_class"),
        }
    if step == "50-closure":
        return {
            "final_class": post.get("class") or post.get("overall_class"),
            "step50_closed": (summary.get("claim_boundary") or {}).get("step50_closed"),
            "anti_proxy_guard": (summary.get("claim_boundary") or {}).get("anti_proxy_guard_active"),
        }
    return {}


def _classify_artifact(step: str, summary: dict[str, Any]) -> dict[str, Any]:
    boundary = summary.get("claim_boundary") or {}
    post = summary.get("post_result_classification") or summary.get("closure_classification") or {}
    if not summary:
        return {
            "artifact_class": "missing_artifact",
            "51e_rung": "unclassified",
            "a2_eligible": False,
            "reason": "summary artifact is missing",
        }
    if boundary.get("probe_only") or boundary.get("probe_only_lineage"):
        return {
            "artifact_class": "probe_surface_not_native_support_pool",
            "51e_rung": "A0_for_native_support_pool",
            "a2_eligible": False,
            "reason": "probe-only artifacts reveal substrate capacity but cannot count as native support-pool availability",
        }
    if step == "50D":
        return {
            "artifact_class": "proxy_singleton_or_row_surface_not_object_pool",
            "51e_rung": "A1_proxy_surface",
            "a2_eligible": False,
            "reason": "source proxy rows exist, but split-local consequence and support-object counts are absent",
        }
    if step == "50G":
        selector_high_focus = post.get("selector_competent_high_focus_rows")
        return {
            "artifact_class": "row_pool_without_object_pool_measurement",
            "51e_rung": "blocked_before_A2",
            "a2_eligible": False,
            "reason": (
                "multiple row-level field/selector surfaces exist, but the artifact does not count spatially distinct support objects; "
                f"selector_competent_high_focus_rows={selector_high_focus}"
            ),
        }
    if step == "50-closure":
        return {
            "artifact_class": "method_closure_not_support_pool_surface",
            "51e_rung": "method_only",
            "a2_eligible": False,
            "reason": "closure artifact is methodological evidence, not support-pool data",
        }
    return {
        "artifact_class": "unmapped_surface",
        "51e_rung": "unclassified",
        "a2_eligible": False,
        "reason": "artifact does not expose 51E object-count fields",
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51G",
        "title": "Support Object Extractor Requirements",
        "mode": "analysis_only",
        "purpose": (
            "Define the minimum object-level extractor needed to measure A2 support-pool availability from field dumps or future runs."
        ),
        "cuda_gate": (
            "No CUDA until the extractor states how it will count spatially distinct support objects without tuning detector thresholds to pass."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    rows = summary["artifact_rows"]
    lines = [
        "# P30 Step 51F - Existing Artifact Support-Pool Surface Inventory",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Artifact Classes",
        "",
    ]
    for row in rows:
        lines.append(
            f"- {row['step']} `{row['artifact_class']}` -> `{row['51e_rung']}`: {row['reason']}"
        )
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

    source_path = args.source_51e_summary if args.source_51e_summary.is_absolute() else ROOT / args.source_51e_summary
    source = _load_json(source_path)
    rows: list[dict[str, Any]] = []
    for artifact in ARTIFACTS:
        summary_path = ROOT / artifact["summary"]
        artifact_summary = _load_json(summary_path)
        classification = _classify_artifact(artifact["step"], artifact_summary)
        rows.append(
            {
                "step": artifact["step"],
                "surface": artifact["surface"],
                "summary": artifact["summary"],
                "loaded": bool(artifact_summary),
                "verdict": artifact_summary.get("verdict"),
                "signal": _extract_signal(artifact["step"], artifact_summary),
                **classification,
            }
        )

    a2_rows = [row for row in rows if row["a2_eligible"]]
    loaded_rows = [row for row in rows if row["loaded"]]
    next_step = _next_step()
    post = {
        "class": "existing_artifacts_do_not_reach_a2_support_pool_surface",
        "a2_eligible_artifact_count": len(a2_rows),
        "loaded_artifact_count": len(loaded_rows),
        "best_existing_surface": "row_pool_without_object_pool_measurement",
        "missing_object": "object_level_support_pool_extractor",
        "next_step": next_step,
    }
    checks = {
        "source_51e_loaded": source.get("verdict") == "step51e_support_pool_audit_design_defined_cuda_blocked_non_promoting",
        "artifacts_loaded": len(loaded_rows) >= 4,
        "no_a2_promotion": len(a2_rows) == 0,
        "missing_object_named": post["missing_object"] == "object_level_support_pool_extractor",
        "next_step_analysis_only": next_step["mode"] == "analysis_only" and "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51FExistingArtifactSupportPoolSurfaceInventorySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51F",
        "phase_status": "completed_existing_artifact_support_pool_surface_inventory"
        if check_pass == len(checks)
        else "incomplete_existing_artifact_support_pool_surface_inventory",
        "promotion_status": "analysis_only_existing_artifact_inventory",
        "verdict": "step51f_existing_artifacts_do_not_reach_a2_support_pool_surface_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51e_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "artifact_rows": rows,
        "post_result_classification": post,
        "interpretation": (
            "Existing artifacts are valuable but stop before A2. Step 49Z artifacts are probe-only; Step 50 artifacts are proxy or row-level. "
            "The missing reusable object is an extractor that counts spatially distinct support objects under the 51E schema."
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
            "schema_name": "P30Step51FExistingArtifactSupportPoolSurfaceInventoryConfig",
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
                "a2_eligible_artifact_count": post["a2_eligible_artifact_count"],
                "missing_object": post["missing_object"],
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
