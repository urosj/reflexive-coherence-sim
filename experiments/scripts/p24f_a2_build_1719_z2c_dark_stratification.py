#!/usr/bin/env python3
"""Build 24F 17.19 priority-5 artifact: z2c dark-row internal stratification."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_P3_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1/reports/p24f_17_19_a2_time_structured_feedback_v1.json"
DEFAULT_P4_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--p3-report", default=str(DEFAULT_P3_REPORT))
    p.add_argument("--p4-report", default=str(DEFAULT_P4_REPORT))
    p.add_argument("--out-root", default=DEFAULT_OUT)
    return p.parse_args()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _mean_or_none(values: list[float | int | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else None


def _counter_dict(counter: Counter[Any]) -> dict[str, int]:
    return {str(k): int(v) for k, v in sorted(counter.items(), key=lambda kv: str(kv[0]))}


def _quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    idx = q * (len(sorted_vals) - 1)
    lo = int(idx)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def _telemetry_dark_residual_metrics(path: Path) -> dict[str, Any]:
    steps = 0
    action_packet_admissible_steps = 0
    split_exec_eligible_steps = 0
    event_seedable_steps = 0
    semantic_non_none_steps = 0

    split_fail_closed_reason_counts: Counter[str] = Counter()
    event_reason_counts: Counter[str] = Counter()
    action_reason_counts: Counter[str] = Counter()

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj.get("stage") != "post_core_pre_closure":
                continue
            steps += 1

            split_status = str(obj.get("appendix_c_split_status") or "none")
            if split_status != "none":
                semantic_non_none_steps += 1

            if obj.get("appendix_c_split_execution_eligible") is True:
                split_exec_eligible_steps += 1
            if obj.get("appendix_c_event_seedable") is True:
                event_seedable_steps += 1
            if obj.get("appendix_c_action_packet_admissible") is True:
                action_packet_admissible_steps += 1

            sfr = obj.get("appendix_c_split_fail_closed_reason")
            if sfr:
                split_fail_closed_reason_counts[str(sfr)] += 1
            er = obj.get("appendix_c_event_reason")
            if er:
                event_reason_counts[str(er)] += 1
            ar = obj.get("appendix_c_action_reason")
            if ar:
                action_reason_counts[str(ar)] += 1

    # primary dark-subclass split on packet-admissible residual activity
    if action_packet_admissible_steps == 0:
        dark_activity_class = "dead_flat_dark"
    elif action_packet_admissible_steps <= 6:
        dark_activity_class = "residual_dark_low"
    else:
        dark_activity_class = "residual_dark_high"

    return {
        "post_core_steps": steps,
        "semantic_non_none_steps": semantic_non_none_steps,
        "split_execution_eligible_steps": split_exec_eligible_steps,
        "event_seedable_steps": event_seedable_steps,
        "action_packet_admissible_steps": action_packet_admissible_steps,
        "action_packet_admissible_fraction": (
            action_packet_admissible_steps / steps if steps > 0 else 0.0
        ),
        "dark_activity_class": dark_activity_class,
        "split_fail_closed_reason_counts": _counter_dict(split_fail_closed_reason_counts),
        "event_reason_counts": _counter_dict(event_reason_counts),
        "action_reason_counts": _counter_dict(action_reason_counts),
    }


def main() -> None:
    args = parse_args()
    p3_path = Path(args.p3_report).resolve()
    p4_path = Path(args.p4_report).resolve()
    for p in [p3_path, p4_path]:
        if not p.exists():
            raise FileNotFoundError(p)

    p3 = _read_json(p3_path)
    p4 = _read_json(p4_path)

    p3_runs = p3.get("run_rows") or []
    p4_runs = p4.get("run_rows") or []

    # z2c dark rows are all z2c rows in current A2 scope, but keep explicit filter.
    z2c_runs = [
        r for r in p4_runs
        if str(r.get("family_label")) == "z2c" and str(r.get("strict_status")) == "0/2"
    ]

    # map telemetry path from p3 (authoritative parsed telemetry set)
    tp_map: dict[tuple[str, str, str, int], str] = {}
    for r in p3_runs:
        if str(r.get("family_label")) != "z2c":
            continue
        key = (str(r.get("anchor")), str(r.get("xi")), str(r.get("z")), int(r.get("rerun") or 0))
        tp = r.get("telemetry_path")
        if isinstance(tp, str) and tp:
            tp_map[key] = tp

    sv = (p4.get("outputs") or {}).get("sustained_vs_dark_contrast") or {}
    s_means = {
        "prep_step": ((sv.get("prepare_first_exec_eligible_step") or {}).get("sustained_mean")),
        "prep_frac": ((sv.get("prepare_exec_eligible_fraction") or {}).get("sustained_mean")),
        "late_decay": ((sv.get("prepare_late_decay_ratio") or {}).get("sustained_mean")),
        "osc": ((sv.get("prepare_oscillation_sign_changes_norm") or {}).get("sustained_mean")),
    }
    scales = {
        "prep_step": abs(((sv.get("prepare_first_exec_eligible_step") or {}).get("sustained_minus_dark") or 1.0)),
        "prep_frac": abs(((sv.get("prepare_exec_eligible_fraction") or {}).get("sustained_minus_dark") or 1.0)),
        "late_decay": abs(((sv.get("prepare_late_decay_ratio") or {}).get("sustained_minus_dark") or 1.0)),
        "osc": abs(((sv.get("prepare_oscillation_sign_changes_norm") or {}).get("sustained_minus_dark") or 1.0)),
    }

    run_rows: list[dict[str, Any]] = []
    telemetry_parsed = 0
    telemetry_missing = 0

    for r in z2c_runs:
        key = (str(r.get("anchor")), str(r.get("xi")), str(r.get("z")), int(r.get("rerun") or 0))
        tp = tp_map.get(key)
        if not tp:
            telemetry_missing += 1
            continue
        tpath = Path(tp)
        if not tpath.exists():
            telemetry_missing += 1
            continue
        telemetry_metrics = _telemetry_dark_residual_metrics(tpath)
        telemetry_parsed += 1

        prep_step = float(r.get("prepare_first_exec_eligible_step"))
        prep_frac = float(r.get("prepare_exec_eligible_fraction"))
        late_decay = float(r.get("prepare_late_decay_ratio"))
        osc = float(r.get("prepare_oscillation_sign_changes_norm"))

        # Lower score => closer to sustained-readiness profile.
        dstep = (prep_step - float(s_means["prep_step"])) / (scales["prep_step"] or 1.0)
        dfrac = (float(s_means["prep_frac"]) - prep_frac) / (scales["prep_frac"] or 1.0)
        ddec = (late_decay - float(s_means["late_decay"])) / (scales["late_decay"] or 1.0)
        dosc = (osc - float(s_means["osc"])) / (scales["osc"] or 1.0)
        readiness_distance = 0.30 * dstep + 0.30 * dfrac + 0.20 * ddec + 0.20 * dosc

        out = {
            "name": r.get("name"),
            "family_label": "z2c",
            "anchor": key[0],
            "xi": key[1],
            "z": key[2],
            "rerun": key[3],
            "strict_status": r.get("strict_status"),
            "run_regime_class": r.get("run_regime_class"),
            "prepare_first_exec_eligible_step": prep_step,
            "prepare_exec_eligible_fraction": prep_frac,
            "prepare_late_decay_ratio": late_decay,
            "prepare_oscillation_sign_changes_norm": osc,
            "delta_mean_C_mass_exec_minus_prepare_mean": r.get("delta_mean_C_mass_exec_minus_prepare_mean"),
            "delta_mean_C_max_exec_minus_prepare_mean": r.get("delta_mean_C_max_exec_minus_prepare_mean"),
            "delta_mean_Rg_C_exec_minus_prepare_mean": r.get("delta_mean_Rg_C_exec_minus_prepare_mean"),
            "delta_mean_p2r_C_exec_minus_prepare_mean": r.get("delta_mean_p2r_C_exec_minus_prepare_mean"),
            "readiness_distance_score": readiness_distance,
        }
        out.update(telemetry_metrics)
        run_rows.append(out)

    run_rows = sorted(run_rows, key=lambda x: (x["anchor"], x["xi"], x["z"], x["rerun"]))

    scores = sorted(float(r["readiness_distance_score"]) for r in run_rows)
    q33 = _quantile(scores, 1 / 3)
    q66 = _quantile(scores, 2 / 3)

    for r in run_rows:
        s = float(r["readiness_distance_score"])
        if s <= q33:
            r["readiness_band"] = "near_threshold_dark"
        elif s <= q66:
            r["readiness_band"] = "mid_distance_dark"
        else:
            r["readiness_band"] = "far_distance_dark"

    # lane-level aggregation
    lane_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in run_rows:
        lane_groups[(r["anchor"], r["xi"], r["z"])].append(r)

    lane_rows: list[dict[str, Any]] = []
    for (anchor, xi, z), rows in sorted(lane_groups.items()):
        lane = {
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "reruns": len(rows),
            "dark_activity_class_distribution": _counter_dict(Counter(r["dark_activity_class"] for r in rows)),
            "readiness_band_distribution": _counter_dict(Counter(r["readiness_band"] for r in rows)),
            "action_packet_admissible_steps_mean": _mean_or_none([r["action_packet_admissible_steps"] for r in rows]),
            "readiness_distance_score_mean": _mean_or_none([r["readiness_distance_score"] for r in rows]),
            "prepare_first_exec_eligible_step_mean": _mean_or_none([r["prepare_first_exec_eligible_step"] for r in rows]),
            "prepare_exec_eligible_fraction_mean": _mean_or_none([r["prepare_exec_eligible_fraction"] for r in rows]),
            "prepare_late_decay_ratio_mean": _mean_or_none([r["prepare_late_decay_ratio"] for r in rows]),
            "prepare_oscillation_sign_changes_norm_mean": _mean_or_none([r["prepare_oscillation_sign_changes_norm"] for r in rows]),
            "delta_mean_Rg_C_exec_minus_prepare_mean": _mean_or_none([r["delta_mean_Rg_C_exec_minus_prepare_mean"] for r in rows]),
            "delta_mean_C_mass_exec_minus_prepare_mean": _mean_or_none([r["delta_mean_C_mass_exec_minus_prepare_mean"] for r in rows]),
        }
        lane_rows.append(lane)

    run_activity_counts = Counter(r["dark_activity_class"] for r in run_rows)
    run_readiness_counts = Counter(r["readiness_band"] for r in run_rows)

    cross_counts: dict[str, dict[str, int]] = defaultdict(dict)
    for a in sorted(run_activity_counts.keys()):
        for b in sorted(run_readiness_counts.keys()):
            cross_counts[a][b] = int(sum(1 for r in run_rows if r["dark_activity_class"] == a and r["readiness_band"] == b))

    # exemplar selection for interpretability
    near_ex = sorted([r for r in run_rows if r["readiness_band"] == "near_threshold_dark"], key=lambda r: r["readiness_distance_score"])[:4]
    far_ex = sorted([r for r in run_rows if r["readiness_band"] == "far_distance_dark"], key=lambda r: r["readiness_distance_score"], reverse=True)[:4]
    dead_flat_ex = sorted([r for r in run_rows if r["dark_activity_class"] == "dead_flat_dark"], key=lambda r: r["readiness_distance_score"])[:4]

    checks = {
        "z2c_dark_runs_42": len(run_rows) == 42,
        "z2c_lanes_21": len(lane_rows) == 21,
        "telemetry_parsed_42": telemetry_parsed == 42 and telemetry_missing == 0,
        "all_strict_dark": all(str(r.get("strict_status")) == "0/2" for r in run_rows),
        "all_regime_dark": all(str(r.get("run_regime_class")) == "no_feedback_regime" for r in run_rows),
        "all_pass": False,
        "telemetry_missing_count": telemetry_missing,
        "q33": q33,
        "q66": q66,
    }
    checks["all_pass"] = (
        checks["z2c_dark_runs_42"]
        and checks["z2c_lanes_21"]
        and checks["telemetry_parsed_42"]
        and checks["all_strict_dark"]
        and checks["all_regime_dark"]
    )

    report = {
        "schema_id": "p24f_17_19_a2_z2c_dark_stratification_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19_post_a2_priority5",
            "family_scope": "z2c_dark_rows_only",
            "non_promotion": True,
            "question": "is z2c dark class uniformly far from sustained-readiness path or internally stratified into near-threshold vs dead-flat/residual subtypes",
        },
        "inputs": {
            "p3_report": _rel(p3_path),
            "p4_report": _rel(p4_path),
        },
        "stratification_rules": {
            "dark_activity_class": {
                "dead_flat_dark": "action_packet_admissible_steps == 0",
                "residual_dark_low": "1 <= action_packet_admissible_steps <= 6",
                "residual_dark_high": "action_packet_admissible_steps >= 7",
            },
            "readiness_band": {
                "near_threshold_dark": "readiness_distance_score <= q33",
                "mid_distance_dark": "q33 < score <= q66",
                "far_distance_dark": "score > q66",
            },
            "readiness_distance_definition": {
                "features": [
                    "prepare_first_exec_eligible_step",
                    "prepare_exec_eligible_fraction",
                    "prepare_late_decay_ratio",
                    "prepare_oscillation_sign_changes_norm",
                ],
                "weights": {
                    "prepare_first_exec_eligible_step": 0.30,
                    "prepare_exec_eligible_fraction": 0.30,
                    "prepare_late_decay_ratio": 0.20,
                    "prepare_oscillation_sign_changes_norm": 0.20,
                },
                "normalization": "scaled by |sustained_minus_dark| from 17.19E sustained-vs-dark contrast",
                "direction": "lower score means closer to sustained-readiness profile",
            },
        },
        "outputs": {
            "z2c_run_count": len(run_rows),
            "z2c_lane_count": len(lane_rows),
            "dark_activity_class_distribution": _counter_dict(run_activity_counts),
            "readiness_band_distribution": _counter_dict(run_readiness_counts),
            "activity_vs_readiness_cross_counts": {k: dict(v) for k, v in sorted(cross_counts.items())},
            "score_quantiles": {"q33": q33, "q66": q66},
        },
        "run_rows": run_rows,
        "lane_rows": lane_rows,
        "near_threshold_examples": near_ex,
        "far_distance_examples": far_ex,
        "dead_flat_examples": dead_flat_ex,
        "checks": checks,
        "interpretation_note": {
            "bounded": "descriptive stratification only; no tranche override; no topology/causal promotion",
            "focus": "internal dark-class structure in z2c using residual execute admissibility traces + prepare-readiness distance",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_a2_z2c_dark_stratification_v1.json"
    md_path = reports / "p24f_17_19_a2_z2c_dark_stratification_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md: list[str] = []
    md.append("# 24F 17.19 - Priority #5: z2c Dark-Row Internal Stratification (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- z2c_runs={len(run_rows)}")
    md.append(f"- z2c_lanes={len(lane_rows)}")
    md.append(f"- dark_activity_class_distribution={json.dumps(report['outputs']['dark_activity_class_distribution'], sort_keys=True)}")
    md.append(f"- readiness_band_distribution={json.dumps(report['outputs']['readiness_band_distribution'], sort_keys=True)}")
    md.append(f"- q33={q33}")
    md.append(f"- q66={q66}")
    md.append("")
    md.append("Activity vs readiness cross-counts:")
    for k, v in report["outputs"]["activity_vs_readiness_cross_counts"].items():
        md.append(f"- {k}: {json.dumps(v, sort_keys=True)}")
    md.append("")
    md.append("Interpretation note:")
    md.append(f"- {report['interpretation_note']['focus']}")
    md.append(f"- {report['interpretation_note']['bounded']}")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"[ok] wrote {json_path}")
    print(f"[ok] wrote {md_path}")
    print(f"[ok] checks.all_pass={checks['all_pass']}")


if __name__ == "__main__":
    main()
