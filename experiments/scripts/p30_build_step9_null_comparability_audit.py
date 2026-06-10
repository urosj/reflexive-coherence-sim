#!/usr/bin/env python3
from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "outputs/p30/step9-null-comparability-audit-v1"
SUMMARY_JSON = OUT_DIR / "p30_step9_null_comparability_audit.json"
SUMMARY_MD = OUT_DIR / "p30_step9_null_comparability_audit.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step9_null_comparability_audit_v1.json"

STEP23 = ROOT / "outputs/p29/step23-pocket-size-selection-bias-v1/seed2703/p29_step23_pocket_size_selection_bias_summary_v1.json"
STEP29 = ROOT / "outputs/p29/step29-local-null-audit-v1/p29_step29_local_null_audit_summary_v1.json"
STEP31 = ROOT / "outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.json"


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if np.isfinite(out) else None


def _relation_from_ratios(mass_ratio: float | None, affinity_ratio: float | None) -> str:
    if mass_ratio is None and affinity_ratio is None:
        return "support_regime_unresolved"
    indicators = [v for v in (mass_ratio, affinity_ratio) if v is not None]
    if indicators and all(0.5 <= value <= 2.0 for value in indicators):
        return "same_support_regime"
    return "different_support_regime"


def _step29_rows(data: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in data.get("rows", []):
        delayed = row.get("delayed_C_context", {})
        affinity = row.get("fingerprint_affinity_context", {})
        metrics = row.get("step28_metrics", {})
        shifted = row.get("shifted_null_metadata", {})
        mask_geometry = row.get("mask_geometry", {})
        mass_ratio = _safe_float(delayed.get("shifted_sum_over_target_sum"))
        affinity_ratio = _safe_float(affinity.get("shifted_mean_over_target_mean"))
        target_minus_shifted = _safe_float(metrics.get("target_minus_shifted_C_response_delta"))
        rows.append(
            {
                "comparison_id": f"step29_seed{row.get('seed')}_{row.get('selector')}_target_vs_shifted_local",
                "comparison_type": "target_vs_shifted_local_null",
                "seed": row.get("seed"),
                "selector": row.get("selector"),
                "support_regime_relation": _relation_from_ratios(mass_ratio, affinity_ratio),
                "area_ratio": _safe_float(shifted.get("area_ratio")),
                "mass_ratio": mass_ratio,
                "fingerprint_affinity_ratio": affinity_ratio,
                "support_centroid_distance": _safe_float(mask_geometry.get("centroid_distance_xy")),
                "top_k_overlap_or_distance": {
                    "jaccard_with_delayed_geometry_times_C_best": row.get("shifted_overlap", {}).get(
                        "jaccard_with_delayed_geometry_times_C_best"
                    ),
                    "jaccard_with_delayed_high_C_best": row.get("shifted_overlap", {}).get(
                        "jaccard_with_delayed_high_C_best"
                    ),
                    "fraction_inside_authored_target_region": row.get("shifted_overlap", {}).get(
                        "fraction_inside_authored_target_region"
                    ),
                },
                "local_null_stronger_than_target": bool(
                    target_minus_shifted is not None and target_minus_shifted < 0.0
                ),
                "active_null_comparable": None,
                "target_minus_null_C_response_delta": target_minus_shifted,
                "target_minus_active_null_C_response_delta": metrics.get("target_minus_max_active_null_C_response_delta"),
                "lane_class_compatibility": (
                    "local_null_lower_C_lower_affinity_but_response_competitive"
                    if mass_ratio is not None and mass_ratio < 0.25
                    else "support_relation_unresolved"
                ),
                "interpretation_ceiling": "local_specificity_blocked_valid_shifted_local_null",
                "reason_codes": row.get("reason_codes", []),
                "source_ref": _rel(STEP29),
            }
        )
    return rows


def _step31_rows(data: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in data.get("rows", []):
        target_minus_shifted = _safe_float(row.get("target_minus_max_shifted_C_response_delta"))
        rows.append(
            {
                "comparison_id": f"step31_seed{row.get('seed')}_target_vs_shifted_local",
                "comparison_type": "target_vs_shifted_local_null",
                "seed": row.get("seed"),
                "selector": row.get("candidate_selector"),
                "support_regime_relation": "support_regime_unresolved",
                "area_ratio": None,
                "mass_ratio": None,
                "fingerprint_affinity_ratio": None,
                "support_centroid_distance": None,
                "top_k_overlap_or_distance": None,
                "local_null_stronger_than_target": bool(
                    target_minus_shifted is not None and target_minus_shifted < 0.0
                ),
                "active_null_comparable": None,
                "target_minus_null_C_response_delta": target_minus_shifted,
                "target_minus_active_null_C_response_delta": row.get("target_minus_max_active_null_C_response_delta"),
                "lane_class_compatibility": "local_null_response_stronger_support_metrics_unavailable",
                "interpretation_ceiling": "local_specificity_blocked_support_relation_unresolved",
                "reason_codes": ["structured_rerun_shifted_local_null_stronger_than_target"],
                "source_ref": _rel(STEP31),
            }
        )
        for active in row.get("active_nulls", []):
            rows.append(
                {
                    "comparison_id": (
                        f"step31_seed{row.get('seed')}_target_vs_active_null_"
                        f"{active.get('active_null_region_id')}"
                    ),
                    "comparison_type": "target_vs_active_null",
                    "seed": row.get("seed"),
                    "selector": row.get("candidate_selector"),
                    "support_regime_relation": "different_support_regime",
                    "area_ratio": None,
                    "mass_ratio": None,
                    "fingerprint_affinity_ratio": None,
                    "support_centroid_distance": None,
                    "top_k_overlap_or_distance": None,
                    "local_null_stronger_than_target": None,
                    "active_null_comparable": active.get("eligibility_status") == "eligible",
                    "target_minus_null_C_response_delta": active.get("target_minus_active_null_C_response_delta"),
                    "target_minus_active_null_C_response_delta": active.get(
                        "target_minus_active_null_C_response_delta"
                    ),
                    "lane_class_compatibility": "eligible_active_null_failed_geometry_gate",
                    "interpretation_ceiling": "active_null_positive_local_null_blocked",
                    "reason_codes": ["active_null_eligible_but_not_geometry_qualified"],
                    "source_ref": _rel(STEP31),
                }
            )
    return rows


def _step23_rows(data: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in data.get("rows", []):
        label = str(row.get("label"))
        if "active" in label:
            comparison_type = "evolved_pocket_vs_active_null_pocket"
            relation = "different_support_regime"
            ceiling = "active_null_pocket_not_equivalent_to_authored_scaffold_internal_response"
        elif "same_area" in label:
            comparison_type = "authored_target_vs_same_area_authored_subregion"
            relation = "same_support_regime"
            ceiling = "unique_evolved_pocket_superiority_blocked"
        elif "evolved" in label:
            comparison_type = "authored_target_vs_evolved_pocket"
            relation = "same_support_regime"
            ceiling = "authored_scaffold_internal_localization_non_unique"
        else:
            continue
        for region in row.get("regions", []):
            rows.append(
                {
                    "comparison_id": f"step23_{label}_{region.get('target_region')}",
                    "comparison_type": comparison_type,
                    "seed": 2703,
                    "selector": label,
                    "target_region": region.get("target_region"),
                    "support_regime_relation": relation,
                    "area_ratio": 1.0 if "same_area" in label else None,
                    "mass_ratio": None,
                    "fingerprint_affinity_ratio": None,
                    "support_centroid_distance": None,
                    "top_k_overlap_or_distance": None,
                    "local_null_stronger_than_target": None,
                    "active_null_comparable": "active" in label,
                    "target_minus_null_C_response_delta": region.get("target_minus_max_active_null_C_response_delta"),
                    "target_minus_active_null_C_response_delta": region.get(
                        "target_minus_max_active_null_C_response_delta"
                    ),
                    "lane_class_compatibility": (
                        "authored_scaffold_internal_same_area"
                        if relation == "same_support_regime"
                        else "active_null_pocket_different_support_response"
                    ),
                    "interpretation_ceiling": ceiling,
                    "reason_codes": [],
                    "source_ref": _rel(STEP23),
                }
            )
    return rows


def build_summary() -> dict[str, Any]:
    rows = []
    rows.extend(_step29_rows(_load_json(STEP29)))
    rows.extend(_step31_rows(_load_json(STEP31)))
    rows.extend(_step23_rows(_load_json(STEP23)))
    relation_counts = Counter(row["support_regime_relation"] for row in rows)
    type_counts = Counter(row["comparison_type"] for row in rows)
    local_rows = [row for row in rows if row["comparison_type"] == "target_vs_shifted_local_null"]
    active_rows = [row for row in rows if row["comparison_type"] == "target_vs_active_null"]
    local_stronger_count = sum(1 for row in local_rows if row["local_null_stronger_than_target"])
    active_comparable_count = sum(1 for row in active_rows if row["active_null_comparable"])
    return {
        "schema_name": "P30Step9NullComparabilityAudit",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "target_null_comparability_audit_local_specificity_blocked_active_null_context_preserved",
        "source_refs": [_rel(STEP23), _rel(STEP29), _rel(STEP31)],
        "rows": rows,
        "aggregate": {
            "row_count": len(rows),
            "comparison_type_counts": dict(sorted(type_counts.items())),
            "support_regime_relation_counts": dict(sorted(relation_counts.items())),
            "local_null_row_count": len(local_rows),
            "local_null_stronger_than_target_count": local_stronger_count,
            "active_null_row_count": len(active_rows),
            "active_null_comparable_count": active_comparable_count,
        },
        "decision": {
            "local_specificity_claim": "blocked_for_current_pressure_branch",
            "reason": (
                "Shifted/local nulls are valid or support-unresolved blockers; structured rerun local nulls "
                "are stronger than targets despite active-null-positive margins."
            ),
            "active_null_claim": (
                "Active-null-positive response is preserved as context, but it is insufficient for G3/G4 "
                "when local nulls are stronger or support-regime-unresolved."
            ),
            "future_requirement": (
                "Future candidate rows must include support-regime metrics for target, shifted/local null, "
                "and active null before local-specificity promotion."
            ),
        },
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_promotion_from_p30": True,
            "no_p29_readiness_claim": True,
            "no_survivability_upgrade": True,
            "local_specificity_blocked_when_local_null_stronger": True,
        },
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.{digits}f}"
    return "null"


def write_markdown(summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 9 - Target/Null Support-Regime Comparability Audit",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Aggregate",
        "",
        "```text",
        f"rows: {summary['aggregate']['row_count']}",
        f"comparison_type_counts: {json.dumps(summary['aggregate']['comparison_type_counts'], sort_keys=True)}",
        f"support_regime_relation_counts: {json.dumps(summary['aggregate']['support_regime_relation_counts'], sort_keys=True)}",
        f"local_null_stronger_than_target_count: {summary['aggregate']['local_null_stronger_than_target_count']}",
        f"active_null_comparable_count: {summary['aggregate']['active_null_comparable_count']}",
        "```",
        "",
        "## Key Local-Null Rows",
        "",
        "| comparison | relation | seed | selector | area | mass | affinity | centroid | target-null | ceiling |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in [r for r in summary["rows"] if r["comparison_type"] == "target_vs_shifted_local_null"][:12]:
        lines.append(
            f"| {row['comparison_id']} | {row['support_regime_relation']} | {row.get('seed')} | "
            f"{row.get('selector')} | {_fmt(row.get('area_ratio'))} | {_fmt(row.get('mass_ratio'))} | "
            f"{_fmt(row.get('fingerprint_affinity_ratio'))} | {_fmt(row.get('support_centroid_distance'))} | "
            f"{_fmt(row.get('target_minus_null_C_response_delta'))} | {row['interpretation_ceiling']} |"
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            "```text",
            f"local_specificity_claim: {summary['decision']['local_specificity_claim']}",
            summary["decision"]["reason"],
            summary["decision"]["active_null_claim"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Every comparison receives same_support_regime, different_support_regime, or support_regime_unresolved.",
            "Local-specificity remains blocked when local nulls are stronger or support-regime metrics are unresolved.",
            "Active-null-positive margins remain useful context but cannot override shifted/local-null blockers.",
            "No P30 learning, aftereffect, P29-readiness, or survivability upgrade is emitted.",
            "```",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = build_summary()
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(summary)
    print(SUMMARY_MD)
    print(SUMMARY_JSON)
    print(SUMMARY_CONFIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
