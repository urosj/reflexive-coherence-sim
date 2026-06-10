#!/usr/bin/env python3
"""Train 24G Phase-2 execute-behavior predictor (P1).

Implements:
- lane-level training rows only
- primary target: sustained_single_episode vs no_feedback_regime
- secondary target: strict 2/2 vs 0/2
- grouped evaluation (family, anchor, family_anchor)
- baselines: random, family-only, anchor-only, family+anchor-only, readiness-only logistic
- candidate models: logistic_core, tree_core, logistic_familyaware
- calibration artifacts and governance checks

Dependency policy:
- requires scikit-learn in active environment.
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
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier, export_text


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_DATASET = (
    "outputs/p22/S24g-phase1-build-smoke-2026-04-08-r1/reports/"
    "p24g_prepare_execute_assessment_dataset_v1.json"
)
DEFAULT_SHIFT_POLICY = "experiments/policies/p24g/p24g_shift_warning_threshold_policy_v1.json"
DEFAULT_ENCODING_POLICY = "experiments/policies/p24g/p24g_categorical_encoding_policy_v1.json"
DEFAULT_TRAINING_POLICY = "experiments/policies/p24g/p24g_training_inclusion_policy_v1.json"
DEFAULT_PROBABILITY_BAND_POLICY = "experiments/policies/p24g/p24g_probability_to_band_mapping_policy_v1.json"
DEFAULT_OUT = "outputs/p22/S24g-phase2-execute-behavior-train-2026-04-08-r1"

PRIMARY_POS_LABEL = "sustained_single_episode"
PRIMARY_NEG_LABEL = "no_feedback_regime"
SECONDARY_POS_LABEL = "2/2"
SECONDARY_NEG_LABEL = "0/2"

PRIMARY_TARGET_ID = "p1_regime_sustained_vs_dark"
SECONDARY_TARGET_ID = "p1_strict_2of2_vs_0of2"

EPS = 1e-9


# ------------------------------
# Generic helpers
# ------------------------------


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


def _clip_prob(p: np.ndarray) -> np.ndarray:
    return np.clip(p, EPS, 1.0 - EPS)


def _safe_mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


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


# ------------------------------
# Metrics
# ------------------------------


def _auc_roc(y_true: np.ndarray, y_prob: np.ndarray) -> float | None:
    y = y_true.astype(int)
    pos = int(np.sum(y == 1))
    neg = int(np.sum(y == 0))
    if pos == 0 or neg == 0:
        return None

    order = np.argsort(y_prob)
    ranks = np.empty_like(order, dtype=float)
    ranks[order] = np.arange(1, len(y_prob) + 1)

    pos_rank_sum = float(np.sum(ranks[y == 1]))
    auc = (pos_rank_sum - (pos * (pos + 1) / 2.0)) / float(pos * neg)
    return float(auc)


def _classification_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> dict[str, Any]:
    y = y_true.astype(int)
    p = _clip_prob(y_prob.astype(float))
    pred = (p >= threshold).astype(int)

    n = int(len(y))
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))

    tp = int(np.sum((pred == 1) & (y == 1)))
    tn = int(np.sum((pred == 0) & (y == 0)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))

    accuracy = float((tp + tn) / n) if n > 0 else None
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else None
    recall = float(tp / (tp + fn)) if (tp + fn) > 0 else None
    f1 = None
    if precision is not None and recall is not None and (precision + recall) > 0:
        f1 = float(2.0 * precision * recall / (precision + recall))

    tpr = float(tp / (tp + fn)) if (tp + fn) > 0 else None
    tnr = float(tn / (tn + fp)) if (tn + fp) > 0 else None
    balanced_accuracy = float((tpr + tnr) / 2.0) if tpr is not None and tnr is not None else None

    brier = float(np.mean((p - y) ** 2)) if n > 0 else None
    logloss = float(np.mean(-(y * np.log(p) + (1 - y) * np.log(1 - p)))) if n > 0 else None
    auc = _auc_roc(y, p)

    # ranking utility for decision usefulness proxy
    k = max(1, int(round(0.2 * n))) if n > 0 else 0
    topk_precision = None
    topk_recall = None
    topk_hit = None
    if n > 0 and k > 0:
        idx = np.argsort(-p)[:k]
        hits = int(np.sum(y[idx] == 1))
        topk_precision = float(hits / k)
        topk_recall = float(hits / n_pos) if n_pos > 0 else None
        topk_hit = bool(hits > 0)

    return {
        "n": n,
        "n_pos": n_pos,
        "n_neg": n_neg,
        "positive_rate": float(n_pos / n) if n > 0 else None,
        "accuracy": accuracy,
        "balanced_accuracy": balanced_accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "brier": brier,
        "logloss": logloss,
        "auc_roc": auc,
        "topk_fraction": 0.2,
        "k": k,
        "precision_at_k": topk_precision,
        "recall_at_k": topk_recall,
        "topk_hit": topk_hit,
    }


def _decision_usefulness_score(metrics: dict[str, Any]) -> float:
    # Higher is better. Prioritize ranking utility while penalizing miscalibration.
    p_at_k = metrics.get("precision_at_k")
    brier = metrics.get("brier")
    auc = metrics.get("auc_roc")

    score = 0.0
    if p_at_k is not None:
        score += 1.0 * float(p_at_k)
    if auc is not None:
        score += 0.25 * float(auc)
    if brier is not None:
        score -= 0.5 * float(brier)
    return float(score)


# ------------------------------
# Feature encoding
# ------------------------------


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
            raise ValueError("Encoder must be fitted before transform")

        x_rows: list[list[float]] = []
        feature_names: list[str] = []

        # numeric core first
        feature_names.extend(self.numeric_features)

        if self.include_context:
            feature_names.extend([f"ctx_family_is_{f}" for f in self.family_order])
            feature_names.extend([f"ctx_anchor_is_{a}" for a in self.anchor_order])
            feature_names.append("ctx_homeostat_mode_is_off")

            if self.include_interactions:
                feature_names.extend([f"ctx_family_{f}__anchor_{a}" for f in self.family_order for a in self.anchor_order])
                feature_names.extend([f"ctx_family_{f}__homeostat_off" for f in self.family_order])
                feature_names.extend([f"ctx_anchor_{a}__homeostat_off" for a in self.anchor_order])

        for row in rows:
            vec: list[float] = []

            # numeric standardized
            for feat in self.numeric_features:
                if row.get(feat) is None:
                    raise ValueError(f"Missing required numeric feature '{feat}' for lane={row.get('lane_key')}")
                mu = self.scaler_means[feat]
                sd = self.scaler_stds[feat]
                vec.append(float((float(row[feat]) - mu) / sd))

            if self.include_context:
                fam = str(row.get("family") or "")
                anc = str(row.get("anchor") or "")
                mode = str(row.get("homeostat_mode") or "")

                if fam not in self.family_order:
                    raise ValueError(f"Unknown family category '{fam}'")
                if anc not in self.anchor_order:
                    raise ValueError(f"Unknown anchor category '{anc}'")
                if mode not in {"domain", "off"}:
                    raise ValueError(f"Unknown homeostat_mode '{mode}'")

                fam_onehot = [1.0 if fam == f else 0.0 for f in self.family_order]
                anc_onehot = [1.0 if anc == a else 0.0 for a in self.anchor_order]
                h_off = 1.0 if mode == "off" else 0.0

                vec.extend(fam_onehot)
                vec.extend(anc_onehot)
                vec.append(h_off)

                if self.include_interactions:
                    vec.extend([fv * av for fv in fam_onehot for av in anc_onehot])
                    vec.extend([fv * h_off for fv in fam_onehot])
                    vec.extend([av * h_off for av in anc_onehot])

            x_rows.append(vec)

        x = np.asarray(x_rows, dtype=float)
        return EncodedMatrix(
            x=x,
            feature_names=feature_names,
            scaler_means=dict(self.scaler_means),
            scaler_stds=dict(self.scaler_stds),
        )


# ------------------------------
# Models
# ------------------------------


class PredictModel:
    def predict_proba(self, rows: list[dict[str, Any]]) -> np.ndarray:
        raise NotImplementedError

    def to_artifact(self) -> dict[str, Any]:
        raise NotImplementedError


@dataclass
class ConstantProbabilityModel(PredictModel):
    p: float

    def predict_proba(self, rows: list[dict[str, Any]]) -> np.ndarray:
        return np.full((len(rows),), float(self.p), dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        return {"model_type": "constant_probability", "p": float(self.p)}


@dataclass
class RandomUniformModel(PredictModel):
    seed: int

    def predict_proba(self, rows: list[dict[str, Any]]) -> np.ndarray:
        vals = []
        for row in rows:
            key = str(
                row.get("lane_context_key")
                or row.get("lane_key")
                or row.get("lane_run_context_key")
                or row.get("lane_run_key")
                or ""
            )
            vals.append(_deterministic_u01(key, self.seed))
        return np.asarray(vals, dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        return {"model_type": "random_uniform", "seed": int(self.seed)}


@dataclass
class LookupMeanModel(PredictModel):
    key_fields: list[str]
    global_mean: float
    per_key_mean: dict[str, float]

    def _row_key(self, row: dict[str, Any]) -> str:
        return "|".join(str(row.get(k) or "") for k in self.key_fields)

    def predict_proba(self, rows: list[dict[str, Any]]) -> np.ndarray:
        out = []
        for row in rows:
            key = self._row_key(row)
            out.append(float(self.per_key_mean.get(key, self.global_mean)))
        return np.asarray(out, dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        return {
            "model_type": "lookup_mean",
            "key_fields": list(self.key_fields),
            "global_mean": float(self.global_mean),
            "per_key_mean": dict(self.per_key_mean),
        }


@dataclass
class LogisticRegressionModel(PredictModel):
    encoder: FeatureEncoder
    estimator: LogisticRegression

    def predict_proba(self, rows: list[dict[str, Any]]) -> np.ndarray:
        em = self.encoder.transform(rows)
        proba = self.estimator.predict_proba(em.x)
        classes = np.asarray(self.estimator.classes_, dtype=int)
        idx = np.where(classes == 1)[0]
        if idx.size == 0:
            if classes.size == 1 and int(classes[0]) == 0:
                return np.zeros((em.x.shape[0],), dtype=float)
            if classes.size == 1 and int(classes[0]) == 1:
                return np.ones((em.x.shape[0],), dtype=float)
            raise ValueError(f"Unexpected logistic classes: {classes.tolist()}")
        return np.asarray(proba[:, int(idx[0])], dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        # Feature names without requiring transform on empty rows.
        names = list(self.encoder.numeric_features)
        if self.encoder.include_context:
            names.extend([f"ctx_family_is_{f}" for f in self.encoder.family_order])
            names.extend([f"ctx_anchor_is_{a}" for a in self.encoder.anchor_order])
            names.append("ctx_homeostat_mode_is_off")
            if self.encoder.include_interactions:
                names.extend([f"ctx_family_{f}__anchor_{a}" for f in self.encoder.family_order for a in self.encoder.anchor_order])
                names.extend([f"ctx_family_{f}__homeostat_off" for f in self.encoder.family_order])
                names.extend([f"ctx_anchor_{a}__homeostat_off" for a in self.encoder.anchor_order])

        intercept = self.estimator.intercept_
        coef = self.estimator.coef_
        coef_feature_names = ["intercept"] + names
        coef_rows: list[list[float]] = []
        for r in range(coef.shape[0]):
            row = [float(intercept[r])] + [float(v) for v in coef[r].tolist()]
            coef_rows.append(row)

        return {
            "model_type": "sklearn_logistic_regression_l2",
            "classes": [int(x) for x in np.asarray(self.estimator.classes_, dtype=int).tolist()],
            "coef_rows_with_intercept": coef_rows,
            "coef_feature_names": coef_feature_names,
            "estimator_params": self.estimator.get_params(deep=False),
            "encoder": {
                "numeric_features": list(self.encoder.numeric_features),
                "family_order": list(self.encoder.family_order),
                "anchor_order": list(self.encoder.anchor_order),
                "include_context": bool(self.encoder.include_context),
                "include_interactions": bool(self.encoder.include_interactions),
                "scaler_means": dict(self.encoder.scaler_means or {}),
                "scaler_stds": dict(self.encoder.scaler_stds or {}),
            },
        }


@dataclass
class ShallowTreeModel(PredictModel):
    encoder: FeatureEncoder
    estimator: DecisionTreeClassifier
    feature_names: list[str]

    def predict_proba(self, rows: list[dict[str, Any]]) -> np.ndarray:
        em = self.encoder.transform(rows)
        proba = self.estimator.predict_proba(em.x)
        classes = np.asarray(self.estimator.classes_, dtype=int)
        idx = np.where(classes == 1)[0]
        if idx.size == 0:
            if classes.size == 1 and int(classes[0]) == 0:
                return np.zeros((em.x.shape[0],), dtype=float)
            if classes.size == 1 and int(classes[0]) == 1:
                return np.ones((em.x.shape[0],), dtype=float)
            raise ValueError(f"Unexpected tree classes: {classes.tolist()}")
        return np.asarray(proba[:, int(idx[0])], dtype=float)

    def to_artifact(self) -> dict[str, Any]:
        tree_ = self.estimator.tree_
        node_rows = []
        for i in range(int(tree_.node_count)):
            feature_idx = int(tree_.feature[i])
            node_rows.append(
                {
                    "node_id": i,
                    "is_leaf": bool(tree_.children_left[i] == tree_.children_right[i]),
                    "left_child": int(tree_.children_left[i]),
                    "right_child": int(tree_.children_right[i]),
                    "feature_index": feature_idx,
                    "feature_name": self.feature_names[feature_idx] if feature_idx >= 0 else None,
                    "threshold": float(tree_.threshold[i]),
                    "impurity": float(tree_.impurity[i]),
                    "n_node_samples": int(tree_.n_node_samples[i]),
                    "weighted_n_node_samples": float(tree_.weighted_n_node_samples[i]),
                    "value": [float(v) for v in tree_.value[i].ravel().tolist()],
                }
            )

        return {
            "model_type": "sklearn_decision_tree_depth2",
            "classes": [int(x) for x in np.asarray(self.estimator.classes_, dtype=int).tolist()],
            "feature_names": list(self.feature_names),
            "estimator_params": self.estimator.get_params(deep=False),
            "tree_summary": {
                "max_depth": int(self.estimator.get_depth()),
                "n_leaves": int(self.estimator.get_n_leaves()),
                "node_count": int(tree_.node_count),
                "export_text": export_text(self.estimator, feature_names=self.feature_names, decimals=4),
            },
            "tree_nodes": node_rows,
            "encoder": {
                "numeric_features": list(self.encoder.numeric_features),
                "family_order": list(self.encoder.family_order),
                "anchor_order": list(self.encoder.anchor_order),
                "include_context": bool(self.encoder.include_context),
                "include_interactions": bool(self.encoder.include_interactions),
                "scaler_means": dict(self.encoder.scaler_means or {}),
                "scaler_stds": dict(self.encoder.scaler_stds or {}),
            },
        }


def _fit_logistic_regression(
    rows: list[dict[str, Any]],
    y: np.ndarray,
    *,
    encoder: FeatureEncoder,
    l2: float,
    random_seed: int,
    class_weight: str | None = None,
) -> PredictModel:
    if len(np.unique(y.astype(int))) < 2:
        return ConstantProbabilityModel(p=float(np.mean(y)))

    em = encoder.fit_transform(rows)
    y_int = y.astype(int)
    c_val = float(1.0 / max(float(l2), 1e-9))
    estimator = LogisticRegression(
        C=c_val,
        solver="lbfgs",
        max_iter=2000,
        random_state=int(random_seed),
        class_weight=class_weight,
    )
    estimator.fit(em.x, y_int)
    return LogisticRegressionModel(encoder=encoder, estimator=estimator)


def _fit_tree_depth2(
    rows: list[dict[str, Any]],
    y: np.ndarray,
    *,
    encoder: FeatureEncoder,
    random_seed: int,
    min_leaf: int = 4,
) -> PredictModel:
    if len(np.unique(y.astype(int))) < 2:
        return ConstantProbabilityModel(p=float(np.mean(y)))

    em = encoder.fit_transform(rows)
    y_int = y.astype(int)
    feature_names = list(em.feature_names)
    estimator = DecisionTreeClassifier(
        criterion="gini",
        max_depth=2,
        min_samples_leaf=int(min_leaf),
        random_state=int(random_seed),
    )
    estimator.fit(em.x, y_int)
    return ShallowTreeModel(encoder=encoder, estimator=estimator, feature_names=feature_names)


# ------------------------------
# Dataset preparation
# ------------------------------


def _load_lane_training_rows(
    dataset_path: Path,
    *,
    strict_feature_mode: bool,
    training_policy: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    dataset = _read_json(dataset_path)

    if str(dataset.get("schema_id") or "") != "p24g_prepare_execute_assessment_dataset_v1":
        raise ValueError(f"Unexpected dataset schema_id: {dataset.get('schema_id')}")

    lane_rows = dataset.get("lane_rows")
    if not isinstance(lane_rows, list):
        raise ValueError("Dataset missing lane_rows list")

    feature_manifest = dataset.get("feature_manifest")
    if not isinstance(feature_manifest, list):
        raise ValueError("Dataset missing feature_manifest")

    manifest_by_feature = {
        str(m.get("feature_name") or ""): m for m in feature_manifest if isinstance(m, dict)
    }

    include_labels = set(
        str(x) for x in ((training_policy.get("normative_rules") or {}).get("include_lane_regime_class") or [])
    )
    include_labels = include_labels or {PRIMARY_POS_LABEL, PRIMARY_NEG_LABEL}

    allowed_context = set(
        str(x) for x in ((training_policy.get("normative_rules") or {}).get("allow_label_context_status") or [])
    )
    allowed_context = allowed_context or {"deterministic", "authoritative"}

    # P1 training eligible lanes only.
    rows = [r for r in lane_rows if isinstance(r, dict) and bool(r.get("p1_training_eligible_v1"))]

    # Ensure labels/contexts are deterministic and valid.
    for r in rows:
        regime = str(r.get("lane_regime_class") or "")
        strict_status = str(r.get("strict_status") or "")
        context = str(r.get("label_context_status") or "")
        if regime not in include_labels:
            raise ValueError(f"Unexpected regime label in eligible lane row: {regime}")
        if strict_status not in {SECONDARY_POS_LABEL, SECONDARY_NEG_LABEL}:
            raise ValueError(f"Unexpected strict label in eligible lane row: {strict_status}")
        if context not in allowed_context:
            raise ValueError(f"Unexpected label_context_status for eligible lane row: {context}")

    # Lane-level join integrity and contradictory-label guard.
    lane_key_to_labels: dict[str, set[tuple[str, str]]] = {}
    lane_key_dupes: Counter[str] = Counter()
    for r in rows:
        lane_key = str(r.get("lane_context_key") or r.get("lane_key") or "")
        if not lane_key:
            fam = str(r.get("family") or "").strip().lower()
            anc = str(r.get("anchor") or "").strip().lower()
            xi = str(r.get("xi") or "").strip().zfill(3)
            z = str(r.get("z") or "").strip().zfill(3)
            mode = str(r.get("homeostat_mode") or "").strip().lower()
            pc = str(r.get("policy_cell") or "").strip().lower() or "na"
            lane_key = f"{fam}|{anc}|{xi}|{z}|mode:{mode}|pc:{pc}"

        regime = str(r.get("lane_regime_class") or "")
        strict_status = str(r.get("strict_status") or "")
        lane_key_to_labels.setdefault(lane_key, set()).add((regime, strict_status))
        lane_key_dupes[lane_key] += 1

    contradictory_lane_keys = sorted([k for k, labs in lane_key_to_labels.items() if len(labs) > 1])
    if contradictory_lane_keys:
        raise ValueError(
            "Contradictory labels detected for eligible lane key(s): "
            + ", ".join(contradictory_lane_keys[:10])
        )

    duplicate_lane_keys = sorted([k for k, c in lane_key_dupes.items() if c > 1])
    if duplicate_lane_keys:
        raise ValueError(
            "Duplicate eligible lane key(s) detected (lane-level training must be unique): "
            + ", ".join(duplicate_lane_keys[:10])
        )

    exclusion_counter = Counter(str(r.get("p1_training_exclusion_reason") or "unspecified") for r in lane_rows if isinstance(r, dict))
    label_context_counter = Counter(str(r.get("label_context_status") or "missing") for r in lane_rows if isinstance(r, dict))
    rerun_count_counter = Counter(int(r.get("rerun_count") or 0) for r in lane_rows if isinstance(r, dict))

    summary = {
        "dataset_path": _rel(dataset_path),
        "schema_id": dataset.get("schema_id"),
        "total_lane_rows": len(lane_rows),
        "eligible_lane_rows": len(rows),
        "eligible_label_counts": {
            "lane_regime_class": dict(
                Counter(str(r.get("lane_regime_class") or "missing") for r in rows)
            ),
            "strict_status": dict(
                Counter(str(r.get("strict_status") or "missing") for r in rows)
            ),
        },
        "all_rows_label_context_status_counts": dict(label_context_counter),
        "all_rows_exclusion_reason_counts": dict(exclusion_counter),
        "eligible_by_family": {
            k: sum(1 for r in rows if str(r.get("family") or "") == k)
            for k in sorted({str(r.get("family") or "") for r in rows})
        },
        "eligible_by_anchor": {
            k: sum(1 for r in rows if str(r.get("anchor") or "") == k)
            for k in sorted({str(r.get("anchor") or "") for r in rows})
        },
        "lane_key_integrity": {
            "eligible_unique_lane_keys": len(lane_key_to_labels),
            "eligible_duplicate_lane_keys": len(duplicate_lane_keys),
            "eligible_contradictory_label_lane_keys": len(contradictory_lane_keys),
        },
        "lane_aggregation": {
            "rerun_count_distribution_all_rows": dict(sorted(rerun_count_counter.items(), key=lambda kv: kv[0])),
            "all_rows_have_rerun_ids": bool(all(isinstance(r.get("rerun_ids"), list) for r in lane_rows if isinstance(r, dict))),
        },
    }

    if strict_feature_mode:
        # require all selected features to declare pre_execute mode in manifest (checked later per feature set)
        pass

    policy_refs = dataset.get("policies") or {}
    return rows, summary, {"manifest_by_feature": manifest_by_feature, "policy_refs": policy_refs}


def _build_targets(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    y_primary = np.asarray([1 if str(r.get("lane_regime_class")) == PRIMARY_POS_LABEL else 0 for r in rows], dtype=float)
    y_secondary = np.asarray([1 if str(r.get("strict_status")) == SECONDARY_POS_LABEL else 0 for r in rows], dtype=float)

    return {
        PRIMARY_TARGET_ID: y_primary,
        SECONDARY_TARGET_ID: y_secondary,
    }


# ------------------------------
# CV/evaluation
# ------------------------------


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
    raise ValueError(f"Unknown axis: {axis}")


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


def _threshold_for_axis(thresh: FoldThresholds, axis: str) -> int:
    if axis == "family":
        return int(thresh.family)
    if axis == "anchor":
        return int(thresh.anchor)
    if axis == "family_anchor":
        return int(thresh.family_anchor)
    raise ValueError(axis)


def _fit_baseline_lookup(rows: list[dict[str, Any]], y: np.ndarray, key_fields: list[str]) -> LookupMeanModel:
    global_mean = float(np.mean(y))
    buckets: dict[str, list[float]] = {}
    for r, t in zip(rows, y.tolist(), strict=False):
        key = "|".join(str(r.get(k) or "") for k in key_fields)
        buckets.setdefault(key, []).append(float(t))
    per_key_mean = {k: float(sum(v) / len(v)) for k, v in buckets.items()}
    return LookupMeanModel(key_fields=key_fields, global_mean=global_mean, per_key_mean=per_key_mean)


def _build_model(
    model_id: str,
    train_rows: list[dict[str, Any]],
    y_train: np.ndarray,
    *,
    numeric_core_features: list[str],
    encoding_policy: dict[str, Any],
    l2: float,
    random_seed: int,
) -> PredictModel:
    fam_order = list(((encoding_policy.get("normative_rules") or {}).get("stage_a_encoding") or {}).get("family_id", {}).get("known_order") or [])
    anc_order = list(((encoding_policy.get("normative_rules") or {}).get("stage_a_encoding") or {}).get("anchor_id", {}).get("known_order") or [])

    if model_id == "random_uniform":
        return RandomUniformModel(seed=random_seed)

    if model_id == "family_only":
        return _fit_baseline_lookup(train_rows, y_train, key_fields=["family"])
    if model_id == "anchor_only":
        return _fit_baseline_lookup(train_rows, y_train, key_fields=["anchor"])
    if model_id == "family_anchor_only":
        return _fit_baseline_lookup(train_rows, y_train, key_fields=["family", "anchor"])

    if model_id == "readiness_logistic":
        enc = FeatureEncoder(
            numeric_features=["prepare_exec_eligible_fraction"],
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_logistic_regression(train_rows, y_train, encoder=enc, l2=l2, random_seed=random_seed)

    if model_id == "readiness_logistic_balanced":
        enc = FeatureEncoder(
            numeric_features=["prepare_exec_eligible_fraction"],
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_logistic_regression(
            train_rows,
            y_train,
            encoder=enc,
            l2=l2,
            random_seed=random_seed,
            class_weight="balanced",
        )

    if model_id == "logistic_core":
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_logistic_regression(train_rows, y_train, encoder=enc, l2=l2, random_seed=random_seed)

    if model_id == "logistic_core_balanced":
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_logistic_regression(
            train_rows,
            y_train,
            encoder=enc,
            l2=l2,
            random_seed=random_seed,
            class_weight="balanced",
        )

    if model_id == "tree_core":
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=False,
            include_interactions=False,
        )
        return _fit_tree_depth2(train_rows, y_train, encoder=enc, random_seed=random_seed, min_leaf=4)

    if model_id == "logistic_familyaware":
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=True,
            include_interactions=True,
        )
        return _fit_logistic_regression(train_rows, y_train, encoder=enc, l2=l2, random_seed=random_seed)

    if model_id == "logistic_familyaware_balanced":
        enc = FeatureEncoder(
            numeric_features=numeric_core_features,
            family_order=fam_order,
            anchor_order=anc_order,
            include_context=True,
            include_interactions=True,
        )
        return _fit_logistic_regression(
            train_rows,
            y_train,
            encoder=enc,
            l2=l2,
            random_seed=random_seed,
            class_weight="balanced",
        )

    raise ValueError(f"Unknown model_id: {model_id}")


def _evaluate_axis(
    rows: list[dict[str, Any]],
    y: np.ndarray,
    *,
    axis: str,
    model_ids: list[str],
    numeric_core_features: list[str],
    encoding_policy: dict[str, Any],
    l2: float,
    random_seed: int,
    thresholds: FoldThresholds,
) -> dict[str, Any]:
    splits = _split_indices_by_group(rows, axis)
    n = len(rows)

    out: dict[str, Any] = {
        "axis": axis,
        "fold_count": len(splits),
        "models": {},
    }

    for model_id in model_ids:
        oof = np.full((n,), np.nan, dtype=float)
        fold_rows: list[dict[str, Any]] = []

        for g, train_idx, test_idx in splits:
            train_rows = [rows[i] for i in train_idx.tolist()]
            test_rows = [rows[i] for i in test_idx.tolist()]
            y_train = y[train_idx]
            y_test = y[test_idx]

            model = _build_model(
                model_id,
                train_rows,
                y_train,
                numeric_core_features=numeric_core_features,
                encoding_policy=encoding_policy,
                l2=l2,
                random_seed=random_seed,
            )
            pred = model.predict_proba(test_rows)
            oof[test_idx] = pred

            metrics = _classification_metrics(y_test, pred)
            n_support = int(metrics["n"])
            min_n = _threshold_for_axis(thresholds, axis)
            fold_rows.append(
                {
                    "group": g,
                    "n_support": n_support,
                    "bounded_small_sample": bool(n_support < min_n),
                    "min_support_threshold": min_n,
                    "metrics": metrics,
                }
            )

        if np.isnan(oof).any():
            missing = int(np.sum(np.isnan(oof)))
            raise ValueError(f"OOF predictions incomplete for model={model_id} axis={axis} missing={missing}")

        overall = _classification_metrics(y, oof)
        overall["decision_usefulness_score"] = _decision_usefulness_score(overall)

        by_group_summary = []
        for fr in fold_rows:
            row = {
                "group": fr["group"],
                "n_support": fr["n_support"],
                "bounded_small_sample": fr["bounded_small_sample"],
                "min_support_threshold": fr["min_support_threshold"],
                "positive_rate": fr["metrics"].get("positive_rate"),
                "auc_roc": fr["metrics"].get("auc_roc"),
                "brier": fr["metrics"].get("brier"),
                "precision_at_k": fr["metrics"].get("precision_at_k"),
            }
            by_group_summary.append(row)

        out["models"][model_id] = {
            "overall": overall,
            "fold_rows": fold_rows,
            "by_group_summary": by_group_summary,
            "oof_predictions": [float(x) for x in oof.tolist()],
        }

    return out


def _evaluate_target(
    rows: list[dict[str, Any]],
    y: np.ndarray,
    *,
    target_id: str,
    model_ids: list[str],
    numeric_core_features: list[str],
    encoding_policy: dict[str, Any],
    l2: float,
    random_seed: int,
    thresholds: FoldThresholds,
) -> dict[str, Any]:
    axes = ["family", "anchor", "family_anchor"]
    axis_results = {}
    for axis in axes:
        axis_results[axis] = _evaluate_axis(
            rows,
            y,
            axis=axis,
            model_ids=model_ids,
            numeric_core_features=numeric_core_features,
            encoding_policy=encoding_policy,
            l2=l2,
            random_seed=random_seed,
            thresholds=thresholds,
        )

    # Model summary across axes.
    summary_by_model: dict[str, dict[str, Any]] = {}
    for m in model_ids:
        metrics_axis = {
            axis: axis_results[axis]["models"][m]["overall"] for axis in axes
        }
        mean_use = _safe_mean([float(metrics_axis[a]["decision_usefulness_score"]) for a in axes])
        mean_brier = _safe_mean([float(metrics_axis[a]["brier"]) for a in axes if metrics_axis[a].get("brier") is not None])
        auc_vals = [metrics_axis[a].get("auc_roc") for a in axes if metrics_axis[a].get("auc_roc") is not None]
        mean_auc = _safe_mean([float(v) for v in auc_vals]) if auc_vals else None

        summary_by_model[m] = {
            "mean_decision_usefulness": mean_use,
            "mean_brier": mean_brier,
            "mean_auc_roc": mean_auc,
            "by_axis": metrics_axis,
        }

    return {
        "target_id": target_id,
        "axis_results": axis_results,
        "summary_by_model": summary_by_model,
    }


# ------------------------------
# Calibration
# ------------------------------


def _reliability_bins(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> dict[str, Any]:
    y = y_true.astype(int)
    p = y_prob.astype(float)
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
            rows.append(
                {
                    "bin": i,
                    "lower": lo,
                    "upper": hi,
                    "n": 0,
                    "avg_pred": None,
                    "obs_rate": None,
                    "abs_gap": None,
                }
            )
            continue
        avg_pred = float(np.mean(p[idx]))
        obs = float(np.mean(y[idx]))
        gap = abs(avg_pred - obs)
        ece += float((idx.size / n) * gap)
        rows.append(
            {
                "bin": i,
                "lower": lo,
                "upper": hi,
                "n": int(idx.size),
                "avg_pred": avg_pred,
                "obs_rate": obs,
                "abs_gap": gap,
            }
        )

    brier = float(np.mean((p - y) ** 2)) if n > 0 else None
    return {
        "n": int(n),
        "brier": brier,
        "ece": float(ece),
        "bins": rows,
    }


def _row_lane_key(row: dict[str, Any]) -> str:
    lane_key = str(row.get("lane_context_key") or row.get("lane_key") or "")
    if lane_key:
        return lane_key
    fam = str(row.get("family") or "").strip().lower()
    anc = str(row.get("anchor") or "").strip().lower()
    xi = str(row.get("xi") or "").strip().zfill(3)
    z = str(row.get("z") or "").strip().zfill(3)
    mode = str(row.get("homeostat_mode") or "").strip().lower()
    pc = str(row.get("policy_cell") or "").strip().lower() or "na"
    return f"{fam}|{anc}|{xi}|{z}|mode:{mode}|pc:{pc}"


def _build_split_manifest(rows: list[dict[str, Any]], *, axis: str, thresholds: FoldThresholds) -> dict[str, Any]:
    splits = _split_indices_by_group(rows, axis)
    min_n = _threshold_for_axis(thresholds, axis)
    fold_rows = []
    for g, train_idx, test_idx in splits:
        train_lane_keys = [_row_lane_key(rows[i]) for i in train_idx.tolist()]
        test_lane_keys = [_row_lane_key(rows[i]) for i in test_idx.tolist()]
        inter = sorted(set(train_lane_keys).intersection(set(test_lane_keys)))
        fold_rows.append(
            {
                "group": g,
                "n_train": int(train_idx.size),
                "n_test": int(test_idx.size),
                "min_support_threshold": int(min_n),
                "bounded_small_sample": bool(test_idx.size < min_n),
                "train_lane_keys": train_lane_keys,
                "test_lane_keys": test_lane_keys,
                "train_test_isolation_ok": len(inter) == 0,
                "train_test_overlap_lane_keys": inter,
            }
        )
    return {
        "axis": axis,
        "fold_count": len(fold_rows),
        "folds": fold_rows,
    }


def _assign_band_from_structured_rules(p: float, rules: list[dict[str, Any]]) -> str:
    x = float(p)
    for rule in rules:
        lo = rule.get("lower_bound")
        hi = rule.get("upper_bound")
        lo_inc = bool(rule.get("lower_inclusive"))
        hi_inc = bool(rule.get("upper_inclusive"))
        lo_ok = True
        hi_ok = True
        if lo is not None:
            lo_f = float(lo)
            lo_ok = x >= lo_f if lo_inc else x > lo_f
        if hi is not None:
            hi_f = float(hi)
            hi_ok = x <= hi_f if hi_inc else x < hi_f
        if lo_ok and hi_ok:
            return str(rule.get("band") or "")
    raise ValueError(f"No P1 decision band matched probability {x}")


def _build_p1_band_validation(
    *,
    probability_policy: dict[str, Any],
    probs: np.ndarray,
    y_true: np.ndarray,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    p1_rules = (
        (probability_policy.get("normative_rules") or {})
        .get("p1_probability_decision_thresholds", {})
        .get("decision_rules_structured")
        or []
    )
    if not p1_rules:
        raise ValueError("Probability policy missing p1 decision_rules_structured")

    assigned = [_assign_band_from_structured_rules(float(p), p1_rules) for p in probs.tolist()]
    band_counts = Counter(assigned)

    band_rows = []
    for band in sorted(band_counts.keys()):
        idx = [i for i, b in enumerate(assigned) if b == band]
        yy = y_true[np.asarray(idx, dtype=int)] if idx else np.asarray([], dtype=float)
        pp = probs[np.asarray(idx, dtype=int)] if idx else np.asarray([], dtype=float)
        band_rows.append(
            {
                "band": band,
                "n": len(idx),
                "observed_positive_rate": float(np.mean(yy)) if yy.size > 0 else None,
                "avg_pred_probability": float(np.mean(pp)) if pp.size > 0 else None,
            }
        )

    th = (probability_policy.get("normative_rules") or {}).get("p1_probability_decision_thresholds") or {}
    pos_conf = float(th.get("positive_confident", 0.7))
    pos_tent = float(th.get("positive_tentative", 0.55))
    unc_low = float(th.get("uncertain_low", 0.45))
    dark_tent = float(th.get("dark_tentative", 0.3))
    eps = 1e-9
    edge_values = [
        0.0,
        max(0.0, dark_tent - eps),
        dark_tent,
        min(1.0, dark_tent + eps),
        max(0.0, unc_low - eps),
        unc_low,
        min(1.0, unc_low + eps),
        max(0.0, pos_tent - eps),
        pos_tent,
        min(1.0, pos_tent + eps),
        max(0.0, pos_conf - eps),
        pos_conf,
        min(1.0, pos_conf + eps),
        1.0,
    ]

    edge_cases = []
    for v in edge_values:
        edge_cases.append(
            {
                "p_sustained": float(v),
                "assigned_band": _assign_band_from_structured_rules(float(v), p1_rules),
            }
        )

    row_assignments = []
    for i, row in enumerate(rows):
        row_assignments.append(
            {
                "lane_key": _row_lane_key(row),
                "family": str(row.get("family") or ""),
                "anchor": str(row.get("anchor") or ""),
                "p_sustained": float(probs[i]),
                "assigned_p1_decision_band": assigned[i],
                "observed_label": int(y_true[i]),
            }
        )

    return {
        "schema_id": "p24g_execute_behavior_predictor_probability_band_validation_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": probability_policy.get("policy_id"),
        "policy_schema_id": probability_policy.get("schema_id"),
        "policy_version": probability_policy.get("version"),
        "policy_content_hash_sha256": probability_policy.get("content_hash_sha256"),
        "edge_case_assignments": edge_cases,
        "oof_band_counts": dict(sorted(band_counts.items(), key=lambda kv: kv[0])),
        "oof_band_summary": band_rows,
        "oof_row_assignments": row_assignments,
    }


def _build_error_analysis(
    *,
    rows: list[dict[str, Any]],
    y_true: np.ndarray,
    y_prob: np.ndarray,
    decision_threshold: float,
    p1_band_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    pred = (y_prob >= float(decision_threshold)).astype(int)
    y = y_true.astype(int)
    fp_idx = [i for i in range(len(rows)) if pred[i] == 1 and y[i] == 0]
    fn_idx = [i for i in range(len(rows)) if pred[i] == 0 and y[i] == 1]

    def _agg(indices: list[int], keys: list[str]) -> list[dict[str, Any]]:
        ctr: Counter[str] = Counter()
        for i in indices:
            r = rows[i]
            key = "|".join(str(r.get(k) or "") for k in keys)
            ctr[key] += 1
        out = []
        for k, n in sorted(ctr.items(), key=lambda kv: (-kv[1], kv[0])):
            parts = k.split("|")
            payload = {"count": int(n)}
            for j, field in enumerate(keys):
                payload[field] = parts[j] if j < len(parts) else ""
            out.append(payload)
        return out

    band_by_lane = {str(r["lane_key"]): str(r["assigned_p1_decision_band"]) for r in p1_band_rows}

    fp_rows = []
    for i in sorted(fp_idx, key=lambda j: -float(y_prob[j])):
        r = rows[i]
        lane_key = _row_lane_key(r)
        fp_rows.append(
            {
                "lane_key": lane_key,
                "family": str(r.get("family") or ""),
                "anchor": str(r.get("anchor") or ""),
                "p_sustained": float(y_prob[i]),
                "assigned_p1_decision_band": band_by_lane.get(lane_key),
                "observed_label": int(y[i]),
            }
        )

    fn_rows = []
    for i in sorted(fn_idx, key=lambda j: float(y_prob[j])):
        r = rows[i]
        lane_key = _row_lane_key(r)
        fn_rows.append(
            {
                "lane_key": lane_key,
                "family": str(r.get("family") or ""),
                "anchor": str(r.get("anchor") or ""),
                "p_sustained": float(y_prob[i]),
                "assigned_p1_decision_band": band_by_lane.get(lane_key),
                "observed_label": int(y[i]),
            }
        )

    return {
        "schema_id": "p24g_execute_behavior_predictor_error_analysis_v1",
        "generated_at_utc": _now_utc(),
        "decision_threshold": float(decision_threshold),
        "counts": {
            "n_rows": int(len(rows)),
            "false_positive_count": int(len(fp_idx)),
            "false_negative_count": int(len(fn_idx)),
        },
        "false_positive_by_family": _agg(fp_idx, ["family"]),
        "false_negative_by_family": _agg(fn_idx, ["family"]),
        "false_positive_by_anchor": _agg(fp_idx, ["anchor"]),
        "false_negative_by_anchor": _agg(fn_idx, ["anchor"]),
        "false_positive_by_family_anchor": _agg(fp_idx, ["family", "anchor"]),
        "false_negative_by_family_anchor": _agg(fn_idx, ["family", "anchor"]),
        "false_positive_rows_sorted_high_confidence": fp_rows,
        "false_negative_rows_sorted_high_confidence": fn_rows,
    }


# ------------------------------
# Main
# ------------------------------


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset-json", default=DEFAULT_DATASET)
    ap.add_argument("--shift-policy", default=DEFAULT_SHIFT_POLICY)
    ap.add_argument("--encoding-policy", default=DEFAULT_ENCODING_POLICY)
    ap.add_argument("--training-inclusion-policy", default=DEFAULT_TRAINING_POLICY)
    ap.add_argument("--probability-band-policy", default=DEFAULT_PROBABILITY_BAND_POLICY)
    ap.add_argument("--shift-profile", default="strict")

    ap.add_argument("--l2", type=float, default=0.1)
    ap.add_argument("--random-seed", type=int, default=13)

    ap.add_argument("--out-root", default=DEFAULT_OUT)
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    dataset_path = (ROOT / args.dataset_json).resolve()
    shift_policy_path = (ROOT / args.shift_policy).resolve()
    encoding_policy_path = (ROOT / args.encoding_policy).resolve()
    training_policy_path = (ROOT / args.training_inclusion_policy).resolve()
    probability_band_policy_path = (ROOT / args.probability_band_policy).resolve()

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(f"Output root exists and non-empty: {out_root}. Use --allow-overwrite.")
    reports.mkdir(parents=True, exist_ok=True)

    shift_policy = _read_json(shift_policy_path)
    encoding_policy = _read_json(encoding_policy_path)
    training_policy = _read_json(training_policy_path)
    probability_band_policy = _read_json(probability_band_policy_path)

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

    rows, dataset_summary, meta = _load_lane_training_rows(
        dataset_path,
        strict_feature_mode=True,
        training_policy=training_policy,
    )
    manifest_by_feature = meta["manifest_by_feature"]

    # Fixed feature surface for P1 pre-execute forecasting.
    numeric_core_features = list(shift_norm.get("required_portable_core_features") or [])
    if not numeric_core_features:
        raise ValueError("Shift policy missing required_portable_core_features")

    # leakage/mode checks for selected features.
    forbidden = {
        "atlas_primary_class",
        "atlas_tags",
        "strict_status",
        "lane_regime_class",
        "label_context_status",
        "p1_training_eligible_v1",
        "p1_training_exclusion_reason",
        "p2_source_score_band",
        "p2_source_score_value",
    }
    selected_feature_manifest_rows = []
    for feat in numeric_core_features:
        if feat in forbidden:
            raise ValueError(f"Leakage violation: selected numeric feature is forbidden: {feat}")
        m = manifest_by_feature.get(feat)
        if not isinstance(m, dict):
            raise ValueError(f"Selected feature not present in feature_manifest: {feat}")
        allowed_modes = [str(x) for x in (m.get("allowed_modes") or [])]
        if "pre_execute_forecast" not in allowed_modes:
            raise ValueError(f"Selected feature not allowed in pre_execute mode: {feat}")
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

    # Fail-closed on model-matrix missingness: rows with missing required numeric
    # features are excluded explicitly with audit counts (no silent imputation).
    missing_counts_by_feature = {f: 0 for f in numeric_core_features}
    excluded_missing_rows: list[dict[str, Any]] = []
    filtered_rows: list[dict[str, Any]] = []
    for r in rows:
        missing = [f for f in numeric_core_features if r.get(f) is None]
        if missing:
            for f in missing:
                missing_counts_by_feature[f] += 1
            excluded_missing_rows.append(
                {
                    "lane_key": _row_lane_key(r),
                    "missing_features": missing,
                    "family": str(r.get("family") or ""),
                    "anchor": str(r.get("anchor") or ""),
                    "homeostat_mode": str(r.get("homeostat_mode") or ""),
                }
            )
            continue
        filtered_rows.append(r)

    feature_completeness_filter = {
        "rows_before_filter": len(rows),
        "rows_after_filter": len(filtered_rows),
        "rows_excluded_missing_numeric_features": len(excluded_missing_rows),
        "missing_counts_by_feature": {k: int(v) for k, v in missing_counts_by_feature.items()},
        "excluded_row_samples": excluded_missing_rows[:50],
    }
    dataset_summary["feature_completeness_filter"] = feature_completeness_filter
    rows = filtered_rows
    if not rows:
        raise ValueError("No training rows remain after required numeric-feature completeness filter")

    targets = _build_targets(rows)

    split_manifests = {
        axis: _build_split_manifest(rows, axis=axis, thresholds=thresholds)
        for axis in ["family", "anchor", "family_anchor"]
    }
    split_leak_issues = []
    for axis, payload in split_manifests.items():
        for fold in payload.get("folds", []):
            if not bool(fold.get("train_test_isolation_ok")):
                split_leak_issues.append(f"{axis}:{fold.get('group')}")
    if split_leak_issues:
        raise ValueError("Grouped split leakage detected: " + ", ".join(split_leak_issues))

    model_ids = [
        "random_uniform",
        "family_only",
        "anchor_only",
        "family_anchor_only",
        "readiness_logistic",
        "readiness_logistic_balanced",
        "logistic_core",
        "logistic_core_balanced",
        "tree_core",
        "logistic_familyaware",
        "logistic_familyaware_balanced",
    ]

    eval_primary = _evaluate_target(
        rows,
        targets[PRIMARY_TARGET_ID],
        target_id=PRIMARY_TARGET_ID,
        model_ids=model_ids,
        numeric_core_features=numeric_core_features,
        encoding_policy=encoding_policy,
        l2=float(args.l2),
        random_seed=int(args.random_seed),
        thresholds=thresholds,
    )

    eval_secondary = _evaluate_target(
        rows,
        targets[SECONDARY_TARGET_ID],
        target_id=SECONDARY_TARGET_ID,
        model_ids=model_ids,
        numeric_core_features=numeric_core_features,
        encoding_policy=encoding_policy,
        l2=float(args.l2),
        random_seed=int(args.random_seed) + 100,
        thresholds=thresholds,
    )

    candidate_ids = [
        "logistic_core",
        "logistic_core_balanced",
        "tree_core",
        "logistic_familyaware",
        "logistic_familyaware_balanced",
    ]
    p1_rules_for_selection = (
        (probability_band_policy.get("normative_rules") or {})
        .get("p1_probability_decision_thresholds", {})
        .get("decision_rules_structured")
        or []
    )
    if not p1_rules_for_selection:
        raise ValueError("Probability band policy missing P1 decision rules")

    # Choose model on primary target using grouped decision usefulness (mean across axes).
    # Tie-break by family_anchor axis (strictest) and then lower brier.
    choose_axis = "family_anchor"
    best_model = None
    best_score = -1e18
    best_axis_score = -1e18
    best_brier = None
    for m in candidate_ids:
        summary = eval_primary["summary_by_model"][m]
        score = float(summary.get("mean_decision_usefulness") or -1e18)
        axis_metrics = eval_primary["axis_results"][choose_axis]["models"][m]["overall"]
        axis_score = float(axis_metrics.get("decision_usefulness_score") or -1e18)
        brier = summary.get("mean_brier")
        if best_model is None:
            best_model = m
            best_score = score
            best_axis_score = axis_score
            best_brier = brier
            continue
        if score > best_score + 1e-12:
            best_model = m
            best_score = score
            best_axis_score = axis_score
            best_brier = brier
            continue
        if abs(score - best_score) <= 1e-12:
            if axis_score > best_axis_score + 1e-12:
                best_model = m
                best_score = score
                best_axis_score = axis_score
                best_brier = brier
                continue
            if (
                abs(axis_score - best_axis_score) <= 1e-12
                and brier is not None
                and (best_brier is None or float(brier) < float(best_brier) - 1e-12)
            ):
                best_model = m
                best_score = score
                best_axis_score = axis_score
                best_brier = brier

    assert best_model is not None

    model_selection_rows = []
    for m in candidate_ids:
        summary = eval_primary["summary_by_model"][m]
        fam_anchor = eval_primary["axis_results"]["family_anchor"]["models"][m]["overall"]
        fam_anchor_oof = np.asarray(
            eval_primary["axis_results"]["family_anchor"]["models"][m]["oof_predictions"],
            dtype=float,
        )
        fam_anchor_band_counts = Counter(
            _assign_band_from_structured_rules(float(p), p1_rules_for_selection)
            for p in fam_anchor_oof.tolist()
        )
        sustained_band_count = int(
            fam_anchor_band_counts.get("sustained_confident", 0)
            + fam_anchor_band_counts.get("sustained_tentative", 0)
        )
        model_selection_rows.append(
            {
                "model_id": m,
                "mean_decision_usefulness": summary.get("mean_decision_usefulness"),
                "family_anchor_decision_usefulness": fam_anchor.get("decision_usefulness_score"),
                "mean_brier": summary.get("mean_brier"),
                "mean_auc_roc": summary.get("mean_auc_roc"),
                "family_anchor_band_counts": dict(sorted(fam_anchor_band_counts.items(), key=lambda kv: kv[0])),
                "family_anchor_sustained_band_count": sustained_band_count,
            }
        )

    # Guard: avoid selecting a model that never emits sustained bands under policy thresholds.
    selection_guard_applied = False
    selection_guard_reason = None
    selected_row = next((r for r in model_selection_rows if r["model_id"] == best_model), None)
    if selected_row and int(selected_row.get("family_anchor_sustained_band_count") or 0) == 0:
        viable = [r for r in model_selection_rows if int(r.get("family_anchor_sustained_band_count") or 0) > 0]
        if viable:
            viable = sorted(
                viable,
                key=lambda r: (
                    -(float(r.get("mean_decision_usefulness") or -1e18)),
                    -(float(r.get("family_anchor_decision_usefulness") or -1e18)),
                    float(r.get("mean_brier") or 1e18),
                ),
            )
            replacement = str(viable[0]["model_id"])
            selection_guard_applied = replacement != best_model
            selection_guard_reason = (
                "primary winner had zero sustained bands under policy thresholds; "
                "replaced with best viable candidate"
            )
            best_model = replacement

    # Baseline comparison checks.
    baseline_ids = [
        "readiness_logistic",
        "readiness_logistic_balanced",
        "family_only",
        "anchor_only",
        "family_anchor_only",
        "random_uniform",
    ]
    beats_baseline_any = {}
    chosen_primary_summary = eval_primary["summary_by_model"][best_model]
    for b in baseline_ids:
        bsum = eval_primary["summary_by_model"][b]
        beats = False
        beat_axes = []
        for axis in ["family", "anchor", "family_anchor"]:
            ms = chosen_primary_summary["by_axis"][axis]
            bs = bsum["by_axis"][axis]
            m_use = float(ms.get("decision_usefulness_score") or -1e18)
            b_use = float(bs.get("decision_usefulness_score") or -1e18)
            if m_use > b_use + 1e-12:
                beats = True
                beat_axes.append(axis)
        beats_baseline_any[b] = {
            "beats_on_any_axis": beats,
            "axes": beat_axes,
            "chosen_mean_decision_usefulness": chosen_primary_summary.get("mean_decision_usefulness"),
            "baseline_mean_decision_usefulness": bsum.get("mean_decision_usefulness"),
        }

    # Fit final selected model on full data for each target.
    final_model_primary = _build_model(
        best_model,
        rows,
        targets[PRIMARY_TARGET_ID],
        numeric_core_features=numeric_core_features,
        encoding_policy=encoding_policy,
        l2=float(args.l2),
        random_seed=int(args.random_seed),
    )

    final_model_secondary = _build_model(
        best_model,
        rows,
        targets[SECONDARY_TARGET_ID],
        numeric_core_features=numeric_core_features,
        encoding_policy=encoding_policy,
        l2=float(args.l2),
        random_seed=int(args.random_seed) + 100,
    )

    # Calibration on primary target, family_anchor OOF (strictest grouped split).
    oof_primary = np.asarray(
        eval_primary["axis_results"]["family_anchor"]["models"][best_model]["oof_predictions"],
        dtype=float,
    )
    y_primary = targets[PRIMARY_TARGET_ID]

    calib_overall = _reliability_bins(y_primary, oof_primary, n_bins=10)

    calib_by_family = {}
    families = sorted({str(r.get("family") or "") for r in rows})
    for fam in families:
        idx = np.asarray([i for i, r in enumerate(rows) if str(r.get("family") or "") == fam], dtype=int)
        if idx.size < int(thresholds.family):
            calib_by_family[fam] = {
                "n": int(idx.size),
                "bounded_small_sample": True,
                "reliability": None,
            }
            continue
        calib_by_family[fam] = {
            "n": int(idx.size),
            "bounded_small_sample": False,
            "reliability": _reliability_bins(y_primary[idx], oof_primary[idx], n_bins=5),
        }

    calibration_payload = {
        "schema_id": "p24g_execute_behavior_predictor_calibration_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "target": PRIMARY_TARGET_ID,
        "oof_axis": "family_anchor",
        "overall": calib_overall,
        "by_family": calib_by_family,
    }

    p1_band_validation_payload = _build_p1_band_validation(
        probability_policy=probability_band_policy,
        probs=oof_primary,
        y_true=y_primary,
        rows=rows,
    )

    p1_thresholds = (
        (probability_band_policy.get("normative_rules") or {})
        .get("p1_probability_decision_thresholds")
        or {}
    )
    p1_decision_threshold = float(p1_thresholds.get("positive_tentative", 0.55))

    error_analysis_payload = _build_error_analysis(
        rows=rows,
        y_true=y_primary,
        y_prob=oof_primary,
        decision_threshold=p1_decision_threshold,
        p1_band_rows=p1_band_validation_payload.get("oof_row_assignments", []),
    )

    support_diag_by_family = {}
    for fam in sorted({str(r.get("family") or "") for r in rows}):
        idx = [i for i, r in enumerate(rows) if str(r.get("family") or "") == fam]
        fam_rows = [rows[i] for i in idx]
        support_diag_by_family[fam] = {
            "n_rows": len(fam_rows),
            "distribution_shift_warning_count": int(sum(1 for r in fam_rows if bool(r.get("distribution_shift_warning")))),
            "advisory_only_count": int(sum(1 for r in fam_rows if bool(r.get("advisory_only")))),
            "nn_distance_p50": _quantile([float(r.get("nn_distance") or 0.0) for r in fam_rows], 0.5),
            "nn_distance_p95": _quantile([float(r.get("nn_distance") or 0.0) for r in fam_rows], 0.95),
            "out_of_range_feature_fraction_p95": _quantile(
                [float(r.get("out_of_range_feature_fraction") or 0.0) for r in fam_rows], 0.95
            ),
        }

    support_diagnostics_payload = {
        "schema_id": "p24g_execute_behavior_predictor_support_diagnostics_v1",
        "generated_at_utc": _now_utc(),
        "shift_profile": args.shift_profile,
        "min_support_thresholds": {
            "family": thresholds.family,
            "anchor": thresholds.anchor,
            "family_anchor": thresholds.family_anchor,
        },
        "overall": {
            "n_rows": len(rows),
            "distribution_shift_warning_count": int(sum(1 for r in rows if bool(r.get("distribution_shift_warning")))),
            "advisory_only_count": int(sum(1 for r in rows if bool(r.get("advisory_only")))),
            "nn_distance_p50": _quantile([float(r.get("nn_distance") or 0.0) for r in rows], 0.5),
            "nn_distance_p95": _quantile([float(r.get("nn_distance") or 0.0) for r in rows], 0.95),
            "out_of_range_feature_fraction_p95": _quantile(
                [float(r.get("out_of_range_feature_fraction") or 0.0) for r in rows], 0.95
            ),
        },
        "by_family": support_diag_by_family,
    }

    split_manifest_payload = {
        "schema_id": "p24g_execute_behavior_predictor_split_manifest_v1",
        "generated_at_utc": _now_utc(),
        "axes": split_manifests,
    }

    selected_primary_artifact = final_model_primary.to_artifact()
    selected_encoder = selected_primary_artifact.get("encoder") if isinstance(selected_primary_artifact, dict) else None
    selected_encoded_names: list[str] = []
    if isinstance(selected_primary_artifact, dict):
        if isinstance(selected_primary_artifact.get("coef_feature_names"), list):
            selected_encoded_names = [str(x) for x in selected_primary_artifact.get("coef_feature_names") if str(x) != "intercept"]
        elif isinstance(selected_primary_artifact.get("feature_names"), list):
            selected_encoded_names = [str(x) for x in selected_primary_artifact.get("feature_names")]

    selected_raw_features = list(selected_encoder.get("numeric_features") or []) if isinstance(selected_encoder, dict) else []
    if isinstance(selected_encoder, dict) and bool(selected_encoder.get("include_context")):
        selected_raw_features.extend(["family", "anchor", "homeostat_mode"])

    selected_raw_feature_rows = []
    for feat in selected_raw_features:
        if feat in {"family", "anchor", "homeostat_mode"}:
            selected_raw_feature_rows.append(
                {
                    "feature_name": feat,
                    "source_phase": "context",
                    "requires_baseline_match": False,
                    "portable": False,
                    "layer": "current_calibration_enrichments",
                    "allowed_modes": ["pre_execute_forecast", "post_execute_assessment", "evaluate"],
                }
            )
            continue

        mf = manifest_by_feature.get(feat) or {}
        selected_raw_feature_rows.append(
            {
                "feature_name": feat,
                "source_phase": mf.get("source_phase"),
                "requires_baseline_match": bool(mf.get("requires_baseline_match")),
                "portable": bool(mf.get("portable")),
                "layer": mf.get("layer"),
                "allowed_modes": [str(x) for x in (mf.get("allowed_modes") or [])],
            }
        )

    selected_forbidden_hits = sorted([f for f in selected_raw_features if f in forbidden])
    selected_mode_violations = sorted(
        [
            r["feature_name"]
            for r in selected_raw_feature_rows
            if r["feature_name"] not in {"family", "anchor", "homeostat_mode"}
            and "pre_execute_forecast" not in r.get("allowed_modes", [])
        ]
    )

    feature_matrix_audit_payload = {
        "schema_id": "p24g_execute_behavior_predictor_feature_matrix_audit_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "selected_model_raw_input_features": selected_raw_features,
        "selected_model_encoded_feature_names": selected_encoded_names,
        "selected_model_raw_feature_manifest": selected_raw_feature_rows,
        "portable_core_feature_manifest": selected_feature_manifest_rows,
        "checks": {
            "forbidden_feature_hits": selected_forbidden_hits,
            "pre_execute_mode_violations": selected_mode_violations,
            "leakage_check_pass": len(selected_forbidden_hits) == 0 and len(selected_mode_violations) == 0,
        },
    }

    interpretability_summary = {"model_type": selected_primary_artifact.get("model_type")}
    if selected_primary_artifact.get("model_type") == "sklearn_logistic_regression_l2":
        names = [str(x) for x in (selected_primary_artifact.get("coef_feature_names") or [])[1:]]
        coef_rows = selected_primary_artifact.get("coef_rows_with_intercept") or []
        if names and coef_rows:
            coef = [float(x) for x in coef_rows[0][1:]]
            pairs = sorted(
                [{"feature_name": names[i], "coef": float(coef[i]), "abs_coef": abs(float(coef[i]))} for i in range(min(len(names), len(coef)))],
                key=lambda p: (-p["abs_coef"], p["feature_name"]),
            )
            interpretability_summary["top_abs_coefficients"] = pairs[:15]
            expected_terms = {
                "prepare_first_exec_eligible_step",
                "prepare_exec_eligible_fraction",
                "prepare_late_decay_ratio",
                "prepare_oscillation_sign_changes_norm",
            }
            interpretability_summary["expected_portable_signal_present_in_top15"] = bool(
                expected_terms.intersection({p["feature_name"] for p in pairs[:15]})
            )
    elif selected_primary_artifact.get("model_type") == "sklearn_decision_tree_depth2":
        tree_summary = selected_primary_artifact.get("tree_summary") or {}
        interpretability_summary["tree_summary"] = tree_summary

    grouped_eval_payload = {
        "schema_id": "p24g_execute_behavior_predictor_grouped_eval_v1",
        "generated_at_utc": _now_utc(),
        "dataset": _rel(dataset_path),
        "targets": {
            PRIMARY_TARGET_ID: eval_primary,
            SECONDARY_TARGET_ID: eval_secondary,
        },
        "thresholds": {
            "axis_min_support": {
                "family": thresholds.family,
                "anchor": thresholds.anchor,
                "family_anchor": thresholds.family_anchor,
            }
        },
    }

    selected_secondary_artifact = final_model_secondary.to_artifact()
    model_bundle_payload = {
        "schema_id": "p24g_execute_behavior_predictor_model_bundle_v1",
        "generated_at_utc": _now_utc(),
        "selected_model_id": best_model,
        "selected_model_primary": selected_primary_artifact,
        "selected_model_secondary": selected_secondary_artifact,
    }

    # Governance checks summary.
    leakage_ok = bool((feature_matrix_audit_payload.get("checks") or {}).get("leakage_check_pass"))
    leakage_violations = sorted(
        list((feature_matrix_audit_payload.get("checks") or {}).get("forbidden_feature_hits") or [])
        + list((feature_matrix_audit_payload.get("checks") or {}).get("pre_execute_mode_violations") or [])
    )

    governance_checks = {
        "lane_level_training_only": True,
        "eligible_lane_rows": len(rows),
        "rows_excluded_missing_numeric_features": int(feature_completeness_filter["rows_excluded_missing_numeric_features"]),
        "execute_derived_predictor_fields_used": False,
        "leakage_check_pass": leakage_ok,
        "leakage_violation_features": leakage_violations,
        "selected_model_beats_baselines_any_axis": beats_baseline_any,
        "split_train_test_isolation_check_pass": len(split_leak_issues) == 0,
    }

    model_card_payload = {
        "schema_id": "p24g_execute_behavior_predictor_v1",
        "generated_at_utc": _now_utc(),
        "scope": {
            "program": "24G",
            "predictor": "P1",
            "mode": "pre_execute_forecast",
            "targets": [PRIMARY_TARGET_ID, SECONDARY_TARGET_ID],
        },
        "inputs": {
            "dataset_json": _rel(dataset_path),
            "shift_policy": _rel(shift_policy_path),
            "encoding_policy": _rel(encoding_policy_path),
            "training_inclusion_policy": _rel(training_policy_path),
            "probability_band_policy": _rel(probability_band_policy_path),
            "shift_profile": args.shift_profile,
            "l2": float(args.l2),
            "random_seed": int(args.random_seed),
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
            "training_inclusion": {
                "policy_id": training_policy.get("policy_id"),
                "schema_id": training_policy.get("schema_id"),
                "version": training_policy.get("version"),
                "content_hash_sha256": training_policy.get("content_hash_sha256"),
            },
            "probability_band": {
                "policy_id": probability_band_policy.get("policy_id"),
                "schema_id": probability_band_policy.get("schema_id"),
                "version": probability_band_policy.get("version"),
                "content_hash_sha256": probability_band_policy.get("content_hash_sha256"),
            },
        },
        "training_data_summary": dataset_summary,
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
        "feature_matrix_audit": feature_matrix_audit_payload,
        "model_candidates": model_ids,
        "selected_model_id": best_model,
        "model_selection": {
            "selection_rule": "maximize mean_decision_usefulness across grouped axes; tie-break by family_anchor decision_usefulness; then lower mean_brier",
            "policy_guard": {
                "guard_id": "require_nonzero_sustained_band_count_under_family_anchor_oof",
                "applied": selection_guard_applied,
                "reason": selection_guard_reason,
            },
            "candidate_rows": model_selection_rows,
        },
        "selected_model_interpretability_summary": interpretability_summary,
        "evaluation_summary": {
            PRIMARY_TARGET_ID: eval_primary["summary_by_model"],
            SECONDARY_TARGET_ID: eval_secondary["summary_by_model"],
        },
        "probability_band_validation_summary": {
            "p1_decision_threshold": p1_decision_threshold,
            "oof_band_counts": p1_band_validation_payload.get("oof_band_counts"),
        },
        "error_analysis_summary": error_analysis_payload.get("counts"),
        "support_diagnostics_summary": support_diagnostics_payload.get("overall"),
        "governance_checks": governance_checks,
        "artifacts": {
            "grouped_eval_json": _rel(reports / "p24g_execute_behavior_predictor_grouped_eval_v1.json"),
            "calibration_json": _rel(reports / "p24g_execute_behavior_predictor_calibration_v1.json"),
            "model_bundle_json": _rel(reports / "p24g_execute_behavior_predictor_model_bundle_v1.json"),
            "split_manifest_json": _rel(reports / "p24g_execute_behavior_predictor_split_manifest_v1.json"),
            "feature_matrix_audit_json": _rel(reports / "p24g_execute_behavior_predictor_feature_matrix_audit_v1.json"),
            "probability_band_validation_json": _rel(
                reports / "p24g_execute_behavior_predictor_probability_band_validation_v1.json"
            ),
            "error_analysis_json": _rel(reports / "p24g_execute_behavior_predictor_error_analysis_v1.json"),
            "support_diagnostics_json": _rel(reports / "p24g_execute_behavior_predictor_support_diagnostics_v1.json"),
            "training_lane_rows_jsonl": _rel(reports / "p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl"),
        },
    }

    # Write artifacts.
    _write_json(reports / "p24g_execute_behavior_predictor_grouped_eval_v1.json", grouped_eval_payload)
    _write_json(reports / "p24g_execute_behavior_predictor_calibration_v1.json", calibration_payload)
    _write_json(reports / "p24g_execute_behavior_predictor_model_bundle_v1.json", model_bundle_payload)
    _write_json(reports / "p24g_execute_behavior_predictor_split_manifest_v1.json", split_manifest_payload)
    _write_json(reports / "p24g_execute_behavior_predictor_feature_matrix_audit_v1.json", feature_matrix_audit_payload)
    _write_json(
        reports / "p24g_execute_behavior_predictor_probability_band_validation_v1.json",
        p1_band_validation_payload,
    )
    _write_json(reports / "p24g_execute_behavior_predictor_error_analysis_v1.json", error_analysis_payload)
    _write_json(reports / "p24g_execute_behavior_predictor_support_diagnostics_v1.json", support_diagnostics_payload)
    _write_jsonl(reports / "p24g_execute_behavior_predictor_training_lane_rows_v1.jsonl", rows)
    _write_json(reports / "p24g_execute_behavior_predictor_v1.json", model_card_payload)

    md_lines = []
    md_lines.append("# p24g_execute_behavior_predictor_v1")
    md_lines.append("")
    md_lines.append(f"- generated_at_utc: {_now_utc()}")
    md_lines.append(f"- dataset: `{_rel(dataset_path)}`")
    md_lines.append(f"- eligible_lane_rows: {len(rows)}")
    md_lines.append(
        f"- excluded_missing_numeric_features: {feature_completeness_filter['rows_excluded_missing_numeric_features']}"
    )
    md_lines.append(f"- selected_model_id: `{best_model}`")
    md_lines.append("")
    md_lines.append("## Baseline comparison")
    for b, info in beats_baseline_any.items():
        md_lines.append(
            f"- {b}: beats_on_any_axis={info['beats_on_any_axis']} axes={info['axes']}"
        )
    md_lines.append("")
    md_lines.append("## Calibration")
    md_lines.append(
        f"- overall_brier={calib_overall.get('brier')} ece={calib_overall.get('ece')} oof_axis=family_anchor"
    )
    md_lines.append("")
    md_lines.append("## Phase-2 Validation")
    md_lines.append(
        f"- split_isolation_check_pass={len(split_leak_issues) == 0} fold_counts="
        f"family:{split_manifests['family']['fold_count']}, "
        f"anchor:{split_manifests['anchor']['fold_count']}, "
        f"family_anchor:{split_manifests['family_anchor']['fold_count']}"
    )
    md_lines.append(
        f"- p1_threshold={p1_decision_threshold} band_counts={p1_band_validation_payload.get('oof_band_counts')}"
    )
    md_lines.append(
        f"- fp_count={error_analysis_payload['counts']['false_positive_count']} "
        f"fn_count={error_analysis_payload['counts']['false_negative_count']}"
    )
    md_lines.append(
        f"- shift_warning_count={support_diagnostics_payload['overall']['distribution_shift_warning_count']} "
        f"advisory_only_count={support_diagnostics_payload['overall']['advisory_only_count']}"
    )
    md_lines.append("")

    _write_text(reports / "p24g_execute_behavior_predictor_v1.md", "\n".join(md_lines) + "\n")

    print(f"out_root={out_root}")
    print(f"eligible_lane_rows={len(rows)}")
    print(f"selected_model_id={best_model}")
    print("artifacts_written=10")


if __name__ == "__main__":
    main()
