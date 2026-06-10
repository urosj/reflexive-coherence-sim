#!/usr/bin/env python3
"""Compare 24F-A2 vs 24F-B1-R1 execute outcomes for cell1 lanes.

Scope:
- Family: cell1 only (R1 core)
- Comparator: A2 execute (homeostat=domain) vs B1-R1 execute (homeostat=off)
- Match key: (anchor, xi, z)
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
B1_SUMMARY_BY_ANCHOR = {
    "anchora": ROOT
    / "outputs/p22/S24f-b1-r1-cell1-execute-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    "anchorb": ROOT
    / "outputs/p22/S24f-b1-r1-cell1-execute-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    "anchorc": ROOT
    / "outputs/p22/S24f-b1-r1-cell1-execute-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
}
A2_ATLAS_PATH = (
    ROOT
    / "outputs/p22/S24f-a2-17_19-regime-atlas-2026-04-08-r1/reports/p24f_17_19_a2_regime_atlas_v1.json"
)

CASE_RE = re.compile(
    r"^execute_(?P<family>l[0-9]+_[a-z0-9_]+)_(?P<anchor>anchor[abc])_da(?P<da>\d+)_s(?P<s>\d{3})_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<r>\d+)_\d+$"
)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _safe_mean(vals: list[float]) -> float | None:
    if not vals:
        return None
    return float(sum(vals) / len(vals))


def _strict_status(pos_runs: int, total_runs: int) -> str:
    if total_runs <= 0:
        return "NA"
    if pos_runs == total_runs:
        return f"{total_runs}/{total_runs}"
    if pos_runs == 0:
        return f"0/{total_runs}"
    return f"{pos_runs}/{total_runs}"


def build_compare() -> dict[str, Any]:
    # Parse B1-R1 execute summaries.
    run_rows: list[dict[str, Any]] = []
    pass_basic_total = 0
    case_total = 0
    case_parse_fail = 0

    for anchor, path in B1_SUMMARY_BY_ANCHOR.items():
        summary = _load_json(path)
        for case in summary.get("cases", []):
            case_total += 1
            if bool(case.get("pass_basic")):
                pass_basic_total += 1
            m = CASE_RE.match(str(case.get("name") or ""))
            if not m:
                case_parse_fail += 1
                continue

            focus = case.get("run_summary_focus") or {}
            split_counts = focus.get("appendix_c_split_status_counts") or {}
            split_executed = int(split_counts.get("split_executed", 0) or 0)
            feedback_frac = float(focus.get("appendix_c_split_feedback_active_fraction", 0.0) or 0.0)
            split_action_frac = float(focus.get("appendix_c_split_execute_action_fraction", 0.0) or 0.0)

            run_rows.append(
                {
                    "anchor": anchor,
                    "xi": m.group("xi"),
                    "z": m.group("z"),
                    "rerun": int(m.group("r")),
                    "case_name": case.get("name"),
                    "split_executed_count": split_executed,
                    "feedback_active_fraction": feedback_frac,
                    "split_execute_action_fraction": split_action_frac,
                    "positive_run": split_executed > 0,
                    "returncode": int(case.get("returncode", -1)),
                }
            )

    # Group into lane keys.
    lanes: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in run_rows:
        lanes[(r["anchor"], r["xi"], r["z"])].append(r)

    lane_rows: list[dict[str, Any]] = []
    strict_counts_total: Counter[str] = Counter()
    strict_counts_by_anchor: dict[str, Counter[str]] = {
        "anchora": Counter(),
        "anchorb": Counter(),
        "anchorc": Counter(),
    }

    feedback_means_by_anchor: dict[str, float | None] = {}
    split_action_means_by_anchor: dict[str, float | None] = {}

    for anchor in ("anchora", "anchorb", "anchorc"):
        anchor_runs = [r for r in run_rows if r["anchor"] == anchor]
        feedback_means_by_anchor[anchor] = _safe_mean([float(r["feedback_active_fraction"]) for r in anchor_runs])
        split_action_means_by_anchor[anchor] = _safe_mean([float(r["split_execute_action_fraction"]) for r in anchor_runs])

    for (anchor, xi, z), rows in sorted(lanes.items()):
        rows_sorted = sorted(rows, key=lambda x: x["rerun"])
        pos = sum(1 for x in rows_sorted if x["positive_run"])
        total = len(rows_sorted)
        strict = _strict_status(pos, total)
        strict_counts_total[strict] += 1
        strict_counts_by_anchor[anchor][strict] += 1

        lane_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "reruns": total,
                "positive_runs": pos,
                "strict_status": strict,
                "feedback_active_fraction_mean": _safe_mean([float(x["feedback_active_fraction"]) for x in rows_sorted]),
                "split_execute_action_fraction_mean": _safe_mean([float(x["split_execute_action_fraction"]) for x in rows_sorted]),
                "all_returncode_zero": all(int(x["returncode"]) == 0 for x in rows_sorted),
            }
        )

    # Load A2 atlas strict statuses.
    atlas = _load_json(A2_ATLAS_PATH)
    a2_lane_status: dict[tuple[str, str, str], str] = {}
    a2_primary_class: dict[tuple[str, str, str], str | None] = {}
    for row in atlas.get("atlas_rows", []):
        if row.get("family_label") != "cell1":
            continue
        if row.get("row_origin") != "execute_lane":
            continue
        key = (str(row.get("anchor")), str(row.get("xi")), str(row.get("z")))
        a2_lane_status[key] = str(row.get("strict_status"))
        a2_primary_class[key] = row.get("atlas_primary_class")

    transitions_total: Counter[str] = Counter()
    transitions_by_anchor: dict[str, Counter[str]] = {
        "anchora": Counter(),
        "anchorb": Counter(),
        "anchorc": Counter(),
    }
    flip_0_to_2 = 0

    joined_lane_rows: list[dict[str, Any]] = []
    for lane in lane_rows:
        key = (lane["anchor"], lane["xi"], lane["z"])
        a2s = a2_lane_status.get(key, "NA")
        b1s = lane["strict_status"]
        trans = f"{a2s}->{b1s}"
        transitions_total[trans] += 1
        transitions_by_anchor[lane["anchor"]][trans] += 1
        if a2s == "0/2" and b1s == "2/2":
            flip_0_to_2 += 1

        joined_lane_rows.append(
            {
                **lane,
                "a2_strict_status": a2s,
                "a2_primary_class": a2_primary_class.get(key),
                "transition": trans,
            }
        )

    # Fixed tuple triplets across anchors.
    anchor_order = ["anchora", "anchorb", "anchorc"]
    tuple_rows: list[dict[str, Any]] = []
    for xi in ("040", "070", "100"):
        for z in ("100", "150", "200"):
            a2_trip = []
            b1_trip = []
            complete = True
            for a in anchor_order:
                key = (a, xi, z)
                a2_trip.append(a2_lane_status.get(key, "NA"))
                lane = next((x for x in lane_rows if x["anchor"] == a and x["xi"] == xi and x["z"] == z), None)
                if lane is None:
                    complete = False
                    b1_trip.append("NA")
                else:
                    b1_trip.append(lane["strict_status"])
            tuple_rows.append(
                {
                    "xi": xi,
                    "z": z,
                    "triplet_complete": complete,
                    "a2_triplet": "|".join(a2_trip),
                    "b1_triplet": "|".join(b1_trip),
                    "selector_event_a2": len(set(a2_trip)) > 1,
                    "selector_event_b1": len(set(b1_trip)) > 1,
                }
            )

    tuple_complete_rows = [r for r in tuple_rows if r["triplet_complete"]]
    tuple_selector_a2 = sum(1 for r in tuple_complete_rows if r["selector_event_a2"])
    tuple_selector_b1 = sum(1 for r in tuple_complete_rows if r["selector_event_b1"])

    checks = {
        "all_pass": True,
        "check_rows": [
            {
                "id": "B1R1EX-K1",
                "assertion": "B1-R1 execute coverage complete for cell1",
                "pass": len(run_rows) == 54 and len(lane_rows) == 27,
                "evidence": {"runs": len(run_rows), "lanes": len(lane_rows)},
            },
            {
                "id": "B1R1EX-K2",
                "assertion": "all execute cases pass basic/returncode discipline",
                "pass": pass_basic_total == case_total and all(r["returncode"] == 0 for r in run_rows),
                "evidence": {"pass_basic_total": pass_basic_total, "case_total": case_total},
            },
            {
                "id": "B1R1EX-K3",
                "assertion": "strict lane status is 2/2 across all anchors in B1-R1",
                "pass": strict_counts_total.get("2/2", 0) == 27 and sum(strict_counts_total.values()) == 27,
                "evidence": {
                    "strict_counts_total": dict(strict_counts_total),
                    "strict_counts_by_anchor": {k: dict(v) for k, v in strict_counts_by_anchor.items()},
                },
            },
            {
                "id": "B1R1EX-K4",
                "assertion": "A2 comparator join complete for all cell1 lane keys",
                "pass": len(a2_lane_status) == 27 and len(joined_lane_rows) == 27,
                "evidence": {"a2_lane_keys": len(a2_lane_status), "joined_lane_rows": len(joined_lane_rows)},
            },
            {
                "id": "B1R1EX-K5",
                "assertion": "A2->B1 transition surface quantifies class lift and selector collapse",
                "pass": flip_0_to_2 >= 1 and tuple_selector_b1 < tuple_selector_a2,
                "evidence": {
                    "transition_total": dict(transitions_total),
                    "flip_0_to_2": flip_0_to_2,
                    "tuple_selector_a2": tuple_selector_a2,
                    "tuple_selector_b1": tuple_selector_b1,
                },
            },
            {
                "id": "B1R1EX-K6",
                "assertion": "case-name parser coverage complete",
                "pass": case_parse_fail == 0,
                "evidence": {"case_parse_fail": case_parse_fail, "case_total": case_total},
            },
        ],
    }
    checks["all_pass"] = all(bool(r["pass"]) for r in checks["check_rows"])

    report = {
        "schema_id": "p24f_b1_r1_a2_execute_compare_v1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "scope": {
            "paper": "24F",
            "batch": "24F-B1",
            "run": "R1-cell1",
            "question": "how does execute competence shift from A2(homeostat=domain) to B1-R1(homeostat=off) on matched cell1 lanes",
        },
        "inputs": {
            "b1_execute_summaries": {k: str(v) for k, v in B1_SUMMARY_BY_ANCHOR.items()},
            "a2_regime_atlas": str(A2_ATLAS_PATH),
        },
        "coverage": {
            "run_rows": len(run_rows),
            "lane_rows": len(lane_rows),
            "case_total": case_total,
            "pass_basic_total": pass_basic_total,
            "case_parse_fail": case_parse_fail,
        },
        "b1_execute_surface": {
            "strict_counts_total": dict(strict_counts_total),
            "strict_counts_by_anchor": {k: dict(v) for k, v in strict_counts_by_anchor.items()},
            "feedback_active_fraction_mean_by_anchor": feedback_means_by_anchor,
            "split_execute_action_fraction_mean_by_anchor": split_action_means_by_anchor,
        },
        "a2_to_b1_transition": {
            "transition_counts_total": dict(transitions_total),
            "transition_counts_by_anchor": {k: dict(v) for k, v in transitions_by_anchor.items()},
            "flip_0_to_2_total": flip_0_to_2,
            "flip_2_to_0_total": int(transitions_total.get("2/2->0/2", 0)),
        },
        "fixed_tuple_triplets": {
            "tuple_rows": tuple_rows,
            "selector_events_a2_full_tuples": tuple_selector_a2,
            "selector_events_b1_full_tuples": tuple_selector_b1,
            "full_tuple_count": len(tuple_complete_rows),
        },
        "lane_rows": joined_lane_rows,
        "checks": checks,
        "interpretation_note": {
            "class_shift": "B1-R1 homeostat-off lifts all previously dark cell1 A2 lanes to strict 2/2 while retaining already-positive lanes",
            "anchor_effect": "A2 anchor redistribution collapses under B1-R1 for cell1 (all fixed tuples become 2/2|2/2|2/2)",
            "scope_boundary": "execute competence read only; no topology transition claim",
        },
    }
    return report


def _build_md(report: dict[str, Any]) -> str:
    s = report["b1_execute_surface"]
    t = report["a2_to_b1_transition"]
    f = report["fixed_tuple_triplets"]
    lines: list[str] = []
    lines.append("# 24F-B1-R1 A2->B1 Execute Compare (cell1) v1")
    lines.append("")
    lines.append("## Coverage")
    lines.append(f"- run rows: `{report['coverage']['run_rows']}`")
    lines.append(f"- lane rows: `{report['coverage']['lane_rows']}`")
    lines.append(f"- pass_basic: `{report['coverage']['pass_basic_total']}/{report['coverage']['case_total']}`")
    lines.append("")
    lines.append("## B1-R1 Execute Surface")
    lines.append(f"- strict total: `{json.dumps(s['strict_counts_total'], sort_keys=True)}`")
    lines.append(f"- strict by anchor: `{json.dumps(s['strict_counts_by_anchor'], sort_keys=True)}`")
    lines.append(f"- feedback_active_fraction means: `{json.dumps(s['feedback_active_fraction_mean_by_anchor'], sort_keys=True)}`")
    lines.append("")
    lines.append("## A2 -> B1 Transition")
    lines.append(f"- transitions total: `{json.dumps(t['transition_counts_total'], sort_keys=True)}`")
    lines.append(f"- transitions by anchor: `{json.dumps(t['transition_counts_by_anchor'], sort_keys=True)}`")
    lines.append(f"- flips `0/2 -> 2/2`: `{t['flip_0_to_2_total']}`")
    lines.append(f"- flips `2/2 -> 0/2`: `{t['flip_2_to_0_total']}`")
    lines.append("")
    lines.append("## Fixed-Tuple Selector Surface")
    lines.append(f"- full tuples: `{f['full_tuple_count']}`")
    lines.append(f"- selector events A2: `{f['selector_events_a2_full_tuples']}`")
    lines.append(f"- selector events B1-R1: `{f['selector_events_b1_full_tuples']}`")
    lines.append("")
    lines.append("## Bounded Interpretation")
    lines.append("1. For `cell1`, `homeostat=off` in B1-R1 lifts all A2-dark lanes to strict `2/2` while preserving A2-positive lanes.")
    lines.append("2. A2 anchor-redistributed competence patterns collapse to uniform `2/2|2/2|2/2` fixed-tuple triplets in B1-R1.")
    lines.append("3. This is an execute-competence comparator read only (no topology promotion).")
    lines.append("")
    lines.append("## Checks")
    for row in report["checks"]["check_rows"]:
        status = "PASS" if row["pass"] else "FAIL"
        lines.append(f"- `{row['id']}`: **{status}** - {row['assertion']}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build 24F-B1-R1 A2->B1 execute compare report")
    ap.add_argument("--out-dir", default="outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports")
    args = ap.parse_args()

    out_dir = ROOT / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    report = build_compare()
    json_path = out_dir / "p24f_b1_r1_a2_execute_compare_v1.json"
    md_path = out_dir / "p24f_b1_r1_a2_execute_compare_v1.md"
    _write_json(json_path, report)
    md_path.write_text(_build_md(report), encoding="utf-8")

    print(json.dumps({
        "json": str(json_path),
        "md": str(md_path),
        "all_pass": report["checks"]["all_pass"],
        "strict_total": report["b1_execute_surface"]["strict_counts_total"],
        "transitions": report["a2_to_b1_transition"]["transition_counts_total"],
        "flip_0_to_2_total": report["a2_to_b1_transition"]["flip_0_to_2_total"],
        "selector_events_a2": report["fixed_tuple_triplets"]["selector_events_a2_full_tuples"],
        "selector_events_b1": report["fixed_tuple_triplets"]["selector_events_b1_full_tuples"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
