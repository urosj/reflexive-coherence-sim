#!/usr/bin/env python3
"""Build 24F 17.7B A1<->A2 prepare-side structural observables companion pack."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from statistics import median
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

A1_SUMMARY_PATHS = {
    "da25": ROOT / "outputs/p22/S24f-a1-da25-prepare-1000steps-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    "da10": ROOT / "outputs/p22/S24f-a1-da10-prepare-combined-2026-04-03-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    "da50": ROOT / "outputs/p22/S24f-a1-da50-prepare-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json",
}

ANCHOR_MAP = {
    ("25", "035"): "anchora",
    ("10", "050"): "anchorb",
    ("50", "035"): "anchorc",
}

ANCHOR_TO_A1 = {
    "anchora": ("25", "035"),
    "anchorb": ("10", "050"),
    "anchorc": ("50", "035"),
}

FAMILY_LABEL = {
    "l1_cell1_baseline": "cell1",
    "l2_s6_canonical": "s6",
    "l3_iii1_bridge": "iii1",
    "l4_z2c_negative": "z2c",
}

A1_NAME_RE = re.compile(
    r"^prepare_(?P<family>l[0-9]+_[a-z0-9_]+)_da(?P<da>\d+)_s(?P<s>\d{3})_r(?P<r>\d+)_700$"
)
A2_NAME_RE = re.compile(
    r"^prepare_(?P<family>l[0-9]+_[a-z0-9_]+)_(?P<anchor>anchor[abc])_da(?P<da>\d+)_s(?P<s>\d{3})_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<r>\d+)_700$"
)

SUPPORT_KEYS = ["C_mass", "C_rms", "C_max", "Rg_C", "Aq_C", "p2r_C", "Hn_C"]
COUPLING_KEYS = ["gradC_rms", "T_rb_rms", "rb_vs_grad"]
REG_KEYS = ["detK_clamp_hit_frac", "detK_used_floor_frac", "eig_shift_rel_mean"]

FEATURE_KEYS = [
    "exec_eligible_fraction",
    "packet_admissible_fraction",
    "first_exec_eligible_step",
    "C_mass_mean",
    "C_rms_mean",
    "C_max_mean",
    "Rg_C_mean",
    "Aq_C_mean",
    "p2r_C_mean",
    "Hn_C_mean",
    "gradC_rms_mean",
    "T_rb_rms_mean",
    "rb_vs_grad_mean",
    "detK_clamp_hit_frac_mean",
    "detK_used_floor_frac_mean",
    "eig_shift_rel_mean_mean",
    "time_to_peak_fraction",
    "late_decay_ratio",
    "oscillation_sign_changes_norm",
]

MORPH_REL_KEYS = [
    "C_mass_mean",
    "C_max_mean",
    "Rg_C_mean",
    "Aq_C_mean",
    "p2r_C_mean",
    "Hn_C_mean",
]
COUPLING_REL_KEYS = ["gradC_rms_mean", "T_rb_rms_mean", "rb_vs_grad_mean"]
DYNAMICS_REL_KEYS = ["time_to_peak_fraction", "late_decay_ratio", "oscillation_sign_changes_norm"]
REG_ABS_KEYS = ["detK_clamp_hit_frac_mean", "detK_used_floor_frac_mean", "eig_shift_rel_mean_mean"]


@dataclass
class RunFeatures:
    sample_count_core: int
    exec_eligible_count: int
    exec_eligible_fraction: float
    first_exec_eligible_step: int | None
    packet_admissible_fraction: float | None
    non_empty_prepare_hash: bool
    feature_values: dict[str, float | None]
    snapshot_available: bool
    snapshot_unavailable_reason: str


def _safe_mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


def _safe_std(values: list[float]) -> float | None:
    if len(values) < 2:
        return 0.0 if values else None
    mu = float(sum(values) / len(values))
    var = float(sum((v - mu) ** 2 for v in values) / len(values))
    return float(var**0.5)


def _mean_ignore_none(values: list[float | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return None
    return float(sum(vals) / len(vals))


def _delta(a2: float | None, a1: float | None) -> float | None:
    if a2 is None or a1 is None:
        return None
    return float(a2 - a1)


def _rel_delta(a2: float | None, a1: float | None) -> float | None:
    if a2 is None or a1 is None:
        return None
    denom = max(abs(float(a1)), 1e-9)
    return float((float(a2) - float(a1)) / denom)


def _extract_run_features(telemetry_path: Path) -> RunFeatures:
    support_series: dict[str, list[float]] = {k: [] for k in SUPPORT_KEYS}
    coupling_series: dict[str, list[float]] = {k: [] for k in COUPLING_KEYS}
    reg_series: dict[str, list[float]] = {k: [] for k in REG_KEYS}
    c_mass_steps: list[int] = []
    c_mass_vals: list[float] = []
    packet_vals: list[float] = []

    sample_count_core = 0
    exec_eligible_count = 0
    first_exec_step: int | None = None
    non_empty_prepare_hash = False

    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                continue

            stage = row.get("stage")
            step = row.get("step")

            if stage == "post_core_pre_closure":
                for key in SUPPORT_KEYS:
                    val = row.get(key)
                    if val is not None:
                        fv = float(val)
                        support_series[key].append(fv)
                        if key == "C_mass" and step is not None:
                            c_mass_steps.append(int(step))
                            c_mass_vals.append(fv)

                split_status = row.get("appendix_c_split_status")
                if split_status is not None:
                    sample_count_core += 1
                    if split_status == "execution_eligible":
                        exec_eligible_count += 1
                        if first_exec_step is None and step is not None:
                            first_exec_step = int(step)
                    split_hash = str(row.get("appendix_c_split_prepare_hash") or "").strip()
                    if split_hash:
                        non_empty_prepare_hash = True

                packet = row.get("appendix_c_action_packet_admissible")
                if packet is not None:
                    packet_vals.append(1.0 if bool(packet) else 0.0)

            elif stage == "post_gradC":
                v = row.get("gradC_rms")
                if v is not None:
                    coupling_series["gradC_rms"].append(float(v))

            elif stage == "post_K_raw":
                for key in ("T_rb_rms", "rb_vs_grad"):
                    v = row.get(key)
                    if v is not None:
                        coupling_series[key].append(float(v))

            elif stage == "post_K_regularized":
                for key in REG_KEYS:
                    v = row.get(key)
                    if v is not None:
                        reg_series[key].append(float(v))

    feature_values: dict[str, float | None] = {}
    for key in SUPPORT_KEYS:
        vals = support_series[key]
        feature_values[f"{key}_mean"] = _safe_mean(vals)
        feature_values[f"{key}_final"] = float(vals[-1]) if vals else None
        feature_values[f"{key}_std"] = _safe_std(vals)

    for key in COUPLING_KEYS:
        vals = coupling_series[key]
        feature_values[f"{key}_mean"] = _safe_mean(vals)
        feature_values[f"{key}_final"] = float(vals[-1]) if vals else None

    for key in REG_KEYS:
        vals = reg_series[key]
        feature_values[f"{key}_mean"] = _safe_mean(vals)
        feature_values[f"{key}_final"] = float(vals[-1]) if vals else None

    if c_mass_vals and c_mass_steps:
        peak_idx = max(range(len(c_mass_vals)), key=lambda i: c_mass_vals[i])
        peak_step = int(c_mass_steps[peak_idx])
        last_step = int(c_mass_steps[-1])
        peak_mass = float(c_mass_vals[peak_idx])
        final_mass = float(c_mass_vals[-1])
        feature_values["time_to_peak_step"] = float(peak_step)
        feature_values["time_to_peak_fraction"] = float(peak_step / max(last_step, 1))
        feature_values["late_decay_ratio"] = float(final_mass / max(peak_mass, 1e-12))

        diff = [c_mass_vals[i + 1] - c_mass_vals[i] for i in range(len(c_mass_vals) - 1)]
        sign_changes = 0
        last_sign = 0
        for d in diff:
            sign = 1 if d > 1e-12 else (-1 if d < -1e-12 else 0)
            if sign != 0 and last_sign != 0 and sign != last_sign:
                sign_changes += 1
            if sign != 0:
                last_sign = sign
        feature_values["oscillation_sign_changes"] = float(sign_changes)
        feature_values["oscillation_sign_changes_norm"] = float(sign_changes / max(len(diff), 1))
    else:
        feature_values["time_to_peak_step"] = None
        feature_values["time_to_peak_fraction"] = None
        feature_values["late_decay_ratio"] = None
        feature_values["oscillation_sign_changes"] = None
        feature_values["oscillation_sign_changes_norm"] = None

    packet_adm = _safe_mean(packet_vals)
    exec_frac = float(exec_eligible_count / sample_count_core) if sample_count_core > 0 else 0.0

    # Field snapshots are not present in these prepare runs.
    snapshot_available = False
    snapshot_unavailable_reason = "not_available"

    return RunFeatures(
        sample_count_core=sample_count_core,
        exec_eligible_count=exec_eligible_count,
        exec_eligible_fraction=exec_frac,
        first_exec_eligible_step=first_exec_step,
        packet_admissible_fraction=packet_adm,
        non_empty_prepare_hash=non_empty_prepare_hash,
        feature_values=feature_values,
        snapshot_available=snapshot_available,
        snapshot_unavailable_reason=snapshot_unavailable_reason,
    )


def _load_summary(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _score_mean(deltas: list[dict[str, Any]], keys: list[str], field: str) -> float:
    vals: list[float] = []
    for d in deltas:
        src = d.get(field) or {}
        for key in keys:
            v = src.get(key)
            if v is not None:
                vals.append(abs(float(v)))
    if not vals:
        return 0.0
    return float(sum(vals) / len(vals))


def _rerun_repro_score(deltas: list[dict[str, Any]]) -> float:
    if len(deltas) < 2:
        return 0.0
    d1 = deltas[0].get("a2_feature_values", {})
    d2 = deltas[1].get("a2_feature_values", {})
    keys = [
        "C_mass_mean",
        "C_max_mean",
        "Rg_C_mean",
        "p2r_C_mean",
        "Hn_C_mean",
        "gradC_rms_mean",
        "T_rb_rms_mean",
        "rb_vs_grad_mean",
    ]
    rels: list[float] = []
    for k in keys:
        v1 = d1.get(k)
        v2 = d2.get(k)
        if v1 is None or v2 is None:
            continue
        denom = max(abs(float(v1)), 1e-9)
        rels.append(abs((float(v2) - float(v1)) / denom))
    if not rels:
        return 0.0
    return float(sum(rels) / len(rels))


def _classify_cell(
    delta_non_empty_count: int,
    morph_score: float,
    coupling_score: float,
    dynamics_score: float,
    reg_score: float,
) -> str:
    if delta_non_empty_count != 0:
        return "boundary_informative"
    if reg_score >= 0.005 and reg_score >= 1.5 * max(morph_score + coupling_score + dynamics_score, 1e-9):
        return "regularization_dominant"
    if max(morph_score, coupling_score, dynamics_score) >= 0.05:
        return "geometry_reorganized_no_admissibility_shift"
    return "null"


def _label_strength(v: float) -> str:
    if v >= 0.20:
        return "high"
    if v >= 0.08:
        return "moderate"
    if v >= 0.02:
        return "low"
    return "minimal"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-root",
        default="outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1",
        help="Output root for 17.7B structural observables artifacts.",
    )
    args = ap.parse_args()

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    # 1) Load A1 baseline runs (matched anchors only).
    a1_runs: dict[tuple[str, str, int], RunFeatures] = {}
    for summary_path in A1_SUMMARY_PATHS.values():
        summary = _load_summary(summary_path)
        for case in summary.get("cases", []):
            name = str(case.get("name") or "")
            m = A1_NAME_RE.match(name)
            if not m:
                continue
            anchor = ANCHOR_MAP.get((m.group("da"), m.group("s")))
            if anchor is None:
                continue
            family = m.group("family")
            rerun = int(m.group("r"))
            telemetry = Path(str(case.get("telemetry_path") or ""))
            if not telemetry.is_absolute():
                telemetry = (ROOT / telemetry).resolve()
            if not telemetry.exists():
                raise FileNotFoundError(f"Missing telemetry: {telemetry}")
            a1_runs[(anchor, family, rerun)] = _extract_run_features(telemetry)

    # 2) Load A2 runs.
    a2_summaries = sorted(
        ROOT.glob("outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json")
    )
    a2_runs: dict[tuple[str, str, str, str, int], RunFeatures] = {}
    for summary_path in a2_summaries:
        summary = _load_summary(summary_path)
        for case in summary.get("cases", []):
            name = str(case.get("name") or "")
            m = A2_NAME_RE.match(name)
            if not m:
                continue
            anchor = m.group("anchor")
            xi = m.group("xi")
            z = m.group("z")
            family = m.group("family")
            rerun = int(m.group("r"))
            telemetry = Path(str(case.get("telemetry_path") or ""))
            if not telemetry.is_absolute():
                telemetry = (ROOT / telemetry).resolve()
            if not telemetry.exists():
                raise FileNotFoundError(f"Missing telemetry: {telemetry}")
            a2_runs[(anchor, xi, z, family, rerun)] = _extract_run_features(telemetry)

    # 3) Build paired run-level matrix rows.
    per_run_rows: list[dict[str, Any]] = []
    grouped: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)

    for (anchor, xi, z, family, rerun), a2m in sorted(a2_runs.items()):
        a1m = a1_runs.get((anchor, family, rerun))
        if a1m is None:
            continue

        a1_feature = {
            "exec_eligible_fraction": a1m.exec_eligible_fraction,
            "packet_admissible_fraction": a1m.packet_admissible_fraction,
            "first_exec_eligible_step": float(a1m.first_exec_eligible_step) if a1m.first_exec_eligible_step is not None else None,
            **a1m.feature_values,
        }
        a2_feature = {
            "exec_eligible_fraction": a2m.exec_eligible_fraction,
            "packet_admissible_fraction": a2m.packet_admissible_fraction,
            "first_exec_eligible_step": float(a2m.first_exec_eligible_step) if a2m.first_exec_eligible_step is not None else None,
            **a2m.feature_values,
        }

        delta_abs = {k: _delta(a2_feature.get(k), a1_feature.get(k)) for k in FEATURE_KEYS}
        delta_rel = {k: _rel_delta(a2_feature.get(k), a1_feature.get(k)) for k in FEATURE_KEYS}

        row = {
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "family_id": family,
            "family_label": FAMILY_LABEL.get(family, family),
            "rerun": rerun,
            "a1_non_empty_prepare_hash": bool(a1m.non_empty_prepare_hash),
            "a2_non_empty_prepare_hash": bool(a2m.non_empty_prepare_hash),
            "a1_feature_values": a1_feature,
            "a2_feature_values": a2_feature,
            "delta_abs": delta_abs,
            "delta_rel": delta_rel,
            "snapshot_based_fields": {
                "radial_profile": "not_available",
                "annularity_seamness": "not_available",
                "component_connectivity_map": "not_available",
                "basin_tensor_map": "not_available",
                "spatial_overlap_map": "not_available",
                "threshold_ladder_persistence_map": "not_available",
            },
        }
        per_run_rows.append(row)
        grouped[(anchor, xi, z, family)].append(row)

    # 4) Per-cell-family aggregation + decision notes.
    per_cell_rows: list[dict[str, Any]] = []
    for (anchor, xi, z, family), rows in sorted(grouped.items()):
        a1_non_empty_count = sum(1 for r in rows if r["a1_non_empty_prepare_hash"])
        a2_non_empty_count = sum(1 for r in rows if r["a2_non_empty_prepare_hash"])
        delta_non_empty_count = int(a2_non_empty_count - a1_non_empty_count)

        morph_score = _score_mean(rows, MORPH_REL_KEYS, "delta_rel")
        coupling_score = _score_mean(rows, COUPLING_REL_KEYS, "delta_rel")
        dynamics_score = _score_mean(rows, DYNAMICS_REL_KEYS, "delta_rel")
        reg_score = _score_mean(rows, REG_ABS_KEYS, "delta_abs")
        rerun_repro_score = _rerun_repro_score(rows)

        decision = _classify_cell(
            delta_non_empty_count=delta_non_empty_count,
            morph_score=morph_score,
            coupling_score=coupling_score,
            dynamics_score=dynamics_score,
            reg_score=reg_score,
        )

        per_cell_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "family_id": family,
                "family_label": FAMILY_LABEL.get(family, family),
                "reruns": len(rows),
                "a1_non_empty_count": a1_non_empty_count,
                "a2_non_empty_count": a2_non_empty_count,
                "delta_non_empty_count": delta_non_empty_count,
                "morph_reorg_score": morph_score,
                "coupling_reorg_score": coupling_score,
                "dynamics_reorg_score": dynamics_score,
                "reg_pressure_score": reg_score,
                "rerun_repro_score": rerun_repro_score,
                "decision_note": decision,
            }
        )

    # 5) Family-anchor summary + decision table.
    fam_anchor_map: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in per_cell_rows:
        fam_anchor_map[(row["anchor"], row["family_label"])].append(row)

    family_anchor_summary: list[dict[str, Any]] = []
    decision_note_table: list[dict[str, Any]] = []

    for (anchor, family), rows in sorted(fam_anchor_map.items()):
        a1_total = sum(int(r["a1_non_empty_count"]) for r in rows)
        a2_total = sum(int(r["a2_non_empty_count"]) for r in rows)
        delta_total = int(a2_total - a1_total)

        decision_counts: dict[str, int] = defaultdict(int)
        for r in rows:
            decision_counts[str(r["decision_note"])] += 1

        morph_med = median([float(r["morph_reorg_score"]) for r in rows]) if rows else 0.0
        coupling_med = median([float(r["coupling_reorg_score"]) for r in rows]) if rows else 0.0
        dyn_med = median([float(r["dynamics_reorg_score"]) for r in rows]) if rows else 0.0
        repro_med = median([float(r["rerun_repro_score"]) for r in rows]) if rows else 0.0

        support_shape = f"{_label_strength(morph_med)}_drift"
        support_persistence = "admissibility_shifted" if delta_total != 0 else "class_preserved"
        support_connectivity = "not_available"
        coupling_alignment = f"{_label_strength(coupling_med)}_reorganization"
        prepare_dynamics = f"{_label_strength(dyn_med)}_trajectory_shift"
        rerun_repr = (
            "high_reproducibility"
            if repro_med < 0.05
            else ("moderate_reproducibility" if repro_med < 0.15 else "low_reproducibility")
        )

        if decision_counts.get("boundary_informative", 0) > 0:
            dominant = "boundary_informative"
        elif decision_counts.get("geometry_reorganized_no_admissibility_shift", 0) > 0:
            dominant = "geometry_reorganized_no_admissibility_shift"
        elif decision_counts.get("regularization_dominant", 0) > 0:
            dominant = "regularization_dominant"
        else:
            dominant = "null"

        mechanism_note = (
            "admissibility boundary contact present"
            if dominant == "boundary_informative"
            else (
                "geometry/coupling reorganization without admissibility shift"
                if dominant == "geometry_reorganized_no_admissibility_shift"
                else ("regularization-pressure signature dominates" if dominant == "regularization_dominant" else "low structural shift")
            )
        )

        family_anchor_summary.append(
            {
                "anchor": anchor,
                "family": family,
                "cells": len(rows),
                "a1_non_empty_total": a1_total,
                "a2_non_empty_total": a2_total,
                "delta_non_empty_total": delta_total,
                "support_shape": support_shape,
                "support_persistence": support_persistence,
                "support_connectivity": support_connectivity,
                "coupling_support_alignment": coupling_alignment,
                "prepare_dynamics": prepare_dynamics,
                "rerun_reproducibility": rerun_repr,
                "decision_counts": dict(decision_counts),
                "dominant_decision_note": dominant,
                "mechanism_note": mechanism_note,
            }
        )

        decision_note_table.append(
            {
                "anchor": anchor,
                "family": family,
                "decision_counts": dict(decision_counts),
                "dominant_decision_note": dominant,
                "mechanism_note": mechanism_note,
            }
        )

    # 6) Exemplar panel.
    stable_drift_candidates = [
        r
        for r in per_cell_rows
        if r["delta_non_empty_count"] == 0 and r["decision_note"] == "geometry_reorganized_no_admissibility_shift"
    ]
    stable_pref = {"cell1": 0, "iii1": 1, "z2c": 2, "s6": 3}
    stable_drift_candidates.sort(
        key=lambda r: (
            stable_pref.get(str(r["family_label"]), 99),
            -(
                float(r["morph_reorg_score"])
                + float(r["coupling_reorg_score"])
                + float(r["dynamics_reorg_score"])
            ),
        ),
    )
    boundary_loss_candidates = [r for r in per_cell_rows if int(r["delta_non_empty_count"]) < 0]
    boundary_pref = {"z2c": 0, "iii1": 1, "cell1": 2, "s6": 3}
    boundary_loss_candidates.sort(
        key=lambda r: (
            boundary_pref.get(str(r["family_label"]), 99),
            -abs(int(r["delta_non_empty_count"])),
        )
    )

    # A1 baseline exemplar: fixed canonical baseline row.
    a1_key = ("anchora", "l1_cell1_baseline", 1)
    a1_base = a1_runs.get(a1_key)
    a1_exemplar = {
        "kind": "a1_baseline",
        "anchor": "anchora",
        "family": "cell1",
        "rerun": 1,
        "source_key": "A1 da25/s035 cell1 r1",
        "feature_values": (
            {
                "exec_eligible_fraction": a1_base.exec_eligible_fraction,
                "packet_admissible_fraction": a1_base.packet_admissible_fraction,
                "C_mass_mean": a1_base.feature_values.get("C_mass_mean"),
                "Rg_C_mean": a1_base.feature_values.get("Rg_C_mean"),
                "p2r_C_mean": a1_base.feature_values.get("p2r_C_mean"),
                "Hn_C_mean": a1_base.feature_values.get("Hn_C_mean"),
                "gradC_rms_mean": a1_base.feature_values.get("gradC_rms_mean"),
                "T_rb_rms_mean": a1_base.feature_values.get("T_rb_rms_mean"),
                "rb_vs_grad_mean": a1_base.feature_values.get("rb_vs_grad_mean"),
            }
            if a1_base is not None
            else {}
        ),
    }

    def _cell_exemplar(kind: str, row: dict[str, Any] | None) -> dict[str, Any]:
        if row is None:
            return {
                "kind": kind,
                "status": "not_available",
            }
        return {
            "kind": kind,
            "anchor": row["anchor"],
            "family": row["family_label"],
            "xi": row["xi"],
            "z": row["z"],
            "delta_non_empty_count": row["delta_non_empty_count"],
            "decision_note": row["decision_note"],
            "morph_reorg_score": row["morph_reorg_score"],
            "coupling_reorg_score": row["coupling_reorg_score"],
            "dynamics_reorg_score": row["dynamics_reorg_score"],
            "reg_pressure_score": row["reg_pressure_score"],
        }

    exemplar_panel = [
        a1_exemplar,
        _cell_exemplar("a2_stable_admissible_drift", stable_drift_candidates[0] if stable_drift_candidates else None),
        _cell_exemplar("a2_boundary_loss", boundary_loss_candidates[0] if boundary_loss_candidates else None),
    ]

    payload = {
        "schema_id": "p24f_a2_a1_prepare_structural_observables_v1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "inputs": {
            "a1_summary_paths": {k: str(v) for k, v in A1_SUMMARY_PATHS.items()},
            "a2_prepare_root_glob": "outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json",
            "anchors": ANCHOR_TO_A1,
        },
        "unavailable_policy": {
            "snapshot_dependent_fields": "not_available",
            "reason": "prepare runs do not include field snapshots (field_dump_path absent/null)",
        },
        "totals": {
            "a1_runs_loaded": len(a1_runs),
            "a2_runs_loaded": len(a2_runs),
            "paired_run_rows": len(per_run_rows),
            "paired_cell_rows": len(per_cell_rows),
            "family_anchor_rows": len(family_anchor_summary),
        },
        "structural_layers": {
            "support_shape": ["C_mass", "C_rms", "C_max", "Rg_C", "Aq_C", "p2r_C", "Hn_C"],
            "ring_seam": ["p2r_C (proxy)", "Hn_C (proxy)", "snapshot_ring_metrics=not_available"],
            "connectivity_fragmentation": ["snapshot_component_metrics=not_available"],
            "basin_tensor_topography": ["snapshot_tensor_metrics=not_available"],
            "coupling_support_alignment": ["gradC_rms", "T_rb_rms", "rb_vs_grad"],
            "dynamics_reproducibility": ["time_to_peak_fraction", "late_decay_ratio", "oscillation_sign_changes_norm"],
        },
        "per_run_matrix": per_run_rows,
        "per_cell_summary": per_cell_rows,
        "family_anchor_summary": family_anchor_summary,
        "decision_note_table": decision_note_table,
        "minimal_audit_pack": exemplar_panel,
    }

    out_json = reports / "p24f_a2_a1_prepare_structural_observables_v1.json"
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Markdown companion
    lines: list[str] = []
    lines.append("# 24F 17.7B A1<->A2 Prepare Structural Observables (v1)")
    lines.append("")
    lines.append(f"- generated_at_utc: `{payload['generated_at_utc']}`")
    lines.append(
        f"- totals: paired_run_rows=`{payload['totals']['paired_run_rows']}`, paired_cell_rows=`{payload['totals']['paired_cell_rows']}`, family_anchor_rows=`{payload['totals']['family_anchor_rows']}`"
    )
    lines.append(f"- snapshot-dependent fields: `{payload['unavailable_policy']['snapshot_dependent_fields']}`")
    lines.append("")
    lines.append("## Family-Anchor Summary")
    lines.append("")
    lines.append(
        "| Anchor | Family | A1 Non-Empty | A2 Non-Empty | Delta | Dominant Decision | Support Shape | Coupling Alignment | Dynamics | Rerun Repro |"
    )
    lines.append("|---|---|---:|---:|---:|---|---|---|---|---|")
    for row in family_anchor_summary:
        lines.append(
            f"| `{row['anchor']}` | `{row['family']}` | {row['a1_non_empty_total']} | {row['a2_non_empty_total']} | {row['delta_non_empty_total']} | `{row['dominant_decision_note']}` | `{row['support_shape']}` | `{row['coupling_support_alignment']}` | `{row['prepare_dynamics']}` | `{row['rerun_reproducibility']}` |"
        )

    lines.append("")
    lines.append("## Minimal Audit Pack")
    lines.append("")
    for ex in exemplar_panel:
        lines.append(f"- `{ex['kind']}`: `{json.dumps(ex, sort_keys=True)}`")

    lines.append("")
    lines.append("## Notes")
    lines.append("- Prepare-side companion only; no execute/topology promotion inference.")
    lines.append("- Snapshot-dependent geometry fields are explicitly `not_available` in this v1 artifact.")

    out_md = reports / "p24f_a2_a1_prepare_structural_observables_v1.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"out_json={out_json}")
    print(f"out_md={out_md}")
    print(f"paired_cell_rows={payload['totals']['paired_cell_rows']}")
    print(f"family_anchor_rows={payload['totals']['family_anchor_rows']}")


if __name__ == "__main__":
    main()
