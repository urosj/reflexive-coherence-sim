#!/usr/bin/env python3
"""Compare and blend P1/P2a OOF scores for governed top-k selection tradeoffs."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_P1_CARD = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/"
    "p24g_execute_behavior_predictor_v1.json"
)
DEFAULT_P1_EVAL = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/"
    "p24g_execute_behavior_predictor_grouped_eval_v1.json"
)
DEFAULT_P1_ROWS = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/"
    "p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl"
)

DEFAULT_P2_CARD = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r1/reports/"
    "p24g_organism_lead_scorer_v1.json"
)
DEFAULT_P2_EVAL = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r1/reports/"
    "p24g_organism_lead_scorer_grouped_eval_v1.json"
)
DEFAULT_P2_ROWS = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r1/reports/"
    "p24g_organism_lead_scorer_training_lane_rows_v1.jsonl"
)

DEFAULT_OUT = "outputs/p22/S24g-phase3-p1-p2-combo-smoke-2026-04-08-r1"


def _now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    d = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict):
        raise ValueError(f"Expected object JSON: {path}")
    return d


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        if isinstance(r, dict):
            rows.append(r)
    return rows


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _norm(v: np.ndarray, mode: str) -> np.ndarray:
    if mode == "none":
        return v.astype(float)
    if mode == "minmax":
        lo = float(np.min(v))
        hi = float(np.max(v))
        return (v - lo) / max(hi - lo, 1e-9)
    if mode == "zscore":
        mu = float(np.mean(v))
        sd = float(np.std(v))
        if sd <= 1e-12:
            sd = 1.0
        return (v - mu) / sd
    raise ValueError(f"Unknown normalize mode: {mode}")


def _topk_metrics(
    score: np.ndarray,
    *,
    y_sust: np.ndarray,
    y_strong: np.ndarray,
    y_p2_score: np.ndarray,
    k_values: list[int],
) -> list[dict[str, Any]]:
    out = []
    idx_sorted = np.argsort(-score)
    for k in k_values:
        kk = max(1, min(int(k), int(score.size)))
        idx = idx_sorted[:kk]
        sust_hits = int(np.sum(y_sust[idx] == 1))
        strong_hits = int(np.sum(y_strong[idx] == 1))
        selected_score_sum = float(np.sum(y_p2_score[idx]))
        oracle_idx = np.argsort(-y_p2_score)[:kk]
        oracle_score_sum = float(np.sum(y_p2_score[oracle_idx]))
        utility = float(selected_score_sum / max(oracle_score_sum, 1e-9))
        out.append(
            {
                "k": kk,
                "sustained_hits": sust_hits,
                "sustained_precision_at_k": float(sust_hits / kk),
                "strong_hits": strong_hits,
                "strong_precision_at_k": float(strong_hits / kk),
                "p2_score_utility_fraction": utility,
            }
        )
    return out


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p1-model-card-json", default=DEFAULT_P1_CARD)
    ap.add_argument("--p1-grouped-eval-json", default=DEFAULT_P1_EVAL)
    ap.add_argument("--p1-training-rows-jsonl", default=DEFAULT_P1_ROWS)
    ap.add_argument("--p2-model-card-json", default=DEFAULT_P2_CARD)
    ap.add_argument("--p2-grouped-eval-json", default=DEFAULT_P2_EVAL)
    ap.add_argument("--p2-training-rows-jsonl", default=DEFAULT_P2_ROWS)
    ap.add_argument("--axis", default="family_anchor", choices=["family", "anchor", "family_anchor"])
    ap.add_argument("--k-values", default="4,6,8,12")
    ap.add_argument("--weight-grid-step", type=float, default=0.05)
    ap.add_argument("--normalize", default="minmax", choices=["none", "minmax", "zscore"])
    ap.add_argument("--objective-weights", default="0.35,0.35,0.30")
    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    p1_card = _read_json((ROOT / args.p1_model_card_json).resolve())
    p1_eval = _read_json((ROOT / args.p1_grouped_eval_json).resolve())
    p1_rows = _read_jsonl((ROOT / args.p1_training_rows_jsonl).resolve())

    p2_card = _read_json((ROOT / args.p2_model_card_json).resolve())
    p2_eval = _read_json((ROOT / args.p2_grouped_eval_json).resolve())
    p2_rows = _read_jsonl((ROOT / args.p2_training_rows_jsonl).resolve())

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    p1_model = str(p1_card.get("selected_model_id") or "")
    p2_model = str(p2_card.get("selected_model_id") or "")

    p1_axis_results = (((p1_eval.get("targets") or {}).get("p1_regime_sustained_vs_dark") or {}).get("axis_results") or {})
    p1_axis = p1_axis_results.get(args.axis, {})
    p1_oof = (((p1_axis.get("models") or {}).get(p1_model) or {}).get("oof_predictions"))
    if not isinstance(p1_oof, list):
        raise ValueError("Could not load P1 OOF predictions")

    p2_axis_results = ((p2_eval.get("evaluation") or {}).get("axis_results") or {})
    p2_axis = p2_axis_results.get(args.axis, {})
    p2_oof = (((p2_axis.get("models") or {}).get(p2_model) or {}).get("oof_expected_score"))
    if not isinstance(p2_oof, list):
        raise ValueError("Could not load P2 OOF expected scores")

    p1_map = {
        str(r.get("lane_key") or ""): {
            "p1": float(p),
            "y_sust": 1 if str(r.get("lane_regime_class") or "") == "sustained_single_episode" else 0,
        }
        for r, p in zip(p1_rows, p1_oof, strict=False)
    }
    p2_map = {
        str(r.get("lane_key") or ""): {
            "p2": float(s),
            "y_p2_score": float(r.get("p2_target_score_value") or 0.0),
            "y_strong": 1 if str(r.get("p2_target_score_band") or "") == "strong_candidate" else 0,
        }
        for r, s in zip(p2_rows, p2_oof, strict=False)
    }

    common = sorted(set(p1_map).intersection(set(p2_map)))
    if not common:
        raise ValueError("No overlapping lane keys between P1 and P2 rows")

    p1 = np.asarray([p1_map[k]["p1"] for k in common], dtype=float)
    p2 = np.asarray([p2_map[k]["p2"] for k in common], dtype=float)
    y_sust = np.asarray([p1_map[k]["y_sust"] for k in common], dtype=int)
    y_strong = np.asarray([p2_map[k]["y_strong"] for k in common], dtype=int)
    y_p2_score = np.asarray([p2_map[k]["y_p2_score"] for k in common], dtype=float)

    p1n = _norm(p1, args.normalize)
    p2n = _norm(p2, args.normalize)
    k_values = [int(x.strip()) for x in args.k_values.split(",") if x.strip()]
    if not k_values:
        raise ValueError("No k values parsed")

    w_sust, w_strong, w_p2 = [float(x.strip()) for x in args.objective_weights.split(",")]
    if abs((w_sust + w_strong + w_p2) - 1.0) > 1e-6:
        raise ValueError("objective-weights must sum to 1.0")

    combos = []
    step = float(args.weight_grid_step)
    if step <= 0.0 or step > 1.0:
        raise ValueError("weight-grid-step must be in (0,1]")
    n_steps = int(round(1.0 / step))
    for i in range(n_steps + 1):
        wp1 = i * step
        wp2 = 1.0 - wp1
        blend = wp1 * p1n + wp2 * p2n
        topk = _topk_metrics(blend, y_sust=y_sust, y_strong=y_strong, y_p2_score=y_p2_score, k_values=k_values)
        mean_sust = float(np.mean([r["sustained_precision_at_k"] for r in topk]))
        mean_strong = float(np.mean([r["strong_precision_at_k"] for r in topk]))
        mean_p2u = float(np.mean([r["p2_score_utility_fraction"] for r in topk]))
        objective = float(w_sust * mean_sust + w_strong * mean_strong + w_p2 * mean_p2u)
        combos.append(
            {
                "weight_p1": float(wp1),
                "weight_p2": float(wp2),
                "topk_metrics": topk,
                "mean_sustained_precision_at_k": mean_sust,
                "mean_strong_precision_at_k": mean_strong,
                "mean_p2_score_utility_fraction": mean_p2u,
                "objective_score": objective,
            }
        )

    combos_sorted = sorted(
        combos,
        key=lambda r: (
            -float(r["objective_score"]),
            -float(r["mean_strong_precision_at_k"]),
            -float(r["mean_p2_score_utility_fraction"]),
            -float(r["mean_sustained_precision_at_k"]),
        ),
    )
    best = combos_sorted[0]

    payload = {
        "schema_id": "p24g_p1_p2_combination_compare_v1",
        "generated_at_utc": _now_utc(),
        "inputs": {
            "p1_model_card_json": args.p1_model_card_json,
            "p1_grouped_eval_json": args.p1_grouped_eval_json,
            "p1_training_rows_jsonl": args.p1_training_rows_jsonl,
            "p2_model_card_json": args.p2_model_card_json,
            "p2_grouped_eval_json": args.p2_grouped_eval_json,
            "p2_training_rows_jsonl": args.p2_training_rows_jsonl,
            "axis": args.axis,
            "normalize": args.normalize,
            "k_values": k_values,
            "objective_weights": {
                "sustained_precision_at_k": w_sust,
                "strong_precision_at_k": w_strong,
                "p2_score_utility_fraction": w_p2,
            },
            "weight_grid_step": step,
        },
        "selected_models": {"p1_selected_model_id": p1_model, "p2_selected_model_id": p2_model},
        "n_common_lane_keys": len(common),
        "best_blend": best,
        "all_blends": combos_sorted,
    }

    _write_json(reports / "p24g_p1_p2_combination_compare_v1.json", payload)
    md = []
    md.append("# p24g_p1_p2_combination_compare_v1")
    md.append("")
    md.append(f"- generated_at_utc: {_now_utc()}")
    md.append(f"- axis: `{args.axis}` normalize: `{args.normalize}`")
    md.append(f"- p1_model: `{p1_model}` p2_model: `{p2_model}`")
    md.append(f"- n_common_lane_keys: {len(common)}")
    md.append("")
    md.append("## Best Blend")
    md.append(
        f"- weight_p1={best['weight_p1']:.2f}, weight_p2={best['weight_p2']:.2f}, objective={best['objective_score']:.4f}, "
        f"mean_sustained_precision@k={best['mean_sustained_precision_at_k']:.4f}, "
        f"mean_strong_precision@k={best['mean_strong_precision_at_k']:.4f}, "
        f"mean_p2_utility={best['mean_p2_score_utility_fraction']:.4f}"
    )
    md.append("")
    md.append("## Top 5 Blends")
    for row in combos_sorted[:5]:
        md.append(
            f"- p1={row['weight_p1']:.2f} p2={row['weight_p2']:.2f} objective={row['objective_score']:.4f} "
            f"sust={row['mean_sustained_precision_at_k']:.4f} strong={row['mean_strong_precision_at_k']:.4f} "
            f"p2util={row['mean_p2_score_utility_fraction']:.4f}"
        )
    md.append("")
    _write_text(reports / "p24g_p1_p2_combination_compare_v1.md", "\n".join(md) + "\n")

    print(f"out_root={out_root}")
    print(f"p1_model={p1_model}")
    print(f"p2_model={p2_model}")
    print(f"best_weight_p1={best['weight_p1']:.2f}")
    print(f"best_weight_p2={best['weight_p2']:.2f}")
    print("artifacts_written=2")


if __name__ == "__main__":
    main()
