#!/usr/bin/env python3
"""P23/P1f-b reinforcement growth-regime classifier.

Consumes P1f-a observable trajectories and emits diagnostic-only growth-regime
classification rows with explicit disruption/competition handling.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Any

import numpy as np

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_jsonl,
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p23_p1f_reinforcement_regime_summary_v1"
ROWS_SCHEMA_ID = "p23_p1f_reinforcement_regime_rows_v1"
RUNNER_POLICY_ID = "p23_p1f_b_reinforcement_regime_classifier_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S225-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r1"
DEFAULT_P1FA_ROOT = "outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_REGIME_CLASSES = {
    "insufficient_data",
    "flat_or_none",
    "monotone_increasing",
    "monotone_saturating",
    "slow_fast_slow_candidate",
    "thresholded_transition",
    "nonmonotone_competitive",
    "reversal_or_decay",
    "split_disrupted",
    "ambiguous_mixed",
}

OBS_FIELDS = [
    "reinforce_barrier_depth_obs",
    "reinforce_separator_depth_obs",
    "reinforce_escape_cost_obs",
    "reinforce_curvature_obs",
    "reinforce_softmode_margin_obs",
    "reinforce_basin_sharpness_obs",
    "reinforce_basin_area_obs",
    "reinforce_support_area_obs",
    "reinforce_subbasin_area_obs",
    "reinforce_area_ratio_obs",
    "reinforce_outside_depletion_obs",
    "reinforce_neighbor_contrast_obs",
    "reinforce_flux_supply_margin_obs",
    "reinforce_topology_complexity_obs",
    "reinforce_channel_routing_obs",
    "reinforce_enclosure_strength_obs",
]


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1fa-root", default=DEFAULT_P1FA_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument("--compare-summary-path", default="")
    ap.add_argument("--smoothing-window", type=int, default=9)
    ap.add_argument("--min-points", type=int, default=12)
    ap.add_argument("--flat-epsilon", type=float, default=1e-5)
    ap.add_argument("--derivative-epsilon", type=float, default=1e-6)
    ap.add_argument("--jump-ratio-threshold", type=float, default=3.0)
    ap.add_argument("--oscillation-threshold", type=float, default=0.30)
    ap.add_argument("--split-disruption-ratio", type=float, default=4.0)
    ap.add_argument("--panel-disruption-share-threshold", type=float, default=0.45)
    ap.add_argument("--panel-top-share-margin-threshold", type=float, default=0.10)
    ap.add_argument(
        "--allow-upstream-nongreen",
        action="store_true",
        help="Allow execution when upstream P1f-a summary is non-green (diagnostic mode).",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1f-b Reinforcement Regime Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- case_count: `{payload['counts']['case_count']}`",
        f"- all_pass: `{payload['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in payload["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        if v is None:
            return float(default)
        return float(v)
    except (TypeError, ValueError):
        return float(default)


def _moving_average(values: np.ndarray, window: int) -> np.ndarray:
    w = max(1, int(window))
    if w <= 1 or values.size <= 1:
        return values.copy()
    kernel = np.ones(w, dtype=float) / float(w)
    # same-length deterministic edge handling
    return np.convolve(values, kernel, mode="same")


def _sign_change_ratio(dy: np.ndarray, eps: float) -> float:
    if dy.size <= 1:
        return 0.0
    signs = np.zeros_like(dy, dtype=int)
    signs[dy > eps] = 1
    signs[dy < -eps] = -1
    changes = 0
    denom = 0
    prev = 0
    for s in signs:
        if s == 0:
            continue
        if prev != 0:
            denom += 1
            if s != prev:
                changes += 1
        prev = s
    return float(changes / max(denom, 1))


def _classify_regime(
    *,
    steps: np.ndarray,
    values: np.ndarray,
    split_steps: list[int],
    topology_complexity_mean: float,
    args: argparse.Namespace,
) -> tuple[str, dict[str, Any]]:
    n = int(values.size)
    if n < max(3, int(args.min_points)):
        return "insufficient_data", {
            "net_change": 0.0,
            "range": 0.0,
            "monotonicity_score": 0.0,
            "saturation_score": 0.0,
            "disruption_score": 0.0,
            "competition_score": 0.0,
            "inflection_steps": [],
            "candidate_s_curve_support": False,
        }

    smooth = _moving_average(values, int(args.smoothing_window))
    dy = np.gradient(smooth, steps)
    d2 = np.gradient(dy, steps)

    rng = float(np.max(smooth) - np.min(smooth))
    net = float(smooth[-1] - smooth[0])
    dy_abs = np.abs(dy)
    max_abs_dy = float(np.max(dy_abs))
    mean_abs_dy = float(np.mean(dy_abs))
    late_span = max(3, n // 5)
    early_span = max(3, n // 5)
    mid_lo = max(0, n // 3)
    mid_hi = min(n, (2 * n) // 3)
    mid_abs = float(np.mean(dy_abs[mid_lo:mid_hi])) if mid_hi > mid_lo else mean_abs_dy
    early_abs = float(np.mean(dy_abs[:early_span]))
    late_abs = float(np.mean(dy_abs[-late_span:]))

    up_ratio = float(np.mean(dy >= -float(args.derivative_epsilon)))
    down_ratio = float(np.mean(dy <= float(args.derivative_epsilon)))
    monotonicity = max(up_ratio, down_ratio)
    saturation = float(1.0 - min(1.0, late_abs / max(max_abs_dy, 1e-12)))
    oscillation = _sign_change_ratio(dy, float(args.derivative_epsilon))

    baseline_rate = abs(net) / max(float(steps[-1] - steps[0]), 1.0)
    jump_ratio = float(max_abs_dy / max(baseline_rate, 1e-12))

    inflection_steps: list[int] = []
    for i in range(1, d2.size):
        if d2[i - 1] == 0.0:
            continue
        if d2[i] == 0.0:
            continue
        if (d2[i - 1] > 0.0 and d2[i] < 0.0) or (d2[i - 1] < 0.0 and d2[i] > 0.0):
            inflection_steps.append(int(steps[i]))
    inflection_steps = sorted(set(inflection_steps))

    split_disruption = False
    if split_steps:
        med = float(np.median(dy_abs))
        if med <= 0.0:
            med = max(1e-12, mean_abs_dy)
        split_disruption = bool(max_abs_dy >= float(args.split_disruption_ratio) * med and oscillation > 0.10)

    candidate_s_curve = bool(
        net > float(args.flat_epsilon)
        and early_abs > 0.0
        and mid_abs >= 1.4 * max(early_abs, 1e-12)
        and mid_abs >= 1.4 * max(late_abs, 1e-12)
        and late_abs <= 0.7 * max(mid_abs, 1e-12)
        and saturation >= 0.35
        and len(inflection_steps) > 0
    )

    if rng < float(args.flat_epsilon):
        regime = "flat_or_none"
    elif split_disruption:
        regime = "split_disrupted"
    elif candidate_s_curve:
        regime = "slow_fast_slow_candidate"
    elif net > float(args.flat_epsilon) and up_ratio >= 0.9 and saturation >= 0.70:
        regime = "monotone_saturating"
    elif net > float(args.flat_epsilon) and up_ratio >= 0.9:
        regime = "monotone_increasing"
    elif net < -float(args.flat_epsilon) and down_ratio >= 0.9:
        regime = "reversal_or_decay"
    elif jump_ratio >= float(args.jump_ratio_threshold) and net > float(args.flat_epsilon):
        regime = "thresholded_transition"
    elif oscillation >= float(args.oscillation_threshold) or topology_complexity_mean >= 4.0:
        regime = "nonmonotone_competitive"
    else:
        regime = "ambiguous_mixed"

    disruption_score = float(min(1.0, (jump_ratio / max(float(args.jump_ratio_threshold), 1e-12))))
    competition_score = float(min(1.0, oscillation + 0.1 * topology_complexity_mean))

    return regime, {
        "net_change": float(net),
        "range": float(rng),
        "monotonicity_score": float(monotonicity),
        "saturation_score": float(saturation),
        "disruption_score": float(disruption_score),
        "competition_score": float(competition_score),
        "inflection_steps": inflection_steps,
        "candidate_s_curve_support": bool(candidate_s_curve),
    }


def _panel_agreement(
    regimes: dict[str, str],
    *,
    disruption_share_threshold: float,
    top_share_margin_threshold: float,
) -> dict[str, Any]:
    if not regimes:
        return {
            "status": "empty",
            "note": "no_observable_rows",
            "candidate_s_curve_supported_observables": [],
            "candidate_s_curve_unsupported_observables": [],
            "regime_counts": {},
            "disruption_share": 0.0,
            "top_regime": "",
            "top_regime_share": 0.0,
            "top_regime_share_margin": 0.0,
            "split_regime_share_margin": 0.0,
        }
    values = list(regimes.values())
    total = max(len(values), 1)
    unique = sorted(set(values))
    regime_counts: dict[str, int] = {}
    for value in values:
        regime_counts[value] = int(regime_counts.get(value, 0) + 1)
    counts_sorted = sorted(regime_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    top_regime, top_count = counts_sorted[0]
    second_count = counts_sorted[1][1] if len(counts_sorted) > 1 else 0
    top_share = float(top_count / total)
    top_margin = float(top_share - (second_count / total))
    split_count = int(regime_counts.get("split_disrupted", 0))
    split_share = float(split_count / total)
    split_other_max_count = max((c for r, c in regime_counts.items() if r != "split_disrupted"), default=0)
    split_margin = float(split_share - (split_other_max_count / total))
    s_like_supported = sorted([k for k, v in regimes.items() if v == "slow_fast_slow_candidate"])
    s_like_unsupported = sorted([k for k, v in regimes.items() if v != "slow_fast_slow_candidate"])
    status = "mixed"
    note = "multi_regime_panel_mixture"
    if len(unique) == 1:
        status = "all_agree"
        note = f"all_observables::{unique[0]}"
    elif split_count > 0:
        split_is_top = split_count >= split_other_max_count
        split_is_dominant = bool(
            split_is_top
            and split_share >= float(disruption_share_threshold)
            and split_margin >= float(top_share_margin_threshold)
        )
        if split_is_dominant:
            status = "disruption_dominant"
            note = "split_disrupted_share_margin_threshold_pass"
        else:
            status = "mixed_with_disruption"
            note = "split_disrupted_present_below_dominance_thresholds"
    elif "nonmonotone_competitive" in unique:
        status = "competitive_mixed"
        note = "competitive_regime_present_in_panel"

    return {
        "status": status,
        "note": note,
        "candidate_s_curve_supported_observables": s_like_supported,
        "candidate_s_curve_unsupported_observables": s_like_unsupported,
        "regime_counts": {k: int(v) for k, v in sorted(regime_counts.items())},
        "disruption_share": float(split_share),
        "top_regime": str(top_regime),
        "top_regime_share": float(top_share),
        "top_regime_share_margin": float(top_margin),
        "split_regime_share_margin": float(split_margin),
    }


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P1f-b")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1fa_root = resolve_from_root(args.p1fa_root)
    p1fa_summary_path = p1fa_root / "reports" / "p23_p1f_reinforcement_observer_summary_v1.json"
    p1fa_rows_path = p1fa_root / "reports" / "p23_p1f_reinforcement_observer_rows_v1.json"
    if not p1fa_summary_path.exists() or not p1fa_rows_path.exists():
        raise FileNotFoundError("Missing P1f-a artifacts")

    p1fa_summary = read_json(p1fa_summary_path)
    if (not bool(args.allow_upstream_nongreen)) and bool((p1fa_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1f-a summary not green")
    p1fa_rows_payload = read_json(p1fa_rows_path)
    p1fa_rows = p1fa_rows_payload.get("rows") or []
    if not isinstance(p1fa_rows, list) or not p1fa_rows:
        raise ValueError("P1f-a rows missing/empty")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    pids = (read_json(policy_ids_path).get("p23_policy_ids") or {})
    policy_bundle = read_json(policy_bundle_path)

    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in p1fa_rows:
        row_id = str(row.get("row_id") or "")
        obj_id = str(row.get("reinforcement_object_id") or "")
        if not row_id or not obj_id:
            continue
        grouped.setdefault((row_id, obj_id), []).append(row)

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for (row_id, obj_id) in sorted(grouped.keys()):
        series_rows = sorted(grouped[(row_id, obj_id)], key=lambda r: int(r.get("step") or 0))
        if not series_rows:
            continue
        first = series_rows[0]
        steps = np.asarray([int(r.get("step") or 0) for r in series_rows], dtype=float)
        split_steps = [int(r.get("step") or 0) for r in series_rows if str(r.get("appendix_c_split_status") or "none") == "split_executed"]
        panel_regimes: dict[str, str] = {}

        for obs_name in OBS_FIELDS:
            vals = np.asarray([_safe_float(r.get(obs_name), 0.0) for r in series_rows], dtype=float)
            topo_complexity_mean = float(
                np.mean([_safe_float(r.get("reinforce_topology_complexity_obs"), 0.0) for r in series_rows])
            )
            regime, metrics = _classify_regime(
                steps=steps,
                values=vals,
                split_steps=split_steps,
                topology_complexity_mean=topo_complexity_mean,
                args=args,
            )
            panel_regimes[obs_name] = regime

            out_rows.append(
                {
                    "schema_id": "p23_p1f_reinforcement_regime_row_v1",
                    "row_id": row_id,
                    "cell": str(first.get("cell") or ""),
                    "mode": str(first.get("mode") or ""),
                    "adapt_interval": first.get("adapt_interval"),
                    "authoritative_case": bool(first.get("authoritative_case")),
                    "probe_case": bool(first.get("probe_case")),
                    "reinforcement_object_kind": str(first.get("reinforcement_object_kind") or ""),
                    "reinforcement_object_id": obj_id,
                    "taxonomy_shape_class": str(first.get("taxonomy_shape_class") or ""),
                    "observable_name": obs_name,
                    "regime_class": regime,
                    "step_start": int(steps[0]),
                    "step_end": int(steps[-1]),
                    "sample_count": int(vals.size),
                    "split_steps": split_steps,
                    "derived_metrics": metrics,
                    "reinforcement_regime_disrupted_by_split": bool(regime == "split_disrupted"),
                    "reinforcement_regime_disrupted_by_degeneracy": bool(
                        regime in {"split_disrupted", "ambiguous_mixed"}
                        and float(metrics.get("disruption_score") or 0.0) >= 0.8
                    ),
                    "reinforcement_regime_competitive_multicenter": bool(
                        regime == "nonmonotone_competitive"
                    ),
                    "reinforcement_regime_topology_reorganization": bool(
                        regime in {"nonmonotone_competitive", "thresholded_transition"}
                    ),
                    "non_certifying_regime_only": True,
                    "policy_ids": {
                        "p23_reinforcement_regime_classifier_policy_id": str(
                            pids.get("p23_reinforcement_regime_classifier_policy_id")
                            or "p23_reinforcement_regime_classifier_policy_v1"
                        ),
                        "p23_reinforcement_inflection_policy_id": str(
                            pids.get("p23_reinforcement_inflection_policy_id")
                            or "p23_reinforcement_inflection_policy_v1"
                        ),
                        "p23_reinforcement_regime_enum_policy_id": str(
                            pids.get("p23_reinforcement_regime_enum_policy_id")
                            or "p23_reinforcement_regime_enum_policy_v1"
                        ),
                        "p23_reinforcement_disagreement_policy_id": str(
                            pids.get("p23_reinforcement_disagreement_policy_id")
                            or "p23_reinforcement_disagreement_policy_v1"
                        ),
                        "p23_reinforcement_smoothing_policy_id": str(
                            pids.get("p23_reinforcement_smoothing_policy_id")
                            or "p23_reinforcement_smoothing_policy_v1"
                        ),
                        "p23_reinforcement_derivative_policy_id": str(
                            pids.get("p23_reinforcement_derivative_policy_id")
                            or "p23_reinforcement_derivative_policy_v1"
                        ),
                    },
                    "detector_contract_scope": "explore_only_non_certifying",
                }
            )

        panel_info = _panel_agreement(
            panel_regimes,
            disruption_share_threshold=float(args.panel_disruption_share_threshold),
            top_share_margin_threshold=float(args.panel_top_share_margin_threshold),
        )
        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(first.get("cell") or ""),
                "mode": str(first.get("mode") or ""),
                "adapt_interval": first.get("adapt_interval"),
                "reinforcement_object_id": obj_id,
                "reinforcement_object_kind": str(first.get("reinforcement_object_kind") or ""),
                "panel_regime_counts": dict(panel_info["regime_counts"]),
                "reinforcement_panel_agreement_status": str(panel_info["status"]),
                "reinforcement_panel_disagreement_note": str(panel_info["note"]),
                "candidate_s_curve_supported_observables": list(
                    panel_info["candidate_s_curve_supported_observables"]
                ),
                "candidate_s_curve_unsupported_observables": list(
                    panel_info["candidate_s_curve_unsupported_observables"]
                ),
                "disruption_share": float(panel_info["disruption_share"]),
                "top_regime": str(panel_info["top_regime"]),
                "top_regime_share": float(panel_info["top_regime_share"]),
                "top_regime_share_margin": float(panel_info["top_regime_share_margin"]),
                "split_regime_share_margin": float(panel_info["split_regime_share_margin"]),
            }
        )

    out_rows.sort(
        key=lambda r: (
            str(r["row_id"]),
            str(r["reinforcement_object_id"]),
            str(r["observable_name"]),
        )
    )
    case_summaries.sort(key=lambda r: (str(r["row_id"]), str(r["reinforcement_object_id"])))

    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]
    envelope_summary: dict[str, Any] = {
        env: {"row_count": 0, "authoritative_row_count": 0, "probe_row_count": 0}
        for env in expected_envelopes
    }
    for row in out_rows:
        adapt = int(row.get("adapt_interval") or 0)
        env = "domain_adapt_interval_3" if adapt == 3 else "domain_adapt_interval_50"
        envelope_summary.setdefault(env, {"row_count": 0, "authoritative_row_count": 0, "probe_row_count": 0})
        envelope_summary[env]["row_count"] += 1
        if bool(row.get("authoritative_case")):
            envelope_summary[env]["authoritative_row_count"] += 1
        if bool(row.get("probe_case")):
            envelope_summary[env]["probe_row_count"] += 1

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "reinforcement_object_id": r["reinforcement_object_id"],
                "observable_name": r["observable_name"],
                "regime_class": r["regime_class"],
                "derived_metrics": r["derived_metrics"],
            }
            for r in out_rows
        ]
    )
    case_digest = canonical_hash(case_summaries)

    compare_pass = None
    if args.compare_summary_path:
        prev = read_json(resolve_from_root(args.compare_summary_path))
        compare_pass = (
            str(prev.get("rows_digest") or "") == rows_digest
            and str(prev.get("case_summaries_digest") or "") == case_digest
        )

    checks: dict[str, Any] = {
        "p1fa_all_pass": bool((p1fa_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(out_rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "regime_enum_closed": all(str(r.get("regime_class") or "") in VALID_REGIME_CLASSES for r in out_rows),
        "derived_metrics_emitted": all(isinstance(r.get("derived_metrics"), dict) for r in out_rows),
        "disagreement_layer_emitted": all(
            str(c.get("reinforcement_panel_agreement_status") or "") != ""
            and str(c.get("reinforcement_panel_disagreement_note") or "") != ""
            for c in case_summaries
        ),
        "panel_dominance_metrics_emitted": all(
            isinstance(c.get("disruption_share"), float)
            and isinstance(c.get("top_regime_share_margin"), float)
            and isinstance(c.get("split_regime_share_margin"), float)
            for c in case_summaries
        ),
        "single_observable_certification_forbidden": all(bool(r.get("non_certifying_regime_only")) for r in out_rows),
        "split_competition_disruption_fields_emitted": all(
            isinstance(r.get("reinforcement_regime_disrupted_by_split"), bool)
            and isinstance(r.get("reinforcement_regime_disrupted_by_degeneracy"), bool)
            and isinstance(r.get("reinforcement_regime_competitive_multicenter"), bool)
            and isinstance(r.get("reinforcement_regime_topology_reorganization"), bool)
            for r in out_rows
        ),
        "policy_lineage_emitted": all(
            isinstance(r.get("policy_ids"), dict)
            and str((r.get("policy_ids") or {}).get("p23_reinforcement_regime_classifier_policy_id") or "") != ""
            and str((r.get("policy_ids") or {}).get("p23_reinforcement_regime_enum_policy_id") or "") != ""
            for r in out_rows
        ),
        "deterministic_row_order_stable": out_rows == sorted(
            out_rows,
            key=lambda r: (
                str(r["row_id"]),
                str(r["reinforcement_object_id"]),
                str(r["observable_name"]),
            ),
        ),
        "non_certifying_scope_enforced": all(
            str(r.get("detector_contract_scope") or "") == "explore_only_non_certifying" for r in out_rows
        ),
        "per_envelope_summary_present": all(env in envelope_summary for env in expected_envelopes),
    }
    if compare_pass is not None:
        checks["reinforcement_regime_rows_determinism_pass"] = bool(compare_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": out_rows,
    }
    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {"lane": "explore_only", "non_promotion": True, "phase": "p23_p1f_b_reinforcement_regime"},
        "inputs": {
            "p1fa_root": rel(p1fa_root),
            "p1fa_summary_path": rel(p1fa_summary_path),
            "p1fa_summary_sha256": sha256_path(p1fa_summary_path),
            "p1fa_rows_path": rel(p1fa_rows_path),
            "p1fa_rows_sha256": sha256_path(p1fa_rows_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "classifier_policy": {
            "smoothing_window": int(args.smoothing_window),
            "min_points": int(args.min_points),
            "flat_epsilon": float(args.flat_epsilon),
            "derivative_epsilon": float(args.derivative_epsilon),
            "jump_ratio_threshold": float(args.jump_ratio_threshold),
            "oscillation_threshold": float(args.oscillation_threshold),
            "split_disruption_ratio": float(args.split_disruption_ratio),
            "panel_disruption_share_threshold": float(args.panel_disruption_share_threshold),
            "panel_top_share_margin_threshold": float(args.panel_top_share_margin_threshold),
        },
        "counts": {"rows_count": len(out_rows), "case_count": len(case_summaries)},
        "regime_enum": sorted(VALID_REGIME_CLASSES),
        "expected_envelope_classes": expected_envelopes,
        "envelope_summary": envelope_summary,
        "case_summaries": case_summaries,
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }

    summary_json = reports / "p23_p1f_reinforcement_regime_summary_v1.json"
    summary_md = reports / "p23_p1f_reinforcement_regime_summary_v1.md"
    rows_json = reports / "p23_p1f_reinforcement_regime_rows_v1.json"
    rows_jsonl = reports / "p23_p1f_reinforcement_regime_rows_v1.jsonl"
    schema_json = reports / "p23_p1f_reinforcement_regime_schema_v1.json"

    schema_payload = {
        "schema_id": "p23_p1f_reinforcement_regime_schema_v1",
        "policy_id": RUNNER_POLICY_ID,
        "row_schema_id": "p23_p1f_reinforcement_regime_row_v1",
        "regime_enum": sorted(VALID_REGIME_CLASSES),
        "notes": "Diagnostic-only growth-regime classification over P1f-a observables.",
    }

    write_json(summary_json, summary_payload)
    write_text(summary_md, _summary_markdown(summary_payload))
    write_json(rows_json, rows_payload)
    write_jsonl(rows_jsonl, out_rows)
    write_json(schema_json, schema_payload)

    artifacts = [summary_json, summary_md, rows_json, rows_jsonl, schema_json]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {"lane": "explore_only", "non_promotion": True, "phase": "p23_p1f_b_reinforcement_regime"},
        "artifacts": [rel(p) for p in artifacts],
        "artifacts_sha256": {rel(p): sha256_path(p) for p in artifacts},
    }
    root_manifest = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest, root_manifest_payload)

    hash_paths = artifacts + [root_manifest]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json))


if __name__ == "__main__":
    main()
