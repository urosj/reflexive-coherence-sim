#!/usr/bin/env python3
"""P30 Step 50L: classify which strict joint-gate components failed in 50K."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50l-joint-gate-component-failure-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50l_joint_gate_component_failure_classifier_summary_v1.json"

SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50K_SUMMARY = (
    ROOT
    / "outputs/p30/step50k-bridge-selector-lift-prepare-panel-v1"
    / "p30_step50k_bridge_selector_lift_prepare_panel_summary.json"
)
SOURCE_50K_MANIFEST = (
    ROOT
    / "outputs/p30/step50k-bridge-selector-lift-prepare-panel-v1"
    / "p30_step50k_bridge_selector_lift_prepare_panel_manifest.json"
)
SOURCE_50K_ROWS = (
    ROOT
    / "outputs/p30/step50k-bridge-selector-lift-prepare-panel-v1"
    / "p30_step50k_bridge_selector_lift_prepare_panel_alignment_records.jsonl"
)


INTRO = """\
Step 50L classifies why 50K still failed the strict selector-field alignment
gate.

50K produced many selector-pool rows and multiple weak selector/high-focus
near misses, but zero strict joint selectors. 50L decomposes the 50D joint
proxy into its component predicates so the next move is not guessed from the
overall failure.
"""


CLASSES = [
    {
        "class_id": "step50l_joint_gate_component_failure_classifier",
        "definition": "Decomposes strict joint-gate failures in Step 50K.",
        "introduced_by": "P30 Step 50L",
        "promotion_allowed": False,
    },
    {
        "class_id": "neck_distance_and_selector_score_gate_block",
        "definition": "Rows satisfy several coarse proxy requirements but fail neck proximity and selector score.",
        "introduced_by": "P30 Step 50L",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_pool_abundant_but_neck_distant",
        "definition": "The bridge panel creates selector-pool abundance, but the selected polarity remains too neck-distant for the 50D joint gate.",
        "introduced_by": "P30 Step 50L",
        "promotion_allowed": False,
    },
    {
        "class_id": "next_axis_neck_proximity_lift_not_feedback",
        "definition": "The next panel should lift neck proximity and selector score inside focus-retaining rows before any feedback validation.",
        "introduced_by": "P30 Step 50L",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50L joint-gate component failures.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50k-summary", type=Path, default=SOURCE_50K_SUMMARY)
    parser.add_argument("--source-50k-manifest", type=Path, default=SOURCE_50K_MANIFEST)
    parser.add_argument("--source-50k-rows", type=Path, default=SOURCE_50K_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50l_joint_gate_component_failure_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in _repo(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _gate(row: dict[str, Any], thresholds: dict[str, float]) -> dict[str, Any]:
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    values = {
        "pre_polarity_max": float(mag.get("max") or 0.0),
        "lobe_separation_px": float(metric.get("lobe_separation_px") or 0.0),
        "neck_distance_px": float(metric.get("neck_distance_px") or 0.0),
        "signed_balance": float(metric.get("signed_balance") or 0.0),
        "selector_score": float(row.get("selector_score") or 0.0),
    }
    passed = {
        "bounded_amplitude": values["pre_polarity_max"] <= float(thresholds["bounded_amplitude_max"]),
        "lobe_separation": values["lobe_separation_px"] >= float(thresholds["split_lobe_separation_min"]),
        "neck_distance": values["neck_distance_px"] <= float(thresholds["neck_distance_max"]),
        "signed_balance": values["signed_balance"] >= float(thresholds["signed_balance_min"]),
        "selector_score": values["selector_score"] >= float(thresholds["selector_score_min"]),
    }
    return {
        "values": values,
        "passed": passed,
        "pass_count": sum(1 for item in passed.values() if item),
        "failed_components": [key for key, value in passed.items() if not value],
    }


def _classify(summary_50k: dict[str, Any], manifest_50k: dict[str, Any], rows: list[dict[str, Any]], thresholds: dict[str, float]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    by_id = {str(row.get("candidate_id")): row for row in rows}
    audited = []
    for row in manifest_50k.get("prepare_catalog") or []:
        align = by_id.get(str(row.get("candidate_id"))) or {}
        gate = _gate(row, thresholds)
        item = {
            "candidate_id": row.get("candidate_id"),
            "load_id": row.get("load_id"),
            "seed": row.get("seed"),
            "prepare_step": row.get("prepare_step"),
            "prepare_pool_role": row.get("prepare_pool_role"),
            "selector_class": row.get("selector_class"),
            "selector_score": row.get("selector_score"),
            "field_focus_score": align.get("field_focus_score"),
            "high_field_focus": bool(align.get("high_field_focus")),
            "role": align.get("role"),
            "gate_values": gate["values"],
            "gate_passed": gate["passed"],
            "gate_pass_count": gate["pass_count"],
            "failed_components": gate["failed_components"],
            "strict_joint_selector": gate["pass_count"] == 5,
            "weak_selector_high_focus": bool(
                align.get("high_field_focus") and row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"
            ),
        }
        audited.append(item)
    selector_pool = [row for row in audited if row["prepare_pool_role"] == "non_resolved_neck_selector_pool"]
    weak_high = [row for row in audited if row["weak_selector_high_focus"]]
    failure_counter = Counter(component for row in selector_pool for component in row["failed_components"])
    weak_failure_counter = Counter(component for row in weak_high for component in row["failed_components"])
    strict = [row for row in audited if row["strict_joint_selector"]]
    if weak_high and weak_failure_counter.get("neck_distance", 0) and weak_failure_counter.get("selector_score", 0):
        verdict = "step50l_neck_distance_and_selector_score_gate_block_non_promoting"
        overall = "neck_distance_and_selector_score_gate_block"
        next_axis = "lift_neck_proximity_and_selector_score_inside_focus_rows"
    elif selector_pool and not strict:
        verdict = "step50l_selector_pool_below_joint_gate_non_promoting"
        overall = "selector_pool_below_joint_gate"
        next_axis = "lift_strict_joint_gate_components"
    else:
        verdict = "step50l_joint_gate_failure_axis_unresolved_non_promoting"
        overall = "joint_gate_failure_axis_unresolved"
        next_axis = "manual_review_before_more_cuda"
    post = {
        "verdict": verdict,
        "overall_class": overall,
        "next_axis": next_axis,
        "selector_pool_rows": len(selector_pool),
        "weak_selector_high_focus_rows": len(weak_high),
        "strict_joint_selector_rows": len(strict),
        "selector_pool_failure_counts": dict(sorted(failure_counter.items())),
        "weak_selector_high_focus_failure_counts": dict(sorted(weak_failure_counter.items())),
        "best_selector_score": max((float(row["gate_values"]["selector_score"]) for row in selector_pool), default=0.0),
        "best_selector_score_fraction_of_threshold": max(
            (float(row["gate_values"]["selector_score"]) / float(thresholds["selector_score_min"]) for row in selector_pool),
            default=0.0,
        ),
        "min_selector_pool_neck_distance": min((float(row["gate_values"]["neck_distance_px"]) for row in selector_pool), default=0.0),
        "neck_distance_threshold": float(thresholds["neck_distance_max"]),
        "source_50k_overall_class": (summary_50k.get("post_result_classification") or {}).get("overall_class"),
        "top_near_misses": [
            {
                "candidate_id": row["candidate_id"],
                "load_id": row["load_id"],
                "seed": row["seed"],
                "prepare_step": row["prepare_step"],
                "field_focus_score": row["field_focus_score"],
                "selector_score": row["selector_score"],
                "gate_pass_count": row["gate_pass_count"],
                "failed_components": row["failed_components"],
                "gate_values": row["gate_values"],
            }
            for row in sorted(
                selector_pool,
                key=lambda item: (
                    -int(item["high_field_focus"]),
                    -int(item["gate_pass_count"]),
                    -float(item["gate_values"]["selector_score"]),
                    float(item["gate_values"]["neck_distance_px"]),
                ),
            )[:12]
        ],
    }
    return post, audited


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50L - Joint Gate Component Failure Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Selector-pool rows: {post['selector_pool_rows']}",
        f"- Weak selector/high-focus rows: {post['weak_selector_high_focus_rows']}",
        f"- Strict joint-selector rows: {post['strict_joint_selector_rows']}",
        f"- Best selector score / threshold: {post['best_selector_score_fraction_of_threshold']:.3f}",
        f"- Next axis: `{post['next_axis']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_50d = _load_json(args.source_50d_summary)
    source_50k = _load_json(args.source_50k_summary)
    manifest_50k = _load_json(args.source_50k_manifest)
    rows = _load_jsonl(args.source_50k_rows)
    thresholds = source_50d["proxy_thresholds"]
    post, audited = _classify(source_50k, manifest_50k, rows, thresholds)
    checks = {
        "source_50d_loaded": source_50d.get("verdict")
        == "step50d_source_specific_proxy_present_but_not_focusing_sufficient_non_promoting",
        "source_50k_loaded": source_50k.get("verdict") == "step50k_field_focus_without_selector_lift_non_promoting",
        "catalog_loaded": len(manifest_50k.get("prepare_catalog") or []) > 0,
        "alignment_rows_loaded": len(rows) > 0,
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50L decomposes the 50K strict joint-gate failure. The bridge panel created an abundant selector pool and several weak selector/high-focus near misses, but the near misses failed the strict gate mainly on neck distance and selector score. "
        f"The best selector score reached {post['best_selector_score_fraction_of_threshold']:.3f} of the 50D threshold. "
        "The next naturalization axis is therefore not feedback and not more field focus alone; it is lifting neck proximity and selector score inside already focus-retaining rows."
    )
    next_step = (
        "Step 50M should be design-only unless a very narrow CUDA panel is justified: choose variants that reduce neck distance in the focus-retaining bridge without losing the high-focus rows. "
        "Coupling validation remains deferred until strict pre-event selector-field alignment appears."
    )
    summary = {
        "schema_name": "P30Step50LJointGateComponentFailureClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50L",
        "phase_status": "completed_joint_gate_component_failure_classifier"
        if check_pass == len(checks)
        else "incomplete_joint_gate_component_failure_classifier",
        "promotion_status": "non_promoting_analysis_only_gate_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50k_summary": _rel(args.source_50k_summary),
            "source_50k_manifest": _rel(args.source_50k_manifest),
            "source_50k_rows": _rel(args.source_50k_rows),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "thresholds": thresholds,
        "classes": CLASSES,
        "post_result_classification": post,
        "audited_rows": audited,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    rows_path = out_root / f"{args.artifact_stem}_audited_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_jsonl(rows_path, audited)
    _write_json(ladder_path, {"schema_name": "P30Step50LClasses", "classes": CLASSES})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "next_axis": post["next_axis"],
                "selector_pool_rows": post["selector_pool_rows"],
                "weak_selector_high_focus_rows": post["weak_selector_high_focus_rows"],
                "best_selector_score_fraction_of_threshold": post["best_selector_score_fraction_of_threshold"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
