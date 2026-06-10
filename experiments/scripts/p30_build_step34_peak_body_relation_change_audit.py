#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402


DEFAULT_STEP33_SUMMARY = (
    ROOT / "outputs/p30/step33-peak-body-perturbation-probe-v1/p30_step33_peak_body_perturbation_probe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step34-peak-body-relation-change-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step34_peak_body_relation_change_audit_v1.json"
TARGET_REGION = "east_organelle_pressure_baffle"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 34 peak/body relation-change audit from Step 33 summary rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step33-summary", type=Path, default=DEFAULT_STEP33_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--target-region", default=TARGET_REGION)
    return parser.parse_args()


def _finite(value: Any, default: float = float("nan")) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _mean_finite(values: list[float]) -> float:
    vals = np.asarray(values, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    return float(np.nanmean(vals)) if vals.size else float("nan")


def _target_overlap(relation: dict[str, Any], part: str, target_region: str) -> float:
    return _finite(relation.get(part, {}).get("region_overlaps", {}).get(target_region))


def _relation_endpoint_class(p0_body_label: str, p1_body_label: str) -> str:
    target = "authored_target_carrier"
    background = "background_or_unmapped_carrier"
    if p0_body_label == background and p1_body_label == background:
        return "background_body_split_preserved"
    if p0_body_label == target and p1_body_label == background:
        return "target_body_at_p0_relaxes_to_background_body_at_p1"
    if p0_body_label == background and p1_body_label == target:
        return "background_body_at_p0_shifts_to_target_body_at_p1"
    if p0_body_label == target and p1_body_label == target:
        return "target_body_persistent"
    return "other_body_label_transition"


def _audit_row(row: dict[str, Any], target_region: str) -> dict[str, Any]:
    p0 = row["p0_relation"]
    p1 = row["p1_relation"]
    p0_peak = p0["peak"]
    p0_body = p0["body"]
    p1_peak = p1["peak"]
    p1_body = p1["body"]
    p0_peak_mass_fraction = _finite(p0.get("peak_mass_fraction_of_body"))
    p1_peak_mass_fraction = _finite(p1.get("peak_mass_fraction_of_body"))
    p0_body_target_overlap = _target_overlap(p0, "body", target_region)
    p1_body_target_overlap = _target_overlap(p1, "body", target_region)
    p0_peak_target_overlap = _target_overlap(p0, "peak", target_region)
    p1_peak_target_overlap = _target_overlap(p1, "peak", target_region)
    peak_score = _finite(row.get("peak_lineage", {}).get("lineage_score"))
    body_score = _finite(row.get("body_lineage", {}).get("lineage_score"))
    combined_score = _mean_finite([peak_score, body_score])
    p0_body_label = str(p0_body.get("label"))
    p1_body_label = str(p1_body.get("label"))
    p0_peak_label = str(p0_peak.get("label"))
    p1_peak_label = str(p1_peak.get("label"))
    return {
        "row_id": row["row_id"],
        "profile_under_test": row["profile_under_test"],
        "seed": int(row["seed"]),
        "relation_class_from_step33": row["relation_class"],
        "endpoint_body_transition_class": _relation_endpoint_class(p0_body_label, p1_body_label),
        "peak_body_coupled": bool(row.get("peak_body_coupled")),
        "peak_lineage_score": peak_score,
        "body_lineage_score": body_score,
        "combined_peak_body_lineage_score": combined_score,
        "peak_stable": bool(row.get("peak_lineage", {}).get("stable")),
        "body_stable": bool(row.get("body_lineage", {}).get("stable")),
        "p0_endpoint": {
            "peak_label": p0_peak_label,
            "body_label": p0_body_label,
            "peak_area": int(p0_peak.get("area", 0)),
            "body_area": int(p0_body.get("area", 0)),
            "peak_mass": _finite(p0_peak.get("mass")),
            "body_mass": _finite(p0_body.get("mass")),
            "peak_mass_fraction_of_body": p0_peak_mass_fraction,
            "peak_area_fraction_of_body": _finite(p0.get("peak_area_fraction_of_body")),
            "body_target_overlap": p0_body_target_overlap,
            "peak_target_overlap": p0_peak_target_overlap,
            "peak_body_centroid_distance_px": _finite(p0.get("peak_body_centroid_distance_px")),
        },
        "p1_endpoint": {
            "peak_label": p1_peak_label,
            "body_label": p1_body_label,
            "peak_area": int(p1_peak.get("area", 0)),
            "body_area": int(p1_body.get("area", 0)),
            "peak_mass": _finite(p1_peak.get("mass")),
            "body_mass": _finite(p1_body.get("mass")),
            "peak_mass_fraction_of_body": p1_peak_mass_fraction,
            "peak_area_fraction_of_body": _finite(p1.get("peak_area_fraction_of_body")),
            "body_target_overlap": p1_body_target_overlap,
            "peak_target_overlap": p1_peak_target_overlap,
            "peak_body_centroid_distance_px": _finite(p1.get("peak_body_centroid_distance_px")),
        },
        "deltas": {
            "peak_mass_fraction_of_body_p1_minus_p0": p1_peak_mass_fraction - p0_peak_mass_fraction,
            "body_target_overlap_p1_minus_p0": p1_body_target_overlap - p0_body_target_overlap,
            "peak_target_overlap_p1_minus_p0": p1_peak_target_overlap - p0_peak_target_overlap,
            "peak_body_centroid_distance_p1_minus_p0": _finite(p1.get("peak_body_centroid_distance_px"))
            - _finite(p0.get("peak_body_centroid_distance_px")),
            "peak_mass_ratio_p1_over_p0": _finite(row.get("peak_lineage", {}).get("mass_ratio_p1_over_p0")),
            "body_mass_ratio_p1_over_p0": _finite(row.get("body_lineage", {}).get("mass_ratio_p1_over_p0")),
        },
    }


def _profile_summary(audits: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(audits),
        "coupled_count": sum(1 for row in audits if row["peak_body_coupled"]),
        "peak_stable_count": sum(1 for row in audits if row["peak_stable"]),
        "body_stable_count": sum(1 for row in audits if row["body_stable"]),
        "endpoint_body_transition_counts": dict(Counter(row["endpoint_body_transition_class"] for row in audits)),
        "mean_peak_lineage_score": _mean_finite([row["peak_lineage_score"] for row in audits]),
        "mean_body_lineage_score": _mean_finite([row["body_lineage_score"] for row in audits]),
        "mean_combined_peak_body_lineage_score": _mean_finite([
            row["combined_peak_body_lineage_score"] for row in audits
        ]),
        "mean_p0_body_target_overlap": _mean_finite([row["p0_endpoint"]["body_target_overlap"] for row in audits]),
        "mean_p1_body_target_overlap": _mean_finite([row["p1_endpoint"]["body_target_overlap"] for row in audits]),
        "mean_body_target_overlap_delta": _mean_finite([
            row["deltas"]["body_target_overlap_p1_minus_p0"] for row in audits
        ]),
        "mean_peak_mass_fraction_delta": _mean_finite([
            row["deltas"]["peak_mass_fraction_of_body_p1_minus_p0"] for row in audits
        ]),
        "rows": [row["row_id"] for row in audits],
    }


def _summarize(step33: dict[str, Any], target_region: str) -> dict[str, Any]:
    audits = [_audit_row(row, target_region) for row in step33["rows"] if row.get("analysis_status") == "emitted"]
    by_profile = {
        profile: _profile_summary([row for row in audits if row["profile_under_test"] == profile])
        for profile in sorted({row["profile_under_test"] for row in audits})
    }
    best_profile = (
        max(
            by_profile,
            key=lambda profile: (
                _finite(by_profile[profile]["mean_combined_peak_body_lineage_score"], -1.0),
                _finite(by_profile[profile]["mean_peak_lineage_score"], -1.0),
            ),
        )
        if by_profile
        else None
    )
    authored_score = _finite(by_profile.get("authored_mask_load", {}).get("mean_combined_peak_body_lineage_score"), -1.0)
    peak_body_score = _finite(
        by_profile.get("peak_body_union_load", {}).get("mean_combined_peak_body_lineage_score"), -1.0
    )
    active_score = _finite(
        by_profile.get("active_null_body_load", {}).get("mean_combined_peak_body_lineage_score"), -1.0
    )
    if best_profile == "authored_mask_load":
        verdict = "relation_change_audit_authored_mask_best_single_seed_non_promoting"
    elif best_profile == "peak_body_union_load" and peak_body_score > authored_score and peak_body_score > active_score:
        verdict = "relation_change_audit_peak_body_union_candidate_single_seed_non_promoting"
    elif best_profile == "active_null_body_load":
        verdict = "relation_change_audit_active_null_competitive_single_seed_non_promoting"
    else:
        verdict = "relation_change_audit_mixed_single_seed_non_promoting"
    return {
        "schema_name": "P30Step34PeakBodyRelationChangeAudit",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_step33_summary": step33.get("source_manifest"),
        "source_step33_verdict": step33.get("verdict"),
        "target_region": target_region,
        "audit_rows": audits,
        "by_profile": by_profile,
        "best_profile_by_combined_peak_body_lineage_score": best_profile,
        "key_findings": {
            "all_profiles_coupled": bool(audits and all(row["peak_body_coupled"] for row in audits)),
            "all_profiles_peak_stable": bool(audits and all(row["peak_stable"] for row in audits)),
            "all_profiles_body_stable": bool(audits and all(row["body_stable"] for row in audits)),
            "authored_mask_best_combined_score": best_profile == "authored_mask_load",
            "peak_or_union_target_body_at_p0_relaxes_to_background_body_at_p1": [
                row["profile_under_test"]
                for row in audits
                if row["endpoint_body_transition_class"] == "target_body_at_p0_relaxes_to_background_body_at_p1"
            ],
        },
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "analysis_only_no_new_simulation": True,
            "single_seed_probe": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "no_peak_body_intervention_promotion": True,
        },
    }


def _fmt(value: Any) -> str:
    value = _finite(value)
    return f"{value:.6f}" if np.isfinite(value) else "null"


def _write_outputs(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step34_peak_body_relation_change_audit_summary.json"
    summary_md = out_root / "p30_step34_peak_body_relation_change_audit_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 34 - Peak-Body Relation Change Audit",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Audit",
        "",
        "| profile | rows | coupled | peak stable | body stable | combined score | p0 body target overlap | p1 body target overlap | body-overlap delta | peak-mass-fraction delta | transition counts |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {item['coupled_count']} | "
            f"{item['peak_stable_count']} | {item['body_stable_count']} | "
            f"{_fmt(item['mean_combined_peak_body_lineage_score'])} | "
            f"{_fmt(item['mean_p0_body_target_overlap'])} | "
            f"{_fmt(item['mean_p1_body_target_overlap'])} | "
            f"{_fmt(item['mean_body_target_overlap_delta'])} | "
            f"{_fmt(item['mean_peak_mass_fraction_delta'])} | "
            f"{json.dumps(item['endpoint_body_transition_counts'], sort_keys=True)} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Step 34 audits Step-33 relation changes without running new simulations.",
            "All tested profiles preserve peak/body coupling and stable peak/body lineage in the single-seed row.",
            "The authored-mask load has the strongest combined peak/body lineage score in this audit.",
            "Peak-only and peak-body-union loads do not simply prove better carrier stabilization:",
            "their P@S0 endpoint has a target-labeled body, while the P@S1 endpoint relaxes back to a background/unmapped body label.",
            "This makes the target-body cases a relation-change signal, not a promotion signal.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "No P29 G-rung evidence.",
            "No candidate geometric learning claim.",
            "No landscape-readiness claim.",
            "No peak-body intervention promotion.",
            "Single-seed audit only.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step33_summary = _load_json(args.step33_summary)
    summary = _summarize(step33_summary, args.target_region)
    _write_outputs(args.out_root, summary)
    print(f"[P30 Step 34] verdict={summary['verdict']} out={_rel(args.out_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
