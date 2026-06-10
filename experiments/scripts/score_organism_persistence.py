#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


EPS = 1e-12


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Compute Paper-13B composite organism persistence score from identity + field artifacts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--artifact-dir", type=Path, help="Run artifact directory")
    g.add_argument("--field-scores-json", type=Path, help="Path to field_scores.json")

    ap.add_argument("--persistence-json", type=Path, default=None, help="Path to persistence_score.json")
    ap.add_argument("--field-series-npz", type=Path, default=None, help="Path to field_series.npz")
    ap.add_argument("--classifier-json", type=Path, default=None, help="Path to classifier.json")

    ap.add_argument("--tail-fraction", type=float, default=None, help="Tail fraction override (default from field scores)")
    ap.add_argument("--rg-min", type=float, default=8.0, help="Hard gate threshold for tail median Rg")
    ap.add_argument("--aq-min", type=float, default=0.03, help="Hard gate threshold for tail median Aq")
    ap.add_argument("--score-org-min", type=float, default=0.0, help="Optional threshold for composite pass")

    ap.add_argument("--k-rg", type=float, default=1.0, help="S_morph penalty on CV(Rg_tail)")
    ap.add_argument("--k-aq", type=float, default=2.0, help="S_morph penalty on CV(Aq_tail)")
    ap.add_argument("--k-h", type=float, default=4.0, help="S_morph penalty on Hn shortfall")
    ap.add_argument("--h-target", type=float, default=0.8, help="Target Hn for morphology entropy floor")
    ap.add_argument("--edge-center", type=float, default=1.0, help="Sigmoid center for edge score")
    ap.add_argument("--edge-scale", type=float, default=0.25, help="Sigmoid width for edge score")

    ap.add_argument("--out-json", type=Path, default=None, help="Output path for organism_scores.json")
    ap.add_argument("--emit-report", action="store_true", help="Write organism_report.md")
    ap.add_argument("--json", action="store_true", help="Print final payload JSON")
    return ap.parse_args()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected JSON object at {path}")
    return payload


def _resolve_paths(args: argparse.Namespace) -> tuple[Path, Path, Path, Path, Path, Path]:
    if args.artifact_dir is not None:
        artifact_dir = args.artifact_dir.expanduser().resolve()
        field_scores = (args.field_scores_json or (artifact_dir / "field_scores.json")).expanduser().resolve()
        persistence = (args.persistence_json or (artifact_dir / "persistence_score.json")).expanduser().resolve()
        field_series = (args.field_series_npz or (artifact_dir / "field_series.npz")).expanduser().resolve()
        classifier = (args.classifier_json or (artifact_dir / "classifier.json")).expanduser().resolve()
    else:
        field_scores = args.field_scores_json.expanduser().resolve()
        artifact_dir = field_scores.parent
        persistence = (args.persistence_json or (artifact_dir / "persistence_score.json")).expanduser().resolve()
        field_series = (args.field_series_npz or (artifact_dir / "field_series.npz")).expanduser().resolve()
        classifier = (args.classifier_json or (artifact_dir / "classifier.json")).expanduser().resolve()

    out_json = (
        args.out_json.expanduser().resolve()
        if args.out_json is not None
        else (artifact_dir / "organism_scores.json")
    )
    return artifact_dir, field_scores, persistence, field_series, classifier, out_json


def _tail_indices(n: int, tail_fraction: float, min_samples: int = 3) -> np.ndarray:
    if n <= 0:
        return np.asarray([], dtype=np.int64)
    frac = min(0.9, max(0.05, float(tail_fraction)))
    want = max(1, int(math.ceil(frac * n)))
    keep = min(n, max(int(min_samples), want))
    start = max(0, n - keep)
    return np.arange(start, n, dtype=np.int64)


def _nanmedian(x: np.ndarray) -> float:
    valid = np.isfinite(x)
    if not np.any(valid):
        return float("nan")
    return float(np.nanmedian(x))


def _nan_cv(x: np.ndarray) -> float:
    valid = np.isfinite(x)
    if np.sum(valid) < 2:
        return float("nan")
    vals = x[valid].astype(np.float64)
    mean = float(np.mean(vals))
    std = float(np.std(vals))
    return float(std / (abs(mean) + EPS))


def _sigmoid(z: float) -> float:
    if not np.isfinite(z):
        return 0.0
    if z >= 0.0:
        ez = math.exp(-z)
        return float(1.0 / (1.0 + ez))
    ez = math.exp(z)
    return float(ez / (1.0 + ez))


def _clamp01(x: float) -> float:
    if not np.isfinite(x):
        return 0.0
    return float(max(0.0, min(1.0, x)))


def main() -> int:
    args = _parse_args()
    artifact_dir, field_scores_path, persistence_path, field_series_path, classifier_path, out_json = _resolve_paths(args)

    if not field_scores_path.exists():
        raise FileNotFoundError(f"field_scores missing: {field_scores_path}")
    if not persistence_path.exists():
        raise FileNotFoundError(f"persistence_score missing: {persistence_path}")
    if not field_series_path.exists():
        raise FileNotFoundError(f"field_series missing: {field_series_path}")

    field_scores = _load_json(field_scores_path)
    persistence = _load_json(persistence_path)

    tail_fraction = (
        float(args.tail_fraction)
        if args.tail_fraction is not None
        else float(field_scores.get("tail_fraction", 0.25))
    )

    metrics = persistence.get("metrics", {})
    if not isinstance(metrics, dict):
        raise RuntimeError(f"Invalid persistence payload: missing metrics object in {persistence_path}")
    score_id = float(metrics.get("score", float("nan")))

    with np.load(field_series_path) as series:
        step = np.asarray(series["step"], dtype=np.float64)
        rg = np.asarray(series["Rg"], dtype=np.float64)
        aq = np.asarray(series["Aq"], dtype=np.float64)
        hn = np.asarray(series["Hn"], dtype=np.float64)
        ring = np.asarray(series["ring"], dtype=np.float64)
        cortexj = np.asarray(series["cortexJ"], dtype=np.float64)

    tail_idx = _tail_indices(step.size, tail_fraction, min_samples=3)
    fp_tail_samples = int(tail_idx.size)
    rg_tail = rg[tail_idx]
    aq_tail = aq[tail_idx]
    hn_tail = hn[tail_idx]
    ring_tail = ring[tail_idx]
    cortexj_tail = cortexj[tail_idx]

    metrics_tail = field_scores.get("metrics_tail", {})
    if not isinstance(metrics_tail, dict):
        metrics_tail = {}
    rg_tail_median = float(metrics_tail.get("Rg_median", _nanmedian(rg_tail)))
    aq_tail_median = float(metrics_tail.get("Aq_median", _nanmedian(aq_tail)))
    hn_tail_median = float(metrics_tail.get("Hn_median", _nanmedian(hn_tail)))
    ring_tail_median = float(metrics_tail.get("ring_median", _nanmedian(ring_tail)))
    cortexj_tail_median = float(metrics_tail.get("cortexJ_median", _nanmedian(cortexj_tail)))

    rg_tail_cv = _nan_cv(rg_tail)
    aq_tail_cv = _nan_cv(aq_tail)

    s_morph = math.exp(-float(args.k_rg) * min(3.0, max(0.0, rg_tail_cv if np.isfinite(rg_tail_cv) else 3.0)))
    s_morph *= math.exp(-float(args.k_aq) * min(3.0, max(0.0, aq_tail_cv if np.isfinite(aq_tail_cv) else 3.0)))
    h_shortfall = max(0.0, float(args.h_target) - hn_tail_median) if np.isfinite(hn_tail_median) else float(args.h_target)
    s_morph *= math.exp(-float(args.k_h) * h_shortfall)
    s_morph = _clamp01(s_morph)

    edge_metric = ring_tail_median if np.isfinite(ring_tail_median) else cortexj_tail_median
    edge_source = "ring_tail_median" if np.isfinite(ring_tail_median) else "cortexJ_tail_median"
    edge_scale = max(1e-6, float(args.edge_scale))
    s_edge = _sigmoid((edge_metric - float(args.edge_center)) / edge_scale)
    edge_map_ring_0p5 = _sigmoid((0.5 - float(args.edge_center)) / edge_scale)
    edge_map_ring_1p0 = _sigmoid((1.0 - float(args.edge_center)) / edge_scale)
    edge_map_ring_1p5 = _sigmoid((1.5 - float(args.edge_center)) / edge_scale)
    s_field = _clamp01(math.sqrt(max(0.0, s_morph * s_edge)))

    margin_rg = rg_tail_median - float(args.rg_min) if np.isfinite(rg_tail_median) else float("nan")
    margin_aq = aq_tail_median - float(args.aq_min) if np.isfinite(aq_tail_median) else float("nan")
    hard_gate_pass = bool(np.isfinite(margin_rg) and np.isfinite(margin_aq) and margin_rg >= 0.0 and margin_aq >= 0.0)

    score_org_raw = score_id * s_field if np.isfinite(score_id) else float("nan")
    score_org = score_org_raw if hard_gate_pass else 0.0
    margin_score_org = score_org - float(args.score_org_min) if np.isfinite(score_org) else float("nan")
    composite_pass = bool(hard_gate_pass and np.isfinite(score_org) and score_org >= float(args.score_org_min))

    classifier: dict[str, Any] = {}
    if classifier_path.exists():
        loaded = _load_json(classifier_path)
        if isinstance(loaded, dict):
            classifier = loaded
    if not classifier:
        if isinstance(field_scores.get("classifier_detailed"), dict):
            classifier = field_scores["classifier_detailed"]
        elif isinstance(field_scores.get("classifier"), dict):
            classifier = field_scores["classifier"]

    classifier_mode = classifier.get("mode") if isinstance(classifier, dict) else None
    classifier_conf = classifier.get("confidence") if isinstance(classifier, dict) else None

    payload: dict[str, Any] = {
        "schema_name": "OrganismPersistenceScore",
        "schema_version": "13B.1.0",
        "score_id": score_id,
        "score_field": s_field,
        "score_org": score_org,
        "hard_gate_pass": hard_gate_pass,
        "decision_org": "Pass" if composite_pass else "Fail",
        "thresholds": {
            "Rg_min": float(args.rg_min),
            "Aq_min": float(args.aq_min),
            "score_org_min": float(args.score_org_min),
            "tail_fraction": tail_fraction,
            "fp_tail_samples": fp_tail_samples,
            "k_rg": float(args.k_rg),
            "k_aq": float(args.k_aq),
            "k_h": float(args.k_h),
            "h_target": float(args.h_target),
            "edge_center": float(args.edge_center),
            "edge_scale": edge_scale,
        },
        "margins": {
            "margin_Rg_gate": margin_rg,
            "margin_Aq_gate": margin_aq,
            "margin_score_org": margin_score_org,
        },
        "components": {
            "S_morph": s_morph,
            "S_edge": s_edge,
            "S_field": s_field,
            "edge_source": edge_source,
            "edge_metric_value": edge_metric,
            "edge_map_ring_0p5": edge_map_ring_0p5,
            "edge_map_ring_1p0": edge_map_ring_1p0,
            "edge_map_ring_1p5": edge_map_ring_1p5,
            "Rg_tail_median": rg_tail_median,
            "Aq_tail_median": aq_tail_median,
            "Hn_tail_median": hn_tail_median,
            "ring_tail_median": ring_tail_median,
            "cortexJ_tail_median": cortexj_tail_median,
            "Rg_tail_cv": rg_tail_cv,
            "Aq_tail_cv": aq_tail_cv,
            "Hn_shortfall": h_shortfall,
            "fp_tail_samples": fp_tail_samples,
        },
        "identity_block": {
            "input_mode": persistence.get("input_mode"),
            "n_snapshots": persistence.get("n_snapshots"),
            "steps_first": persistence.get("steps_first"),
            "steps_last": persistence.get("steps_last"),
            "metrics": metrics,
        },
        "field_block": {
            "source_field": field_scores.get("source_field"),
            "primary_field_key": field_scores.get("primary_field_key"),
            "n_frames": field_scores.get("n_frames"),
            "metrics_full": field_scores.get("metrics_full"),
            "metrics_tail": field_scores.get("metrics_tail"),
        },
        "classifier_block": {
            "mode": classifier_mode,
            "confidence": classifier_conf,
            "details": classifier,
        },
        "paths": {
            "artifact_dir": str(artifact_dir),
            "persistence_json": str(persistence_path),
            "field_scores_json": str(field_scores_path),
            "field_series_npz": str(field_series_path),
            "classifier_json": str(classifier_path) if classifier_path.exists() else None,
            "organism_scores_json": str(out_json),
            "organism_report_md": str(out_json.with_name("organism_report.md")),
        },
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    if args.emit_report:
        report_path = out_json.with_name("organism_report.md")
        lines = [
            "# Organism Persistence Report",
            "",
            "## 1) Identity Persistence",
            "",
            f"- score_id: `{score_id:.6g}`",
            f"- input_mode: `{persistence.get('input_mode')}`",
            f"- steps: `{persistence.get('steps_first')}` -> `{persistence.get('steps_last')}`",
            f"- stable_frac: `{float(metrics.get('stable_frac', float('nan'))):.6g}`",
            f"- alive_frac: `{float(metrics.get('alive_frac', float('nan'))):.6g}`",
            f"- turnover_norm: `{float(metrics.get('turnover_norm', float('nan'))):.6g}`",
            f"- I_mass_cv: `{float(metrics.get('I_mass_cv', float('nan'))):.6g}`",
            "",
            "## 2) Field Persistence",
            "",
            f"- source_field: `{field_scores.get('source_field')}`",
            f"- Rg_tail_median: `{rg_tail_median:.6g}` (gate min `{float(args.rg_min):.6g}`; margin `{margin_rg:.6g}`)",
            f"- Aq_tail_median: `{aq_tail_median:.6g}` (gate min `{float(args.aq_min):.6g}`; margin `{margin_aq:.6g}`)",
            f"- fp_tail_samples: `{fp_tail_samples}`",
            f"- Hn_tail_median: `{hn_tail_median:.6g}`",
            f"- ring_tail_median: `{ring_tail_median:.6g}`",
            f"- cortexJ_tail_median: `{cortexj_tail_median:.6g}`",
            f"- Rg_tail_cv: `{rg_tail_cv:.6g}`",
            f"- Aq_tail_cv: `{aq_tail_cv:.6g}`",
            f"- S_morph: `{s_morph:.6g}`",
            f"- S_edge ({edge_source}): `{s_edge:.6g}`",
            (
                f"- S_edge calibration (ring->score, center={float(args.edge_center):.6g}, "
                f"scale={edge_scale:.6g}): "
                f"`0.5->{edge_map_ring_0p5:.6g}, 1.0->{edge_map_ring_1p0:.6g}, 1.5->{edge_map_ring_1p5:.6g}`"
            ),
            f"- score_field: `{s_field:.6g}`",
            "",
            "## 3) Failure Mode Classifier",
            "",
            f"- mode: `{classifier_mode}`",
            f"- confidence: `{classifier_conf}`",
            "",
            "## 4) Composite Decision",
            "",
            "- Identity and field persistence are separate axes; composite is applied only after hard field gates pass.",
            f"- hard_gate_pass: `{hard_gate_pass}`",
            f"- score_org: `{score_org:.6g}`",
            f"- score_org_min: `{float(args.score_org_min):.6g}`",
            f"- margin_score_org: `{margin_score_org:.6g}`",
            f"- decision_org: `{payload['decision_org']}`",
            "",
            "## 5) Artifacts",
            "",
            f"- organism_scores.json: `{out_json}`",
            f"- persistence_score.json: `{persistence_path}`",
            f"- field_scores.json: `{field_scores_path}`",
            f"- field_series.npz: `{field_series_path}`",
        ]
        report_path.write_text("\n".join(lines), encoding="utf-8")

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(
            f"[organism_persistence] decision={payload['decision_org']} "
            f"score_org={score_org:.6f} score_id={score_id:.6f} score_field={s_field:.6f}"
        )
        print(f"[organism_persistence] out={out_json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
