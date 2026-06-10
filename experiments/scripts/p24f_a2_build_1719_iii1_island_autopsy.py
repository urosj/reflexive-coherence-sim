#!/usr/bin/env python3
"""Build 24F 17.19 priority-2 artifact: iii1 positive-island autopsy."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_T1_A_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_B_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_T1_C_ROWS = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"

DEFAULT_T1_A_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t1-anchora-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T1_B_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorb-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"
DEFAULT_T1_C_SUMMARY = ROOT / "outputs/p22/S24f-a2-execute-t1-anchorc-1000steps-2026-04-07-r1/reports/p22_j7_custom_family_source_summary_v1.json"

DEFAULT_PREP_STRUCT = ROOT / "outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.json"
DEFAULT_T3_MANIFEST = ROOT / "experiments/configs/p24f_a2_execute_t3_manifest_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-iii1-island-autopsy-2026-04-08-r1"

NAME_RE = re.compile(
    r"^execute_l3_iii1_bridge_(?P<anchor>anchor[abc])_da\d+_s\d+_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_\d+$"
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--t1-anchora-rows", default=str(DEFAULT_T1_A_ROWS))
    p.add_argument("--t1-anchorb-rows", default=str(DEFAULT_T1_B_ROWS))
    p.add_argument("--t1-anchorc-rows", default=str(DEFAULT_T1_C_ROWS))
    p.add_argument("--t1-anchora-summary", default=str(DEFAULT_T1_A_SUMMARY))
    p.add_argument("--t1-anchorb-summary", default=str(DEFAULT_T1_B_SUMMARY))
    p.add_argument("--t1-anchorc-summary", default=str(DEFAULT_T1_C_SUMMARY))
    p.add_argument("--prepare-struct", default=str(DEFAULT_PREP_STRUCT))
    p.add_argument("--t3-manifest", default=str(DEFAULT_T3_MANIFEST))
    p.add_argument("--out-root", default=DEFAULT_OUT)
    return p.parse_args()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _mean(values: list[float | int | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else None


def _status_from_split_counts(split_counts: list[int]) -> str:
    if not split_counts:
        return "NA"
    pos = sum(1 for v in split_counts if v > 0)
    if pos == len(split_counts):
        return "2/2" if len(split_counts) == 2 else f"{pos}/{len(split_counts)}"
    if pos == 0:
        return "0/2" if len(split_counts) == 2 else f"0/{len(split_counts)}"
    return "1/2" if len(split_counts) == 2 else f"{pos}/{len(split_counts)}"


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_name(name: str) -> tuple[str, str, str, int] | None:
    m = NAME_RE.match(name)
    if not m:
        return None
    return (m.group("anchor"), m.group("xi"), m.group("z"), int(m.group("rerun")))


def _episodes_from_step_bool(step_bool: dict[int, bool]) -> dict[str, Any]:
    if not step_bool:
        return {
            "steps_count": 0,
            "active_steps": 0,
            "active_fraction_trace": 0.0,
            "first_active_step": None,
            "episode_count": 0,
            "episode_longest": 0,
            "episode_length_mean": 0.0,
        }
    steps = sorted(step_bool.keys())
    active_steps = [s for s in steps if step_bool[s]]
    first_active = active_steps[0] if active_steps else None
    lengths: list[int] = []
    if active_steps:
        run_len = 1
        for i in range(1, len(active_steps)):
            if active_steps[i] == active_steps[i - 1] + 1:
                run_len += 1
            else:
                lengths.append(run_len)
                run_len = 1
        lengths.append(run_len)
    return {
        "steps_count": len(steps),
        "active_steps": len(active_steps),
        "active_fraction_trace": len(active_steps) / len(steps) if steps else 0.0,
        "first_active_step": first_active,
        "episode_count": len(lengths),
        "episode_longest": max(lengths) if lengths else 0,
        "episode_length_mean": float(mean(lengths)) if lengths else 0.0,
    }


def _telemetry_metrics(path: Path) -> dict[str, Any]:
    step_feedback: dict[int, bool] = {}
    step_status: dict[int, str] = {}
    last_obj: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            last_obj = obj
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

    epi = _episodes_from_step_bool(step_feedback)
    split_steps = sorted([s for s, st in step_status.items() if st == "split_executed"])
    non_none_steps = sorted([s for s, st in step_status.items() if st and st != "none"])
    tail = last_obj or {}
    return {
        "feedback_active_fraction_trace": epi["active_fraction_trace"],
        "first_feedback_active_step": epi["first_active_step"],
        "feedback_episode_count": epi["episode_count"],
        "feedback_episode_longest": epi["episode_longest"],
        "feedback_episode_length_mean": epi["episode_length_mean"],
        "first_split_executed_step": split_steps[0] if split_steps else None,
        "split_executed_step_count": len(split_steps),
        "semantic_non_none_step_count": len(non_none_steps),
        "rb_term_metric_update_norm_tail200_mean": tail.get("rb_term_metric_update_norm_tail200_mean"),
        "rb_term_metric_update_norm_early200_mean": tail.get("rb_term_metric_update_norm_early200_mean"),
        "rb_injection_norm_tail200_mean": tail.get("rb_injection_norm_tail200_mean"),
    }


def _contrast(a: list[dict[str, Any]], b: list[dict[str, Any]], keys: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k in keys:
        am = _mean([x.get(k) for x in a])
        bm = _mean([x.get(k) for x in b])
        out[k] = {
            "a_mean": am,
            "b_mean": bm,
            "delta_a_minus_b": (am - bm) if (am is not None and bm is not None) else None,
            "a_n": len([x for x in a if x.get(k) is not None]),
            "b_n": len([x for x in b if x.get(k) is not None]),
        }
    return out


def main() -> None:
    args = parse_args()
    rows_paths = {
        "anchora": Path(args.t1_anchora_rows).resolve(),
        "anchorb": Path(args.t1_anchorb_rows).resolve(),
        "anchorc": Path(args.t1_anchorc_rows).resolve(),
    }
    src_paths = {
        "anchora": Path(args.t1_anchora_summary).resolve(),
        "anchorb": Path(args.t1_anchorb_summary).resolve(),
        "anchorc": Path(args.t1_anchorc_summary).resolve(),
    }
    prep_path = Path(args.prepare_struct).resolve()
    t3_manifest_path = Path(args.t3_manifest).resolve()
    for p in [*rows_paths.values(), *src_paths.values(), prep_path, t3_manifest_path]:
        if not p.exists():
            raise FileNotFoundError(p)

    # Build run rows.
    run_rows: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    for p in rows_paths.values():
        rows = (_read_json(p).get("rows") or [])
        for r in rows:
            name = str(r.get("name") or "")
            parsed = _parse_name(name)
            if not parsed:
                continue
            anchor, xi, z, rerun = parsed
            run_rows[(anchor, xi, z, rerun)] = {
                "name": name,
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "rerun": rerun,
                "split_executed_count": int(r.get("split_executed_count") or 0),
                "feedback_active_fraction_closure": float(r.get("feedback_active_fraction") or 0.0),
                "feedback_core_coupling_applied_fraction_closure": float(
                    r.get("feedback_core_coupling_applied_fraction") or 0.0
                ),
            }

    # telemetry mapping
    telemetry_by_name: dict[str, str] = {}
    for p in src_paths.values():
        for c in (_read_json(p).get("cases") or []):
            name = str(c.get("name") or "")
            if _parse_name(name) is None:
                continue
            tp = c.get("telemetry_path")
            if isinstance(tp, str) and tp:
                telemetry_by_name[name] = tp

    telemetry_parsed = 0
    for row in run_rows.values():
        tp = telemetry_by_name.get(row["name"])
        row["telemetry_path"] = tp
        if tp:
            row.update(_telemetry_metrics(Path(tp)))
            telemetry_parsed += 1

    # prepare linkage
    prep = _read_json(prep_path).get("per_run_matrix") or []
    prep_map: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    for pr in prep:
        if str(pr.get("family_label")) != "iii1":
            continue
        key = (str(pr.get("anchor")), str(pr.get("xi")), str(pr.get("z")), int(pr.get("rerun")))
        prep_map[key] = pr
    prep_linked = 0
    for key, row in run_rows.items():
        pr = prep_map.get(key)
        if pr is None:
            continue
        prep_linked += 1
        a2 = pr.get("a2_feature_values") or {}
        dr = pr.get("delta_rel") or {}
        row["prepare_a2_rb_vs_grad_mean"] = a2.get("rb_vs_grad_mean")
        row["prepare_delta_rel_rb_vs_grad_mean"] = dr.get("rb_vs_grad_mean")
        row["prepare_a2_first_exec_eligible_step"] = a2.get("first_exec_eligible_step")
        row["prepare_a2_p2r_C_mean"] = a2.get("p2r_C_mean")
        row["prepare_a2_Rg_C_mean"] = a2.get("Rg_C_mean")
        row["prepare_a2_late_decay_ratio"] = a2.get("late_decay_ratio")

    # lane status
    lanes: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in run_rows.values():
        lanes[(r["anchor"], r["xi"], r["z"])].append(r)
    lane_rows = []
    for (anchor, xi, z), rr in sorted(lanes.items()):
        strict = _status_from_split_counts([int(x["split_executed_count"]) for x in rr])
        lane_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "strict_status": strict,
                "reruns": len(rr),
                "run_names": [x["name"] for x in sorted(rr, key=lambda y: y["rerun"])],
            }
        )
        for r in rr:
            r["strict_status"] = strict

    positives = [l for l in lane_rows if l["strict_status"] == "2/2"]
    darks = [l for l in lane_rows if l["strict_status"] == "0/2"]
    mixed = [l for l in lane_rows if l["strict_status"] not in {"2/2", "0/2"}]

    primary = positives[0] if positives else None
    primary_neighbors = []
    same_tuple_cross_anchor = []
    primary_run_rows = []
    neighbor_run_rows = []
    cross_anchor_run_rows = []
    cross_anchor_other_run_rows = []

    if primary is not None:
        pa, pxi, pz = primary["anchor"], primary["xi"], primary["z"]
        pxi_n, pz_n = int(pxi), int(pz)
        # nearest dark within same anchor
        candidates = [d for d in darks if d["anchor"] == pa]
        candidates.sort(key=lambda d: (abs(int(d["xi"]) - pxi_n) + abs(int(d["z"]) - pz_n), d["xi"], d["z"]))
        primary_neighbors = []
        for d in candidates[:4]:
            dist = abs(int(d["xi"]) - pxi_n) + abs(int(d["z"]) - pz_n)
            dd = dict(d)
            dd["manhattan_distance"] = dist
            primary_neighbors.append(dd)

        # same tuple across anchors (if present)
        by_anchor = {r["anchor"]: r for r in lane_rows if r["xi"] == pxi and r["z"] == pz}
        for a in ("anchora", "anchorb", "anchorc"):
            if a in by_anchor:
                same_tuple_cross_anchor.append(by_anchor[a])
            else:
                same_tuple_cross_anchor.append({"anchor": a, "xi": pxi, "z": pz, "strict_status": "NA_context", "reruns": 0})

        primary_run_rows = [r for r in run_rows.values() if r["anchor"] == pa and r["xi"] == pxi and r["z"] == pz]
        for nb in primary_neighbors[:2]:
            neighbor_run_rows.extend([r for r in run_rows.values() if r["anchor"] == nb["anchor"] and r["xi"] == nb["xi"] and r["z"] == nb["z"]])
        for ca in same_tuple_cross_anchor:
            if ca.get("strict_status") in {"2/2", "0/2", "1/2"}:
                rows_for_anchor = [
                    r for r in run_rows.values() if r["anchor"] == ca["anchor"] and r["xi"] == ca["xi"] and r["z"] == ca["z"]
                ]
                cross_anchor_run_rows.extend(rows_for_anchor)
                if ca["anchor"] != pa:
                    cross_anchor_other_run_rows.extend(rows_for_anchor)

    metric_keys = [
        "first_split_executed_step",
        "first_feedback_active_step",
        "feedback_episode_count",
        "feedback_episode_longest",
        "feedback_episode_length_mean",
        "feedback_active_fraction_trace",
        "split_executed_step_count",
        "semantic_non_none_step_count",
        "prepare_a2_rb_vs_grad_mean",
        "prepare_delta_rel_rb_vs_grad_mean",
        "prepare_a2_first_exec_eligible_step",
        "prepare_a2_p2r_C_mean",
    ]
    contrast_primary_vs_neighbors = _contrast(primary_run_rows, neighbor_run_rows, metric_keys) if primary_run_rows and neighbor_run_rows else {}
    contrast_primary_vs_cross_anchor = _contrast(primary_run_rows, cross_anchor_run_rows, metric_keys) if primary_run_rows and cross_anchor_run_rows else {}
    contrast_primary_vs_cross_anchor_other = (
        _contrast(primary_run_rows, cross_anchor_other_run_rows, metric_keys)
        if primary_run_rows and cross_anchor_other_run_rows
        else {}
    )

    # t3 edge context
    t3m = _read_json(t3_manifest_path)
    edge_context = t3m.get("edge_context_rows") or []

    report = {
        "schema_id": "p24f_17_19_iii1_positive_island_autopsy_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "24f_17_19_priority2_iii1_positive_island_autopsy",
            "family_scope": "iii1_bridge_only",
        },
        "inputs": {
            "t1_anchora_rows": _rel(rows_paths["anchora"]),
            "t1_anchorb_rows": _rel(rows_paths["anchorb"]),
            "t1_anchorc_rows": _rel(rows_paths["anchorc"]),
            "t1_anchora_summary": _rel(src_paths["anchora"]),
            "t1_anchorb_summary": _rel(src_paths["anchorb"]),
            "t1_anchorc_summary": _rel(src_paths["anchorc"]),
            "prepare_structural_matrix": _rel(prep_path),
            "t3_manifest": _rel(t3_manifest_path),
        },
        "outputs": {
            "iii1_base_lanes_total": len(lane_rows),
            "iii1_runs_total": len(run_rows),
            "positives_2of2": len(positives),
            "dark_0of2": len(darks),
            "mixed": len(mixed),
            "telemetry_runs_parsed": telemetry_parsed,
            "prepare_runs_linked": prep_linked,
        },
        "primary_positive_island": primary,
        "same_tuple_cross_anchor": same_tuple_cross_anchor,
        "nearest_dark_neighbors_same_anchor": primary_neighbors,
        "contrast_primary_vs_neighbors": contrast_primary_vs_neighbors,
        "contrast_primary_vs_same_tuple_cross_anchor_runs": contrast_primary_vs_cross_anchor,
        "contrast_primary_vs_same_tuple_other_anchor_runs": contrast_primary_vs_cross_anchor_other,
        "edge_context_rows_from_t3_manifest": edge_context,
        "lane_rows": lane_rows,
        "checks": {
            "positive_island_count_is_one": len(positives) == 1,
            "iii1_lane_count_26_expected": len(lane_rows) == 26,
            "iii1_run_count_52_expected": len(run_rows) == 52,
            "telemetry_parsed_all_runs": telemetry_parsed == len(run_rows),
            "prepare_linkage_complete_for_observed_runs": prep_linked == len(run_rows),
            "all_pass": (
                len(positives) == 1
                and len(lane_rows) == 26
                and len(run_rows) == 52
                and telemetry_parsed == len(run_rows)
            ),
        },
        "interpretation_note": {
            "bounded": "descriptive autopsy only; no tranche override, no topology/causal promotion",
            "focus": "single iii1 competence island vs neighboring and cross-anchor dark contexts",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    json_path = reports / "p24f_17_19_iii1_positive_island_autopsy_v1.json"
    md_path = reports / "p24f_17_19_iii1_positive_island_autopsy_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md = []
    md.append("# 24F 17.19 - Priority #2: iii1 Positive-Island Autopsy (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={report['checks']['all_pass']}")
    md.append(f"- lanes={report['outputs']['iii1_base_lanes_total']}")
    md.append(f"- runs={report['outputs']['iii1_runs_total']}")
    md.append(f"- positives_2/2={report['outputs']['positives_2of2']}")
    md.append(f"- dark_0/2={report['outputs']['dark_0of2']}")
    md.append("")
    md.append("Primary island:")
    md.append(f"- {json.dumps(primary, sort_keys=True)}")
    md.append("")
    md.append("Same tuple across anchors:")
    for row in same_tuple_cross_anchor:
        md.append(f"- {json.dumps(row, sort_keys=True)}")
    md.append("")
    md.append("Nearest dark neighbors:")
    for row in primary_neighbors:
        md.append(f"- {json.dumps(row, sort_keys=True)}")
    md.append("")
    md.append("Interpretation note:")
    md.append(f"- {report['interpretation_note']['focus']}")
    md.append(f"- {report['interpretation_note']['bounded']}")
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"[ok] wrote {json_path}")
    print(f"[ok] wrote {md_path}")
    print(f"[ok] checks.all_pass={report['checks']['all_pass']}")


if __name__ == "__main__":
    main()
