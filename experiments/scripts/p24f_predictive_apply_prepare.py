#!/usr/bin/env python3
"""Apply 24G P1/P2a predictors to prepare rows and emit governed Phase-4 forecast."""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_TARGET_DATASET_JSON = (
    "outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/"
    "p24g_prepare_feature_dataset_v1.json"
)
DEFAULT_TARGET_ROWS_JSONL = (
    "outputs/p22/S24g-phase4-b1-r1-cell1-prepare-dataset-2026-04-08-r1/reports/"
    "p24g_prepare_feature_lane_rows_v1.jsonl"
)

DEFAULT_P1_CARD = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/"
    "p24g_execute_behavior_predictor_v1.json"
)
DEFAULT_P1_BUNDLE = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/"
    "p24g_execute_behavior_predictor_model_bundle_v1.json"
)
DEFAULT_P1_TRAIN_ROWS = (
    "outputs/p22/S24g-phase2-train-smoke-2026-04-08-r2/reports/"
    "p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl"
)

DEFAULT_P2_CARD = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/"
    "p24g_organism_lead_scorer_v1.json"
)
DEFAULT_P2_BUNDLE = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/"
    "p24g_organism_lead_scorer_model_bundle_v1.json"
)
DEFAULT_P2_TRAIN_ROWS = (
    "outputs/p22/S24g-phase3-train-smoke-2026-04-08-r3/reports/"
    "p24g_organism_lead_scorer_training_lane_rows_v1.jsonl"
)

DEFAULT_COMBO_JSON = (
    "outputs/p22/S24g-phase3-combo-smoke-2026-04-08-r3/reports/"
    "p24g_p1_p2_combination_compare_v1.json"
)
DEFAULT_SHIFT_POLICY = "experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json"
DEFAULT_PROB_POLICY = "experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json"
DEFAULT_OUT = "outputs/p22/S24g-phase4-apply-b1-r1-cell1-2026-04-08-r1"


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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=False) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _lane_key(row: dict[str, Any]) -> str:
    lk = str(row.get("lane_context_key") or row.get("lane_key") or "")
    if lk:
        return lk
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip().zfill(3)
    z = str(row.get("z") or "").strip().zfill(3)
    mode = str(row.get("homeostat_mode") or "").strip().lower()
    pc = str(row.get("policy_cell") or "").strip().lower() or "na"
    rerun = str(row.get("rerun") or row.get("rerun_id") or "1").strip().zfill(1)
    return f"{fam}|{anc}|{xi}|{z}|mode:{mode}|pc:{pc}|{rerun}"


def _safe_float(v: Any) -> float | None:
    if v is None:
        return None
    try:
        x = float(v)
    except Exception:
        return None
    if math.isnan(x) or math.isinf(x):
        return None
    return x


def _sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, -50.0, 50.0)
    return 1.0 / (1.0 + np.exp(-x))


def _standardize_matrix(
    rows: list[dict[str, Any]],
    features: list[str],
    means: dict[str, float],
    stds: dict[str, float],
) -> tuple[np.ndarray, list[list[str]]]:
    xs: list[list[float]] = []
    missing_per_row: list[list[str]] = []
    for row in rows:
        missing = []
        vals = []
        for feat in features:
            fv = _safe_float(row.get(feat))
            if fv is None:
                missing.append(feat)
                fv = 0.0
            mu = float(means.get(feat, 0.0))
            sd = float(stds.get(feat, 1.0))
            if abs(sd) <= 1e-12:
                sd = 1.0
            vals.append((fv - mu) / sd)
        xs.append(vals)
        missing_per_row.append(missing)
    return np.asarray(xs, dtype=float), missing_per_row


def _encode_with_context(
    rows: list[dict[str, Any]],
    *,
    numeric_features: list[str],
    scaler_means: dict[str, float],
    scaler_stds: dict[str, float],
    family_order: list[str],
    anchor_order: list[str],
    include_context: bool,
    include_interactions: bool,
) -> tuple[np.ndarray, list[str], list[list[str]]]:
    feature_names: list[str] = []
    feature_names.extend(numeric_features)
    if include_context:
        feature_names.extend([f"ctx_family_is_{f}" for f in family_order])
        feature_names.extend([f"ctx_anchor_is_{a}" for a in anchor_order])
        feature_names.append("ctx_homeostat_mode_is_off")
        if include_interactions:
            feature_names.extend([f"ctx_family_{f}__anchor_{a}" for f in family_order for a in anchor_order])
            feature_names.extend([f"ctx_family_{f}__homeostat_off" for f in family_order])
            feature_names.extend([f"ctx_anchor_{a}__homeostat_off" for a in anchor_order])

    out_rows: list[list[float]] = []
    missing_per_row: list[list[str]] = []
    for row in rows:
        vec: list[float] = []
        missing: list[str] = []
        for feat in numeric_features:
            fv = _safe_float(row.get(feat))
            if fv is None:
                missing.append(feat)
                fv = 0.0
            mu = float(scaler_means.get(feat, 0.0))
            sd = float(scaler_stds.get(feat, 1.0))
            if abs(sd) <= 1e-12:
                sd = 1.0
            vec.append((fv - mu) / sd)

        if include_context:
            fam = str(row.get("family") or "")
            anc = str(row.get("anchor") or "")
            mode = str(row.get("homeostat_mode") or "")
            if fam not in family_order:
                raise ValueError(f"Unknown family category '{fam}'")
            if anc not in anchor_order:
                raise ValueError(f"Unknown anchor category '{anc}'")
            if mode not in {"domain", "off"}:
                raise ValueError(f"Unknown homeostat_mode '{mode}'")

            fam_onehot = [1.0 if fam == f else 0.0 for f in family_order]
            anc_onehot = [1.0 if anc == a else 0.0 for a in anchor_order]
            h_off = 1.0 if mode == "off" else 0.0

            vec.extend(fam_onehot)
            vec.extend(anc_onehot)
            vec.append(h_off)
            if include_interactions:
                vec.extend([fv * av for fv in fam_onehot for av in anc_onehot])
                vec.extend([fv * h_off for fv in fam_onehot])
                vec.extend([av * h_off for av in anc_onehot])

        out_rows.append(vec)
        missing_per_row.append(missing)

    return np.asarray(out_rows, dtype=float), feature_names, missing_per_row


def _select_feature_columns(
    x: np.ndarray,
    encoded_feature_names: list[str],
    required_feature_names: list[str],
) -> np.ndarray:
    idx_by_name = {name: i for i, name in enumerate(encoded_feature_names)}
    missing = [name for name in required_feature_names if name not in idx_by_name]
    if missing:
        preview = ", ".join(missing[:8])
        raise ValueError(f"Missing required encoded features in matrix: {preview}")
    col_idx = [idx_by_name[name] for name in required_feature_names]
    return x[:, col_idx]


def _parse_order_list(spec: str, label: str, fallback: list[str]) -> list[str]:
    m = re.match(rf"^{label}\(([^)]+)\)$", spec.strip())
    if not m:
        return fallback
    parts = [x.strip() for x in m.group(1).split(",")]
    return [x for x in parts if x] or fallback


def _p1_band(p: float, policy_struct: list[dict[str, Any]]) -> str:
    for rule in policy_struct:
        lb = rule.get("lower_bound")
        ub = rule.get("upper_bound")
        lbi = bool(rule.get("lower_inclusive"))
        ubi = bool(rule.get("upper_inclusive"))
        ok_lb = True
        ok_ub = True
        if lb is not None:
            lv = float(lb)
            ok_lb = p >= lv if lbi else p > lv
        if ub is not None:
            uv = float(ub)
            ok_ub = p <= uv if ubi else p < uv
        if ok_lb and ok_ub:
            return str(rule.get("band") or "uncertain")
    return "uncertain"


def _parse_subset_eligibility(
    subset_policy: dict[str, Any],
) -> tuple[set[str], float]:
    rules = [str(x) for x in (subset_policy.get("eligibility_rules") or [])]
    high_bands: set[str] = {"strong_candidate", "promising_but_conditional"}
    p1_threshold = 0.55
    for rule in rules:
        if "assigned_p2_band" in rule and "{" in rule and "}" in rule:
            inner = rule.split("{", 1)[1].split("}", 1)[0]
            parsed = {x.strip() for x in inner.split(",") if x.strip()}
            if parsed:
                high_bands = parsed
        if "p1_prob_sustained" in rule and ">=" in rule:
            try:
                p1_threshold = float(rule.split(">=", 1)[1].strip())
            except Exception:
                pass
    return high_bands, p1_threshold


def _parse_backfill_threshold(backfill_rule: dict[str, Any]) -> float:
    expr = str(backfill_rule.get("backfill_candidate_filter") or "")
    m = re.search(r"p1_prob_sustained\s*>=\s*([0-9]*\.?[0-9]+)", expr)
    if not m:
        return 0.45
    return float(m.group(1))


def _compute_target_size(
    n_eligible: int,
    base_fraction: float,
    min_size: int,
    max_size: int,
) -> int:
    if n_eligible <= 0:
        return 0
    target_size = int(round(base_fraction * n_eligible))
    target_size = max(min_size, target_size)
    target_size = min(max_size, target_size)
    target_size = min(target_size, n_eligible)
    return target_size


def _selection_stability_simulation(
    candidates_sorted: list[dict[str, Any]],
    *,
    target_size: int,
    trials: int,
    noise_sigma_fraction: float,
    rng_seed: int,
    fam_rank: dict[str, int],
    anc_rank: dict[str, int],
) -> tuple[dict[str, float], dict[str, Any]]:
    if target_size <= 0 or not candidates_sorted:
        return {}, {
            "enabled": False,
            "reason": "no_candidates_or_zero_target_size",
            "n_candidates": len(candidates_sorted),
            "target_size": int(target_size),
        }

    lane_keys = [str(r.get("lane_key") or "") for r in candidates_sorted]
    base_scores = np.asarray([float(r.get("blended_ranking_score") or 0.0) for r in candidates_sorted], dtype=float)
    base_span = float(np.max(base_scores) - np.min(base_scores))
    tie_fragility_mode = bool(base_span <= 1e-12)
    sigma = float(max(noise_sigma_fraction, 0.0) * max(base_span, 1e-9))

    if trials <= 0:
        default = {lk: 1.0 if i < target_size else 0.0 for i, lk in enumerate(lane_keys)}
        return default, {
            "enabled": False,
            "reason": "trials_lte_zero",
            "n_candidates": len(candidates_sorted),
            "target_size": int(target_size),
            "trials": int(trials),
            "noise_sigma_fraction": float(noise_sigma_fraction),
            "noise_sigma": float(sigma),
            "score_span": float(base_span),
        }

    tie_tuples = [
        (
            fam_rank.get(str(r.get("family") or ""), 999),
            anc_rank.get(str(r.get("anchor") or ""), 999),
            int(str(r.get("xi") or "0")),
            int(str(r.get("z") or "0")),
            int(r.get("rerun") or 1),
            str(r.get("lane_key") or ""),
        )
        for r in candidates_sorted
    ]

    base_selected = set(lane_keys[:target_size])
    counts: Counter[str] = Counter()
    jaccards: list[float] = []
    rng = np.random.default_rng(int(rng_seed))

    for _ in range(int(trials)):
        noise = rng.normal(loc=0.0, scale=sigma, size=len(candidates_sorted)) if sigma > 0.0 else 0.0
        if isinstance(noise, float):
            perturbed = base_scores
        else:
            perturbed = base_scores + noise
        order = sorted(
            range(len(candidates_sorted)),
            key=lambda i: (-float(perturbed[i]), tie_tuples[i]),
        )
        sel_idx = order[:target_size]
        sel_keys = {lane_keys[i] for i in sel_idx}
        for lk in sel_keys:
            counts[lk] += 1
        union_n = len(base_selected.union(sel_keys))
        j = 1.0 if union_n == 0 else float(len(base_selected.intersection(sel_keys)) / union_n)
        jaccards.append(j)

    stability = {lk: float(counts.get(lk, 0) / float(trials)) for lk in lane_keys}
    diag = {
        "enabled": True,
        "n_candidates": len(candidates_sorted),
        "target_size": int(target_size),
        "trials": int(trials),
        "noise_sigma_fraction": float(noise_sigma_fraction),
        "noise_sigma": float(sigma),
        "score_span": float(base_span),
        "tie_fragility_mode": tie_fragility_mode,
        "base_selected_size": int(len(base_selected)),
        "subset_jaccard_to_base_mean": float(np.mean(jaccards)) if jaccards else None,
        "subset_jaccard_to_base_p10": float(np.quantile(np.asarray(jaccards, dtype=float), 0.10)) if jaccards else None,
        "subset_jaccard_to_base_p50": float(np.quantile(np.asarray(jaccards, dtype=float), 0.50)) if jaccards else None,
        "subset_jaccard_to_base_p90": float(np.quantile(np.asarray(jaccards, dtype=float), 0.90)) if jaccards else None,
    }
    return stability, diag


def _p2_assign_band_from_policy(
    prob_by_class: dict[str, float],
    p2_band_policy: dict[str, Any],
) -> tuple[str, str]:
    rules = [x for x in (p2_band_policy.get("assignment_rules_structured") or []) if isinstance(x, dict)]
    for idx, rule in enumerate(rules):
        target = str(rule.get("target_band") or "")
        expr = str(rule.get("rule") or "").strip()
        if not target or not expr:
            continue
        if expr == "default_else":
            return target, f"rule_{idx}:default_else"
        m_single = re.match(r"^p_([a-z0-9_]+)\s*>=\s*([0-9]*\.?[0-9]+)$", expr)
        if m_single:
            cls = m_single.group(1)
            thr = float(m_single.group(2))
            if float(prob_by_class.get(cls, 0.0)) >= thr:
                return target, f"rule_{idx}:{expr}"
            continue
        m_sum = re.match(
            r"^\(p_([a-z0-9_]+)\s*\+\s*p_([a-z0-9_]+)\)\s*>=\s*([0-9]*\.?[0-9]+)$",
            expr,
        )
        if m_sum:
            cls1 = m_sum.group(1)
            cls2 = m_sum.group(2)
            thr = float(m_sum.group(3))
            if (float(prob_by_class.get(cls1, 0.0)) + float(prob_by_class.get(cls2, 0.0))) >= thr:
                return target, f"rule_{idx}:{expr}"
            continue
        raise ValueError(f"Unsupported p2 band rule expression (fail-closed): {expr}")
    raise ValueError("No p2 assignment rule matched (fail-closed)")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--target-prepare-dataset-json", default=DEFAULT_TARGET_DATASET_JSON)
    ap.add_argument("--target-prepare-lane-rows-jsonl", default=DEFAULT_TARGET_ROWS_JSONL)

    ap.add_argument("--p1-model-card-json", default=DEFAULT_P1_CARD)
    ap.add_argument("--p1-model-bundle-json", default=DEFAULT_P1_BUNDLE)
    ap.add_argument("--p1-training-rows-jsonl", default=DEFAULT_P1_TRAIN_ROWS)

    ap.add_argument("--p2-model-card-json", default=DEFAULT_P2_CARD)
    ap.add_argument("--p2-model-bundle-json", default=DEFAULT_P2_BUNDLE)
    ap.add_argument("--p2-training-rows-jsonl", default=DEFAULT_P2_TRAIN_ROWS)

    ap.add_argument("--combo-json", default=DEFAULT_COMBO_JSON)
    ap.add_argument("--shift-policy", default=DEFAULT_SHIFT_POLICY)
    ap.add_argument("--probability-policy", default=DEFAULT_PROB_POLICY)
    ap.add_argument("--shift-profile", default="strict")
    ap.add_argument("--target-program", default="24F-B1")
    ap.add_argument("--target-dispatch-run", default="R1-cell1")
    ap.add_argument("--stability-trials", type=int, default=200)
    ap.add_argument("--stability-noise-sigma-fraction", type=float, default=0.01)
    ap.add_argument("--stability-core-threshold", type=float, default=0.80)
    ap.add_argument("--stability-random-seed", type=int, default=24)

    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    target_dataset = _read_json((ROOT / args.target_prepare_dataset_json).resolve())
    target_rows = _read_jsonl((ROOT / args.target_prepare_lane_rows_jsonl).resolve())

    p1_card = _read_json((ROOT / args.p1_model_card_json).resolve())
    p1_bundle = _read_json((ROOT / args.p1_model_bundle_json).resolve())
    p1_train_rows = _read_jsonl((ROOT / args.p1_training_rows_jsonl).resolve())

    p2_card = _read_json((ROOT / args.p2_model_card_json).resolve())
    p2_bundle = _read_json((ROOT / args.p2_model_bundle_json).resolve())
    p2_train_rows = _read_jsonl((ROOT / args.p2_training_rows_jsonl).resolve())

    combo = _read_json((ROOT / args.combo_json).resolve())
    shift_policy = _read_json((ROOT / args.shift_policy).resolve())
    prob_policy = _read_json((ROOT / args.probability_policy).resolve())

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    if str(target_dataset.get("schema_id") or "") != "p24g_prepare_feature_dataset_v1":
        raise ValueError("target prepare dataset must be p24g_prepare_feature_dataset_v1")
    if str((p1_card.get("scope") or {}).get("mode") or "") != "pre_execute_forecast":
        raise ValueError("P1 model card must be pre_execute_forecast")
    if str((p2_card.get("scope") or {}).get("mode") or "") != "pre_execute_forecast":
        raise ValueError("P2 model card must be pre_execute_forecast")

    shift_norm = shift_policy.get("normative_rules") or {}
    profiles = shift_norm.get("profiles") or {}
    profile = profiles.get(args.shift_profile)
    if not isinstance(profile, dict):
        raise ValueError(f"Unsupported shift profile: {args.shift_profile}")

    p1_model = p1_bundle.get("selected_model_primary") or {}
    p1_encoder = p1_model.get("encoder") or {}
    p1_model_type = str(p1_model.get("model_type") or "")
    p1_feats = [str(x) for x in (p1_encoder.get("numeric_features") or [])]
    p1_means = {str(k): float(v) for k, v in (p1_encoder.get("scaler_means") or {}).items()}
    p1_stds = {str(k): float(v) for k, v in (p1_encoder.get("scaler_stds") or {}).items()}
    p1_family_order = [str(x) for x in (p1_encoder.get("family_order") or [])]
    p1_anchor_order = [str(x) for x in (p1_encoder.get("anchor_order") or [])]
    p1_include_context = bool(p1_encoder.get("include_context"))
    p1_include_interactions = bool(p1_encoder.get("include_interactions"))
    p1_coef_rows = p1_model.get("coef_rows_with_intercept") or []
    if len(p1_coef_rows) != 1:
        raise ValueError("Expected single-row binary logistic coefficient matrix for P1")
    p1_coef = np.asarray(p1_coef_rows[0], dtype=float)
    p1_coef_feature_names = [str(x) for x in (p1_model.get("coef_feature_names") or [])]
    if p1_coef_feature_names and p1_coef_feature_names[0] == "intercept":
        p1_required_encoded_features = p1_coef_feature_names[1:]
    else:
        p1_required_encoded_features = []
    if p1_model_type != "sklearn_logistic_regression_l2":
        raise ValueError(f"Unsupported P1 model_type for apply: {p1_model_type}")

    p2_model = p2_bundle.get("selected_model") or {}
    p2_encoder = p2_model.get("encoder") or {}
    p2_model_type = str(p2_model.get("model_type") or "")
    p2_feats = [str(x) for x in (p2_encoder.get("numeric_features") or [])]
    p2_means = {str(k): float(v) for k, v in (p2_encoder.get("scaler_means") or {}).items()}
    p2_stds = {str(k): float(v) for k, v in (p2_encoder.get("scaler_stds") or {}).items()}
    p2_family_order = [str(x) for x in (p2_encoder.get("family_order") or [])]
    p2_anchor_order = [str(x) for x in (p2_encoder.get("anchor_order") or [])]
    p2_include_context = bool(p2_encoder.get("include_context"))
    p2_include_interactions = bool(p2_encoder.get("include_interactions"))
    p2_estimator_params = p2_model.get("estimator_params") or {}
    p2_score_map_src = p2_model.get("score_map") if isinstance(p2_model.get("score_map"), dict) else p2_bundle.get("score_map")
    p2_score_map = {str(k): float(v) for k, v in (p2_score_map_src or {}).items()}
    if p1_feats != p2_feats:
        raise ValueError("P1/P2 numeric feature surfaces differ; expected aligned core features")
    core_feats = p1_feats

    # Rebuild P1 encoded matrices for inference from serialized encoder/config.
    x_p1_train_enc, p1_enc_feature_names, miss_p1_train = _encode_with_context(
        p1_train_rows,
        numeric_features=p1_feats,
        scaler_means=p1_means,
        scaler_stds=p1_stds,
        family_order=p1_family_order,
        anchor_order=p1_anchor_order,
        include_context=p1_include_context,
        include_interactions=p1_include_interactions,
    )
    if any(miss for miss in miss_p1_train):
        raise ValueError("P1 training rows contain missing required core features")
    if not p1_required_encoded_features:
        p1_required_encoded_features = list(p1_enc_feature_names)
    x_p1_train = _select_feature_columns(
        x_p1_train_enc,
        encoded_feature_names=p1_enc_feature_names,
        required_feature_names=p1_required_encoded_features,
    )
    if int(p1_coef.size) != (1 + int(x_p1_train.shape[1])):
        raise ValueError("P1 coefficient size mismatch against encoded feature count")

    # Refit selected P2 model deterministically from training rows and serialized estimator params.
    x_p2_train_enc, _, miss_p2_train = _encode_with_context(
        p2_train_rows,
        numeric_features=p2_feats,
        scaler_means=p2_means,
        scaler_stds=p2_stds,
        family_order=p2_family_order,
        anchor_order=p2_anchor_order,
        include_context=p2_include_context,
        include_interactions=p2_include_interactions,
    )
    if any(miss for miss in miss_p2_train):
        raise ValueError("P2 training rows contain missing required core features")
    y_p2_train = [str(r.get("p2_target_score_band") or "") for r in p2_train_rows]
    if any(not y for y in y_p2_train):
        raise ValueError("P2 training rows missing p2_target_score_band")
    if p2_model_type == "sklearn_tree_classifier":
        p2_clf = DecisionTreeClassifier(**p2_estimator_params)
    elif p2_model_type == "sklearn_multinomial_logistic":
        p2_clf = LogisticRegression(**p2_estimator_params)
    else:
        raise ValueError(f"Unsupported P2 model_type for apply: {p2_model_type}")
    p2_clf.fit(x_p2_train_enc, y_p2_train)
    p2_class_order = [str(x) for x in p2_clf.classes_]

    # Shift reference against P1 training rows (A2 deterministic pool).
    x_ref, miss_ref = _standardize_matrix(p1_train_rows, core_feats, p1_means, p1_stds)
    if any(miss for miss in miss_ref):
        raise ValueError("P1 training rows contain missing required core features")

    ref_raw = np.asarray(
        [[float(r.get(f)) for f in core_feats] for r in p1_train_rows],
        dtype=float,
    )
    ref_q01 = np.quantile(ref_raw, 0.01, axis=0)
    ref_q99 = np.quantile(ref_raw, 0.99, axis=0)

    ref_nn = []
    for i in range(x_ref.shape[0]):
        d = np.sqrt(np.sum((x_ref - x_ref[i]) ** 2, axis=1))
        d[i] = np.inf
        ref_nn.append(float(np.min(d)))
    training_p95_nn = float(np.quantile(np.asarray(ref_nn, dtype=float), 0.95))
    nn_mult = float(profile.get("nn_distance_threshold_multiplier_over_training_p95", 1.1))
    nn_threshold = training_p95_nn * nn_mult

    # Support counts from A2 training reference.
    fam_counts = Counter(str(r.get("family") or "") for r in p1_train_rows)
    anc_counts = Counter(str(r.get("anchor") or "") for r in p1_train_rows)
    fam_anc_counts = Counter(
        (str(r.get("family") or ""), str(r.get("anchor") or "")) for r in p1_train_rows
    )

    # Blend normalization anchored on training predictions.
    p1_train_logit = p1_coef[0] + x_p1_train.dot(p1_coef[1:])
    p1_train_prob = _sigmoid(p1_train_logit)
    p2_train_proba = p2_clf.predict_proba(x_p2_train_enc)
    p2_train_expected = np.asarray(
        [
            float(sum(float(pr[j]) * float(p2_score_map.get(p2_class_order[j], 0.0)) for j in range(len(p2_class_order))))
            for pr in p2_train_proba
        ],
        dtype=float,
    )

    p1_min = float(np.min(p1_train_prob))
    p1_max = float(np.max(p1_train_prob))
    p2_min = float(np.min(p2_train_expected))
    p2_max = float(np.max(p2_train_expected))
    p1_span = max(p1_max - p1_min, 1e-9)
    p2_span = max(p2_max - p2_min, 1e-9)

    best_blend = combo.get("best_blend") or {}
    w_p1 = float(best_blend.get("weight_p1") or 0.05)
    w_p2 = float(best_blend.get("weight_p2") or 0.95)

    p1_struct = (
        ((prob_policy.get("normative_rules") or {}).get("p1_probability_decision_thresholds") or {})
        .get("decision_rules_structured")
        or []
    )
    p2_assign_policy = ((prob_policy.get("normative_rules") or {}).get("p2_band_assignment") or {})
    subset_policy = ((prob_policy.get("normative_rules") or {}).get("first_execute_subset_selection") or {})
    ranking_score_map = ((subset_policy.get("ranking_score") or {}).get("p2_band_numeric_score_map") or {})
    high_bands, p1_threshold_for_high = _parse_subset_eligibility(subset_policy)

    pre_filter = subset_policy.get("pre_filter") or {}
    reject_support_status_values = set(str(x) for x in (pre_filter.get("reject_support_status_values") or []))
    require_shift_false = bool(pre_filter.get("require_distribution_shift_warning_false"))

    subset_rule = subset_policy.get("subset_size_rule") or {}
    base_fraction = float(subset_rule.get("base_fraction_of_eligible") or 0.33)
    min_size = int(subset_rule.get("min_size") or 4)
    max_size = int(subset_rule.get("max_size") or 12)

    backfill_rule = subset_policy.get("backfill_rule") or {}
    backfill_enabled = bool(backfill_rule.get("enabled_if_selected_count_below_target"))
    backfill_threshold = _parse_backfill_threshold(backfill_rule)

    manual_review_policy = ((prob_policy.get("normative_rules") or {}).get("manual_review_execute_tranche") or {})
    manual_review_enabled = bool(manual_review_policy.get("enabled"))
    manual_source_partition = str(
        manual_review_policy.get("source_partition") or "high_score_but_advisory_only_due_to_shift"
    )
    manual_require_shift_true = bool(manual_review_policy.get("require_distribution_shift_warning_true", True))
    manual_require_high_score_true = bool(manual_review_policy.get("require_high_score_flag_true", True))
    manual_reject_support_status_values = set(
        str(x) for x in (manual_review_policy.get("reject_support_status_values") or [])
    )
    manual_size_rule = manual_review_policy.get("size_rule") or {}
    manual_base_fraction = float(manual_size_rule.get("base_fraction_of_partition") or 0.33)
    manual_min_size = int(manual_size_rule.get("min_size") or 0)
    manual_max_size = int(manual_size_rule.get("max_size") or 4)
    manual_discovery_fallback = manual_review_policy.get("discovery_fallback") or {}
    fallback_enabled = bool(manual_discovery_fallback.get("enabled"))
    fallback_activate_if_manual_empty = bool(manual_discovery_fallback.get("activate_if_manual_review_empty", True))
    fallback_require_small_sample_family = bool(
        manual_discovery_fallback.get("require_small_sample_family", True)
    )
    fallback_require_historically_narrow_or_small_sample = bool(
        manual_discovery_fallback.get("require_historically_narrow_or_small_sample", True)
    )
    fallback_historically_narrow_family_ids = {
        str(x) for x in (manual_discovery_fallback.get("historically_narrow_family_ids") or [])
    }
    fallback_small_sample_family_threshold = int(
        manual_discovery_fallback.get("small_sample_family_threshold")
        or int(profile.get("min_support_by_family", 10))
    )
    fallback_require_shift_or_uncertain = bool(
        manual_discovery_fallback.get("require_shift_warning_or_uncertain", True)
    )
    fallback_uncertain_p1_bands = set(
        str(x) for x in (manual_discovery_fallback.get("uncertain_p1_bands") or ["uncertain", "dark_tentative"])
    )
    fallback_min_p1_prob = float(manual_discovery_fallback.get("min_p1_prob_sustained") or 0.0)
    fallback_min_blended = manual_discovery_fallback.get("min_blended_ranking_score")
    fallback_min_blended_score = None if fallback_min_blended is None else float(fallback_min_blended)
    fallback_reject_support_status_values = set(
        str(x) for x in (manual_discovery_fallback.get("reject_support_status_values") or [])
    )
    fallback_size_rule = manual_discovery_fallback.get("size_rule") or {}
    fallback_base_fraction = float(fallback_size_rule.get("base_fraction_of_candidates") or 0.25)
    fallback_min_size = int(fallback_size_rule.get("min_size") or 1)
    fallback_max_size = int(fallback_size_rule.get("max_size") or 2)

    tie_order = [str(x) for x in (subset_policy.get("tie_break_order") or [])]
    fam_order = ["cell1", "iii1", "z2c", "s6"]
    anc_order = ["anchora", "anchorb", "anchorc"]
    for spec in tie_order:
        if spec.startswith("family_order("):
            fam_order = _parse_order_list(spec, "family_order", fam_order)
        elif spec.startswith("anchor_order("):
            anc_order = _parse_order_list(spec, "anchor_order", anc_order)
    fam_rank = {x: i for i, x in enumerate(fam_order)}
    anc_rank = {x: i for i, x in enumerate(anc_order)}

    # Fail-closed pre-score exclusions for malformed identity or missing required core features.
    rows_to_score: list[dict[str, Any]] = []
    rows_to_score_source_idx: list[int] = []
    excluded_rows: list[dict[str, Any]] = []
    for idx, row in enumerate(target_rows):
        fam = str(row.get("family") or "")
        anc = str(row.get("anchor") or "")
        xi = str(row.get("xi") or "")
        z = str(row.get("z") or "")
        reasons: list[str] = []
        if not fam or not anc or not xi or not z:
            reasons.append("missing_lane_identity_field")
        missing_core = [feat for feat in core_feats if _safe_float(row.get(feat)) is None]
        if missing_core:
            reasons.append("missing_required_portable_core_feature")
        if reasons:
            excluded_rows.append(
                {
                    "source_row_index": idx,
                    "lane_key": _lane_key(row),
                    "family": fam,
                    "anchor": anc,
                    "xi": str(xi).zfill(3),
                    "z": str(z).zfill(3),
                    "reason_codes": reasons,
                    "missing_features": missing_core,
                }
            )
        else:
            rows_to_score.append(row)
            rows_to_score_source_idx.append(idx)

    if not rows_to_score:
        raise ValueError("No rows remain after pre-score exclusions")

    # Predict target rows.
    x_target_core, miss_target_core = _standardize_matrix(rows_to_score, core_feats, p1_means, p1_stds)
    x_target_p1_enc, p1_target_feature_names, miss_target_p1 = _encode_with_context(
        rows_to_score,
        numeric_features=p1_feats,
        scaler_means=p1_means,
        scaler_stds=p1_stds,
        family_order=p1_family_order,
        anchor_order=p1_anchor_order,
        include_context=p1_include_context,
        include_interactions=p1_include_interactions,
    )
    x_target_p1 = _select_feature_columns(
        x_target_p1_enc,
        encoded_feature_names=p1_target_feature_names,
        required_feature_names=p1_required_encoded_features,
    )
    raw_target = np.asarray(
        [[float(r.get(f)) for f in core_feats] for r in rows_to_score],
        dtype=float,
    )
    p1_logit = p1_coef[0] + x_target_p1.dot(p1_coef[1:])
    p1_prob = _sigmoid(p1_logit)

    x_target_p2, _, miss_target_p2 = _encode_with_context(
        rows_to_score,
        numeric_features=p2_feats,
        scaler_means=p2_means,
        scaler_stds=p2_stds,
        family_order=p2_family_order,
        anchor_order=p2_anchor_order,
        include_context=p2_include_context,
        include_interactions=p2_include_interactions,
    )
    p2_proba = p2_clf.predict_proba(x_target_p2)

    rows_out: list[dict[str, Any]] = []
    for i, row in enumerate(rows_to_score):
        source_row_index = int(rows_to_score_source_idx[i])
        lane_key = _lane_key(row)
        fam = str(row.get("family") or "")
        anc = str(row.get("anchor") or "")
        xi = str(row.get("xi") or "").zfill(3)
        z = str(row.get("z") or "").zfill(3)
        rerun = int(_safe_float(row.get("rerun")) or 1)

        missing_feats = sorted(set(miss_target_core[i] + miss_target_p1[i] + miss_target_p2[i]))
        missing_count = len(missing_feats)

        vraw = raw_target[i]
        out_mask = (vraw < ref_q01) | (vraw > ref_q99)
        out_fraction = float(np.sum(out_mask) / max(len(core_feats), 1))
        d = np.sqrt(np.sum((x_ref - x_target_core[i]) ** 2, axis=1))
        nn_distance = float(np.min(d))

        n_support_family = int(fam_counts.get(fam, 0))
        n_support_anchor = int(anc_counts.get(anc, 0))
        n_support_family_anchor = int(fam_anc_counts.get((fam, anc), 0))

        reasons: list[str] = []
        if missing_count > int(profile.get("missing_required_feature_count_gt", 0)):
            reasons.append("missing_required_feature")
        if out_fraction > float(profile.get("max_out_of_range_feature_fraction", 0.05)):
            reasons.append("feature_out_of_support")
        if nn_distance > nn_threshold:
            reasons.append("distance_out_of_support")
        if n_support_family < int(profile.get("min_support_by_family", 10)):
            reasons.append("under_supported_family")
        if n_support_anchor < int(profile.get("min_support_by_anchor", 10)):
            reasons.append("under_supported_anchor")
        if n_support_family_anchor < int(profile.get("min_support_by_family_anchor", 6)):
            reasons.append("under_supported_family_anchor")

        distribution_shift_warning = bool(reasons)
        support_status = "supported"
        if any(r.startswith("under_supported_") for r in reasons):
            support_status = "bounded_small_sample"
        elif distribution_shift_warning:
            support_status = "out_of_support"

        p1p = float(p1_prob[i])
        p1_decision_band = _p1_band(p1p, p1_struct)

        prob_row = p2_proba[i]
        p2_prob_by_class = {cls: float(prob_row[j]) for j, cls in enumerate(p2_class_order)}
        p2_assigned_band, p2_rule_hit = _p2_assign_band_from_policy(p2_prob_by_class, p2_assign_policy)
        p2_expected_score = float(sum(float(prob_row[j]) * float(p2_score_map.get(p2_class_order[j], 0.0)) for j in range(len(p2_class_order))))
        p2_band_numeric_score = float(ranking_score_map.get(p2_assigned_band, p2_score_map.get(p2_assigned_band, 0.0)))

        p1_norm = float((p1p - p1_min) / p1_span)
        p2_norm = float((p2_expected_score - p2_min) / p2_span)
        blend_score = float((w_p1 * p1_norm) + (w_p2 * p2_norm))
        policy_ranking_score = float((0.65 * p2_band_numeric_score) + (0.35 * p1p))

        high_score_flag = bool((p2_assigned_band in high_bands) and (p1p >= p1_threshold_for_high))
        advisory_only = bool(distribution_shift_warning)

        group = "not_high_score"
        if high_score_flag and not advisory_only:
            group = "high_score_and_supported"
        elif high_score_flag and advisory_only:
            group = "high_score_but_advisory_only_due_to_shift"

        rows_out.append(
            {
                "lane_key": lane_key,
                "source_row_index": source_row_index,
                "family": fam,
                "anchor": anc,
                "xi": xi,
                "z": z,
                "rerun": rerun,
                "homeostat_mode": str(row.get("homeostat_mode") or ""),
                "p1_prob_sustained": p1p,
                "assigned_p1_decision_band": p1_decision_band,
                "p2_probabilities": {
                    "p_strong_candidate": float(p2_prob_by_class.get("strong_candidate", 0.0)),
                    "p_promising_but_conditional": float(p2_prob_by_class.get("promising_but_conditional", 0.0)),
                    "p_narrow_microregime_only": float(p2_prob_by_class.get("narrow_microregime_only", 0.0)),
                    "p_recovery_candidate": float(p2_prob_by_class.get("recovery_candidate", 0.0)),
                    "p_poor_candidate": float(p2_prob_by_class.get("poor_candidate", 0.0)),
                },
                "assigned_p2_score_band": p2_assigned_band,
                "p2_assignment_rule_hit": p2_rule_hit,
                "p2_expected_score": p2_expected_score,
                "p2_band_numeric_score": p2_band_numeric_score,
                "blended_ranking_score": blend_score,
                "policy_ranking_score": policy_ranking_score,
                "distribution_shift_warning": distribution_shift_warning,
                "warning_reason_codes": reasons,
                "support_status": support_status,
                "advisory_only": advisory_only,
                "n_support_family": n_support_family,
                "n_support_anchor": n_support_anchor,
                "n_support_family_anchor": n_support_family_anchor,
                "out_of_range_feature_fraction": out_fraction,
                "nn_distance": nn_distance,
                "nn_distance_threshold": nn_threshold,
                "training_p95_nn_distance": training_p95_nn,
                "high_score_group": group,
                "high_score_flag": high_score_flag,
                "decision_trace": {
                    "mode": "pre_execute_forecast",
                    "active_policy_ids": {
                        "shift_warning_threshold_policy": str(shift_policy.get("policy_id") or ""),
                        "probability_to_band_mapping_policy": str(prob_policy.get("policy_id") or ""),
                        "p1_model_card_schema": str(p1_card.get("schema_id") or ""),
                        "p2_model_card_schema": str(p2_card.get("schema_id") or ""),
                        "combo_schema": str(combo.get("schema_id") or ""),
                    },
                    "blend_weights": {"weight_p1": w_p1, "weight_p2": w_p2},
                    "strict_shift_profile": args.shift_profile,
                },
            }
        )

    # Governed subset selection.
    def _sort_key(r: dict[str, Any]) -> tuple[Any, ...]:
        return (
            -float(r["blended_ranking_score"]),
            fam_rank.get(str(r["family"]), 999),
            anc_rank.get(str(r["anchor"]), 999),
            int(str(r.get("xi") or "0")),
            int(str(r.get("z") or "0")),
            int(r.get("rerun") or 1),
            str(r.get("lane_key") or ""),
        )

    rows_sorted = sorted(rows_out, key=_sort_key)
    supported_high = [r for r in rows_sorted if r["high_score_group"] == "high_score_and_supported"]
    advisory_high = [r for r in rows_sorted if r["high_score_group"] == "high_score_but_advisory_only_due_to_shift"]

    candidates = []
    for r in rows_sorted:
        if not bool(r.get("high_score_flag")):
            continue
        if str(r.get("support_status") or "") in reject_support_status_values:
            continue
        if require_shift_false and bool(r.get("distribution_shift_warning")):
            continue
        candidates.append(r)

    n_eligible = len(candidates)
    target_size = _compute_target_size(
        n_eligible=n_eligible,
        base_fraction=base_fraction,
        min_size=min_size,
        max_size=max_size,
    )
    stability_scores_by_lane, stability_diag = _selection_stability_simulation(
        candidates,
        target_size=target_size,
        trials=int(args.stability_trials),
        noise_sigma_fraction=float(args.stability_noise_sigma_fraction),
        rng_seed=int(args.stability_random_seed),
        fam_rank=fam_rank,
        anc_rank=anc_rank,
    )
    stability_core_threshold = float(args.stability_core_threshold)

    selected = candidates[:target_size]
    selected_lane_keys = set(str(r["lane_key"]) for r in selected)
    backfill_used = False
    if backfill_enabled and len(selected) < target_size:
        backfill_pool = [
            r
            for r in rows_sorted
            if (str(r["lane_key"]) not in selected_lane_keys)
            and (not bool(r.get("distribution_shift_warning")))
            and (str(r.get("support_status") or "") not in reject_support_status_values)
            and (float(r.get("p1_prob_sustained") or 0.0) >= backfill_threshold)
        ]
        need = target_size - len(selected)
        if need > 0 and backfill_pool:
            backfill_used = True
            selected.extend(backfill_pool[:need])
            selected_lane_keys = set(str(r["lane_key"]) for r in selected)

    for r in rows_out:
        lk = str(r["lane_key"])
        included = bool(lk in selected_lane_keys)
        r["subset_inclusion_decision"] = "include" if included else "exclude"
        r["subset_membership"] = included
        stability_score = stability_scores_by_lane.get(lk)
        r["selection_stability_score"] = None if stability_score is None else float(stability_score)
        stable_core_selected = bool(
            included and (stability_score is not None) and (float(stability_score) >= stability_core_threshold)
        )
        unstable_fringe_selected = bool(included and not stable_core_selected)
        if stable_core_selected:
            stability_tier = "stable_core_selected"
        elif unstable_fringe_selected:
            stability_tier = "unstable_fringe_selected"
        else:
            stability_tier = "not_selected"
        r["stable_core_selected"] = stable_core_selected
        r["unstable_fringe_selected"] = unstable_fringe_selected
        r["selection_stability_tier"] = stability_tier
        if included:
            reason = "eligible_and_ranked_within_target_size"
        elif not bool(r.get("high_score_flag")):
            reason = "eligibility_not_met"
        elif str(r.get("support_status") or "") in reject_support_status_values:
            reason = "rejected_support_status"
        elif require_shift_false and bool(r.get("distribution_shift_warning")):
            reason = "rejected_distribution_shift_warning"
        else:
            reason = "below_rank_cutoff"
        r["subset_inclusion_decision_reason"] = reason
        r["subset_recommendation_rank"] = None

    selected_sorted = sorted([r for r in rows_out if r["subset_membership"]], key=_sort_key)
    for idx, r in enumerate(selected_sorted, start=1):
        r["subset_recommendation_rank"] = idx

    # Bounded manual-review tranche from advisory-only high-score rows.
    manual_candidates: list[dict[str, Any]] = []
    manual_selection_source = "policy_disabled"
    manual_fallback_used = False
    manual_discovery_candidate_count = 0
    manual_effective_base_fraction = manual_base_fraction
    manual_effective_min_size = manual_min_size
    manual_effective_max_size = manual_max_size
    if manual_review_enabled:
        manual_selection_source = "high_score_partition"
        for r in rows_sorted:
            if manual_require_high_score_true and not bool(r.get("high_score_flag")):
                continue
            if str(r.get("high_score_group") or "") != manual_source_partition:
                continue
            if manual_require_shift_true and not bool(r.get("distribution_shift_warning")):
                continue
            if str(r.get("support_status") or "") in manual_reject_support_status_values:
                continue
            manual_candidates.append(r)

        should_activate_fallback = (
            fallback_enabled and ((len(manual_candidates) == 0 and fallback_activate_if_manual_empty) or not fallback_activate_if_manual_empty)
        )
        if should_activate_fallback:
            discovery_candidates: list[dict[str, Any]] = []
            for r in rows_sorted:
                if str(r.get("lane_key") or "") in selected_lane_keys:
                    continue
                if str(r.get("support_status") or "") in fallback_reject_support_status_values:
                    continue
                fam = str(r.get("family") or "")
                is_small_sample_family = bool(
                    fallback_require_small_sample_family
                    and int(r.get("n_support_family") or 0) < fallback_small_sample_family_threshold
                )
                is_historically_narrow = bool(fam in fallback_historically_narrow_family_ids)
                if fallback_require_historically_narrow_or_small_sample and not (
                    is_historically_narrow or is_small_sample_family
                ):
                    continue
                p1_band = str(r.get("assigned_p1_decision_band") or "")
                shift_or_uncertain = bool(r.get("distribution_shift_warning")) or (p1_band in fallback_uncertain_p1_bands)
                if fallback_require_shift_or_uncertain and not shift_or_uncertain:
                    continue
                if float(r.get("p1_prob_sustained") or 0.0) < fallback_min_p1_prob:
                    continue
                if fallback_min_blended_score is not None and float(r.get("blended_ranking_score") or 0.0) < fallback_min_blended_score:
                    continue
                discovery_candidates.append(r)
            manual_discovery_candidate_count = len(discovery_candidates)
            if discovery_candidates:
                manual_fallback_used = True
                manual_selection_source = "discovery_fallback"
                manual_candidates = discovery_candidates
                manual_effective_base_fraction = fallback_base_fraction
                manual_effective_min_size = fallback_min_size
                manual_effective_max_size = fallback_max_size

    manual_target_size = _compute_target_size(
        n_eligible=len(manual_candidates),
        base_fraction=manual_effective_base_fraction,
        min_size=manual_effective_min_size,
        max_size=manual_effective_max_size,
    )
    manual_selected = manual_candidates[:manual_target_size]
    manual_selected_lane_keys = set(str(r["lane_key"]) for r in manual_selected)
    manual_candidate_lane_keys = set(str(r["lane_key"]) for r in manual_candidates)
    overlap = selected_lane_keys.intersection(manual_selected_lane_keys)
    if overlap:
        overlap_preview = ", ".join(sorted(overlap)[:5])
        raise ValueError(
            "Manual-review tranche overlaps automatic subset selection (contract violation): "
            f"{overlap_preview}"
        )

    for r in rows_out:
        lk = str(r["lane_key"])
        manual_included = bool(lk in manual_selected_lane_keys)
        r["manual_review_tranche_membership"] = manual_included
        r["manual_review_tranche_source"] = manual_selection_source if manual_included else "none"
        if manual_included:
            if manual_selection_source == "discovery_fallback":
                manual_reason = "discovery_fallback_ranked_within_manual_review_target"
            else:
                manual_reason = "advisory_high_ranked_within_manual_review_target"
        elif not manual_review_enabled:
            manual_reason = "manual_review_policy_disabled"
        elif manual_selection_source == "discovery_fallback":
            if lk not in manual_candidate_lane_keys:
                manual_reason = "manual_review_discovery_fallback_filter_not_met"
            else:
                manual_reason = "manual_review_discovery_fallback_below_rank_cutoff"
        elif manual_require_high_score_true and not bool(r.get("high_score_flag")):
            manual_reason = "manual_review_high_score_required"
        elif str(r.get("high_score_group") or "") != manual_source_partition:
            manual_reason = "manual_review_source_partition_mismatch"
        elif manual_require_shift_true and not bool(r.get("distribution_shift_warning")):
            manual_reason = "manual_review_requires_shift_warning_true"
        elif str(r.get("support_status") or "") in manual_reject_support_status_values:
            manual_reason = "manual_review_rejected_support_status"
        else:
            manual_reason = "manual_review_below_rank_cutoff"
        r["manual_review_tranche_reason"] = manual_reason
        r["manual_review_tranche_rank"] = None

    manual_selected_sorted = sorted(
        [r for r in rows_out if bool(r.get("manual_review_tranche_membership"))],
        key=_sort_key,
    )
    for idx, r in enumerate(manual_selected_sorted, start=1):
        r["manual_review_tranche_rank"] = idx

    excluded_reason_counts = Counter(code for r in excluded_rows for code in (r.get("reason_codes") or []))
    high_score_total = int(sum(1 for r in rows_out if bool(r.get("high_score_flag"))))
    rejected_by_policy = int(
        sum(
            1
            for r in rows_out
            if bool(r.get("high_score_flag"))
            and (
                bool(r.get("distribution_shift_warning"))
                or str(r.get("support_status") or "") in reject_support_status_values
            )
        )
    )
    low_score_or_noneligible = int(sum(1 for r in rows_out if not bool(r.get("high_score_flag"))))
    target_inputs = target_dataset.get("inputs") or {}

    summary = {
        "schema_id": "p24g_phase4_prepare_apply_forecast_v1",
        "generated_at_utc": _now_utc(),
        "scope": {
            "mode": "pre_execute_forecast",
            "target_program": str(args.target_program),
            "target_dispatch_run": str(args.target_dispatch_run),
            "blend_mode": "bounded_bridge",
            "objective_mode": str(((p2_card.get("scope") or {}).get("objective_mode")) or "unknown"),
            "target_family_scope": sorted(set(str(r.get("family") or "") for r in rows_to_score)),
            "p1_model_id": str(p1_card.get("selected_model_id") or ""),
            "p2a_model_id": str(p2_card.get("selected_model_id") or ""),
        },
        "inputs": {
            "target_prepare_dataset_json": args.target_prepare_dataset_json,
            "target_prepare_lane_rows_jsonl": args.target_prepare_lane_rows_jsonl,
            "target_prepare_summary_scope": list(target_inputs.get("resolved_prepare_summaries") or []),
            "p1_model_card_json": args.p1_model_card_json,
            "p1_model_bundle_json": args.p1_model_bundle_json,
            "p1_training_rows_jsonl": args.p1_training_rows_jsonl,
            "p2_model_card_json": args.p2_model_card_json,
            "p2_model_bundle_json": args.p2_model_bundle_json,
            "p2_training_rows_jsonl": args.p2_training_rows_jsonl,
            "combo_json": args.combo_json,
            "shift_policy": args.shift_policy,
            "probability_policy": args.probability_policy,
            "shift_profile": args.shift_profile,
        },
        "policy_trace": {
            "active_policy_ids": {
                "shift_warning_threshold_policy": str(shift_policy.get("policy_id") or ""),
                "probability_to_band_mapping_policy": str(prob_policy.get("policy_id") or ""),
                "p1_schema_id": str(p1_card.get("schema_id") or ""),
                "p2_schema_id": str(p2_card.get("schema_id") or ""),
                "combo_schema_id": str(combo.get("schema_id") or ""),
            },
            "active_policy_hashes": {
                "shift_warning_threshold_policy": str(shift_policy.get("content_hash_sha256") or ""),
                "probability_to_band_mapping_policy": str(prob_policy.get("content_hash_sha256") or ""),
            },
            "blend_weights": {"weight_p1": w_p1, "weight_p2": w_p2},
            "subset_ranking_mode": "blended_ranking_score",
            "subset_ranking_override": {
                "enabled": True,
                "override_reason": "phase4_lock_use_combo_best_blend",
                "policy_default_formula": str(((subset_policy.get("ranking_score") or {}).get("formula")) or ""),
            },
            "standalone_authority": {
                "p1": False,
                "p2a": False,
                "combined_bridge_component": True,
            },
        },
        "counts": {
            "rows_received": len(target_rows),
            "rows_excluded_before_scoring": len(excluded_rows),
            "rows_scored": len(rows_out),
            "exclusion_reason_counts": dict(excluded_reason_counts),
            "total_lanes_scored": len(rows_out),
            "high_score_total": high_score_total,
            "high_score_and_supported": len(supported_high),
            "high_score_but_advisory_only_due_to_shift": len(advisory_high),
            "rejected_by_shift_or_support_policy": rejected_by_policy,
            "low_score_or_noneligible": low_score_or_noneligible,
            "selected_subset_count": len(selected_sorted),
            "stable_core_selected_count": int(sum(1 for r in rows_out if bool(r.get("stable_core_selected")))),
            "unstable_fringe_selected_count": int(sum(1 for r in rows_out if bool(r.get("unstable_fringe_selected")))),
            "target_subset_size": target_size,
            "backfill_used": backfill_used,
            "manual_review_candidate_count": len(manual_candidates),
            "manual_review_selected_count": len(manual_selected_sorted),
            "manual_review_overlap_with_selected_count": len(overlap),
            "manual_review_fallback_used": manual_fallback_used,
            "manual_review_discovery_candidate_count": manual_discovery_candidate_count,
        },
        "decision_boundaries": {
            "supported_partition_label": "high_score_and_supported",
            "advisory_partition_label": "high_score_but_advisory_only_due_to_shift",
            "shift_warning_overrides_subset_inclusion": True,
            "p1_high_threshold": p1_threshold_for_high,
            "eligible_p2_bands": sorted(high_bands),
            "strict_shift_profile": args.shift_profile,
            "selection_stability_core_threshold": stability_core_threshold,
            "manual_review_partition_label": manual_source_partition,
            "manual_review_requires_manual_authorization": True,
            "manual_review_selection_source": manual_selection_source,
        },
        "stability_diagnostics": {
            **stability_diag,
            "stability_core_threshold": stability_core_threshold,
            "rows_with_stability_score": int(sum(1 for r in rows_out if r.get("selection_stability_score") is not None)),
        },
        "recommended_first_execute_subset": {
            "recommended_size": len(selected_sorted),
            "target_size_rule_output": target_size,
            "memberships": [
                {
                    "rank": int(r["subset_recommendation_rank"]),
                    "lane_key": str(r["lane_key"]),
                    "family": str(r["family"]),
                    "anchor": str(r["anchor"]),
                    "xi": str(r["xi"]),
                    "z": str(r["z"]),
                    "p1_prob_sustained": float(r["p1_prob_sustained"]),
                    "assigned_p2_score_band": str(r["assigned_p2_score_band"]),
                    "blended_ranking_score": float(r["blended_ranking_score"]),
                    "selection_stability_score": r["selection_stability_score"],
                    "selection_stability_tier": str(r["selection_stability_tier"]),
                    "stable_core_selected": bool(r["stable_core_selected"]),
                    "unstable_fringe_selected": bool(r["unstable_fringe_selected"]),
                    "distribution_shift_warning": bool(r["distribution_shift_warning"]),
                    "support_status": str(r["support_status"]),
                    "advisory_only": bool(r["advisory_only"]),
                }
                for r in selected_sorted
            ],
        },
        "manual_review_execute_tranche": {
            "enabled": manual_review_enabled,
            "source_partition": manual_source_partition,
            "selection_source": manual_selection_source,
            "discovery_fallback_used": manual_fallback_used,
            "recommended_size": len(manual_selected_sorted),
            "target_size_rule_output": manual_target_size,
            "automatic_execute_authority": False,
            "requires_manual_review": True,
            "memberships": [
                {
                    "rank": int(r["manual_review_tranche_rank"]),
                    "lane_key": str(r["lane_key"]),
                    "family": str(r["family"]),
                    "anchor": str(r["anchor"]),
                    "xi": str(r["xi"]),
                    "z": str(r["z"]),
                    "p1_prob_sustained": float(r["p1_prob_sustained"]),
                    "assigned_p2_score_band": str(r["assigned_p2_score_band"]),
                    "blended_ranking_score": float(r["blended_ranking_score"]),
                    "distribution_shift_warning": bool(r["distribution_shift_warning"]),
                    "support_status": str(r["support_status"]),
                    "advisory_only": bool(r["advisory_only"]),
                    "manual_review_tranche_source": str(r["manual_review_tranche_source"]),
                    "manual_review_tranche_reason": str(r["manual_review_tranche_reason"]),
                }
                for r in manual_selected_sorted
            ],
        },
        "anchor_summary": {
            anchor: {
                "rows": int(sum(1 for r in rows_out if str(r.get("anchor")) == anchor)),
                "shift_warning": int(
                    sum(
                        1
                        for r in rows_out
                        if str(r.get("anchor")) == anchor and bool(r.get("distribution_shift_warning"))
                    )
                ),
                "supported_high": int(
                    sum(
                        1
                        for r in rows_out
                        if str(r.get("anchor")) == anchor
                        and str(r.get("high_score_group")) == "high_score_and_supported"
                    )
                ),
                "advisory_high": int(
                    sum(
                        1
                        for r in rows_out
                        if str(r.get("anchor")) == anchor
                        and str(r.get("high_score_group")) == "high_score_but_advisory_only_due_to_shift"
                    )
                ),
                "selected": int(
                    sum(1 for r in rows_out if str(r.get("anchor")) == anchor and bool(r.get("subset_membership")))
                ),
                "stable_core_selected": int(
                    sum(1 for r in rows_out if str(r.get("anchor")) == anchor and bool(r.get("stable_core_selected")))
                ),
                "unstable_fringe_selected": int(
                    sum(
                        1
                        for r in rows_out
                        if str(r.get("anchor")) == anchor and bool(r.get("unstable_fringe_selected"))
                    )
                ),
            }
            for anchor in sorted(set(str(r.get("anchor") or "") for r in rows_out))
        },
    }

    _write_json(reports / "p24g_phase4_prepare_apply_forecast_v1.json", summary)
    _write_jsonl(reports / "p24g_phase4_prepare_apply_rows_v1.jsonl", rows_out)
    _write_jsonl(reports / "p24g_phase4_prepare_apply_excluded_rows_v1.jsonl", excluded_rows)

    full_rows_sorted = sorted(rows_out, key=_sort_key)
    full_rows = []
    for r in full_rows_sorted:
        p2p = r.get("p2_probabilities") or {}
        full_rows.append(
            {
                "lane_key": str(r["lane_key"]),
                "family": str(r["family"]),
                "anchor": str(r["anchor"]),
                "xi": str(r["xi"]),
                "z": str(r["z"]),
                "p1_prob_sustained": float(r["p1_prob_sustained"]),
                "assigned_p1_decision_band": str(r["assigned_p1_decision_band"]),
                "p2_prob_strong_candidate": float(p2p.get("p_strong_candidate", 0.0)),
                "p2_prob_promising_but_conditional": float(p2p.get("p_promising_but_conditional", 0.0)),
                "p2_prob_narrow_microregime_only": float(p2p.get("p_narrow_microregime_only", 0.0)),
                "p2_prob_recovery_candidate": float(p2p.get("p_recovery_candidate", 0.0)),
                "p2_prob_poor_candidate": float(p2p.get("p_poor_candidate", 0.0)),
                "assigned_p2_score_band": str(r["assigned_p2_score_band"]),
                "p2_expected_score": float(r["p2_expected_score"]),
                "blended_ranking_score": float(r["blended_ranking_score"]),
                "selection_stability_score": r["selection_stability_score"],
                "selection_stability_tier": str(r["selection_stability_tier"]),
                "stable_core_selected": bool(r["stable_core_selected"]),
                "unstable_fringe_selected": bool(r["unstable_fringe_selected"]),
                "distribution_shift_warning": bool(r["distribution_shift_warning"]),
                "warning_reason_codes": list(r.get("warning_reason_codes") or []),
                "support_status": str(r["support_status"]),
                "advisory_only": bool(r["advisory_only"]),
                "high_score_group": str(r["high_score_group"]),
                "subset_membership": bool(r["subset_membership"]),
                "subset_recommendation_rank": r["subset_recommendation_rank"],
                "subset_inclusion_decision": str(r["subset_inclusion_decision"]),
                "subset_inclusion_decision_reason": str(r["subset_inclusion_decision_reason"]),
                "manual_review_tranche_membership": bool(r["manual_review_tranche_membership"]),
                "manual_review_tranche_source": str(r["manual_review_tranche_source"]),
                "manual_review_tranche_rank": r["manual_review_tranche_rank"],
                "manual_review_tranche_reason": str(r["manual_review_tranche_reason"]),
            }
        )

    full_payload = {
        "schema_id": "p24g_phase4_prepare_full_forecast_v1",
        "generated_at_utc": _now_utc(),
        "parent_forecast_schema_id": "p24g_phase4_prepare_apply_forecast_v1",
        "total_rows": len(full_rows),
        "rows": full_rows,
    }
    _write_json(reports / "p24g_phase4_prepare_full_forecast_v1.json", full_payload)

    csv_lines = []
    csv_lines.append(
        ",".join(
            [
                "lane_key",
                "family",
                "anchor",
                "xi",
                "z",
                "p1_prob_sustained",
                "assigned_p1_decision_band",
                "p2_prob_strong_candidate",
                "p2_prob_promising_but_conditional",
                "p2_prob_narrow_microregime_only",
                "p2_prob_recovery_candidate",
                "p2_prob_poor_candidate",
                "assigned_p2_score_band",
                "p2_expected_score",
                "blended_ranking_score",
                "selection_stability_score",
                "selection_stability_tier",
                "stable_core_selected",
                "unstable_fringe_selected",
                "distribution_shift_warning",
                "warning_reason_codes",
                "support_status",
                "advisory_only",
                "high_score_group",
                "subset_membership",
                "subset_recommendation_rank",
                "subset_inclusion_decision",
                "subset_inclusion_decision_reason",
                "manual_review_tranche_membership",
                "manual_review_tranche_source",
                "manual_review_tranche_rank",
                "manual_review_tranche_reason",
            ]
        )
    )
    for r in full_rows:
        csv_lines.append(
            ",".join(
                [
                    str(r["lane_key"]),
                    str(r["family"]),
                    str(r["anchor"]),
                    str(r["xi"]),
                    str(r["z"]),
                    f"{float(r['p1_prob_sustained']):.10f}",
                    str(r["assigned_p1_decision_band"]),
                    f"{float(r['p2_prob_strong_candidate']):.10f}",
                    f"{float(r['p2_prob_promising_but_conditional']):.10f}",
                    f"{float(r['p2_prob_narrow_microregime_only']):.10f}",
                    f"{float(r['p2_prob_recovery_candidate']):.10f}",
                    f"{float(r['p2_prob_poor_candidate']):.10f}",
                    str(r["assigned_p2_score_band"]),
                    f"{float(r['p2_expected_score']):.10f}",
                    f"{float(r['blended_ranking_score']):.10f}",
                    "" if r["selection_stability_score"] is None else f"{float(r['selection_stability_score']):.10f}",
                    str(r["selection_stability_tier"]),
                    str(bool(r["stable_core_selected"])).lower(),
                    str(bool(r["unstable_fringe_selected"])).lower(),
                    str(bool(r["distribution_shift_warning"])).lower(),
                    ";".join(str(x) for x in (r.get("warning_reason_codes") or [])),
                    str(r["support_status"]),
                    str(bool(r["advisory_only"])).lower(),
                    str(r["high_score_group"]),
                    str(bool(r["subset_membership"])).lower(),
                    "" if r["subset_recommendation_rank"] is None else str(int(r["subset_recommendation_rank"])),
                    str(r["subset_inclusion_decision"]),
                    str(r["subset_inclusion_decision_reason"]),
                    str(bool(r["manual_review_tranche_membership"])).lower(),
                    str(r["manual_review_tranche_source"]),
                    "" if r["manual_review_tranche_rank"] is None else str(int(r["manual_review_tranche_rank"])),
                    str(r["manual_review_tranche_reason"]),
                ]
            )
        )
    _write_text(reports / "p24g_phase4_prepare_full_forecast_v1.csv", "\n".join(csv_lines) + "\n")

    md_full = []
    md_full.append("# p24g_phase4_prepare_full_forecast_v1")
    md_full.append("")
    md_full.append(f"- generated_at_utc: {full_payload['generated_at_utc']}")
    md_full.append(f"- total_rows: {full_payload['total_rows']}")
    md_full.append("")
    md_full.append("## All Lanes")
    for r in full_rows:
        md_full.append(
            f"- lane={r['lane_key']} p1={r['p1_prob_sustained']:.4f} "
            f"p2=[strong:{r['p2_prob_strong_candidate']:.4f},prom:{r['p2_prob_promising_but_conditional']:.4f},"
            f"narrow:{r['p2_prob_narrow_microregime_only']:.4f},recovery:{r['p2_prob_recovery_candidate']:.4f},"
            f"poor:{r['p2_prob_poor_candidate']:.4f}] band={r['assigned_p2_score_band']} "
            f"blend={r['blended_ranking_score']:.4f} shift={r['distribution_shift_warning']} "
            f"support={r['support_status']} selected={r['subset_membership']} "
            f"stability={r['selection_stability_score']} tier={r['selection_stability_tier']} "
            f"manual_review={r['manual_review_tranche_membership']}"
        )
    md_full.append("")
    _write_text(reports / "p24g_phase4_prepare_full_forecast_v1.md", "\n".join(md_full) + "\n")

    md = []
    md.append("# p24g_phase4_prepare_apply_forecast_v1")
    md.append("")
    md.append(f"- generated_at_utc: {summary['generated_at_utc']}")
    md.append(f"- mode: {summary['scope']['mode']}")
    md.append(f"- p1_model_id: {summary['scope']['p1_model_id']}")
    md.append(f"- p2a_model_id: {summary['scope']['p2a_model_id']}")
    md.append(f"- rows_received: {summary['counts']['rows_received']}")
    md.append(f"- rows_excluded_before_scoring: {summary['counts']['rows_excluded_before_scoring']}")
    md.append(f"- total_lanes_scored: {summary['counts']['total_lanes_scored']}")
    md.append(f"- high_score_and_supported: {summary['counts']['high_score_and_supported']}")
    md.append(
        "- high_score_but_advisory_only_due_to_shift: "
        f"{summary['counts']['high_score_but_advisory_only_due_to_shift']}"
    )
    md.append(f"- rejected_by_shift_or_support_policy: {summary['counts']['rejected_by_shift_or_support_policy']}")
    md.append(f"- selected_subset_count: {summary['counts']['selected_subset_count']}")
    md.append(f"- stable_core_selected_count: {summary['counts']['stable_core_selected_count']}")
    md.append(f"- unstable_fringe_selected_count: {summary['counts']['unstable_fringe_selected_count']}")
    md.append(f"- recommended_first_subset_size: {summary['recommended_first_execute_subset']['recommended_size']}")
    md.append(f"- manual_review_tranche_size: {summary['manual_review_execute_tranche']['recommended_size']}")
    md.append(
        f"- manual_review_selection_source: {summary['manual_review_execute_tranche']['selection_source']} "
        f"(fallback_used={summary['manual_review_execute_tranche']['discovery_fallback_used']})"
    )
    md.append(f"- blend_weights: P1={w_p1:.2f} P2={w_p2:.2f}")
    md.append(
        f"- stability: trials={summary['stability_diagnostics'].get('trials')} "
        f"sigma_fraction={summary['stability_diagnostics'].get('noise_sigma_fraction')} "
        f"core_threshold={summary['stability_diagnostics'].get('stability_core_threshold')}"
    )
    md.append(
        "- bounded_recommendation_note: supported subset is policy-eligible; advisory-only high-score rows are"
        " not approved as sole authority under strict shift policy."
    )
    md.append("")
    md.append("## Recommended Membership")
    for item in summary["recommended_first_execute_subset"]["memberships"]:
        md.append(
            f"- rank={item['rank']} lane={item['lane_key']} band={item['assigned_p2_score_band']} "
            f"p1={item['p1_prob_sustained']:.4f} blend={item['blended_ranking_score']:.4f} "
            f"stability={item['selection_stability_score']} tier={item['selection_stability_tier']} "
            f"shift={item['distribution_shift_warning']} support={item['support_status']}"
        )
    md.append("")
    md.append("## Manual-Review Tranche (Advisory-Only)")
    if summary["manual_review_execute_tranche"]["memberships"]:
        for item in summary["manual_review_execute_tranche"]["memberships"]:
            md.append(
                f"- rank={item['rank']} lane={item['lane_key']} band={item['assigned_p2_score_band']} "
                f"p1={item['p1_prob_sustained']:.4f} blend={item['blended_ranking_score']:.4f} "
                f"shift={item['distribution_shift_warning']} support={item['support_status']} "
                f"source={item['manual_review_tranche_source']}"
            )
    else:
        md.append("- none")
    md.append("")
    _write_text(reports / "p24g_phase4_prepare_apply_forecast_v1.md", "\n".join(md) + "\n")

    print(f"out_root={out_root}")
    print(f"rows_scored={len(rows_out)}")
    print(f"selected_subset_count={summary['counts']['selected_subset_count']}")
    print(
        "high_score_supported="
        f"{summary['counts']['high_score_and_supported']} "
        "high_score_advisory="
        f"{summary['counts']['high_score_but_advisory_only_due_to_shift']}"
    )
    print(f"manual_review_tranche_count={summary['counts']['manual_review_selected_count']}")
    print("artifacts_written=7")


if __name__ == "__main__":
    main()
