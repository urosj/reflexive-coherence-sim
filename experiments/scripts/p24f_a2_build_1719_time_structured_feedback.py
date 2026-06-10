#!/usr/bin/env python3
"""Build 24F 17.19 priority-3 artifact: time-structured feedback-active analysis.

Scope:
- primary A2 execute coverage only (T1 + T2 + T5), deduplicated by lane/run key.
- descriptive trajectory analysis only; no tranche override or topology promotion.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_T1_A_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_B_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_C_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T2_B_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t2-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T2_C_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t2-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T5_A_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t5-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T5_B_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t5-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T5_C_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t5-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"

DEFAULT_T1_A_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T1_B_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T1_C_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T2_B_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t2-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T2_C_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t2-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T5_A_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t5-anchora-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T5_B_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t5-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T5_C_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t5-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"

DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-time-structured-2026-04-08-r1"

NAME_RE = re.compile(
    r"^execute_l\d+_(?P<family_key>cell1_baseline|iii1_bridge|z2c_negative)_(?P<anchor>anchor[abc])_da\d+_s\d+_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_\d+$"
)

FAMILY_LABELS = {
    "cell1_baseline": "cell1",
    "iii1_bridge": "iii1",
    "z2c_negative": "z2c",
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--t1-anchora-rows", default=str(DEFAULT_T1_A_ROWS))
    p.add_argument("--t1-anchorb-rows", default=str(DEFAULT_T1_B_ROWS))
    p.add_argument("--t1-anchorc-rows", default=str(DEFAULT_T1_C_ROWS))
    p.add_argument("--t2-anchorb-rows", default=str(DEFAULT_T2_B_ROWS))
    p.add_argument("--t2-anchorc-rows", default=str(DEFAULT_T2_C_ROWS))
    p.add_argument("--t5-anchora-rows", default=str(DEFAULT_T5_A_ROWS))
    p.add_argument("--t5-anchorb-rows", default=str(DEFAULT_T5_B_ROWS))
    p.add_argument("--t5-anchorc-rows", default=str(DEFAULT_T5_C_ROWS))

    p.add_argument("--t1-anchora-summary", default=str(DEFAULT_T1_A_SUMMARY))
    p.add_argument("--t1-anchorb-summary", default=str(DEFAULT_T1_B_SUMMARY))
    p.add_argument("--t1-anchorc-summary", default=str(DEFAULT_T1_C_SUMMARY))
    p.add_argument("--t2-anchorb-summary", default=str(DEFAULT_T2_B_SUMMARY))
    p.add_argument("--t2-anchorc-summary", default=str(DEFAULT_T2_C_SUMMARY))
    p.add_argument("--t5-anchora-summary", default=str(DEFAULT_T5_A_SUMMARY))
    p.add_argument("--t5-anchorb-summary", default=str(DEFAULT_T5_B_SUMMARY))
    p.add_argument("--t5-anchorc-summary", default=str(DEFAULT_T5_C_SUMMARY))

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


def _mean(values: list[float | int]) -> float:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else 0.0


def _mean_or_none(values: list[float | int | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else None


def _parse_name(name: str) -> tuple[str, str, str, str, int] | None:
    m = NAME_RE.match(name)
    if not m:
        return None
    return (
        m.group("family_key"),
        m.group("anchor"),
        m.group("xi"),
        m.group("z"),
        int(m.group("rerun")),
    )


def _status_from_split_counts(split_counts: list[int]) -> str:
    if not split_counts:
        return "NA"
    pos = sum(1 for v in split_counts if v > 0)
    if pos == len(split_counts):
        return "2/2" if len(split_counts) == 2 else f"{pos}/{len(split_counts)}"
    if pos == 0:
        return "0/2" if len(split_counts) == 2 else f"0/{len(split_counts)}"
    return "1/2" if len(split_counts) == 2 else f"{pos}/{len(split_counts)}"


def _episodes_from_steps(step_feedback: dict[int, bool]) -> dict[str, Any]:
    if not step_feedback:
        return {
            "steps_count": 0,
            "active_steps": 0,
            "active_fraction_trace": 0.0,
            "first_feedback_active_step": None,
            "feedback_episode_count": 0,
            "feedback_episode_longest": 0,
            "feedback_episode_length_mean": 0.0,
            "feedback_gap_count": 0,
            "feedback_gap_length_mean": 0.0,
        }

    steps = sorted(step_feedback.keys())
    active = [s for s in steps if step_feedback[s]]
    first_active = active[0] if active else None

    episode_lengths: list[int] = []
    gap_lengths: list[int] = []
    if active:
        run_len = 1
        for i in range(1, len(active)):
            if active[i] == active[i - 1] + 1:
                run_len += 1
            else:
                episode_lengths.append(run_len)
                gap_lengths.append(active[i] - active[i - 1] - 1)
                run_len = 1
        episode_lengths.append(run_len)

    return {
        "steps_count": len(steps),
        "active_steps": len(active),
        "active_fraction_trace": len(active) / len(steps) if steps else 0.0,
        "first_feedback_active_step": first_active,
        "feedback_episode_count": len(episode_lengths),
        "feedback_episode_longest": max(episode_lengths) if episode_lengths else 0,
        "feedback_episode_length_mean": _mean(episode_lengths) if episode_lengths else 0.0,
        "feedback_gap_count": len(gap_lengths),
        "feedback_gap_length_mean": _mean(gap_lengths) if gap_lengths else 0.0,
    }


def _telemetry_metrics(path: Path) -> dict[str, Any]:
    step_feedback: dict[int, bool] = {}
    step_status: dict[int, str] = {}

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj.get("stage") != "post_core_pre_closure":
                continue
            step = obj.get("step")
            if step is None:
                continue
            try:
                s = int(step)
            except Exception:
                continue
            if s not in step_feedback:
                step_feedback[s] = bool(obj.get("appendix_c_split_feedback_active") is True)
            if s not in step_status:
                st = obj.get("appendix_c_split_status")
                step_status[s] = str(st) if st is not None else ""

    epi = _episodes_from_steps(step_feedback)
    split_steps = sorted([s for s, st in step_status.items() if st == "split_executed"])

    onset_lag = None
    if epi["first_feedback_active_step"] is not None and split_steps:
        onset_lag = int(epi["first_feedback_active_step"]) - int(split_steps[0])

    steps_count = int(epi["steps_count"])
    sustained_ratio = (
        (float(epi["feedback_episode_longest"]) / float(steps_count)) if steps_count > 0 else 0.0
    )

    if epi["feedback_episode_count"] == 0:
        run_regime = "no_feedback_regime"
    elif epi["feedback_episode_count"] == 1 and sustained_ratio >= 0.70:
        run_regime = "sustained_single_episode"
    elif epi["feedback_episode_count"] == 1:
        run_regime = "brief_single_episode"
    else:
        run_regime = "multi_episode_intermittent"

    out = dict(epi)
    out.update(
        {
            "first_split_executed_step": split_steps[0] if split_steps else None,
            "split_executed_step_count": len(split_steps),
            "feedback_onset_lag_from_split": onset_lag,
            "feedback_episode_sustained_ratio": sustained_ratio,
            "run_regime_class": run_regime,
        }
    )
    return out


def _counter_to_dict(counter: Counter[str | int]) -> dict[str, int]:
    return {str(k): int(v) for k, v in sorted(counter.items(), key=lambda kv: str(kv[0]))}


def _regime_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    first_split = [r.get("first_split_executed_step") for r in rows if r.get("first_split_executed_step") is not None]
    first_fb = [r.get("first_feedback_active_step") for r in rows if r.get("first_feedback_active_step") is not None]
    onset_lag = [r.get("feedback_onset_lag_from_split") for r in rows if r.get("feedback_onset_lag_from_split") is not None]
    return {
        "run_count": len(rows),
        "run_regime_distribution": _counter_to_dict(Counter(str(r.get("run_regime_class")) for r in rows)),
        "split_count_distribution": _counter_to_dict(Counter(int(r.get("split_executed_step_count") or 0) for r in rows)),
        "episode_count_distribution": _counter_to_dict(Counter(int(r.get("feedback_episode_count") or 0) for r in rows)),
        "first_split_step_mean": _mean_or_none(first_split),
        "first_feedback_step_mean": _mean_or_none(first_fb),
        "feedback_onset_lag_mean": _mean_or_none(onset_lag),
        "feedback_active_fraction_trace_mean": _mean_or_none([r.get("active_fraction_trace") for r in rows]),
        "feedback_episode_longest_mean": _mean_or_none([r.get("feedback_episode_longest") for r in rows]),
        "feedback_gap_count_mean": _mean_or_none([r.get("feedback_gap_count") for r in rows]),
    }


def _first_split_hist(rows: list[dict[str, Any]]) -> dict[str, int]:
    vals = [int(r.get("first_split_executed_step")) for r in rows if r.get("first_split_executed_step") is not None]
    return _counter_to_dict(Counter(vals))


def main() -> None:
    args = parse_args()

    rows_paths = {
        "t1_anchora": Path(args.t1_anchora_rows).resolve(),
        "t1_anchorb": Path(args.t1_anchorb_rows).resolve(),
        "t1_anchorc": Path(args.t1_anchorc_rows).resolve(),
        "t2_anchorb": Path(args.t2_anchorb_rows).resolve(),
        "t2_anchorc": Path(args.t2_anchorc_rows).resolve(),
        "t5_anchora": Path(args.t5_anchora_rows).resolve(),
        "t5_anchorb": Path(args.t5_anchorb_rows).resolve(),
        "t5_anchorc": Path(args.t5_anchorc_rows).resolve(),
    }
    summary_paths = {
        "t1_anchora": Path(args.t1_anchora_summary).resolve(),
        "t1_anchorb": Path(args.t1_anchorb_summary).resolve(),
        "t1_anchorc": Path(args.t1_anchorc_summary).resolve(),
        "t2_anchorb": Path(args.t2_anchorb_summary).resolve(),
        "t2_anchorc": Path(args.t2_anchorc_summary).resolve(),
        "t5_anchora": Path(args.t5_anchora_summary).resolve(),
        "t5_anchorb": Path(args.t5_anchorb_summary).resolve(),
        "t5_anchorc": Path(args.t5_anchorc_summary).resolve(),
    }

    for p in [*rows_paths.values(), *summary_paths.values()]:
        if not p.exists():
            raise FileNotFoundError(p)

    run_rows: dict[tuple[str, str, str, str, int], dict[str, Any]] = {}
    total_rows_seen = 0
    for key, path in rows_paths.items():
        rows = (_read_json(path).get("rows") or [])
        for row in rows:
            total_rows_seen += 1
            name = str(row.get("name") or "")
            parsed = _parse_name(name)
            if not parsed:
                continue
            family_key, anchor, xi, z, rerun = parsed
            run_rows[(family_key, anchor, xi, z, rerun)] = {
                "name": name,
                "source_pack": key,
                "family_key": family_key,
                "family_label": FAMILY_LABELS.get(family_key, family_key),
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "rerun": rerun,
                "split_executed_count": int(row.get("split_executed_count") or 0),
                "feedback_active_fraction_closure": float(row.get("feedback_active_fraction") or 0.0),
            }

    telemetry_by_name: dict[str, str] = {}
    for path in summary_paths.values():
        cases = (_read_json(path).get("cases") or [])
        for case in cases:
            name = str(case.get("name") or "")
            if _parse_name(name) is None:
                continue
            tp = case.get("telemetry_path")
            if isinstance(tp, str) and tp:
                telemetry_by_name[name] = tp

    telemetry_parsed = 0
    telemetry_missing = 0
    for row in run_rows.values():
        tp = telemetry_by_name.get(row["name"])
        row["telemetry_path"] = tp
        if not tp:
            telemetry_missing += 1
            continue
        tpath = Path(tp)
        if not tpath.exists():
            telemetry_missing += 1
            continue
        row.update(_telemetry_metrics(tpath))
        telemetry_parsed += 1

    lanes: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in run_rows.values():
        lanes[(row["family_key"], row["anchor"], row["xi"], row["z"])].append(row)

    lane_rows: list[dict[str, Any]] = []
    for (family_key, anchor, xi, z), rr in sorted(lanes.items()):
        rr = sorted(rr, key=lambda x: x["rerun"])
        strict_status = _status_from_split_counts([int(r.get("split_executed_count") or 0) for r in rr])
        run_regimes = [str(r.get("run_regime_class") or "unparsed") for r in rr]
        if len(set(run_regimes)) == 1:
            lane_regime = run_regimes[0]
        else:
            lane_regime = "mixed_run_regime"
        lane_row = {
            "family_key": family_key,
            "family_label": FAMILY_LABELS.get(family_key, family_key),
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "strict_status": strict_status,
            "lane_regime_class": lane_regime,
            "run_regime_classes": run_regimes,
            "reruns": len(rr),
            "run_names": [r["name"] for r in rr],
        }
        lane_rows.append(lane_row)
        for r in rr:
            r["strict_status"] = strict_status
            r["lane_regime_class"] = lane_regime

    run_rows_list = sorted(run_rows.values(), key=lambda r: (r["family_label"], r["anchor"], r["xi"], r["z"], r["rerun"]))

    runs_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    runs_by_family_and_anchor: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in run_rows_list:
        runs_by_family[r["family_label"]].append(r)
        runs_by_family_and_anchor[f"{r['family_label']}::{r['anchor']}"] .append(r)

    family_summaries = {fam: _regime_summary(rows) for fam, rows in sorted(runs_by_family.items())}
    family_anchor_summaries = {k: _regime_summary(v) for k, v in sorted(runs_by_family_and_anchor.items())}
    family_first_split_hists = {fam: _first_split_hist(rows) for fam, rows in sorted(runs_by_family.items())}
    strict_first_split_hists = {
        s: _first_split_hist([r for r in run_rows_list if r.get("strict_status") == s])
        for s in ["2/2", "0/2", "1/2", "NA"]
        if any((r.get("strict_status") == s) for r in run_rows_list)
    }

    strict_status_summary = {
        s: _regime_summary([r for r in run_rows_list if r.get("strict_status") == s])
        for s in ["2/2", "0/2", "1/2", "NA"]
        if any((r.get("strict_status") == s) for r in run_rows_list)
    }

    lane_strict_counts = Counter(str(l.get("strict_status")) for l in lane_rows)
    lane_regime_counts = Counter(str(l.get("lane_regime_class")) for l in lane_rows)

    positive_examples = [
        l for l in lane_rows if l.get("strict_status") == "2/2"
    ]
    positive_examples = sorted(positive_examples, key=lambda x: (x["family_label"], x["anchor"], x["xi"], x["z"]))[:6]
    dark_examples = [
        l for l in lane_rows if l.get("strict_status") == "0/2"
    ]
    dark_examples = sorted(dark_examples, key=lambda x: (x["family_label"], x["anchor"], x["xi"], x["z"]))[:6]

    checks = {
        "primary_runs_148": len(run_rows_list) == 148,
        "primary_lanes_74": len(lane_rows) == 74,
        "telemetry_parsed_for_all_runs": telemetry_parsed == len(run_rows_list) and telemetry_missing == 0,
        "lane_two_reruns_each": all(int(l.get("reruns") or 0) == 2 for l in lane_rows),
        "lane_strict_counts_expected": (
            int(lane_strict_counts.get("2/2", 0)) == 14
            and int(lane_strict_counts.get("0/2", 0)) == 60
            and int(lane_strict_counts.get("1/2", 0)) == 0
        ),
        "all_pass": False,
        "source_rows_seen_total": total_rows_seen,
        "telemetry_missing_count": telemetry_missing,
    }
    checks["all_pass"] = (
        checks["primary_runs_148"]
        and checks["primary_lanes_74"]
        and checks["telemetry_parsed_for_all_runs"]
        and checks["lane_two_reruns_each"]
    )

    report = {
        "schema_id": "p24f_17_19_a2_time_structured_feedback_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19_post_a2_priority3",
            "coverage_basis": "a2_primary_execute_coverage_t1_t2_t5_only",
            "non_promotion": True,
            "question": "time-structured feedback-active regime structure across completed A2 primary execute coverage",
        },
        "inputs": {k: _rel(v) for k, v in rows_paths.items()} | {f"{k}_summary": _rel(v) for k, v in summary_paths.items()},
        "outputs": {
            "primary_base_lanes_total": len(lane_rows),
            "primary_runs_total": len(run_rows_list),
            "lane_strict_distribution": _counter_to_dict(lane_strict_counts),
            "lane_regime_distribution": _counter_to_dict(lane_regime_counts),
            "family_summaries": family_summaries,
            "family_anchor_summaries": family_anchor_summaries,
            "strict_status_summaries": strict_status_summary,
            "family_first_split_histograms": family_first_split_hists,
            "strict_status_first_split_histograms": strict_first_split_hists,
        },
        "positive_lane_examples": positive_examples,
        "dark_lane_examples": dark_examples,
        "run_rows": run_rows_list,
        "lane_rows": lane_rows,
        "checks": checks,
        "interpretation_note": {
            "bounded": "descriptive trajectory analysis only; tranche-authoritative outcomes preserved; no topology/causal promotion",
            "focus": "onset timing, episode persistence, and run/lane regime classes across A2 primary execute coverage",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_a2_time_structured_feedback_v1.json"
    md_path = reports / "p24f_17_19_a2_time_structured_feedback_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md: list[str] = []
    md.append("# 24F 17.19 - Priority #3: Time-Structured Feedback-Active Analysis (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- primary_base_lanes={len(lane_rows)}")
    md.append(f"- primary_runs={len(run_rows_list)}")
    md.append(f"- lane_strict_distribution={json.dumps(_counter_to_dict(lane_strict_counts), sort_keys=True)}")
    md.append(f"- lane_regime_distribution={json.dumps(_counter_to_dict(lane_regime_counts), sort_keys=True)}")
    md.append("")
    md.append("Family summaries:")
    for fam, summary in family_summaries.items():
        md.append(f"- {fam}: {json.dumps(summary, sort_keys=True)}")
    md.append("Family first-split histograms:")
    for fam, hist in family_first_split_hists.items():
        md.append(f"- {fam}: {json.dumps(hist, sort_keys=True)}")
    md.append("")
    md.append("Strict-status summaries:")
    for s, summary in strict_status_summary.items():
        md.append(f"- {s}: {json.dumps(summary, sort_keys=True)}")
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
