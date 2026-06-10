#!/usr/bin/env python3
"""Build 24F 17.19 priority-1 artifact: within-cell1 positive-vs-dark contrast."""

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

DEFAULT_T1_A = ROOT / "outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_B = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_C = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-cell1-contrast-2026-04-08-r1"

NAME_RE = re.compile(
    r"^execute_l1_cell1_baseline_(?P<anchor>anchor[abc])_da\d+_s\d+_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_\d+$"
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--t1-anchora", default=str(DEFAULT_T1_A))
    p.add_argument("--t1-anchorb", default=str(DEFAULT_T1_B))
    p.add_argument("--t1-anchorc", default=str(DEFAULT_T1_C))
    p.add_argument("--out-root", default=DEFAULT_OUT)
    return p.parse_args()


def _read_rows(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data.get("rows")
    if not isinstance(rows, list):
        raise ValueError(f"rows missing in {path}")
    return rows


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _mean(values: list[float]) -> float:
    return float(mean(values)) if values else 0.0


def _status_from_runs(split_counts: list[int]) -> str:
    if not split_counts:
        return "NA"
    positives = sum(1 for v in split_counts if v > 0)
    if positives == len(split_counts):
        return "2/2" if len(split_counts) == 2 else f"{positives}/{len(split_counts)}"
    if positives == 0:
        return "0/2" if len(split_counts) == 2 else f"0/{len(split_counts)}"
    return "1/2" if len(split_counts) == 2 else f"{positives}/{len(split_counts)}"


def main() -> None:
    args = parse_args()
    in_paths = {
        "anchora": Path(args.t1_anchora).resolve(),
        "anchorb": Path(args.t1_anchorb).resolve(),
        "anchorc": Path(args.t1_anchorc).resolve(),
    }
    for p in in_paths.values():
        if not p.exists():
            raise FileNotFoundError(p)

    runs_by_lane: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    skipped = 0
    total_rows = 0

    for anchor, path in in_paths.items():
        rows = _read_rows(path)
        for row in rows:
            total_rows += 1
            name = str(row.get("name") or "")
            m = NAME_RE.match(name)
            if not m:
                skipped += 1
                continue
            lane_key = (m.group("anchor"), m.group("xi"), m.group("z"))
            runs_by_lane[lane_key].append(
                {
                    "name": name,
                    "split_executed_count": int(row.get("split_executed_count") or 0),
                    "feedback_active_fraction": float(row.get("feedback_active_fraction") or 0.0),
                    "feedback_core_coupling_applied_fraction": float(
                        row.get("feedback_core_coupling_applied_fraction") or 0.0
                    ),
                    "cumulative_daughter_count_max": float(row.get("cumulative_daughter_count_max") or 0.0),
                    "cumulative_support_budget_used_max": float(
                        row.get("cumulative_support_budget_used_max") or 0.0
                    ),
                }
            )

    lane_rows: list[dict[str, Any]] = []
    for (anchor, xi, z), runs in sorted(runs_by_lane.items()):
        split_counts = [r["split_executed_count"] for r in runs]
        strict = _status_from_runs(split_counts)
        lane_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "reruns": len(runs),
                "strict_status": strict,
                "split_executed_count_runs": split_counts,
                "split_executed_count_total": int(sum(split_counts)),
                "feedback_active_fraction_mean": _mean([r["feedback_active_fraction"] for r in runs]),
                "feedback_core_coupling_applied_fraction_mean": _mean(
                    [r["feedback_core_coupling_applied_fraction"] for r in runs]
                ),
                "cumulative_daughter_count_max_mean": _mean([r["cumulative_daughter_count_max"] for r in runs]),
                "cumulative_support_budget_used_max_mean": _mean(
                    [r["cumulative_support_budget_used_max"] for r in runs]
                ),
            }
        )

    positives = [r for r in lane_rows if r["strict_status"] == "2/2"]
    dark = [r for r in lane_rows if r["strict_status"] == "0/2"]
    mixed = [r for r in lane_rows if r["strict_status"] not in {"2/2", "0/2"}]

    def _group_mean(rows: list[dict[str, Any]], key: str) -> float:
        return _mean([float(r.get(key) or 0.0) for r in rows])

    metrics = [
        "feedback_active_fraction_mean",
        "feedback_core_coupling_applied_fraction_mean",
        "split_executed_count_total",
        "cumulative_daughter_count_max_mean",
        "cumulative_support_budget_used_max_mean",
    ]
    metric_contrast = {}
    for m in metrics:
        p = _group_mean(positives, m)
        d = _group_mean(dark, m)
        metric_contrast[m] = {"positive_mean": p, "dark_mean": d, "delta_positive_minus_dark": p - d}

    anchor_status_counts: dict[str, dict[str, int]] = {}
    for anchor in ("anchora", "anchorb", "anchorc"):
        ctr = Counter(r["strict_status"] for r in lane_rows if r["anchor"] == anchor)
        anchor_status_counts[anchor] = {"2/2": int(ctr.get("2/2", 0)), "0/2": int(ctr.get("0/2", 0)), "1/2": int(ctr.get("1/2", 0))}

    by_tuple: dict[tuple[str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in lane_rows:
        by_tuple[(r["xi"], r["z"])][r["anchor"]] = r

    triplets = []
    for (xi, z), amap in sorted(by_tuple.items()):
        if {"anchora", "anchorb", "anchorc"} - set(amap.keys()):
            continue
        ra = amap["anchora"]
        rb = amap["anchorb"]
        rc = amap["anchorc"]
        triplets.append(
            {
                "xi": xi,
                "z": z,
                "strict_triplet": [ra["strict_status"], rb["strict_status"], rc["strict_status"]],
                "feedback_triplet_mean": [
                    ra["feedback_active_fraction_mean"],
                    rb["feedback_active_fraction_mean"],
                    rc["feedback_active_fraction_mean"],
                ],
                "split_total_triplet": [
                    ra["split_executed_count_total"],
                    rb["split_executed_count_total"],
                    rc["split_executed_count_total"],
                ],
            }
        )

    triplet_pattern_counts = Counter(tuple(t["strict_triplet"]) for t in triplets)
    dominant_patterns = [{"pattern": list(p), "count": int(c)} for p, c in triplet_pattern_counts.most_common()]

    report = {
        "schema_id": "p24f_17_19_cell1_positive_dark_contrast_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "24f_17_19_post_a2_priority1_cell1_contrast",
            "family_scope": "cell1_baseline_only",
            "source_scope": "A2_T1_execute_closure_rows",
        },
        "inputs": {
            "t1_anchora_rows": _rel(in_paths["anchora"]),
            "t1_anchorb_rows": _rel(in_paths["anchorb"]),
            "t1_anchorc_rows": _rel(in_paths["anchorc"]),
        },
        "outputs": {
            "cell1_base_lanes_total": len(lane_rows),
            "cell1_run_rows_total": int(sum(r["reruns"] for r in lane_rows)),
            "positives_2of2": len(positives),
            "dark_0of2": len(dark),
            "mixed_1of2_or_other": len(mixed),
        },
        "anchor_status_counts": anchor_status_counts,
        "metric_contrast_positive_vs_dark": metric_contrast,
        "cell1_anchor_triplets": triplets,
        "triplet_pattern_counts": dominant_patterns,
        "cell1_lane_rows": lane_rows,
        "checks": {
            "parsed_rows_gt_zero": len(lane_rows) > 0,
            "expected_cell1_lane_count_27": len(lane_rows) == 27,
            "expected_cell1_run_count_54": int(sum(r["reruns"] for r in lane_rows)) == 54,
            "anchors_have_9_lanes_each": all(sum(1 for r in lane_rows if r["anchor"] == a) == 9 for a in ("anchora", "anchorb", "anchorc")),
            "no_mixed_status_in_current_cell1_scope": len(mixed) == 0,
            "all_pass": (
                len(lane_rows) == 27
                and int(sum(r["reruns"] for r in lane_rows)) == 54
                and all(sum(1 for r in lane_rows if r["anchor"] == a) == 9 for a in ("anchora", "anchorb", "anchorc"))
            ),
            "skipped_non_cell1_or_nonmatching_rows": skipped,
            "total_source_rows_seen": total_rows,
        },
        "interpretation_note": {
            "core": "Within fixed family `cell1`, execute competence is structured and anchor-redistributed, not uniformly on/off.",
            "bounded": "Descriptive-only contrast; tranche-authoritative outcomes are not overridden.",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    json_path = reports / "p24f_17_19_cell1_positive_dark_contrast_v1.json"
    md_path = reports / "p24f_17_19_cell1_positive_dark_contrast_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    lines = []
    lines.append("# 24F 17.19 - Priority #1: Cell1 Positive-vs-Dark Contrast (v1)")
    lines.append("")
    lines.append("Status:")
    lines.append(f"- all_pass={report['checks']['all_pass']}")
    lines.append(f"- base_lanes={report['outputs']['cell1_base_lanes_total']}")
    lines.append(f"- run_rows={report['outputs']['cell1_run_rows_total']}")
    lines.append(f"- positives_2/2={report['outputs']['positives_2of2']}")
    lines.append(f"- dark_0/2={report['outputs']['dark_0of2']}")
    lines.append("")
    lines.append("Anchor strict counts:")
    for a in ("anchora", "anchorb", "anchorc"):
        c = anchor_status_counts[a]
        lines.append(f"- {a}: 2/2={c['2/2']}, 0/2={c['0/2']}, 1/2={c['1/2']}")
    lines.append("")
    lines.append("Metric contrast (positive minus dark):")
    for key, vals in metric_contrast.items():
        lines.append(
            f"- {key}: +{vals['delta_positive_minus_dark']:.6f} (pos={vals['positive_mean']:.6f}, dark={vals['dark_mean']:.6f})"
        )
    lines.append("")
    lines.append("Strict-triplet pattern counts (a,b,c):")
    for row in dominant_patterns:
        lines.append(f"- {tuple(row['pattern'])}: {row['count']}")
    lines.append("")
    lines.append("Interpretation note:")
    lines.append(f"- {report['interpretation_note']['core']}")
    lines.append(f"- {report['interpretation_note']['bounded']}")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[ok] wrote {json_path}")
    print(f"[ok] wrote {md_path}")
    print(f"[ok] checks.all_pass={report['checks']['all_pass']}")


if __name__ == "__main__":
    main()

