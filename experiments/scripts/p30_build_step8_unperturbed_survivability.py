#!/usr/bin/env python3
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "outputs/p30/step5-baseline-c-distribution-v1/reports"
STEP2B = ROOT / "outputs/p30/step2b-pygrc-geometry-motifs-v1/p30_step2b_pygrc_geometry_motifs.json"
STEP6 = ROOT / "outputs/p30/step6-background-coherence-baseline-v1/p30_step6_background_coherence_baseline.json"
OUT_DIR = ROOT / "outputs/p30/step8-unperturbed-survivability-v1"
SUMMARY_JSON = OUT_DIR / "p30_step8_unperturbed_survivability.json"
SUMMARY_MD = OUT_DIR / "p30_step8_unperturbed_survivability.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step8_unperturbed_survivability_v1.json"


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


def _mean(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(np.mean(finite)) if finite else None


def _min(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(min(finite)) if finite else None


def _row_from_report(report: dict[str, Any]) -> dict[str, Any]:
    op = report["operating_regime_inputs"]
    d1 = report["D1_regional_retention"]["metrics"]
    d2 = report["D2_support_migration"]["metrics"]
    d3 = report["D3_basin_bottom_concentration"]["metrics"]
    return {
        "report_id": report["report_id"],
        "field_dump": report["analysis_provenance"]["field_dump_refs"][0],
        "shape_id": "east_organelle_pressure_baffle",
        "source_family": report["source_family"],
        "seed": report["seed"],
        "envelope": report["envelope"],
        "resolution": report["resolution"],
        "background": op["per_cell_background"],
        "foreground_delta": op["foreground_delta"],
        "local_ratio": op["local_foreground_background_ratio"],
        "window_length": op["window_length"],
        "lane_class": report["lane_class"],
        "stability_search_class": report["stability_search_class"],
        "support_regime": report["support_regime_status"]["support_regime"],
        "target_retention_ratio": d1["region_retention_ratio"],
        "final_contrast": d1["foreground_contrast_over_background_final"],
        "contrast_retention_ratio": d1["foreground_contrast_retention_ratio"],
        "near_ring_to_target_final_ratio": d2["near_ring_to_target_final_ratio"],
        "support_migration_distance": d2["support_migration_distance"],
        "top10_over_mean": d3["target_top10_over_mean_final"],
        "top_pocket_overlap_with_authored_mask": d3["top_k_pocket_overlap_with_authored_mask"],
    }


def _load_rows() -> list[dict[str, Any]]:
    rows = [_row_from_report(_load_json(path)) for path in sorted(REPORT_DIR.glob("*.json"))]
    return [row for row in rows if row["window_length"] == 600]


def _survivability_status(row: dict[str, Any]) -> str:
    lane = row["lane_class"]
    if lane == "viable_target_lane":
        return "survivable"
    if lane == "target_depletion":
        return "depleted"
    if lane == "spill_or_background_lane_competition":
        return "migrating"
    if lane == "basin_bottom_concentration":
        return "concentrating"
    if lane == "suppression_or_contrast_reversal":
        return "depleted"
    return "unresolved"


def _candidate_scope(row: dict[str, Any]) -> str:
    bg = _safe_float(row["background"])
    ratio = _safe_float(row["local_ratio"])
    if row["resolution"] == 512 and bg is not None and ratio is not None:
        if abs(bg - 0.25) < 1e-9 and abs(ratio - 0.10) < 1e-6:
            return "selected_baffle_robustness_candidate"
        if abs(bg - 0.45) < 1e-9 and abs(ratio - 0.10) < 1e-6:
            return "envelope_conditioned_high_background_comparator"
    return "operating_map_context"


def _summarize_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    status_counts = Counter(_survivability_status(row) for row in rows)
    lane_counts = Counter(str(row["lane_class"]) for row in rows)
    stability_counts = Counter(str(row["stability_search_class"]) for row in rows)
    by_scope: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_envelope: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        row["survivability_status"] = _survivability_status(row)
        row["candidate_scope"] = _candidate_scope(row)
        by_scope[row["candidate_scope"]].append(row)
        by_envelope[row["envelope"]].append(row)
    return {
        "row_count": len(rows),
        "survivability_status_counts": dict(sorted(status_counts.items())),
        "lane_class_counts": dict(sorted(lane_counts.items())),
        "stability_search_class_counts": dict(sorted(stability_counts.items())),
        "by_candidate_scope": {
            scope: {
                "n": len(group),
                "survivability_status_counts": dict(sorted(Counter(row["survivability_status"] for row in group).items())),
                "lane_class_counts": dict(sorted(Counter(row["lane_class"] for row in group).items())),
                "mean_target_retention": _mean([row["target_retention_ratio"] for row in group]),
                "min_target_retention": _min([row["target_retention_ratio"] for row in group]),
                "mean_final_contrast": _mean([row["final_contrast"] for row in group]),
                "mean_near_ring_to_target_final_ratio": _mean([row["near_ring_to_target_final_ratio"] for row in group]),
            }
            for scope, group in sorted(by_scope.items())
        },
        "by_envelope": {
            envelope: {
                "n": len(group),
                "survivability_status_counts": dict(sorted(Counter(row["survivability_status"] for row in group).items())),
                "mean_target_retention": _mean([row["target_retention_ratio"] for row in group]),
                "mean_final_contrast": _mean([row["final_contrast"] for row in group]),
            }
            for envelope, group in sorted(by_envelope.items())
        },
    }


def _motif_survivability() -> list[dict[str, Any]]:
    if not STEP2B.exists():
        return []
    data = _load_json(STEP2B)
    rows = []
    for motif in data.get("motifs", []):
        rows.append(
            {
                "motif_id": motif.get("motif_id"),
                "priority": motif.get("priority"),
                "expected_support_regime": motif.get("expected_support_regime"),
                "survivability_status": "unresolved_requires_pde_run",
                "reason": "PyGRC motif is a design prior only; no unperturbed PDE survivability artifact exists yet",
            }
        )
    return rows


def _top_rows(rows: list[dict[str, Any]], status: str, limit: int = 10) -> list[dict[str, Any]]:
    selected = [row for row in rows if row["survivability_status"] == status]
    selected.sort(key=lambda row: float(row["target_retention_ratio"] or 0.0), reverse=True)
    return selected[:limit]


def build_summary() -> dict[str, Any]:
    rows = _load_rows()
    row_summary = _summarize_rows(rows)
    selected = row_summary["by_candidate_scope"].get("selected_baffle_robustness_candidate", {})
    high = row_summary["by_candidate_scope"].get("envelope_conditioned_high_background_comparator", {})
    return {
        "schema_name": "P30Step8UnperturbedSurvivabilityAudit",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "selected_baffle_unperturbed_survivability_scored_design_priors_unresolved",
        "source_refs": [
            "outputs/p30/step5-baseline-c-distribution-v1/reports/",
            _rel(STEP2B),
            _rel(STEP6),
        ],
        "selected_shape": "east_organelle_pressure_baffle",
        "row_summary": row_summary,
        "selected_baffle_robustness_candidate": selected,
        "high_background_comparator": high,
        "top_survivable_rows": _top_rows(rows, "survivable"),
        "top_concentrating_rows": _top_rows(rows, "concentrating"),
        "top_migrating_rows": _top_rows(rows, "migrating"),
        "top_depleted_rows": _top_rows(rows, "depleted"),
        "pygrc_motif_survivability": _motif_survivability(),
        "decision": {
            "future_p29_default_substrate": "avoid_empty_grid_starts",
            "selected_baffle_bg0p25_ratio0p10": (
                "usable same-shape survivability anchor, but spill/competition remains envelope-sensitive"
            ),
            "selected_baffle_bg0p45_ratio0p10": (
                "not a default suppression control; envelope-conditioned and can be viable under fixed or slow-adaptive envelopes"
            ),
            "pygrc_motifs": "unresolved until unperturbed PDE survivability runs exist",
        },
        "claim_boundary": {
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
            "no_global_landscape_quality_claim": True,
            "survivability_is_unperturbed_support_status_only": True,
            "no_p29_readiness_without_step9_null_comparability": True,
        },
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.{digits}f}"
    return "null"


def _row_line(row: dict[str, Any]) -> str:
    return (
        f"| {row['survivability_status']} | {row['lane_class']} | {row['stability_search_class']} | "
        f"{_fmt(row['background'])} | {_fmt(row['foreground_delta'])} | {_fmt(row['local_ratio'])} | "
        f"{row['envelope']} | {_fmt(row['target_retention_ratio'])} | {_fmt(row['final_contrast'])} | "
        f"{_fmt(row['near_ring_to_target_final_ratio'])} |"
    )


def write_markdown(summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 8 - Unperturbed Landscape Survivability Audit",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Scope",
        "",
        "```text",
        "selected shape: east_organelle_pressure_baffle",
        "evidence: existing passive/unperturbed Step-1* foreground/background runs",
        "PyGRC motifs: design-prior unresolved until PDE survivability runs exist",
        "```",
        "",
        "## Aggregate",
        "",
        "```text",
        f"rows: {summary['row_summary']['row_count']}",
        f"survivability_status_counts: {json.dumps(summary['row_summary']['survivability_status_counts'], sort_keys=True)}",
        f"lane_class_counts: {json.dumps(summary['row_summary']['lane_class_counts'], sort_keys=True)}",
        "```",
        "",
        "## Candidate Scope Summary",
        "",
    ]
    for scope, data in summary["row_summary"]["by_candidate_scope"].items():
        lines.extend(
            [
                f"### {scope}",
                "",
                "```text",
                f"n: {data['n']}",
                f"survivability_status_counts: {json.dumps(data['survivability_status_counts'], sort_keys=True)}",
                f"mean_target_retention: {_fmt(data['mean_target_retention'])}",
                f"min_target_retention: {_fmt(data['min_target_retention'])}",
                f"mean_final_contrast: {_fmt(data['mean_final_contrast'])}",
                f"mean_near_ring_to_target_final_ratio: {_fmt(data['mean_near_ring_to_target_final_ratio'])}",
                "```",
                "",
            ]
        )

    for title, key in (
        ("Top Survivable Rows", "top_survivable_rows"),
        ("Top Concentrating Rows", "top_concentrating_rows"),
        ("Top Migrating Rows", "top_migrating_rows"),
        ("Top Depleted Rows", "top_depleted_rows"),
    ):
        lines.extend(
            [
                f"## {title}",
                "",
                "| status | lane | stability | bg | fg | ratio | envelope | target_ret | final_contrast | near/target |",
                "|---|---|---|---:|---:|---:|---|---:|---:|---:|",
            ]
        )
        for row in summary[key]:
            lines.append(_row_line(row))
        lines.append("")

    lines.extend(
        [
            "## PyGRC Motif Status",
            "",
            "| motif | priority | status | reason |",
            "|---|---:|---|---|",
        ]
    )
    for motif in summary["pygrc_motif_survivability"]:
        lines.append(
            f"| {motif['motif_id']} | {motif['priority']} | {motif['survivability_status']} | {motif['reason']} |"
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            "```text",
            "Future P29-style tests should not default to empty-grid starts.",
            "The selected baffle bg=0.25 ratio=0.10 setting is usable as a same-shape survivability anchor.",
            "The bg=0.45 ratio=0.10 setting is envelope-conditioned, not a universal suppression control.",
            "PyGRC motifs require unperturbed PDE survivability runs before use in P29-style exposure protocols.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "This step emits unperturbed support-survivability status only.",
            "It does not emit learning, aftereffect, P29-readiness, or global landscape-quality claims.",
            "Step 9 null-comparability remains required before local-specificity or P29 target/null claims.",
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
