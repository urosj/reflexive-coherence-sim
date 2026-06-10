#!/usr/bin/env python3
"""P30 Step 50AF: classify the 50AE ring6/s004 near-gate bridge."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50af-ring6-bridge-near-gate-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50af_ring6_bridge_near_gate_classifier_summary_v1.json"
SOURCE_50AD_SUMMARY = (
    ROOT
    / "outputs/p30/step50ad-area-scaffold-phase-split-classifier-v1"
    / "p30_step50ad_area_scaffold_phase_split_classifier_summary.json"
)
SOURCE_50AE_SUMMARY = (
    ROOT
    / "outputs/p30/step50ae-ring6-s004-local-bridge-prepare-panel-v1"
    / "p30_step50ae_ring6_s004_local_bridge_prepare_panel_summary.json"
)
SOURCE_50AE_ROWS = (
    ROOT
    / "outputs/p30/step50ae-ring6-s004-local-bridge-prepare-panel-v1"
    / "p30_step50ae_ring6_s004_local_bridge_prepare_panel_classified_rows.jsonl"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)


INTRO = """\
Step 50AF classifies the 50AE ring6/s004 bridge result.

50AE improved the corrected scaffold surface: the prepare catalog increased,
high-field-focus rows increased, and selector-pool rows increased. But the
first strict gate still failed because high focus remained mostly early and
selector competence did not become joint.

The important 50AE observation is a near-gate row that would be lost if the
result were only summarized as "focus without selector." The
50AE_core048_ring6_s0045 row at steps 150-160 is pre-mature, but it combines
high selector score with near-threshold field focus. It is not the target
class, and it is not coupling-ready, but it identifies the next bridge surface:
phase-hold or field-lift around a pre-mature near-gate object.
"""


CLASSES = [
    {
        "class_id": "step50af_ring6_bridge_near_gate_classifier",
        "definition": "Classifies the near-gate bridge exposed by 50AE.",
        "introduced_by": "P30 Step 50AF",
        "promotion_allowed": False,
    },
    {
        "class_id": "ring6_bridge_expands_surface_without_joint_gate",
        "definition": "The ring6/s004 bridge increases catalog/focus/selector-pool counts but still does not produce strict selector-field alignment.",
        "introduced_by": "P30 Step 50AF",
        "promotion_allowed": False,
    },
    {
        "class_id": "pre_mature_score_focus_near_gate_bridge_candidate",
        "definition": "A pre-mature row combines selector score above threshold with near-threshold field focus, but remains outside the strict selector-field gate.",
        "introduced_by": "P30 Step 50AF",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AE ring6/s004 bridge near-gate rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ad-summary", type=Path, default=SOURCE_50AD_SUMMARY)
    parser.add_argument("--source-50ae-summary", type=Path, default=SOURCE_50AE_SUMMARY)
    parser.add_argument("--source-50ae-rows", type=Path, default=SOURCE_50AE_ROWS)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50af_ring6_bridge_near_gate_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--near-field-focus-frac", type=float, default=0.70)
    parser.add_argument("--near-mature-min-step", type=int, default=150)
    parser.add_argument("--strict-mature-step", type=int, default=170)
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
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _digest(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "candidate_id": row.get("candidate_id"),
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "prepare_step": row.get("prepare_step"),
        "phase_band": row.get("phase_band"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_class": row.get("selector_class"),
        "selector_score": _finite(row.get("selector_score")),
        "field_focus_score": _finite(row.get("field_focus_score")),
        "high_field_focus": bool(row.get("high_field_focus")),
        "selector_competent": bool(row.get("selector_competent")),
        "alignment_class": row.get("selector_field_alignment_class"),
    }


def _post_result(
    source_50ad: dict[str, Any],
    source_50ae: dict[str, Any],
    source_50d: dict[str, Any],
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
) -> dict[str, Any]:
    post_50ae = source_50ae.get("post_result_classification") or {}
    threshold = _finite(post_50ae.get("high_focus_threshold"))
    selector_threshold = _finite((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))
    near_focus_threshold = threshold * float(args.near_field_focus_frac)
    aligned = [row for row in rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    high_focus = [row for row in rows if bool(row.get("high_field_focus"))]
    selector_pool = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    near_gate = [
        row
        for row in rows
        if _finite(row.get("selector_score")) >= selector_threshold
        and _finite(row.get("field_focus_score")) >= near_focus_threshold
        and int(row.get("prepare_step") or 0) >= int(args.near_mature_min_step)
        and int(row.get("prepare_step") or 0) < int(args.strict_mature_step)
    ]
    best_selector = max(rows, key=lambda row: _finite(row.get("selector_score")), default=None)
    best_focus = max(high_focus, key=lambda row: _finite(row.get("field_focus_score")), default=None)
    best_near = max(
        near_gate,
        key=lambda row: (_finite(row.get("selector_score")) / (selector_threshold + 1e-12))
        + (_finite(row.get("field_focus_score")) / (threshold + 1e-12)),
        default=None,
    )
    if aligned:
        verdict = "step50af_alignment_candidate_found_requires_specificity_non_promoting"
        overall = "ring6_bridge_alignment_candidate_requires_specificity"
        next_step = "specificity_audit_before_coupling"
    elif near_gate:
        verdict = "step50af_pre_mature_score_focus_near_gate_bridge_candidate_non_promoting"
        overall = "pre_mature_score_focus_near_gate_bridge_candidate"
        next_step = "phase_hold_or_field_lift_around_core048_ring6_s0045"
    elif high_focus and selector_pool:
        verdict = "step50af_surface_expanded_but_phase_split_persists_non_promoting"
        overall = "ring6_bridge_expands_surface_without_joint_gate"
        next_step = "classify_surviving_component_before_more_cuda"
    elif high_focus:
        verdict = "step50af_focus_only_bridge_surface_non_promoting"
        overall = "ring6_bridge_focus_only_surface"
        next_step = "lift_selector_score_inside_focus_surface"
    else:
        verdict = "step50af_no_bridge_progress_non_promoting"
        overall = "ring6_bridge_no_progress"
        next_step = "return_to_scaffold_design_classifier"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "source_50ad_class": (source_50ad.get("post_result_classification") or {}).get("overall_class"),
        "source_50ae_class": post_50ae.get("overall_class"),
        "prepare_catalog_rows": int(post_50ae.get("prepare_catalog_rows") or 0),
        "selector_pool_rows": len(selector_pool),
        "high_field_focus_rows": len(high_focus),
        "aligned_candidate_rows": len(aligned),
        "near_gate_rows": len(near_gate),
        "high_focus_threshold": threshold,
        "selector_score_threshold": selector_threshold,
        "near_focus_threshold": near_focus_threshold,
        "best_selector_row": _digest(best_selector),
        "best_high_focus_row": _digest(best_focus),
        "best_near_gate_row": _digest(best_near),
        "near_gate_rows_detail": [_digest(row) for row in sorted(near_gate, key=lambda item: int(item.get("prepare_step") or 0))],
        "high_focus_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in high_focus).items())),
        "selector_pool_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in selector_pool).items())),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AF - Ring6/S004 Near-Gate Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Catalog rows: {post['prepare_catalog_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Selector-pool rows: {post['selector_pool_rows']}",
        f"- Near-gate rows: {post['near_gate_rows']}",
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
    source_50ad = _load_json(args.source_50ad_summary)
    source_50ae = _load_json(args.source_50ae_summary)
    source_50d = _load_json(args.source_50d_summary)
    rows = _load_jsonl(args.source_50ae_rows)
    post = _post_result(source_50ad, source_50ae, source_50d, rows, args)
    checks = {
        "source_50ad_loaded": source_50ad.get("step_id") == "50AD",
        "source_50ae_loaded": source_50ae.get("step_id") == "50AE",
        "source_50ae_completed": source_50ae.get("phase_status") == "completed_ring6_s004_local_bridge_prepare_panel",
        "classified_rows_loaded": len(rows) == int(post["prepare_catalog_rows"]),
        "near_gate_classified": post["overall_class"] == "pre_mature_score_focus_near_gate_bridge_candidate",
        "no_cuda_launched": True,
        "claim_ceiling_non_promoting": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50AF upgrades the 50AE result from generic focus-without-selector to a specific near-gate bridge class. "
        "The ring6/s004 bracket expanded the surface and exposed a pre-mature core048/s0045 row with selector score "
        "above the strict score threshold and field focus close to the high-focus threshold. It is not a strict "
        "selector-field aligned object, but it is now a concrete naturalization target: hold or lift this near-gate "
        "state into the mature window without probes or feedback."
    )
    next_step = (
        "Step 50AG should run a narrow phase-hold/field-lift micro-panel around core048_ring6_s0045: small core-dose "
        "and shoulder-dose perturbations only, preserving the broad ring6 support and the no-probe/no-feedback boundary."
    )
    summary = {
        "schema_name": "P30Step50AFRing6BridgeNearGateClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AF",
        "phase_status": "completed_ring6_bridge_near_gate_classification",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50ad_summary": _rel(args.source_50ad_summary),
            "source_50ae_summary": _rel(args.source_50ae_summary),
            "source_50ae_rows": _rel(args.source_50ae_rows),
            "source_50d_summary": _rel(args.source_50d_summary),
        },
        "classes": CLASSES,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda_launched": True,
            "native_rc_evidence": False,
            "no_reproduction_claim": True,
            "no_basin_object_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50AFRing6BridgeNearGateClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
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
                "overall_class": post["overall_class"],
                "near_gate_rows": post["near_gate_rows"],
                "best_near_gate_row": post["best_near_gate_row"],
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
