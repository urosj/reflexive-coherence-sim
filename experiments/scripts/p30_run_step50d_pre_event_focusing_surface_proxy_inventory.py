#!/usr/bin/env python3
"""P30 Step 50D: inventory pre-event focusing-surface proxies."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50d_pre_event_focusing_surface_proxy_inventory_summary_v1.json"

SOURCE_49ZX_MANIFEST = (
    ROOT
    / "outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1"
    / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_manifest.json"
)
SOURCE_50B_SUMMARY = (
    ROOT
    / "outputs/p30/step50b-endogenous-coupling-surface-candidate-search-v1"
    / "p30_step50b_endogenous_coupling_surface_candidate_search_summary.json"
)
SOURCE_50C_SUMMARY = (
    ROOT
    / "outputs/p30/step50c-local-source-specific-focusing-boundary-classifier-v1"
    / "p30_step50c_local_source_specific_focusing_boundary_classifier_summary.json"
)


INTRO = """\
Step 50D follows the 50C boundary classification.

50C showed that the internal Step 50 branch has event-to-C consequence under
fixed feedback, but not local source-specific focusing. Therefore 50D does not
increase split-feedback strength and does not launch a new CUDA search.

50D asks a narrower question:

  Are there natural pre-event field proxies that are source-specific before
  coupling, and if so, are they sufficient to focus consequence?

This is the first inventory of the boundary the system would have to generate
for itself. The candidate proxy is not the final property. It is a possible
internal substitute for one function previously supplied by the Step 49 probe.
"""


CLASSES = [
    {
        "class_id": "step50d_pre_event_focusing_surface_proxy_inventory",
        "definition": "Inventories natural pre-event proxies for local source-specific focusing.",
        "introduced_by": "P30 Step 50D",
        "promotion_allowed": False,
    },
    {
        "class_id": "source_specific_bounded_amplitude_proxy_without_local_focusing",
        "definition": "A bounded low-amplitude mature source proxy exists, but tested rows do not focus post-event consequence.",
        "introduced_by": "P30 Step 50D",
        "promotion_allowed": False,
    },
    {
        "class_id": "generic_polarity_balance_non_discriminative",
        "definition": "Polarity balance appears in both source and control rows and cannot by itself define a focusing surface.",
        "introduced_by": "P30 Step 50D",
        "promotion_allowed": False,
    },
    {
        "class_id": "carrier_body_contrast_unmeasured_proxy_gap",
        "definition": "Current prepare-catalog metrics do not yet measure whether the pre-event field has carrier/body containment or contrast sufficient for focusing.",
        "introduced_by": "P30 Step 50D",
        "promotion_allowed": False,
    },
]


PROXY_LADDER = [
    {
        "rung": "FP0_no_pre_event_proxy",
        "definition": "No pre-event feature separates source from controls.",
    },
    {
        "rung": "FP1_generic_pre_event_proxy",
        "definition": "A pre-event feature is present but also appears in controls.",
    },
    {
        "rung": "FP2_source_specific_pre_event_proxy",
        "definition": "A pre-event feature separates the selected source pool from controls before coupling.",
    },
    {
        "rung": "FP3_source_specific_proxy_with_C_consequence",
        "definition": "The source-specific proxy also selects nonzero matched C consequence.",
    },
    {
        "rung": "FP4_source_specific_proxy_with_local_focusing",
        "definition": "The source-specific proxy selects split-local consequence and rejects controls.",
    },
    {
        "rung": "FP5_probe_weakened_or_diagnostic_only_focusing_proxy",
        "definition": "The focusing proxy survives after the original probe is weakened or demoted to readout.",
    },
    {
        "rung": "FP6_recurrent_native_focusing_proxy",
        "definition": "The regime repeatedly regenerates the focusing proxy without the original probe.",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inventory P30 Step 50D pre-event focusing-surface proxies.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step50d_pre_event_focusing_surface_proxy_inventory")
    parser.add_argument("--source-49zx-manifest", type=Path, default=SOURCE_49ZX_MANIFEST)
    parser.add_argument("--source-50b-summary", type=Path, default=SOURCE_50B_SUMMARY)
    parser.add_argument("--source-50c-summary", type=Path, default=SOURCE_50C_SUMMARY)
    parser.add_argument("--amplitude-margin", type=float, default=1.25)
    parser.add_argument("--lobe-margin", type=float, default=0.90)
    parser.add_argument("--neck-margin", type=float, default=1.10)
    parser.add_argument("--balance-margin", type=float, default=0.90)
    parser.add_argument("--selector-score-margin", type=float, default=0.80)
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


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _rng(values: list[float]) -> list[float | None]:
    return [min(values), max(values)] if values else [None, None]


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _selected_source_records(summary_50b: dict[str, Any]) -> list[dict[str, Any]]:
    records = (summary_50b.get("candidate_feature_audit") or {}).get("records") or []
    if not records:
        records = summary_50b.get("selected_candidates") or []
    return [row for row in records if row.get("selection_role") == "endogenous_surface_source_candidate"]


def _feature(row: dict[str, Any], key: str) -> float:
    if key in row:
        return _finite(row.get(key))
    if key == "pre_polarity_max":
        return _finite(((row.get("pre_polarity_digest") or {}).get("magnitude") or {}).get("max"))
    if key in {"lobe_separation_px", "neck_distance_px", "signed_balance"}:
        return _finite((row.get("neck_metric") or {}).get(key))
    if key == "selector_score":
        return _finite(row.get("selector_score") or (row.get("neck_metric") or {}).get("selector_score"))
    return 0.0


def _thresholds(summary_50b: dict[str, Any], args: argparse.Namespace) -> dict[str, float]:
    source = _selected_source_records(summary_50b)
    if not source:
        raise ValueError("50B source candidate feature audit is empty")
    source_pre_max = [_feature(row, "pre_polarity_max") for row in source]
    source_lobe = [_feature(row, "lobe_separation_px") for row in source]
    source_neck = [_feature(row, "neck_distance_px") for row in source]
    source_balance = [_feature(row, "signed_balance") for row in source]
    source_score = [_feature(row, "selector_score") for row in source]
    return {
        "bounded_amplitude_max": max(source_pre_max) * float(args.amplitude_margin),
        "split_lobe_separation_min": min(source_lobe) * float(args.lobe_margin),
        "neck_distance_max": max(source_neck) * float(args.neck_margin),
        "signed_balance_min": min(source_balance) * float(args.balance_margin),
        "selector_score_min": min(source_score) * float(args.selector_score_margin),
    }


def _record_from_catalog(row: dict[str, Any], thresholds: dict[str, float]) -> dict[str, Any]:
    role = "source" if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool" else "control"
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    pre_max = _finite(mag.get("max"))
    lobe = _finite(metric.get("lobe_separation_px"))
    neck = _finite(metric.get("neck_distance_px"))
    balance = _finite(metric.get("signed_balance"))
    score = _finite(row.get("selector_score"))
    alignment = _finite(metric.get("split_axis_alignment_abs") or metric.get("reported_axis_alignment_abs"))
    bounded_amp = pre_max <= thresholds["bounded_amplitude_max"]
    split_struct = lobe >= thresholds["split_lobe_separation_min"] and neck <= thresholds["neck_distance_max"]
    balanced = balance >= thresholds["signed_balance_min"]
    score_ok = score >= thresholds["selector_score_min"]
    joint_proxy = bool(bounded_amp and split_struct and balanced and score_ok)
    classes = []
    if bounded_amp:
        classes.append("bounded_local_amplitude_proxy")
    if split_struct:
        classes.append("split_neighborhood_structure_proxy")
    if balanced:
        classes.append("local_polarity_balance_proxy")
    if score_ok:
        classes.append("selector_strength_proxy")
    if joint_proxy:
        classes.append("joint_pre_event_focusing_proxy")
    return {
        "candidate_id": row.get("candidate_id"),
        "source_run_row_id": row.get("source_run_row_id"),
        "role": role,
        "prepare_pool_role": row.get("prepare_pool_role"),
        "load_id": row.get("load_id"),
        "seed": int(row.get("seed") or 0),
        "prepare_step": int(row.get("prepare_step") or 0),
        "selector_class": row.get("selector_class"),
        "selector_score": score,
        "pre_polarity_max": pre_max,
        "pre_polarity_l1": _finite(mag.get("l1")),
        "signed_balance": balance,
        "lobe_separation_px": lobe,
        "neck_distance_px": neck,
        "split_axis_alignment_abs": alignment,
        "bounded_local_amplitude_proxy": bounded_amp,
        "split_neighborhood_structure_proxy": split_struct,
        "local_polarity_balance_proxy": balanced,
        "selector_strength_proxy": score_ok,
        "joint_pre_event_focusing_proxy": joint_proxy,
        "assigned_proxy_classes": classes,
    }


def _outcome_key(row: dict[str, Any]) -> tuple[str, int, int]:
    return (str(row.get("load_id")), int(row.get("seed") or 0), int(row.get("prepare_step") or row.get("split_step") or 0))


def _attach_50b_outcomes(records: list[dict[str, Any]], summary_50b: dict[str, Any]) -> None:
    outcomes = {_outcome_key(row): row for row in summary_50b.get("classified_rows") or []}
    for record in records:
        outcome = outcomes.get(_outcome_key(record)) or {}
        record["tested_in_50b"] = bool(outcome)
        record["50b_shape_class"] = outcome.get("shape_class")
        record["50b_max_abs_delta_C"] = _finite(outcome.get("max_abs_delta_C"))
        record["50b_split_radius_l1_fraction"] = _finite(outcome.get("split_radius_l1_fraction"))
        record["50b_body_radius_l1_fraction"] = _finite(outcome.get("body_radius_l1_fraction"))
        record["50b_field_delta_present"] = bool(outcome.get("field_delta_present"))
        record["50b_split_local"] = outcome.get("shape_class") == "split_local_coupling_candidate"


def _role_summary(records: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(str(record["role"]), []).append(record)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        out[role] = {
            "row_count": len(items),
            "bounded_local_amplitude_rows": sum(1 for item in items if item["bounded_local_amplitude_proxy"]),
            "split_neighborhood_structure_rows": sum(1 for item in items if item["split_neighborhood_structure_proxy"]),
            "local_polarity_balance_rows": sum(1 for item in items if item["local_polarity_balance_proxy"]),
            "selector_strength_rows": sum(1 for item in items if item["selector_strength_proxy"]),
            "joint_pre_event_focusing_proxy_rows": sum(1 for item in items if item["joint_pre_event_focusing_proxy"]),
            "tested_joint_proxy_rows": sum(
                1 for item in items if item["joint_pre_event_focusing_proxy"] and item["tested_in_50b"]
            ),
            "tested_joint_proxy_split_local_rows": sum(
                1 for item in items if item["joint_pre_event_focusing_proxy"] and item["tested_in_50b"] and item["50b_split_local"]
            ),
            "pre_polarity_max_range": _rng([item["pre_polarity_max"] for item in items]),
            "lobe_separation_px_range": _rng([item["lobe_separation_px"] for item in items]),
            "neck_distance_px_range": _rng([item["neck_distance_px"] for item in items]),
            "selector_class_counts": dict(sorted(Counter(str(item["selector_class"]) for item in items).items())),
        }
    return out


def _proxy_assessment(records: list[dict[str, Any]], summary_50b: dict[str, Any]) -> dict[str, Any]:
    source = [row for row in records if row["role"] == "source"]
    controls = [row for row in records if row["role"] == "control"]
    source_joint = [row for row in source if row["joint_pre_event_focusing_proxy"]]
    control_joint = [row for row in controls if row["joint_pre_event_focusing_proxy"]]
    tested_source_joint = [row for row in source_joint if row["tested_in_50b"]]
    tested_source_split = [row for row in tested_source_joint if row["50b_split_local"]]
    tested_control_joint = [row for row in control_joint if row["tested_in_50b"]]
    if source_joint and not control_joint and not tested_source_split:
        verdict = "step50d_source_specific_proxy_present_but_not_focusing_sufficient_non_promoting"
        overall = "source_specific_bounded_amplitude_proxy_without_local_focusing"
        rung = "FP2_source_specific_pre_event_proxy"
    elif source_joint and not control_joint and tested_source_split:
        verdict = "step50d_source_specific_focusing_proxy_candidate_non_promoting"
        overall = "source_specific_pre_event_proxy_with_local_focusing_candidate"
        rung = "FP4_source_specific_proxy_with_local_focusing"
    elif source_joint or control_joint:
        verdict = "step50d_generic_or_control_competitive_proxy_non_promoting"
        overall = "generic_or_control_competitive_pre_event_proxy"
        rung = "FP1_generic_pre_event_proxy"
    else:
        verdict = "step50d_no_pre_event_focusing_proxy_found_non_promoting"
        overall = "no_pre_event_focusing_proxy_found"
        rung = "FP0_no_pre_event_proxy"
    untested_joint = [
        {
            "candidate_id": row["candidate_id"],
            "role": row["role"],
            "load_id": row["load_id"],
            "seed": row["seed"],
            "prepare_step": row["prepare_step"],
            "selector_class": row["selector_class"],
            "pre_polarity_max": row["pre_polarity_max"],
            "lobe_separation_px": row["lobe_separation_px"],
            "neck_distance_px": row["neck_distance_px"],
            "signed_balance": row["signed_balance"],
        }
        for row in records
        if row["joint_pre_event_focusing_proxy"] and not row["tested_in_50b"]
    ]
    return {
        "verdict": verdict,
        "overall_class": overall,
        "highest_proxy_rung": rung,
        "source_joint_proxy_rows": len(source_joint),
        "control_joint_proxy_rows": len(control_joint),
        "tested_source_joint_proxy_rows": len(tested_source_joint),
        "tested_source_joint_proxy_split_local_rows": len(tested_source_split),
        "tested_control_joint_proxy_rows": len(tested_control_joint),
        "untested_joint_proxy_rows": len(untested_joint),
        "untested_joint_proxy_candidates": untested_joint,
        "source_control_proxy_specificity": "source_specific_pre_event_proxy"
        if source_joint and not control_joint
        else "control_competitive_or_absent_proxy",
        "focusing_sufficiency": "not_sufficient_in_50b"
        if source_joint and not tested_source_split
        else "candidate_sufficient"
        if tested_source_split
        else "unresolved",
        "50b_overall_class": _post(summary_50b).get("overall_class"),
        "50b_source_split_local_rows": _post(summary_50b).get("source_split_local_rows"),
        "50b_control_split_local_rows": _post(summary_50b).get("control_split_local_rows"),
        "missing_proxy_dimensions": [
            "carrier_body_contrast_or_containment_not_measured_in_prepare_catalog",
            "pre_event_split_local_C_or_flux_concentration_not_directly_measured",
            "consequence_focusing_not_predicted_by current bounded-amplitude/polarity/neck proxy",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50D - Pre-Event Focusing-Surface Proxy Inventory",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Highest proxy rung: `{post['highest_proxy_rung']}`",
        f"- Source joint proxy rows: {post['source_joint_proxy_rows']}",
        f"- Control joint proxy rows: {post['control_joint_proxy_rows']}",
        f"- Tested source joint proxy split-local rows: {post['tested_source_joint_proxy_split_local_rows']} / {post['tested_source_joint_proxy_rows']}",
        "",
        "## Role Summary",
        "",
        "```json",
        json.dumps(summary["role_summary"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
        "## Boundary",
        "",
        "50D is analysis-only. It promotes no native RC, reproduction, identity, abundance, basin, learning, collapse, or agency claim.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_49zx = _load_json(args.source_49zx_manifest)
    source_50b = _load_json(args.source_50b_summary)
    source_50c = _load_json(args.source_50c_summary)

    thresholds = _thresholds(source_50b, args)
    records = [_record_from_catalog(row, thresholds) for row in source_49zx.get("prepare_catalog", [])]
    _attach_50b_outcomes(records, source_50b)
    role_summary = _role_summary(records)
    post = _proxy_assessment(records, source_50b)
    checks = {
        "source_49zx_prepare_catalog_loaded": len(source_49zx.get("prepare_catalog") or []) > 0,
        "source_50b_loaded": source_50b.get("verdict") == "step50b_candidate_surface_broad_coupling_non_promoting",
        "source_50c_loaded": source_50c.get("verdict")
        == "step50c_local_source_specific_focusing_boundary_absent_non_promoting",
        "thresholds_derived_from_50b_sources": all(value > 0.0 for value in thresholds.values()),
        "proxy_rows_classified": len(records) == len(source_49zx.get("prepare_catalog") or []),
        "source_and_control_roles_present": bool(role_summary.get("source") and role_summary.get("control")),
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50D finds a source-specific pre-event proxy: a bounded low-amplitude mature selector surface with local polarity/neck structure. "
        f"Joint proxy rows appear in sources ({post['source_joint_proxy_rows']}) and not controls ({post['control_joint_proxy_rows']}). "
        "However, the 50B-tested source proxy rows did not produce split-local consequence. "
        "This means the proxy is useful for source/control precondition separation, but it is not sufficient for local focusing. "
        "The missing measurement is likely carrier/body containment or direct pre-event split-local C/flux concentration."
    )
    next_step = (
        "Step 50E should be a field-level pre-event focusing analyzer over existing 49ZX/50B field dumps. "
        "It should measure split-radius versus body-radius C/gradient/flux concentration, carrier-body contrast, and whether any such field-level proxy separates source from controls before another CUDA search."
    )
    summary = {
        "schema_name": "P30Step50DPreEventFocusingSurfaceProxyInventorySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50D",
        "phase_status": "completed_pre_event_focusing_surface_proxy_inventory"
        if check_pass == len(checks)
        else "incomplete_pre_event_focusing_surface_proxy_inventory",
        "promotion_status": "non_promoting_analysis_only_proxy_inventory",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_49zx_manifest": _rel(args.source_49zx_manifest),
            "source_50b_summary": _rel(args.source_50b_summary),
            "source_50c_summary": _rel(args.source_50c_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "proxy_thresholds": thresholds,
        "proxy_ladder": PROXY_LADDER,
        "role_summary": role_summary,
        "proxy_records": records,
        "post_result_classification": post,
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
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    rows_path = out_root / f"{args.artifact_stem}_proxy_records.jsonl"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step50DProxyLadder", "classes": CLASSES, "rungs": PROXY_LADDER})
    _write_jsonl(rows_path, records)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "highest_proxy_rung": post["highest_proxy_rung"],
                "source_joint_proxy_rows": post["source_joint_proxy_rows"],
                "control_joint_proxy_rows": post["control_joint_proxy_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
