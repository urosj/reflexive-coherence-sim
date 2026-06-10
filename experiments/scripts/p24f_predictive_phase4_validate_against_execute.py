#!/usr/bin/env python3
"""Validate 24G Phase-4 forecast predictions against realized B1 execute outcomes."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_FORECAST_JSON = (
    "outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/"
    "p24g_phase4_prepare_apply_forecast_v1.json"
)
DEFAULT_FORECAST_ROWS = (
    "outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r3/reports/"
    "p24g_phase4_prepare_apply_rows_v1.jsonl"
)
DEFAULT_EXEC_COMPARE_JSON = (
    "outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/"
    "p24f_b1_r1_a2_execute_compare_v1.json"
)
DEFAULT_OUT = "outputs/p22/S24g-phase4-validate-against-execute-2026-04-08-r1"


def _now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    d = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        raise ValueError(f"Expected object JSON: {path}")
    return d


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        if isinstance(row, dict):
            out.append(row)
    return out


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=False) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _lane_key_family(family: str, anchor: str, xi: str, z: str) -> str:
    return f"{str(family).strip().lower()}|{str(anchor).strip().lower()}|{str(xi).zfill(3)}|{str(z).zfill(3)}"


def _forecast_base_lane_key(row: dict[str, Any]) -> str:
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip()
    z = str(row.get("z") or "").strip()
    if fam and anc and xi and z:
        return _lane_key_family(family=fam, anchor=anc, xi=xi, z=z)
    lk = str(row.get("lane_key") or "").strip().lower()
    parts = [p for p in lk.split("|") if p]
    if len(parts) >= 4:
        return _lane_key_family(parts[0], parts[1], parts[2], parts[3])
    return lk


def _safe_float(v: Any) -> float:
    try:
        x = float(v)
    except Exception:
        return 0.0
    if math.isnan(x) or math.isinf(x):
        return 0.0
    return x


def _confusion_binary(y_true: np.ndarray, y_hat: np.ndarray) -> dict[str, int]:
    tp = int(np.sum((y_true == 1) & (y_hat == 1)))
    tn = int(np.sum((y_true == 0) & (y_hat == 0)))
    fp = int(np.sum((y_true == 0) & (y_hat == 1)))
    fn = int(np.sum((y_true == 1) & (y_hat == 0)))
    return {"tp": tp, "tn": tn, "fp": fp, "fn": fn}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--forecast-json", default=DEFAULT_FORECAST_JSON)
    ap.add_argument("--forecast-rows-jsonl", default=DEFAULT_FORECAST_ROWS)
    ap.add_argument("--execute-compare-json", default=DEFAULT_EXEC_COMPARE_JSON)
    ap.add_argument("--family-id", default="cell1")
    ap.add_argument("--k-values", default="4,6,8,12")
    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    forecast = _read_json((ROOT / args.forecast_json).resolve())
    forecast_rows = _read_jsonl((ROOT / args.forecast_rows_jsonl).resolve())
    execute_compare = _read_json((ROOT / args.execute_compare_json).resolve())
    lane_rows = [r for r in (execute_compare.get("lane_rows") or []) if isinstance(r, dict)]

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    p1_threshold = float((forecast.get("decision_boundaries") or {}).get("p1_high_threshold") or 0.55)
    k_values = [int(x.strip()) for x in args.k_values.split(",") if x.strip()]
    if not k_values:
        raise ValueError("No k values parsed")

    pred_by_lane = {_forecast_base_lane_key(r): r for r in forecast_rows}
    actual_by_lane = {}
    family_id = str(args.family_id).strip().lower()
    if not family_id:
        raise ValueError("family-id must be non-empty")
    for row in lane_rows:
        lane_key = _lane_key_family(
            family=family_id,
            anchor=str(row.get("anchor") or ""),
            xi=str(row.get("xi") or ""),
            z=str(row.get("z") or ""),
        )
        strict = str(row.get("strict_status") or "")
        pos = 1 if strict == "2/2" else 0
        actual_by_lane[lane_key] = {
            "lane_key": lane_key,
            "anchor": str(row.get("anchor") or ""),
            "xi": str(row.get("xi") or "").zfill(3),
            "z": str(row.get("z") or "").zfill(3),
            "actual_strict_status": strict,
            "actual_positive_runs": int(row.get("positive_runs") or 0),
            "actual_reruns": int(row.get("reruns") or 0),
            "actual_positive": pos,
            "transition": str(row.get("transition") or ""),
            "a2_strict_status": str(row.get("a2_strict_status") or ""),
            "a2_primary_class": str(row.get("a2_primary_class") or ""),
            "all_returncode_zero": bool(row.get("all_returncode_zero")),
            "feedback_active_fraction_mean": _safe_float(row.get("feedback_active_fraction_mean")),
            "split_execute_action_fraction_mean": _safe_float(row.get("split_execute_action_fraction_mean")),
        }

    pred_keys = set(pred_by_lane.keys())
    actual_keys = set(actual_by_lane.keys())
    joined_keys = sorted(pred_keys.intersection(actual_keys))
    pred_only = sorted(pred_keys - actual_keys)
    actual_only = sorted(actual_keys - pred_keys)

    joined_rows = []
    for lk in joined_keys:
        pr = pred_by_lane[lk]
        ar = actual_by_lane[lk]
        p1_prob = _safe_float(pr.get("p1_prob_sustained"))
        y_hat = 1 if p1_prob >= p1_threshold else 0
        p2_band = str(pr.get("assigned_p2_score_band") or "")
        joined_rows.append(
            {
                "lane_key": lk,
                "family": str(pr.get("family") or "cell1"),
                "anchor": str(pr.get("anchor") or ""),
                "xi": str(pr.get("xi") or "").zfill(3),
                "z": str(pr.get("z") or "").zfill(3),
                "p1_prob_sustained": p1_prob,
                "p1_pred_positive_at_threshold": bool(y_hat),
                "assigned_p1_decision_band": str(pr.get("assigned_p1_decision_band") or ""),
                "assigned_p2_score_band": p2_band,
                "p2_probabilities": pr.get("p2_probabilities"),
                "blended_ranking_score": _safe_float(pr.get("blended_ranking_score")),
                "high_score_group": str(pr.get("high_score_group") or ""),
                "distribution_shift_warning": bool(pr.get("distribution_shift_warning")),
                "warning_reason_codes": list(pr.get("warning_reason_codes") or []),
                "support_status": str(pr.get("support_status") or ""),
                "advisory_only": bool(pr.get("advisory_only")),
                "subset_membership": bool(pr.get("subset_membership")),
                "subset_recommendation_rank": pr.get("subset_recommendation_rank"),
                "subset_inclusion_decision": str(pr.get("subset_inclusion_decision") or ""),
                "subset_inclusion_decision_reason": str(pr.get("subset_inclusion_decision_reason") or ""),
                "selection_stability_score": _safe_float(pr.get("selection_stability_score")),
                "selection_stability_tier": str(pr.get("selection_stability_tier") or ""),
                "stable_core_selected": bool(pr.get("stable_core_selected")),
                "unstable_fringe_selected": bool(pr.get("unstable_fringe_selected")),
                "manual_review_tranche_membership": bool(pr.get("manual_review_tranche_membership")),
                "manual_review_tranche_rank": pr.get("manual_review_tranche_rank"),
                "manual_review_tranche_reason": str(pr.get("manual_review_tranche_reason") or ""),
                "actual_strict_status": ar["actual_strict_status"],
                "actual_positive_runs": ar["actual_positive_runs"],
                "actual_reruns": ar["actual_reruns"],
                "actual_positive": bool(ar["actual_positive"]),
                "transition": ar["transition"],
                "a2_strict_status": ar["a2_strict_status"],
                "a2_primary_class": ar["a2_primary_class"],
                "all_returncode_zero": ar["all_returncode_zero"],
                "feedback_active_fraction_mean": ar["feedback_active_fraction_mean"],
                "split_execute_action_fraction_mean": ar["split_execute_action_fraction_mean"],
            }
        )

    if not joined_rows:
        raise ValueError("No joined rows between forecast and actual execute compare")

    y_true = np.asarray([1 if r["actual_positive"] else 0 for r in joined_rows], dtype=int)
    p1_prob = np.asarray([_safe_float(r["p1_prob_sustained"]) for r in joined_rows], dtype=float)
    y_hat = np.asarray([1 if x >= p1_threshold else 0 for x in p1_prob], dtype=int)

    conf = _confusion_binary(y_true, y_hat)
    precision = float(conf["tp"] / max(conf["tp"] + conf["fp"], 1))
    recall = float(conf["tp"] / max(conf["tp"] + conf["fn"], 1))
    f1 = float((2.0 * precision * recall) / max(precision + recall, 1e-9))
    accuracy = float((conf["tp"] + conf["tn"]) / max(len(joined_rows), 1))
    brier = float(np.mean((p1_prob - y_true.astype(float)) ** 2))

    # Ranking diagnostics.
    rows_ranked = sorted(joined_rows, key=lambda r: (-_safe_float(r["blended_ranking_score"]), str(r["lane_key"])))
    topk_rows = []
    for k in k_values:
        kk = max(1, min(k, len(rows_ranked)))
        top = rows_ranked[:kk]
        hits = int(sum(1 for r in top if bool(r["actual_positive"])))
        topk_rows.append(
            {
                "k": kk,
                "actual_positive_hits": hits,
                "precision_at_k": float(hits / kk),
                "selected_lane_keys": [str(r["lane_key"]) for r in top],
            }
        )

    def _group_positive_rate(rows: list[dict[str, Any]], group_key: str) -> dict[str, dict[str, Any]]:
        bucket: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            bucket[str(r.get(group_key) or "")].append(r)
        out = {}
        for key, rws in sorted(bucket.items(), key=lambda kv: kv[0]):
            n = len(rws)
            pos = int(sum(1 for r in rws if bool(r["actual_positive"])))
            out[key] = {
                "n": n,
                "actual_positive_n": pos,
                "actual_positive_rate": float(pos / max(n, 1)),
                "p1_prob_mean": float(np.mean([_safe_float(r["p1_prob_sustained"]) for r in rws])),
                "shift_warning_n": int(sum(1 for r in rws if bool(r["distribution_shift_warning"]))),
                "subset_selected_n": int(sum(1 for r in rws if bool(r["subset_membership"]))),
            }
        return out

    by_anchor = _group_positive_rate(joined_rows, "anchor")
    by_high_group = _group_positive_rate(joined_rows, "high_score_group")
    by_p1_band = _group_positive_rate(joined_rows, "assigned_p1_decision_band")
    by_p2_band = _group_positive_rate(joined_rows, "assigned_p2_score_band")
    by_stability_tier = _group_positive_rate(joined_rows, "selection_stability_tier")
    by_shift = _group_positive_rate(
        [{"shift_bucket": "shift_warning_true" if r["distribution_shift_warning"] else "shift_warning_false", **r} for r in joined_rows],
        "shift_bucket",
    )

    subset_rows = [r for r in joined_rows if bool(r["subset_membership"])]
    subset_positive_rate = float(
        sum(1 for r in subset_rows if bool(r["actual_positive"])) / max(len(subset_rows), 1)
    )
    supported_high_rows = [
        r for r in joined_rows if str(r.get("high_score_group") or "") == "high_score_and_supported"
    ]
    advisory_high_rows = [
        r
        for r in joined_rows
        if str(r.get("high_score_group") or "") == "high_score_but_advisory_only_due_to_shift"
    ]
    stable_core_rows = [r for r in joined_rows if bool(r.get("stable_core_selected"))]
    unstable_fringe_rows = [r for r in joined_rows if bool(r.get("unstable_fringe_selected"))]
    manual_review_rows = [r for r in joined_rows if bool(r.get("manual_review_tranche_membership"))]

    def _realized_hit_rate(rows: list[dict[str, Any]]) -> float:
        return float(sum(1 for r in rows if bool(r.get("actual_positive"))) / max(len(rows), 1))

    realized_hit_supported = _realized_hit_rate(supported_high_rows)
    realized_hit_advisory = _realized_hit_rate(advisory_high_rows)
    realized_hit_stable_core = _realized_hit_rate(stable_core_rows)
    realized_hit_unstable_fringe = _realized_hit_rate(unstable_fringe_rows)
    realized_hit_manual_review = _realized_hit_rate(manual_review_rows)

    actual_positive_rate = float(np.mean(y_true.astype(float)))
    all_realized_positive_slice = bool(abs(actual_positive_rate - 1.0) <= 1e-12)
    bridge_surface_blind = bool(
        all_realized_positive_slice
        and len(supported_high_rows) == 0
        and len(advisory_high_rows) == 0
        and len(manual_review_rows) == 0
    )
    zero_selected_subset_counterexample = bool(all_realized_positive_slice and len(subset_rows) == 0)
    p1_threshold_blind = bool(all_realized_positive_slice and conf["tp"] == 0)
    trust_boundary_status = "within_current_bridge_envelope"
    if bridge_surface_blind:
        trust_boundary_status = "outside_bridge_competence_envelope"
    elif p1_threshold_blind:
        trust_boundary_status = "threshold_blind_for_slice"

    findings = []
    if len(actual_only) or len(pred_only):
        findings.append("coverage_mismatch_between_forecast_and_actual")
    if conf["fn"] > 0:
        findings.append("p1_false_negatives_present_at_operational_threshold")
    if subset_rows and any(bool(r["distribution_shift_warning"]) for r in subset_rows):
        findings.append("subset_contains_shift_flagged_rows_violation")
    if subset_rows and subset_positive_rate < 0.5:
        findings.append("subset_positive_rate_below_0_5")
    if advisory_high_rows and realized_hit_advisory > 0.0:
        findings.append("advisory_only_high_score_contains_realized_positives")
    if zero_selected_subset_counterexample:
        findings.append("all_positive_realized_slice_with_zero_selected_subset_counterexample")
    if bridge_surface_blind:
        findings.append("bridge_surface_blind_on_all_positive_slice")
    if not findings:
        findings.append("no_critical_validation_findings")

    payload = {
        "schema_id": "p24g_phase4_execute_outcome_validation_v1",
        "generated_at_utc": _now_utc(),
        "inputs": {
            "forecast_json": args.forecast_json,
            "forecast_rows_jsonl": args.forecast_rows_jsonl,
            "execute_compare_json": args.execute_compare_json,
            "family_id": family_id,
            "k_values": k_values,
            "p1_operational_threshold": p1_threshold,
        },
        "coverage": {
            "forecast_rows": len(forecast_rows),
            "actual_rows": len(lane_rows),
            "joined_rows": len(joined_rows),
            "forecast_only_lane_keys": pred_only,
            "actual_only_lane_keys": actual_only,
        },
        "p1_classification": {
            "threshold": p1_threshold,
            "confusion": conf,
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "brier": brier,
            "actual_positive_rate": float(np.mean(y_true.astype(float))),
        },
        "ranking": {
            "topk": topk_rows,
            "selected_subset_size": len(subset_rows),
            "selected_subset_actual_positive_rate": subset_positive_rate,
        },
        "tiered_realized_hit_rates": {
            "n_supported_high_score": len(supported_high_rows),
            "n_advisory_high_score": len(advisory_high_rows),
            "realized_hit_rate_supported_high_score": realized_hit_supported,
            "realized_hit_rate_advisory_only_high_score": realized_hit_advisory,
            "n_stable_core_selected": len(stable_core_rows),
            "n_unstable_fringe_selected": len(unstable_fringe_rows),
            "realized_hit_rate_stable_core_selected": realized_hit_stable_core,
            "realized_hit_rate_unstable_fringe_selected": realized_hit_unstable_fringe,
            "n_manual_review_tranche": len(manual_review_rows),
            "realized_hit_rate_manual_review_tranche": realized_hit_manual_review,
        },
        "counterexample_diagnostics": {
            "actual_positive_rate": actual_positive_rate,
            "all_realized_positive_slice": all_realized_positive_slice,
            "p1_threshold_blind_for_slice": p1_threshold_blind,
            "zero_selected_subset_counterexample": zero_selected_subset_counterexample,
            "bridge_surface_blind_on_slice": bridge_surface_blind,
            "supported_high_score_count": len(supported_high_rows),
            "advisory_high_score_count": len(advisory_high_rows),
            "stable_core_selected_count": len(stable_core_rows),
            "unstable_fringe_selected_count": len(unstable_fringe_rows),
            "manual_review_tranche_count": len(manual_review_rows),
            "trust_boundary_status": trust_boundary_status,
        },
        "grouped_outcome_rates": {
            "by_anchor": by_anchor,
            "by_high_score_group": by_high_group,
            "by_p1_band": by_p1_band,
            "by_p2_band": by_p2_band,
            "by_selection_stability_tier": by_stability_tier,
            "by_shift_bucket": by_shift,
        },
        "findings": findings,
    }

    _write_json(reports / "p24g_phase4_execute_outcome_validation_v1.json", payload)
    _write_jsonl(reports / "p24g_phase4_execute_outcome_validation_rows_v1.jsonl", rows_ranked)

    md = []
    md.append("# p24g_phase4_execute_outcome_validation_v1")
    md.append("")
    md.append(f"- generated_at_utc: {payload['generated_at_utc']}")
    md.append(f"- joined_rows: {payload['coverage']['joined_rows']}")
    md.append(f"- p1_threshold: {p1_threshold}")
    md.append(f"- p1_confusion: {payload['p1_classification']['confusion']}")
    md.append(f"- p1_accuracy: {payload['p1_classification']['accuracy']:.4f}")
    md.append(f"- p1_recall: {payload['p1_classification']['recall']:.4f}")
    md.append(f"- p1_brier: {payload['p1_classification']['brier']:.6f}")
    md.append(f"- subset_size: {payload['ranking']['selected_subset_size']}")
    md.append(
        "- subset_actual_positive_rate: "
        f"{payload['ranking']['selected_subset_actual_positive_rate']:.4f}"
    )
    md.append(
        "- realized_hit_rate_supported_high_score: "
        f"{payload['tiered_realized_hit_rates']['realized_hit_rate_supported_high_score']:.4f} "
        f"(n={payload['tiered_realized_hit_rates']['n_supported_high_score']})"
    )
    md.append(
        "- realized_hit_rate_advisory_only_high_score: "
        f"{payload['tiered_realized_hit_rates']['realized_hit_rate_advisory_only_high_score']:.4f} "
        f"(n={payload['tiered_realized_hit_rates']['n_advisory_high_score']})"
    )
    md.append(
        "- realized_hit_rate_stable_core_selected: "
        f"{payload['tiered_realized_hit_rates']['realized_hit_rate_stable_core_selected']:.4f} "
        f"(n={payload['tiered_realized_hit_rates']['n_stable_core_selected']})"
    )
    md.append(
        "- realized_hit_rate_unstable_fringe_selected: "
        f"{payload['tiered_realized_hit_rates']['realized_hit_rate_unstable_fringe_selected']:.4f} "
        f"(n={payload['tiered_realized_hit_rates']['n_unstable_fringe_selected']})"
    )
    md.append(
        "- realized_hit_rate_manual_review_tranche: "
        f"{payload['tiered_realized_hit_rates']['realized_hit_rate_manual_review_tranche']:.4f} "
        f"(n={payload['tiered_realized_hit_rates']['n_manual_review_tranche']})"
    )
    md.append(
        "- counterexample_diagnostics: "
        f"all_realized_positive_slice={payload['counterexample_diagnostics']['all_realized_positive_slice']} "
        f"zero_selected_subset_counterexample={payload['counterexample_diagnostics']['zero_selected_subset_counterexample']} "
        f"bridge_surface_blind_on_slice={payload['counterexample_diagnostics']['bridge_surface_blind_on_slice']} "
        f"trust_boundary_status={payload['counterexample_diagnostics']['trust_boundary_status']}"
    )
    md.append(f"- findings: {', '.join(payload['findings'])}")
    md.append("")
    md.append("## Top-k")
    for row in topk_rows:
        md.append(
            f"- k={row['k']} precision_at_k={row['precision_at_k']:.4f} "
            f"actual_positive_hits={row['actual_positive_hits']}"
        )
    md.append("")
    _write_text(reports / "p24g_phase4_execute_outcome_validation_v1.md", "\n".join(md) + "\n")

    print(f"out_root={out_root}")
    print(f"joined_rows={len(joined_rows)}")
    print(f"p1_confusion={conf}")
    print(f"findings={','.join(findings)}")
    print("artifacts_written=3")


if __name__ == "__main__":
    main()
