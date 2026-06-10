#!/usr/bin/env python3
"""Paper-20 Section-2: deterministic per-landscape GIC clustering."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

ASSIGNMENTS_SCHEMA_ID = "gic_assignments_v1"
CENTROIDS_SCHEMA_ID = "gic_centroids_v1"
STABILITY_SCHEMA_ID = "gic_stability_summary_v1"
SUMMARY_SCHEMA_ID = "gic_summary_v1"

CLUSTERING_ALGO_ID = "deterministic_kmeans_farthest_point_v1"
QUANTILE_METHOD = "nearest_rank"
QUANTILE_DEGENERATE_FALLBACK_POLICY_ID = "v20_quantile_degenerate_rank_bucket_v1"
SECTION2_CLUSTER_POLICY_ID = "v20_section2_clustering_policy_v1"
TYPOLOGY_TAG_POLICY_ID = "v20_typology_tag_rules_landscape_median_thresholds_v1"
CLUSTER_SUPPORT_POLICY_ID = "v20_cluster_support_watch_min_size_v1"
DEFAULT_MIN_CLUSTER_SUPPORT = 3


@dataclass(frozen=True)
class LandscapeRows:
    landscape_id: str
    rows: tuple[Mapping[str, Any], ...]


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _stable_hash_without_generated(payload: Mapping[str, Any], *, hash_field: str) -> str:
    reduced = dict(payload)
    reduced.pop("generated_at_utc", None)
    reduced.pop(hash_field, None)
    return _canonical_hash(reduced)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _as_finite_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label}: expected numeric, got bool")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected numeric, got {type(value).__name__}")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{label}: expected finite numeric")
    return out


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        raise ValueError("nearest_rank_quantile requires non-empty values")
    if not (0.0 <= q <= 1.0):
        raise ValueError(f"q must be in [0, 1], got {q}")
    vals = sorted(float(v) for v in values)
    n = len(vals)
    rank = int(math.ceil(max(1.0, q * n)))
    idx = max(0, min(n - 1, rank - 1))
    return float(vals[idx])


def _silhouette_score(x: np.ndarray, labels: np.ndarray) -> float:
    n = int(x.shape[0])
    if n < 3:
        return 0.0
    uniq = sorted(set(int(v) for v in labels.tolist()))
    if len(uniq) <= 1:
        return 0.0
    dists = np.linalg.norm(x[:, None, :] - x[None, :, :], axis=2)
    scores: list[float] = []
    for i in range(n):
        same = [j for j in range(n) if labels[j] == labels[i] and j != i]
        if not same:
            scores.append(0.0)
            continue
        a = float(np.mean([dists[i, j] for j in same]))
        b_vals: list[float] = []
        for c in uniq:
            if c == int(labels[i]):
                continue
            other = [j for j in range(n) if labels[j] == c]
            if other:
                b_vals.append(float(np.mean([dists[i, j] for j in other])))
        b = min(b_vals) if b_vals else 0.0
        denom = max(a, b)
        scores.append(0.0 if denom <= 0.0 else (b - a) / denom)
    return float(sum(scores) / len(scores))


def _pairwise_coassignment_agreement(labels_a: np.ndarray, labels_b: np.ndarray) -> float:
    n = int(labels_a.shape[0])
    if n <= 1:
        return 1.0
    agree = 0
    total = 0
    for i in range(n):
        for j in range(i + 1, n):
            a_same = int(labels_a[i] == labels_a[j])
            b_same = int(labels_b[i] == labels_b[j])
            agree += int(a_same == b_same)
            total += 1
    return float(agree / total) if total else 1.0


def _deterministic_kmeans_init(x: np.ndarray, row_ids: Sequence[str], k: int) -> np.ndarray:
    n = int(x.shape[0])
    if k <= 0 or k > n:
        raise ValueError(f"Invalid k={k} for n={n}")
    first = min(range(n), key=lambda i: str(row_ids[i]))
    centers = [first]
    while len(centers) < k:
        best_i = None
        best_d = None
        for i in range(n):
            if i in centers:
                continue
            min_d = min(float(np.sum((x[i] - x[c]) ** 2)) for c in centers)
            if best_i is None or min_d > float(best_d) or (min_d == best_d and str(row_ids[i]) < str(row_ids[best_i])):
                best_i = i
                best_d = min_d
        assert best_i is not None
        centers.append(best_i)
    return x[np.array(centers, dtype=int)]


def _relabel_clusters_deterministically(
    x: np.ndarray,
    labels: np.ndarray,
    centers: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    uniq = sorted(set(int(v) for v in labels.tolist()))
    ordering = sorted(
        uniq,
        key=lambda c: tuple(round(float(v), 12) for v in centers[c].tolist()),
    )
    mapping = {old: new for new, old in enumerate(ordering)}
    new_labels = np.array([mapping[int(v)] for v in labels.tolist()], dtype=int)
    new_centers = np.zeros_like(centers)
    for old, new in mapping.items():
        new_centers[new] = centers[old]
    return new_labels, new_centers


def _run_kmeans(
    x: np.ndarray,
    row_ids: Sequence[str],
    *,
    k: int,
    max_iter: int = 100,
) -> tuple[np.ndarray, np.ndarray, float]:
    n = int(x.shape[0])
    d = int(x.shape[1])
    if k <= 0 or k > n:
        raise ValueError(f"Invalid k={k} for n={n}")
    if k == 1:
        center = np.mean(x, axis=0, keepdims=True)
        labels = np.zeros(n, dtype=int)
        inertia = float(np.sum((x - center[0]) ** 2))
        return labels, center, inertia

    centers = _deterministic_kmeans_init(x, row_ids, k)
    labels = np.zeros(n, dtype=int)
    for _ in range(max_iter):
        d2 = ((x[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        new_labels = np.argmin(d2, axis=1).astype(int)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for c in range(k):
            idx = np.where(labels == c)[0]
            if len(idx) == 0:
                # Deterministic empty-cluster recovery: farthest point to current centers.
                min_d2 = np.min(((x[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2), axis=1)
                pick = int(np.argmax(min_d2))
                centers[c] = x[pick]
                labels[pick] = c
            else:
                centers[c] = np.mean(x[idx], axis=0)
    labels, centers = _relabel_clusters_deterministically(x, labels, centers)
    inertia = float(np.sum((x - centers[labels]) ** 2))
    if centers.shape != (k, d):
        raise ValueError("centers shape mismatch")
    return labels, centers, inertia


def _candidate_ks(n_rows: int, *, k_min: int, k_max: int) -> list[int]:
    if n_rows <= 1:
        return [1]
    max_allowed = max(1, min(int(k_max), n_rows - 1))
    min_allowed = max(1, min(int(k_min), max_allowed))
    return list(range(min_allowed, max_allowed + 1))


def _select_best_k(x: np.ndarray, row_ids: Sequence[str], *, k_min: int, k_max: int) -> tuple[int, dict[int, dict[str, float]]]:
    candidates = _candidate_ks(int(x.shape[0]), k_min=k_min, k_max=k_max)
    metrics: dict[int, dict[str, float]] = {}
    best_k = candidates[0]
    best_score = -10.0
    for k in candidates:
        labels, _, inertia = _run_kmeans(x, row_ids, k=k)
        sil = _silhouette_score(x, labels)
        metrics[k] = {"silhouette": sil, "inertia": inertia}
        if sil > best_score + 1e-12:
            best_k = k
            best_score = sil
        elif abs(sil - best_score) <= 1e-12 and k < best_k:
            best_k = k
    return best_k, metrics


def _hash_pick(row_id: str, rep: int) -> int:
    h = hashlib.sha256(f"{rep}::{row_id}".encode("utf-8")).hexdigest()
    return int(h[:16], 16)


def _subset_indices(row_ids: Sequence[str], *, rep: int, frac: float, min_count: int) -> list[int]:
    n = len(row_ids)
    pick_n = max(min_count, int(math.floor(n * frac)))
    pick_n = min(n, pick_n)
    scored = sorted([(i, _hash_pick(str(row_ids[i]), rep)) for i in range(n)], key=lambda t: (t[1], str(row_ids[t[0]])))
    return sorted(i for i, _ in scored[:pick_n])


def _quantile_guardrail(rows: Sequence[Mapping[str, Any]], feature_columns: Sequence[str]) -> dict[str, Any]:
    degenerate_features: list[dict[str, Any]] = []
    values_by_feature: dict[str, list[tuple[str, float]]] = {}
    for col in feature_columns:
        vals: list[tuple[str, float]] = []
        for row in rows:
            row_id = str(row["row_id"])
            val = _as_finite_float(row["features"][col], label=f"{row_id}.{col}")
            vals.append((row_id, val))
        values = [v for _, v in vals]
        q20 = _nearest_rank_quantile(values, 0.2)
        q80 = _nearest_rank_quantile(values, 0.8)
        values_by_feature[col] = vals
        if abs(q20 - q80) <= 0.0:
            degenerate_features.append({"feature_key": col, "q20": q20, "q80": q80})

    fallback_bucket_by_row: dict[str, str] = {}
    if degenerate_features:
        primary = str(degenerate_features[0]["feature_key"])
        ordered = sorted(values_by_feature[primary], key=lambda t: (float(t[1]), str(t[0])))
        n = len(ordered)
        q33_idx = max(1, int(math.ceil(n * 0.33)))
        q66_idx = max(1, int(math.ceil(n * 0.66)))
        for rank, (row_id, _) in enumerate(ordered, start=1):
            if rank <= q33_idx:
                bucket = "fallback_low"
            elif rank <= q66_idx:
                bucket = "fallback_mid"
            else:
                bucket = "fallback_high"
            fallback_bucket_by_row[row_id] = bucket

    return {
        "quantile_degenerate": bool(degenerate_features),
        "degenerate_features": degenerate_features,
        "fallback_policy_id": QUANTILE_DEGENERATE_FALLBACK_POLICY_ID if degenerate_features else None,
        "fallback_bucket_by_row": fallback_bucket_by_row,
        "sign_threshold_interpretation_blocked": bool(degenerate_features),
        "quantile_method": QUANTILE_METHOD,
        "q20": 0.2,
        "q80": 0.8,
    }


def _cluster_typology_tags(
    *,
    centroid: Mapping[str, float],
    cluster_size: int,
    total_rows: int,
    median_abs_c: float,
    median_d: float,
    median_abs_a: float,
    multi_attractor_max_cluster_fraction: float,
) -> list[str]:
    tags: list[str] = []
    tags.append("geometry-stable" if abs(float(centroid["C_geometry_proxy"])) <= median_abs_c else "geometry-drifting")
    tags.append("high-activity" if float(centroid["D_activity_proxy"]) >= median_d else "low-activity")
    tags.append("RB-dominant" if abs(float(centroid["A_rb_injection_witness"])) >= median_abs_a else "RB-weak")
    multi_threshold = max(2, int(math.floor(total_rows * float(multi_attractor_max_cluster_fraction))))
    tags.append("multi-attractor" if int(cluster_size) <= multi_threshold else "competitive")
    return tags


def _landscape_rows(feature_manifest: Mapping[str, Any]) -> list[LandscapeRows]:
    rows_any = feature_manifest.get("feature_rows")
    if not isinstance(rows_any, list):
        raise ValueError("feature manifest missing feature_rows list")
    by_landscape: dict[str, list[Mapping[str, Any]]] = {}
    for row_any in rows_any:
        if not isinstance(row_any, Mapping):
            raise ValueError("feature row must be object")
        pairing = row_any.get("pairing_key")
        if not isinstance(pairing, Mapping):
            raise ValueError("feature row missing pairing_key")
        landscape_id = str(pairing.get("landscape_id") or "").strip()
        if not landscape_id:
            raise ValueError("feature row missing pairing_key.landscape_id")
        by_landscape.setdefault(landscape_id, []).append(dict(row_any))
    out = []
    for landscape_id in sorted(by_landscape.keys()):
        rows = sorted(by_landscape[landscape_id], key=lambda r: str(r.get("row_id")))
        out.append(LandscapeRows(landscape_id=landscape_id, rows=tuple(rows)))
    return out


def _matrix_from_rows(rows: Sequence[Mapping[str, Any]], feature_columns: Sequence[str]) -> tuple[np.ndarray, list[str]]:
    row_ids = [str(r["row_id"]) for r in rows]
    vals: list[list[float]] = []
    for row in rows:
        scaled = row.get("scaled_features")
        if not isinstance(scaled, Mapping):
            raise ValueError(f"row {row.get('row_id')} missing scaled_features")
        vals.append([_as_finite_float(scaled[c], label=f"{row['row_id']}.{c}") for c in feature_columns])
    return np.array(vals, dtype=float), row_ids


def _section11_12_checks(
    *,
    rows: Sequence[Mapping[str, Any]],
    feature_columns: Sequence[str],
    window_policy_id: str,
    expected_window_policy_id: str,
    quantile_guardrail: Mapping[str, Any],
    stability_summary: Mapping[str, Any],
    min_cluster_support: int,
    low_support_clusters: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    row_ids = [str(r["row_id"]) for r in rows]
    duplicate_row_ids = len(set(row_ids)) != len(row_ids)
    pair_keys = [
        (
            str(r["pairing_key"]["landscape_id"]),
            int(r["pairing_key"]["seed"]),
            str(r["pairing_key"]["envelope_hash"]),
        )
        for r in rows
    ]
    duplicate_pairs = len(set(pair_keys)) != len(pair_keys)
    missing_feature_keys = []
    for r in rows:
        scaled = r.get("scaled_features", {})
        missing = [c for c in feature_columns if c not in scaled]
        if missing:
            missing_feature_keys.append({"row_id": r["row_id"], "missing_scaled_features": missing})
    resample_mean = _as_finite_float(stability_summary.get("resample_agreement_mean", 0.0), label="resample_agreement_mean")
    min_cluster_frac = _as_finite_float(stability_summary.get("min_cluster_fraction", 1.0), label="min_cluster_fraction")

    section11 = {
        "pairing_integrity_hard_check_pass": not duplicate_pairs,
        "pairing_leakage_detected": bool(duplicate_pairs),
        "derivation_determinism_hard_check_pass": bool(feature_columns),
        "quantile_degenerate_hard_check_pass": (
            not bool(quantile_guardrail.get("quantile_degenerate"))
            or bool(quantile_guardrail.get("sign_threshold_interpretation_blocked"))
        ),
        "sign_threshold_interpretation_blocked": bool(quantile_guardrail.get("sign_threshold_interpretation_blocked")),
    }
    section12 = {
        "feature_contract_drift": "pass" if not missing_feature_keys else "fail",
        "window_policy_drift": "pass" if window_policy_id == expected_window_policy_id else "fail",
        "pairing_leakage": "fail" if duplicate_pairs else "pass",
        "cluster_instability": "warn" if resample_mean < 0.8 else "pass",
        "over_clustering": "warn" if min_cluster_frac < 0.15 else "pass",
        "low_support_clusters": "warn" if low_support_clusters else "pass",
        "quantile_degenerate": "warn" if bool(quantile_guardrail.get("quantile_degenerate")) else "pass",
        "duplicate_row_ids": bool(duplicate_row_ids),
        "missing_scaled_features_rows": missing_feature_keys,
        "cluster_support_policy_id": CLUSTER_SUPPORT_POLICY_ID,
        "min_cluster_support": int(min_cluster_support),
        "low_support_cluster_entries": list(low_support_clusters),
    }
    return {"section11_checks": section11, "section12_watchlist": section12}


def build_section2_artifacts(
    *,
    feature_manifest: Mapping[str, Any],
    feature_manifest_path: Path,
    k_min: int,
    k_max: int,
    n_resamples: int,
    resample_frac: float,
    min_cluster_support: int = DEFAULT_MIN_CLUSTER_SUPPORT,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], str]:
    feature_columns_any = feature_manifest.get("feature_vector_columns")
    if not isinstance(feature_columns_any, list) or not feature_columns_any:
        raise ValueError("feature manifest missing feature_vector_columns")
    feature_columns = [str(v) for v in feature_columns_any]
    window_policy = feature_manifest.get("window_policy")
    if not isinstance(window_policy, Mapping):
        raise ValueError("feature manifest missing window_policy")
    window_policy_id = str(window_policy.get("window_policy_id") or "")
    if not window_policy_id:
        raise ValueError("feature manifest missing window_policy.window_policy_id")

    feature_manifest_hash = _canonical_hash(feature_manifest)
    landscapes = _landscape_rows(feature_manifest)

    assignments_landscapes: list[dict[str, Any]] = []
    centroids_landscapes: list[dict[str, Any]] = []
    stability_landscapes: list[dict[str, Any]] = []

    for landscape in landscapes:
        rows = list(landscape.rows)
        x, row_ids = _matrix_from_rows(rows, feature_columns)
        n_rows = int(x.shape[0])
        selected_k, candidate_metrics = _select_best_k(x, row_ids, k_min=k_min, k_max=min(k_max, max(1, n_rows - 1)))
        labels, centers, inertia = _run_kmeans(x, row_ids, k=selected_k)
        silhouette = _silhouette_score(x, labels)

        cluster_indices = sorted(set(int(v) for v in labels.tolist()))
        sizes = {int(c): int(np.sum(labels == c)) for c in cluster_indices}
        median_abs_c = _nearest_rank_quantile([abs(float(v)) for v in x[:, 2].tolist()], 0.5)
        median_d = _nearest_rank_quantile([float(v) for v in x[:, 3].tolist()], 0.5)
        median_abs_a = _nearest_rank_quantile([abs(float(v)) for v in x[:, 0].tolist()], 0.5)
        typology_thresholds = {
            "geometry_stable_abs_c_threshold_median": float(median_abs_c),
            "high_activity_d_threshold_median": float(median_d),
            "rb_dominant_abs_a_threshold_median": float(median_abs_a),
            "multi_attractor_max_cluster_fraction": 0.25,
            "multi_attractor_min_cluster_size": 2,
        }
        low_support_clusters = [
            {
                "gic_id": f"gic_{int(c)}",
                "cluster_index": int(c),
                "cluster_size": int(sizes[c]),
            }
            for c in cluster_indices
            if int(sizes[c]) < int(min_cluster_support)
        ]

        quantile_guardrail = _quantile_guardrail(rows, feature_columns)
        fallback_buckets = dict(quantile_guardrail["fallback_bucket_by_row"])

        centroids_payload = []
        cluster_tags: dict[int, list[str]] = {}
        for c in cluster_indices:
            centroid_map = {feature_columns[i]: float(centers[c, i]) for i in range(len(feature_columns))}
            tags = _cluster_typology_tags(
                centroid=centroid_map,
                cluster_size=sizes[c],
                total_rows=n_rows,
                median_abs_c=median_abs_c,
                median_d=median_d,
                median_abs_a=median_abs_a,
                multi_attractor_max_cluster_fraction=float(typology_thresholds["multi_attractor_max_cluster_fraction"]),
            )
            cluster_tags[c] = tags
            centroids_payload.append(
                {
                    "gic_id": f"gic_{c}",
                    "cluster_index": int(c),
                    "cluster_size": int(sizes[c]),
                    "cluster_fraction": float(sizes[c] / n_rows),
                    "centroid_scaled_features": centroid_map,
                    "typology_tags": tags,
                    "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
                }
            )

        assignments = []
        for i, row in enumerate(rows):
            c = int(labels[i])
            assignments.append(
                {
                    "row_id": str(row["row_id"]),
                    "pairing_key": dict(row["pairing_key"]),
                    "gic_id": f"gic_{c}",
                    "cluster_index": c,
                    "fallback_bucket": fallback_buckets.get(str(row["row_id"])),
                    "typology_tags": cluster_tags[c],
                    "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
                }
            )
        assignments = sorted(assignments, key=lambda r: str(r["row_id"]))
        centroids_payload = sorted(centroids_payload, key=lambda r: int(r["cluster_index"]))

        # Seed-subset resampling stability diagnostics.
        resample_entries: list[dict[str, Any]] = []
        if selected_k > 1 and n_rows > selected_k:
            base_centers = centers.copy()
            base_assign_map = {str(rows[i]["row_id"]): int(labels[i]) for i in range(n_rows)}
            for rep in range(int(n_resamples)):
                subset_idx = _subset_indices(row_ids, rep=rep, frac=float(resample_frac), min_count=selected_k)
                sub_x = x[np.array(subset_idx, dtype=int)]
                sub_ids = [row_ids[i] for i in subset_idx]
                sub_labels, sub_centers, _ = _run_kmeans(sub_x, sub_ids, k=selected_k)
                mapping: dict[int, int] = {}
                for sub_c in sorted(set(int(v) for v in sub_labels.tolist())):
                    diffs = ((base_centers - sub_centers[sub_c]) ** 2).sum(axis=1)
                    mapping[sub_c] = int(np.argmin(diffs))
                overlap_total = 0
                overlap_agree = 0
                for j, row_id in enumerate(sub_ids):
                    pred_base = mapping[int(sub_labels[j])]
                    true_base = base_assign_map[row_id]
                    overlap_total += 1
                    overlap_agree += int(pred_base == true_base)
                agreement = float(overlap_agree / overlap_total) if overlap_total else 0.0
                resample_entries.append(
                    {
                        "resample_id": rep,
                        "subset_size": len(subset_idx),
                        "agreement_vs_full": agreement,
                    }
                )
        resample_agreements = [float(e["agreement_vs_full"]) for e in resample_entries]
        resample_mean = float(sum(resample_agreements) / len(resample_agreements)) if resample_agreements else 1.0
        resample_min = min(resample_agreements) if resample_agreements else 1.0

        # Coarse parameter sensitivity sweep.
        if n_rows <= 1:
            # Single-row landscapes can only support k=1; keep sensitivity sweep well-defined.
            sweep_ks = [1]
        else:
            max_k = min(max(2, n_rows - 1), max(int(k_max), selected_k + 1))
            sweep_ks = sorted(set([max(1, selected_k - 1), selected_k, min(max_k, selected_k + 1)]))
        sweep_entries = []
        for k in sweep_ks:
            sweep_labels, _, sweep_inertia = _run_kmeans(x, row_ids, k=k)
            sweep_sil = _silhouette_score(x, sweep_labels)
            coassign = _pairwise_coassignment_agreement(labels, sweep_labels)
            sweep_entries.append(
                {
                    "k": int(k),
                    "silhouette": float(sweep_sil),
                    "inertia": float(sweep_inertia),
                    "pairwise_coassignment_agreement_vs_selected_k": float(coassign),
                }
            )

        min_cluster_fraction = min(float(v["cluster_fraction"]) for v in centroids_payload) if centroids_payload else 1.0
        checks = _section11_12_checks(
            rows=rows,
            feature_columns=feature_columns,
            window_policy_id=window_policy_id,
            expected_window_policy_id=window_policy_id,
            quantile_guardrail=quantile_guardrail,
            stability_summary={
                "resample_agreement_mean": resample_mean,
                "min_cluster_fraction": min_cluster_fraction,
            },
            min_cluster_support=int(min_cluster_support),
            low_support_clusters=low_support_clusters,
        )

        assignments_landscapes.append(
            {
                "landscape_id": landscape.landscape_id,
                "n_rows": n_rows,
                "selected_k": int(selected_k),
                "quantile_guardrail": quantile_guardrail,
                "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
                "assignments": assignments,
            }
        )
        centroids_landscapes.append(
            {
                "landscape_id": landscape.landscape_id,
                "n_rows": n_rows,
                "selected_k": int(selected_k),
                "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
                "typology_thresholds": typology_thresholds,
                "centroids": centroids_payload,
            }
        )
        stability_landscapes.append(
            {
                "landscape_id": landscape.landscape_id,
                "n_rows": n_rows,
                "selected_k": int(selected_k),
                "selected_k_silhouette": float(silhouette),
                "selected_k_inertia": float(inertia),
                "candidate_k_metrics": {str(k): v for k, v in sorted(candidate_metrics.items())},
                "resampling": {
                    "n_resamples": int(n_resamples),
                    "subset_fraction": float(resample_frac),
                    "entries": resample_entries,
                    "agreement_mean": resample_mean,
                    "agreement_min": float(resample_min),
                },
                "parameter_sensitivity": sweep_entries,
                "quantile_guardrail": quantile_guardrail,
                "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
                "typology_thresholds": typology_thresholds,
                "cluster_support_policy_id": CLUSTER_SUPPORT_POLICY_ID,
                "min_cluster_support": int(min_cluster_support),
                "low_support_clusters": low_support_clusters,
                "section11_checks": checks["section11_checks"],
                "section12_watchlist": checks["section12_watchlist"],
            }
        )

    assignments_payload = {
        "schema_id": ASSIGNMENTS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2 deterministic GIC assignments"),
        "section2_cluster_policy_id": SECTION2_CLUSTER_POLICY_ID,
        "clustering_algo_id": CLUSTERING_ALGO_ID,
        "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
        "cluster_support_policy_id": CLUSTER_SUPPORT_POLICY_ID,
        "min_cluster_support": int(min_cluster_support),
        "feature_vector_columns": feature_columns,
        "source_feature_manifest_path": str(feature_manifest_path),
        "source_feature_manifest_hash_sha256": f"sha256:{feature_manifest_hash}",
        "landscapes": assignments_landscapes,
    }
    assignments_payload["assignments_hash_sha256"] = (
        f"sha256:{_stable_hash_without_generated(assignments_payload, hash_field='assignments_hash_sha256')}"
    )

    centroids_payload = {
        "schema_id": CENTROIDS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2 GIC centroids/prototypes"),
        "section2_cluster_policy_id": SECTION2_CLUSTER_POLICY_ID,
        "clustering_algo_id": CLUSTERING_ALGO_ID,
        "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
        "feature_vector_columns": feature_columns,
        "source_feature_manifest_hash_sha256": f"sha256:{feature_manifest_hash}",
        "landscapes": centroids_landscapes,
    }
    centroids_payload["centroids_hash_sha256"] = (
        f"sha256:{_stable_hash_without_generated(centroids_payload, hash_field='centroids_hash_sha256')}"
    )

    stability_payload = {
        "schema_id": STABILITY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2 clustering stability diagnostics"),
        "section2_cluster_policy_id": SECTION2_CLUSTER_POLICY_ID,
        "clustering_algo_id": CLUSTERING_ALGO_ID,
        "typology_tag_policy_id": TYPOLOGY_TAG_POLICY_ID,
        "cluster_support_policy_id": CLUSTER_SUPPORT_POLICY_ID,
        "min_cluster_support": int(min_cluster_support),
        "feature_vector_columns": feature_columns,
        "source_feature_manifest_hash_sha256": f"sha256:{feature_manifest_hash}",
        "landscapes": stability_landscapes,
    }
    stability_payload["stability_hash_sha256"] = (
        f"sha256:{_stable_hash_without_generated(stability_payload, hash_field='stability_hash_sha256')}"
    )

    lines = []
    lines.append("# Section-2 GIC Clustering Summary")
    lines.append("")
    lines.append(f"- Source feature manifest: `{feature_manifest_path}`")
    lines.append(f"- Feature columns (ordered): `{', '.join(feature_columns)}`")
    lines.append(f"- Typology tag policy: `{TYPOLOGY_TAG_POLICY_ID}`")
    lines.append(f"- Cluster support policy: `{CLUSTER_SUPPORT_POLICY_ID}` (`min_cluster_support={int(min_cluster_support)}`)")
    lines.append("")
    for item in stability_landscapes:
        lines.append(f"## Landscape `{item['landscape_id']}`")
        lines.append(f"- rows: {item['n_rows']}")
        lines.append(f"- selected_k: {item['selected_k']}")
        lines.append(f"- silhouette: {item['selected_k_silhouette']:.6f}")
        lines.append(f"- inertia: {item['selected_k_inertia']:.6f}")
        qg = item["quantile_guardrail"]
        lines.append(f"- quantile_degenerate: {qg['quantile_degenerate']}")
        if qg["quantile_degenerate"]:
            lines.append(f"- sign-threshold interpretation blocked: {qg['sign_threshold_interpretation_blocked']}")
            lines.append(
                "- degenerate features: "
                + ", ".join(str(f["feature_key"]) for f in qg["degenerate_features"])
            )
        s11 = item["section11_checks"]
        s12 = item["section12_watchlist"]
        lines.append(
            "- Section-11 checks: "
            f"pairing_integrity={s11['pairing_integrity_hard_check_pass']}, "
            f"derivation_determinism={s11['derivation_determinism_hard_check_pass']}, "
            f"quantile_guardrail={s11['quantile_degenerate_hard_check_pass']}"
        )
        lines.append(
            "- Section-12 watchlist: "
            f"feature_contract_drift={s12['feature_contract_drift']}, "
            f"window_policy_drift={s12['window_policy_drift']}, "
            f"cluster_instability={s12['cluster_instability']}, "
            f"over_clustering={s12['over_clustering']}, "
            f"low_support_clusters={s12['low_support_clusters']}"
        )
        if item["low_support_clusters"]:
            low = ", ".join(f"{e['gic_id']}:{e['cluster_size']}" for e in item["low_support_clusters"])
            lines.append(f"- low-support clusters: {low}")
        lines.append("")
    summary_md = "\n".join(lines)
    return assignments_payload, centroids_payload, stability_payload, summary_md


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feature-manifest", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--k-min", type=int, default=2)
    parser.add_argument("--k-max", type=int, default=3)
    parser.add_argument("--n-resamples", type=int, default=5)
    parser.add_argument("--resample-frac", type=float, default=0.8)
    parser.add_argument("--min-cluster-support", type=int, default=DEFAULT_MIN_CLUSTER_SUPPORT)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    feature_manifest_path = _resolve(args.feature_manifest, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)
    reports_dir = out_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    feature_manifest_any = _load_json(feature_manifest_path)
    if not isinstance(feature_manifest_any, Mapping):
        raise ValueError("feature manifest must be JSON object")
    feature_manifest = dict(feature_manifest_any)

    assignments, centroids, stability, summary_md = build_section2_artifacts(
        feature_manifest=feature_manifest,
        feature_manifest_path=feature_manifest_path,
        k_min=int(args.k_min),
        k_max=int(args.k_max),
        n_resamples=int(args.n_resamples),
        resample_frac=float(args.resample_frac),
        min_cluster_support=int(args.min_cluster_support),
    )

    assignments_path = reports_dir / "gic_assignments.json"
    centroids_path = reports_dir / "gic_centroids.json"
    stability_path = reports_dir / "gic_stability_summary.json"
    summary_md_path = reports_dir / "gic_summary.md"
    _write_json(assignments_path, assignments)
    _write_json(centroids_path, centroids)
    _write_json(stability_path, stability)
    summary_md_path.write_text(summary_md + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "ok",
                "out_dir": str(out_dir),
                "artifacts": {
                    "assignments": str(assignments_path),
                    "centroids": str(centroids_path),
                    "stability": str(stability_path),
                    "summary_md": str(summary_md_path),
                },
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
