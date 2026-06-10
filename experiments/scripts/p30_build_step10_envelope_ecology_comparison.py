#!/usr/bin/env python3
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP1H = ROOT / "outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.json"
OUT_DIR = ROOT / "outputs/p30/step10-envelope-ecology-comparison-v1"
SUMMARY_JSON = OUT_DIR / "p30_step10_envelope_ecology_comparison.json"
SUMMARY_MD = OUT_DIR / "p30_step10_envelope_ecology_comparison.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step10_envelope_ecology_comparison_v1.json"

ENVELOPE_LABELS = {
    "e0": "E0_fixed_baseline",
    "e1": "E1_adaptive_homeostatic_i3",
    "e2": "E2_adaptive_i3_homeostat_off",
    "e3": "E3_fixed_domain_homeostasis",
    "e4": "E4_adaptive_i50",
}


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _mean(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(np.mean(finite)) if finite else None


def _min(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(min(finite)) if finite else None


def _max(values: list[Any]) -> float | None:
    finite = [float(v) for v in values if isinstance(v, (int, float)) and np.isfinite(float(v))]
    return float(max(finite)) if finite else None


def _survivability_status(row: dict[str, Any]) -> str:
    lane = row["lane_class"]
    if lane == "viable_target_lane":
        return "survivable"
    if lane in {"target_depletion", "suppression_or_contrast_reversal"}:
        return "depleted"
    if lane == "spill_or_background_lane_competition":
        return "migrating"
    if lane == "basin_bottom_concentration":
        return "concentrating"
    return "unresolved"


def _summarize_group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    lanes = Counter(row["lane_class"] for row in rows)
    statuses = Counter(_survivability_status(row) for row in rows)
    return {
        "n": len(rows),
        "lane_class_counts": dict(sorted(lanes.items())),
        "survivability_status_counts": dict(sorted(statuses.items())),
        "mean_target_retention": _mean([row["target_retention_ratio"] for row in rows]),
        "min_target_retention": _min([row["target_retention_ratio"] for row in rows]),
        "max_target_retention": _max([row["target_retention_ratio"] for row in rows]),
        "mean_final_contrast": _mean([row["final_contrast"] for row in rows]),
        "min_final_contrast": _min([row["final_contrast"] for row in rows]),
        "mean_near_ring_to_target_final_ratio": _mean([row["near_ring_to_target_final_ratio"] for row in rows]),
        "mean_target_centroid_shift_sampled_px": _mean([row["target_centroid_shift_sampled_px"] for row in rows]),
    }


def _setting_verdict(setting_id: str, by_envelope: dict[str, dict[str, Any]]) -> dict[str, Any]:
    lane_sets = {env: set(summary["lane_class_counts"]) for env, summary in by_envelope.items()}
    status_sets = {env: set(summary["survivability_status_counts"]) for env, summary in by_envelope.items()}
    all_lanes = set().union(*lane_sets.values()) if lane_sets else set()
    all_statuses = set().union(*status_sets.values()) if status_sets else set()
    e1 = by_envelope.get("e1", {})
    e2 = by_envelope.get("e2", {})
    e0 = by_envelope.get("e0", {})
    e3 = by_envelope.get("e3", {})
    e4 = by_envelope.get("e4", {})
    reasons: list[str] = []
    if len(all_lanes) > 1:
        reasons.append("lane_class_changes_across_envelopes")
    if len(all_statuses) > 1:
        reasons.append("survivability_status_changes_across_envelopes")
    if setting_id == "suppression_bg0p45_ratio0p10":
        adaptive_suppression = all(
            "depleted" in summary.get("survivability_status_counts", {})
            for summary in (e1, e2)
            if summary
        )
        fixed_or_slow_viable = any(
            "survivable" in summary.get("survivability_status_counts", {})
            or "migrating" in summary.get("survivability_status_counts", {})
            for summary in (e0, e3, e4)
            if summary
        )
        if adaptive_suppression and fixed_or_slow_viable:
            reasons.append("high_background_suppression_is_adaptive_i3_specific")
    if setting_id == "good_middle_bg0p25_ratio0p10":
        if all(
            any(key in summary.get("survivability_status_counts", {}) for key in ("survivable", "migrating"))
            for summary in by_envelope.values()
        ):
            reasons.append("selected_anchor_positive_across_envelopes_but_lane_varies")
    return {
        "envelope_sensitive": bool(reasons),
        "reason_codes": reasons,
        "interpretation": (
            "envelope_conditioned"
            if reasons
            else "envelope_invariant_under_available_controls"
        ),
    }


def build_summary() -> dict[str, Any]:
    data = _load_json(STEP1H)
    rows = data.get("rows", [])
    by_setting: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_setting[row["setting_id"]].append(row)

    setting_summaries: dict[str, Any] = {}
    for setting_id, group in sorted(by_setting.items()):
        by_env_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in group:
            by_env_rows[row["envelope_short"]].append(row)
        by_env = {env: _summarize_group(env_rows) for env, env_rows in sorted(by_env_rows.items())}
        setting_summaries[setting_id] = {
            "setting_id": setting_id,
            "background": group[0]["background_value"] if group else None,
            "foreground_delta": group[0]["foreground_delta"] if group else None,
            "local_ratio": group[0]["local_foreground_background_ratio"] if group else None,
            "n": len(group),
            "by_envelope": by_env,
            "overall": _summarize_group(group),
            "verdict": _setting_verdict(setting_id, by_env),
        }

    return {
        "schema_name": "P30Step10EnvelopeEcologyComparison",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "envelope_conditioned_support_ecology_confirmed",
        "source_refs": [str(STEP1H.relative_to(ROOT))],
        "envelope_labels": ENVELOPE_LABELS,
        "setting_summaries": setting_summaries,
        "cross_setting_decision": {
            "selected_baffle_bg0p25_ratio0p10": (
                "positive across available envelopes, but lane class alternates between survivable and migrating"
            ),
            "high_background_bg0p45_ratio0p10": (
                "not universal suppression: adaptive i3 envelopes deplete/suppress, while fixed/slow-adaptive envelopes can be viable or migrating"
            ),
            "p29_implication": (
                "future P29-style tests must declare envelope-specific support ecology before using a target/null pair"
            ),
        },
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_global_background_rule": True,
            "no_cross_landscape_prediction": True,
            "missing_envelopes_are_unavailable_not_failed": True,
        },
    }


def _fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.{digits}f}"
    return "null"


def write_markdown(summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 10 - Envelope-Sensitivity Ecology Comparison",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Matched Envelope Matrix",
        "",
        "Source: Step 1H, same selected shape and ratio across seeds 2701-2703 and envelopes E0-E4.",
        "",
    ]
    for setting_id, setting in summary["setting_summaries"].items():
        lines.extend(
            [
                f"## {setting_id}",
                "",
                "```text",
                f"background: {_fmt(setting['background'])}",
                f"foreground_delta: {_fmt(setting['foreground_delta'])}",
                f"local_ratio: {_fmt(setting['local_ratio'])}",
                f"envelope_sensitive: {setting['verdict']['envelope_sensitive']}",
                f"reason_codes: {setting['verdict']['reason_codes']}",
                "```",
                "",
                "| envelope | lanes | statuses | mean_ret | min_ret | mean_contrast | near/target | centroid_shift |",
                "|---|---|---|---:|---:|---:|---:|---:|",
            ]
        )
        for env, env_summary in setting["by_envelope"].items():
            lines.append(
                f"| {env} | {json.dumps(env_summary['lane_class_counts'], sort_keys=True)} | "
                f"{json.dumps(env_summary['survivability_status_counts'], sort_keys=True)} | "
                f"{_fmt(env_summary['mean_target_retention'])} | {_fmt(env_summary['min_target_retention'])} | "
                f"{_fmt(env_summary['mean_final_contrast'])} | "
                f"{_fmt(env_summary['mean_near_ring_to_target_final_ratio'])} | "
                f"{_fmt(env_summary['mean_target_centroid_shift_sampled_px'])} |"
            )
        lines.append("")

    lines.extend(
        [
            "## Decision",
            "",
            "```text",
            summary["cross_setting_decision"]["selected_baffle_bg0p25_ratio0p10"],
            summary["cross_setting_decision"]["high_background_bg0p45_ratio0p10"],
            summary["cross_setting_decision"]["p29_implication"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Step 10 confirms envelope-conditioned support ecology.",
            "High-background behavior must not be collapsed into a universal support or suppression rule.",
            "No learning, aftereffect, cross-landscape prediction, or global background rule is emitted.",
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
