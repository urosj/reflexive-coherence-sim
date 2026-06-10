#!/usr/bin/env python3
"""Compare 24F-A2 vs 24F-B1-R1 prepare-side geometry/pressure for cell1 lanes.

Scope:
- Family: cell1 only (R1 core)
- Comparator: A2 prepare (homeostat=domain) vs B1-R1 prepare (homeostat=off)
- Match key: (anchor, xi, z, rerun)
"""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

A2_GLOB = "outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json"
B1_SUMMARY_BY_ANCHOR = {
    "anchora": ROOT
    / "outputs/p22/S24f-b1-r1-cell1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    "anchorb": ROOT
    / "outputs/p22/S24f-b1-r1-cell1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    "anchorc": ROOT
    / "outputs/p22/S24f-b1-r1-cell1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
}

CASE_RE = re.compile(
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


def _safe_mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


def _mean_ignore_none(values: list[float | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return None
    return float(sum(vals) / len(vals))


def _delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return float(a - b)


def _rel_delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    denom = max(abs(float(b)), 1e-9)
    return float((float(a) - float(b)) / denom)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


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
    return RunFeatures(
        sample_count_core=sample_count_core,
        exec_eligible_count=exec_eligible_count,
        exec_eligible_fraction=exec_frac,
        first_exec_eligible_step=first_exec_step,
        packet_admissible_fraction=packet_adm,
        non_empty_prepare_hash=non_empty_prepare_hash,
        feature_values=feature_values,
    )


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


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default="outputs/p22/S24f-b1-r1-a2-prepare-geometry-compare-2026-04-08-r1")
    return ap.parse_args()


def _load_a2_cell1_runs() -> dict[tuple[str, str, str, int], RunFeatures]:
    out: dict[tuple[str, str, str, int], RunFeatures] = {}
    for summary_path in sorted(ROOT.glob(A2_GLOB)):
        summary = _load_json(summary_path)
        for case in summary.get("cases", []):
            name = str(case.get("name") or "")
            m = CASE_RE.match(name)
            if not m:
                continue
            if m.group("family") != "l1_cell1_baseline":
                continue
            anchor = m.group("anchor")
            xi = m.group("xi")
            z = m.group("z")
            rerun = int(m.group("r"))
            telemetry = Path(str(case.get("telemetry_path") or ""))
            if not telemetry.is_absolute():
                telemetry = (ROOT / telemetry).resolve()
            if not telemetry.exists():
                raise FileNotFoundError(f"Missing A2 telemetry: {telemetry}")
            out[(anchor, xi, z, rerun)] = _extract_run_features(telemetry)
    return out


def _load_b_runs() -> dict[tuple[str, str, str, int], RunFeatures]:
    out: dict[tuple[str, str, str, int], RunFeatures] = {}
    for anchor, path in B1_SUMMARY_BY_ANCHOR.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing B summary for {anchor}: {path}")
        summary = _load_json(path)
        for case in summary.get("cases", []):
            name = str(case.get("name") or "")
            m = CASE_RE.match(name)
            if not m:
                continue
            if m.group("family") != "l1_cell1_baseline":
                continue
            xi = m.group("xi")
            z = m.group("z")
            rerun = int(m.group("r"))
            telemetry = Path(str(case.get("telemetry_path") or ""))
            if not telemetry.is_absolute():
                telemetry = (ROOT / telemetry).resolve()
            if not telemetry.exists():
                raise FileNotFoundError(f"Missing B telemetry: {telemetry}")
            out[(anchor, xi, z, rerun)] = _extract_run_features(telemetry)
    return out


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    a2_runs = _load_a2_cell1_runs()
    b_runs = _load_b_runs()

    deltas_by_cell: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    missing_pairs: list[dict[str, Any]] = []
    for key, b in sorted(b_runs.items()):
        a2 = a2_runs.get(key)
        anchor, xi, z, rerun = key
        if a2 is None:
            missing_pairs.append({"anchor": anchor, "xi": xi, "z": z, "rerun": rerun, "reason": "missing_a2_match"})
            continue
        delta_values = {k: _delta(b.feature_values.get(k), a2.feature_values.get(k)) for k in FEATURE_KEYS if k.endswith("_mean") or k.endswith("_norm") or k in {"time_to_peak_fraction", "late_decay_ratio"}}
        rel_values = {k: _rel_delta(b.feature_values.get(k), a2.feature_values.get(k)) for k in MORPH_REL_KEYS + COUPLING_REL_KEYS + DYNAMICS_REL_KEYS}
        run_delta = {
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "rerun": rerun,
            "a2_non_empty": bool(a2.non_empty_prepare_hash),
            "b_non_empty": bool(b.non_empty_prepare_hash),
            "delta_exec_eligible_fraction": _delta(b.exec_eligible_fraction, a2.exec_eligible_fraction),
            "delta_packet_admissible_fraction": _delta(b.packet_admissible_fraction, a2.packet_admissible_fraction),
            "delta_first_exec_eligible_step": (
                None
                if (b.first_exec_eligible_step is None or a2.first_exec_eligible_step is None)
                else int(b.first_exec_eligible_step - a2.first_exec_eligible_step)
            ),
            "delta_feature_values": delta_values,
            "rel_feature_values": rel_values,
            "delta_reg_abs_values": {
                k: _delta(b.feature_values.get(k), a2.feature_values.get(k)) for k in REG_ABS_KEYS
            },
            "a2_feature_values": {k: a2.feature_values.get(k) for k in FEATURE_KEYS},
            "b_feature_values": {k: b.feature_values.get(k) for k in FEATURE_KEYS},
        }
        deltas_by_cell[(anchor, xi, z)].append(run_delta)

    per_cell_rows: list[dict[str, Any]] = []
    for (anchor, xi, z), rows in sorted(deltas_by_cell.items()):
        a2_non_empty = sum(1 for r in rows if r["a2_non_empty"])
        b_non_empty = sum(1 for r in rows if r["b_non_empty"])
        delta_non_empty = int(b_non_empty - a2_non_empty)

        delta_exec = _mean_ignore_none([r["delta_exec_eligible_fraction"] for r in rows])
        delta_packet = _mean_ignore_none([r["delta_packet_admissible_fraction"] for r in rows])
        delta_first = _mean_ignore_none([r["delta_first_exec_eligible_step"] for r in rows])

        agg_delta = {k: _mean_ignore_none([r["delta_feature_values"].get(k) for r in rows]) for k in FEATURE_KEYS if any(key in k for key in ["_mean", "_norm", "time_to_peak_fraction", "late_decay_ratio"])}
        agg_rel = {k: _mean_ignore_none([r["rel_feature_values"].get(k) for r in rows]) for k in MORPH_REL_KEYS + COUPLING_REL_KEYS + DYNAMICS_REL_KEYS}
        agg_reg = {k: _mean_ignore_none([r["delta_reg_abs_values"].get(k) for r in rows]) for k in REG_ABS_KEYS}

        morph_score = _mean_ignore_none([abs(agg_rel.get(k) or 0.0) for k in MORPH_REL_KEYS]) or 0.0
        coupling_score = _mean_ignore_none([abs(agg_rel.get(k) or 0.0) for k in COUPLING_REL_KEYS]) or 0.0
        dynamics_score = _mean_ignore_none([abs(agg_rel.get(k) or 0.0) for k in DYNAMICS_REL_KEYS]) or 0.0
        reg_score = _mean_ignore_none([abs(agg_reg.get(k) or 0.0) for k in REG_ABS_KEYS]) or 0.0

        cls = _classify_cell(delta_non_empty, morph_score, coupling_score, dynamics_score, reg_score)
        per_cell_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "rerun_count": len(rows),
                "a2_non_empty_count": a2_non_empty,
                "b_non_empty_count": b_non_empty,
                "delta_non_empty_count": delta_non_empty,
                "delta_exec_eligible_fraction_mean": delta_exec,
                "delta_packet_admissible_fraction_mean": delta_packet,
                "delta_first_exec_eligible_step_mean": delta_first,
                "delta_feature_values_mean": agg_delta,
                "delta_feature_values_rel_mean": agg_rel,
                "delta_reg_abs_mean": agg_reg,
                "support_shape_score": float(morph_score),
                "coupling_support_reorg_score": float(coupling_score),
                "prepare_dynamics_shift_score": float(dynamics_score),
                "regularization_shift_score": float(reg_score),
                "support_shape_label": _label_strength(float(morph_score)),
                "coupling_support_label": _label_strength(float(coupling_score)),
                "prepare_dynamics_label": _label_strength(float(dynamics_score)),
                "regularization_label": _label_strength(float(reg_score)),
                "decision_note": cls,
            }
        )

    by_anchor: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in per_cell_rows:
        by_anchor[str(row["anchor"])].append(row)

    anchor_summary: dict[str, Any] = {}
    for anchor, rows in sorted(by_anchor.items()):
        cls_counts: dict[str, int] = defaultdict(int)
        for r in rows:
            cls_counts[str(r["decision_note"])] += 1
        anchor_summary[anchor] = {
            "cell_count": len(rows),
            "decision_counts": dict(sorted(cls_counts.items())),
            "mean_support_shape_score": _mean_ignore_none([float(r["support_shape_score"]) for r in rows]),
            "mean_coupling_support_reorg_score": _mean_ignore_none([float(r["coupling_support_reorg_score"]) for r in rows]),
            "mean_prepare_dynamics_shift_score": _mean_ignore_none([float(r["prepare_dynamics_shift_score"]) for r in rows]),
            "mean_regularization_shift_score": _mean_ignore_none([float(r["regularization_shift_score"]) for r in rows]),
            "delta_non_empty_total": int(sum(int(r["delta_non_empty_count"]) for r in rows)),
        }

    checks = {
        "matched_pairs_count_54": len(per_cell_rows) == 27 and sum(int(r["rerun_count"]) for r in per_cell_rows) == 54,
        "missing_pairs_empty": len(missing_pairs) == 0,
        "anchors_present_3": set(anchor_summary.keys()) == {"anchora", "anchorb", "anchorc"},
    }
    checks["all_pass"] = all(checks.values())

    payload = {
        "schema_id": "p24f_b1_r1_a2_prepare_geometry_compare_v1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_b1_r1_prepare_geometry_compare",
            "question": "how does cell1 prepare geometry/pressure shift from A2(homeostat=domain) to B1-R1(homeostat=off) under matched lane keys",
            "non_promotion": True,
        },
        "inputs": {
            "a2_glob": A2_GLOB,
            "b_prepare_summaries": {k: str(v.relative_to(ROOT)) for k, v in B1_SUMMARY_BY_ANCHOR.items()},
        },
        "checks": checks,
        "missing_pairs": missing_pairs,
        "outputs": {
            "matched_lane_rows": len(per_cell_rows),
            "matched_run_pairs": sum(int(r["rerun_count"]) for r in per_cell_rows),
            "anchor_summary": anchor_summary,
            "per_cell_rows": per_cell_rows,
        },
        "interpretation_note": {
            "bounded": "prepare geometry/pressure comparison only; no execute/topology promotion",
            "readout_priority": ["delta_non_empty_count", "decision_note", "coupling_support_reorg_score", "support_shape_score"],
        },
    }

    json_path = reports / "p24f_b1_r1_a2_prepare_geometry_compare_v1.json"
    md_path = reports / "p24f_b1_r1_a2_prepare_geometry_compare_v1.md"
    _write_json(json_path, payload)

    md_lines = [
        "# 24F-B1 R1 A2 vs B Prepare Geometry Compare",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- checks.all_pass: `{checks['all_pass']}`",
        f"- matched lane rows: `{payload['outputs']['matched_lane_rows']}`",
        f"- matched run pairs: `{payload['outputs']['matched_run_pairs']}`",
        "",
        "## Anchor Summary",
        "",
    ]
    for anchor in ("anchora", "anchorb", "anchorc"):
        s = anchor_summary.get(anchor, {})
        md_lines.append(f"### {anchor}")
        md_lines.append(f"- decision_counts: `{json.dumps(s.get('decision_counts', {}), sort_keys=True)}`")
        md_lines.append(f"- mean_support_shape_score: `{s.get('mean_support_shape_score')}`")
        md_lines.append(f"- mean_coupling_support_reorg_score: `{s.get('mean_coupling_support_reorg_score')}`")
        md_lines.append(f"- mean_prepare_dynamics_shift_score: `{s.get('mean_prepare_dynamics_shift_score')}`")
        md_lines.append(f"- mean_regularization_shift_score: `{s.get('mean_regularization_shift_score')}`")
        md_lines.append(f"- delta_non_empty_total: `{s.get('delta_non_empty_total')}`")
        md_lines.append("")

    md_lines.extend(
        [
            "## Notes",
            "",
            "- Decision note classes: `geometry_reorganized_no_admissibility_shift`, `boundary_informative`, `regularization_dominant`, `null`.",
            "- Comparator is lane-key matched `(anchor,xi,z,rerun)` against A2 cell1 prepare lanes.",
            "",
        ]
    )
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    print(f"out_json={json_path}")
    print(f"out_md={md_path}")
    print(f"matched_lane_rows={payload['outputs']['matched_lane_rows']}")
    print(f"matched_run_pairs={payload['outputs']['matched_run_pairs']}")
    print(f"all_pass={checks['all_pass']}")


if __name__ == "__main__":
    main()

