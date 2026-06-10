from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import statistics
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from p28_compute_flux_curvature_experience import build_report, write_summary  # noqa: E402


DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step7_retrospective_comparison_summary_v1.json"

LANDSCAPES = {
    "a10_positive": ROOT / "configs/landscapes/p26g-family-a10-basin-ecology-routeb-positive-v1.json",
    "a9_positive": ROOT / "configs/landscapes/p26g-family-a9-counterpart-buffered-relief-routeb-positive-v1.json",
    "a10_holdout": ROOT / "configs/landscapes/p26g-family-a-routeb-stabilized-holdout-v1.json",
    "control_30ac": ROOT / "configs/landscapes/p26g-family-a10-pressure-lobe-circularized-cell1-control-30ac-v1.json",
    "control_30w": ROOT / "configs/landscapes/p26g-family-a10-membrane-only-cell0-control-30w-v1.json",
    "control_30p": ROOT / "configs/landscapes/p26g-family-a10-distributed-identity-gradient-cell1-control-30p-v1.json",
    "b8_stable": ROOT / "configs/landscapes/p26g-step33b8-subthreshold-cell3-loop-channels-control-v1.json",
    "b10_stable": ROOT / "configs/landscapes/p26g-step33b10-subthreshold-cell4-hub-branches-control-v1.json",
    "b17_transit": ROOT / "configs/landscapes/p26g-step33b17-serial-east-south-bias-cell3-control-v1.json",
    "b21_transit": ROOT / "configs/landscapes/p26g-step33b21-hub-pressure-rectifier-cell4-control-v1.json",
    "cell_1_stable": ROOT / "configs/landscapes/cell-1-stable.json",
    "cell_2_stable": ROOT / "configs/landscapes/cell-2-stable.json",
    "cell_3_stable": ROOT / "configs/landscapes/cell-3-stable.json",
    "cell_4_stable": ROOT / "configs/landscapes/cell-4-stable.json",
    "cell_3_stable_withtransit": ROOT / "configs/landscapes/cell-3-stable-withtransit.json",
    "cell_4_stable_withtransit": ROOT / "configs/landscapes/cell-4-stable-withtransit.json",
}


TARGETS: list[dict[str, Any]] = [
    {
        "group_id": "stable_control_30ac_screen",
        "comparison_role": "stable_control",
        "campaign_root": ROOT / "outputs/p26/p26g-step30ac-pressure-lobe-circularized-screen-v1",
        "landscape_key": "control_30ac",
    },
    {
        "group_id": "leaky_control_30w_screen",
        "comparison_role": "leaky_control",
        "campaign_root": ROOT / "outputs/p26/p26g-step30w-membrane-only-cell0-screen-v1",
        "landscape_key": "control_30w",
    },
    {
        "group_id": "leaky_control_30p_screen",
        "comparison_role": "leaky_control",
        "campaign_root": ROOT / "outputs/p26/p26g-step30p-distributed-identity-gradient-screen-v1",
        "landscape_key": "control_30p",
    },
    {
        "group_id": "a9_positive_screen",
        "comparison_role": "pre_a10_positive",
        "campaign_root": ROOT / "outputs/p26/p26g-family-a9-counterpart-buffered-relief-positive-robustness-screen-v1",
        "landscape_key": "a9_positive",
    },
    {
        "group_id": "step30_full_a10_panel",
        "comparison_role": "full_panel",
        "campaign_root": ROOT / "outputs/p26/p26g-step30-full-a10-control30ac-p20-robustness-v1",
        "landscape_by_lane": {
            "control": "control_30ac",
            "positive": "a10_positive",
            "holdout": "a10_holdout",
        },
    },
    {
        "group_id": "b8_stable_cell3_screen",
        "comparison_role": "stable_transit_baseline",
        "campaign_root": ROOT / "outputs/p26/p26g-step33b8-subthreshold-cell3-loop-channels-control-screen-v1",
        "landscape_key": "b8_stable",
    },
    {
        "group_id": "b10_stable_cell4_screen",
        "comparison_role": "stable_transit_baseline",
        "campaign_root": ROOT / "outputs/p26/p26g-step33b10-subthreshold-cell4-hub-branches-control-screen-v1",
        "landscape_key": "b10_stable",
    },
    {
        "group_id": "b17_transit_cell3_probe",
        "comparison_role": "transit_probe",
        "campaign_root": ROOT / "outputs/p26/p26g-step33b17-serial-east-south-bias-cell3-transport-probe-v1",
        "landscape_key": "b17_transit",
    },
    {
        "group_id": "b21_transit_cell4_probe",
        "comparison_role": "transit_probe",
        "campaign_root": ROOT / "outputs/p26/p26g-step33b21-hub-pressure-rectifier-cell4-transport-probe-v1",
        "landscape_key": "b21_transit",
    },
    {
        "group_id": "p26h_stage_a_envelope_matrix",
        "comparison_role": "envelope_matrix",
        "campaign_root": ROOT / "outputs/p26/p26h-stage-a-envelope-matrix-v2",
        "landscape_by_prefix": True,
    },
    {
        "group_id": "p26h_stage_b_envelope_replicate",
        "comparison_role": "envelope_replicate",
        "campaign_root": ROOT / "outputs/p26/p26h-stage-b-envelope-replicate-v1",
        "landscape_by_prefix": True,
    },
]


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _slug(text: str) -> str:
    allowed = []
    for ch in text:
        if ch.isalnum() or ch in ("-", "_"):
            allowed.append(ch)
        else:
            allowed.append("_")
    return "".join(allowed).strip("_")


def _run_id(field_dump: Path) -> str:
    return field_dump.parent.parent.name


def _lane_from_run_id(run_id: str) -> str:
    for lane in ("control", "positive", "holdout"):
        if lane in run_id:
            return lane
    return "unknown"


def _p26h_prefix(run_id: str) -> str:
    return run_id.split("__", 1)[0]


def _landscape_for(target: dict[str, Any], field_dump: Path) -> Path:
    run_id = _run_id(field_dump)
    if "landscape_key" in target:
        return LANDSCAPES[target["landscape_key"]]
    if target.get("landscape_by_prefix"):
        key = _p26h_prefix(run_id)
        if key not in LANDSCAPES:
            raise ValueError(f"no P26H landscape mapping for prefix {key!r}")
        return LANDSCAPES[key]
    lane = _lane_from_run_id(run_id)
    lane_map = target.get("landscape_by_lane") or {}
    if lane not in lane_map:
        raise ValueError(f"no lane landscape mapping for {run_id!r}")
    return LANDSCAPES[lane_map[lane]]


def _iter_jobs() -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for target in TARGETS:
        root = target["campaign_root"]
        if not root.exists():
            continue
        for field_dump in sorted(root.glob("**/*.fields.npz")):
            run_id = _run_id(field_dump)
            jobs.append(
                {
                    "target": target,
                    "field_dump": field_dump,
                    "landscape": _landscape_for(target, field_dump),
                    "run_id": run_id,
                }
            )
    return jobs


def _whole(report: dict[str, Any]) -> dict[str, Any]:
    for region in report["regions"]:
        if region["region_id"] == "whole_field":
            return region
    return report["regions"][0]


def _region_null_delta(region: dict[str, Any]) -> float | None:
    if region.get("mask_source") == "whole_field":
        return None
    nulls = region.get("null_mask_results") or []
    if not nulls:
        return None
    null = nulls[0]
    if null.get("status") != "pass" or null.get("alignment_mean") is None:
        return None
    return float(region["alignment_mean"]) - float(null["alignment_mean"])


def _row(report: dict[str, Any], group_id: str, comparison_role: str, report_path: Path) -> dict[str, Any]:
    whole = _whole(report)
    regions = report["regions"]
    deltas = [
        abs(delta)
        for region in regions
        for delta in [_region_null_delta(region)]
        if delta is not None and math.isfinite(delta)
    ]
    resolution_counts = Counter(region["resolution_label"] for region in regions)
    lane = report["source_run"]["lane_id"]
    if lane == "unknown":
        lane = _lane_from_run_id(report["source_run"]["run_id"])
    return {
        "group_id": group_id,
        "comparison_role": comparison_role,
        "run_id": report["source_run"]["run_id"],
        "lane_id": lane,
        "seed": report["source_run"]["seed"],
        "perturbation": report["source_run"]["perturbation"],
        "campaign_ref": report["source_run"]["campaign_ref"],
        "landscape_ref": report["source_landscape"]["landscape_ref"],
        "report_ref": _rel(report_path),
        "whole_alignment_mean": whole["alignment_mean"],
        "whole_tension_fraction": whole["tension_fraction"],
        "whole_persistence_fraction": whole["persistence_fraction"],
        "whole_use_integral": whole["use_integral"],
        "whole_occupancy_integral": whole["occupancy_integral"],
        "max_region_tension_fraction": max(float(region["tension_fraction"]) for region in regions),
        "min_region_persistence_fraction": min(float(region["persistence_fraction"]) for region in regions),
        "mean_abs_region_null_alignment_delta": statistics.fmean(deltas) if deltas else None,
        "region_count": len(regions),
        "resolution_counts": dict(resolution_counts),
        "hessian_stability_status": report["analysis_provenance"]["hessian_stability_status"],
        "emitted_layers": [
            key
            for key, value in report["metric_layers"].items()
            if value["status"] == "emitted"
        ],
        "field_interval": report["runtime_envelope"]["field_interval"],
        "field_downsample": report["runtime_envelope"]["field_downsample"],
    }


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _group_summaries(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_group: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_group[row["group_id"]].append(row)
    out: dict[str, Any] = {}
    for group_id, group_rows in sorted(by_group.items()):
        out[group_id] = {
            "n": len(group_rows),
            "comparison_role": group_rows[0]["comparison_role"],
            "lane_counts": dict(Counter(row["lane_id"] for row in group_rows)),
            "whole_alignment_mean": _stats([row["whole_alignment_mean"] for row in group_rows]),
            "whole_tension_fraction": _stats([row["whole_tension_fraction"] for row in group_rows]),
            "whole_persistence_fraction": _stats([row["whole_persistence_fraction"] for row in group_rows]),
            "whole_use_integral": _stats([row["whole_use_integral"] for row in group_rows]),
            "whole_occupancy_integral": _stats([row["whole_occupancy_integral"] for row in group_rows]),
            "mean_abs_region_null_alignment_delta": _stats(
                [row["mean_abs_region_null_alignment_delta"] for row in group_rows]
            ),
            "hessian_stability_counts": dict(Counter(row["hessian_stability_status"] for row in group_rows)),
            "field_interval_counts": dict(Counter(str(row["field_interval"]) for row in group_rows)),
            "under_resolved_region_count": _stats(
                [row["resolution_counts"].get("under_resolved", 0) for row in group_rows]
            ),
        }
    return out


def _subset(rows: list[dict[str, Any]], *, group: str | None = None, lane: str | None = None) -> list[dict[str, Any]]:
    out = rows
    if group is not None:
        out = [row for row in out if row["group_id"] == group]
    if lane is not None:
        out = [row for row in out if row["lane_id"] == lane]
    return out


def _mean(rows: list[dict[str, Any]], key: str) -> float | None:
    xs = [row[key] for row in rows if row.get(key) is not None]
    return statistics.fmean(float(x) for x in xs) if xs else None


def _comparison(name: str, left: list[dict[str, Any]], right: list[dict[str, Any]], left_label: str, right_label: str) -> dict[str, Any]:
    metrics = {}
    for key in ("whole_alignment_mean", "whole_tension_fraction", "whole_persistence_fraction", "mean_abs_region_null_alignment_delta"):
        lval = _mean(left, key)
        rval = _mean(right, key)
        metrics[key] = {
            left_label: lval,
            right_label: rval,
            "delta_left_minus_right": None if lval is None or rval is None else lval - rval,
        }
    return {
        "comparison_id": name,
        "left_label": left_label,
        "right_label": right_label,
        "left_n": len(left),
        "right_n": len(right),
        "metrics": metrics,
    }


def _comparisons(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    leaky = _subset(rows, group="leaky_control_30w_screen") + _subset(rows, group="leaky_control_30p_screen")
    p26h_transit = [
        row
        for row in _subset(rows, group="p26h_stage_a_envelope_matrix") + _subset(rows, group="p26h_stage_b_envelope_replicate")
        if "withtransit" in row["run_id"]
    ]
    p26h_stable_nontransit = [
        row
        for row in _subset(rows, group="p26h_stage_a_envelope_matrix") + _subset(rows, group="p26h_stage_b_envelope_replicate")
        if "withtransit" not in row["run_id"]
    ]
    return [
        _comparison(
            "stable_30ac_vs_leaky_30w30p",
            _subset(rows, group="stable_control_30ac_screen"),
            leaky,
            "stable_30ac",
            "leaky_30w30p",
        ),
        _comparison(
            "step30_a10_positive_vs_holdout",
            _subset(rows, group="step30_full_a10_panel", lane="positive"),
            _subset(rows, group="step30_full_a10_panel", lane="holdout"),
            "a10_positive",
            "holdout",
        ),
        _comparison(
            "step30_a10_positive_vs_control30ac",
            _subset(rows, group="step30_full_a10_panel", lane="positive"),
            _subset(rows, group="step30_full_a10_panel", lane="control"),
            "a10_positive",
            "control30ac",
        ),
        _comparison(
            "a10_positive_vs_a9_positive",
            _subset(rows, group="step30_full_a10_panel", lane="positive"),
            _subset(rows, group="a9_positive_screen"),
            "a10_positive",
            "a9_positive",
        ),
        _comparison(
            "b17b21_transit_probe_vs_b8b10_stable_screens",
            _subset(rows, group="b17_transit_cell3_probe") + _subset(rows, group="b21_transit_cell4_probe"),
            _subset(rows, group="b8_stable_cell3_screen") + _subset(rows, group="b10_stable_cell4_screen"),
            "b17b21_transit",
            "b8b10_stable",
        ),
        _comparison(
            "p26h_withtransit_vs_stable_nontransit",
            p26h_transit,
            p26h_stable_nontransit,
            "p26h_withtransit",
            "p26h_stable_nontransit",
        ),
    ]


def _breakdowns(rows: list[dict[str, Any]]) -> dict[str, Any]:
    step30 = _subset(rows, group="step30_full_a10_panel")
    p26h = _subset(rows, group="p26h_stage_a_envelope_matrix") + _subset(rows, group="p26h_stage_b_envelope_replicate")

    by_step30_lane: dict[str, Any] = {}
    for lane in sorted({row["lane_id"] for row in step30}):
        lane_rows = [row for row in step30 if row["lane_id"] == lane]
        by_step30_lane[lane] = {
            "n": len(lane_rows),
            "whole_alignment_mean": _stats([row["whole_alignment_mean"] for row in lane_rows]),
            "whole_tension_fraction": _stats([row["whole_tension_fraction"] for row in lane_rows]),
            "whole_persistence_fraction": _stats([row["whole_persistence_fraction"] for row in lane_rows]),
            "whole_use_integral": _stats([row["whole_use_integral"] for row in lane_rows]),
            "whole_occupancy_integral": _stats([row["whole_occupancy_integral"] for row in lane_rows]),
            "mean_abs_region_null_alignment_delta": _stats(
                [row["mean_abs_region_null_alignment_delta"] for row in lane_rows]
            ),
        }

    by_p26h_family: dict[str, Any] = {}
    by_p26h_envelope: dict[str, Any] = {}
    for family in sorted({_p26h_prefix(row["run_id"]) for row in p26h if "__" in row["run_id"]}):
        family_rows = [row for row in p26h if row["run_id"].startswith(family + "__")]
        by_p26h_family[family] = {
            "n": len(family_rows),
            "whole_alignment_mean": _stats([row["whole_alignment_mean"] for row in family_rows]),
            "whole_tension_fraction": _stats([row["whole_tension_fraction"] for row in family_rows]),
            "whole_persistence_fraction": _stats([row["whole_persistence_fraction"] for row in family_rows]),
            "mean_abs_region_null_alignment_delta": _stats(
                [row["mean_abs_region_null_alignment_delta"] for row in family_rows]
            ),
        }
    for row in p26h:
        parts = row["run_id"].split("__")
        if len(parts) < 2:
            continue
        envelope = parts[1]
        by_p26h_envelope.setdefault(envelope, []).append(row)
    by_p26h_envelope = {
        envelope: {
            "n": len(envelope_rows),
            "whole_alignment_mean": _stats([row["whole_alignment_mean"] for row in envelope_rows]),
            "whole_tension_fraction": _stats([row["whole_tension_fraction"] for row in envelope_rows]),
            "whole_persistence_fraction": _stats([row["whole_persistence_fraction"] for row in envelope_rows]),
        }
        for envelope, envelope_rows in sorted(by_p26h_envelope.items())
    }
    return {
        "step30_full_by_lane": by_step30_lane,
        "p26h_by_family": by_p26h_family,
        "p26h_by_envelope": by_p26h_envelope,
    }


def _result_interpretation(rows: list[dict[str, Any]], comparisons: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {item["comparison_id"]: item for item in comparisons}
    stable_leaky = by_id["stable_30ac_vs_leaky_30w30p"]["metrics"]
    positive_holdout = by_id["step30_a10_positive_vs_holdout"]["metrics"]
    a10_a9 = by_id["a10_positive_vs_a9_positive"]["metrics"]
    transit = by_id["b17b21_transit_probe_vs_b8b10_stable_screens"]["metrics"]
    p26h = by_id["p26h_withtransit_vs_stable_nontransit"]["metrics"]
    cell1_p26h = [
        row
        for row in rows
        if row["group_id"] in {"p26h_stage_a_envelope_matrix", "p26h_stage_b_envelope_replicate"}
        and row["run_id"].startswith("cell_1_stable__")
    ]

    def cell1_envelope_mean(envelope: str, key: str) -> float | None:
        selected = [row for row in cell1_p26h if f"__{envelope}__" in row["run_id"]]
        return _mean(selected, key)

    return [
        {
            "finding_id": "whole_field_l0_does_not_detect_leaky_control_failure",
            "evidence": {
                "stable_30ac_mean_alignment": stable_leaky["whole_alignment_mean"]["stable_30ac"],
                "leaky_30w30p_mean_alignment": stable_leaky["whole_alignment_mean"]["leaky_30w30p"],
                "stable_30ac_mean_tension": stable_leaky["whole_tension_fraction"]["stable_30ac"],
                "leaky_30w30p_mean_tension": stable_leaky["whole_tension_fraction"]["leaky_30w30p"],
                "stable_30ac_mean_persistence": stable_leaky["whole_persistence_fraction"]["stable_30ac"],
                "leaky_30w30p_mean_persistence": stable_leaky["whole_persistence_fraction"]["leaky_30w30p"],
            },
            "verdict": "non_discriminating_for_stable_vs_leaky_controls_at_whole_field_L0",
            "interpretation": (
                "Whole-field L0 compatible alignment remains high for both stable and known-leaky controls. "
                "Leakage is therefore not captured by this coarse alignment surface; it needs detector/event readback, "
                "regional localization, or higher-resolution/higher-layer diagnostics."
            ),
        },
        {
            "finding_id": "a10_positive_is_engaged_under_tension_relative_to_control_and_holdout",
            "evidence": {
                "a10_positive_mean_alignment": positive_holdout["whole_alignment_mean"]["a10_positive"],
                "holdout_mean_alignment": positive_holdout["whole_alignment_mean"]["holdout"],
                "a10_positive_mean_tension": positive_holdout["whole_tension_fraction"]["a10_positive"],
                "holdout_mean_tension": positive_holdout["whole_tension_fraction"]["holdout"],
                "a10_positive_mean_region_null_delta": positive_holdout["mean_abs_region_null_alignment_delta"]["a10_positive"],
                "holdout_mean_region_null_delta": positive_holdout["mean_abs_region_null_alignment_delta"]["holdout"],
            },
            "verdict": "discriminates_active_positive_lane_as_high_use_high_tension",
            "interpretation": (
                "The A10 positive lane is not the most relaxed/compatible geometry under L0. It is the active lane: "
                "much higher use, tension, and region-vs-null contrast than holdout/control. This matches the idea that "
                "event-bearing positive geometry is engaged, not merely stable."
            ),
        },
        {
            "finding_id": "a10_positive_is_more_region_specific_but_more_tense_than_a9",
            "evidence": {
                "a10_positive_mean_tension": a10_a9["whole_tension_fraction"]["a10_positive"],
                "a9_positive_mean_tension": a10_a9["whole_tension_fraction"]["a9_positive"],
                "a10_positive_mean_region_null_delta": a10_a9["mean_abs_region_null_alignment_delta"]["a10_positive"],
                "a9_positive_mean_region_null_delta": a10_a9["mean_abs_region_null_alignment_delta"]["a9_positive"],
            },
            "verdict": "a10_improves_region_specific_engagement_not_relaxed_alignment",
            "interpretation": (
                "A10's P26G success should not be read as lower flux tension. The Step-7 surface shows stronger "
                "region-specific engagement than A9, while retaining more whole-field tension. This is consistent with "
                "A10 being a tuned event-support geometry rather than a purely dissipative stable cell."
            ),
        },
        {
            "finding_id": "b17_b21_transport_probe_not_separated_from_b8_b10_by_whole_field_L0",
            "evidence": {
                "b17b21_mean_alignment": transit["whole_alignment_mean"]["b17b21_transit"],
                "b8b10_mean_alignment": transit["whole_alignment_mean"]["b8b10_stable"],
                "b17b21_mean_tension": transit["whole_tension_fraction"]["b17b21_transit"],
                "b8b10_mean_tension": transit["whole_tension_fraction"]["b8b10_stable"],
            },
            "verdict": "non_discriminating_for_transit_at_whole_field_L0",
            "interpretation": (
                "Transport-bearing B17/B21 probes remain globally stable and compatible by L0. The current 128x128 "
                "readback also marks multiple route components under-resolved, so channel-level transit claims remain blocked."
            ),
        },
        {
            "finding_id": "p26h_withtransit_has_stronger_region_null_contrast_than_nontransit",
            "evidence": {
                "withtransit_mean_region_null_delta": p26h["mean_abs_region_null_alignment_delta"]["p26h_withtransit"],
                "nontransit_mean_region_null_delta": p26h["mean_abs_region_null_alignment_delta"]["p26h_stable_nontransit"],
                "withtransit_mean_tension": p26h["whole_tension_fraction"]["p26h_withtransit"],
                "nontransit_mean_tension": p26h["whole_tension_fraction"]["p26h_stable_nontransit"],
            },
            "verdict": "weak_region_specific_signal_for_transit_families",
            "interpretation": (
                "Across P26H, with-transit families show stronger region-vs-null contrast, but whole-field persistence "
                "does not cleanly improve. This is useful as a diagnostic lead, not as a transport claim."
            ),
        },
        {
            "finding_id": "p26h_runtime_envelope_strongly_changes_flux_alignment",
            "evidence": {
                "cell_1_E0_baseline_mean_alignment": cell1_envelope_mean(
                    "E0_p26g_fixed_baseline",
                    "whole_alignment_mean",
                ),
                "cell_1_E0_baseline_mean_tension": cell1_envelope_mean(
                    "E0_p26g_fixed_baseline",
                    "whole_tension_fraction",
                ),
                "cell_1_E1_p21e_adaptive_i3_mean_alignment": cell1_envelope_mean(
                    "E1_p21e_dt_drop_adaptive_homeostat_i3",
                    "whole_alignment_mean",
                ),
                "cell_1_E1_p21e_adaptive_i3_mean_tension": cell1_envelope_mean(
                    "E1_p21e_dt_drop_adaptive_homeostat_i3",
                    "whole_tension_fraction",
                ),
                "cell_1_E2_adaptive_i3_homeostat_off_mean_alignment": cell1_envelope_mean(
                    "E2_adaptive_i3_homeostat_off",
                    "whole_alignment_mean",
                ),
                "cell_1_E2_adaptive_i3_homeostat_off_mean_tension": cell1_envelope_mean(
                    "E2_adaptive_i3_homeostat_off",
                    "whole_tension_fraction",
                ),
            },
            "verdict": "runtime_envelope_is_a_major_flux_curvature_alignment_driver",
            "interpretation": (
                "P26H envelope changes reshape the L0 alignment/tension surface more strongly than several source-family "
                "contrasts. For cell_1_stable, the P21E-style adaptive/homeostatic envelope sharply lowers compatible "
                "alignment and increases tension relative to fixed baseline. This is a runtime-pressure finding, not a new "
                "event claim: it says the same geometry is used differently by the flux under different envelopes."
            ),
        },
        {
            "finding_id": "hessian_layers_blocked_on_all_real_retrospective_runs",
            "evidence": {
                "run_count": len(rows),
                "hessian_status_counts": dict(Counter(row["hessian_stability_status"] for row in rows)),
            },
            "verdict": "L1_L2_unavailable_for_step7_real_runs",
            "interpretation": (
                "All 149 retrospective real runs remain L0-only because the Hessian stability gate is exploratory. "
                "This prevents overclaiming curvature-direction/class evidence from noisy or downsampled second derivatives."
            ),
        },
    ]


def _summary_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 7 Retrospective Comparison",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- reports_generated: `{summary['run_count']}`",
        f"- report_root: `{summary['report_root']}`",
        f"- claim_ceiling: `{summary['claim_ceiling']}`",
        "",
        "## Group Means",
        "",
        "| group | n | alignment | tension | persistence | hessian |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for group_id, group in summary["group_summaries"].items():
        lines.append(
            "| {group} | {n} | {align:.4f} | {tension:.4f} | {persist:.4f} | {hessian} |".format(
                group=group_id,
                n=group["n"],
                align=group["whole_alignment_mean"]["mean"] or 0.0,
                tension=group["whole_tension_fraction"]["mean"] or 0.0,
                persist=group["whole_persistence_fraction"]["mean"] or 0.0,
                hessian=json.dumps(group["hessian_stability_counts"], sort_keys=True),
            )
        )
    lines.extend(
        [
            "",
            "## Key Comparisons",
            "",
            "| comparison | left n | right n | alignment delta | tension delta | persistence delta |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for comparison in summary["comparisons"]:
        metrics = comparison["metrics"]
        lines.append(
            "| {cid} | {ln} | {rn} | {ad:.4f} | {td:.4f} | {pd:.4f} |".format(
                cid=comparison["comparison_id"],
                ln=comparison["left_n"],
                rn=comparison["right_n"],
                ad=metrics["whole_alignment_mean"]["delta_left_minus_right"] or 0.0,
                td=metrics["whole_tension_fraction"]["delta_left_minus_right"] or 0.0,
                pd=metrics["whole_persistence_fraction"]["delta_left_minus_right"] or 0.0,
            )
        )
    p26h_env = summary.get("breakdowns", {}).get("p26h_by_envelope", {})
    if p26h_env:
        lines.extend(
            [
                "",
                "## P26H Envelope Effects",
                "",
                "| envelope/domain condition | n | alignment | tension | persistence |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for envelope, metrics in p26h_env.items():
            lines.append(
                "| {env} | {n} | {align:.4f} | {tension:.4f} | {persist:.4f} |".format(
                    env=envelope,
                    n=metrics["n"],
                    align=metrics["whole_alignment_mean"]["mean"] or 0.0,
                    tension=metrics["whole_tension_fraction"]["mean"] or 0.0,
                    persist=metrics["whole_persistence_fraction"]["mean"] or 0.0,
                )
            )
        envelope_finding = next(
            (
                finding
                for finding in summary.get("result_interpretation", [])
                if finding["finding_id"] == "p26h_runtime_envelope_strongly_changes_flux_alignment"
            ),
            None,
        )
        if envelope_finding:
            ev = envelope_finding["evidence"]
            lines.extend(
                [
                    "",
                    "Cell-1 stable calibration:",
                    "",
                    "| envelope/domain condition | alignment | tension |",
                    "|---|---:|---:|",
                    "| E0 fixed baseline | {align:.4f} | {tension:.4f} |".format(
                        align=ev["cell_1_E0_baseline_mean_alignment"] or 0.0,
                        tension=ev["cell_1_E0_baseline_mean_tension"] or 0.0,
                    ),
                    "| E1 P21E adaptive/homeostatic i3 | {align:.4f} | {tension:.4f} |".format(
                        align=ev["cell_1_E1_p21e_adaptive_i3_mean_alignment"] or 0.0,
                        tension=ev["cell_1_E1_p21e_adaptive_i3_mean_tension"] or 0.0,
                    ),
                    "| E2 adaptive i3/homeostat off | {align:.4f} | {tension:.4f} |".format(
                        align=ev["cell_1_E2_adaptive_i3_homeostat_off_mean_alignment"] or 0.0,
                        tension=ev["cell_1_E2_adaptive_i3_homeostat_off_mean_tension"] or 0.0,
                    ),
                    "",
                    envelope_finding["interpretation"],
                ]
            )
    conclusion = summary.get("step7_updated_conclusion")
    if conclusion:
        lines.extend(
            [
                "",
                "## Step 7 Updated Conclusion",
                "",
                conclusion["summary"],
                "",
                "Consequences:",
            ]
        )
        for item in conclusion["consequences"]:
            lines.append(f"- {item}")
    step7b = summary.get("step7b_recommendation")
    if step7b:
        lines.extend(
            [
                "",
                "## Step 7B Recommendation",
                "",
                step7b["purpose"],
                "",
                "| required output field |",
                "|---|",
            ]
        )
        for field in step7b["required_output_fields"]:
            lines.append(f"| `{field}` |")
        lines.extend(["", "Acceptance gates:"])
        for gate in step7b["acceptance_gates"]:
            lines.append(f"- {gate}")
    lines.extend(["", "## Diagnostic Findings", ""])
    for finding in summary["result_interpretation"]:
        lines.append(f"- `{finding['finding_id']}`: `{finding['verdict']}`")
    lines.extend(
        [
            "",
            "Interpretation boundary: Step 7 is a diagnostic retrospective comparison. It does not promote experience, agency, spark, collapse, or transfer claims.",
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    out_root = Path(args.out_root)
    reports_root = out_root / "reports"
    summaries_root = out_root / "summaries"
    reports_root.mkdir(parents=True, exist_ok=True)
    summaries_root.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    for job in _iter_jobs():
        target = job["target"]
        group_id = target["group_id"]
        run_id = job["run_id"]
        report_name = _slug(run_id) + ".json"
        report_path = reports_root / group_id / report_name
        summary_path = summaries_root / group_id / (Path(report_name).stem + ".md")
        ns = argparse.Namespace(
            field_dump=str(job["field_dump"]),
            landscape=str(job["landscape"]),
            telemetry_jsonl=None,
            campaign_ref=_rel(target["campaign_root"]),
            report_id=f"p28_step7_{group_id}_{_slug(run_id)}",
            run_id=run_id,
            lane_id=None,
            seed=None,
            perturbation=None,
            steps=None,
            field_downsample=4,
            eps=args.eps,
            persist_alignment_min=args.persist_alignment_min,
            persist_tension_max=args.persist_tension_max,
        )
        try:
            report = build_report(ns)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            summary_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            write_summary(report, summary_path)
            rows.append(_row(report, group_id, target["comparison_role"], report_path))
        except Exception as exc:  # noqa: BLE001 - batch summary must preserve failed targets.
            failures.append(
                {
                    "group_id": group_id,
                    "run_id": run_id,
                    "field_dump_ref": _rel(job["field_dump"]),
                    "landscape_ref": _rel(job["landscape"]),
                    "error": str(exc),
                }
            )
            if args.fail_fast:
                raise

    comparisons = _comparisons(rows)
    summary = {
        "schema_id": "p28_step7_retrospective_comparison_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_7",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "report_root": _rel(out_root),
        "run_count": len(rows),
        "failure_count": len(failures),
        "claim_ceiling": "diagnostic",
        "comparison_scope": {
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
            "core_runtime_changed": False,
            "uses_existing_telemetry_only": True,
            "metric_layers_expected": ["L0"],
            "higher_layer_policy": "L1/L2 emitted only if Hessian stability passes; L3/L4 unavailable in this batch.",
        },
        "group_summaries": _group_summaries(rows),
        "comparisons": comparisons,
        "breakdowns": _breakdowns(rows),
        "result_interpretation": _result_interpretation(rows, comparisons),
        "step7_updated_conclusion": {
            "summary": (
                "Whole-field L0 flux-gradient alignment is not a geometry-only discriminator. "
                "It measures an interaction between authored source geometry and runtime/domain envelope: "
                "the same geometry can show different alignment, tension, and persistence under different "
                "domain/homeostasis conditions."
            ),
            "consequences": [
                "Do not attribute cross-envelope differences to source geometry without matched envelope controls.",
                "Treat the P26H E0/E1/E2/E3/E4 differences as runtime-pressure effects unless same-envelope source comparisons support a source effect.",
                "Leakage and transit unresolved by whole-field L0 require localized masks, but those masks must be analyzed within envelope strata.",
                "The experience proxy should be read as field-use-under-envelope, not static geometry quality.",
            ],
        },
        "step7b_recommendation": {
            "step_id": "step_7b",
            "title": "Envelope-Stratified Localized Reanalysis",
            "purpose": (
                "Determine whether unresolved Step-7 failures are caused by whole-field averaging, missing local masks, "
                "or runtime-envelope effects by separating envelope effect, source geometry effect, and regional specificity."
            ),
            "required_stratification": [
                "source_family",
                "cell_or_landscape",
                "domain_envelope",
                "homeostasis_condition",
                "mask_class",
                "null_mask_baseline",
            ],
            "required_output_fields": [
                "source_family",
                "envelope",
                "mask_class",
                "real_mask_alignment",
                "null_mask_alignment",
                "real_null_delta",
                "tension",
                "persistence",
                "use_integral",
                "occupancy_integral",
            ],
            "acceptance_gates": [
                "No cross-envelope source claim without matched envelope controls.",
                "No regional claim without null-mask contrast.",
                "No leakage or transit conclusion from whole-field L0 alone.",
                "Envelope effect must be reported separately from source effect.",
            ],
        },
        "rows": rows,
        "failures": failures,
        "interpretation_boundary": [
            "Step 7 compares diagnostic flux-gradient use and persistence across known P26G/P26H outcomes.",
            "Region-specific claims remain bounded by mask resolution and shifted-mask null results.",
            "Whole-field alignment/tension/persistence must be interpreted with occupancy/readback context.",
            "No subjective experience, agency, semantic transfer, formal spark, formal collapse, or PyGRC-equivalent claim is licensed.",
        ],
    }
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step7_retrospective_comparison_summary.md"
    md_path.write_text(_summary_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Paper-28 Step-7 retrospective diagnostic comparison.")
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--eps", type=float, default=1e-8)
    parser.add_argument("--persist-alignment-min", type=float, default=0.5)
    parser.add_argument("--persist-tension-max", type=float, default=0.1)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(
        "[P28] Step 7 complete: "
        f"{summary['run_count']} reports, {summary['failure_count']} failures, "
        f"summary={_rel(Path(args.summary_out))}"
    )
    return 0 if summary["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
