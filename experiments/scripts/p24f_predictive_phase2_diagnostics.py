#!/usr/bin/env python3
"""Build 24G Phase-2 P1 diagnostics from existing training artifacts.

Produces threshold sensitivity, top-k ranking utility, family/anchor FN anatomy,
and direct baseline deltas (especially vs readiness-only).
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MODEL_CARD = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r1/reports/"
    "p24g_execute_behavior_predictor_v1.json"
)
DEFAULT_GROUPED_EVAL = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r1/reports/"
    "p24g_execute_behavior_predictor_grouped_eval_v1.json"
)
DEFAULT_TRAINING_ROWS = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r1/reports/"
    "p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl"
)
DEFAULT_PROB_POLICY = "experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json"
DEFAULT_OUT = "outputs/p22/S24g-phase2-diagnostics-smoke-2026-04-08-r1"

PRIMARY_TARGET_ID = "p1_regime_sustained_vs_dark"
PRIMARY_POS_LABEL = "sustained_single_episode"


def _now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected object JSON: {path}")
    return data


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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _lane_key(row: dict[str, Any]) -> str:
    key = str(row.get("lane_context_key") or row.get("lane_key") or "")
    if key:
        return key
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip().zfill(3)
    z = str(row.get("z") or "").strip().zfill(3)
    mode = str(row.get("homeostat_mode") or "").strip().lower()
    pc = str(row.get("policy_cell") or "").strip().lower() or "na"
    return f"{fam}|{anc}|{xi}|{z}|mode:{mode}|pc:{pc}"


def _classification(y: np.ndarray, p: np.ndarray, threshold: float) -> dict[str, Any]:
    pred = (p >= threshold).astype(int)
    tp = int(np.sum((pred == 1) & (y == 1)))
    tn = int(np.sum((pred == 0) & (y == 0)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))
    n = int(y.size)
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else None
    recall = float(tp / (tp + fn)) if (tp + fn) > 0 else None
    f1 = None
    if precision is not None and recall is not None and (precision + recall) > 0:
        f1 = float(2.0 * precision * recall / (precision + recall))
    tpr = float(tp / (tp + fn)) if (tp + fn) > 0 else None
    tnr = float(tn / (tn + fp)) if (tn + fp) > 0 else None
    bal_acc = float((tpr + tnr) / 2.0) if tpr is not None and tnr is not None else None
    return {
        "threshold": float(threshold),
        "n": n,
        "n_pos": n_pos,
        "n_neg": n_neg,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "balanced_accuracy": bal_acc,
    }


def _topk(y: np.ndarray, p: np.ndarray, lane_keys: list[str], k: int) -> dict[str, Any]:
    kk = max(1, min(int(k), int(y.size)))
    idx = np.argsort(-p)[:kk]
    hits = int(np.sum(y[idx] == 1))
    n_pos = int(np.sum(y == 1))
    oracle_hits = min(kk, n_pos)
    return {
        "k": kk,
        "hits": hits,
        "precision_at_k": float(hits / kk),
        "recall_at_k": float(hits / n_pos) if n_pos > 0 else None,
        "oracle_hits": int(oracle_hits),
        "regret_vs_oracle": int(oracle_hits - hits),
        "selected_lane_keys": [lane_keys[i] for i in idx.tolist()],
    }


def _assign_band(p: float, rules: list[dict[str, Any]]) -> str:
    x = float(p)
    for r in rules:
        lo = r.get("lower_bound")
        hi = r.get("upper_bound")
        li = bool(r.get("lower_inclusive"))
        ui = bool(r.get("upper_inclusive"))
        lo_ok = True if lo is None else (x >= float(lo) if li else x > float(lo))
        hi_ok = True if hi is None else (x <= float(hi) if ui else x < float(hi))
        if lo_ok and hi_ok:
            return str(r.get("band") or "")
    raise ValueError(f"No band match for probability: {p}")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model-card-json", default=DEFAULT_MODEL_CARD)
    ap.add_argument("--grouped-eval-json", default=DEFAULT_GROUPED_EVAL)
    ap.add_argument("--training-rows-jsonl", default=DEFAULT_TRAINING_ROWS)
    ap.add_argument("--probability-band-policy", default=DEFAULT_PROB_POLICY)
    ap.add_argument("--axis", default="family_anchor", choices=["family", "anchor", "family_anchor"])
    ap.add_argument("--target-id", default=PRIMARY_TARGET_ID)
    ap.add_argument("--thresholds", default="0.45,0.50,0.55,0.60")
    ap.add_argument("--topk", default="4,6,8,12")
    ap.add_argument("--compare-models", default="")
    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    model_card_path = (ROOT / args.model_card_json).resolve()
    grouped_eval_path = (ROOT / args.grouped_eval_json).resolve()
    training_rows_path = (ROOT / args.training_rows_jsonl).resolve()
    prob_policy_path = (ROOT / args.probability_band_policy).resolve()

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    model_card = _read_json(model_card_path)
    grouped = _read_json(grouped_eval_path)
    rows = _read_jsonl(training_rows_path)
    prob_policy = _read_json(prob_policy_path)

    if str(grouped.get("schema_id") or "") != "p24g_execute_behavior_predictor_grouped_eval_v1":
        raise ValueError(f"Unexpected grouped eval schema: {grouped.get('schema_id')}")
    if str(model_card.get("schema_id") or "") != "p24g_execute_behavior_predictor_v1":
        raise ValueError(f"Unexpected model card schema: {model_card.get('schema_id')}")

    selected_model = str(model_card.get("selected_model_id") or "")
    all_models = list(
        (((grouped.get("targets") or {}).get(args.target_id) or {}).get("axis_results") or {})
        .get(args.axis, {})
        .get("models", {})
        .keys()
    )
    if not all_models:
        raise ValueError(f"No models found for target={args.target_id} axis={args.axis}")

    if args.compare_models.strip():
        compare_models = [x.strip() for x in args.compare_models.split(",") if x.strip()]
    else:
        compare_models = [selected_model, "readiness_logistic", "logistic_core", "logistic_familyaware", "tree_core"]
    compare_models = [m for m in compare_models if m in all_models]
    compare_models = list(dict.fromkeys(compare_models))
    if selected_model not in compare_models:
        compare_models.insert(0, selected_model)

    thresholds = [float(x.strip()) for x in args.thresholds.split(",") if x.strip()]
    topks = [int(x.strip()) for x in args.topk.split(",") if x.strip()]

    if len(rows) == 0:
        raise ValueError("No training rows loaded")
    lane_keys = [_lane_key(r) for r in rows]
    y = np.asarray([1 if str(r.get("lane_regime_class") or "") == PRIMARY_POS_LABEL else 0 for r in rows], dtype=int)
    families = [str(r.get("family") or "") for r in rows]
    anchors = [str(r.get("anchor") or "") for r in rows]

    p1_rules = (
        (prob_policy.get("normative_rules") or {})
        .get("p1_probability_decision_thresholds", {})
        .get("decision_rules_structured")
        or []
    )
    if not p1_rules:
        raise ValueError("Probability policy missing p1 decision structured rules")

    axis_models = (((grouped.get("targets") or {}).get(args.target_id) or {}).get("axis_results") or {}).get(args.axis, {}).get("models", {})

    per_model: dict[str, Any] = {}
    for model_id in compare_models:
        model_blob = axis_models.get(model_id) or {}
        oof = np.asarray(model_blob.get("oof_predictions") or [], dtype=float)
        if oof.shape[0] != y.shape[0]:
            raise ValueError(f"OOF length mismatch for model={model_id}: {oof.shape[0]} vs rows={y.shape[0]}")

        threshold_rows = []
        by_family_threshold = {}
        by_anchor_threshold = {}
        for thr in thresholds:
            overall = _classification(y, oof, thr)
            threshold_rows.append(overall)

            fam_rows = []
            for fam in sorted(set(families)):
                idx = np.asarray([i for i, f in enumerate(families) if f == fam], dtype=int)
                fam_metrics = _classification(y[idx], oof[idx], thr)
                fam_metrics["family"] = fam
                fam_rows.append(fam_metrics)
            by_family_threshold[f"{thr:.2f}"] = fam_rows

            anc_rows = []
            for anc in sorted(set(anchors)):
                idx = np.asarray([i for i, a in enumerate(anchors) if a == anc], dtype=int)
                anc_metrics = _classification(y[idx], oof[idx], thr)
                anc_metrics["anchor"] = anc
                anc_rows.append(anc_metrics)
            by_anchor_threshold[f"{thr:.2f}"] = anc_rows

        topk_rows = [_topk(y, oof, lane_keys, k) for k in topks]
        by_family_topk = {}
        for fam in sorted(set(families)):
            idx = np.asarray([i for i, f in enumerate(families) if f == fam], dtype=int)
            fam_keys = [lane_keys[i] for i in idx.tolist()]
            fam_rows = []
            for k in topks:
                fam_rows.append(_topk(y[idx], oof[idx], fam_keys, min(k, len(idx))))
            by_family_topk[fam] = fam_rows

        band_counts = Counter(_assign_band(float(p), p1_rules) for p in oof.tolist())

        per_model[model_id] = {
            "threshold_sweep": threshold_rows,
            "threshold_sweep_by_family": by_family_threshold,
            "threshold_sweep_by_anchor": by_anchor_threshold,
            "topk": topk_rows,
            "topk_by_family": by_family_topk,
            "band_counts": dict(sorted(band_counts.items(), key=lambda kv: kv[0])),
            "grouped_axis_overall_metrics": (model_blob.get("overall") or {}),
        }

    baseline_id = "readiness_logistic" if "readiness_logistic" in per_model else compare_models[0]
    baseline_topk_by_k = {int(r["k"]): r for r in per_model[baseline_id]["topk"]}
    for model_id in compare_models:
        deltas = []
        for row in per_model[model_id]["topk"]:
            b = baseline_topk_by_k.get(int(row["k"]))
            deltas.append(
                {
                    "k": int(row["k"]),
                    "delta_hits_vs_readiness": int(row["hits"] - (b["hits"] if b else 0)),
                    "delta_precision_at_k_vs_readiness": float(row["precision_at_k"] - (b["precision_at_k"] if b else 0.0)),
                    "delta_recall_at_k_vs_readiness": (
                        None
                        if row["recall_at_k"] is None or b is None or b["recall_at_k"] is None
                        else float(row["recall_at_k"] - b["recall_at_k"])
                    ),
                }
            )
        per_model[model_id]["topk_delta_vs_readiness"] = deltas

    # FN anatomy for selected model at policy threshold.
    threshold_policy = float(
        ((prob_policy.get("normative_rules") or {}).get("p1_probability_decision_thresholds") or {}).get(
            "positive_tentative", 0.55
        )
    )
    selected_oof = np.asarray((axis_models.get(selected_model) or {}).get("oof_predictions") or [], dtype=float)
    pred = (selected_oof >= threshold_policy).astype(int)
    fp_idx = [i for i in range(len(rows)) if pred[i] == 1 and y[i] == 0]
    fn_idx = [i for i in range(len(rows)) if pred[i] == 0 and y[i] == 1]

    fn_by_family = Counter(families[i] for i in fn_idx)
    fn_by_anchor = Counter(anchors[i] for i in fn_idx)
    fp_by_family = Counter(families[i] for i in fp_idx)
    fp_by_anchor = Counter(anchors[i] for i in fp_idx)

    summary = {
        "schema_id": "p24g_phase2_p1_diagnostics_v1",
        "generated_at_utc": _now_utc(),
        "inputs": {
            "model_card_json": str(model_card_path.relative_to(ROOT)),
            "grouped_eval_json": str(grouped_eval_path.relative_to(ROOT)),
            "training_rows_jsonl": str(training_rows_path.relative_to(ROOT)),
            "probability_band_policy": str(prob_policy_path.relative_to(ROOT)),
            "axis": args.axis,
            "target_id": args.target_id,
            "thresholds": thresholds,
            "topk": topks,
            "compare_models": compare_models,
        },
        "selected_model_id": selected_model,
        "baseline_model_id": baseline_id,
        "label_summary": {
            "n_rows": int(y.size),
            "n_pos": int(np.sum(y == 1)),
            "n_neg": int(np.sum(y == 0)),
            "by_family": dict(sorted(Counter(families).items(), key=lambda kv: kv[0])),
            "by_anchor": dict(sorted(Counter(anchors).items(), key=lambda kv: kv[0])),
        },
        "per_model": per_model,
        "selected_model_error_anatomy_at_policy_threshold": {
            "threshold": threshold_policy,
            "false_positive_count": int(len(fp_idx)),
            "false_negative_count": int(len(fn_idx)),
            "false_positive_by_family": dict(sorted(fp_by_family.items(), key=lambda kv: kv[0])),
            "false_negative_by_family": dict(sorted(fn_by_family.items(), key=lambda kv: kv[0])),
            "false_positive_by_anchor": dict(sorted(fp_by_anchor.items(), key=lambda kv: kv[0])),
            "false_negative_by_anchor": dict(sorted(fn_by_anchor.items(), key=lambda kv: kv[0])),
            "false_negative_lane_keys": [lane_keys[i] for i in fn_idx],
            "false_positive_lane_keys": [lane_keys[i] for i in fp_idx],
        },
    }

    _write_json(reports / "p24g_phase2_p1_diagnostics_v1.json", summary)

    md = []
    md.append("# p24g_phase2_p1_diagnostics_v1")
    md.append("")
    md.append(f"- generated_at_utc: {_now_utc()}")
    md.append(f"- selected_model_id: `{selected_model}`")
    md.append(f"- baseline_model_id: `{baseline_id}`")
    md.append(f"- axis: `{args.axis}`")
    md.append("")
    md.append("## Threshold Sweep (Selected Model)")
    selected_thr = per_model[selected_model]["threshold_sweep"]
    for row in selected_thr:
        md.append(
            f"- thr={row['threshold']:.2f}: tp={row['tp']} fp={row['fp']} fn={row['fn']} "
            f"precision={row['precision']} recall={row['recall']} bal_acc={row['balanced_accuracy']}"
        )
    md.append("")
    md.append("## Top-k vs Readiness")
    for row in per_model[selected_model]["topk_delta_vs_readiness"]:
        md.append(
            f"- k={row['k']}: delta_hits={row['delta_hits_vs_readiness']} "
            f"delta_precision@k={row['delta_precision_at_k_vs_readiness']} "
            f"delta_recall@k={row['delta_recall_at_k_vs_readiness']}"
        )
    md.append("")
    anat = summary["selected_model_error_anatomy_at_policy_threshold"]
    md.append("## FN Anatomy (Policy Threshold)")
    md.append(f"- threshold={anat['threshold']}")
    md.append(f"- false_negative_count={anat['false_negative_count']}")
    md.append(f"- false_positive_count={anat['false_positive_count']}")
    md.append(f"- false_negative_by_family={anat['false_negative_by_family']}")
    md.append(f"- false_negative_by_anchor={anat['false_negative_by_anchor']}")
    md.append("")

    _write_text(reports / "p24g_phase2_p1_diagnostics_v1.md", "\n".join(md) + "\n")

    print(f"out_root={out_root}")
    print(f"selected_model_id={selected_model}")
    print(f"baseline_model_id={baseline_id}")
    print("artifacts_written=2")


if __name__ == "__main__":
    main()
