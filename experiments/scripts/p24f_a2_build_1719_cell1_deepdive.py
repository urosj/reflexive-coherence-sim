#!/usr/bin/env python3
"""Build 24F 17.19 priority-1 deepdive artifact for cell1 positive-vs-dark lanes."""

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

DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-cell1-deepdive-2026-04-08-r1"

NAME_RE = re.compile(
    r"^execute_l1_cell1_baseline_(?P<anchor>anchor[abc])_da\d+_s\d+_xi(?P<xi>\d{3})_z(?P<z>\d{3})_r(?P<rerun>[12])_\d+$"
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
    p.add_argument("--out-root", default=DEFAULT_OUT)
    return p.parse_args()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _mean(values: list[float | int]) -> float:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else 0.0


def _mean_or_none(values: list[float | int | None]) -> float | None:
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
    active_fraction = len(active_steps) / len(steps) if steps else 0.0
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
        "active_fraction_trace": active_fraction,
        "first_active_step": first_active,
        "episode_count": len(lengths),
        "episode_longest": max(lengths) if lengths else 0,
        "episode_length_mean": _mean(lengths) if lengths else 0.0,
    }


def _telemetry_deep_metrics(path: Path) -> dict[str, Any]:
    step_feedback_active: dict[int, bool] = {}
    step_split_status: dict[int, str] = {}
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
                step_i = int(step)
            except Exception:
                continue

            if step_i not in step_feedback_active:
                step_feedback_active[step_i] = bool(obj.get("appendix_c_split_feedback_active") is True)
            if step_i not in step_split_status:
                status = obj.get("appendix_c_split_status")
                step_split_status[step_i] = str(status) if status is not None else ""

    feedback = _episodes_from_step_bool(step_feedback_active)
    split_executed_steps = sorted([s for s, st in step_split_status.items() if st == "split_executed"])
    semantic_non_none_steps = sorted([s for s, st in step_split_status.items() if st and st != "none"])

    tail = last_obj or {}
    return {
        "feedback_steps_count": feedback["steps_count"],
        "feedback_active_fraction_trace": feedback["active_fraction_trace"],
        "first_feedback_active_step": feedback["first_active_step"],
        "feedback_episode_count": feedback["episode_count"],
        "feedback_episode_longest": feedback["episode_longest"],
        "feedback_episode_length_mean": feedback["episode_length_mean"],
        "first_split_executed_step": split_executed_steps[0] if split_executed_steps else None,
        "split_executed_step_count": len(split_executed_steps),
        "first_semantic_non_none_step": semantic_non_none_steps[0] if semantic_non_none_steps else None,
        "semantic_non_none_step_count": len(semantic_non_none_steps),
        "rb_term_metric_update_norm_tail200_mean": tail.get("rb_term_metric_update_norm_tail200_mean"),
        "rb_term_metric_update_norm_early200_mean": tail.get("rb_term_metric_update_norm_early200_mean"),
        "rb_injection_norm_tail200_mean": tail.get("rb_injection_norm_tail200_mean"),
        "domain_scale_ratio_median": tail.get("domain_scale_ratio_median"),
    }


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
    prep_struct_path = Path(args.prepare_struct).resolve()

    for p in [*rows_paths.values(), *src_paths.values(), prep_struct_path]:
        if not p.exists():
            raise FileNotFoundError(p)

    # Build run-level execute rows from closure artifacts.
    run_rows: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    total_seen = 0
    for _anchor, path in rows_paths.items():
        data = _read_json(path)
        rows = data.get("rows") or []
        for r in rows:
            total_seen += 1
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
                "cumulative_daughter_count_max": float(r.get("cumulative_daughter_count_max") or 0.0),
                "cumulative_support_budget_used_max": float(r.get("cumulative_support_budget_used_max") or 0.0),
            }

    # Add telemetry paths from source summaries.
    telemetry_paths: dict[str, str] = {}
    for path in src_paths.values():
        data = _read_json(path)
        for c in data.get("cases", []):
            name = str(c.get("name") or "")
            if _parse_name(name) is None:
                continue
            tp = c.get("telemetry_path")
            if isinstance(tp, str) and tp:
                telemetry_paths[name] = tp

    missing_tp = 0
    for row in run_rows.values():
        tp = telemetry_paths.get(row["name"])
        if tp:
            row["telemetry_path"] = tp
        else:
            row["telemetry_path"] = None
            missing_tp += 1

    # Parse telemetry deep metrics per run.
    telem_parsed = 0
    for row in run_rows.values():
        tp = row.get("telemetry_path")
        if not tp:
            continue
        metrics = _telemetry_deep_metrics(Path(tp))
        row.update(metrics)
        telem_parsed += 1

    # Join prepare structural features.
    prep = _read_json(prep_struct_path)
    prep_rows = prep.get("per_run_matrix") or []
    prep_map: dict[tuple[str, str, str, int], dict[str, Any]] = {}
    for pr in prep_rows:
        if str(pr.get("family_label")) != "cell1":
            continue
        key = (str(pr.get("anchor")), str(pr.get("xi")), str(pr.get("z")), int(pr.get("rerun")))
        prep_map[key] = pr

    missing_prep = 0
    for key, row in run_rows.items():
        pr = prep_map.get(key)
        if not pr:
            missing_prep += 1
            continue
        a2 = pr.get("a2_feature_values") or {}
        dr = pr.get("delta_rel") or {}
        row["prepare_a2_first_exec_eligible_step"] = a2.get("first_exec_eligible_step")
        row["prepare_a2_rb_vs_grad_mean"] = a2.get("rb_vs_grad_mean")
        row["prepare_a2_p2r_C_mean"] = a2.get("p2r_C_mean")
        row["prepare_a2_Rg_C_mean"] = a2.get("Rg_C_mean")
        row["prepare_a2_late_decay_ratio"] = a2.get("late_decay_ratio")
        row["prepare_a2_oscillation_sign_changes_norm"] = a2.get("oscillation_sign_changes_norm")
        row["prepare_delta_rel_rb_vs_grad_mean"] = dr.get("rb_vs_grad_mean")
        row["prepare_delta_rel_p2r_C_mean"] = dr.get("p2r_C_mean")
        row["prepare_delta_rel_Rg_C_mean"] = dr.get("Rg_C_mean")

    # Build lane-level grouping and strict status.
    lanes: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in run_rows.values():
        lanes[(row["anchor"], row["xi"], row["z"])].append(row)

    lane_rows: list[dict[str, Any]] = []
    for (anchor, xi, z), rr in sorted(lanes.items()):
        split_counts = [int(r.get("split_executed_count") or 0) for r in rr]
        strict = _status_from_split_counts(split_counts)
        lane_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "strict_status": strict,
                "reruns": len(rr),
                "run_names": [r["name"] for r in sorted(rr, key=lambda x: x["rerun"])],
            }
        )
        for r in rr:
            r["strict_status"] = strict

    positive_runs = [r for r in run_rows.values() if r.get("strict_status") == "2/2"]
    dark_runs = [r for r in run_rows.values() if r.get("strict_status") == "0/2"]

    def _contrast_metric(key: str) -> dict[str, Any]:
        pvals = [r.get(key) for r in positive_runs if r.get(key) is not None]
        dvals = [r.get(key) for r in dark_runs if r.get(key) is not None]
        pmean = _mean_or_none(pvals)
        dmean = _mean_or_none(dvals)
        delta = (pmean - dmean) if (pmean is not None and dmean is not None) else None
        return {
            "positive_mean": pmean,
            "dark_mean": dmean,
            "delta_positive_minus_dark": delta,
            "positive_n": len(pvals),
            "dark_n": len(dvals),
        }

    deep_contrast = {
        "first_feedback_active_step": _contrast_metric("first_feedback_active_step"),
        "feedback_episode_count": _contrast_metric("feedback_episode_count"),
        "feedback_episode_longest": _contrast_metric("feedback_episode_longest"),
        "feedback_episode_length_mean": _contrast_metric("feedback_episode_length_mean"),
        "feedback_active_fraction_trace": _contrast_metric("feedback_active_fraction_trace"),
        "first_split_executed_step": _contrast_metric("first_split_executed_step"),
        "split_executed_step_count": _contrast_metric("split_executed_step_count"),
        "semantic_non_none_step_count": _contrast_metric("semantic_non_none_step_count"),
        "rb_term_metric_update_norm_tail200_mean": _contrast_metric("rb_term_metric_update_norm_tail200_mean"),
        "rb_term_metric_update_norm_early200_mean": _contrast_metric("rb_term_metric_update_norm_early200_mean"),
        "rb_injection_norm_tail200_mean": _contrast_metric("rb_injection_norm_tail200_mean"),
        "prepare_a2_rb_vs_grad_mean": _contrast_metric("prepare_a2_rb_vs_grad_mean"),
        "prepare_delta_rel_rb_vs_grad_mean": _contrast_metric("prepare_delta_rel_rb_vs_grad_mean"),
        "prepare_a2_first_exec_eligible_step": _contrast_metric("prepare_a2_first_exec_eligible_step"),
        "prepare_a2_p2r_C_mean": _contrast_metric("prepare_a2_p2r_C_mean"),
    }

    # Rerun symmetry per lane, then summarize by lane strict status.
    symmetry_rows = []
    for (anchor, xi, z), rr in sorted(lanes.items()):
        if len(rr) != 2:
            continue
        r1, r2 = sorted(rr, key=lambda x: x["rerun"])
        def _adiff(k: str) -> float | None:
            v1 = r1.get(k)
            v2 = r2.get(k)
            if v1 is None or v2 is None:
                return None
            return abs(float(v1) - float(v2))

        symmetry_rows.append(
            {
                "anchor": anchor,
                "xi": xi,
                "z": z,
                "strict_status": r1.get("strict_status"),
                "absdiff_first_feedback_active_step": _adiff("first_feedback_active_step"),
                "absdiff_feedback_active_fraction_trace": _adiff("feedback_active_fraction_trace"),
                "absdiff_feedback_episode_count": _adiff("feedback_episode_count"),
                "absdiff_feedback_episode_longest": _adiff("feedback_episode_longest"),
                "absdiff_split_executed_step_count": _adiff("split_executed_step_count"),
            }
        )

    def _sym_summary(status: str) -> dict[str, Any]:
        rows = [r for r in symmetry_rows if r.get("strict_status") == status]
        def _m(k: str) -> float | None:
            vals = [r[k] for r in rows if r.get(k) is not None]
            return _mean_or_none(vals)
        return {
            "lane_count": len(rows),
            "mean_absdiff_first_feedback_active_step": _m("absdiff_first_feedback_active_step"),
            "mean_absdiff_feedback_active_fraction_trace": _m("absdiff_feedback_active_fraction_trace"),
            "mean_absdiff_feedback_episode_count": _m("absdiff_feedback_episode_count"),
            "mean_absdiff_feedback_episode_longest": _m("absdiff_feedback_episode_longest"),
            "mean_absdiff_split_executed_step_count": _m("absdiff_split_executed_step_count"),
        }

    rerun_symmetry = {"positive_2of2": _sym_summary("2/2"), "dark_0of2": _sym_summary("0/2")}

    # Pick illustrative lanes.
    pos_lane_examples = sorted(
        [r for r in lane_rows if r["strict_status"] == "2/2"], key=lambda x: (x["anchor"], x["xi"], x["z"])
    )[:4]
    dark_lane_examples = sorted(
        [r for r in lane_rows if r["strict_status"] == "0/2"], key=lambda x: (x["anchor"], x["xi"], x["z"])
    )[:4]

    report = {
        "schema_id": "p24f_17_19_cell1_positive_dark_deepdive_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "24f_17_19_post_a2_priority1_deepdive",
            "family_scope": "cell1_baseline_only",
            "question": "what else besides feedback-active fraction separates 13 positive from 14 dark cell1 lanes",
        },
        "inputs": {
            "t1_anchora_rows": _rel(rows_paths["anchora"]),
            "t1_anchorb_rows": _rel(rows_paths["anchorb"]),
            "t1_anchorc_rows": _rel(rows_paths["anchorc"]),
            "t1_anchora_summary": _rel(src_paths["anchora"]),
            "t1_anchorb_summary": _rel(src_paths["anchorb"]),
            "t1_anchorc_summary": _rel(src_paths["anchorc"]),
            "prepare_structural_matrix": _rel(prep_struct_path),
        },
        "outputs": {
            "cell1_base_lanes_total": len(lane_rows),
            "cell1_runs_total": len(run_rows),
            "positives_2of2": len([r for r in lane_rows if r["strict_status"] == "2/2"]),
            "dark_0of2": len([r for r in lane_rows if r["strict_status"] == "0/2"]),
            "telemetry_runs_parsed": telem_parsed,
        },
        "deep_contrast_metrics": deep_contrast,
        "rerun_symmetry": rerun_symmetry,
        "positive_lane_examples": pos_lane_examples,
        "dark_lane_examples": dark_lane_examples,
        "lane_rows": lane_rows,
        "checks": {
            "cell1_lane_count_27": len(lane_rows) == 27,
            "cell1_run_count_54": len(run_rows) == 54,
            "telemetry_parsed_for_all_runs": telem_parsed == 54 and missing_tp == 0,
            "prepare_linked_for_all_runs": missing_prep == 0,
            "strict_split_expected_13_14": (
                len([r for r in lane_rows if r["strict_status"] == "2/2"]) == 13
                and len([r for r in lane_rows if r["strict_status"] == "0/2"]) == 14
            ),
            "all_pass": (
                len(lane_rows) == 27
                and len(run_rows) == 54
                and telem_parsed == 54
                and missing_tp == 0
                and missing_prep == 0
            ),
            "source_rows_seen_total": total_seen,
            "telemetry_missing_count": missing_tp,
            "prepare_missing_count": missing_prep,
        },
        "interpretation_note": {
            "bounded": "descriptive deepdive only; tranche-authoritative outcomes preserved; no causal/topology promotion",
            "focus": "timing/episode/rerun/prepare-linkage separation within fixed family cell1",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    json_path = reports / "p24f_17_19_cell1_positive_dark_deepdive_v1.json"
    md_path = reports / "p24f_17_19_cell1_positive_dark_deepdive_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md = []
    md.append("# 24F 17.19 - Priority #1 Deepdive: Cell1 Positive-vs-Dark (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={report['checks']['all_pass']}")
    md.append(f"- base_lanes={report['outputs']['cell1_base_lanes_total']}")
    md.append(f"- runs={report['outputs']['cell1_runs_total']}")
    md.append(f"- positives_2/2={report['outputs']['positives_2of2']}")
    md.append(f"- dark_0/2={report['outputs']['dark_0of2']}")
    md.append("")
    md.append("Deep contrast (positive minus dark):")
    for k, v in deep_contrast.items():
        md.append(
            f"- {k}: delta={v['delta_positive_minus_dark']} "
            f"(pos_mean={v['positive_mean']}, dark_mean={v['dark_mean']}, n={v['positive_n']}/{v['dark_n']})"
        )
    md.append("")
    md.append("Rerun symmetry summaries:")
    for label, vals in rerun_symmetry.items():
        md.append(f"- {label}: {json.dumps(vals, sort_keys=True)}")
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

