#!/usr/bin/env python3
"""Train 24G Phase-3 organism-lead pre-execute scorer (P2a).

Implements:
- prepare-only feature surface for pre-execute scoring
- deterministic atlas taxonomy -> P2 score-band remap via policy artifact
- grouped evaluation (family, anchor, family_anchor)
- ranking diagnostics: top-k hit/precision/recall, regret vs oracle, budgeted utility
- calibration on high-priority probability where model supports probabilities
- baselines and governance checks
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier, export_text


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DATASET = (
    "outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/"
    "p24g_prepare_execute_assessment_dataset_v1.json"
)
DEFAULT_SHIFT_POLICY = "experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json"
DEFAULT_ENCODING_POLICY = "experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json"
DEFAULT_PROB_BAND_POLICY = "experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json"
DEFAULT_P2_MAPPING_POLICY = "experiments/policies/p24g/p24g_p2_taxonomy_to_score_mapping_v1.json"
DEFAULT_OUT = "outputs/p22/S24g-phase3-organism-lead-train-2026-04-08-r1"

HIGH_PRIORITY_BANDS = {"strong_candidate", "promising_but_conditional"}

EPS = 1e-9


def _now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, sort_keys=True) for r in rows]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _rel(path: Path) -> str:
    p = path.resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _quantile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    arr = np.asarray(sorted(float(v) for v in values), dtype=float)
    if arr.size == 1:
        return float(arr[0])
    pos = (arr.size - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(arr[lo])
    frac = pos - lo
    return float(arr[lo] * (1.0 - frac) + arr[hi] * frac)


def _deterministic_u01(key: str, seed: int) -> float:
    h = hashlib.sha256(f"{seed}|{key}".encode("utf-8")).hexdigest()[:16]
    iv = int(h, 16)
    return float(iv / float(16**16 - 1))


def _row_lane_key(row: dict[str, Any]) -> str:
    lk = str(row.get("lane_context_key") or row.get("lane_key") or "")
    if lk:
        return lk
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip().zfill(3)
    z = str(row.get("z") or "").strip().zfill(3)
    mode = str(row.get("homeostat_mode") or "").strip().lower()
    pc = str(row.get("policy_cell") or "").strip().lower() or "na"
    return f"{fam}|{anc}|{xi}|{z}|mode:{mode}|pc:{pc}"


def _score_target_ids(objective_mode: str) -> tuple[str, str]:
    mode = str(objective_mode).strip().lower()
    return (f"p2a_score_band_{mode}", f"p2a_score_value_{mode}")


@dataclass
class EncodedMatrix:
    x: np.ndarray
    feature_names: list[str]
    scaler_means: dict[str, float]
    scaler_stds: dict[str, float]


@dataclass
class FeatureEncoder:
    numeric_features: list[str]
    family_order: list[str]
    anchor_order: list[str]
    include_context: bool
    include_interactions: bool
    scaler_means: dict[str, float] | None = None
    scaler_stds: dict[str, float] | None = None

    def fit_transform(self, rows: list[dict[str, Any]]) -> EncodedMatrix:
        self._fit_scaler(rows)
        return self.transform(rows)

    def _fit_scaler(self, rows: list[dict[str, Any]]) -> None:
        means: dict[str, float] = {}
        stds: dict[str, float] = {}
        for feat in self.numeric_features:
            vals = [float(r[feat]) for r in rows]
            mu = float(np.mean(vals))
            sd = float(np.std(vals))
            if sd <= 1e-12:
                sd = 1.0
            means[feat] = mu
            stds[feat] = sd
        self.scaler_means = means
        self.scaler_stds = stds

    def transform(self, rows: list[dict[str, Any]]) -> EncodedMatrix:
        if self.scaler_means is None or self.scaler_stds is None:
            raise ValueError("Encoder must be fit before transform")

        feature_names = list(self.numeric_features)
        if self.include_context:
            feature_names.extend([f"ctx_family_is_{f}" for f in self.family_order])
            feature_names.extend([f"ctx_anchor_is_{a}" for a in self.anchor_order])
            feature_names.append("ctx_homeostat_mode_is_off")
            if self.include_interactions:
                feature_names.extend([f"ctx_family_{f}__anchor_{a}" for f in self.family_order for a in self.anchor_order])
                feature_names.extend([f"ctx_family_{f}__homeostat_off" for f in self.family_order])
                feature_names.extend([f"ctx_anchor_{a}__homeostat_off" for a in self.anchor_order])

        out_rows: list[list[float]] = []
        for row in rows:
            vec: list[float] = []
            for feat in self.numeric_features:
                if row.get(feat) is None:
                    raise ValueError(f"Missing numeric feature '{feat}' lane={_row_lane_key(row)}")
                mu = self.scaler_means[feat]
                sd = self.scaler_stds[feat]
                vec.append(float((float(row[feat]) - mu) / sd))

            if self.include_context:
                fam = str(row.get("family") or "")
                anc = str(row.get("anchor") or "")
                mode = str(row.get("homeostat_mode") or "")
                if fam not in self.family_order:
                    raise ValueError(f"Unknown family '{fam}'")
                if anc not in self.anchor_order:
                    raise ValueError(f"Unknown anchor '{anc}'")
                if mode not in {"domain", "off"}:
                    raise ValueError(f"Unknown homeostat_mode '{mode}'")

                fam_oh = [1.0 if fam == f else 0.0 for f in self.family_order]
                anc_oh = [1.0 if anc == a else 0.0 for a in self.anchor_order]
                h_off = 1.0 if mode == "off" else 0.0

                vec.extend(fam_oh)
                vec.extend(anc_oh)
                vec.append(h_off)
                if self.include_interactions:
                    vec.extend([fv * av for fv in fam_oh for av in anc_oh])
                    vec.extend([fv * h_off for fv in fam_oh])
                    vec.extend([av * h_off for av in anc_oh])

            out_rows.append(vec)

        x = np.asarray(out_rows, dtype=float)
        return EncodedMatrix(
            x=x,
            feature_names=feature_names,
            scaler_means=dict(self.scaler_means),
            scaler_stds=dict(self.scaler_stds),
        )


class PredictModel:
    def predict_expected_score(self, rows: list[dict[str, Any]]) -> np.ndarray:
        raise NotImplementedError

    def predict_high_priority_probability(self, rows: list[dict[str, Any]]) -> np.ndarray | None:
        return None

    def to_artifact(self) -> dict[str, Any]:
        raise NotImplementedError


@dataclass
class RandomUniformScoreModel(PredictModel):
    seed: int

    def predict_expected_score(self, rows: list[dict[str, Any]]) -> np.ndarray:
        out = []
        for r in rows:
            out.append(_deterministic_u01(_row_lane_key(r), self.seed))
        return np.asarray(out, dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        return {"model_type": "random_uniform_score", "seed": int(self.seed)}


@dataclass
class LookupMeanScoreModel(PredictModel):
    key_fields: list[str]
    global_mean: float
    per_key_mean: dict[str, float]

    def _row_key(self, row: dict[str, Any]) -> str:
        return "|".join(str(row.get(k) or "") for k in self.key_fields)

    def predict_expected_score(self, rows: list[dict[str, Any]]) -> np.ndarray:
        out = []
        for row in rows:
            out.append(float(self.per_key_mean.get(self._row_key(row), self.global_mean)))
        return np.asarray(out, dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        return {
            "model_type": "lookup_mean_score",
            "key_fields": list(self.key_fields),
            "global_mean": float(self.global_mean),
            "per_key_mean": dict(self.per_key_mean),
        }


@dataclass
class ReadinessLinearScoreModel(PredictModel):
    feature_name: str
    estimator: LinearRegression

    def predict_expected_score(self, rows: list[dict[str, Any]]) -> np.ndarray:
        x = np.asarray([[float(r[self.feature_name])] for r in rows], dtype=float)
        pred = self.estimator.predict(x)
        return np.asarray(pred, dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        return {
            "model_type": "readiness_linear_regression",
            "feature_name": self.feature_name,
            "coef": [float(x) for x in np.asarray(self.estimator.coef_).ravel().tolist()],
            "intercept": float(self.estimator.intercept_),
        }


@dataclass
class MultiBandClassifierModel(PredictModel):
    encoder: FeatureEncoder
    estimator: LogisticRegression | DecisionTreeClassifier
    score_map: dict[str, float]
    high_priority_bands: set[str]

    def _predict_full_distribution(self, rows: list[dict[str, Any]]) -> tuple[list[str], np.ndarray]:
        em = self.encoder.transform(rows)
        proba = self.estimator.predict_proba(em.x)
        classes = [str(x) for x in self.estimator.classes_.tolist()]
        return classes, np.asarray(proba, dtype=float)

    def predict_expected_score(self, rows: list[dict[str, Any]]) -> np.ndarray:
        classes, proba = self._predict_full_distribution(rows)
        out = np.zeros((proba.shape[0],), dtype=float)
        for i, cls in enumerate(classes):
            out += proba[:, i] * float(self.score_map.get(cls, 0.0))
        return out

    def predict_high_priority_probability(self, rows: list[dict[str, Any]]) -> np.ndarray:
        classes, proba = self._predict_full_distribution(rows)
        out = np.zeros((proba.shape[0],), dtype=float)
        for i, cls in enumerate(classes):
            if cls in self.high_priority_bands:
                out += proba[:, i]
        return out

    def to_artifact(self) -> dict[str, Any]:
        model_type = "sklearn_multinomial_logistic"
        extra: dict[str, Any] = {}
        if isinstance(self.estimator, DecisionTreeClassifier):
            model_type = "sklearn_tree_classifier"
            tree_ = self.estimator.tree_
            extra = {
                "tree_summary": {
                    "max_depth": int(self.estimator.get_depth()),
                    "n_leaves": int(self.estimator.get_n_leaves()),
                    "node_count": int(tree_.node_count),
                    "export_text": export_text(self.estimator, feature_names=_encoder_feature_names(self.encoder), decimals=4),
                }
            }
        elif isinstance(self.estimator, LogisticRegression):
            extra = {
                "coef_rows": [[float(v) for v in row] for row in np.asarray(self.estimator.coef_, dtype=float).tolist()],
                "intercept": [float(v) for v in np.asarray(self.estimator.intercept_, dtype=float).tolist()],
            }
        return {
            "model_type": model_type,
            "classes": [str(x) for x in self.estimator.classes_.tolist()],
            "estimator_params": self.estimator.get_params(deep=False),
            "score_map": dict(self.score_map),
            "high_priority_bands": sorted(self.high_priority_bands),
            "encoder": {
                "numeric_features": list(self.encoder.numeric_features),
                "family_order": list(self.encoder.family_order),
                "anchor_order": list(self.encoder.anchor_order),
                "include_context": bool(self.encoder.include_context),
                "include_interactions": bool(self.encoder.include_interactions),
                "scaler_means": dict(self.encoder.scaler_means or {}),
                "scaler_stds": dict(self.encoder.scaler_stds or {}),
            },
            **extra,
        }


def _encoder_feature_names(enc: FeatureEncoder) -> list[str]:
    names = list(enc.numeric_features)
    if enc.include_context:
        names.extend([f"ctx_family_is_{f}" for f in enc.family_order])
        names.extend([f"ctx_anchor_is_{a}" for a in enc.anchor_order])
        names.append("ctx_homeostat_mode_is_off")
        if enc.include_interactions:
            names.extend([f"ctx_family_{f}__anchor_{a}" for f in enc.family_order for a in enc.anchor_order])
            names.extend([f"ctx_family_{f}__homeostat_off" for f in enc.family_order])
            names.extend([f"ctx_anchor_{a}__homeostat_off" for a in enc.anchor_order])
    return names


def _fit_lookup_score(rows: list[dict[str, Any]], y_score: np.ndarray, key_fields: list[str]) -> LookupMeanScoreModel:
    global_mean = float(np.mean(y_score))
    buckets: dict[str, list[float]] = {}
    for r, t in zip(rows, y_score.tolist(), strict=False):
        key = "|".join(str(r.get(k) or "") for k in key_fields)
        buckets.setdefault(key, []).append(float(t))
    per_key = {k: float(sum(v) / len(v)) for k, v in buckets.items()}
    return LookupMeanScoreModel(key_fields=key_fields, global_mean=global_mean, per_key_mean=per_key)


def _fit_readiness_linear(rows: list[dict[str, Any]], y_score: np.ndarray) -> ReadinessLinearScoreModel:
    x = np.asarray([[float(r["prepare_exec_eligible_fraction"])] for r in rows], dtype=float)
    est = LinearRegression()
    est.fit(x, y_score.astype(float))
    return ReadinessLinearScoreModel(feature_name="prepare_exec_eligible_fraction", estimator=est)


def _fit_multinomial_logistic(
    rows: list[dict[str, Any]],
    y_band: list[str],
    *,
    encoder: FeatureEncoder,
    score_map: dict[str, float],
    class_weight: str | None,
    random_seed: int,
) -> MultiBandClassifierModel:
    em = encoder.fit_transform(rows)
    y = np.asarray(y_band, dtype=object)
    est = LogisticRegression(
        solver="lbfgs",
        max_iter=2000,
        random_state=int(random_seed),
        class_weight=class_weight,
    )
    est.fit(em.x, y)
    return MultiBandClassifierModel(
        encoder=encoder,
        estimator=est,
        score_map=score_map,
        high_priority_bands=set(HIGH_PRIORITY_BANDS),
    )


def _fit_tree_classifier(
    rows: list[dict[str, Any]],
    y_band: list[str],
    *,
    encoder: FeatureEncoder,
    score_map: dict[str, float],
    random_seed: int,
) -> MultiBandClassifierModel:
    em = encoder.fit_transform(rows)
    y = np.asarray(y_band, dtype=object)
    est = DecisionTreeClassifier(
        criterion="gini",
        max_depth=3,
        min_samples_leaf=4,
        random_state=int(random_seed),
    )
    est.fit(em.x, y)
    return MultiBandClassifierModel(
        encoder=encoder,
        estimator=est,
        score_map=score_map,
        high_priority_bands=set(HIGH_PRIORITY_BANDS),
    )


@dataclass
class FoldThresholds:
    family: int
    anchor: int
    family_anchor: int


def _group_value(row: dict[str, Any], axis: str) -> str:
    if axis == "family":
        return str(row.get("family") or "")
    if axis == "anchor":
        return str(row.get("anchor") or "")
    if axis == "family_anchor":
        return f"{str(row.get('family') or '')}|{str(row.get('anchor') or '')}"
    raise ValueError(axis)


def _split_indices_by_group(rows: list[dict[str, Any]], axis: str) -> list[tuple[str, np.ndarray, np.ndarray]]:
    groups = sorted({_group_value(r, axis) for r in rows})
    out: list[tuple[str, np.ndarray, np.ndarray]] = []
    for g in groups:
        test_idx = np.asarray([i for i, r in enumerate(rows) if _group_value(r, axis) == g], dtype=int)
        train_idx = np.asarray([i for i, r in enumerate(rows) if _group_value(r, axis) != g], dtype=int)
        if train_idx.size == 0 or test_idx.size == 0:
            continue
        out.append((g, train_idx, test_idx))
    return out


def _threshold_for_axis(th: FoldThresholds, axis: str) -> int:
    if axis == "family":
        return int(th.family)
    if axis == "anchor":
        return int(th.anchor)
    if axis == "family_anchor":
        return int(th.family_anchor)
    raise ValueError(axis)


def _topk_rows(y_score: np.ndarray, y_band: list[str], pred_score: np.ndarray, k_values: list[int]) -> list[dict[str, Any]]:
    out = []
    n = int(y_score.size)
    high_mask = np.asarray([1 if b in HIGH_PRIORITY_BANDS else 0 for b in y_band], dtype=int)
    strong_mask = np.asarray([1 if b == "strong_candidate" else 0 for b in y_band], dtype=int)
    n_high = int(np.sum(high_mask))
    n_strong = int(np.sum(strong_mask))

    for k in k_values:
        kk = max(1, min(int(k), n))
        idx_pred = np.argsort(-pred_score)[:kk]
        idx_oracle = np.argsort(-y_score)[:kk]

        sel_score = float(np.sum(y_score[idx_pred]))
        oracle_score = float(np.sum(y_score[idx_oracle]))
        regret = float(oracle_score - sel_score)
        regret_norm = float(regret / max(oracle_score, EPS))
        utility_frac = float(sel_score / max(oracle_score, EPS))

        hits_high = int(np.sum(high_mask[idx_pred] == 1))
        hits_strong = int(np.sum(strong_mask[idx_pred] == 1))

        out.append(
            {
                "k": kk,
                "selected_score_sum": sel_score,
                "oracle_score_sum": oracle_score,
                "score_regret": regret,
                "score_regret_normalized": regret_norm,
                "score_utility_fraction": utility_frac,
                "high_priority_hits": hits_high,
                "precision_at_k_high_priority": float(hits_high / kk),
                "recall_at_k_high_priority": float(hits_high / n_high) if n_high > 0 else None,
                "strong_hits": hits_strong,
                "precision_at_k_strong": float(hits_strong / kk),
                "recall_at_k_strong": float(hits_strong / n_strong) if n_strong > 0 else None,
                "topk_hit_strong": bool(hits_strong > 0),
            }
        )
    return out


def _ranking_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def _mean(vals: list[float | None]) -> float | None:
        vv = [float(v) for v in vals if v is not None]
        return float(sum(vv) / len(vv)) if vv else None

    return {
        "mean_score_utility_fraction": _mean([r["score_utility_fraction"] for r in rows]),
        "mean_score_regret_normalized": _mean([r["score_regret_normalized"] for r in rows]),
        "mean_precision_at_k_high_priority": _mean([r["precision_at_k_high_priority"] for r in rows]),
        "mean_recall_at_k_high_priority": _mean([r["recall_at_k_high_priority"] for r in rows]),
        "mean_precision_at_k_strong": _mean([r["precision_at_k_strong"] for r in rows]),
        "mean_recall_at_k_strong": _mean([r["recall_at_k_strong"] for r in rows]),
    }


def _decision_usefulness(summary: dict[str, Any]) -> float:
    utility = float(summary.get("mean_score_utility_fraction") or 0.0)
    p_strong = float(summary.get("mean_precision_at_k_strong") or 0.0)
    regret_norm = float(summary.get("mean_score_regret_normalized") or 1.0)
    return float(utility + 0.2 * p_strong - 0.15 * regret_norm)


def _reliability_bins(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> dict[str, Any]:
    y = y_true.astype(int)
    p = np.clip(y_prob.astype(float), 0.0, 1.0)
    edges = np.linspace(0.0, 1.0, num=n_bins + 1)
    rows = []
    ece = 0.0
    n = len(y)
    for i in range(n_bins):
        lo = float(edges[i])
        hi = float(edges[i + 1])
        if i == 0:
            mask = (p >= lo) & (p <= hi)
        else:
            mask = (p > lo) & (p <= hi)
        idx = np.where(mask)[0]
        if idx.size == 0:
            rows.append({"bin": i, "lower": lo, "upper": hi, "n": 0, "avg_pred": None, "obs_rate": None, "abs_gap": None})
            continue
        avg_pred = float(np.mean(p[idx]))
        obs = float(np.mean(y[idx]))
        gap = abs(avg_pred - obs)
        ece += float((idx.size / n) * gap)
        rows.append({"bin": i, "lower": lo, "upper": hi, "n": int(idx.size), "avg_pred": avg_pred, "obs_rate": obs, "abs_gap": gap})
    brier = float(np.mean((p - y) ** 2)) if n > 0 else None
    return {"n": int(n), "brier": brier, "ece": float(ece), "bins": rows}


def _build_model(
    model_id: str,
    train_rows: list[dict[str, Any]],
    y_band: list[str],
    y_score: np.ndarray,
    *,
    numeric_core_features: list[str],
    encoding_policy: dict[str, Any],
    score_map: dict[str, float],
    random_seed: int,
) -> PredictModel:
    fam_order = list(
        (((encoding_policy.get("normative_rules") or {}).get("stage_a_encoding") or {}).get("family_id") or {}).get("known_order") or []
    )
    anc_order = list(
        (((encoding_policy.get("normative_rules") or {}).get("stage_a_encoding") or {}).get("anchor_id") or {}).get("known_order") or []
    )

    if model_id == "random_uniform":
        return RandomUniformScoreModel(seed=random_seed)
    if model_id == "family_only":
        return _fit_lookup_score(train_rows, y_score, ["family"])
    if model_id == "anchor_only":
        return _fit_lookup_score(train_rows, y_score, ["anchor"])
    if model_id == "family_anchor_only":
        return _fit_lookup_score(train_rows, y_score, ["family", "anchor"])
    if model_id == "readiness_linear":
        return _fit_readiness_linear(train_rows, y_score)

    if model_id in {"logistic_core", "logistic_core_balanced"}:
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_multinomial_logistic(
            train_rows,
            y_band,
            encoder=enc,
            score_map=score_map,
            class_weight="balanced" if model_id.endswith("_balanced") else None,
            random_seed=random_seed,
        )

    if model_id in {"logistic_familyaware", "logistic_familyaware_balanced"}:
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=True,
            include_interactions=True,
        )
        return _fit_multinomial_logistic(
            train_rows,
            y_band,
            encoder=enc,
            score_map=score_map,
            class_weight="balanced" if model_id.endswith("_balanced") else None,
            random_seed=random_seed,
        )

    if model_id == "tree_core":
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_tree_classifier(train_rows, y_band, encoder=enc, score_map=score_map, random_seed=random_seed)

    raise ValueError(f"Unknown model_id: {model_id}")


def _evaluate_axis(
    rows: list[dict[str, Any]],
    y_band: list[str],
    y_score: np.ndarray,
    *,
    axis: str,
    model_ids: list[str],
    numeric_core_features: list[str],
    encoding_policy: dict[str, Any],
    score_map: dict[str, float],
    random_seed: int,
    thresholds: FoldThresholds,
    topk_values: list[int],
) -> dict[str, Any]:
    splits = _split_indices_by_group(rows, axis)
    n = len(rows)
    out = {"axis": axis, "fold_count": len(splits), "models": {}}

    for model_id in model_ids:
        oof_score = np.full((n,), np.nan, dtype=float)
        oof_p_high = np.full((n,), np.nan, dtype=float)
        fold_rows = []

        for g, train_idx, test_idx in splits:
            train_rows = [rows[i] for i in train_idx.tolist()]
            test_rows = [rows[i] for i in test_idx.tolist()]
            yb_train = [y_band[i] for i in train_idx.tolist()]
            ys_train = y_score[train_idx]
            ys_test = y_score[test_idx]
            yb_test = [y_band[i] for i in test_idx.tolist()]

            model = _build_model(
                model_id,
                train_rows,
                yb_train,
                ys_train,
                numeric_core_features=numeric_core_features,
                encoding_policy=encoding_policy,
                score_map=score_map,
                random_seed=random_seed,
            )

            pred_score = model.predict_expected_score(test_rows)
            oof_score[test_idx] = pred_score
            p_high = model.predict_high_priority_probability(test_rows)
            if p_high is not None:
                oof_p_high[test_idx] = p_high

            rk = _topk_rows(ys_test, yb_test, pred_score, topk_values)
            rks = _ranking_summary(rk)
            rks["decision_usefulness_score"] = _decision_usefulness(rks)
            n_support = int(test_idx.size)
            min_n = _threshold_for_axis(thresholds, axis)
            fold_rows.append(
                {
                    "group": g,
                    "n_support": n_support,
                    "bounded_small_sample": bool(n_support < min_n),
                    "min_support_threshold": min_n,
                    "ranking_at_k": rk,
                    "ranking_summary": rks,
                }
            )

        if np.isnan(oof_score).any():
            raise ValueError(f"OOF score incomplete model={model_id} axis={axis}")

        overall_at_k = _topk_rows(y_score, y_band, oof_score, topk_values)
        overall_summary = _ranking_summary(overall_at_k)
        overall_summary["decision_usefulness_score"] = _decision_usefulness(overall_summary)

        by_group_summary = []
        for fr in fold_rows:
            rs = fr["ranking_summary"]
            by_group_summary.append(
                {
                    "group": fr["group"],
                    "n_support": fr["n_support"],
                    "bounded_small_sample": fr["bounded_small_sample"],
                    "min_support_threshold": fr["min_support_threshold"],
                    "mean_score_utility_fraction": rs.get("mean_score_utility_fraction"),
                    "mean_precision_at_k_high_priority": rs.get("mean_precision_at_k_high_priority"),
                    "mean_precision_at_k_strong": rs.get("mean_precision_at_k_strong"),
                    "decision_usefulness_score": rs.get("decision_usefulness_score"),
                }
            )

        out["models"][model_id] = {
            "overall": overall_summary,
            "overall_ranking_at_k": overall_at_k,
            "fold_rows": fold_rows,
            "by_group_summary": by_group_summary,
            "oof_expected_score": [float(x) for x in oof_score.tolist()],
            "oof_high_priority_probability": [None if np.isnan(x) else float(x) for x in oof_p_high.tolist()],
        }

    return out


def _evaluate_all_axes(
    rows: list[dict[str, Any]],
    y_band: list[str],
    y_score: np.ndarray,
    *,
    model_ids: list[str],
    numeric_core_features: list[str],
    encoding_policy: dict[str, Any],
    score_map: dict[str, float],
    random_seed: int,
    thresholds: FoldThresholds,
    topk_values: list[int],
) -> dict[str, Any]:
    axes = ["family", "anchor", "family_anchor"]
    axis_results = {}
    for axis in axes:
        axis_results[axis] = _evaluate_axis(
            rows,
            y_band,
            y_score,
            axis=axis,
            model_ids=model_ids,
            numeric_core_features=numeric_core_features,
            encoding_policy=encoding_policy,
            score_map=score_map,
            random_seed=random_seed,
            thresholds=thresholds,
            topk_values=topk_values,
        )

    summary_by_model = {}
    for m in model_ids:
        by_axis = {ax: axis_results[ax]["models"][m]["overall"] for ax in axes}
        vals = [float(by_axis[a]["decision_usefulness_score"]) for a in axes]
        mean_use = float(sum(vals) / len(vals))
        mean_utility = float(sum(float(by_axis[a]["mean_score_utility_fraction"] or 0.0) for a in axes) / len(axes))
        mean_pstrong = float(sum(float(by_axis[a]["mean_precision_at_k_strong"] or 0.0) for a in axes) / len(axes))
        summary_by_model[m] = {
            "mean_decision_usefulness": mean_use,
            "mean_score_utility_fraction": mean_utility,
            "mean_precision_at_k_strong": mean_pstrong,
            "by_axis": by_axis,
        }

    return {"axis_results": axis_results, "summary_by_model": summary_by_model}


def _load_training_rows(
    dataset_path: Path,
    *,
    mapping_policy: dict[str, Any],
    objective_mode_override: str,
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any], dict[str, float], list[str], str]:
    dataset = _read_json(dataset_path)
    if str(dataset.get("schema_id") or "") != "p24g_prepare_execute_assessment_dataset_v1":
        raise ValueError(f"Unexpected dataset schema: {dataset.get('schema_id')}")

    lane_rows = dataset.get("lane_rows")
    if not isinstance(lane_rows, list):
        raise ValueError("Dataset missing lane_rows")
    feature_manifest = dataset.get("feature_manifest")
    if not isinstance(feature_manifest, list):
        raise ValueError("Dataset missing feature_manifest")

    normative = mapping_policy.get("normative_rules") or {}
    policy_default_objective_mode = str(normative.get("default_objective_mode") or "")
    supported_objective_modes = {
        str(x).strip().lower() for x in (normative.get("supported_objective_modes") or []) if str(x).strip()
    }
    if not policy_default_objective_mode:
        raise ValueError("Mapping policy missing default_objective_mode")
    if policy_default_objective_mode not in supported_objective_modes:
        raise ValueError(
            "Mapping policy default objective mode is not in supported_objective_modes: "
            f"{policy_default_objective_mode}"
        )

    objective_mode = policy_default_objective_mode
    override_norm = str(objective_mode_override or "").strip().lower()
    if override_norm and override_norm not in {"policy_default", "default"}:
        objective_mode = override_norm
    if objective_mode not in supported_objective_modes:
        raise ValueError(
            f"Unsupported objective_mode='{objective_mode}' (supported={sorted(supported_objective_modes)})"
        )

    score_map = {
        str(k): float(v)
        for k, v in (normative.get("score_band_numeric_values") or {}).items()
    }
    if not score_map:
        raise ValueError("Mapping policy missing score_band_numeric_values")

    taxonomy_rows = normative.get("taxonomy_to_band_map") or []
    taxonomy_to_band = {
        str(r.get("source_taxonomy_class") or ""): str(r.get("target_score_band") or "")
        for r in taxonomy_rows
        if isinstance(r, dict) and str(r.get("objective_mode") or "") == objective_mode
    }
    if not taxonomy_to_band:
        raise ValueError("No taxonomy_to_band_map entries for objective mode")

    rows: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for r in lane_rows:
        if not isinstance(r, dict):
            continue
        src = str(r.get("atlas_primary_class") or "")
        if not src:
            excluded.append({"lane_key": _row_lane_key(r), "reason": "missing_taxonomy_class"})
            continue
        band = taxonomy_to_band.get(src)
        if band is None:
            excluded.append({"lane_key": _row_lane_key(r), "reason": "unmapped_taxonomy_class", "source_taxonomy_class": src})
            continue
        if band not in score_map:
            raise ValueError(f"Mapped band missing numeric score: {band}")

        row = dict(r)
        row["p2_target_source_taxonomy_class"] = src
        row["p2_target_score_band"] = band
        row["p2_target_score_value"] = float(score_map[band])
        rows.append(row)

    # Lane-key uniqueness guard
    lk_counts = Counter(_row_lane_key(r) for r in rows)
    dupes = [k for k, v in lk_counts.items() if v > 1]
    if dupes:
        raise ValueError(f"Duplicate training lane keys found: {dupes[:10]}")

    summary = {
        "dataset_path": _rel(dataset_path),
        "schema_id": dataset.get("schema_id"),
        "objective_mode": objective_mode,
        "total_lane_rows": len(lane_rows),
        "eligible_lane_rows": len(rows),
        "excluded_lane_rows": len(excluded),
        "excluded_reason_counts": dict(Counter(e["reason"] for e in excluded)),
        "target_band_counts": dict(Counter(str(r["p2_target_score_band"]) for r in rows)),
        "target_source_taxonomy_counts": dict(Counter(str(r["p2_target_source_taxonomy_class"]) for r in rows)),
        "eligible_by_family": dict(Counter(str(r.get("family") or "") for r in rows)),
        "eligible_by_anchor": dict(Counter(str(r.get("anchor") or "") for r in rows)),
    }
    meta = {
        "manifest_by_feature": {
            str(m.get("feature_name") or ""): m for m in feature_manifest if isinstance(m, dict)
        },
        "excluded_rows": excluded,
        "policy_refs": dataset.get("policies") or {},
    }
    band_priority = list(normative.get("score_band_priority_order") or [])
    return rows, summary, meta, score_map, band_priority, objective_mode


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset-json", default=DEFAULT_DATASET)
    ap.add_argument("--shift-policy", default=DEFAULT_SHIFT_POLICY)
    ap.add_argument("--encoding-policy", default=DEFAULT_ENCODING_POLICY)
    ap.add_argument("--probability-band-policy", default=DEFAULT_PROB_BAND_POLICY)
    ap.add_argument("--p2-mapping-policy", default=DEFAULT_P2_MAPPING_POLICY)
    ap.add_argument("--shift-profile", default="strict")
    ap.add_argument(
        "--objective-mode",
        default="policy_default",
        help="P2 objective mode. Use 'policy_default' (default) or a supported mode from mapping policy.",
    )
    ap.add_argument("--random-seed", type=int, default=17)
    ap.add_argument("--topk", default="4,6,8,12")
    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    dataset_path = (ROOT / args.dataset_json).resolve()
    shift_policy_path = (ROOT / args.shift_policy).resolve()
    encoding_policy_path = (ROOT / args.encoding_policy).resolve()
    prob_band_policy_path = (ROOT / args.probability_band_policy).resolve()
    mapping_policy_path = (ROOT / args.p2_mapping_policy).resolve()

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    shift_policy = _read_json(shift_policy_path)
    encoding_policy = _read_json(encoding_policy_path)
    prob_band_policy = _read_json(prob_band_policy_path)
    mapping_policy = _read_json(mapping_policy_path)

    shift_norm = shift_policy.get("normative_rules") or {}
    profiles = shift_norm.get("profiles") or {}
    if args.shift_profile not in profiles:
        raise ValueError(f"Unsupported shift profile: {args.shift_profile}")
    prof = profiles[args.shift_profile]
    thresholds = FoldThresholds(
        family=int(prof.get("min_support_by_family") or 10),
        anchor=int(prof.get("min_support_by_anchor") or 10),
        family_anchor=int(prof.get("min_support_by_family_anchor") or 6),
    )

    rows, training_summary, meta, score_map, band_priority, objective_mode = _load_training_rows(
        dataset_path,
        mapping_policy=mapping_policy,
        objective_mode_override=args.objective_mode,
    )
    score_band_target_id, score_value_target_id = _score_target_ids(objective_mode)
    manifest_by_feature = meta["manifest_by_feature"]

    numeric_core_features = list(shift_norm.get("required_portable_core_features") or [])
    if not numeric_core_features:
        raise ValueError("Shift policy missing required_portable_core_features")

    # Contract lock: prepare_holdout remains strict-excluded in P2a v1.
    filtered_rows = []
    holdout_excluded_rows = []
    for r in rows:
        src_cls = str(r.get("p2_target_source_taxonomy_class") or "")
        if src_cls == "prepare_holdout":
            holdout_excluded_rows.append(
                {
                    "lane_key": _row_lane_key(r),
                    "reason": "prepare_holdout_excluded_by_contract",
                    "p2_target_source_taxonomy_class": src_cls,
                    "contextual_annotation": "low_priority_holdout_context",
                }
            )
            continue
        filtered_rows.append(r)
    rows = filtered_rows
    if holdout_excluded_rows:
        meta["excluded_rows"] = list(meta.get("excluded_rows") or []) + holdout_excluded_rows

    # Fail-closed for required portable-core features in pre-execute mode.
    filtered_rows = []
    missing_required_rows = []
    for r in rows:
        missing = [f for f in numeric_core_features if r.get(f) is None]
        if missing:
            missing_required_rows.append(
                {
                    "lane_key": _row_lane_key(r),
                    "reason": "missing_required_portable_core_feature",
                    "missing_features": missing,
                    "p2_target_source_taxonomy_class": r.get("p2_target_source_taxonomy_class"),
                }
            )
            continue
        filtered_rows.append(r)
    rows = filtered_rows
    if missing_required_rows:
        meta["excluded_rows"] = list(meta.get("excluded_rows") or []) + missing_required_rows

    # Refresh summary after contract/missing-feature exclusions.
    excluded_rows_all = list(meta.get("excluded_rows") or [])
    training_summary["eligible_lane_rows"] = len(rows)
    training_summary["excluded_lane_rows"] = len(excluded_rows_all)
    training_summary["excluded_reason_counts"] = dict(
        Counter(str(r.get("reason") or "unspecified") for r in excluded_rows_all)
    )
    training_summary["target_band_counts"] = dict(Counter(str(r["p2_target_score_band"]) for r in rows))
    training_summary["target_source_taxonomy_counts"] = dict(
        Counter(str(r["p2_target_source_taxonomy_class"]) for r in rows)
    )
    training_summary["eligible_by_family"] = dict(Counter(str(r.get("family") or "") for r in rows))
    training_summary["eligible_by_anchor"] = dict(Counter(str(r.get("anchor") or "") for r in rows))

    if not rows:
        raise ValueError("No eligible rows remain after required-feature gating")

    forbidden = {
        "atlas_primary_class",
        "atlas_tags",
        "lane_regime_class",
        "strict_status",
        "p2_source_score_band",
        "p2_source_score_value",
        "p2_source_score_rank",
        "p2_target_score_band",
        "p2_target_score_value",
        "p2_target_source_taxonomy_class",
    }
    selected_feature_manifest_rows = []
    for feat in numeric_core_features:
        if feat in forbidden:
            raise ValueError(f"Leakage violation: forbidden feature selected: {feat}")
        m = manifest_by_feature.get(feat)
        if not isinstance(m, dict):
            raise ValueError(f"Selected feature missing in manifest: {feat}")
        allowed_modes = [str(x) for x in (m.get("allowed_modes") or [])]
        if "pre_execute_forecast" not in allowed_modes:
            raise ValueError(f"Feature not allowed for pre_execute: {feat}")
        selected_feature_manifest_rows.append(
            {
                "feature_name": feat,
                "source_phase": m.get("source_phase"),
                "requires_baseline_match": bool(m.get("requires_baseline_match")),
                "portable": bool(m.get("portable")),
                "layer": m.get("layer"),
                "allowed_modes": allowed_modes,
            }
        )

    y_band = [str(r["p2_target_score_band"]) for r in rows]
    y_score = np.asarray([float(r["p2_target_score_value"]) for r in rows], dtype=float)
    y_high = np.asarray([1 if b in HIGH_PRIORITY_BANDS else 0 for b in y_band], dtype=int)
    topk_values = [int(x.strip()) for x in args.topk.split(",") if x.strip()]
    if not topk_values:
        raise ValueError("No top-k values provided")

    model_ids = [
        "random_uniform",
        "family_only",
        "anchor_only",
        "family_anchor_only",
        "readiness_linear",
        "logistic_core",
        "logistic_core_balanced",
        "tree_core",
        "logistic_familyaware",
        "logistic_familyaware_balanced",
    ]
    candidate_ids = [
        "logistic_core",
        "logistic_core_balanced",
        "tree_core",
        "logistic_familyaware",
        "logistic_familyaware_balanced",
    ]

    eval_payload = _evaluate_all_axes(
        rows,
        y_band,
        y_score,
        model_ids=model_ids,
        numeric_core_features=numeric_core_features,
        encoding_policy=encoding_policy,
        score_map=score_map,
        random_seed=int(args.random_seed),
        thresholds=thresholds,
        topk_values=topk_values,
    )

    # Model selection on mean grouped decision usefulness, tie-break by family_anchor then utility.
    best_model = None
    best_mean = -1e18
    best_axis = -1e18
    best_utility = -1e18
    for m in candidate_ids:
        summary = eval_payload["summary_by_model"][m]
        mean_use = float(summary.get("mean_decision_usefulness") or -1e18)
        axis_use = float(summary["by_axis"]["family_anchor"].get("decision_usefulness_score") or -1e18)
        utility = float(summary.get("mean_score_utility_fraction") or -1e18)
        if best_model is None:
            best_model = m
            best_mean = mean_use
            best_axis = axis_use
            best_utility = utility
            continue
        if mean_use > best_mean + 1e-12:
            best_model = m
            best_mean = mean_use
            best_axis = axis_use
            best_utility = utility
            continue
        if abs(mean_use - best_mean) <= 1e-12:
            if axis_use > best_axis + 1e-12:
                best_model = m
                best_mean = mean_use
                best_axis = axis_use
                best_utility = utility
                continue
            if abs(axis_use - best_axis) <= 1e-12 and utility > best_utility + 1e-12:
                best_model = m
                best_mean = mean_use
                best_axis = axis_use
                best_utility = utility

    assert best_model is not None

    baseline_ids = ["family_only", "family_anchor_only", "anchor_only", "readiness_linear", "random_uniform"]
    beats_baseline_any = {}
    chosen_summary = eval_payload["summary_by_model"][best_model]
    for b in baseline_ids:
        bsum = eval_payload["summary_by_model"][b]
        beat_axes = []
        for ax in ["family", "anchor", "family_anchor"]:
            m_use = float(chosen_summary["by_axis"][ax].get("decision_usefulness_score") or -1e18)
            b_use = float(bsum["by_axis"][ax].get("decision_usefulness_score") or -1e18)
            if m_use > b_use + 1e-12:
                beat_axes.append(ax)
        beats_baseline_any[b] = {
            "beats_on_any_axis": bool(beat_axes),
            "axes": beat_axes,
            "chosen_mean_decision_usefulness": chosen_summary.get("mean_decision_usefulness"),
            "baseline_mean_decision_usefulness": bsum.get("mean_decision_usefulness"),
        }

    family_only_mean = float(eval_payload["summary_by_model"]["family_only"].get("mean_decision_usefulness") or -1e18)
    selected_mean = float(chosen_summary.get("mean_decision_usefulness") or -1e18)
    population_support_by_model = {
        m: int(
            len(
                (eval_payload["axis_results"]["family_anchor"]["models"][m].get("oof_expected_score") or [])
            )
        )
        for m in model_ids
    }
    population_sizes = sorted(set(population_support_by_model.values()))
    matched_eval_population_all_models = len(population_sizes) == 1 and (population_sizes[0] == len(rows))

    # Fit final selected model on full data.
    final_model = _build_model(
        best_model,
        rows,
        y_band,
        y_score,
        numeric_core_features=numeric_core_features,
        encoding_policy=encoding_policy,
        score_map=score_map,
        random_seed=int(args.random_seed),
    )

    # Calibration (high-priority probability) on family_anchor OOF for selected model.
    oof_high = np.asarray(
        [
            np.nan if v is None else float(v)
            for v in eval_payload["axis_results"]["family_anchor"]["models"][best_model]["oof_high_priority_probability"]
        ],
        dtype=float,
    )
    has_calibration = not np.isnan(oof_high).any()
    if has_calibration:
        calib_overall = _reliability_bins(y_high, oof_high, n_bins=10)
        calib_by_family = {}
        for fam in sorted({str(r.get("family") or "") for r in rows}):
            idx = np.asarray([i for i, r in enumerate(rows) if str(r.get("family") or "") == fam], dtype=int)
            if idx.size < thresholds.family:
                calib_by_family[fam] = {"n": int(idx.size), "bounded_small_sample": True, "reliability": None}
                continue
            calib_by_family[fam] = {
                "n": int(idx.size),
                "bounded_small_sample": False,
                "reliability": _reliability_bins(y_high[idx], oof_high[idx], n_bins=5),
            }
    else:
        calib_overall = {"n": int(len(rows)), "brier": None, "ece": None, "bins": []}
        calib_by_family = {}

    calibration_payload = {
        "schema_id": "p24g_organism_lead_scorer_calibration_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "target": score_band_target_id,
        "oof_axis": "family_anchor",
        "calibration_target_binary": "high_priority_band_membership",
        "high_priority_bands": sorted(HIGH_PRIORITY_BANDS),
        "overall": calib_overall,
        "by_family": calib_by_family,
        "supported": bool(has_calibration),
    }

    # Ranking diagnostics for selected model on family_anchor OOF.
    oof_sel = np.asarray(
        eval_payload["axis_results"]["family_anchor"]["models"][best_model]["oof_expected_score"],
        dtype=float,
    )
    ranking_selected_overall = _topk_rows(y_score, y_band, oof_sel, topk_values)
    ranking_selected_by_family = {}
    for fam in sorted({str(r.get("family") or "") for r in rows}):
        idx = np.asarray([i for i, r in enumerate(rows) if str(r.get("family") or "") == fam], dtype=int)
        ranking_selected_by_family[fam] = _topk_rows(y_score[idx], [y_band[i] for i in idx.tolist()], oof_sel[idx], topk_values)

    ranking_payload = {
        "schema_id": "p24g_organism_lead_scorer_ranking_diagnostics_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "axis": "family_anchor",
        "topk_values": topk_values,
        "overall": ranking_selected_overall,
        "by_family": ranking_selected_by_family,
    }

    model_bundle_payload = {
        "schema_id": "p24g_organism_lead_scorer_model_bundle_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "selected_model": final_model.to_artifact(),
        "score_map": dict(score_map),
        "score_band_priority_order": list(band_priority),
    }

    grouped_eval_payload = {
        "schema_id": "p24g_organism_lead_scorer_grouped_eval_v1",
        "generated_at_utc": _now_utc(),
        "dataset": _rel(dataset_path),
        "target_ids": [score_band_target_id, score_value_target_id],
        "evaluation": eval_payload,
        "thresholds": {
            "axis_min_support": {
                "family": thresholds.family,
                "anchor": thresholds.anchor,
                "family_anchor": thresholds.family_anchor,
            }
        },
        "topk_values": topk_values,
    }

    # Feature matrix audit from final selected model.
    selected_artifact = final_model.to_artifact()
    selected_encoder = selected_artifact.get("encoder") if isinstance(selected_artifact, dict) else None
    selected_raw = list((selected_encoder or {}).get("numeric_features") or [])
    if bool((selected_encoder or {}).get("include_context")):
        selected_raw.extend(["family", "anchor", "homeostat_mode"])
    selected_raw_rows = []
    for feat in selected_raw:
        if feat in {"family", "anchor", "homeostat_mode"}:
            selected_raw_rows.append(
                {
                    "feature_name": feat,
                    "source_phase": "context",
                    "requires_baseline_match": False,
                    "portable": False,
                    "layer": "current_calibration_enrichments",
                    "allowed_modes": ["pre_execute_forecast", "post_execute_assessment", "evaluate"],
                }
            )
        else:
            m = manifest_by_feature.get(feat) or {}
            selected_raw_rows.append(
                {
                    "feature_name": feat,
                    "source_phase": m.get("source_phase"),
                    "requires_baseline_match": bool(m.get("requires_baseline_match")),
                    "portable": bool(m.get("portable")),
                    "layer": m.get("layer"),
                    "allowed_modes": [str(x) for x in (m.get("allowed_modes") or [])],
                }
            )
    forbidden_hits = sorted([f for f in selected_raw if f in forbidden])
    mode_violations = sorted(
        [
            r["feature_name"]
            for r in selected_raw_rows
            if r["feature_name"] not in {"family", "anchor", "homeostat_mode"}
            and "pre_execute_forecast" not in r.get("allowed_modes", [])
        ]
    )
    feature_matrix_audit = {
        "schema_id": "p24g_organism_lead_scorer_feature_matrix_audit_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "selected_model_raw_input_features": selected_raw,
        "selected_model_raw_feature_manifest": selected_raw_rows,
        "portable_core_feature_manifest": selected_feature_manifest_rows,
        "checks": {
            "forbidden_feature_hits": forbidden_hits,
            "pre_execute_mode_violations": mode_violations,
            "leakage_check_pass": len(forbidden_hits) == 0 and len(mode_violations) == 0,
        },
    }

    support_diag = {
        "n_rows": len(rows),
        "distribution_shift_warning_count": int(sum(1 for r in rows if bool(r.get("distribution_shift_warning")))),
        "advisory_only_count": int(sum(1 for r in rows if bool(r.get("advisory_only")))),
        "nn_distance_p50": _quantile([float(r.get("nn_distance") or 0.0) for r in rows], 0.5),
        "nn_distance_p95": _quantile([float(r.get("nn_distance") or 0.0) for r in rows], 0.95),
        "out_of_range_feature_fraction_p95": _quantile(
            [float(r.get("out_of_range_feature_fraction") or 0.0) for r in rows], 0.95
        ),
    }

    excluded_rows_payload = []
    for e in list(meta.get("excluded_rows") or []):
        if not isinstance(e, dict):
            continue
        src_cls = str(e.get("p2_target_source_taxonomy_class") or "")
        reason = str(e.get("reason") or "")
        excluded_rows_payload.append(
            {
                **e,
                "excluded_by_contract": bool(reason in {"prepare_holdout_excluded_by_contract", "missing_required_portable_core_feature"}),
                "contextual_annotation": (
                    "low_priority_holdout_context"
                    if src_cls == "prepare_holdout"
                    else e.get("contextual_annotation")
                ),
            }
        )

    governance_checks = {
        "lane_level_training_only": True,
        "eligible_lane_rows": len(rows),
        "execute_derived_predictor_fields_used": False,
        "leakage_check_pass": bool(feature_matrix_audit["checks"]["leakage_check_pass"]),
        "leakage_violation_features": sorted(list(forbidden_hits) + list(mode_violations)),
        "selected_model_beats_baselines_any_axis": beats_baseline_any,
        "matched_eval_population_all_models": matched_eval_population_all_models,
        "eval_population_support_by_model_family_anchor": population_support_by_model,
        "strict_prepare_holdout_exclusion_enforced": True,
        "included_prepare_holdout_rows": int(
            sum(1 for r in rows if str(r.get("p2_target_source_taxonomy_class") or "") == "prepare_holdout")
        ),
    }

    standalone_authority_approved = bool(
        governance_checks["leakage_check_pass"] and selected_mean > family_only_mean + 1e-12
    )
    standalone_block_reason = None
    if not standalone_authority_approved:
        standalone_block_reason = (
            "selected_mean_grouped_usefulness_not_above_family_only_baseline"
            if selected_mean <= family_only_mean + 1e-12
            else "governance_check_failed"
        )
    combined_bridge_component_approved = bool(governance_checks["leakage_check_pass"])
    combined_bridge_limits = [
        "not_standalone_authority",
        "must_not_be_sole_execute_prioritization_authority",
        "use_with_p1_in_bounded_bridge",
        "retain_shift_warning_advisory_boundaries",
    ]

    deployment_status_payload = {
        "schema_id": "p24g_organism_lead_scorer_deployment_status_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "standalone_decision_authority": {
            "approved": standalone_authority_approved,
            "blocking_reason": standalone_block_reason,
            "criterion": "selected_mean_grouped_decision_usefulness > family_only_mean_grouped_decision_usefulness",
            "selected_mean_grouped_decision_usefulness": selected_mean,
            "family_only_mean_grouped_decision_usefulness": family_only_mean,
        },
        "combined_bridge_component": {
            "approved": combined_bridge_component_approved,
            "role": "bounded_ranking_component",
            "limits": combined_bridge_limits,
        },
        "usage_contract": {
            "approved_use": [
                "ranking_input_to_combined_p1_p2_bridge",
                "advisory_component_under_shift_support_governance",
            ],
            "forbidden_use": [
                "standalone_execute_prioritization_authority",
                "override_shift_warning_rejection",
            ],
        },
        "contract_locks": {
            "prepare_holdout_strict_exclusion_in_v1": True,
            "prepare_holdout_excluded_count": int(
                sum(
                    1
                    for e in excluded_rows_payload
                    if str(e.get("p2_target_source_taxonomy_class") or "") == "prepare_holdout"
                )
            ),
        },
    }

    model_card_payload = {
        "schema_id": "p24g_organism_lead_scorer_v1",
        "generated_at_utc": _now_utc(),
        "scope": {
            "program": "24G",
            "predictor": "P2a",
            "mode": "pre_execute_forecast",
            "objective_mode": objective_mode,
            "target_ids": [score_band_target_id, score_value_target_id],
        },
        "inputs": {
            "dataset_json": _rel(dataset_path),
            "shift_policy": _rel(shift_policy_path),
            "encoding_policy": _rel(encoding_policy_path),
            "probability_band_policy": _rel(prob_band_policy_path),
            "p2_mapping_policy": _rel(mapping_policy_path),
            "shift_profile": args.shift_profile,
            "random_seed": int(args.random_seed),
            "topk_values": topk_values,
            "objective_mode_arg": str(args.objective_mode),
        },
        "policy_refs": {
            "shift": {
                "policy_id": shift_policy.get("policy_id"),
                "schema_id": shift_policy.get("schema_id"),
                "version": shift_policy.get("version"),
                "content_hash_sha256": shift_policy.get("content_hash_sha256"),
            },
            "encoding": {
                "policy_id": encoding_policy.get("policy_id"),
                "schema_id": encoding_policy.get("schema_id"),
                "version": encoding_policy.get("version"),
                "content_hash_sha256": encoding_policy.get("content_hash_sha256"),
            },
            "probability_band": {
                "policy_id": prob_band_policy.get("policy_id"),
                "schema_id": prob_band_policy.get("schema_id"),
                "version": prob_band_policy.get("version"),
                "content_hash_sha256": prob_band_policy.get("content_hash_sha256"),
            },
            "p2_mapping": {
                "policy_id": mapping_policy.get("policy_id"),
                "schema_id": mapping_policy.get("schema_id"),
                "version": mapping_policy.get("version"),
                "content_hash_sha256": mapping_policy.get("content_hash_sha256"),
            },
        },
        "training_data_summary": training_summary,
        "feature_surface": {
            "portable_core": numeric_core_features,
            "current_calibration_enrichments": [
                "family",
                "anchor",
                "homeostat_mode",
                "family_x_anchor",
                "family_x_homeostat",
                "anchor_x_homeostat",
            ],
        },
        "feature_matrix_audit": feature_matrix_audit,
        "model_candidates": model_ids,
        "selected_model_id": best_model,
        "evaluation_summary": eval_payload["summary_by_model"],
        "ranking_summary_selected_family_anchor": _ranking_summary(ranking_selected_overall),
        "support_diagnostics_summary": support_diag,
        "deployment_status": deployment_status_payload,
        "governance_checks": governance_checks,
        "artifacts": {
            "grouped_eval_json": _rel(reports / "p24g_organism_lead_scorer_grouped_eval_v1.json"),
            "calibration_json": _rel(reports / "p24g_organism_lead_scorer_calibration_v1.json"),
            "ranking_diagnostics_json": _rel(reports / "p24g_organism_lead_scorer_ranking_diagnostics_v1.json"),
            "model_bundle_json": _rel(reports / "p24g_organism_lead_scorer_model_bundle_v1.json"),
            "deployment_status_json": _rel(reports / "p24g_organism_lead_scorer_deployment_status_v1.json"),
            "excluded_rows_jsonl": _rel(reports / "p24g_organism_lead_scorer_excluded_rows_v1.jsonl"),
            "training_lane_rows_jsonl": _rel(reports / "p24g_organism_lead_scorer_training_lane_rows_v1.jsonl"),
        },
    }

    _write_json(reports / "p24g_organism_lead_scorer_grouped_eval_v1.json", grouped_eval_payload)
    _write_json(reports / "p24g_organism_lead_scorer_calibration_v1.json", calibration_payload)
    _write_json(reports / "p24g_organism_lead_scorer_ranking_diagnostics_v1.json", ranking_payload)
    _write_json(reports / "p24g_organism_lead_scorer_model_bundle_v1.json", model_bundle_payload)
    _write_json(reports / "p24g_organism_lead_scorer_deployment_status_v1.json", deployment_status_payload)
    _write_jsonl(reports / "p24g_organism_lead_scorer_excluded_rows_v1.jsonl", excluded_rows_payload)
    _write_jsonl(reports / "p24g_organism_lead_scorer_training_lane_rows_v1.jsonl", rows)
    _write_json(reports / "p24g_organism_lead_scorer_v1.json", model_card_payload)

    md = []
    md.append("# p24g_organism_lead_scorer_v1")
    md.append("")
    md.append(f"- generated_at_utc: {_now_utc()}")
    md.append(f"- dataset: `{_rel(dataset_path)}`")
    md.append(f"- eligible_lane_rows: {len(rows)}")
    md.append(f"- selected_model_id: `{best_model}`")
    md.append("")
    md.append("## Baseline Comparison")
    for b, info in beats_baseline_any.items():
        md.append(f"- {b}: beats_on_any_axis={info['beats_on_any_axis']} axes={info['axes']}")
    md.append("")
    rsum = _ranking_summary(ranking_selected_overall)
    md.append("## Ranking Summary (family_anchor OOF)")
    md.append(
        f"- mean_score_utility_fraction={rsum.get('mean_score_utility_fraction')} "
        f"mean_precision_at_k_strong={rsum.get('mean_precision_at_k_strong')} "
        f"mean_precision_at_k_high_priority={rsum.get('mean_precision_at_k_high_priority')}"
    )
    md.append("")
    md.append("## Calibration (High Priority)")
    md.append(f"- supported={has_calibration} overall_brier={calib_overall.get('brier')} ece={calib_overall.get('ece')}")
    md.append("")
    md.append("## Deployment Status")
    md.append(
        f"- standalone_decision_authority_approved={deployment_status_payload['standalone_decision_authority']['approved']} "
        f"blocking_reason={deployment_status_payload['standalone_decision_authority']['blocking_reason']}"
    )
    md.append(
        f"- combined_bridge_component_approved={deployment_status_payload['combined_bridge_component']['approved']} "
        f"limits={deployment_status_payload['combined_bridge_component']['limits']}"
    )
    md.append("")
    _write_text(reports / "p24g_organism_lead_scorer_v1.md", "\n".join(md) + "\n")

    print(f"out_root={out_root}")
    print(f"eligible_lane_rows={len(rows)}")
    print(f"selected_model_id={best_model}")
    print("artifacts_written=8")


if __name__ == "__main__":
    main()
