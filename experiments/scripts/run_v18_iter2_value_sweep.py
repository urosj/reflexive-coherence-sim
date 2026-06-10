#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures as cf
import itertools
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.scripts.homeostat_iter1_parity import build_summary_pack


HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
SETPOINT_ANCHOR_POLICY_ID = "value_anchor_local_init_probe_v1"
MORPH_PROXY_POLICY_ID = "morph_proxy_v1_p2r_down_and_r_toward_1"
INIT_PROBE_DEGENERACY_POLICY_ID = "init_probe_degeneracy_v1_a_active_init_empty_mask"
INIT_PROBE_PRECEDENCE_POLICY_ID = "init_probe_precedence_v1_degenerate_then_anchor"
INIT_PROBE_ACTION_POLICY_ID = "init_probe_action_v1_fail_fast"
INIT_PROBE_EMPTY_EPS = 1e-12


def _parse_csv_floats(raw: str) -> list[float]:
    out = []
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        out.append(float(item))
    if not out:
        raise ValueError("Expected at least one numeric item")
    return out


def _parse_csv_ints(raw: str) -> list[int]:
    out = []
    for item in raw.split(","):
        item = item.strip()
        if not item:
            continue
        out.append(int(item))
    if not out:
        raise ValueError("Expected at least one integer item")
    return out


def _find_hook_stream(stdout_text: str) -> Path:
    matches = list(HOOK_STREAM_RE.finditer(stdout_text))
    if not matches:
        raise RuntimeError("No [TELEMETRY] hook_stream path found in simulator output")
    path = Path(matches[-1].group("path").strip())
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Telemetry path does not exist: {path}")
    return path


def _format_case_float(value: float) -> str:
    # Fixed-point token avoids scientific notation and preserves small-value distinctions
    # (e.g., 0.0005 vs 0.001) so case IDs stay collision-free.
    token = format(float(value), ".12f").rstrip("0").rstrip(".")
    if token in {"", "-0"}:
        token = "0"
    return token.replace("-", "m").replace(".", "p")


def _read_run_summary(telemetry_path: Path) -> dict[str, Any]:
    run_summary: dict[str, Any] | None = None
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("stage") == "run_summary":
                run_summary = row
    return run_summary or {}


def _build_init_probe_diagnostics(run_summary: dict[str, Any], *, seed: int) -> dict[str, Any]:
    keys = [
        "A_active_policy_id",
        "A_active_threshold",
        "A_active_mask_source",
        "A_active_morph_cleanup",
        "homeostat_target",
        "homeostat_setpoint_policy",
        "homeostat_setpoint_value",
        "homeostat_measure_median",
        "step",
        "steps_total",
    ]
    return {
        "seed": int(seed),
        "probe_fields": {k: run_summary.get(k) for k in keys},
        "init_probe_policy_ids": {
            "init_probe_degeneracy_policy_id": INIT_PROBE_DEGENERACY_POLICY_ID,
            "init_probe_precedence_policy_id": INIT_PROBE_PRECEDENCE_POLICY_ID,
            "init_probe_action_policy_id": INIT_PROBE_ACTION_POLICY_ID,
            "setpoint_anchor_policy_id": SETPOINT_ANCHOR_POLICY_ID,
        },
        "diagnostic": (
            "A_active_init_probe is non-positive at the local init probe. "
            "This seed is degenerate for VALUE anchoring under the current A_active policy."
        ),
    }


def _run_case(
    *,
    out_dir: Path,
    case_id: str,
    common_args: list[str],
    sim_script: str,
    python_bin: str,
    extra_args: list[str],
    env_overrides: dict[str, str],
    cuda_device: str | None,
) -> dict[str, Any]:
    case_dir = out_dir / "runs" / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    log_path = case_dir / "run.log"

    cmd = [python_bin, sim_script, *common_args]
    sim_name = Path(sim_script).name
    if sim_name in {"simulation-v17-cuda.py", "simulation-v18-cuda.py"}:
        cmd.extend(["--video-out", str((case_dir / "simulation_output.mp4").resolve())])
    cmd.extend(extra_args)
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "0"
    if cuda_device is not None:
        env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
    env.update(env_overrides)

    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    dt_wall = time.perf_counter() - t0
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(
            f"Case {case_id} failed with return code {proc.returncode}; see {log_path}"
        )

    telemetry_path = _find_hook_stream(proc.stdout)
    pack = build_summary_pack(telemetry_path=telemetry_path)
    run_summary = _read_run_summary(telemetry_path)

    row = {
        "case_id": case_id,
        "wall_seconds": float(dt_wall),
        "telemetry_path": str(telemetry_path),
        "summary_pack": pack,
        "run_summary": run_summary,
        "command": cmd,
        "env_overrides": dict(sorted(env_overrides.items())),
        "cuda_device": cuda_device,
    }
    (case_dir / "result.json").write_text(
        json.dumps(row, indent=2, sort_keys=True), encoding="utf-8"
    )
    return row


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Paper-17 Iteration-2 VALUE setpoint sweep on pinned v18 imploder envelope"
    )
    ap.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / "v18-iter2-value-sweep")
    ap.add_argument("--python-bin", default=str(ROOT / "venv" / "bin" / "python"))
    ap.add_argument("--sim-script", default="simulations/active/simulation-v18-cuda.py")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=512)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--headless-steps", type=int, default=600)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--gains", default="0.001,0.002,0.005,0.01,0.02,0.05,0.1")
    ap.add_argument("--caps", default="0.01,0.02,0.03,0.05,0.08")
    ap.add_argument("--setpoint-fracs", default="0.70,0.80,0.90,0.95,1.00")
    ap.add_argument("--cuda-devices", default="0,1,2,3")
    ap.add_argument("--parallel-workers", type=int, default=4)
    ap.add_argument("--ema-gamma", type=float, default=0.02)
    ap.add_argument("--saturation-threshold", type=float, default=0.10)
    ap.add_argument("--anti-mask-used-median-max-dev", type=float, default=0.03)
    ap.add_argument("--anti-mask-used-max", type=float, default=1.08)
    args = ap.parse_args()

    out_dir = args.out_dir.resolve()
    ts = time.strftime("%Y%m%d-%H%M%S")
    out_dir = out_dir / ts
    out_dir.mkdir(parents=True, exist_ok=True)

    gains = _parse_csv_floats(args.gains)
    caps = _parse_csv_floats(args.caps)
    setpoint_fracs = _parse_csv_floats(args.setpoint_fracs)
    cuda_devices = [str(v) for v in _parse_csv_ints(args.cuda_devices)]
    if args.parallel_workers < 1:
        raise ValueError("--parallel-workers must be >= 1")
    worker_count = min(args.parallel_workers, len(cuda_devices))
    cuda_devices = cuda_devices[:worker_count]
    n_total = len(gains) * len(caps) * len(setpoint_fracs)

    init_field = ROOT / f"outputs/landscapes/cell-4-nx{args.nx}/init_field.npz"
    if not init_field.exists():
        alt = ROOT / f"outputs/landscapes/cell-4-nx{args.nx}-ny{args.ny}/init_field.npz"
        if alt.exists():
            init_field = alt
    if not init_field.exists():
        raise FileNotFoundError(
            f"Missing compiled init field for pinned sweep envelope: {init_field}"
        )

    common_args = [
        "--headless",
        "--no-vispy",
        "--headless-steps",
        str(args.headless_steps),
        "--nx",
        str(args.nx),
        "--ny",
        str(args.ny),
        "--dx",
        str(args.dx),
        "--seed",
        str(args.seed),
        "--snapshot-interval",
        str(args.snapshot_interval),
        "--storage-mode",
        "memory",
        "--closure-mode",
        "soft",
        "--nonlocal-mode",
        "on",
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--domain-mode",
        "adaptive",
        "--domain-adapt-strength",
        "0.30",
        "--domain-adapt-interval",
        "50",
        "--init-mode",
        "field",
        "--init-field",
        str(init_field),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
        "--metric-blend",
        "0.0225",
        "--detk-reg-mode",
        "abs_clamp",
        "--detk-min",
        "1e-6",
        "--k-iso-eps",
        "1e-3",
    ]

    print(f"[SWEEP] out_dir={out_dir}")
    print(f"[SWEEP] total_cases={n_total}")
    print(f"[SWEEP] cuda_devices={cuda_devices} workers={worker_count}")

    baseline = _run_case(
        out_dir=out_dir,
        case_id="baseline-off",
        common_args=common_args,
        sim_script=args.sim_script,
        python_bin=args.python_bin,
        extra_args=[
            "--homeostat-mode",
            "off",
            "--homeostat-target",
            "A_active",
            "--homeostat-setpoint",
            "init",
            "--homeostat-gain",
            "0.0",
            "--homeostat-cap",
            "0.0",
            "--homeostat-ema-gamma",
            str(args.ema_gamma),
            "--homeostat-source-shape",
            "mask_high",
            "--homeostat-source-cap",
            "0.0",
            "--homeostat-source-balance",
            "global",
        ],
        env_overrides={},
        cuda_device=cuda_devices[0],
    )
    baseline_ratios = baseline["summary_pack"]["morphology_summary"].get("ratios", {})
    baseline_r = float(baseline_ratios.get("R_tail_over_init", 0.0))
    baseline_p2r = float(baseline_ratios.get("p2r_tail_over_init", 0.0))

    init_probe = _run_case(
        out_dir=out_dir,
        case_id="init-probe-domain-init",
        common_args=common_args,
        sim_script=args.sim_script,
        python_bin=args.python_bin,
        extra_args=[
            "--homeostat-mode",
            "domain",
            "--homeostat-target",
            "A_active",
            "--homeostat-setpoint",
            "init",
            "--homeostat-gain",
            "0.0",
            "--homeostat-cap",
            "0.0",
            "--homeostat-ema-gamma",
            str(args.ema_gamma),
            "--homeostat-source-shape",
            "mask_high",
            "--homeostat-source-cap",
            "0.0",
            "--homeostat-source-balance",
            "global",
        ],
        env_overrides={},
        cuda_device=cuda_devices[0],
    )
    a_active_init = float(init_probe["run_summary"].get("homeostat_setpoint_value", 0.0))
    count_ge_thr_raw = init_probe["run_summary"].get("homeostat_a_active_count_ge_thr")
    count_ge_thr = int(count_ge_thr_raw) if count_ge_thr_raw is not None else None
    degenerate_by_eps = a_active_init <= INIT_PROBE_EMPTY_EPS
    degenerate_by_count = (count_ge_thr == 0) if count_ge_thr is not None else False
    init_probe_degenerate = degenerate_by_eps or degenerate_by_count
    if init_probe_degenerate:
        diag = _build_init_probe_diagnostics(init_probe["run_summary"], seed=args.seed)
        diag["a_active_init_probe"] = a_active_init
        diag["a_active_init_probe_eps"] = INIT_PROBE_EMPTY_EPS
        diag["a_active_count_ge_thr"] = count_ge_thr
        diag["degenerate_by_eps"] = degenerate_by_eps
        diag["degenerate_by_count"] = degenerate_by_count
        diag["homeostat_init_probe_status"] = "degenerate_zero"
        diag["init_probe_telemetry_path"] = init_probe["telemetry_path"]
        diag_path = out_dir / "degenerate_init_probe.json"
        diag_path.write_text(json.dumps(diag, indent=2, sort_keys=True), encoding="utf-8")
        print(
            f"[ERROR] degenerate_init_probe a_active_init={a_active_init:.16g} "
            f"count_ge_thr={count_ge_thr} seed={args.seed} diagnostics={diag_path}",
            flush=True,
        )
        raise RuntimeError(
            "Could not resolve non-degenerate A_active init setpoint; "
            f"got {a_active_init}. See {diag_path}"
        )

    print(f"[SWEEP] baseline_R_tail_over_init={baseline_r:.6f}")
    print(f"[SWEEP] baseline_p2r_tail_over_init={baseline_p2r:.6f}")
    print(f"[SWEEP] A_active_init_probe={a_active_init:.6f}")

    rows: list[dict[str, Any]] = []
    case_specs: list[dict[str, Any]] = []
    for frac, cap, gain in itertools.product(setpoint_fracs, caps, gains):
        setpoint_value = frac * a_active_init
        case_id = (
            f"f{_format_case_float(frac)}"
            f"_cap{_format_case_float(cap)}"
            f"_g{_format_case_float(gain)}"
        )
        case_specs.append(
            {
                "case_id": case_id,
                "setpoint_frac": float(frac),
                "setpoint_value": float(setpoint_value),
                "gain": float(gain),
                "cap": float(cap),
            }
        )
    case_ids = [spec["case_id"] for spec in case_specs]
    if len(case_ids) != len(set(case_ids)):
        raise RuntimeError(
            "Non-unique case IDs detected; adjust case-id formatting to avoid collisions."
        )

    device_queues: dict[str, list[dict[str, Any]]] = {dev: [] for dev in cuda_devices}
    for idx, spec in enumerate(case_specs):
        device = cuda_devices[idx % len(cuda_devices)]
        device_queues[device].append(spec)

    progress = {"completed": 0}
    lock = threading.Lock()

    def _evaluate_row(spec: dict[str, Any], raw_row: dict[str, Any]) -> dict[str, Any]:
        ratios = raw_row["summary_pack"]["morphology_summary"].get("ratios", {})
        run = raw_row["run_summary"]
        r_tail = float(ratios.get("R_tail_over_init", 0.0))
        p2r_tail = float(ratios.get("p2r_tail_over_init", 0.0))
        sat_frac = float(run.get("homeostat_saturation_fraction", 0.0))
        sat_thresh = float(run.get("homeostat_saturation_invalid_threshold", args.saturation_threshold))
        cap_frac = float(run.get("domain_cap_hit_fraction", 0.0))
        cap_thresh = float(run.get("domain_cap_hit_invalid_threshold", 0.10))
        used_med = float(run.get("domain_scale_used_median", 1.0))
        used_max = float(run.get("domain_scale_used_max", 1.0))

        sat_ok = sat_frac <= sat_thresh
        cap_ok = cap_frac <= cap_thresh
        anti_mask_ok = (abs(used_med - 1.0) <= args.anti_mask_used_median_max_dev) and (
            used_max <= args.anti_mask_used_max
        )
        morph_improved = (p2r_tail < baseline_p2r) and (
            abs(r_tail - 1.0) < abs(baseline_r - 1.0)
        )
        claim_candidate = sat_ok and cap_ok and anti_mask_ok and morph_improved
        score = (baseline_p2r - p2r_tail) + (abs(baseline_r - 1.0) - abs(r_tail - 1.0))

        return {
            "case_id": spec["case_id"],
            "setpoint_frac": spec["setpoint_frac"],
            "setpoint_value": spec["setpoint_value"],
            "gain": spec["gain"],
            "cap": spec["cap"],
            "r_tail_over_init": float(r_tail),
            "p2r_tail_over_init": float(p2r_tail),
            "homeostat_saturation_fraction": float(sat_frac),
            "homeostat_saturation_invalid_threshold": float(sat_thresh),
            "domain_cap_hit_fraction": float(cap_frac),
            "domain_cap_hit_invalid_threshold": float(cap_thresh),
            "domain_scale_used_median": float(used_med),
            "domain_scale_used_max": float(used_max),
            "homeostat_validity": run.get("homeostat_validity"),
            "homeostat_invalid_reason": run.get("homeostat_invalid_reason"),
            "sat_ok": bool(sat_ok),
            "cap_ok": bool(cap_ok),
            "anti_mask_ok": bool(anti_mask_ok),
            "morph_improved_vs_baseline": bool(morph_improved),
            "claim_candidate": bool(claim_candidate),
            "score": float(score),
            "wall_seconds": float(raw_row["wall_seconds"]),
            "telemetry_path": raw_row["telemetry_path"],
            "run_summary_path": str((out_dir / "runs" / spec["case_id"] / "result.json").resolve()),
            "cuda_device": raw_row.get("cuda_device"),
        }

    def _worker(device_id: str, specs: list[dict[str, Any]]) -> None:
        for spec in specs:
            raw_row = _run_case(
                out_dir=out_dir,
                case_id=spec["case_id"],
                common_args=common_args,
                sim_script=args.sim_script,
                python_bin=args.python_bin,
                extra_args=[
                    "--homeostat-mode",
                    "domain",
                    "--homeostat-target",
                    "A_active",
                    "--homeostat-setpoint",
                    "VALUE",
                    "--homeostat-gain",
                    str(spec["gain"]),
                    "--homeostat-cap",
                    str(spec["cap"]),
                    "--homeostat-ema-gamma",
                    str(args.ema_gamma),
                    "--homeostat-source-shape",
                    "mask_high",
                    "--homeostat-source-cap",
                    "0.0",
                    "--homeostat-source-balance",
                    "global",
                ],
                env_overrides={
                    "RC_HOMEOSTAT_VALUE_A_ACTIVE": f"{spec['setpoint_value']:.16g}",
                    "RC_HOMEOSTAT_SATURATION_INVALID_THRESH": f"{args.saturation_threshold:.16g}",
                },
                cuda_device=device_id,
            )
            eval_row = _evaluate_row(spec, raw_row)
            with lock:
                rows.append(eval_row)
                progress["completed"] += 1
                print(
                    f"[SWEEP] ({progress['completed']}/{n_total}) case={spec['case_id']} "
                    f"gpu={device_id} sat={eval_row['homeostat_saturation_fraction']:.4f} "
                    f"validity={eval_row['homeostat_validity']}",
                    flush=True,
                )

    with cf.ThreadPoolExecutor(max_workers=worker_count) as pool:
        futures = [
            pool.submit(_worker, device_id, specs)
            for device_id, specs in device_queues.items()
            if specs
        ]
        for fut in cf.as_completed(futures):
            fut.result()

    rows = sorted(rows, key=lambda r: r["case_id"])
    rows_sorted = sorted(rows, key=lambda r: (-r["claim_candidate"], -r["score"]))
    top10 = rows_sorted[:10]
    survivors = [r for r in rows if r["claim_candidate"]]

    report = {
        "iteration": "paper17-iter2",
        "purpose": "Pinned VALUE x gain x cap sweep for claim-grade H1 candidates",
        "policy_ids": {
            "setpoint_anchor_policy_id": SETPOINT_ANCHOR_POLICY_ID,
            "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
            "init_probe_degeneracy_policy_id": INIT_PROBE_DEGENERACY_POLICY_ID,
            "init_probe_precedence_policy_id": INIT_PROBE_PRECEDENCE_POLICY_ID,
            "init_probe_action_policy_id": INIT_PROBE_ACTION_POLICY_ID,
        },
        "envelope": {
            "seed": args.seed,
            "nx": args.nx,
            "ny": args.ny,
            "dx": args.dx,
            "headless_steps": args.headless_steps,
            "snapshot_interval": args.snapshot_interval,
            "init_field": str(init_field.resolve()),
            "closure_mode": "soft",
            "nonlocal_mode": "on",
            "domain_mode": "adaptive",
            "domain_adapt_strength": 0.30,
            "domain_adapt_interval": 50,
            "metric_blend": 0.0225,
            "detk_reg_mode": "abs_clamp",
            "detk_min": 1e-6,
            "k_iso_eps": 1e-3,
        },
        "grid": {
            "setpoint_fracs": setpoint_fracs,
            "caps": caps,
            "gains": gains,
            "total_cases": n_total,
        },
        "thresholds": {
            "saturation_threshold": args.saturation_threshold,
            "anti_mask_used_median_max_dev": args.anti_mask_used_median_max_dev,
            "anti_mask_used_max": args.anti_mask_used_max,
        },
        "proxy_definition": {
            "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
            "morph_improved_rule": (
                "p2r_tail_over_init decreases vs baseline AND "
                "abs(R_tail_over_init-1.0) decreases vs baseline"
            ),
        },
        "baseline_off": {
            "r_tail_over_init": baseline_r,
            "p2r_tail_over_init": baseline_p2r,
            "telemetry_path": baseline["telemetry_path"],
        },
        "a_active_init_probe": {
            "setpoint_value": a_active_init,
            "a_active_count_ge_thr": count_ge_thr,
            "a_active_init_probe_eps": INIT_PROBE_EMPTY_EPS,
            "telemetry_path": init_probe["telemetry_path"],
            "setpoint_anchor_policy_id": SETPOINT_ANCHOR_POLICY_ID,
            "init_probe_degeneracy_policy_id": INIT_PROBE_DEGENERACY_POLICY_ID,
            "init_probe_precedence_policy_id": INIT_PROBE_PRECEDENCE_POLICY_ID,
            "init_probe_action_policy_id": INIT_PROBE_ACTION_POLICY_ID,
        },
        "summary": {
            "survivor_count": len(survivors),
            "sat_ok_count": sum(1 for r in rows if r["sat_ok"]),
            "cap_ok_count": sum(1 for r in rows if r["cap_ok"]),
            "anti_mask_ok_count": sum(1 for r in rows if r["anti_mask_ok"]),
            "morph_improved_count": sum(1 for r in rows if r["morph_improved_vs_baseline"]),
        },
        "top10": top10,
        "rows": rows,
    }
    (out_dir / "sweep_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True), encoding="utf-8"
    )
    policy_manifest = {
        "source_sweep_report": str((out_dir / "sweep_report.json").resolve()),
        "policy_ids": {
            "homeostat_validity_precedence_policy_id": (
                "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
            ),
            "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
            "low_bandwidth_policy_id": "domain_remap_interval_gate_v1",
            "A_active_policy_id": "A0_postRK2_preRemap_thr0p5_nomorph",
            "setpoint_anchor_local_policy_id": SETPOINT_ANCHOR_POLICY_ID,
            "setpoint_anchor_source_policy_id": "value_anchor_source_init_v1",
            "init_probe_degeneracy_policy_id": INIT_PROBE_DEGENERACY_POLICY_ID,
            "init_probe_precedence_policy_id": INIT_PROBE_PRECEDENCE_POLICY_ID,
            "init_probe_action_policy_id": INIT_PROBE_ACTION_POLICY_ID,
            "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
            "candidate_set_policy_id": "iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1",
        },
        "threshold_manifest": {
            "saturation_eps": 1e-12,
            "saturation_invalid_threshold": float(args.saturation_threshold),
        },
        "candidate_set": [
            {
                "setpoint_frac": float(r["setpoint_frac"]),
                "gain": float(r["gain"]),
                "cap": float(r["cap"]),
            }
            for r in sorted(
                survivors,
                key=lambda rr: (
                    float(rr["setpoint_frac"]),
                    float(rr["gain"]),
                    float(rr["cap"]),
                ),
            )
        ],
    }
    (out_dir / "policy_manifest.json").write_text(
        json.dumps(policy_manifest, indent=2, sort_keys=True), encoding="utf-8"
    )

    lines = [
        "case_id,setpoint_frac,setpoint_value,gain,cap,"
        "r_tail_over_init,p2r_tail_over_init,"
        "homeostat_saturation_fraction,domain_cap_hit_fraction,"
        "domain_scale_used_median,domain_scale_used_max,"
        "homeostat_validity,homeostat_invalid_reason,"
        "sat_ok,cap_ok,anti_mask_ok,morph_improved_vs_baseline,claim_candidate,score,wall_seconds"
    ]
    for r in rows:
        lines.append(
            f"{r['case_id']},{r['setpoint_frac']:.2f},{r['setpoint_value']:.8f},{r['gain']:.6f},{r['cap']:.6f},"
            f"{r['r_tail_over_init']:.8f},{r['p2r_tail_over_init']:.8f},"
            f"{r['homeostat_saturation_fraction']:.8f},{r['domain_cap_hit_fraction']:.8f},"
            f"{r['domain_scale_used_median']:.8f},{r['domain_scale_used_max']:.8f},"
            f"{r['homeostat_validity']},{r['homeostat_invalid_reason']},"
            f"{int(r['sat_ok'])},{int(r['cap_ok'])},{int(r['anti_mask_ok'])},{int(r['morph_improved_vs_baseline'])},{int(r['claim_candidate'])},"
            f"{r['score']:.8f},{r['wall_seconds']:.4f}"
        )
    (out_dir / "sweep_rows.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[DONE] report={out_dir / 'sweep_report.json'}")
    print(f"[DONE] rows_csv={out_dir / 'sweep_rows.csv'}")
    print(f"[DONE] policy_manifest={out_dir / 'policy_manifest.json'}")
    print(f"[DONE] survivors={len(survivors)}/{n_total}")
    for idx_top, top in enumerate(top10[:5], start=1):
        print(
            f"[TOP{idx_top}] case={top['case_id']} sat={top['homeostat_saturation_fraction']:.4f} "
            f"cap_hit={top['domain_cap_hit_fraction']:.4f} "
            f"R={top['r_tail_over_init']:.4f} p2r={top['p2r_tail_over_init']:.4f} "
            f"claim_candidate={top['claim_candidate']} validity={top['homeostat_validity']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
