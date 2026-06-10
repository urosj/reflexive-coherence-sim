#!/usr/bin/env python3
"""Appendix J identity-impact analysis for matched prepare vs execute lanes."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p22_j_identity_impact_summary_v1"
POLICY_ID = "p22_j_identity_impact_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_J7_SUMMARY_REL = (
    "outputs/p22/S141-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r2/"
    "reports/p22_j7_conservation_observer_closure_summary_v1.json"
)
TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

STAGE_CORE = "post_core_pre_closure"
STAGE_CLOSURE = "post_closure"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_stage_rows(telemetry_path: Path, stage_name: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") == stage_name:
                rows.append(obj)
    return rows


def _telemetry_from_run_log(path: Path) -> Path:
    text = path.read_text(encoding="utf-8")
    m = TELEMETRY_RE.search(text)
    if not m:
        raise ValueError(f"Missing telemetry marker in {path}")
    p = Path(m.group("path"))
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return p


def _build_j7_like_from_j3_summary(j3_summary_path: Path) -> tuple[dict[str, Any], list[str]]:
    j3 = _read_json(j3_summary_path)
    root = Path(str(j3.get("root") or "")).resolve()
    if not root.exists():
        raise FileNotFoundError(f"J3 root missing: {root}")
    root_str = str(root).lower()
    cell = "cell4" if "cell4" in root_str else "cell1"
    prepare_log = root / "prepare" / "run.log"
    prepare_t = _telemetry_from_run_log(prepare_log)
    ex1 = Path(str(j3["execute_r1"]["telemetry_path"]))
    ex2 = Path(str(j3["execute_r2"]["telemetry_path"]))
    if not ex1.is_absolute():
        ex1 = (ROOT / ex1).resolve()
    if not ex2.is_absolute():
        ex2 = (ROOT / ex2).resolve()

    cases = [
        {"name": f"prepare_{cell}_700", "telemetry_path": str(prepare_t)},
        {"name": f"execute_{cell}_r1_700", "telemetry_path": str(ex1)},
        {"name": f"execute_{cell}_r2_700", "telemetry_path": str(ex2)},
    ]
    return {"cases": cases, "schema_id": "p22_j3_video_run_summary_virtual_for_identity_impact_v1"}, [cell]


def _index_by_step(rows: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for row in rows:
        step_raw = row.get("normal_form_step", row.get("step"))
        if step_raw is None:
            continue
        out[int(step_raw)] = row
    return out


def _read_run_summary(telemetry_path: Path) -> dict[str, Any] | None:
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") == "run_summary":
                return obj
    return None


def _series_from_closure_rows(
    rows: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    n_active: dict[int, float] = {}
    i_mass: dict[int, float] = {}
    closure_births: dict[int, float] = {}
    closure_prunes: dict[int, float] = {}
    i_mass_present = False
    for step, row in rows.items():
        n_active_val = float(row.get("n_active") or 0.0)
        n_active[step] = n_active_val
        raw_i_mass = row.get("I_mass")
        if raw_i_mass is None:
            i_mass[step] = n_active_val
        else:
            try:
                i_mass[step] = float(raw_i_mass)
                i_mass_present = True
            except (TypeError, ValueError):
                i_mass[step] = n_active_val
        closure_births[step] = float(row.get("closure_births") or 0.0)
        closure_prunes[step] = float(row.get("closure_prunes") or 0.0)
    return {
        "n_active": n_active,
        "I_mass": i_mass,
        "closure_births": closure_births,
        "closure_prunes": closure_prunes,
        "I_mass_source": "telemetry:I_mass" if i_mass_present else "proxy:n_active",
    }


def _first_split_step(core_rows: dict[int, dict[str, Any]]) -> int | None:
    split_steps = [
        s
        for s, row in sorted(core_rows.items())
        if str(row.get("appendix_c_split_status") or "") == "split_executed"
    ]
    return split_steps[0] if split_steps else None


def _first_activation_step(core_rows: dict[int, dict[str, Any]]) -> int | None:
    active_steps = [
        s
        for s, row in sorted(core_rows.items())
        if bool(row.get("appendix_c_split_feedback_active"))
        or bool(row.get("appendix_c_split_feedback_core_coupling_applied"))
    ]
    return active_steps[0] if active_steps else None


def _hash_series(series: dict[int, float]) -> str:
    payload = [[int(k), float(series[k])] for k in sorted(series.keys())]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":"), sort_keys=False).encode("utf-8")).hexdigest()


def _window_stats(values: list[float]) -> dict[str, float]:
    if not values:
        return {
            "count": 0,
            "mean": 0.0,
            "median": 0.0,
            "max": 0.0,
        }
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    mid = n // 2
    if n % 2 == 0:
        median = 0.5 * (sorted_vals[mid - 1] + sorted_vals[mid])
    else:
        median = sorted_vals[mid]
    return {
        "count": float(n),
        "mean": float(sum(sorted_vals) / n),
        "median": float(median),
        "max": float(sorted_vals[-1]),
    }


def _compare_metric(
    *,
    pre_series: dict[int, float],
    exe_series: dict[int, float],
    activation_step: int,
    tolerance: float,
) -> dict[str, Any]:
    common_steps = sorted(set(pre_series.keys()) & set(exe_series.keys()))
    if not common_steps:
        return {
            "steps_common": 0,
            "first_divergence_step": None,
            "pre_window_abs_delta": _window_stats([]),
            "post_window_abs_delta": _window_stats([]),
            "pre_window_signed_delta_mean": 0.0,
            "post_window_signed_delta_mean": 0.0,
            "post_window_auc_abs_delta": 0.0,
            "post_window_has_divergence": False,
        }

    pre_steps = [s for s in common_steps if s < activation_step]
    post_steps = [s for s in common_steps if s >= activation_step]
    abs_delta = {s: abs(float(exe_series[s]) - float(pre_series[s])) for s in common_steps}
    signed_delta = {s: float(exe_series[s]) - float(pre_series[s]) for s in common_steps}

    first_divergence_step = None
    for step in common_steps:
        if abs_delta[step] > tolerance:
            first_divergence_step = int(step)
            break

    pre_abs_values = [abs_delta[s] for s in pre_steps]
    post_abs_values = [abs_delta[s] for s in post_steps]
    pre_signed_values = [signed_delta[s] for s in pre_steps]
    post_signed_values = [signed_delta[s] for s in post_steps]

    return {
        "steps_common": int(len(common_steps)),
        "first_divergence_step": first_divergence_step,
        "pre_window_abs_delta": _window_stats(pre_abs_values),
        "post_window_abs_delta": _window_stats(post_abs_values),
        "pre_window_signed_delta_mean": float(sum(pre_signed_values) / len(pre_signed_values)) if pre_signed_values else 0.0,
        "post_window_signed_delta_mean": float(sum(post_signed_values) / len(post_signed_values)) if post_signed_values else 0.0,
        "post_window_auc_abs_delta": float(sum(post_abs_values)),
        "post_window_has_divergence": bool(any(v > tolerance for v in post_abs_values)),
    }


def _compare_relative_metric(
    *,
    pre_series: dict[int, float],
    exe_series: dict[int, float],
    activation_step: int,
    tolerance: float,
    eps: float = 1e-12,
) -> dict[str, Any]:
    common_steps = sorted(set(pre_series.keys()) & set(exe_series.keys()))
    if not common_steps:
        return {
            "steps_common": 0,
            "first_divergence_step": None,
            "pre_window_relative_abs_delta": _window_stats([]),
            "post_window_relative_abs_delta": _window_stats([]),
            "post_window_auc_relative_abs_delta": 0.0,
            "post_window_has_divergence": False,
        }
    pre_steps = [s for s in common_steps if s < activation_step]
    post_steps = [s for s in common_steps if s >= activation_step]
    rel_abs_delta = {
        s: abs(float(exe_series[s]) - float(pre_series[s])) / max(abs(float(pre_series[s])), eps)
        for s in common_steps
    }
    first_divergence_step = None
    for step in common_steps:
        if rel_abs_delta[step] > tolerance:
            first_divergence_step = int(step)
            break
    pre_vals = [rel_abs_delta[s] for s in pre_steps]
    post_vals = [rel_abs_delta[s] for s in post_steps]
    return {
        "steps_common": int(len(common_steps)),
        "first_divergence_step": first_divergence_step,
        "pre_window_relative_abs_delta": _window_stats(pre_vals),
        "post_window_relative_abs_delta": _window_stats(post_vals),
        "post_window_auc_relative_abs_delta": float(sum(post_vals)),
        "post_window_has_divergence": bool(any(v > tolerance for v in post_vals)),
    }


def _score_identity(ids: list[float], births: list[float], *, ids_min: int, ids_max: int) -> dict[str, float]:
    if not ids:
        return {
            "alive_frac": 0.0,
            "stable_frac": 0.0,
            "turnover_mean_abs": 0.0,
            "turnover_norm": 0.0,
            "I_mass_mean": 0.0,
            "I_mass_cv": 0.0,
            "birth_events_frac": 0.0,
            "score": 0.0,
            "n_steps": 0.0,
        }

    n = len(ids)
    ids_arr = [float(x) for x in ids]
    births_arr = [float(x) for x in births] if births else [0.0] * n

    alive_frac = float(sum(1 for x in ids_arr if x > 0.0) / n)
    stable_frac = float(sum(1 for x in ids_arr if ids_min <= x <= ids_max) / n)
    if n >= 2:
        diffs = [abs(ids_arr[i] - ids_arr[i - 1]) for i in range(1, n)]
        turnover = float(sum(diffs) / len(diffs))
    else:
        turnover = 0.0
    denom = float(max(1, ids_max - ids_min))
    turnover_norm = float(turnover / denom)

    mean_imass = float(sum(ids_arr) / n)
    var_imass = float(sum((x - mean_imass) ** 2 for x in ids_arr) / n)
    std_imass = math.sqrt(var_imass)
    imass_cv = float(std_imass / (abs(mean_imass) + 1e-12))
    births_frac = float(sum(1 for b in births_arr if b > 0.0) / n)

    score = stable_frac * alive_frac
    score *= math.exp(-1.5 * min(2.0, turnover_norm))
    score *= math.exp(-1.0 * min(2.0, imass_cv))

    return {
        "alive_frac": float(alive_frac),
        "stable_frac": float(stable_frac),
        "turnover_mean_abs": float(turnover),
        "turnover_norm": float(turnover_norm),
        "I_mass_mean": float(mean_imass),
        "I_mass_cv": float(imass_cv),
        "birth_events_frac": float(births_frac),
        "score": float(score),
        "n_steps": float(n),
    }


def _windowed_metric_values(series: dict[int, float], steps: list[int]) -> list[float]:
    return [float(series[s]) for s in steps if s in series]


def _case_from_summary(summary: dict[str, Any], name: str) -> dict[str, Any]:
    for case in summary.get("cases", []):
        if str(case.get("name") or "") == name:
            return case
    raise ValueError(f"Missing case in summary: {name}")


def _analyze_cell(
    summary: dict[str, Any],
    cell: str,
    ids_min: int,
    ids_max: int,
    identity_pre_tolerance: float,
    identity_meaningful_post_mean_abs_min: float,
    identity_meaningful_post_score_delta_min: float,
) -> dict[str, Any]:
    prepare_name = f"prepare_{cell}_700"
    execute_r1_name = f"execute_{cell}_r1_700"
    execute_r2_name = f"execute_{cell}_r2_700"

    prepare_case = _case_from_summary(summary, prepare_name)
    execute_r1_case = _case_from_summary(summary, execute_r1_name)
    execute_r2_case = _case_from_summary(summary, execute_r2_name)

    prepare_t = Path(str(prepare_case["telemetry_path"]))
    execute_r1_t = Path(str(execute_r1_case["telemetry_path"]))
    execute_r2_t = Path(str(execute_r2_case["telemetry_path"]))

    prepare_core = _index_by_step(_read_stage_rows(prepare_t, STAGE_CORE))
    execute_r1_core = _index_by_step(_read_stage_rows(execute_r1_t, STAGE_CORE))
    execute_r2_core = _index_by_step(_read_stage_rows(execute_r2_t, STAGE_CORE))
    prepare_closure = _index_by_step(_read_stage_rows(prepare_t, STAGE_CLOSURE))
    execute_r1_closure = _index_by_step(_read_stage_rows(execute_r1_t, STAGE_CLOSURE))
    execute_r2_closure = _index_by_step(_read_stage_rows(execute_r2_t, STAGE_CLOSURE))

    split_step = _first_split_step(execute_r1_core)
    activation_step = _first_activation_step(execute_r1_core)
    if activation_step is None:
        run_summary = _read_run_summary(execute_r1_t) or {}
        fallback = run_summary.get("appendix_c_split_feedback_first_activation_step")
        activation_step = int(fallback) if fallback is not None else None
    if activation_step is None:
        raise ValueError(f"Could not resolve feedback activation step for {cell}")

    pre_series = _series_from_closure_rows(prepare_closure)
    exe_r1_series = _series_from_closure_rows(execute_r1_closure)
    exe_r2_series = _series_from_closure_rows(execute_r2_closure)

    pre_steps_r1 = sorted(set(pre_series["n_active"].keys()) & set(exe_r1_series["n_active"].keys()))
    pre_steps_r2 = sorted(set(pre_series["n_active"].keys()) & set(exe_r2_series["n_active"].keys()))
    post_steps_r1 = [s for s in pre_steps_r1 if s >= activation_step]
    post_steps_r2 = [s for s in pre_steps_r2 if s >= activation_step]

    def compare(exe_series: dict[str, Any]) -> dict[str, Any]:
        n_active_cmp = _compare_metric(
            pre_series=pre_series["n_active"],
            exe_series=exe_series["n_active"],
            activation_step=activation_step,
            tolerance=float(identity_pre_tolerance),
        )
        i_mass_abs_cmp = _compare_metric(
            pre_series=pre_series["I_mass"],
            exe_series=exe_series["I_mass"],
            activation_step=activation_step,
            tolerance=float(identity_pre_tolerance),
        )
        i_mass_rel_cmp = _compare_relative_metric(
            pre_series=pre_series["I_mass"],
            exe_series=exe_series["I_mass"],
            activation_step=activation_step,
            tolerance=max(float(identity_pre_tolerance), 1e-12),
        )
        births_cmp = _compare_metric(
            pre_series=pre_series["closure_births"],
            exe_series=exe_series["closure_births"],
            activation_step=activation_step,
            tolerance=1e-12,
        )
        prunes_cmp = _compare_metric(
            pre_series=pre_series["closure_prunes"],
            exe_series=exe_series["closure_prunes"],
            activation_step=activation_step,
            tolerance=1e-12,
        )
        return {
            "n_active": n_active_cmp,
            "I_mass_abs": i_mass_abs_cmp,
            "I_mass_rel": i_mass_rel_cmp,
            "I_mass_source_prepare": str(pre_series.get("I_mass_source") or "unknown"),
            "I_mass_source_execute": str(exe_series.get("I_mass_source") or "unknown"),
            "closure_births": births_cmp,
            "closure_prunes": prunes_cmp,
        }

    cmp_r1 = compare(exe_r1_series)
    cmp_r2 = compare(exe_r2_series)

    # Persistence score deltas (full run and post-activation window).
    def score_pack(exe_series: dict[str, dict[int, float]], post_steps: list[int]) -> dict[str, Any]:
        all_steps = sorted(set(pre_series["n_active"].keys()) & set(exe_series["n_active"].keys()))
        pre_full = _score_identity(
            _windowed_metric_values(pre_series["n_active"], all_steps),
            _windowed_metric_values(pre_series["closure_births"], all_steps),
            ids_min=ids_min,
            ids_max=ids_max,
        )
        exe_full = _score_identity(
            _windowed_metric_values(exe_series["n_active"], all_steps),
            _windowed_metric_values(exe_series["closure_births"], all_steps),
            ids_min=ids_min,
            ids_max=ids_max,
        )
        pre_post = _score_identity(
            _windowed_metric_values(pre_series["n_active"], post_steps),
            _windowed_metric_values(pre_series["closure_births"], post_steps),
            ids_min=ids_min,
            ids_max=ids_max,
        )
        exe_post = _score_identity(
            _windowed_metric_values(exe_series["n_active"], post_steps),
            _windowed_metric_values(exe_series["closure_births"], post_steps),
            ids_min=ids_min,
            ids_max=ids_max,
        )
        return {
            "full_prepare": pre_full,
            "full_execute": exe_full,
            "full_delta": {
                "score": float(exe_full["score"] - pre_full["score"]),
                "stable_frac": float(exe_full["stable_frac"] - pre_full["stable_frac"]),
                "turnover_norm": float(exe_full["turnover_norm"] - pre_full["turnover_norm"]),
            },
            "post_prepare": pre_post,
            "post_execute": exe_post,
            "post_delta": {
                "score": float(exe_post["score"] - pre_post["score"]),
                "stable_frac": float(exe_post["stable_frac"] - pre_post["stable_frac"]),
                "turnover_norm": float(exe_post["turnover_norm"] - pre_post["turnover_norm"]),
            },
        }

    score_r1 = score_pack(exe_r1_series, post_steps_r1)
    score_r2 = score_pack(exe_r2_series, post_steps_r2)

    # Determinism on identity trajectories across execute r1/r2.
    exec_r1_hash = _hash_series(exe_r1_series["n_active"])
    exec_r2_hash = _hash_series(exe_r2_series["n_active"])
    identity_determinism_pass = bool(exec_r1_hash == exec_r2_hash)

    meaningful_r1 = bool(
        float(cmp_r1["n_active"]["post_window_abs_delta"]["mean"]) >= float(identity_meaningful_post_mean_abs_min)
        or abs(float(score_r1["post_delta"]["score"])) >= float(identity_meaningful_post_score_delta_min)
    )
    meaningful_r2 = bool(
        float(cmp_r2["n_active"]["post_window_abs_delta"]["mean"]) >= float(identity_meaningful_post_mean_abs_min)
        or abs(float(score_r2["post_delta"]["score"])) >= float(identity_meaningful_post_score_delta_min)
    )
    post_change_present = bool(
        cmp_r1["n_active"]["post_window_has_divergence"] or cmp_r2["n_active"]["post_window_has_divergence"]
    )
    if not post_change_present:
        identity_impact_bucket = "no_identity_change"
    elif not meaningful_r1 and not meaningful_r2:
        identity_impact_bucket = "no_meaningful_identity_change"
    else:
        identity_impact_bucket = "meaningful_identity_change"

    return {
        "cell": cell,
        "split_step_r1": split_step,
        "activation_step_r1": int(activation_step),
        "execute_identity_hash_r1": exec_r1_hash,
        "execute_identity_hash_r2": exec_r2_hash,
        "identity_determinism_r1_r2_pass": identity_determinism_pass,
        "compare_r1": cmp_r1,
        "compare_r2": cmp_r2,
        "persistence_r1": score_r1,
        "persistence_r2": score_r2,
        "identity_change_post_activation_present": post_change_present,
        "identity_impact_bucket": identity_impact_bucket,
        "first_identity_divergence_after_activation_r1_pass": bool(
            cmp_r1["n_active"]["first_divergence_step"] is None
            or int(cmp_r1["n_active"]["first_divergence_step"]) >= int(activation_step)
        ),
        "first_identity_divergence_after_activation_r2_pass": bool(
            cmp_r2["n_active"]["first_divergence_step"] is None
            or int(cmp_r2["n_active"]["first_divergence_step"]) >= int(activation_step)
        ),
        "pre_activation_identity_tolerance_r1_pass": bool(
            float(cmp_r1["n_active"]["pre_window_abs_delta"]["max"]) <= float(identity_pre_tolerance)
            and float(cmp_r1["I_mass_abs"]["pre_window_abs_delta"]["max"]) <= float(identity_pre_tolerance)
        ),
        "pre_activation_identity_tolerance_r2_pass": bool(
            float(cmp_r2["n_active"]["pre_window_abs_delta"]["max"]) <= float(identity_pre_tolerance)
            and float(cmp_r2["I_mass_abs"]["pre_window_abs_delta"]["max"]) <= float(identity_pre_tolerance)
        ),
    }


def _to_md(summary: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Appendix J Identity Impact Analysis")
    lines.append("")
    lines.append(f"- policy_id: `{summary['policy_id']}`")
    lines.append(f"- generated_at_utc: `{summary['generated_at_utc']}`")
    if summary["inputs"].get("j7_summary_rel"):
        lines.append(f"- source_j7_summary: `{summary['inputs']['j7_summary_rel']}`")
    if summary["inputs"].get("j3_video_summary_rel"):
        lines.append(f"- source_j3_video_summary: `{summary['inputs']['j3_video_summary_rel']}`")
    lines.append("")
    lines.append("## Cell Summary")
    lines.append("")
    lines.append("| cell | split_step_r1 | activation_step_r1 | identity_bucket | post_identity_change | identity_determinism_r1_r2 |")
    lines.append("|---|---:|---:|---|---|---|")
    for cell in summary["cells"]:
        lines.append(
            f"| {cell['cell']} | {cell.get('split_step_r1')} | {cell.get('activation_step_r1')} | "
            f"{cell.get('identity_impact_bucket')} | {cell.get('identity_change_post_activation_present')} | "
            f"{cell.get('identity_determinism_r1_r2_pass')} |"
        )
    lines.append("")
    lines.append("## n_active Delta (prepare vs execute)")
    lines.append("")
    lines.append("| cell | run | pre_max_abs_delta | post_mean_abs_delta | post_max_abs_delta | first_divergence_step |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for cell in summary["cells"]:
        for run_key in ("compare_r1", "compare_r2"):
            cmp = cell[run_key]["n_active"]
            lines.append(
                f"| {cell['cell']} | {run_key} | {cmp['pre_window_abs_delta']['max']:.6g} | "
                f"{cmp['post_window_abs_delta']['mean']:.6g} | {cmp['post_window_abs_delta']['max']:.6g} | "
                f"{cmp.get('first_divergence_step')} |"
            )
    lines.append("")
    lines.append("## I_mass Delta (prepare vs execute)")
    lines.append("")
    lines.append("| cell | run | source | pre_max_abs_delta | post_mean_abs_delta | post_mean_rel_abs_delta | first_divergence_step |")
    lines.append("|---|---|---|---:|---:|---:|---:|")
    for cell in summary["cells"]:
        for run_key in ("compare_r1", "compare_r2"):
            cmp_abs = cell[run_key]["I_mass_abs"]
            cmp_rel = cell[run_key]["I_mass_rel"]
            src = cell[run_key]["I_mass_source_execute"]
            lines.append(
                f"| {cell['cell']} | {run_key} | {src} | {cmp_abs['pre_window_abs_delta']['max']:.6g} | "
                f"{cmp_abs['post_window_abs_delta']['mean']:.6g} | {cmp_rel['post_window_relative_abs_delta']['mean']:.6g} | "
                f"{cmp_abs.get('first_divergence_step')} |"
            )
    lines.append("")
    lines.append("## Persistence Delta (post window)")
    lines.append("")
    lines.append("| cell | run | delta_score | delta_stable_frac | delta_turnover_norm |")
    lines.append("|---|---|---:|---:|---:|")
    for cell in summary["cells"]:
        for run_key in ("persistence_r1", "persistence_r2"):
            d = cell[run_key]["post_delta"]
            lines.append(
                f"| {cell['cell']} | {run_key} | {d['score']:.6g} | {d['stable_frac']:.6g} | {d['turnover_norm']:.6g} |"
            )
    lines.append("")
    lines.append("## Checks")
    lines.append("")
    for k, v in summary["checks"].items():
        lines.append(f"- `{k}`: `{v}`")
    lines.append("")
    return "\n".join(lines)


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Analyze identity-impact of Appendix-J feedback runs.")
    ap.add_argument("--j7-summary", type=str, default=DEFAULT_J7_SUMMARY_REL)
    ap.add_argument(
        "--j3-video-summary",
        type=str,
        default="",
        help="Optional J3 video summary path (single-cell roots like S136/S119/S120)",
    )
    ap.add_argument("--out-root", type=str, default="")
    ap.add_argument("--cells", type=str, default="cell1,cell4", help="Comma-separated cells to analyze")
    ap.add_argument("--ids-min", type=int, default=2)
    ap.add_argument("--ids-max", type=int, default=20)
    ap.add_argument(
        "--identity-pre-tolerance",
        type=float,
        default=0.0,
        help="Maximum allowed pre-activation absolute identity delta",
    )
    ap.add_argument(
        "--identity-meaningful-post-mean-abs-min",
        type=float,
        default=0.1,
        help="Minimum post-window mean absolute n_active delta for meaningful identity change bucket",
    )
    ap.add_argument(
        "--identity-meaningful-post-score-delta-min",
        type=float,
        default=0.01,
        help="Minimum absolute post-window persistence score delta for meaningful identity change bucket",
    )
    return ap.parse_args()


def main() -> int:
    args = _parse_args()
    source_label = "j7_summary"
    j7_summary_path = Path(args.j7_summary)
    j3_summary_path = Path(args.j3_video_summary) if args.j3_video_summary else None
    forced_cells: list[str] | None = None

    if j3_summary_path is not None:
        if not j3_summary_path.is_absolute():
            j3_summary_path = (ROOT / j3_summary_path).resolve()
        if not j3_summary_path.exists():
            raise FileNotFoundError(f"Missing J3 summary: {j3_summary_path}")
        j7_summary, inferred_cells = _build_j7_like_from_j3_summary(j3_summary_path)
        forced_cells = inferred_cells
        source_label = "j3_video_summary_virtualized"
        out_root = Path(args.out_root) if args.out_root else j3_summary_path.parent.parent
    else:
        if not j7_summary_path.is_absolute():
            j7_summary_path = (ROOT / j7_summary_path).resolve()
        if not j7_summary_path.exists():
            raise FileNotFoundError(f"Missing J7 summary: {j7_summary_path}")
        j7_summary = _read_json(j7_summary_path)
        out_root = Path(args.out_root) if args.out_root else j7_summary_path.parent.parent

    if not out_root.is_absolute():
        out_root = (ROOT / out_root).resolve()
    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    target_cells = [c.strip() for c in str(args.cells).split(",") if c.strip()]
    if forced_cells is not None:
        target_cells = forced_cells

    cells_payload: list[dict[str, Any]] = []
    for cell in target_cells:
        cells_payload.append(
            _analyze_cell(
                j7_summary,
                cell,
                ids_min=int(args.ids_min),
                ids_max=int(args.ids_max),
                identity_pre_tolerance=float(args.identity_pre_tolerance),
                identity_meaningful_post_mean_abs_min=float(args.identity_meaningful_post_mean_abs_min),
                identity_meaningful_post_score_delta_min=float(args.identity_meaningful_post_score_delta_min),
            )
        )

    checks: dict[str, Any] = {}
    for cell in cells_payload:
        cname = str(cell["cell"])
        checks[f"{cname}_identity_determinism_r1_r2_pass"] = bool(cell["identity_determinism_r1_r2_pass"])
        checks[f"{cname}_pre_activation_identity_tolerance_pass"] = bool(
            cell["pre_activation_identity_tolerance_r1_pass"] and cell["pre_activation_identity_tolerance_r2_pass"]
        )
        checks[f"{cname}_first_identity_divergence_after_activation_pass"] = bool(
            cell["first_identity_divergence_after_activation_r1_pass"]
            and cell["first_identity_divergence_after_activation_r2_pass"]
        )
    checks["all_pass"] = bool(all(checks.values()))

    summary_payload: dict[str, Any] = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "inputs": {
            "summary_source": source_label,
            "j7_summary_rel": _rel(j7_summary_path) if j3_summary_path is None else None,
            "j7_summary_sha256": _sha256(j7_summary_path) if j3_summary_path is None else None,
            "j3_video_summary_rel": _rel(j3_summary_path) if j3_summary_path is not None else None,
            "j3_video_summary_sha256": _sha256(j3_summary_path) if j3_summary_path is not None else None,
            "cells": target_cells,
            "ids_min": int(args.ids_min),
            "ids_max": int(args.ids_max),
            "identity_pre_tolerance": float(args.identity_pre_tolerance),
            "identity_meaningful_post_mean_abs_min": float(args.identity_meaningful_post_mean_abs_min),
            "identity_meaningful_post_score_delta_min": float(args.identity_meaningful_post_score_delta_min),
        },
        "cells": cells_payload,
        "checks": checks,
        "scope": {
            "phase": "appendix_je_identity_impact_analysis",
            "lane": "explore_only",
            "non_promotion": True,
        },
    }

    summary_path = reports_dir / "p22_j_identity_impact_summary_v1.json"
    report_path = reports_dir / "p22_j_identity_impact_summary_v1.md"
    manifest_path = reports_dir / "p22_j_identity_impact_output_manifest_v1.json"

    _write_json(summary_path, summary_payload)
    _write_text(report_path, _to_md(summary_payload))

    manifest_payload: dict[str, Any] = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "phase": "appendix_je_identity_impact_analysis",
        "root": _rel(out_root),
        "artifacts": [
            {"kind": "summary_json", "path": _rel(summary_path), "sha256": _sha256(summary_path)},
            {"kind": "summary_md", "path": _rel(report_path), "sha256": _sha256(report_path)},
        ],
    }
    _write_json(manifest_path, manifest_payload)

    print(_rel(summary_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
