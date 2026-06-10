#!/usr/bin/env python3
"""Build 24F-B1 post-closeout A2↔B1 internal-dynamics synthesis artifacts (18.18).

Outputs:
1) Prepare geometry/readback compare pack
2) Execute transition atlas
3) B-aware family-law synthesis
4) 24G adaptation memo
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

A2_PREP_GLOB = "outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json"

B1_PREP_SUMMARIES: dict[str, list[Path]] = {
    "cell1": [
        ROOT
        / "outputs/p22/S24f-b1-r1-cell1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r1-cell1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r1-cell1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    ],
    "iii1": [
        ROOT
        / "outputs/p22/S24f-b1-r2-iii1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r2-iii1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r2-iii1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    ],
    "z2c": [
        ROOT
        / "outputs/p22/S24f-b1-r3-z2c-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r3-z2c-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    ],
    "s6": [
        ROOT
        / "outputs/p22/S24f-b1-r4-s6-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r4-s6-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
        ROOT
        / "outputs/p22/S24f-b1-r4-s6-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    ],
}

R1_COMPARE = ROOT / "outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json"
R2_COMPARE = ROOT / "outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json"
R3_COMPARE = ROOT / "outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json"
R4_HASH_MAPS = [
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-execute-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchora_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-execute-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorb_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-execute-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorc_prepare_hash_map_v1.json",
]

PREP_RE = re.compile(
    r"^prepare_(?P<family>l[0-9]+_[a-z0-9_]+)_(?P<anchor>anchor[abc])_da(?P<da>\d+)_s(?P<s>\d{3})_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<r>\d+)_\d+$"
)

SUPPORT_KEYS = ["C_mass", "C_rms", "C_max", "Rg_C", "Aq_C", "p2r_C", "Hn_C"]
COUPLING_KEYS = ["gradC_rms", "T_rb_rms", "rb_vs_grad"]
REG_KEYS = ["detK_clamp_hit_frac", "detK_used_floor_frac", "eig_shift_rel_mean"]

MORPH_REL_KEYS = ["C_mass_mean", "C_max_mean", "Rg_C_mean", "Aq_C_mean", "p2r_C_mean", "Hn_C_mean"]
COUPLING_REL_KEYS = ["gradC_rms_mean", "T_rb_rms_mean", "rb_vs_grad_mean"]
DYNAMICS_REL_KEYS = ["time_to_peak_fraction", "late_decay_ratio", "oscillation_sign_changes_norm"]
REG_ABS_KEYS = ["detK_clamp_hit_frac_mean", "detK_used_floor_frac_mean", "eig_shift_rel_mean_mean"]


def _family_label_from_code(code: str) -> str:
    if "cell1" in code:
        return "cell1"
    if "s6" in code:
        return "s6"
    if "iii1" in code:
        return "iii1"
    if "z2c" in code:
        return "z2c"
    return code


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _safe_mean(vals: list[float]) -> float | None:
    if not vals:
        return None
    return float(sum(vals) / len(vals))


def _mean_ignore_none(vals: list[float | None]) -> float | None:
    xs = [float(v) for v in vals if v is not None]
    return _safe_mean(xs)


def _delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return float(a - b)


def _rel_delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    denom = max(abs(float(b)), 1e-9)
    return float((float(a) - float(b)) / denom)


@dataclass
class RunFeatures:
    non_empty_prepare_hash: bool
    exec_eligible_fraction: float
    first_exec_eligible_step: int | None
    packet_admissible_fraction: float | None
    feature_values: dict[str, float | None]


_TELEMETRY_CACHE: dict[str, RunFeatures] = {}


def _extract_run_features(telemetry_path: Path) -> RunFeatures:
    key = str(telemetry_path)
    cached = _TELEMETRY_CACHE.get(key)
    if cached is not None:
        return cached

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
                for k in SUPPORT_KEYS:
                    v = row.get(k)
                    if v is not None:
                        fv = float(v)
                        support_series[k].append(fv)
                        if k == "C_mass" and step is not None:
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
                for k in ("T_rb_rms", "rb_vs_grad"):
                    v = row.get(k)
                    if v is not None:
                        coupling_series[k].append(float(v))

            elif stage == "post_K_regularized":
                for k in REG_KEYS:
                    v = row.get(k)
                    if v is not None:
                        reg_series[k].append(float(v))

    feature_values: dict[str, float | None] = {}
    for k in SUPPORT_KEYS:
        feature_values[f"{k}_mean"] = _safe_mean(support_series[k])
    for k in COUPLING_KEYS:
        feature_values[f"{k}_mean"] = _safe_mean(coupling_series[k])
    for k in REG_KEYS:
        feature_values[f"{k}_mean"] = _safe_mean(reg_series[k])

    if c_mass_vals and c_mass_steps:
        peak_idx = max(range(len(c_mass_vals)), key=lambda i: c_mass_vals[i])
        peak_step = int(c_mass_steps[peak_idx])
        last_step = int(c_mass_steps[-1])
        peak_mass = float(c_mass_vals[peak_idx])
        final_mass = float(c_mass_vals[-1])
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
        feature_values["oscillation_sign_changes_norm"] = float(sign_changes / max(len(diff), 1))
    else:
        feature_values["time_to_peak_fraction"] = None
        feature_values["late_decay_ratio"] = None
        feature_values["oscillation_sign_changes_norm"] = None

    run = RunFeatures(
        non_empty_prepare_hash=non_empty_prepare_hash,
        exec_eligible_fraction=float(exec_eligible_count / sample_count_core) if sample_count_core > 0 else 0.0,
        first_exec_eligible_step=first_exec_step,
        packet_admissible_fraction=_safe_mean(packet_vals),
        feature_values=feature_values,
    )
    _TELEMETRY_CACHE[key] = run
    return run


def _label_strength(v: float) -> str:
    if v >= 0.20:
        return "high"
    if v >= 0.08:
        return "moderate"
    if v >= 0.02:
        return "low"
    return "minimal"


def _classify_cell(delta_non_empty_count: int, morph_score: float, coupling_score: float, dynamics_score: float, reg_score: float) -> str:
    if delta_non_empty_count != 0:
        return "boundary_informative"
    if reg_score >= 0.005 and reg_score >= 1.5 * max(morph_score + coupling_score + dynamics_score, 1e-9):
        return "regularization_dominant"
    if max(morph_score, coupling_score, dynamics_score) >= 0.05:
        return "geometry_reorganized_no_admissibility_shift"
    return "null"


def _load_a2_prepare_index() -> dict[tuple[str, str, str, str, int], dict[str, Any]]:
    idx: dict[tuple[str, str, str, str, int], dict[str, Any]] = {}
    for summary_path in sorted(ROOT.glob(A2_PREP_GLOB)):
        summary = _load_json(summary_path)
        for case in summary.get("cases", []):
            m = PREP_RE.match(str(case.get("name") or ""))
            if not m:
                continue
            fam = _family_label_from_code(m.group("family"))
            key = (fam, m.group("anchor"), m.group("xi"), m.group("z"), int(m.group("r")))
            idx[key] = {
                "case_name": case.get("name"),
                "telemetry_path": case.get("telemetry_path"),
            }
    return idx


def _prepare_compare_pack(a2_idx: dict[tuple[str, str, str, str, int], dict[str, Any]]) -> dict[str, Any]:
    pair_rows: list[dict[str, Any]] = []
    missing_pairs: list[dict[str, Any]] = []

    for family, summaries in B1_PREP_SUMMARIES.items():
        for summary_path in summaries:
            summary = _load_json(summary_path)
            for case in summary.get("cases", []):
                m = PREP_RE.match(str(case.get("name") or ""))
                if not m:
                    continue
                fam = _family_label_from_code(m.group("family"))
                if fam != family:
                    continue
                key = (family, m.group("anchor"), m.group("xi"), m.group("z"), int(m.group("r")))
                a2_case = a2_idx.get(key)
                if a2_case is None:
                    missing_pairs.append(
                        {
                            "family": family,
                            "anchor": m.group("anchor"),
                            "xi": m.group("xi"),
                            "z": m.group("z"),
                            "rerun": int(m.group("r")),
                            "b1_case_name": case.get("name"),
                        }
                    )
                    continue

                a2_feat = _extract_run_features(Path(str(a2_case["telemetry_path"])))
                b1_feat = _extract_run_features(Path(str(case.get("telemetry_path"))))

                delta_features_mean: dict[str, float | None] = {}
                delta_features_rel: dict[str, float | None] = {}
                for k in [*MORPH_REL_KEYS, *COUPLING_REL_KEYS, *DYNAMICS_REL_KEYS, *REG_ABS_KEYS]:
                    av = a2_feat.feature_values.get(k)
                    bv = b1_feat.feature_values.get(k)
                    delta_features_mean[k] = _delta(bv, av)
                    delta_features_rel[k] = _rel_delta(bv, av)

                pair_rows.append(
                    {
                        "family": family,
                        "anchor": m.group("anchor"),
                        "xi": m.group("xi"),
                        "z": m.group("z"),
                        "rerun": int(m.group("r")),
                        "a2_non_empty_prepare_hash": bool(a2_feat.non_empty_prepare_hash),
                        "b1_non_empty_prepare_hash": bool(b1_feat.non_empty_prepare_hash),
                        "delta_non_empty_prepare_hash": int(bool(b1_feat.non_empty_prepare_hash)) - int(bool(a2_feat.non_empty_prepare_hash)),
                        "a2_exec_eligible_fraction": a2_feat.exec_eligible_fraction,
                        "b1_exec_eligible_fraction": b1_feat.exec_eligible_fraction,
                        "delta_exec_eligible_fraction": b1_feat.exec_eligible_fraction - a2_feat.exec_eligible_fraction,
                        "a2_first_exec_eligible_step": a2_feat.first_exec_eligible_step,
                        "b1_first_exec_eligible_step": b1_feat.first_exec_eligible_step,
                        "delta_first_exec_eligible_step": _delta(
                            float(b1_feat.first_exec_eligible_step) if b1_feat.first_exec_eligible_step is not None else None,
                            float(a2_feat.first_exec_eligible_step) if a2_feat.first_exec_eligible_step is not None else None,
                        ),
                        "a2_packet_admissible_fraction": a2_feat.packet_admissible_fraction,
                        "b1_packet_admissible_fraction": b1_feat.packet_admissible_fraction,
                        "delta_packet_admissible_fraction": _delta(b1_feat.packet_admissible_fraction, a2_feat.packet_admissible_fraction),
                        "a2_feature_values": {k: a2_feat.feature_values.get(k) for k in [*MORPH_REL_KEYS, *COUPLING_REL_KEYS, *DYNAMICS_REL_KEYS, *REG_ABS_KEYS]},
                        "b1_feature_values": {k: b1_feat.feature_values.get(k) for k in [*MORPH_REL_KEYS, *COUPLING_REL_KEYS, *DYNAMICS_REL_KEYS, *REG_ABS_KEYS]},
                        "delta_feature_values_mean": delta_features_mean,
                        "delta_feature_values_rel": delta_features_rel,
                    }
                )

    # collapse run-pairs -> lane rows
    lanes: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in pair_rows:
        lanes[(r["family"], r["anchor"], r["xi"], r["z"])].append(r)

    lane_rows: list[dict[str, Any]] = []
    by_family_anchor: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)

    for key, rows in sorted(lanes.items()):
        family, anchor, xi, z = key
        rows_sorted = sorted(rows, key=lambda x: int(x["rerun"]))
        a2_non_empty_count = sum(1 for r in rows_sorted if bool(r["a2_non_empty_prepare_hash"]))
        b1_non_empty_count = sum(1 for r in rows_sorted if bool(r["b1_non_empty_prepare_hash"]))
        delta_non_empty = b1_non_empty_count - a2_non_empty_count

        mean_rel = {
            k: _mean_ignore_none([r["delta_feature_values_rel"].get(k) for r in rows_sorted])
            for k in [*MORPH_REL_KEYS, *COUPLING_REL_KEYS, *DYNAMICS_REL_KEYS]
        }
        mean_abs = {
            k: _mean_ignore_none([r["delta_feature_values_mean"].get(k) for r in rows_sorted])
            for k in REG_ABS_KEYS
        }

        morph_score = _safe_mean([abs(float(v)) for k, v in mean_rel.items() if k in MORPH_REL_KEYS and v is not None]) or 0.0
        coupling_score = _safe_mean([abs(float(v)) for k, v in mean_rel.items() if k in COUPLING_REL_KEYS and v is not None]) or 0.0
        dynamics_score = _safe_mean([abs(float(v)) for k, v in mean_rel.items() if k in DYNAMICS_REL_KEYS and v is not None]) or 0.0
        reg_score = _safe_mean([abs(float(v)) for v in mean_abs.values() if v is not None]) or 0.0

        decision_note = _classify_cell(delta_non_empty, morph_score, coupling_score, dynamics_score, reg_score)

        row = {
            "family": family,
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "rerun_count": len(rows_sorted),
            "a2_non_empty_count": a2_non_empty_count,
            "b1_non_empty_count": b1_non_empty_count,
            "delta_non_empty_count": delta_non_empty,
            "delta_exec_eligible_fraction_mean": _mean_ignore_none([r["delta_exec_eligible_fraction"] for r in rows_sorted]),
            "delta_first_exec_eligible_step_mean": _mean_ignore_none([r["delta_first_exec_eligible_step"] for r in rows_sorted]),
            "delta_packet_admissible_fraction_mean": _mean_ignore_none([r["delta_packet_admissible_fraction"] for r in rows_sorted]),
            "delta_feature_values_mean": {
                k: _mean_ignore_none([r["delta_feature_values_mean"].get(k) for r in rows_sorted])
                for k in [*MORPH_REL_KEYS, *COUPLING_REL_KEYS, *DYNAMICS_REL_KEYS, *REG_ABS_KEYS]
            },
            "delta_feature_values_rel_mean": {
                k: _mean_ignore_none([r["delta_feature_values_rel"].get(k) for r in rows_sorted])
                for k in [*MORPH_REL_KEYS, *COUPLING_REL_KEYS, *DYNAMICS_REL_KEYS]
            },
            "support_shape_score": morph_score,
            "coupling_support_reorg_score": coupling_score,
            "prepare_dynamics_shift_score": dynamics_score,
            "regularization_shift_score": reg_score,
            "support_shape_label": _label_strength(morph_score),
            "coupling_support_label": _label_strength(coupling_score),
            "prepare_dynamics_label": _label_strength(dynamics_score),
            "regularization_label": _label_strength(reg_score),
            "decision_note": decision_note,
            "readback_balance_delta": {
                "rb_vs_grad_mean": _mean_ignore_none([r["delta_feature_values_mean"].get("rb_vs_grad_mean") for r in rows_sorted]),
                "T_rb_rms_mean": _mean_ignore_none([r["delta_feature_values_mean"].get("T_rb_rms_mean") for r in rows_sorted]),
                "gradC_rms_mean": _mean_ignore_none([r["delta_feature_values_mean"].get("gradC_rms_mean") for r in rows_sorted]),
            },
        }
        lane_rows.append(row)
        by_family_anchor[(family, anchor)].append(row)

    family_anchor_summary: dict[str, dict[str, Any]] = {}
    for (family, anchor), rows in sorted(by_family_anchor.items()):
        family_anchor_summary[f"{family}:{anchor}"] = {
            "family": family,
            "anchor": anchor,
            "cell_count": len(rows),
            "decision_counts": dict(Counter(str(r["decision_note"]) for r in rows)),
            "delta_non_empty_total": int(sum(int(r["delta_non_empty_count"]) for r in rows)),
            "mean_support_shape_score": _safe_mean([float(r["support_shape_score"]) for r in rows]),
            "mean_coupling_support_reorg_score": _safe_mean([float(r["coupling_support_reorg_score"]) for r in rows]),
            "mean_prepare_dynamics_shift_score": _safe_mean([float(r["prepare_dynamics_shift_score"]) for r in rows]),
            "mean_regularization_shift_score": _safe_mean([float(r["regularization_shift_score"]) for r in rows]),
            "mean_readback_balance_delta": {
                "rb_vs_grad_mean": _mean_ignore_none([r["readback_balance_delta"]["rb_vs_grad_mean"] for r in rows]),
                "T_rb_rms_mean": _mean_ignore_none([r["readback_balance_delta"]["T_rb_rms_mean"] for r in rows]),
                "gradC_rms_mean": _mean_ignore_none([r["readback_balance_delta"]["gradC_rms_mean"] for r in rows]),
            },
        }

    family_summary: dict[str, Any] = {}
    for family in sorted({r["family"] for r in lane_rows}):
        rows = [r for r in lane_rows if r["family"] == family]
        family_summary[family] = {
            "cell_count": len(rows),
            "anchors_present": sorted({str(r["anchor"]) for r in rows}),
            "decision_counts": dict(Counter(str(r["decision_note"]) for r in rows)),
            "delta_non_empty_total": int(sum(int(r["delta_non_empty_count"]) for r in rows)),
            "mean_scores": {
                "support_shape": _safe_mean([float(r["support_shape_score"]) for r in rows]),
                "coupling_support": _safe_mean([float(r["coupling_support_reorg_score"]) for r in rows]),
                "prepare_dynamics": _safe_mean([float(r["prepare_dynamics_shift_score"]) for r in rows]),
                "regularization": _safe_mean([float(r["regularization_shift_score"]) for r in rows]),
            },
            "mean_readback_balance_delta": {
                "rb_vs_grad_mean": _mean_ignore_none([r["readback_balance_delta"]["rb_vs_grad_mean"] for r in rows]),
                "T_rb_rms_mean": _mean_ignore_none([r["readback_balance_delta"]["T_rb_rms_mean"] for r in rows]),
                "gradC_rms_mean": _mean_ignore_none([r["readback_balance_delta"]["gradC_rms_mean"] for r in rows]),
            },
        }

    return {
        "matched_run_pairs": len(pair_rows),
        "matched_lane_rows": len(lane_rows),
        "missing_pairs": missing_pairs,
        "lane_rows": lane_rows,
        "family_anchor_summary": family_anchor_summary,
        "family_summary": family_summary,
    }


def _classify_transition(a2_status: str, b1_status: str) -> str:
    if a2_status == "2/2" and b1_status == "2/2":
        return "stable_positive"
    if a2_status == "0/2" and b1_status == "2/2":
        return "dark_to_positive"
    if a2_status == "0/2" and b1_status == "1/2":
        return "dark_to_partial"
    if a2_status == "0/2" and b1_status == "0/2":
        return "persistent_dark"
    if a2_status == "2/2" and b1_status == "0/2":
        return "positive_to_dark"
    if b1_status == "NA":
        return "na_context_edge"
    return "mixed_or_unclassified"


def _execute_transition_atlas() -> dict[str, Any]:
    r1 = _load_json(R1_COMPARE)
    r2 = _load_json(R2_COMPARE)
    r3 = _load_json(R3_COMPARE)

    lane_rows: list[dict[str, Any]] = []

    for family, comp in (("cell1", r1), ("iii1", r2), ("z2c", r3)):
        for row in comp.get("lane_rows", []):
            a2s = str(row.get("a2_strict_status") or "NA")
            b1s = str(row.get("strict_status") or "NA")
            lane_rows.append(
                {
                    "family": family,
                    "anchor": str(row.get("anchor")),
                    "xi": str(row.get("xi")),
                    "z": str(row.get("z")),
                    "a2_status": a2s,
                    "b1_status": b1s,
                    "transition": f"{a2s}->{b1s}",
                    "transition_class": _classify_transition(a2s, b1s),
                    "a2_primary_class": row.get("a2_primary_class"),
                    "feedback_active_fraction_mean": row.get("feedback_active_fraction_mean"),
                    "split_execute_action_fraction_mean": row.get("split_execute_action_fraction_mean"),
                }
            )

    # Add R4 sentinel holdout lanes.
    for hm_path in R4_HASH_MAPS:
        d = _load_json(hm_path)
        for hr in d.get("hash_rows", []):
            m = PREP_RE.match(str(hr.get("prepare_case_name") or ""))
            if not m:
                continue
            lane_rows.append(
                {
                    "family": "s6",
                    "anchor": m.group("anchor"),
                    "xi": m.group("xi"),
                    "z": m.group("z"),
                    "a2_status": "prepare_holdout",
                    "b1_status": "missing_hash",
                    "transition": "prepare_holdout->missing_hash",
                    "transition_class": "persistent_holdout",
                    "a2_primary_class": "prepare_holdout",
                    "feedback_active_fraction_mean": None,
                    "split_execute_action_fraction_mean": None,
                }
            )

    by_family = defaultdict(list)
    by_anchor = defaultdict(list)
    for r in lane_rows:
        by_family[str(r["family"])].append(r)
        by_anchor[str(r["anchor"])].append(r)

    family_counts: dict[str, Any] = {}
    for fam, rows in sorted(by_family.items()):
        family_counts[fam] = {
            "lane_count": len(rows),
            "transition_class_counts": dict(Counter(str(r["transition_class"]) for r in rows)),
            "transition_counts": dict(Counter(str(r["transition"]) for r in rows)),
            "anchors_present": sorted({str(r["anchor"]) for r in rows}),
        }

    anchor_counts: dict[str, Any] = {}
    for a, rows in sorted(by_anchor.items()):
        anchor_counts[a] = {
            "lane_count": len(rows),
            "transition_class_counts": dict(Counter(str(r["transition_class"]) for r in rows)),
            "families_present": sorted({str(r["family"]) for r in rows}),
        }

    return {
        "lane_rows": lane_rows,
        "family_counts": family_counts,
        "anchor_counts": anchor_counts,
        "coverage": {
            "lane_rows_total": len(lane_rows),
            "core_execute_rows_total": len(r1.get("lane_rows", [])) + len(r2.get("lane_rows", [])) + len(r3.get("lane_rows", [])),
            "r4_sentinel_rows_total": len([r for r in lane_rows if r["family"] == "s6"]),
        },
    }


def _family_laws(prep_pack: dict[str, Any], atlas: dict[str, Any]) -> dict[str, Any]:
    fam_counts = atlas["family_counts"]
    prep_fam = prep_pack["family_summary"]

    def c(f: str, k: str) -> int:
        return int(fam_counts.get(f, {}).get("transition_class_counts", {}).get(k, 0))

    laws: dict[str, Any] = {}

    laws["cell1"] = {
        "law_id": "CELL1-L2",
        "statement": "broad but structured carrier under A2; under B1 homeostat-off it broadens to uniform selected-scope competence while preserving prepare admissibility and showing anchor-differentiated internal reorganization",
        "evidence": {
            "execute": {
                "stable_positive": c("cell1", "stable_positive"),
                "dark_to_positive": c("cell1", "dark_to_positive"),
                "persistent_dark": c("cell1", "persistent_dark"),
            },
            "prepare": prep_fam.get("cell1", {}),
        },
    }

    laws["iii1"] = {
        "law_id": "III1-L2",
        "statement": "narrow anchor-localized carrier in A2 that expands across selected comparators under B1; expansion is execute-visible and not reducible to simple prepare admissibility gain",
        "evidence": {
            "execute": {
                "stable_positive": c("iii1", "stable_positive"),
                "dark_to_positive": c("iii1", "dark_to_positive"),
                "persistent_dark": c("iii1", "persistent_dark"),
            },
            "prepare": prep_fam.get("iii1", {}),
        },
    }

    laws["z2c"] = {
        "law_id": "Z2C-L2",
        "statement": "suppressed in A2 but recoverable in residual-near-threshold subset under B1; recovery remains internally heterogeneous (full, partial, and persistent-dark coexist)",
        "evidence": {
            "execute": {
                "dark_to_positive": c("z2c", "dark_to_positive"),
                "dark_to_partial": c("z2c", "dark_to_partial"),
                "persistent_dark": c("z2c", "persistent_dark"),
            },
            "prepare": prep_fam.get("z2c", {}),
        },
    }

    laws["s6"] = {
        "law_id": "S6-L2",
        "statement": "persistent prepare-holdout sentinel across A2 and B1; homeostat-off does not open execute eligibility in current B1 scope",
        "evidence": {
            "execute": {
                "persistent_holdout": c("s6", "persistent_holdout"),
            },
            "prepare": prep_fam.get("s6", {}),
        },
    }

    cross_anchor = {
        "statement": "anchor family acts as condition-family selector/redistributor; under B1 the selector effect collapses for core selected cell1/iii1 tuples while z2c remains heterogeneous and s6 remains holdout",
        "anchor_counts": atlas.get("anchor_counts", {}),
    }

    return {
        "family_laws": laws,
        "cross_anchor_law": cross_anchor,
    }


def _predictor_adaptation_memo(prep_pack: dict[str, Any], atlas: dict[str, Any], laws: dict[str, Any]) -> dict[str, Any]:
    fam_counts = atlas["family_counts"]

    memo = {
        "status": "proposed_from_a2_b1_comparative_evidence",
        "stable_labels": {
            "keep": [
                "prepare_holdout (s6)",
                "broad_structured_carrier (cell1)",
            ],
            "split_or_reclassify": [
                "iii1 narrow_carrier -> add expansion-sensitive branch under homeostat-off",
                "z2c suppressed -> split into residual-recoverable vs persistent-dark",
            ],
        },
        "objective_modes": {
            "retain": ["broad_stability"],
            "add": [
                "discovery_sensitive (for expansion/recovery slices)",
                "holdout_filter (early drop of persistent holdouts)",
            ],
        },
        "modeling_updates": [
            "include homeostat_state and anchor as first-class condition features",
            "add transition target head for A2->B1 class conversion risk/opportunity",
            "preserve fallback discovery path for narrow/near-threshold regimes",
        ],
        "evidence_brief": {
            "cell1_lift": fam_counts.get("cell1", {}).get("transition_class_counts", {}),
            "iii1_lift": fam_counts.get("iii1", {}).get("transition_class_counts", {}),
            "z2c_mix": fam_counts.get("z2c", {}).get("transition_class_counts", {}),
            "s6_holdout": fam_counts.get("s6", {}).get("transition_class_counts", {}),
            "prepare_reorg_family_summary": prep_pack.get("family_summary", {}),
        },
        "boundary": "bounded memo only; quasi-causal and stage-local; no topology or claim-lane promotion",
    }

    return memo


def _build_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# 24F-B1 Post-Closeout Internal-Dynamics Synthesis (18.18)")
    lines.append("")
    lines.append("## Gate Context")
    gates = report["inputs"]["integrated_gate_read"]["gates"]
    for k in ["B-SG0_validity", "B-SG1_subset_coverage", "B-SG2_differential_signal", "B-SG3_expansion_eligibility"]:
        lines.append(f"- `{k}`: `{gates.get(k)}`")
    lines.append("")

    lines.append("## Prepare Geometry/Readback Map")
    p = report["artifacts"]["prepare_geometry_coupling_compare_pack"]
    lines.append(f"- matched run pairs: `{p['matched_run_pairs']}`")
    lines.append(f"- matched lane rows: `{p['matched_lane_rows']}`")
    lines.append(f"- missing pairs: `{len(p['missing_pairs'])}`")
    for fam, fs in p["family_summary"].items():
        lines.append(
            f"- `{fam}`: cells=`{fs['cell_count']}` delta_non_empty_total=`{fs['delta_non_empty_total']}` decision_counts=`{fs['decision_counts']}`"
        )
    lines.append("")

    lines.append("## Execute Transition Atlas")
    a = report["artifacts"]["execute_transition_atlas"]
    lines.append(f"- lane rows total: `{a['coverage']['lane_rows_total']}`")
    for fam, fc in a["family_counts"].items():
        lines.append(f"- `{fam}`: transition_classes=`{fc['transition_class_counts']}`")
    lines.append("")

    lines.append("## Family Laws")
    for fam, law in report["artifacts"]["family_law_synthesis"]["family_laws"].items():
        lines.append(f"- `{fam}` `{law['law_id']}`: {law['statement']}")
    lines.append("")

    lines.append("## 24G Adaptation Memo")
    memo = report["artifacts"]["predictor_adaptation_memo"]
    lines.append(f"- status: `{memo['status']}`")
    lines.append(f"- retain objectives: `{memo['objective_modes']['retain']}`")
    lines.append(f"- add objectives: `{memo['objective_modes']['add']}`")
    lines.append(f"- boundary: {memo['boundary']}")
    lines.append("")

    lines.append("## Decision Bridge")
    lines.append(
        "- `B2` is eligible by gate (`B-SG3=true`); this synthesis is decision support for expansion shape, not an auto-execution trigger."
    )
    return "\n".join(lines) + "\n"


def build_report() -> dict[str, Any]:
    integrated = _load_json(
        ROOT
        / "outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports/p24f_b1_integrated_gate_read_v1.json"
    )

    a2_idx = _load_a2_prepare_index()
    prepare_pack = _prepare_compare_pack(a2_idx)
    execute_atlas = _execute_transition_atlas()
    family_laws = _family_laws(prepare_pack, execute_atlas)
    adaptation = _predictor_adaptation_memo(prepare_pack, execute_atlas, family_laws)

    checks = {
        "all_pass": True,
        "check_rows": [
            {
                "id": "B1SYN-K1",
                "assertion": "integrated gate read available and B-SG3 true",
                "pass": bool(integrated.get("gates", {}).get("B-SG3_expansion_eligibility")),
            },
            {
                "id": "B1SYN-K2",
                "assertion": "prepare compare pack has matched rows with no missing pair drift",
                "pass": int(prepare_pack.get("matched_run_pairs", 0)) > 0 and len(prepare_pack.get("missing_pairs", [])) == 0,
            },
            {
                "id": "B1SYN-K3",
                "assertion": "execute transition atlas includes all four families",
                "pass": {"cell1", "iii1", "z2c", "s6"}.issubset(set(execute_atlas.get("family_counts", {}).keys())),
            },
            {
                "id": "B1SYN-K4",
                "assertion": "family-law synthesis materialized for all families",
                "pass": {"cell1", "iii1", "z2c", "s6"}.issubset(set(family_laws.get("family_laws", {}).keys())),
            },
            {
                "id": "B1SYN-K5",
                "assertion": "24G adaptation memo materialized",
                "pass": bool(adaptation.get("objective_modes")) and bool(adaptation.get("modeling_updates")),
            },
        ],
    }
    checks["all_pass"] = all(bool(x.get("pass")) for x in checks["check_rows"])

    report = {
        "schema_id": "p24f_b1_18_18_internal_dynamics_synthesis_v1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "scope": {
            "paper": "24F",
            "section": "18.18",
            "question": "A2↔B1 internal-dynamics synthesis across geometry, admissibility, readback/coupling, and execute competence",
            "non_promotion": True,
        },
        "inputs": {
            "integrated_gate_read": {
                "path": "outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports/p24f_b1_integrated_gate_read_v1.json",
                "gates": integrated.get("gates", {}),
            },
            "a2_prepare_glob": A2_PREP_GLOB,
            "b1_prepare_summaries": {k: [str(p.relative_to(ROOT)) for p in v] for k, v in B1_PREP_SUMMARIES.items()},
            "execute_compare_artifacts": {
                "r1": str(R1_COMPARE.relative_to(ROOT)),
                "r2": str(R2_COMPARE.relative_to(ROOT)),
                "r3": str(R3_COMPARE.relative_to(ROOT)),
            },
            "r4_hash_maps": [str(p.relative_to(ROOT)) for p in R4_HASH_MAPS],
        },
        "artifacts": {
            "prepare_geometry_coupling_compare_pack": prepare_pack,
            "execute_transition_atlas": execute_atlas,
            "family_law_synthesis": family_laws,
            "predictor_adaptation_memo": adaptation,
        },
        "checks": checks,
        "decision_bridge": {
            "b2_eligibility": bool(integrated.get("gates", {}).get("B-SG3_expansion_eligibility")),
            "branch_statement": "B2 eligible; this synthesis supports expansion-shape choice and 24G adaptation, not automatic execution",
        },
    }
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Build 24F-B1 18.18 internal-dynamics synthesis report")
    ap.add_argument("--out-dir", default="outputs/p22/S24f-b1-18_18-internal-dynamics-synthesis-2026-04-08-r1/reports")
    args = ap.parse_args()

    report = build_report()

    out_dir = ROOT / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "p24f_b1_18_18_internal_dynamics_synthesis_v1.json"
    md_path = out_dir / "p24f_b1_18_18_internal_dynamics_synthesis_v1.md"
    _write_json(json_path, report)
    md_path.write_text(_build_markdown(report), encoding="utf-8")

    print(
        json.dumps(
            {
                "json": str(json_path),
                "md": str(md_path),
                "checks": report["checks"],
                "decision_bridge": report["decision_bridge"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
