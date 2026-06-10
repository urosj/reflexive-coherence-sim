#!/usr/bin/env python3
"""Build 24F 17.19 priority-4 artifact: prepare->execute paired deltas (lane-keyed)."""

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
DEFAULT_PREP_STRUCT = ROOT / "outputs/p22/S24f-a2-a1-prepare-structural-observables-2026-04-07-r1/reports/p24f_a2_a1_prepare_structural_observables_v1.json"
DEFAULT_OUT = "outputs/p22/S24f-a2-17_19-prepare-execute-paired-deltas-2026-04-08-r1"

METRICS = ["C_mass", "C_rms", "C_max", "Rg_C", "p2r_C", "Hn_C", "Aq_C"]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--p3-report", default=str(DEFAULT_P3_REPORT))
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


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _mean_or_none(values: list[float | int | None]) -> float | None:
    vals = [float(v) for v in values if v is not None]
    return float(mean(vals)) if vals else None


def _counter_dict(counter: Counter[Any]) -> dict[str, int]:
    return {str(k): int(v) for k, v in sorted(counter.items(), key=lambda kv: str(kv[0]))}


def _telemetry_exec_stats(path: Path) -> dict[str, Any]:
    sums = {m: 0.0 for m in METRICS}
    finals = {m: None for m in METRICS}
    counts = {m: 0 for m in METRICS}
    steps = 0

    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj.get("stage") != "post_core_pre_closure":
                continue
            steps += 1
            for m in METRICS:
                v = obj.get(m)
                if v is None:
                    continue
                try:
                    fv = float(v)
                except Exception:
                    continue
                sums[m] += fv
                counts[m] += 1
                finals[m] = fv

    out: dict[str, Any] = {"post_core_steps": steps}
    for m in METRICS:
        out[f"exec_{m}_mean"] = (sums[m] / counts[m]) if counts[m] > 0 else None
        out[f"exec_{m}_final"] = finals[m]
    return out


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {
        "run_count": len(rows),
        "strict_status_distribution": _counter_dict(Counter(r.get("strict_status") for r in rows)),
        "run_regime_distribution": _counter_dict(Counter(r.get("run_regime_class") for r in rows)),
    }
    for m in METRICS:
        out[f"delta_mean_{m}_exec_minus_prepare_mean"] = _mean_or_none(
            [r.get(f"delta_mean_{m}_exec_minus_prepare_mean") for r in rows]
        )
        out[f"delta_final_{m}_exec_minus_prepare_final"] = _mean_or_none(
            [r.get(f"delta_final_{m}_exec_minus_prepare_final") for r in rows]
        )

    out["delta_first_split_minus_prepare_first_exec_eligible_step"] = _mean_or_none(
        [r.get("delta_first_split_minus_prepare_first_exec_eligible_step") for r in rows]
    )
    out["delta_first_feedback_minus_prepare_first_exec_eligible_step"] = _mean_or_none(
        [r.get("delta_first_feedback_minus_prepare_first_exec_eligible_step") for r in rows]
    )
    out["prepare_first_exec_eligible_step_mean"] = _mean_or_none(
        [r.get("prepare_first_exec_eligible_step") for r in rows]
    )
    out["execute_first_split_step_mean"] = _mean_or_none(
        [r.get("first_split_executed_step") for r in rows]
    )
    out["execute_first_feedback_step_mean"] = _mean_or_none(
        [r.get("first_feedback_active_step") for r in rows]
    )
    return out


def main() -> None:
    args = parse_args()
    p3_path = Path(args.p3_report).resolve()
    prep_path = Path(args.prepare_struct).resolve()
    for p in [p3_path, prep_path]:
        if not p.exists():
            raise FileNotFoundError(p)

    p3 = _read_json(p3_path)
    run_rows = p3.get("run_rows") or []
    if not run_rows:
        raise RuntimeError("p3 report missing run_rows")

    prep_rows = (_read_json(prep_path).get("per_run_matrix") or [])
    prep_map: dict[tuple[str, str, str, str, int], dict[str, Any]] = {}
    for pr in prep_rows:
        family = str(pr.get("family_label") or "")
        key = (family, str(pr.get("anchor")), str(pr.get("xi")), str(pr.get("z")), int(pr.get("rerun")))
        prep_map[key] = pr

    paired_rows: list[dict[str, Any]] = []
    telemetry_parsed = 0
    prep_linked = 0
    telemetry_missing = 0
    prep_missing = 0

    for rr in run_rows:
        family = str(rr.get("family_label") or "")
        anchor = str(rr.get("anchor") or "")
        xi = str(rr.get("xi") or "")
        z = str(rr.get("z") or "")
        rerun = int(rr.get("rerun") or 0)
        key = (family, anchor, xi, z, rerun)

        tp = rr.get("telemetry_path")
        if not isinstance(tp, str) or not tp:
            telemetry_missing += 1
            continue
        tpath = Path(tp)
        if not tpath.exists():
            telemetry_missing += 1
            continue
        exec_stats = _telemetry_exec_stats(tpath)
        telemetry_parsed += 1

        pr = prep_map.get(key)
        if not pr:
            prep_missing += 1
            continue
        prep_linked += 1
        a2 = pr.get("a2_feature_values") or {}

        row = {
            "family_label": family,
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "rerun": rerun,
            "name": rr.get("name"),
            "strict_status": rr.get("strict_status"),
            "run_regime_class": rr.get("run_regime_class"),
            "lane_regime_class": rr.get("lane_regime_class"),
            "first_split_executed_step": rr.get("first_split_executed_step"),
            "first_feedback_active_step": rr.get("first_feedback_active_step"),
            "feedback_episode_count": rr.get("feedback_episode_count"),
            "feedback_episode_longest": rr.get("feedback_episode_longest"),
            "feedback_active_fraction_trace": rr.get("active_fraction_trace"),
            "prepare_first_exec_eligible_step": a2.get("first_exec_eligible_step"),
            "prepare_exec_eligible_fraction": a2.get("exec_eligible_fraction"),
            "prepare_time_to_peak_fraction": a2.get("time_to_peak_fraction"),
            "prepare_late_decay_ratio": a2.get("late_decay_ratio"),
            "prepare_oscillation_sign_changes_norm": a2.get("oscillation_sign_changes_norm"),
            "post_core_steps": exec_stats.get("post_core_steps"),
        }

        for m in METRICS:
            p_mean = a2.get(f"{m}_mean")
            p_final = a2.get(f"{m}_final")
            e_mean = exec_stats.get(f"exec_{m}_mean")
            e_final = exec_stats.get(f"exec_{m}_final")
            row[f"prepare_{m}_mean"] = p_mean
            row[f"prepare_{m}_final"] = p_final
            row[f"exec_{m}_mean"] = e_mean
            row[f"exec_{m}_final"] = e_final
            row[f"delta_mean_{m}_exec_minus_prepare_mean"] = (
                (float(e_mean) - float(p_mean)) if e_mean is not None and p_mean is not None else None
            )
            row[f"delta_final_{m}_exec_minus_prepare_final"] = (
                (float(e_final) - float(p_final)) if e_final is not None and p_final is not None else None
            )

        p_eligible = row.get("prepare_first_exec_eligible_step")
        s_split = row.get("first_split_executed_step")
        s_feedback = row.get("first_feedback_active_step")
        row["delta_first_split_minus_prepare_first_exec_eligible_step"] = (
            (int(s_split) - int(p_eligible)) if s_split is not None and p_eligible is not None else None
        )
        row["delta_first_feedback_minus_prepare_first_exec_eligible_step"] = (
            (int(s_feedback) - int(p_eligible)) if s_feedback is not None and p_eligible is not None else None
        )

        paired_rows.append(row)

    paired_rows = sorted(
        paired_rows,
        key=lambda r: (r["family_label"], r["anchor"], r["xi"], r["z"], r["rerun"]),
    )

    lane_groups: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in paired_rows:
        lane_groups[(r["family_label"], r["anchor"], r["xi"], r["z"])].append(r)

    lane_rows: list[dict[str, Any]] = []
    for (family, anchor, xi, z), rows in sorted(lane_groups.items()):
        lane = {
            "family_label": family,
            "anchor": anchor,
            "xi": xi,
            "z": z,
            "strict_status": rows[0].get("strict_status"),
            "lane_regime_class": rows[0].get("lane_regime_class"),
            "reruns": len(rows),
        }
        for m in METRICS:
            lane[f"delta_mean_{m}_exec_minus_prepare_mean"] = _mean_or_none(
                [r.get(f"delta_mean_{m}_exec_minus_prepare_mean") for r in rows]
            )
            lane[f"delta_final_{m}_exec_minus_prepare_final"] = _mean_or_none(
                [r.get(f"delta_final_{m}_exec_minus_prepare_final") for r in rows]
            )
        lane["delta_first_split_minus_prepare_first_exec_eligible_step"] = _mean_or_none(
            [r.get("delta_first_split_minus_prepare_first_exec_eligible_step") for r in rows]
        )
        lane_rows.append(lane)

    by_family = {
        fam: _group_summary([r for r in paired_rows if r.get("family_label") == fam])
        for fam in sorted(set(r.get("family_label") for r in paired_rows))
    }
    by_strict = {
        s: _group_summary([r for r in paired_rows if r.get("strict_status") == s])
        for s in ["2/2", "0/2", "1/2", "NA"]
        if any(r.get("strict_status") == s for r in paired_rows)
    }

    # sustained-vs-dark contrast at run level
    sustained_runs = [r for r in paired_rows if r.get("run_regime_class") == "sustained_single_episode"]
    dark_runs = [r for r in paired_rows if r.get("run_regime_class") == "no_feedback_regime"]
    sustained_vs_dark: dict[str, Any] = {
        "sustained_run_count": len(sustained_runs),
        "dark_run_count": len(dark_runs),
    }
    for m in METRICS:
        s_m = _mean_or_none([r.get(f"delta_mean_{m}_exec_minus_prepare_mean") for r in sustained_runs])
        d_m = _mean_or_none([r.get(f"delta_mean_{m}_exec_minus_prepare_mean") for r in dark_runs])
        sustained_vs_dark[f"delta_mean_{m}_exec_minus_prepare_mean"] = {
            "sustained_mean": s_m,
            "dark_mean": d_m,
            "sustained_minus_dark": (s_m - d_m) if s_m is not None and d_m is not None else None,
        }

    for k in [
        "prepare_first_exec_eligible_step",
        "prepare_exec_eligible_fraction",
        "prepare_time_to_peak_fraction",
        "prepare_late_decay_ratio",
        "prepare_oscillation_sign_changes_norm",
        "delta_first_split_minus_prepare_first_exec_eligible_step",
        "delta_first_feedback_minus_prepare_first_exec_eligible_step",
    ]:
        s_m = _mean_or_none([r.get(k) for r in sustained_runs])
        d_m = _mean_or_none([r.get(k) for r in dark_runs])
        sustained_vs_dark[k] = {
            "sustained_mean": s_m,
            "dark_mean": d_m,
            "sustained_minus_dark": (s_m - d_m) if s_m is not None and d_m is not None else None,
        }

    checks = {
        "p3_run_count_148": len(run_rows) == 148,
        "paired_run_count_148": len(paired_rows) == 148,
        "paired_lane_count_74": len(lane_rows) == 74,
        "telemetry_parsed_148": telemetry_parsed == 148 and telemetry_missing == 0,
        "prepare_linked_148": prep_linked == 148 and prep_missing == 0,
        "strict_distribution_expected": (
            int(Counter(r.get("strict_status") for r in lane_rows).get("2/2", 0)) == 14
            and int(Counter(r.get("strict_status") for r in lane_rows).get("0/2", 0)) == 60
        ),
        "all_pass": False,
        "telemetry_missing_count": telemetry_missing,
        "prepare_missing_count": prep_missing,
    }
    checks["all_pass"] = (
        checks["paired_run_count_148"]
        and checks["paired_lane_count_74"]
        and checks["telemetry_parsed_148"]
        and checks["prepare_linked_148"]
    )

    report = {
        "schema_id": "p24f_17_19_a2_prepare_execute_paired_deltas_v1",
        "generated_at_utc": _now(),
        "scope": {
            "lane": "explore_only",
            "phase": "24f_17_19_post_a2_priority4",
            "coverage_basis": "a2_primary_execute_coverage_t1_t2_t5_only",
            "non_promotion": True,
            "question": "paired prepare->execute metric deltas and timing offsets for sustained vs dark regime entry",
        },
        "inputs": {
            "p3_report": _rel(p3_path),
            "prepare_structural_matrix": _rel(prep_path),
        },
        "outputs": {
            "paired_run_count": len(paired_rows),
            "paired_lane_count": len(lane_rows),
            "family_summaries": by_family,
            "strict_status_summaries": by_strict,
            "sustained_vs_dark_contrast": sustained_vs_dark,
        },
        "run_rows": paired_rows,
        "lane_rows": lane_rows,
        "checks": checks,
        "interpretation_note": {
            "bounded": "descriptive paired-delta analysis only; no tranche override; no topology/causal promotion",
            "focus": "how prepare metrics and prepare->execute deltas align with sustained-regime entry versus dark-class persistence",
        },
    }

    out_root = (ROOT / args.out_root).resolve()
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    json_path = reports / "p24f_17_19_a2_prepare_execute_paired_deltas_v1.json"
    md_path = reports / "p24f_17_19_a2_prepare_execute_paired_deltas_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    md: list[str] = []
    md.append("# 24F 17.19 - Priority #4: Prepare->Execute Paired Deltas (v1)")
    md.append("")
    md.append("Status:")
    md.append(f"- all_pass={checks['all_pass']}")
    md.append(f"- paired_runs={len(paired_rows)}")
    md.append(f"- paired_lanes={len(lane_rows)}")
    md.append(f"- telemetry_missing={checks['telemetry_missing_count']}")
    md.append(f"- prepare_missing={checks['prepare_missing_count']}")
    md.append("")
    md.append("Sustained-vs-dark contrasts:")
    for k, v in sustained_vs_dark.items():
        md.append(f"- {k}: {json.dumps(v, sort_keys=True)}")
    md.append("")
    md.append("Family summaries:")
    for fam, summary in by_family.items():
        md.append(f"- {fam}: {json.dumps(summary, sort_keys=True)}")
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
