#!/usr/bin/env python3
"""Build 24F 17.7A A1<->A2 prepare-side geometry/pressure delta map."""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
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

METRIC_KEYS_CORE = [
    "C_mass",
    "C_rms",
    "C_max",
    "Rg_C",
    "Aq_C",
    "p2r_C",
    "Hn_C",
]
METRIC_KEYS_KREG = [
    "detK_clamp_hit_frac",
    "detK_used_floor_frac",
    "eig_shift_rel_mean",
]
METRIC_KEYS_COUPLING = [
    "gradC_rms",
    "T_rb_rms",
    "rb_vs_grad",
]
METRIC_KEYS_ALL = METRIC_KEYS_CORE + METRIC_KEYS_KREG + METRIC_KEYS_COUPLING


@dataclass
class RunMetrics:
    sample_count_core: int
    exec_eligible_count: int
    exec_eligible_fraction: float
    first_exec_eligible_step: int | None
    packet_admissible_fraction: float | None
    non_empty_prepare_hash: bool
    metric_mean: dict[str, float | None]
    metric_final: dict[str, float | None]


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


def _extract_run_metrics(telemetry_path: Path) -> RunMetrics:
    core_count = 0
    exec_count = 0
    first_step: int | None = None
    packet_vals: list[float] = []
    non_empty_hash = False
    metric_series: dict[str, list[float]] = {k: [] for k in METRIC_KEYS_ALL}
    metric_final: dict[str, float | None] = {k: None for k in METRIC_KEYS_ALL}

    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                continue

            split_status = row.get("appendix_c_split_status")
            if split_status is not None:
                core_count += 1
                if split_status == "execution_eligible":
                    exec_count += 1
                    if first_step is None:
                        first_step = int(row.get("normal_form_step") or 0)
                    if str(row.get("appendix_c_split_prepare_hash") or "").strip():
                        non_empty_hash = True
                packet = row.get("appendix_c_action_packet_admissible")
                if packet is not None:
                    packet_vals.append(1.0 if bool(packet) else 0.0)

                for key in METRIC_KEYS_CORE:
                    val = row.get(key)
                    if val is not None:
                        v = float(val)
                        metric_series[key].append(v)
                        metric_final[key] = v

            for key in METRIC_KEYS_KREG + METRIC_KEYS_COUPLING:
                val = row.get(key)
                if val is not None:
                    v = float(val)
                    metric_series[key].append(v)
                    metric_final[key] = v

    exec_frac = float(exec_count / core_count) if core_count > 0 else 0.0
    packet_frac = _safe_mean(packet_vals)
    metric_mean = {k: _safe_mean(v) for k, v in metric_series.items()}
    return RunMetrics(
        sample_count_core=core_count,
        exec_eligible_count=exec_count,
        exec_eligible_fraction=exec_frac,
        first_exec_eligible_step=first_step,
        packet_admissible_fraction=packet_frac,
        non_empty_prepare_hash=non_empty_hash,
        metric_mean=metric_mean,
        metric_final=metric_final,
    )


def _load_summary(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _classify_decision(
    delta_metrics_mean: dict[str, float | None],
    delta_exec_frac: float | None,
    delta_non_empty_count: int,
) -> str:
    reg_keys = ["detK_clamp_hit_frac", "detK_used_floor_frac", "eig_shift_rel_mean"]
    morph_keys = ["Aq_C", "Hn_C", "p2r_C", "Rg_C"]
    reg_score = sum(abs(delta_metrics_mean.get(k) or 0.0) for k in reg_keys)
    morph_score = sum(abs(delta_metrics_mean.get(k) or 0.0) for k in morph_keys)
    exec_shift = abs(delta_exec_frac or 0.0)

    if reg_score > 0.02 and reg_score >= 1.5 * max(morph_score, 1e-9) and exec_shift < 0.02 and delta_non_empty_count == 0:
        return "regularization_dominant"
    if delta_non_empty_count != 0 or exec_shift >= 0.02 or morph_score >= 0.03:
        return "boundary_informative"
    return "null"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-root",
        default="outputs/p22/S24f-a2-a1-prepare-delta-2026-04-06-r1",
        help="Output root for delta-map artifacts.",
    )
    args = ap.parse_args()

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    # 1) Load A1 matched-anchor baselines (single baseline cell per anchor/family/rerun).
    a1_runs: dict[tuple[str, str, int], RunMetrics] = {}
    for key, summary_path in A1_SUMMARY_PATHS.items():
        summary = _load_summary(summary_path)
        for case in summary.get("cases", []):
            name = str(case.get("name") or "")
            m = A1_NAME_RE.match(name)
            if not m:
                continue
            da = m.group("da")
            slope = m.group("s")
            anchor = ANCHOR_MAP.get((da, slope))
            if anchor is None:
                continue
            family = m.group("family")
            rerun = int(m.group("r"))
            telemetry = Path(str(case.get("telemetry_path") or ""))
            if not telemetry.is_absolute():
                telemetry = (ROOT / telemetry).resolve()
            if not telemetry.exists():
                raise FileNotFoundError(f"Missing telemetry: {telemetry}")
            a1_runs[(anchor, family, rerun)] = _extract_run_metrics(telemetry)

    # 2) Load all A2 runs.
    a2_prepare_summaries = sorted(
        ROOT.glob("outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json")
    )
    a2_runs: dict[tuple[str, str, str, str, int], RunMetrics] = {}
    for summary_path in a2_prepare_summaries:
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
            a2_runs[(anchor, xi, z, family, rerun)] = _extract_run_metrics(telemetry)

    # 3) Aggregate paired deltas per (anchor,xi,z,family) across reruns.
    grouped: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for (anchor, xi, z, family, rerun), a2m in a2_runs.items():
        a1m = a1_runs.get((anchor, family, rerun))
        if a1m is None:
            continue
        run_delta = {
            "rerun": rerun,
            "a2_non_empty": bool(a2m.non_empty_prepare_hash),
            "a1_non_empty": bool(a1m.non_empty_prepare_hash),
            "delta_exec_eligible_fraction": _delta(a2m.exec_eligible_fraction, a1m.exec_eligible_fraction),
            "delta_packet_admissible_fraction": _delta(a2m.packet_admissible_fraction, a1m.packet_admissible_fraction),
            "delta_first_exec_step": (
                None
                if (a2m.first_exec_eligible_step is None or a1m.first_exec_eligible_step is None)
                else int(a2m.first_exec_eligible_step - a1m.first_exec_eligible_step)
            ),
            "delta_metric_mean": {k: _delta(a2m.metric_mean.get(k), a1m.metric_mean.get(k)) for k in METRIC_KEYS_ALL},
            "a2_metric_mean": dict(a2m.metric_mean),
            "a1_metric_mean": dict(a1m.metric_mean),
        }
        grouped[(anchor, xi, z, family)].append(run_delta)

    per_cell_family: list[dict[str, Any]] = []
    for (anchor, xi, z, family), deltas in sorted(grouped.items()):
        a2_non_empty_count = sum(1 for d in deltas if d["a2_non_empty"])
        a1_non_empty_count = sum(1 for d in deltas if d["a1_non_empty"])
        delta_non_empty_count = int(a2_non_empty_count - a1_non_empty_count)
        delta_exec_frac_vals = [d["delta_exec_eligible_fraction"] for d in deltas]
        delta_exec_frac = _mean_ignore_none(delta_exec_frac_vals)
        delta_packet_frac = _mean_ignore_none([d["delta_packet_admissible_fraction"] for d in deltas])
        delta_first_exec_step = _mean_ignore_none([d["delta_first_exec_step"] for d in deltas])
        delta_metrics_mean = {
            k: _mean_ignore_none([d["delta_metric_mean"].get(k) for d in deltas]) for k in METRIC_KEYS_ALL
        }
        decision = _classify_decision(
            delta_metrics_mean=delta_metrics_mean,
            delta_exec_frac=delta_exec_frac,
            delta_non_empty_count=delta_non_empty_count,
        )
        per_cell_family.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "family_id": family,
                "family_label": FAMILY_LABEL.get(family, family),
                "reruns": len(deltas),
                "a1_non_empty_count": a1_non_empty_count,
                "a2_non_empty_count": a2_non_empty_count,
                "delta_non_empty_count": delta_non_empty_count,
                "delta_exec_eligible_fraction_mean": delta_exec_frac,
                "delta_packet_admissible_fraction_mean": delta_packet_frac,
                "delta_first_exec_step_mean": delta_first_exec_step,
                "delta_metric_mean": delta_metrics_mean,
                "decision_note": decision,
            }
        )

    # 4) Anchor/family summary table.
    by_anchor_family: dict[tuple[str, str], dict[str, Any]] = defaultdict(
        lambda: {"cells": 0, "a1_non_empty": 0, "a2_non_empty": 0, "decision_counts": defaultdict(int)}
    )
    for row in per_cell_family:
        k = (row["anchor"], row["family_label"])
        by_anchor_family[k]["cells"] += 1
        by_anchor_family[k]["a1_non_empty"] += int(row["a1_non_empty_count"])
        by_anchor_family[k]["a2_non_empty"] += int(row["a2_non_empty_count"])
        by_anchor_family[k]["decision_counts"][row["decision_note"]] += 1

    summary_rows = []
    for (anchor, family), vals in sorted(by_anchor_family.items()):
        summary_rows.append(
            {
                "anchor": anchor,
                "family": family,
                "cells": vals["cells"],
                "a1_non_empty_total": vals["a1_non_empty"],
                "a2_non_empty_total": vals["a2_non_empty"],
                "delta_non_empty_total": vals["a2_non_empty"] - vals["a1_non_empty"],
                "decision_counts": dict(vals["decision_counts"]),
            }
        )

    payload = {
        "schema_id": "p24f_a2_a1_prepare_delta_map_v1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "inputs": {
            "a1_summary_paths": {k: str(v) for k, v in A1_SUMMARY_PATHS.items()},
            "a2_prepare_root_glob": "outputs/p22/S24f-a2-prepare-*-1000steps-2026-04-04-r1/reports/p22_j7_custom_family_source_summary_v1.json",
            "anchors": ANCHOR_TO_A1,
        },
        "totals": {
            "a1_baseline_runs_loaded": len(a1_runs),
            "a2_runs_loaded": len(a2_runs),
            "paired_run_deltas": sum(len(v) for v in grouped.values()),
            "paired_cell_family_rows": len(per_cell_family),
        },
        "metric_sets": {
            "morphology": METRIC_KEYS_CORE,
            "regularization": METRIC_KEYS_KREG,
            "coupling_activity": METRIC_KEYS_COUPLING,
        },
        "heuristic_decision_rule": {
            "regularization_dominant": "reg_score>0.02 and reg_score>=1.5*morph_score and |delta_exec_frac|<0.02 and delta_non_empty_count==0",
            "boundary_informative": "delta_non_empty_count!=0 or |delta_exec_frac|>=0.02 or morph_score>=0.03",
            "null": "otherwise",
        },
        "summary_by_anchor_family": summary_rows,
        "per_cell_family": per_cell_family,
    }

    out_json = reports / "p24f_a2_a1_prepare_delta_map_v1.json"
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Short markdown companion.
    lines = []
    lines.append("# 24F A1<->A2 Prepare Delta Map (v1)")
    lines.append("")
    lines.append(f"- generated_at_utc: `{payload['generated_at_utc']}`")
    lines.append(
        f"- totals: paired_run_deltas=`{payload['totals']['paired_run_deltas']}`, paired_cell_family_rows=`{payload['totals']['paired_cell_family_rows']}`"
    )
    lines.append("")
    lines.append("## Summary By Anchor/Family")
    lines.append("")
    lines.append("| Anchor | Family | Cells | A1 Non-Empty | A2 Non-Empty | Delta | Decision Counts |")
    lines.append("|---|---:|---:|---:|---:|---:|---|")
    for row in summary_rows:
        lines.append(
            f"| `{row['anchor']}` | `{row['family']}` | {row['cells']} | {row['a1_non_empty_total']} | {row['a2_non_empty_total']} | {row['delta_non_empty_total']} | `{row['decision_counts']}` |"
        )
    lines.append("")
    lines.append("## Notes")
    lines.append("- This map is prepare/admissibility + geometry/pressure companion evidence only.")
    lines.append("- No topology or promotion inference is authorized from this artifact alone.")
    out_md = reports / "p24f_a2_a1_prepare_delta_map_v1.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"out_json={out_json}")
    print(f"out_md={out_md}")
    print(f"paired_rows={payload['totals']['paired_cell_family_rows']}")


if __name__ == "__main__":
    main()
