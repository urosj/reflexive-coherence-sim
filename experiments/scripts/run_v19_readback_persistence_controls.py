#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shlex
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from statistics import median
from typing import Any


def _split_csv_int(text: str) -> list[int]:
    out: list[int] = []
    for token in text.split(","):
        token = token.strip()
        if not token:
            continue
        out.append(int(token))
    if not out:
        raise ValueError("Expected at least one integer value.")
    return out


def _finite(vals: list[float]) -> list[float]:
    out: list[float] = []
    for v in vals:
        try:
            fv = float(v)
        except Exception:
            continue
        if fv == fv and fv not in (float("inf"), float("-inf")):
            out.append(fv)
    return out


def _stats(vals: list[float]) -> dict[str, float | int | None]:
    clean = _finite(vals)
    if not clean:
        return {"count": 0, "min": None, "max": None, "mean": None, "median": None}
    return {
        "count": len(clean),
        "min": min(clean),
        "max": max(clean),
        "mean": sum(clean) / float(len(clean)),
        "median": median(clean),
    }


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected JSON object at {path}")
    return payload


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


def _run_cmd(cmd: list[str], cwd: Path, log_path: Path, env: dict[str, str] | None = None) -> None:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}; see {log_path}")


def _tail_values(rows: list[dict[str, Any]], stage: str, key: str, step_min_exclusive: int) -> list[float]:
    out: list[float] = []
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") != stage:
            continue
        step = row.get("step")
        if not isinstance(step, int):
            continue
        if step <= step_min_exclusive:
            continue
        val = row.get(key)
        if isinstance(val, (int, float)):
            out.append(float(val))
    return out


def _last_stage_row(rows: list[dict[str, Any]], stage: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") == stage:
            out = row
    return out


@dataclass(frozen=True)
class Condition:
    name: str
    beta_rb: float
    metric_blend: float
    note: str
    readback_null_mode: str = "off"
    readback_delay_steps: int = 0


def _build_sim_extra_args(args: argparse.Namespace, *, metric_blend: float) -> str:
    parts = [
        "--closure-mode soft",
        "--nonlocal-mode on",
        "--operator-diagnostics",
        f"--operator-diagnostics-interval {int(args.operator_diagnostics_interval)}",
        "--domain-mode adaptive",
        f"--domain-adapt-strength {float(args.domain_adapt_strength):.12g}",
        f"--domain-adapt-interval {int(args.domain_adapt_interval)}",
        "--homeostat-mode off",
        "--init-mode field",
        f"--init-field {shlex.quote(str(args.init_field))}",
        f"--init-field-key {shlex.quote(str(args.init_field_key))}",
        "--init-flux-hints off",
        f"--metric-blend {float(metric_blend):.12g}",
        f"--k-iso-eps {float(args.k_iso_eps):.12g}",
    ]
    if args.sim_extra_args_tail.strip():
        parts.append(args.sim_extra_args_tail.strip())
    return " ".join(parts)


def _parse_run_metrics(run_dir: Path, *, steps: int, tail_window: int, condition: Condition, seed: int, gpu: int) -> dict[str, Any]:
    telemetry_path = run_dir / "telemetry.jsonl"
    persistence_path = run_dir / "persistence_score.json"
    organism_path = run_dir / "organism_scores.json"
    field_scores_path = run_dir / "field_scores.json"
    classifier_path = run_dir / "classifier.json"
    manifest_path = run_dir / "manifest.json"

    rows = _read_jsonl(telemetry_path)
    run_summary = _last_stage_row(rows, "run_summary")
    step_min = max(0, int(steps) - int(tail_window))
    rb_vs_grad_tail = _tail_values(rows, "post_K_raw", "rb_vs_grad", step_min)
    rb_gt_grad_pct_tail = _tail_values(rows, "post_K_raw", "rb_gt_grad_pct", step_min)
    t_rb_rms_tail = _tail_values(rows, "post_K_raw", "T_rb_rms", step_min)
    t_grad_rms_tail = _tail_values(rows, "post_K_raw", "T_grad_rms", step_min)

    persistence = _load_json(persistence_path)
    persistence_metrics = persistence.get("metrics", {})
    if not isinstance(persistence_metrics, dict):
        persistence_metrics = {}
    organism = _load_json(organism_path)
    field_scores = _load_json(field_scores_path)
    classifier = _load_json(classifier_path)
    manifest = _load_json(manifest_path)

    field_tail = field_scores.get("metrics_tail", {})
    if not isinstance(field_tail, dict):
        field_tail = {}
    org_components = organism.get("components", {})
    if not isinstance(org_components, dict):
        org_components = {}
    cls_features = classifier.get("features", {})
    if not isinstance(cls_features, dict):
        cls_features = {}

    return {
        "condition": condition.name,
        "condition_note": condition.note,
        "seed": int(seed),
        "gpu_slot": int(gpu),
        "beta_rb": float(condition.beta_rb),
        "metric_blend": float(condition.metric_blend),
        "readback_null_mode": condition.readback_null_mode,
        "readback_delay_steps": int(condition.readback_delay_steps),
        "paths": {
            "run_dir": str(run_dir),
            "telemetry_jsonl": str(telemetry_path),
            "run_log": str(run_dir / "run.log"),
            "manifest": str(manifest_path),
            "persistence_score_json": str(persistence_path),
            "field_scores_json": str(field_scores_path),
            "classifier_json": str(classifier_path),
            "organism_scores_json": str(organism_path),
        },
        "invariants": {
            "sim_device": run_summary.get("sim_device"),
            "steps_total": run_summary.get("steps_total"),
            "metric_reg_mode": run_summary.get("metric_reg_mode"),
            "K_reg_mode": run_summary.get("K_reg_mode"),
            "fallback_triggered": run_summary.get("fallback_triggered"),
            "run_summary_readback_null_mode": run_summary.get("readback_null_mode"),
            "run_summary_readback_delay_steps": run_summary.get("readback_delay_steps"),
        },
        "readback_metrics": {
            "rb_vs_grad_tail_window": _stats(rb_vs_grad_tail),
            "rb_gt_grad_pct_tail_window": _stats(rb_gt_grad_pct_tail),
            "T_rb_rms_tail_window": _stats(t_rb_rms_tail),
            "T_grad_rms_tail_window": _stats(t_grad_rms_tail),
            "rb_injection_norm_tail200_mean": run_summary.get("rb_injection_norm_tail200_mean"),
            "rb_injection_norm_tail200_p95": run_summary.get("rb_injection_norm_tail200_p95"),
            "rb_term_metric_update_norm_tail200_mean": run_summary.get("rb_term_metric_update_norm_tail200_mean"),
            "rb_term_metric_update_norm_tail200_p95": run_summary.get("rb_term_metric_update_norm_tail200_p95"),
            "rb_term_metric_update_norm_early200_mean": run_summary.get("rb_term_metric_update_norm_early200_mean"),
            "rb_term_metric_update_norm_early200_p95": run_summary.get("rb_term_metric_update_norm_early200_p95"),
        },
        "stability_metrics": {
            "dt_adv_fallback_fraction": run_summary.get("dt_adv_fallback_fraction"),
            "C_emergency_fallback_frac": run_summary.get("C_emergency_fallback_frac"),
            "metric_reg_severity_p95": run_summary.get("metric_reg_severity_p95"),
            "K_reg_severity_p95": run_summary.get("K_reg_severity_p95"),
            "J_guard_severity_p95": run_summary.get("J_guard_severity_p95"),
        },
        "persistence_metrics": {
            "score_id": persistence_metrics.get("score"),
            "alive_frac": persistence_metrics.get("alive_frac"),
            "stable_frac": persistence_metrics.get("stable_frac"),
            "turnover_norm": persistence_metrics.get("turnover_norm"),
            "I_mass_cv": persistence_metrics.get("I_mass_cv"),
            "score_org": organism.get("score_org"),
            "decision_org": organism.get("decision_org"),
            "hard_gate_pass": organism.get("hard_gate_pass"),
            "mode_classifier": classifier.get("mode"),
            "S_morph": org_components.get("S_morph"),
            "S_edge": org_components.get("S_edge"),
            "Rg_tail_median": field_tail.get("Rg_median"),
            "Aq_tail_median": field_tail.get("Aq_median"),
            "Hn_tail_median": field_tail.get("Hn_median"),
            "R_M_tail_median": field_tail.get("R_M_median"),
            "mask_churn_tail_median": field_tail.get("mask_churn_median"),
            "mask_churn_fullrun_mean": cls_features.get("mask_churn_fullrun_mean"),
        },
        "witness": {
            "run_active_beta_rb": (manifest.get("hooks_env") or {}).get("RC_READBACK_BETA_RB"),
            "run_active_readback_null_mode": run_summary.get("readback_null_mode"),
            "run_active_readback_delay_steps": run_summary.get("readback_delay_steps"),
            "run_active_readback_delay_warmup_fraction": run_summary.get("readback_delay_warmup_fraction"),
            "tail_window_policy": f"steps>{int(steps)-int(tail_window)}",
        },
    }


def _aggregate_by_condition(per_run: list[dict[str, Any]], metric_path: tuple[str, ...]) -> dict[str, dict[str, float | int | None]]:
    grouped: dict[str, list[float]] = {}
    for row in per_run:
        cur: Any = row
        for key in metric_path:
            if not isinstance(cur, dict):
                cur = None
                break
            cur = cur.get(key)
        if isinstance(cur, (int, float)):
            grouped.setdefault(str(row["condition"]), []).append(float(cur))
    return {cond: _stats(vals) for cond, vals in sorted(grouped.items())}


def _run_single(root_dir: Path, args: argparse.Namespace, condition: Condition, seed: int, gpu: int, out_root: Path) -> dict[str, Any]:
    run_dir = out_root / condition.name / f"seed-{seed}"
    run_dir.mkdir(parents=True, exist_ok=True)

    sim_extra = _build_sim_extra_args(args, metric_blend=condition.metric_blend)
    # Use a per-run animation path to avoid concurrent writer collisions across jobs.
    sim_extra = f"{sim_extra} --video-out {shlex.quote(str((run_dir / 'simulation_output.mp4').resolve()))}"
    run_active = root_dir / "experiments/scripts/run_active.py"
    extract = root_dir / "experiments/scripts/extract_field_persistence.py"
    classify = root_dir / "experiments/scripts/classify_field_failure_mode.py"
    organism = root_dir / "experiments/scripts/score_organism_persistence.py"

    run_cmd = [
        args.python_bin,
        str(run_active),
        "--python-bin",
        args.python_bin,
        "--sim-script",
        str(args.sim_script),
        "--out-dir",
        str(run_dir),
        "--seed",
        str(int(seed)),
        "--steps",
        str(int(args.steps)),
        "--nx",
        str(int(args.nx)),
        "--ny",
        str(int(args.ny)),
        "--dx",
        str(float(args.dx)),
        "--snapshot-interval",
        str(int(args.snapshot_interval)),
        "--storage-mode",
        args.storage_mode,
        "--field-interval",
        str(int(args.field_interval)),
        "--field-downsample",
        str(int(args.field_downsample)),
        "--beta-rb",
        str(float(condition.beta_rb)),
        "--sim-extra-args",
        sim_extra,
        "--score-persistence",
        "--ids-min",
        str(int(args.ids_min)),
        "--ids-max",
        str(int(args.ids_max)),
        "--set-env",
        f"CUDA_VISIBLE_DEVICES={int(gpu)}",
        "--set-env",
        f"RC_READBACK_NULL_MODE={condition.readback_null_mode}",
        "--set-env",
        f"RC_READBACK_DELAY_STEPS={int(condition.readback_delay_steps)}",
        "--set-env",
        f"RC_READBACK_SHUFFLE_SEED={int(seed)}",
    ]
    if args.collect_animation:
        run_cmd.extend(["--collect-animation", "--animation-name", "video.mp4"])
    _run_cmd(run_cmd, cwd=root_dir, log_path=run_dir / "step_run_active.log")

    extract_cmd = [
        args.python_bin,
        str(extract),
        "--artifact-dir",
        str(run_dir),
        "--support-mode",
        args.support_mode,
        "--support-q",
        str(float(args.support_q)),
        "--support-tau",
        str(float(args.support_tau)),
        "--tail-fraction",
        str(float(args.tail_fraction)),
        "--boundary-radius",
        str(int(args.boundary_radius)),
    ]
    _run_cmd(extract_cmd, cwd=root_dir, log_path=run_dir / "step_extract.log")

    classify_cmd = [
        args.python_bin,
        str(classify),
        "--artifact-dir",
        str(run_dir),
        "--update-field-scores",
        "--emit-report",
    ]
    _run_cmd(classify_cmd, cwd=root_dir, log_path=run_dir / "step_classify.log")

    organism_cmd = [
        args.python_bin,
        str(organism),
        "--artifact-dir",
        str(run_dir),
        "--tail-fraction",
        str(float(args.tail_fraction)),
        "--rg-min",
        str(float(args.rg_min)),
        "--aq-min",
        str(float(args.aq_min)),
        "--score-org-min",
        str(float(args.score_org_min)),
        "--emit-report",
    ]
    _run_cmd(organism_cmd, cwd=root_dir, log_path=run_dir / "step_score_organism.log")

    return _parse_run_metrics(
        run_dir,
        steps=int(args.steps),
        tail_window=int(args.tail_window),
        condition=condition,
        seed=int(seed),
        gpu=int(gpu),
    )


def _build_pairs(per_run: list[dict[str, Any]]) -> dict[str, Any]:
    by_seed_cond: dict[int, dict[str, dict[str, Any]]] = {}
    for row in per_run:
        by_seed_cond.setdefault(int(row["seed"]), {})[str(row["condition"])] = row

    paired_rows: list[dict[str, Any]] = []
    for seed in sorted(by_seed_cond):
        conds = by_seed_cond[seed]
        if "RB_on" not in conds:
            continue
        on = conds["RB_on"]

        def _get(row: dict[str, Any], path: tuple[str, ...]) -> float | None:
            cur: Any = row
            for key in path:
                if not isinstance(cur, dict):
                    return None
                cur = cur.get(key)
            if isinstance(cur, (int, float)):
                return float(cur)
            return None

        rb_on = _get(on, ("readback_metrics", "rb_vs_grad_tail_window", "median"))
        id_on = _get(on, ("persistence_metrics", "score_id"))
        org_on = _get(on, ("persistence_metrics", "score_org"))

        def _delta_vs(cond_name: str, base: float | None, path: tuple[str, ...]) -> float | None:
            row = conds.get(cond_name)
            if row is None or base is None:
                return None
            other = _get(row, path)
            if other is None:
                return None
            return base - other

        row_payload = {
            "seed": seed,
            "rb_vs_grad_on_minus_off": _delta_vs("RB_off", rb_on, ("readback_metrics", "rb_vs_grad_tail_window", "median")),
            "rb_vs_grad_on_minus_frozen": _delta_vs("RB_on_metric_blend_zero", rb_on, ("readback_metrics", "rb_vs_grad_tail_window", "median")),
            "rb_vs_grad_on_minus_shuffle": _delta_vs("RB_shuffle", rb_on, ("readback_metrics", "rb_vs_grad_tail_window", "median")),
            "rb_vs_grad_on_minus_delay": _delta_vs("RB_delay", rb_on, ("readback_metrics", "rb_vs_grad_tail_window", "median")),
            "score_id_on_minus_off": _delta_vs("RB_off", id_on, ("persistence_metrics", "score_id")),
            "score_id_on_minus_frozen": _delta_vs("RB_on_metric_blend_zero", id_on, ("persistence_metrics", "score_id")),
            "score_id_on_minus_shuffle": _delta_vs("RB_shuffle", id_on, ("persistence_metrics", "score_id")),
            "score_id_on_minus_delay": _delta_vs("RB_delay", id_on, ("persistence_metrics", "score_id")),
            "score_org_on_minus_off": _delta_vs("RB_off", org_on, ("persistence_metrics", "score_org")),
            "score_org_on_minus_frozen": _delta_vs("RB_on_metric_blend_zero", org_on, ("persistence_metrics", "score_org")),
            "score_org_on_minus_shuffle": _delta_vs("RB_shuffle", org_on, ("persistence_metrics", "score_org")),
            "score_org_on_minus_delay": _delta_vs("RB_delay", org_on, ("persistence_metrics", "score_org")),
        }
        paired_rows.append(row_payload)

    def _series(key: str) -> list[float]:
        return [float(r[key]) for r in paired_rows if isinstance(r.get(key), (int, float))]

    summary = {
        "n_pairs": len(paired_rows),
        "rb_vs_grad_on_minus_off": _stats(_series("rb_vs_grad_on_minus_off")),
        "rb_vs_grad_on_minus_frozen": _stats(_series("rb_vs_grad_on_minus_frozen")),
        "rb_vs_grad_on_minus_shuffle": _stats(_series("rb_vs_grad_on_minus_shuffle")),
        "rb_vs_grad_on_minus_delay": _stats(_series("rb_vs_grad_on_minus_delay")),
        "score_id_on_minus_off": _stats(_series("score_id_on_minus_off")),
        "score_id_on_minus_frozen": _stats(_series("score_id_on_minus_frozen")),
        "score_id_on_minus_shuffle": _stats(_series("score_id_on_minus_shuffle")),
        "score_id_on_minus_delay": _stats(_series("score_id_on_minus_delay")),
        "score_org_on_minus_off": _stats(_series("score_org_on_minus_off")),
        "score_org_on_minus_frozen": _stats(_series("score_org_on_minus_frozen")),
        "score_org_on_minus_shuffle": _stats(_series("score_org_on_minus_shuffle")),
        "score_org_on_minus_delay": _stats(_series("score_org_on_minus_delay")),
    }
    return {"rows": paired_rows, "summary": summary}


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    per_condition = payload.get("per_condition", {})
    paired = payload.get("paired_deltas", {})
    paired_summary = paired.get("summary", {})
    lines = [
        "# S42 Readback/Persistence Controls",
        "",
        f"- matrix_root: `{payload.get('matrix_root')}`",
        f"- n_runs: `{len(payload.get('per_run', []))}`",
        f"- conditions: `{', '.join(sorted(per_condition.keys()))}`",
        "",
        "## Per-condition medians",
        "",
        "| condition | rb_vs_grad_tail_median | score_id_median | score_org_median | dt_adv_fallback_median |",
        "|---|---:|---:|---:|---:|",
    ]
    for cond in sorted(per_condition.keys()):
        row = per_condition[cond]
        rb = (((row.get("readback_metrics") or {}).get("rb_vs_grad_tail_window") or {}).get("median"))
        sid = (((row.get("persistence_metrics") or {}).get("score_id") or {}).get("median"))
        sorg = (((row.get("persistence_metrics") or {}).get("score_org") or {}).get("median"))
        dtf = (((row.get("stability_metrics") or {}).get("dt_adv_fallback_fraction") or {}).get("median"))
        lines.append(f"| {cond} | {rb} | {sid} | {sorg} | {dtf} |")
    lines.extend(
        [
            "",
            "## Paired seed deltas (medians)",
            "",
            f"- `rb_vs_grad_on_minus_off`: `{(paired_summary.get('rb_vs_grad_on_minus_off') or {}).get('median')}`",
            f"- `score_id_on_minus_off`: `{(paired_summary.get('score_id_on_minus_off') or {}).get('median')}`",
            f"- `score_org_on_minus_off`: `{(paired_summary.get('score_org_on_minus_off') or {}).get('median')}`",
            f"- `rb_vs_grad_on_minus_frozen`: `{(paired_summary.get('rb_vs_grad_on_minus_frozen') or {}).get('median')}`",
            f"- `score_id_on_minus_frozen`: `{(paired_summary.get('score_id_on_minus_frozen') or {}).get('median')}`",
            f"- `score_org_on_minus_frozen`: `{(paired_summary.get('score_org_on_minus_frozen') or {}).get('median')}`",
            f"- `rb_vs_grad_on_minus_shuffle`: `{(paired_summary.get('rb_vs_grad_on_minus_shuffle') or {}).get('median')}`",
            f"- `score_id_on_minus_shuffle`: `{(paired_summary.get('score_id_on_minus_shuffle') or {}).get('median')}`",
            f"- `score_org_on_minus_shuffle`: `{(paired_summary.get('score_org_on_minus_shuffle') or {}).get('median')}`",
            f"- `rb_vs_grad_on_minus_delay`: `{(paired_summary.get('rb_vs_grad_on_minus_delay') or {}).get('median')}`",
            f"- `score_id_on_minus_delay`: `{(paired_summary.get('score_id_on_minus_delay') or {}).get('median')}`",
            f"- `score_org_on_minus_delay`: `{(paired_summary.get('score_org_on_minus_delay') or {}).get('median')}`",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Run falsifiable v19 readback/persistence controls (RB_on/RB_off/geometry-frozen).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--python-bin", default="./venv/bin/python")
    ap.add_argument("--sim-script", default="simulations/active/simulation-v19-cuda.py")
    ap.add_argument("--out-root", default="outputs")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--seeds", default="1,42,99")
    ap.add_argument("--cuda-devices", default="0,1")
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=512)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--storage-mode", choices=["memory", "disk"], default="memory")
    ap.add_argument("--field-interval", type=int, default=50)
    ap.add_argument("--field-downsample", type=int, default=4)
    ap.add_argument("--tail-window", type=int, default=200)
    ap.add_argument("--collect-animation", action="store_true")
    ap.add_argument("--operator-diagnostics-interval", type=int, default=10)
    ap.add_argument("--domain-adapt-strength", type=float, default=0.3)
    ap.add_argument("--domain-adapt-interval", type=int, default=50)
    ap.add_argument("--k-iso-eps", type=float, default=1e-3)
    ap.add_argument("--metric-blend-on", type=float, default=0.05)
    ap.add_argument("--metric-blend-frozen", type=float, default=0.0)
    ap.add_argument("--base-profile", choices=["all", "on_only", "on_off", "none"], default="all")
    ap.add_argument("--include-shuffle-control", action="store_true")
    ap.add_argument("--include-delay-control", action="store_true")
    ap.add_argument("--rb-delay-steps", type=int, default=20)
    ap.add_argument("--init-field", type=Path, default=Path("outputs/landscapes/cell-1-nx512/init_field.npz"))
    ap.add_argument("--init-field-key", default="C0")
    ap.add_argument("--sim-extra-args-tail", default="")
    ap.add_argument("--support-mode", choices=["topq", "tau"], default="topq")
    ap.add_argument("--support-q", type=float, default=0.05)
    ap.add_argument("--support-tau", type=float, default=0.0)
    ap.add_argument("--tail-fraction", type=float, default=0.25)
    ap.add_argument("--boundary-radius", type=int, default=1)
    ap.add_argument("--ids-min", type=int, default=2)
    ap.add_argument("--ids-max", type=int, default=20)
    ap.add_argument("--rg-min", type=float, default=8.0)
    ap.add_argument("--aq-min", type=float, default=0.03)
    ap.add_argument("--score-org-min", type=float, default=0.0)
    return ap.parse_args()


def main() -> int:
    args = _parse_args()
    root_dir = Path(__file__).resolve().parents[2]
    out_root = (root_dir / args.out_root / args.run_id).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    args.init_field = (root_dir / args.init_field).resolve() if not args.init_field.is_absolute() else args.init_field
    if not args.init_field.exists():
        raise FileNotFoundError(f"init-field not found: {args.init_field}")

    seeds = _split_csv_int(args.seeds)
    cuda_devices = _split_csv_int(args.cuda_devices)

    conditions: list[Condition] = []
    if args.base_profile in {"all", "on_only", "on_off"}:
        conditions.append(
            Condition(
                "RB_on",
                beta_rb=1.0,
                metric_blend=float(args.metric_blend_on),
                note="Primary H2 regime",
                readback_null_mode="off",
                readback_delay_steps=0,
            )
        )
    if args.base_profile in {"all", "on_off"}:
        conditions.append(
            Condition(
                "RB_off",
                beta_rb=0.0,
                metric_blend=float(args.metric_blend_on),
                note="Readback ablation",
                readback_null_mode="off",
                readback_delay_steps=0,
            )
        )
        if args.base_profile == "all":
            conditions.append(
                Condition(
                    "RB_on_metric_blend_zero",
                    beta_rb=1.0,
                    metric_blend=float(args.metric_blend_frozen),
                    note="Geometry-frozen mediation control",
                    readback_null_mode="off",
                    readback_delay_steps=0,
                )
            )
    if args.include_shuffle_control:
        conditions.append(
            Condition(
                "RB_shuffle",
                beta_rb=1.0,
                metric_blend=float(args.metric_blend_on),
                note="Content-destroying null (spatial permutation)",
                readback_null_mode="shuffle",
                readback_delay_steps=0,
            )
        )
    if args.include_delay_control:
        conditions.append(
            Condition(
                "RB_delay",
                beta_rb=1.0,
                metric_blend=float(args.metric_blend_on),
                note="Timing null (delayed readback)",
                readback_null_mode="delay",
                readback_delay_steps=max(1, int(args.rb_delay_steps)),
            )
        )
    if not conditions:
        raise ValueError("No conditions resolved. Enable base-profile and/or extra controls.")

    matrix_spec = {
        "schema_id": "v19_readback_persistence_controls_v1",
        "run_id": args.run_id,
        "out_root": str(out_root),
        "sim_script": str(args.sim_script),
        "steps": int(args.steps),
        "nx": int(args.nx),
        "ny": int(args.ny),
        "dx": float(args.dx),
        "snapshot_interval": int(args.snapshot_interval),
        "storage_mode": args.storage_mode,
        "tail_window": int(args.tail_window),
        "init_field": str(args.init_field),
        "init_field_key": args.init_field_key,
        "k_iso_eps": float(args.k_iso_eps),
        "base_profile": args.base_profile,
        "include_shuffle_control": bool(args.include_shuffle_control),
        "include_delay_control": bool(args.include_delay_control),
        "rb_delay_steps": int(args.rb_delay_steps),
        "domain_mode": "adaptive",
        "nonlocal_mode": "on",
        "homeostat_mode": "off",
        "cuda_devices": cuda_devices,
        "seeds": seeds,
        "conditions": [
            {
                "name": c.name,
                "beta_rb": c.beta_rb,
                "metric_blend": c.metric_blend,
                "readback_null_mode": c.readback_null_mode,
                "readback_delay_steps": int(c.readback_delay_steps),
                "note": c.note,
            }
            for c in conditions
        ],
    }
    (out_root / "matrix_spec.json").write_text(json.dumps(matrix_spec, indent=2), encoding="utf-8")

    jobs: list[tuple[Condition, int, int]] = []
    idx = 0
    for condition in conditions:
        for seed in seeds:
            gpu = cuda_devices[idx % len(cuda_devices)]
            jobs.append((condition, seed, gpu))
            idx += 1

    per_run: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=len(cuda_devices)) as ex:
        futs = {
            ex.submit(_run_single, root_dir, args, condition, seed, gpu, out_root): (condition, seed, gpu)
            for condition, seed, gpu in jobs
        }
        for fut in as_completed(futs):
            condition, seed, gpu = futs[fut]
            try:
                row = fut.result()
                per_run.append(row)
            except Exception as exc:
                failures.append(
                    {
                        "condition": condition.name,
                        "seed": seed,
                        "gpu": gpu,
                        "error": str(exc),
                    }
                )

    per_run.sort(key=lambda r: (str(r.get("condition")), int(r.get("seed", -1))))

    per_condition: dict[str, Any] = {}
    for condition in sorted({str(r["condition"]) for r in per_run}):
        rows = [r for r in per_run if str(r["condition"]) == condition]
        per_condition[condition] = {
            "n_runs": len(rows),
            "readback_metrics": {
                "rb_vs_grad_tail_window": _stats(
                    [float(((r.get("readback_metrics") or {}).get("rb_vs_grad_tail_window") or {}).get("median")) for r in rows if isinstance((((r.get("readback_metrics") or {}).get("rb_vs_grad_tail_window") or {}).get("median")), (int, float))]
                ),
                "rb_gt_grad_pct_tail_window": _stats(
                    [float(((r.get("readback_metrics") or {}).get("rb_gt_grad_pct_tail_window") or {}).get("median")) for r in rows if isinstance((((r.get("readback_metrics") or {}).get("rb_gt_grad_pct_tail_window") or {}).get("median")), (int, float))]
                ),
                "rb_injection_norm_tail200_mean": _stats(
                    [
                        float((r.get("readback_metrics") or {}).get("rb_injection_norm_tail200_mean"))
                        for r in rows
                        if isinstance((r.get("readback_metrics") or {}).get("rb_injection_norm_tail200_mean"), (int, float))
                    ]
                ),
                "rb_injection_norm_tail200_p95": _stats(
                    [
                        float((r.get("readback_metrics") or {}).get("rb_injection_norm_tail200_p95"))
                        for r in rows
                        if isinstance((r.get("readback_metrics") or {}).get("rb_injection_norm_tail200_p95"), (int, float))
                    ]
                ),
                "rb_term_metric_update_norm_tail200_mean": _stats(
                    [
                        float((r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_tail200_mean"))
                        for r in rows
                        if isinstance(
                            (r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_tail200_mean"),
                            (int, float),
                        )
                    ]
                ),
                "rb_term_metric_update_norm_tail200_p95": _stats(
                    [
                        float((r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_tail200_p95"))
                        for r in rows
                        if isinstance(
                            (r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_tail200_p95"),
                            (int, float),
                        )
                    ]
                ),
                "rb_term_metric_update_norm_early200_mean": _stats(
                    [
                        float((r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_early200_mean"))
                        for r in rows
                        if isinstance(
                            (r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_early200_mean"),
                            (int, float),
                        )
                    ]
                ),
                "rb_term_metric_update_norm_early200_p95": _stats(
                    [
                        float((r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_early200_p95"))
                        for r in rows
                        if isinstance(
                            (r.get("readback_metrics") or {}).get("rb_term_metric_update_norm_early200_p95"),
                            (int, float),
                        )
                    ]
                ),
            },
            "persistence_metrics": {
                "score_id": _stats([float((r.get("persistence_metrics") or {}).get("score_id")) for r in rows if isinstance((r.get("persistence_metrics") or {}).get("score_id"), (int, float))]),
                "score_org": _stats([float((r.get("persistence_metrics") or {}).get("score_org")) for r in rows if isinstance((r.get("persistence_metrics") or {}).get("score_org"), (int, float))]),
            },
            "stability_metrics": {
                "dt_adv_fallback_fraction": _stats([float((r.get("stability_metrics") or {}).get("dt_adv_fallback_fraction")) for r in rows if isinstance((r.get("stability_metrics") or {}).get("dt_adv_fallback_fraction"), (int, float))]),
                "C_emergency_fallback_frac": _stats([float((r.get("stability_metrics") or {}).get("C_emergency_fallback_frac")) for r in rows if isinstance((r.get("stability_metrics") or {}).get("C_emergency_fallback_frac"), (int, float))]),
                "metric_reg_severity_p95": _stats([float((r.get("stability_metrics") or {}).get("metric_reg_severity_p95")) for r in rows if isinstance((r.get("stability_metrics") or {}).get("metric_reg_severity_p95"), (int, float))]),
                "K_reg_severity_p95": _stats([float((r.get("stability_metrics") or {}).get("K_reg_severity_p95")) for r in rows if isinstance((r.get("stability_metrics") or {}).get("K_reg_severity_p95"), (int, float))]),
            },
        }

    paired = _build_pairs(per_run)

    payload = {
        "schema_id": "v19_readback_persistence_controls_summary_v1",
        "matrix_root": str(out_root),
        "spec_path": str(out_root / "matrix_spec.json"),
        "n_jobs": len(jobs),
        "n_success": len(per_run),
        "n_failed": len(failures),
        "failures": failures,
        "per_condition": per_condition,
        "paired_deltas": paired,
        "per_run": per_run,
    }

    summary_json = out_root / "s42_readback_persistence_summary_v1.json"
    summary_md = out_root / "s42_readback_persistence_summary_v1.md"
    summary_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    _write_markdown(summary_md, payload)

    print(f"[OK] matrix_spec={out_root / 'matrix_spec.json'}")
    print(f"[OK] summary_json={summary_json}")
    print(f"[OK] summary_md={summary_md}")
    print(f"[OK] n_success={len(per_run)} n_failed={len(failures)}")
    if failures:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
