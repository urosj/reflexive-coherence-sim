#!/usr/bin/env python3
"""Run Paper-22 Phase-C offline bridge validation on authoritative carry-forward artifacts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

import p22_normal_form_witness as witness

try:
    from landscape_compiler_core import connected_components
except Exception:  # pragma: no cover - fallback if import shape changes
    def connected_components(mask: np.ndarray, *, connectivity: int = 8) -> tuple[np.ndarray, list[int]]:
        ny, nx = mask.shape
        labels = np.zeros((ny, nx), dtype=np.int32)
        sizes: list[int] = []
        if connectivity == 4:
            nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        else:
            nbrs = [
                (-1, -1), (-1, 0), (-1, 1),
                (0, -1), (0, 1),
                (1, -1), (1, 0), (1, 1),
            ]
        label = 0
        for y in range(ny):
            for x in range(nx):
                if not mask[y, x] or labels[y, x] != 0:
                    continue
                label += 1
                stack = [(y, x)]
                labels[y, x] = label
                size = 0
                while stack:
                    cy, cx = stack.pop()
                    size += 1
                    for dy, dx in nbrs:
                        nyy, nxx = cy + dy, cx + dx
                        if nyy < 0 or nyy >= ny or nxx < 0 or nxx >= nx:
                            continue
                        if not mask[nyy, nxx] or labels[nyy, nxx] != 0:
                            continue
                        labels[nyy, nxx] = label
                        stack.append((nyy, nxx))
                sizes.append(size)
        return labels, sizes


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_SCHEMA_ID = "p22_phasec_offline_bridge_summary_v1"
POLICY_ID = "p22_phasec_offline_bridge_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1"
DEFAULT_ANCHOR_ROOT = "outputs/p21e/S100-recon-e001-e003-2026-03-13-r1/e014-phaseb-anchor-packets"
DEFAULT_PHASE0_ROOT = "outputs/p22/S010-e001-i1-phase0-synthetic-normal-form-2026-03-13-r2"
DEFAULT_I17_ROOT = "outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2"
DEFAULT_I18_ROOT = "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1"

ANCHOR_COMBOS: dict[str, str] = {
    "fs0p00-tb0p50-ss0p08-sl0p35": "stable",
    "fs0p10-tb0p50-ss0p08-sl0p50": "stable",
    "fs0p00-tb0p50-ss0p05-sl0p50": "unstable",
    "fs0p10-tb0p50-ss0p05-sl0p35": "unstable",
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON payload: {path}")
    return payload


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _parse_float_list(text: str) -> list[float]:
    values = []
    for tok in text.split(","):
        t = tok.strip()
        if not t:
            continue
        values.append(float(t))
    if not values:
        raise ValueError(f"No values parsed from: {text!r}")
    return values


def _find_anchor_packets(anchor_root: Path) -> list[dict[str, Any]]:
    packets: list[dict[str, Any]] = []
    for combo_id, regime in ANCHOR_COMBOS.items():
        for cell_id in ("cell1", "cell4"):
            cell_root = anchor_root / combo_id / cell_id
            summary_path = cell_root / "reports" / "p21e_i11_split_topology_packet_summary_v1.json"
            rows_path = cell_root / "reports" / "p21e_i11_split_topology_witness_rows_v1.json"
            fields = list((cell_root / "outputs" / "readback-telemetry").glob("*.fields.npz"))
            if not summary_path.exists():
                raise FileNotFoundError(f"Missing packet summary: {summary_path}")
            if not rows_path.exists():
                raise FileNotFoundError(f"Missing topology rows: {rows_path}")
            if not fields:
                raise FileNotFoundError(f"Missing fields bundle under: {cell_root / 'outputs' / 'readback-telemetry'}")
            packets.append(
                {
                    "combo_id": combo_id,
                    "cell_id": cell_id,
                    "regime": regime,
                    "cell_root": cell_root,
                    "summary_path": summary_path,
                    "rows_path": rows_path,
                    "fields_path": sorted(fields)[0],
                }
            )
    return packets


def _state_from_row(row: dict[str, Any]) -> str:
    if bool(row.get("split_block_routeb_missing")):
        return "routeb_missing"
    if bool(row.get("split_block_window_stability_missing")):
        return "window_stability_missing"
    if bool(row.get("split_block_front_instability_only")):
        return "front_instability_only"
    return "unblocked"


def _build_threshold_metrics(
    c_field: np.ndarray,
    *,
    step_indices: np.ndarray,
    quantiles: list[float],
) -> dict[str, Any]:
    by_q: dict[str, dict[str, float]] = {}
    comp_means: list[float] = []
    largest_frac_means: list[float] = []
    for q in quantiles:
        comp_counts: list[float] = []
        largest_fracs: list[float] = []
        for idx in step_indices:
            frame = np.asarray(c_field[int(idx)], dtype=np.float64)
            thr = float(np.quantile(frame, q))
            mask = frame >= thr
            _, sizes = connected_components(mask, connectivity=8)
            comp = float(len(sizes))
            largest = float(max(sizes)) if sizes else 0.0
            frac = largest / float(mask.size) if mask.size else 0.0
            comp_counts.append(comp)
            largest_fracs.append(frac)
        comp_mean = float(np.mean(np.asarray(comp_counts, dtype=np.float64)))
        frac_mean = float(np.mean(np.asarray(largest_fracs, dtype=np.float64)))
        by_q[f"{q:.2f}"] = {
            "component_count_mean": comp_mean,
            "largest_component_fraction_mean": frac_mean,
        }
        comp_means.append(comp_mean)
        largest_frac_means.append(frac_mean)
    return {
        "quantile_metrics": by_q,
        "component_count_span": float(max(comp_means) - min(comp_means)),
        "largest_component_fraction_span": float(max(largest_frac_means) - min(largest_frac_means)),
    }


def _evaluate_normal_form_sensitivity(
    *,
    c_field: np.ndarray,
    sample_every_n_steps: int,
    smoothing_sigmas: list[float],
    candidate_cfg: witness.CandidateDetectionConfig,
    fit_cfg: witness.QuarticFitConfig,
) -> dict[str, Any]:
    n_steps = int(c_field.shape[0])
    sample_idx = np.arange(0, n_steps, int(sample_every_n_steps), dtype=np.int64)
    if sample_idx[-1] != (n_steps - 1):
        sample_idx = np.concatenate([sample_idx, np.asarray([n_steps - 1], dtype=np.int64)])

    per_sigma: dict[str, dict[str, Any]] = {}
    persistence_scores: list[float] = []
    fit_ok_fractions: list[float] = []
    cand_fractions: list[float] = []
    mu_positive_fractions: list[float] = []
    raw_rows_by_sigma: dict[str, list[dict[str, Any]]] = {}

    for sigma in smoothing_sigmas:
        step_rows: list[dict[str, Any]] = []
        for idx in sample_idx:
            frame = np.asarray(c_field[int(idx)], dtype=np.float64)
            smoothed = witness.gaussian_smooth_2d(frame, sigma=float(sigma))
            row = witness.analyze_surface_step(
                surface=smoothed,
                step=int(idx + 1),
                candidate_cfg=candidate_cfg,
                fit_cfg=fit_cfg,
                dx=1.0,
            )
            step_rows.append(row)
        persistence = witness.evaluate_temporal_persistence(
            step_rows,
            cfg=witness.PersistenceConfig(),
        )
        n = float(len(step_rows))
        cand_present = float(sum(1 for r in step_rows if isinstance(r.get("best_candidate"), dict)) / n)
        fit_ok = float(sum(1 for r in step_rows if str(r.get("fit_status") or "").startswith("fit_ok")) / n)
        mu_pos_denom = 0
        mu_pos_num = 0
        for row in step_rows:
            fit_payload = row.get("fit_payload")
            if isinstance(fit_payload, dict):
                mu_pos_denom += 1
                if float(fit_payload.get("mu_hat") or 0.0) > 0.0:
                    mu_pos_num += 1
        mu_positive = float(mu_pos_num / mu_pos_denom) if mu_pos_denom > 0 else 0.0

        per_sigma[f"{sigma:.2f}"] = {
            "sampled_step_count": int(len(step_rows)),
            "candidate_present_fraction": cand_present,
            "fit_ok_fraction": fit_ok,
            "mu_positive_fraction": mu_positive,
            "persistence_score": float(persistence.get("persistence_score") or 0.0),
            "candidate_count_mean": float(np.mean(np.asarray([int(r.get("candidate_count") or 0) for r in step_rows]))),
        }
        persistence_scores.append(per_sigma[f"{sigma:.2f}"]["persistence_score"])
        fit_ok_fractions.append(fit_ok)
        cand_fractions.append(cand_present)
        mu_positive_fractions.append(mu_positive)
        raw_rows_by_sigma[f"{sigma:.2f}"] = step_rows

    return {
        "sample_every_n_steps": int(sample_every_n_steps),
        "n_steps_total": int(n_steps),
        "sigma_metrics": per_sigma,
        "sensitivity_spans": {
            "candidate_present_fraction_span": float(max(cand_fractions) - min(cand_fractions)),
            "fit_ok_fraction_span": float(max(fit_ok_fractions) - min(fit_ok_fractions)),
            "mu_positive_fraction_span": float(max(mu_positive_fractions) - min(mu_positive_fractions)),
            "persistence_score_span": float(max(persistence_scores) - min(persistence_scores)),
        },
        "raw_rows_by_sigma": raw_rows_by_sigma,
    }


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Phase-C Offline Bridge Validation",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
    ]
    for k, v in checks.items():
        lines.append(f"- `{k}`: `{v}`")
    lines.extend(
        [
            "",
            "## Tranche Counts",
            f"- stable_candidate_rows: `{payload['tranches']['stable_candidate_rows']}`",
            f"- interface_replacement_rows: `{payload['tranches']['interface_replacement_rows']}`",
            f"- blocked_partial_rows: `{payload['tranches']['blocked_partial_rows']}`",
            f"- negative_control_rows: `{payload['tranches']['negative_control_rows']}`",
            "",
            "## Witness Quality",
            f"- precision: `{payload['witness_quality']['precision']}`",
            f"- recall: `{payload['witness_quality']['recall']}`",
            f"- false_positive_rate: `{payload['witness_quality']['false_positive_rate']}`",
            f"- persistence_quality_mean: `{payload['witness_quality']['persistence_quality_mean']}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--anchor-root", default=DEFAULT_ANCHOR_ROOT)
    parser.add_argument("--phase0-root", default=DEFAULT_PHASE0_ROOT)
    parser.add_argument("--i17-root", default=DEFAULT_I17_ROOT)
    parser.add_argument("--i18-root", default=DEFAULT_I18_ROOT)
    parser.add_argument("--smoothing-sigmas", default="0.80,1.10,1.60")
    parser.add_argument("--sample-every-n-steps", type=int, default=20)
    parser.add_argument("--threshold-quantiles", default="0.90,0.95,0.98")
    parser.add_argument("--witness-positive-fitok-threshold", type=float, default=0.20)
    parser.add_argument("--witness-positive-persistence-threshold", type=float, default=0.20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if int(args.sample_every_n_steps) <= 0:
        raise ValueError("--sample-every-n-steps must be > 0")
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    smoothing_sigmas = _parse_float_list(str(args.smoothing_sigmas))
    threshold_quantiles = _parse_float_list(str(args.threshold_quantiles))
    if len(smoothing_sigmas) < 3:
        raise ValueError("Phase-C requires at least three smoothing scales.")
    if len(threshold_quantiles) < 3:
        raise ValueError("Phase-C requires at least three threshold quantiles.")

    anchor_root = (ROOT / args.anchor_root).resolve()
    phase0_root = (ROOT / args.phase0_root).resolve()
    i17_root = (ROOT / args.i17_root).resolve()
    i18_root = (ROOT / args.i18_root).resolve()

    packets = _find_anchor_packets(anchor_root)
    candidate_cfg = witness.CandidateDetectionConfig()
    fit_cfg = witness.QuarticFitConfig()

    smoothing_rows: list[dict[str, Any]] = []
    connectivity_rows: list[dict[str, Any]] = []
    quality_rows: list[dict[str, Any]] = []
    per_packet_phasec: list[dict[str, Any]] = []

    for packet in packets:
        summary_payload = _read_json(Path(packet["summary_path"]))
        rows_payload = _read_json(Path(packet["rows_path"]))
        topo_rows = rows_payload.get("rows")
        if not isinstance(topo_rows, list) or not topo_rows:
            raise ValueError(f"Invalid topology rows payload: {packet['rows_path']}")

        with np.load(Path(packet["fields_path"])) as bundle:
            c_key = "post_core_pre_closure__C_field"
            if c_key not in bundle.files:
                raise ValueError(f"Missing C_field in fields bundle: {packet['fields_path']}")
            c_field = np.asarray(bundle[c_key], dtype=np.float64)

        normal = _evaluate_normal_form_sensitivity(
            c_field=c_field,
            sample_every_n_steps=int(args.sample_every_n_steps),
            smoothing_sigmas=smoothing_sigmas,
            candidate_cfg=candidate_cfg,
            fit_cfg=fit_cfg,
        )
        step_indices = np.arange(0, int(c_field.shape[0]), int(args.sample_every_n_steps), dtype=np.int64)
        if step_indices[-1] != (int(c_field.shape[0]) - 1):
            step_indices = np.concatenate([step_indices, np.asarray([int(c_field.shape[0]) - 1], dtype=np.int64)])
        thr = _build_threshold_metrics(
            c_field,
            step_indices=step_indices,
            quantiles=threshold_quantiles,
        )

        states = [_state_from_row(r) for r in topo_rows]
        trans_counts: Counter[str] = Counter()
        for a, b in zip(states[:-1], states[1:]):
            trans_counts[f"{a}->{b}"] += 1

        state_counts = Counter(states)
        routeb_dip_fraction = float(np.mean(np.asarray([bool(r.get("routeb_window_dip_present")) for r in topo_rows], dtype=np.float64)))
        interface_mean = float(np.mean(np.asarray([float(r.get("spark_mask_interface_fraction") or 0.0) for r in topo_rows])))
        component_mean = float(np.mean(np.asarray([float(r.get("spark_component_count") or 0.0) for r in topo_rows])))

        packet_id = f"{packet['combo_id']}::{packet['cell_id']}"
        canonical_sigma = "1.10" if "1.10" in normal["sigma_metrics"] else sorted(normal["sigma_metrics"].keys())[0]
        sigma_metrics = normal["sigma_metrics"][canonical_sigma]
        predicted_positive = (
            float(sigma_metrics["fit_ok_fraction"]) >= float(args.witness_positive_fitok_threshold)
            and float(sigma_metrics["persistence_score"]) >= float(args.witness_positive_persistence_threshold)
        )
        truth_positive = packet["regime"] == "stable"

        quality_rows.append(
            {
                "packet_id": packet_id,
                "combo_id": packet["combo_id"],
                "cell_id": packet["cell_id"],
                "regime": packet["regime"],
                "truth_positive": truth_positive,
                "predicted_positive": bool(predicted_positive),
                "fit_ok_fraction_sigma_1p10": float(sigma_metrics["fit_ok_fraction"]),
                "persistence_score_sigma_1p10": float(sigma_metrics["persistence_score"]),
            }
        )

        for sigma_key, sigma_metrics_row in normal["sigma_metrics"].items():
            smoothing_rows.append(
                {
                    "packet_id": packet_id,
                    "combo_id": packet["combo_id"],
                    "cell_id": packet["cell_id"],
                    "regime": packet["regime"],
                    "smoothing_sigma": float(sigma_key),
                    **sigma_metrics_row,
                }
            )

        connectivity_rows.append(
            {
                "packet_id": packet_id,
                "combo_id": packet["combo_id"],
                "cell_id": packet["cell_id"],
                "regime": packet["regime"],
                "routeb_window_dip_present_fraction": routeb_dip_fraction,
                "spark_component_count_mean": component_mean,
                "spark_mask_interface_fraction_mean": interface_mean,
                "state_counts": dict(state_counts),
                "transition_counts": dict(trans_counts),
                "threshold_sensitivity": thr,
            }
        )

        per_packet_phasec.append(
            {
                "packet_id": packet_id,
                "combo_id": packet["combo_id"],
                "cell_id": packet["cell_id"],
                "regime": packet["regime"],
                "source_packet_summary_path": _rel(Path(packet["summary_path"])),
                "source_rows_path": _rel(Path(packet["rows_path"])),
                "source_fields_path": _rel(Path(packet["fields_path"])),
                "summary_projection": {
                    "routeb_window_dip_present_any": bool(summary_payload.get("routeb_window_dip_present_any")),
                    "split_block_routeb_missing_fraction": float(summary_payload.get("split_block_routeb_missing_fraction") or 0.0),
                    "split_block_window_stability_missing_fraction": float(summary_payload.get("split_block_window_stability_missing_fraction") or 0.0),
                    "spark_component_count_mean": float(summary_payload.get("spark_component_count_mean") or 0.0),
                    "spark_neck_width_px_mean": float(summary_payload.get("spark_neck_width_px_mean") or 0.0),
                    "spark_pinch_score_mean": float(summary_payload.get("spark_pinch_score_mean") or 0.0),
                },
                "normal_form_sensitivity": {
                    "sample_every_n_steps": normal["sample_every_n_steps"],
                    "sigma_metrics": normal["sigma_metrics"],
                    "sensitivity_spans": normal["sensitivity_spans"],
                },
                "connectivity_support_evolution": {
                    "state_counts": dict(state_counts),
                    "transition_counts": dict(trans_counts),
                    "threshold_sensitivity": thr,
                },
            }
        )

    # Witness-quality metrics over stable/unstable anchor packets.
    tp = sum(1 for r in quality_rows if r["truth_positive"] and r["predicted_positive"])
    fp = sum(1 for r in quality_rows if (not r["truth_positive"]) and r["predicted_positive"])
    tn = sum(1 for r in quality_rows if (not r["truth_positive"]) and (not r["predicted_positive"]))
    fn = sum(1 for r in quality_rows if r["truth_positive"] and (not r["predicted_positive"]))
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    recall = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    false_positive_rate = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    persistence_quality_mean = float(
        np.mean(np.asarray([float(r["persistence_score_sigma_1p10"]) for r in quality_rows], dtype=np.float64))
    )

    # Tranche comparison rows from I17/I18.
    i17_table = _read_json(i17_root / "reports" / "p21e_i17_shadow_label_table_v1.json")
    i18_table = _read_json(i18_root / "reports" / "p21e_i18_shadow_adjudication_table_v1.json")
    i18_summary = _read_json(i18_root / "reports" / "p21e_i18_shadow_adjudication_summary_v1.json")
    phase0_rows = _read_json(phase0_root / "reports" / "p22_phase0_synthetic_normal_form_rows_v1.json")
    phase0_summary = _read_json(phase0_root / "reports" / "p22_phase0_synthetic_normal_form_summary_v1.json")

    i17_rows = i17_table.get("rows") or []
    i18_rows = i18_table.get("rows") or []
    if not isinstance(i17_rows, list) or not isinstance(i18_rows, list):
        raise ValueError("I17/I18 rows payload must be list")

    stable_candidate_rows = [r for r in i18_rows if str(r.get("shadow_label")) == "routeb_legible_split_support"]
    interface_rows = [r for r in i18_rows if str(r.get("shadow_label")) == "interface_replacement_split_adjacent"]
    blocked_rows = [r for r in i18_rows if str(r.get("source_surface")) == "e010_unresolved_partial"]
    phase0_probe = (phase0_summary.get("observed_metrics") or {}).get("sign_convention_probe") or {}
    negative_control_pass = (
        phase0_probe.get("daughter_distance_hat") is None
        and float(phase0_probe.get("mu_hat") or 0.0) < 0.0
        and float(phase0_probe.get("sigma_hat") or 0.0) < 0.0
        and all(str(r.get("shadow_label")) == "blocked_split_adjacent" for r in blocked_rows)
    )
    # Include all phase0 rows as negative-control tranche rows for reporting count.
    phase0_case_rows = (phase0_rows.get("rows") or []) if isinstance(phase0_rows, dict) else []
    negative_control_rows = int(len(phase0_case_rows) + 1)  # +1 explicit sign-probe row

    checks = {
        "smoothing_scales_min3_pass": bool(len(smoothing_sigmas) >= 3),
        "connectivity_support_tracking_present": bool(len(connectivity_rows) == len(packets)),
        "negative_control_specificity_pass": bool(negative_control_pass),
        "witness_quality_metrics_present": bool(len(quality_rows) == len(packets)),
        "tranche_comparison_present": bool(
            len(stable_candidate_rows) > 0 and len(interface_rows) > 0 and len(blocked_rows) > 0
        ),
    }
    checks["all_pass"] = all(checks.values())

    smoothing_report = {
        "schema_id": "p22_phasec_smoothing_sensitivity_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "smoothing_sigmas": [float(x) for x in smoothing_sigmas],
        "sample_every_n_steps": int(args.sample_every_n_steps),
        "row_count": len(smoothing_rows),
        "rows": smoothing_rows,
    }
    connectivity_report = {
        "schema_id": "p22_phasec_connectivity_support_evolution_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "threshold_quantiles": [float(x) for x in threshold_quantiles],
        "row_count": len(connectivity_rows),
        "rows": connectivity_rows,
    }
    negative_control_report = {
        "schema_id": "p22_phasec_negative_control_specificity_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "phase0_sign_probe": phase0_probe,
        "blocked_partial_row_count": len(blocked_rows),
        "blocked_partial_all_fail_closed": all(str(r.get("shadow_label")) == "blocked_split_adjacent" for r in blocked_rows),
        "negative_control_pass": bool(negative_control_pass),
    }
    witness_quality_report = {
        "schema_id": "p22_phasec_witness_quality_metrics_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "precision": precision,
        "recall": recall,
        "false_positive_rate": false_positive_rate,
        "persistence_quality_mean": persistence_quality_mean,
        "rows": quality_rows,
    }
    bridge_summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseC_offline_validation_bridge",
        },
        "inputs": {
            "anchor_root": _rel(anchor_root),
            "phase0_root": _rel(phase0_root),
            "i17_root": _rel(i17_root),
            "i18_root": _rel(i18_root),
        },
        "checks": checks,
        "tranches": {
            "stable_candidate_rows": len(stable_candidate_rows),
            "interface_replacement_rows": len(interface_rows),
            "blocked_partial_rows": len(blocked_rows),
            "negative_control_rows": negative_control_rows,
        },
        "witness_quality": {
            "precision": precision,
            "recall": recall,
            "false_positive_rate": false_positive_rate,
            "persistence_quality_mean": persistence_quality_mean,
            "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        },
        "phasec_rows": per_packet_phasec,
        "source_checks": {
            "i18_stable_anchor_preserved": bool((i18_summary.get("checks") or {}).get("stable_anchor_preserved")),
            "i18_broader_routeb_leakage_detected": bool(
                (i18_summary.get("checks") or {}).get("broader_routeb_leakage_detected")
            ),
            "i18_fs0p05_band_non_routeb": bool((i18_summary.get("checks") or {}).get("fs0p05_band_non_routeb")),
            "i17_row_count": int(i17_table.get("row_count") or 0),
            "i18_row_count": int(i18_table.get("row_count") or 0),
        },
    }

    smoothing_json = reports / "p22_phasec_smoothing_sensitivity_v1.json"
    smoothing_csv = reports / "p22_phasec_smoothing_sensitivity_rows_v1.csv"
    connectivity_json = reports / "p22_phasec_connectivity_support_evolution_v1.json"
    connectivity_csv = reports / "p22_phasec_connectivity_support_rows_v1.csv"
    negative_control_json = reports / "p22_phasec_negative_control_specificity_v1.json"
    witness_quality_json = reports / "p22_phasec_witness_quality_metrics_v1.json"
    witness_quality_csv = reports / "p22_phasec_witness_quality_rows_v1.csv"
    summary_json = reports / "p22_phasec_offline_bridge_summary_v1.json"
    summary_md = reports / "p22_phasec_offline_bridge_summary_v1.md"

    _write_json(smoothing_json, smoothing_report)
    _write_csv(smoothing_csv, smoothing_rows)
    _write_json(connectivity_json, connectivity_report)
    # Flatten connectivity rows for csv readability.
    connectivity_csv_rows = []
    for row in connectivity_rows:
        connectivity_csv_rows.append(
            {
                "packet_id": row["packet_id"],
                "combo_id": row["combo_id"],
                "cell_id": row["cell_id"],
                "regime": row["regime"],
                "routeb_window_dip_present_fraction": row["routeb_window_dip_present_fraction"],
                "spark_component_count_mean": row["spark_component_count_mean"],
                "spark_mask_interface_fraction_mean": row["spark_mask_interface_fraction_mean"],
                "state_counts_json": json.dumps(row["state_counts"], sort_keys=True),
                "transition_counts_json": json.dumps(row["transition_counts"], sort_keys=True),
                "threshold_sensitivity_json": json.dumps(row["threshold_sensitivity"], sort_keys=True),
            }
        )
    _write_csv(connectivity_csv, connectivity_csv_rows)
    _write_json(negative_control_json, negative_control_report)
    _write_json(witness_quality_json, witness_quality_report)
    _write_csv(witness_quality_csv, quality_rows)
    _write_json(summary_json, bridge_summary)
    _write_text(summary_md, _summary_md(bridge_summary))

    artifact_paths = [
        smoothing_json,
        smoothing_csv,
        connectivity_json,
        connectivity_csv,
        negative_control_json,
        witness_quality_json,
        witness_quality_csv,
        summary_json,
        summary_md,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseC_offline_validation_bridge",
        },
        "artifacts": [_rel(p) for p in artifact_paths],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifact_paths},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(str(_rel(summary_json)))


if __name__ == "__main__":
    main()
