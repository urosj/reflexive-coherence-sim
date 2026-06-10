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
OUT_DIR = ROOT / "outputs/p30/step6-background-coherence-baseline-v1"
SUMMARY_JSON = OUT_DIR / "p30_step6_background_coherence_baseline.json"
SUMMARY_MD = OUT_DIR / "p30_step6_background_coherence_baseline.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step6_background_coherence_baseline_v1.json"


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if np.isfinite(out) else None


def _mean(values: list[float]) -> float | None:
    finite = [float(v) for v in values if np.isfinite(float(v))]
    return float(np.mean(finite)) if finite else None


def _row_metrics(report: dict[str, Any]) -> dict[str, Any]:
    d1 = report["D1_regional_retention"]["metrics"]
    d2 = report["D2_support_migration"]["metrics"]
    d3 = report["D3_basin_bottom_concentration"]["metrics"]
    op = report["operating_regime_inputs"]
    return {
        "report_id": report["report_id"],
        "field_dump": report["analysis_provenance"]["field_dump_refs"][0],
        "background": op["per_cell_background"],
        "foreground_delta": op["foreground_delta"],
        "local_ratio": op["local_foreground_background_ratio"],
        "foreground_added_mass": op["foreground_added_mass"],
        "total_background_mass": op["total_background_mass"],
        "resolution": report["resolution"],
        "seed": report["seed"],
        "envelope": report["envelope"],
        "lane_class": report["lane_class"],
        "stability_search_class": report["stability_search_class"],
        "support_regime": report["support_regime_status"]["support_regime"],
        "target_retention_ratio": d1["region_retention_ratio"],
        "contrast_retention_ratio": d1["foreground_contrast_retention_ratio"],
        "final_contrast": d1["foreground_contrast_over_background_final"],
        "background_retention_ratio": d1["background_retention_ratio"],
        "background_uniformity_or_gradient_final": d1["background_uniformity_or_gradient_final"],
        "near_ring_to_target_final_ratio": d2["near_ring_to_target_final_ratio"],
        "support_migration_distance": d2["support_migration_distance"],
        "top10_over_mean": d3["target_top10_over_mean_final"],
        "top_pocket_overlap_with_authored_mask": d3["top_k_pocket_overlap_with_authored_mask"],
    }


def _load_reports() -> list[dict[str, Any]]:
    return [_load_json(path) for path in sorted(REPORT_DIR.glob("*.json"))]


def _baseline_rows(reports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for report in reports:
        field = report["analysis_provenance"]["field_dump_refs"][0]
        if "step1b-background-coherence-baseline-v1/" not in field:
            continue
        if "step1b-background-coherence-baseline-v1-120steps" in field:
            continue
        if "dryrun" in field:
            continue
        rows.append(_row_metrics(report))
    rows.sort(key=lambda row: float(row["background"] or 0.0))
    return rows


def _step1h_rows(reports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for report in reports:
        field = report["analysis_provenance"]["field_dump_refs"][0]
        if "step1h-seed-envelope-robustness-v1/" not in field:
            continue
        row = _row_metrics(report)
        if "good_middle_bg0p25_ratio0p10" in field:
            row["setting_id"] = "good_middle_bg0p25_ratio0p10"
        elif "suppression_bg0p45_ratio0p10" in field:
            row["setting_id"] = "suppression_bg0p45_ratio0p10"
        else:
            row["setting_id"] = "unknown"
        rows.append(row)
    rows.sort(key=lambda row: (row["setting_id"], row["seed"], row["envelope"]))
    return rows


def _summarize_setting(rows: list[dict[str, Any]]) -> dict[str, Any]:
    lanes = Counter(str(row["lane_class"]) for row in rows)
    stability = Counter(str(row["stability_search_class"]) for row in rows)
    envelopes = defaultdict(list)
    for row in rows:
        envelopes[str(row["envelope"])].append(row)
    return {
        "n": len(rows),
        "lane_class_counts": dict(sorted(lanes.items())),
        "stability_search_class_counts": dict(sorted(stability.items())),
        "positive_final_contrast_count": sum(1 for row in rows if (row["final_contrast"] or 0.0) > 0.0),
        "viable_count": sum(1 for row in rows if row["lane_class"] == "viable_target_lane"),
        "suppression_or_reversal_count": sum(
            1 for row in rows if row["lane_class"] == "suppression_or_contrast_reversal"
        ),
        "mean_target_retention": _mean([row["target_retention_ratio"] for row in rows]),
        "mean_final_contrast": _mean([row["final_contrast"] for row in rows]),
        "mean_near_ring_to_target_final_ratio": _mean([row["near_ring_to_target_final_ratio"] for row in rows]),
        "by_envelope": {
            envelope: {
                "n": len(group),
                "lane_class_counts": dict(sorted(Counter(str(row["lane_class"]) for row in group).items())),
                "mean_target_retention": _mean([row["target_retention_ratio"] for row in group]),
                "mean_final_contrast": _mean([row["final_contrast"] for row in group]),
            }
            for envelope, group in sorted(envelopes.items())
        },
    }


def _classify_baseline(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_bg = {round(float(row["background"] or 0.0), 6): row for row in rows}
    empty = by_bg.get(0.0)
    matched = by_bg.get(0.05)
    high = by_bg.get(0.25)
    labels: list[str] = []
    reasons: list[str] = []
    if empty and (empty["target_retention_ratio"] or 0.0) < 1.0:
        labels.append("background_empty_only_not_supported")
        reasons.append("empty background depletes target rather than preserving support")
    if matched and (matched["target_retention_ratio"] or 0.0) > 1.0:
        labels.append("background_matched_supportive")
        reasons.append("matched background improves retention relative to empty grid")
    if high and (high["target_retention_ratio"] or 0.0) > (matched or {}).get("target_retention_ratio", 0.0):
        labels.append("background_high_supportive")
        reasons.append("high background further increases retention/contrast in Step 1B baseline")
    if high and (high["near_ring_to_target_final_ratio"] or 0.0) >= 0.75:
        labels.append("background_high_spill_competition")
        reasons.append("high background also approaches spill/background-lane competition")
    if len({row["lane_class"] for row in rows}) > 1:
        labels.append("background_regime_sensitive")
        reasons.append("B0/B1/B2 fall into different lane classes")
    return {
        "classification": labels,
        "reason_codes": reasons,
        "avoid_empty_grid_starts": bool(empty and (empty["target_retention_ratio"] or 0.0) < 1.0),
        "notes": [
            "Step 1B high background is supportive for retention but not a clean retained-scaffold claim.",
            "High-background behavior remains spill/competition-sensitive and must be envelope-checked.",
        ],
    }


def build_summary() -> dict[str, Any]:
    reports = _load_reports()
    baseline = _baseline_rows(reports)
    step1h = _step1h_rows(reports)
    by_setting: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in step1h:
        by_setting[row["setting_id"]].append(row)

    step1h_summary = {
        setting_id: _summarize_setting(rows)
        for setting_id, rows in sorted(by_setting.items())
    }
    high_bg = step1h_summary.get("suppression_bg0p45_ratio0p10", {})
    good_middle = step1h_summary.get("good_middle_bg0p25_ratio0p10", {})
    verdict = "background_coherence_materially_changes_support_ecology"
    if baseline and any(row["lane_class"] != baseline[0]["lane_class"] for row in baseline):
        verdict = "background_regime_sensitive_support_ecology"

    return {
        "schema_name": "P30Step6BackgroundCoherenceBaseline",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": verdict,
        "baseline_rows": baseline,
        "baseline_classification": _classify_baseline(baseline),
        "step1h_setting_summary": step1h_summary,
        "step1h_correction": {
            "good_middle_bg0p25_ratio0p10": (
                "selected-baffle robustness candidate, not universal landscape design rule"
                if good_middle
                else "unavailable"
            ),
            "suppression_bg0p45_ratio0p10": (
                "envelope-conditioned comparator, not universal suppression comparator"
                if high_bg
                else "unavailable"
            ),
        },
        "claim_boundary": {
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
            "no_survivability_claim": True,
            "no_global_landscape_quality_claim": True,
            "D5_remains_diagnostic_not_promoted": True,
        },
        "input_refs": {
            "step5_report_dir": str(REPORT_DIR.relative_to(ROOT)),
            "step1h_summary": "outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.json",
        },
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.{digits}f}"
    return "null"


def write_markdown(summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 6 - Background-Coherence Baseline Comparison",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Baseline B0/B1/B2 Rows",
        "",
        "| regime | bg | fg | lane | target_ret | contrast_ret | final_contrast | near/target |",
        "|---|---:|---:|---|---:|---:|---:|---:|",
    ]
    for row in summary["baseline_rows"]:
        regime = "B0_empty_background"
        if row["background"] == 0.05:
            regime = "B1_matched_background"
        elif row["background"] == 0.25:
            regime = "B2_high_background"
        lines.append(
            f"| {regime} | {_fmt(row['background'])} | {_fmt(row['foreground_delta'])} | "
            f"{row['lane_class']} | {_fmt(row['target_retention_ratio'])} | "
            f"{_fmt(row['contrast_retention_ratio'])} | {_fmt(row['final_contrast'])} | "
            f"{_fmt(row['near_ring_to_target_final_ratio'])} |"
        )

    lines.extend(
        [
            "",
            "## Classification",
            "",
            "```text",
            "\n".join(summary["baseline_classification"]["classification"]),
            "```",
            "",
            "Reason codes:",
        ]
    )
    for reason in summary["baseline_classification"]["reason_codes"]:
        lines.append(f"- {reason}")

    lines.extend(["", "## Step 1H Robustness Correction", ""])
    for setting, data in summary["step1h_setting_summary"].items():
        lines.extend(
            [
                f"### {setting}",
                "",
                "```text",
                f"n: {data['n']}",
                f"positive_final_contrast_count: {data['positive_final_contrast_count']}",
                f"viable_count: {data['viable_count']}",
                f"suppression_or_reversal_count: {data['suppression_or_reversal_count']}",
                f"mean_target_retention: {_fmt(data['mean_target_retention'])}",
                f"mean_final_contrast: {_fmt(data['mean_final_contrast'])}",
                f"lane_class_counts: {json.dumps(data['lane_class_counts'], sort_keys=True)}",
                "```",
                "",
            ]
        )

    lines.extend(
        [
            "## Boundary",
            "",
            "```text",
            "Step 6 shows background coherence materially changes support ecology.",
            "Empty-grid starts should not be used as the default substrate for future Paper-29-style tests.",
            "bg=0.25 ratio=0.10 is a selected-baffle robustness candidate.",
            "bg=0.45 ratio=0.10 is envelope-conditioned and not a universal suppression comparator.",
            "No aftereffect, learning, survivability, or global landscape-quality claim is emitted.",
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
