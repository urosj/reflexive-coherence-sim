#!/usr/bin/env python3
"""Build 24F 17.19G artifact: fixed-tuple anchor contrast (continuous observables)."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_P4_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1/reports/p24f_17_19_a2_prepare_execute_paired_deltas_v1.json"
DEFAULT_P5_REPORT = ROOT / "outputs/p22/S24f-a2-17_19-z2c-dark-stratification-2026-04-08-r1/reports/p24f_17_19_a2_z2c_dark_stratification_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-anchor-fixed-tuple-contrast-2026-04-08-r1"

ANCHORS = ["anchora", "anchorb", "anchorc"]
RANGE_METRICS = [
    "prepare_first_exec_eligible_step_mean",
    "prepare_exec_eligible_fraction_mean",
    "prepare_late_decay_ratio_mean",
    "prepare_oscillation_sign_changes_norm_mean",
    "first_split_executed_step_mean",
    "first_feedback_active_step_mean",
    "feedback_active_fraction_trace_mean",
    "feedback_episode_longest_mean",
    "delta_mean_C_mass_exec_minus_prepare_mean_mean",
    "delta_mean_C_max_exec_minus_prepare_mean_mean",
    "delta_mean_Rg_C_exec_minus_prepare_mean_mean",
    "delta_mean_p2r_C_exec_minus_prepare_mean_mean",
]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--p4-report", default=str(DEFAULT_P4_REPORT))
    p.add_argument("--p5-report", default=str(DEFAULT_P5_REPORT))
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


def _metric_range_with_anchor(values_by_anchor: dict[str, float | None]) -> dict[str, Any]:
    vals = {a: v for a, v in values_by_anchor.items() if v is not None}
    if len(vals) < 2:
        return {
            "range": None,
            "max_anchor": None,
            "min_anchor": None,
            "max_value": None,
            "min_value": None,
        }
    max_a = max(vals, key=lambda a: float(vals[a]))
    min_a = min(vals, key=lambda a: float(vals[a]))
    max_v = float(vals[max_a])
    min_v = float(vals[min_a])
    return {
        "range": max_v - min_v,
        "max_anchor": max_a,
        "min_anchor": min_a,
        "max_value": max_v,
        "min_value": min_v,
    }


def _lane_mean(rows: list[dict[str, Any]], key: str) -> float | None:
    return _mean_or_none([r.get(key) for r in rows])


def main() -> None:
    args = parse_args()
    p4_path = Path(args.p4_report).resolve()
    p5_path = Path(args.p5_report).resolve()
    if not p4_path.exists():
        raise FileNotFoundError(p4_path)
    p5_available = p5_path.exists()

    p4 = _read_json(p4_path)
    p4_runs = p4.get("run_rows") or []
    if not p4_runs:
        raise RuntimeError("p4 report missing run_rows")

    p5_run_map: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    if p5_available:
        p5 = _read_json(p5_path)
        for r in (p5.get("run_rows") or []):
            key = (str(r.get("anchor")), str(r.get("xi")), str(r.get("z")), int(r.get("rerun") or 0))
            p5_run_map[key] = r

    # Build lane rows from p4 run rows.
    lane_groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in p4_runs:
        key = (str(r.get("family_label")), str(r.get("anchor")), str(r.get("xi")), str(r.get("z")))
        lane_groups[key].append(r)

    lane_rows: list[dict[str, Any]] = []
    p5_joined_z2c_runs = 0
    for (family, anchor, xi, z), rows in sorted(lane_groups.items()):
        strict_counts = Counter(str(r.get("strict_status")) for r in rows)
        strict_status = sorted(strict_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        run_regimes = Counter(str(r.get("run_regime_class")) for r in rows)

        lane: dict[str, Any] = {
            "family_label": family,
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "reruns": len(rows),
            "strict_status": strict_status,
            "strict_status_distribution": _counter_dict(strict_counts),
            "run_regime_distribution": _counter_dict(run_regimes),
            "prepare_first_exec_eligible_step_mean": _lane_mean(rows, "prepare_first_exec_eligible_step"),
            "prepare_exec_eligible_fraction_mean": _lane_mean(rows, "prepare_exec_eligible_fraction"),
            "prepare_late_decay_ratio_mean": _lane_mean(rows, "prepare_late_decay_ratio"),
            "prepare_oscillation_sign_changes_norm_mean": _lane_mean(rows, "prepare_oscillation_sign_changes_norm"),
            "first_split_executed_step_mean": _lane_mean(rows, "first_split_executed_step"),
            "first_feedback_active_step_mean": _lane_mean(rows, "first_feedback_active_step"),
            "feedback_active_fraction_trace_mean": _lane_mean(rows, "feedback_active_fraction_trace"),
            "feedback_episode_longest_mean": _lane_mean(rows, "feedback_episode_longest"),
            "delta_mean_C_mass_exec_minus_prepare_mean_mean": _lane_mean(
                rows, "delta_mean_C_mass_exec_minus_prepare_mean"
            ),
            "delta_mean_C_max_exec_minus_prepare_mean_mean": _lane_mean(
                rows, "delta_mean_C_max_exec_minus_prepare_mean"
            ),
            "delta_mean_Rg_C_exec_minus_prepare_mean_mean": _lane_mean(
                rows, "delta_mean_Rg_C_exec_minus_prepare_mean"
            ),
            "delta_mean_p2r_C_exec_minus_prepare_mean_mean": _lane_mean(
                rows, "delta_mean_p2r_C_exec_minus_prepare_mean"
            ),
        }

        if family == "z2c" and p5_available:
            dark_activity = Counter()
            readiness = Counter()
            action_steps: list[float] = []
            for rr in rows:
                key = (anchor, xi, z, int(rr.get("rerun") or 0))
                zrow = p5_run_map.get(key)
                if zrow is None:
                    continue
                p5_joined_z2c_runs += 1
                dark_activity[str(zrow.get("dark_activity_class"))] += 1
                readiness[str(zrow.get("readiness_band"))] += 1
                action_steps.append(float(zrow.get("action_packet_admissible_steps") or 0.0))
            lane["z2c_dark_activity_distribution"] = _counter_dict(dark_activity)
            lane["z2c_readiness_band_distribution"] = _counter_dict(readiness)
            lane["z2c_action_packet_admissible_steps_mean"] = _mean_or_none(action_steps)

        lane_rows.append(lane)

    # Build tuple rows from lane rows.
    tuple_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for lane in lane_rows:
        tuple_groups[(str(lane["family_label"]), str(lane["xi"]), str(lane["z"]))].append(lane)

    tuple_rows: list[dict[str, Any]] = []
    for (family, xi, z), rows in sorted(tuple_groups.items()):
        by_anchor = {str(r["anchor"]): r for r in rows}
        anchors_present = sorted(by_anchor.keys())
        statuses = {a: (by_anchor[a]["strict_status"] if a in by_anchor else "NA") for a in ANCHORS}
        positive_anchors = [a for a in ANCHORS if statuses[a] == "2/2"]
        strict_triplet = "|".join([statuses[a] for a in ANCHORS])

        metric_ranges: dict[str, Any] = {}
        for m in RANGE_METRICS:
            values = {a: (by_anchor[a].get(m) if a in by_anchor else None) for a in ANCHORS}
            metric_ranges[m] = _metric_range_with_anchor(values)

        selector_event = len(set([statuses[a] for a in ANCHORS if statuses[a] != "NA"])) > 1

        tuple_rows.append(
            {
                "family_label": family,
                "xi": xi,
                "z": z,
                "anchors_present": anchors_present,
                "anchor_count": len(anchors_present),
                "strict_status_triplet": strict_triplet,
                "strict_status_by_anchor": statuses,
                "positive_anchors": positive_anchors,
                "positive_anchor_count": len(positive_anchors),
                "selector_event_present": selector_event,
                "lane_rows_by_anchor": {a: by_anchor[a] for a in anchors_present},
                "metric_ranges": metric_ranges,
            }
        )

    tuple_rows = sorted(tuple_rows, key=lambda r: (r["family_label"], r["xi"], r["z"]))

    full_abc_tuples = [r for r in tuple_rows if r["anchor_count"] == 3]
    partial_tuples = [r for r in tuple_rows if r["anchor_count"] < 3]

    # Family-level summaries.
    families = sorted(set(str(r["family_label"]) for r in tuple_rows))
    family_summary: dict[str, Any] = {}
    for fam in families:
        fam_rows = [r for r in tuple_rows if r["family_label"] == fam]
        fam_full = [r for r in fam_rows if r["anchor_count"] == 3]
        triplets = Counter(r["strict_status_triplet"] for r in fam_full)
        selector_events = sum(1 for r in fam_full if bool(r["selector_event_present"]))

        anchor_pos_counts = {a: 0 for a in ANCHORS}
        for r in fam_full:
            for a in ANCHORS:
                if r["strict_status_by_anchor"][a] == "2/2":
                    anchor_pos_counts[a] += 1
        anchor_pos_rates = {
            a: (anchor_pos_counts[a] / len(fam_full) if fam_full else None) for a in ANCHORS
        }

        mean_ranges: dict[str, float | None] = {}
        for m in RANGE_METRICS:
            mean_ranges[m] = _mean_or_none([r["metric_ranges"][m]["range"] for r in fam_full])

        family_summary[fam] = {
            "tuple_count": len(fam_rows),
            "full_abc_tuple_count": len(fam_full),
            "partial_tuple_count": len(fam_rows) - len(fam_full),
            "selector_event_tuple_count": selector_events,
            "strict_status_triplet_distribution": _counter_dict(triplets),
            "anchor_positive_count": anchor_pos_counts,
            "anchor_positive_rate": anchor_pos_rates,
            "mean_metric_ranges": mean_ranges,
        }

    # Pairwise anchor transitions on fixed tuples.
    pairwise: dict[str, Any] = {}
    for a1, a2 in [("anchora", "anchorb"), ("anchora", "anchorc"), ("anchorb", "anchorc")]:
        rows = [r for r in tuple_rows if a1 in r["anchors_present"] and a2 in r["anchors_present"]]
        trans = Counter(
            f"{r['strict_status_by_anchor'][a1]}->{r['strict_status_by_anchor'][a2]}" for r in rows
        )
        af_deltas: list[float] = []
        split_deltas: list[float] = []
        for r in rows:
            l1 = r["lane_rows_by_anchor"][a1]
            l2 = r["lane_rows_by_anchor"][a2]
            v1 = l1.get("feedback_active_fraction_trace_mean")
            v2 = l2.get("feedback_active_fraction_trace_mean")
            if v1 is not None and v2 is not None:
                af_deltas.append(float(v2) - float(v1))
            s1 = l1.get("first_split_executed_step_mean")
            s2 = l2.get("first_split_executed_step_mean")
            if s1 is not None and s2 is not None:
                split_deltas.append(float(s2) - float(s1))
        pairwise[f"{a1}_to_{a2}"] = {
            "tuple_count": len(rows),
            "status_transition_distribution": _counter_dict(trans),
            "feedback_active_fraction_mean_delta": _mean_or_none(af_deltas),
            "first_split_step_mean_delta": _mean_or_none(split_deltas),
        }

    # Selected exemplars.
    cell1_flips = [
        r
        for r in full_abc_tuples
        if r["family_label"] == "cell1" and r["selector_event_present"]
    ]
    cell1_flips = sorted(
        cell1_flips,
        key=lambda r: (r["metric_ranges"]["feedback_active_fraction_trace_mean"]["range"] or 0.0),
        reverse=True,
    )[:6]

    iii1_island = next(
        (
            r
            for r in tuple_rows
            if r["family_label"] == "iii1" and r["xi"] == "100" and r["z"] == "100"
        ),
        None,
    )

    z2c_residual_candidates = []
    for r in tuple_rows:
        if r["family_label"] != "z2c":
            continue
        if "anchor_count" not in r:
            continue
        # score by near-threshold residual indications from joined lane distributions.
        score = 0
        for a in r["anchors_present"]:
            lane = r["lane_rows_by_anchor"][a]
            near = int((lane.get("z2c_readiness_band_distribution") or {}).get("near_threshold_dark", 0))
            dead = int((lane.get("z2c_dark_activity_distribution") or {}).get("dead_flat_dark", 0))
            score += near - dead
        if score > 0:
            z2c_residual_candidates.append((score, r))
    z2c_residual_candidates = [r for _, r in sorted(z2c_residual_candidates, key=lambda x: (-x[0], x[1]["xi"], x[1]["z"]))[:6]]

    counts_by_anchor = Counter((str(r.get("family_label")), str(r.get("anchor"))) for r in lane_rows)
    checks = {
        "run_rows_148": len(p4_runs) == 148,
        "lane_rows_74": len(lane_rows) == 74,
        "tuple_rows_27": len(tuple_rows) == 27,
        "full_abc_tuple_rows_21": len(full_abc_tuples) == 21,
        "family_tuple_counts_9_each": all(family_summary.get(f, {}).get("tuple_count") == 9 for f in ["cell1", "iii1", "z2c"]),
        "iii1_anchorc_lane_count_8": int(counts_by_anchor.get(("iii1", "anchorc"), 0)) == 8,
        "z2c_anchor_lane_counts_9_5_7": (
            int(counts_by_anchor.get(("z2c", "anchora"), 0)) == 9
            and int(counts_by_anchor.get(("z2c", "anchorb"), 0)) == 5
            and int(counts_by_anchor.get(("z2c", "anchorc"), 0)) == 7
        ),
        "p5_join_available": p5_available,
        "p5_joined_z2c_runs_42": (p5_joined_z2c_runs == 42) if p5_available else None,
        "all_pass": False,
    }
    checks["all_pass"] = (
        checks["run_rows_148"]
        and checks["lane_rows_74"]
        and checks["tuple_rows_27"]
        and checks["full_abc_tuple_rows_21"]
        and checks["family_tuple_counts_9_each"]
        and checks["iii1_anchorc_lane_count_8"]
        and checks["z2c_anchor_lane_counts_9_5_7"]
        and (checks["p5_joined_z2c_runs_42"] if p5_available else True)
    )

    report = {
        "schema_id": "p24f_17_19_a2_anchor_fixed_tuple_contrast_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19g_post_a2_anchor_contrast",
            "question": "for fixed family+xi+z tuples, how do anchors redistribute execute competence and continuous trajectory observables",
            "non_promotion": True,
            "bounded_interpretation": "descriptive/quasi-causal bounded only; no tranche override; no topology promotion",
        },
        "inputs": {
            "p4_report": _rel(p4_path),
            "p5_report": _rel(p5_path) if p5_available else None,
        },
        "outputs": {
            "run_count": len(p4_runs),
            "lane_count": len(lane_rows),
            "tuple_count": len(tuple_rows),
            "full_abc_tuple_count": len(full_abc_tuples),
            "partial_tuple_count": len(partial_tuples),
            "family_summary": family_summary,
            "pairwise_anchor_transition_summary": pairwise,
        },
        "lane_rows": lane_rows,
        "tuple_rows": tuple_rows,
        "full_abc_tuple_rows": full_abc_tuples,
        "partial_tuple_rows": partial_tuples,
        "cell1_flip_examples": cell1_flips,
        "iii1_island_cross_anchor": iii1_island,
        "z2c_residual_candidate_examples": z2c_residual_candidates,
        "checks": checks,
        "interpretation_note": {
            "focus": "fixed-tuple anchor-selector mechanism using continuous prepare/execute observables",
            "bounded": "descriptive/quasi-causal bounded only; no causal promotion without dedicated intervention design",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.json"
    md_path = reports / "p24f_17_19_a2_anchor_fixed_tuple_contrast_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    fam = report["outputs"]["family_summary"]
    md: list[str] = []
    md.append("# 24F 17.19G - Fixed-Tuple Anchor Contrast (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- run_count={report['outputs']['run_count']}")
    md.append(f"- lane_count={report['outputs']['lane_count']}")
    md.append(f"- tuple_count={report['outputs']['tuple_count']}")
    md.append(f"- full_abc_tuple_count={report['outputs']['full_abc_tuple_count']}")
    md.append("")
    md.append("Family selector summaries:")
    for f in ["cell1", "iii1", "z2c"]:
        fs = fam.get(f) or {}
        md.append(
            f"- {f}: full_abc={fs.get('full_abc_tuple_count')}, selector_events={fs.get('selector_event_tuple_count')}, triplets={json.dumps(fs.get('strict_status_triplet_distribution') or {}, sort_keys=True)}"
        )
    md.append("")
    md.append("Pairwise anchor transition summaries:")
    for k, v in report["outputs"]["pairwise_anchor_transition_summary"].items():
        md.append(
            f"- {k}: tuples={v.get('tuple_count')}, transitions={json.dumps(v.get('status_transition_distribution') or {}, sort_keys=True)}, feedback_delta_mean={v.get('feedback_active_fraction_mean_delta')}"
        )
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
