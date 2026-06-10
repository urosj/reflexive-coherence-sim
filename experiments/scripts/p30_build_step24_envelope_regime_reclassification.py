#!/usr/bin/env python3
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP10 = ROOT / "experiments/configs/p30_step10_envelope_ecology_comparison_v1.json"
STEP14 = ROOT / "experiments/configs/p30_step14_condition_specific_rescue_mechanism_audit_v1.json"
STEP22 = ROOT / "experiments/configs/p30_step22_carrier_compatible_stimulation_validation_v1.json"
STEP23 = ROOT / "experiments/configs/p30_step23_carrier_specificity_placement_null_audit_v1.json"
OUT_DIR = ROOT / "outputs/p30/step24-envelope-regime-reclassification-v1"
SUMMARY_JSON = OUT_DIR / "p30_step24_envelope_regime_reclassification_summary.json"
SUMMARY_MD = OUT_DIR / "p30_step24_envelope_regime_reclassification_summary.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step24_envelope_regime_reclassification_v1.json"

REGIME_BY_ENVELOPE = {
    "e0": "fixed_control",
    "e1": "adaptive_fast_stress",
    "e2": "adaptive_fast_stress",
    "e3": "fixed_control",
    "e4": "adaptive_slow_design",
}

REGIME_POLICY = {
    "adaptive_slow_design": {
        "envelopes": ["e4"],
        "meaning": "Primary design/search regime. Adaptive but slow-paced enough to test survivable coherence ecologies.",
        "claim_use": "Landscape design candidates should be scoped here before being stress-tested.",
    },
    "adaptive_fast_stress": {
        "envelopes": ["e1", "e2"],
        "meaning": "Fast adaptive i3 pressure. Use as a stress test, not as the default design regime.",
        "claim_use": "Failure here does not necessarily invalidate a landscape; success here is stronger stress evidence.",
    },
    "fixed_control": {
        "envelopes": ["e0", "e3"],
        "meaning": "Fixed-domain baseline/control dynamics, with and without homeostatic coupling.",
        "claim_use": "Useful for separating geometry behavior from adaptive runtime pressure; not equivalent to adaptive PDE-RC use.",
    },
}


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _weighted_mean(items: list[tuple[float | None, int]]) -> float | None:
    weighted = [(float(value), int(n)) for value, n in items if value is not None and np.isfinite(float(value)) and int(n) > 0]
    if not weighted:
        return None
    total_n = sum(n for _, n in weighted)
    return float(sum(value * n for value, n in weighted) / total_n)


def _sum_counts(items: list[dict[str, int]]) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for item in items:
        counts.update({str(key): int(value) for key, value in item.items()})
    return dict(sorted(counts.items()))


def _regime_summary_from_step10(step10: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    settings = step10.get("setting_summaries", {})
    for setting_id, setting in settings.items():
        by_regime: dict[str, Any] = {}
        by_envelope = setting.get("by_envelope", {})
        for regime, policy in REGIME_POLICY.items():
            env_summaries = [
                by_envelope[env]
                for env in policy["envelopes"]
                if env in by_envelope
            ]
            n = sum(int(item.get("n", 0)) for item in env_summaries)
            by_regime[regime] = {
                "n": n,
                "envelopes": [env for env in policy["envelopes"] if env in by_envelope],
                "lane_class_counts": _sum_counts([item.get("lane_class_counts", {}) for item in env_summaries]),
                "survivability_status_counts": _sum_counts([item.get("survivability_status_counts", {}) for item in env_summaries]),
                "mean_target_retention": _weighted_mean([(item.get("mean_target_retention"), item.get("n", 0)) for item in env_summaries]),
                "mean_final_contrast": _weighted_mean([(item.get("mean_final_contrast"), item.get("n", 0)) for item in env_summaries]),
                "mean_near_ring_to_target_final_ratio": _weighted_mean(
                    [(item.get("mean_near_ring_to_target_final_ratio"), item.get("n", 0)) for item in env_summaries]
                ),
            }
        result[setting_id] = {
            "setting_id": setting_id,
            "regime_summaries": by_regime,
            "previous_verdict": setting.get("verdict", {}),
        }
    return result


def _regime_summary_from_step14(step14: dict[str, Any]) -> dict[str, Any]:
    rows = [row for row in step14.get("rows", []) if isinstance(row, dict)]
    by_regime: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        regime = REGIME_BY_ENVELOPE.get(str(row.get("envelope_short")))
        if regime:
            by_regime[regime].append(row)
    result: dict[str, Any] = {}
    for regime in REGIME_POLICY:
        selected = by_regime.get(regime, [])
        target_deltas = [
            float(row["target_final_delta"])
            for row in selected
            if isinstance(row.get("target_final_delta"), (int, float)) and np.isfinite(float(row["target_final_delta"]))
        ]
        result[regime] = {
            "n": len(selected),
            "case_class_counts": dict(sorted(Counter(str(row.get("case_class")) for row in selected).items())),
            "mechanism_class_counts": dict(sorted(Counter(str(row.get("mechanism_class")) for row in selected).items())),
            "mean_target_final_delta": float(np.mean(target_deltas)) if target_deltas else None,
            "positive_target_delta_count": sum(1 for value in target_deltas if value > 0.0),
        }
    return result


def _carrier_evidence(step22: dict[str, Any], step23: dict[str, Any]) -> dict[str, Any]:
    return {
        "regime": "adaptive_fast_stress",
        "reason": "Steps 22 and 23 use E1 adaptive/homeostatic i3 replay harness rows.",
        "step22": {
            "verdict": step22.get("verdict"),
            "by_profile": step22.get("by_profile", {}),
            "status": "complete" if step22 else "unavailable",
        },
        "step23": {
            "verdict": step23.get("verdict"),
            "by_profile": step23.get("by_profile", {}),
            "status": "partial_seed2702_only" if step23 and len(step23.get("rows", [])) == 12 else ("complete" if step23 else "unavailable"),
        },
        "interpretation": (
            "Carrier-compatible stimulation evidence is currently stress-regime evidence. "
            "It should not be silently promoted to slow-adaptive design readiness until repeated under E4 or a declared design envelope."
        ),
    }


def build_summary() -> dict[str, Any]:
    step10 = _load_json(STEP10)
    step14 = _load_json(STEP14)
    step22 = _load_json(STEP22)
    step23 = _load_json(STEP23)
    return {
        "schema_name": "P30Step24EnvelopeRegimeReclassification",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "envelope_regime_reclassification_required_and_applied",
        "why_step24_exists": (
            "P28 and P30 show that runtime envelope is a first-order driver. "
            "Step 24 reclassifies existing P30 evidence by envelope regime instead of mixing fixed, fast-adaptive, and slow-adaptive rows."
        ),
        "regime_policy": REGIME_POLICY,
        "envelope_to_regime": REGIME_BY_ENVELOPE,
        "step10_regime_reclassification": _regime_summary_from_step10(step10),
        "step14_regime_reclassification": _regime_summary_from_step14(step14),
        "carrier_compatible_evidence": _carrier_evidence(step22, step23),
        "classification_rules": {
            "no_cross_regime_landscape_quality_score": True,
            "slow_adaptive_is_primary_design_regime": True,
            "fast_adaptive_is_stress_test": True,
            "fixed_envelopes_are_controls_not_adaptive_equivalents": True,
            "e1_only_results_are_stress_regime_results": True,
            "missing_regime_replication_is_unavailable_not_failed": True,
        },
        "source_refs": [
            str(STEP10.relative_to(ROOT)),
            str(STEP14.relative_to(ROOT)),
            str(STEP22.relative_to(ROOT)),
            str(STEP23.relative_to(ROOT)),
        ],
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_global_landscape_quality_score": True,
            "no_cross_regime_promotion": True,
            "no_p29_readiness_claim": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def write_summary(summary: dict[str, Any]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 24 - Envelope-Regime Reclassification",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Why This Step Exists",
        "",
        summary["why_step24_exists"],
        "",
        "## Regime Policy",
        "",
        "| regime | envelopes | role |",
        "|---|---|---|",
    ]
    for regime, policy in summary["regime_policy"].items():
        lines.append(f"| {regime} | {', '.join(policy['envelopes'])} | {policy['meaning']} |")
    lines.extend(
        [
            "",
            "## Step 10 Reclassified By Regime",
            "",
            "The `good_middle_bg0p25_ratio0p10` setting remains the primary calibration anchor. "
            "The `suppression_bg0p45_ratio0p10` setting is an envelope-sensitive comparator, not the main result.",
            "",
            "| setting | regime | rows | lane classes | status classes | mean target retention | mean contrast |",
            "|---|---|---:|---|---|---:|---:|",
        ]
    )
    setting_order = [
        "good_middle_bg0p25_ratio0p10",
        "suppression_bg0p45_ratio0p10",
    ]
    for setting_id in setting_order:
        setting = summary["step10_regime_reclassification"].get(setting_id)
        if not setting:
            continue
        for regime, item in setting["regime_summaries"].items():
            lines.append(
                f"| {setting_id} | {regime} | {item['n']} | "
                f"{json.dumps(item['lane_class_counts'], sort_keys=True)} | "
                f"{json.dumps(item['survivability_status_counts'], sort_keys=True)} | "
                f"{_fmt(item['mean_target_retention'])} | {_fmt(item['mean_final_contrast'])} |"
            )
    lines.extend(
        [
            "",
            "## Step 14 Rescue Mechanism Reclassified By Regime",
            "",
            "| regime | rows | case classes | mechanism classes | mean target delta | positive target deltas |",
            "|---|---:|---|---|---:|---:|",
        ]
    )
    for regime, item in summary["step14_regime_reclassification"].items():
        lines.append(
            f"| {regime} | {item['n']} | {json.dumps(item['case_class_counts'], sort_keys=True)} | "
            f"{json.dumps(item['mechanism_class_counts'], sort_keys=True)} | "
            f"{_fmt(item['mean_target_final_delta'])} | {item['positive_target_delta_count']} |"
        )
    carrier = summary["carrier_compatible_evidence"]
    lines.extend(
        [
            "",
            "## Carrier-Compatible Evidence",
            "",
            "```text",
            f"regime: {carrier['regime']}",
            f"step22: {carrier['step22']['status']} / {carrier['step22']['verdict']}",
            f"step23: {carrier['step23']['status']} / {carrier['step23']['verdict']}",
            "```",
            "",
            carrier["interpretation"],
            "",
            "## Boundary",
            "",
            "```text",
            "No cross-regime landscape-quality score.",
            "No P29 readiness claim.",
            "E1-only results are stress-regime evidence unless rerun under the declared design envelope.",
            "```",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    write_summary(build_summary())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
