#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures as cf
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
MORPH_PROXY_POLICY_ID = "morph_proxy_v1_p2r_down_and_r_toward_1"
SETPOINT_ANCHOR_SOURCE_POLICY_ID = "value_anchor_source_init_v1"
SETPOINT_ANCHOR_LOCAL_POLICY_ID = "value_anchor_local_init_probe_v1"
CANDIDATE_SET_POLICY_ID = "iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1"


def _parse_csv_items(raw: str) -> list[str]:
    out: list[str] = []
    for item in raw.split(","):
        item = item.strip()
        if item:
            out.append(item)
    if not out:
        raise ValueError("Expected at least one item")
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


def _read_run_summary(telemetry_path: Path) -> dict[str, Any]:
    run_summary: dict[str, Any] | None = None
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("stage") == "run_summary":
                run_summary = row
    return run_summary or {}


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

    cmd = [python_bin, sim_script, *common_args, *extra_args]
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


def _resolve_or_build_init_field(
    *,
    condition: str,
    nx: int,
    ny: int,
    dx: float,
    python_bin: str,
) -> Path:
    primary = ROOT / f"outputs/landscapes/{condition}-nx{nx}/init_field.npz"
    alt = ROOT / f"outputs/landscapes/{condition}-nx{nx}-ny{ny}/init_field.npz"
    if primary.exists():
        return primary
    if alt.exists():
        return alt

    spec = ROOT / f"configs/landscapes/{condition}.json"
    if not spec.exists():
        raise FileNotFoundError(f"Missing landscape spec for condition {condition}: {spec}")
    out_dir = ROOT / f"outputs/landscapes/{condition}-nx{nx}"
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        python_bin,
        str(ROOT / "experiments/scripts/build_coherence_landscape.py"),
        "--spec",
        str(spec),
        "--nx",
        str(nx),
        "--ny",
        str(ny),
        "--dx",
        str(dx),
        "--out",
        str(out_dir),
    ]
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to compile init field for {condition}:\n{proc.stdout}")
    init_field = out_dir / "init_field.npz"
    if not init_field.exists():
        raise FileNotFoundError(f"Compiled init field missing after build: {init_field}")
    return init_field


def _select_candidate_configs(source_report: dict[str, Any]) -> list[dict[str, float]]:
    rows = source_report.get("rows", [])
    claim = [r for r in rows if r.get("claim_candidate")]
    if not claim:
        raise RuntimeError("Source sweep has no claim candidates")
    top5 = sorted(claim, key=lambda r: float(r.get("score", -1e9)), reverse=True)[:5]

    best_by_frac: dict[float, dict[str, Any]] = {}
    for row in claim:
        frac = float(row["setpoint_frac"])
        if frac not in best_by_frac or float(row["score"]) > float(best_by_frac[frac]["score"]):
            best_by_frac[frac] = row

    selected = top5 + [best_by_frac[k] for k in sorted(best_by_frac.keys())]
    dedup: dict[tuple[float, float, float], dict[str, float]] = {}
    for row in selected:
        key = (
            float(row["setpoint_frac"]),
            float(row["gain"]),
            float(row["cap"]),
        )
        dedup[key] = {
            "setpoint_frac": key[0],
            "gain": key[1],
            "cap": key[2],
        }
    return sorted(
        dedup.values(),
        key=lambda x: (x["setpoint_frac"], x["gain"], x["cap"]),
    )


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Run Iteration-2 claim-candidate generalization on additional conditions"
    )
    ap.add_argument(
        "--source-sweep-report",
        type=Path,
        default=ROOT / "outputs/v18-iter2-value-sweep/20260224-102241/sweep_report.json",
    )
    ap.add_argument("--out-dir", type=Path, default=ROOT / "outputs/v18-iter2-candidate-generalization")
    ap.add_argument("--conditions", default="cell-0,cell-1")
    ap.add_argument("--cuda-devices", default="0,1,2,3")
    ap.add_argument("--parallel-workers", type=int, default=4)
    ap.add_argument("--python-bin", default=str(ROOT / "venv/bin/python"))
    ap.add_argument("--sim-script", default="simulations/active/simulation-v18-cuda.py")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=512)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--headless-steps", type=int, default=600)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--ema-gamma", type=float, default=0.02)
    ap.add_argument("--saturation-threshold", type=float, default=0.10)
    ap.add_argument("--anti-mask-used-median-max-dev", type=float, default=0.03)
    ap.add_argument("--anti-mask-used-max", type=float, default=1.08)
    ap.add_argument(
        "--setpoint-anchor",
        choices=["per_condition_init", "source_init"],
        default="source_init",
        help="How VALUE setpoint is derived for transfer configs.",
    )
    args = ap.parse_args()

    source = json.loads(args.source_sweep_report.read_text(encoding="utf-8"))
    selected_configs = _select_candidate_configs(source)
    source_init_anchor = float(
        (source.get("a_active_init_probe") or {}).get("setpoint_value") or 0.0
    )
    if not (source_init_anchor > 0.0):
        raise RuntimeError(
            f"Invalid source A_active init anchor in {args.source_sweep_report}: {source_init_anchor}"
        )
    conditions = _parse_csv_items(args.conditions)
    cuda_devices = _parse_csv_items(args.cuda_devices)
    workers = min(max(1, args.parallel_workers), len(cuda_devices))
    cuda_devices = cuda_devices[:workers]

    ts = time.strftime("%Y%m%d-%H%M%S")
    out_root = args.out_dir.resolve() / ts
    out_root.mkdir(parents=True, exist_ok=True)

    print(f"[GEN] out_root={out_root}")
    print(f"[GEN] source_sweep={args.source_sweep_report.resolve()}")
    print(f"[GEN] selected_configs={len(selected_configs)}")
    print(f"[GEN] source_init_anchor={source_init_anchor:.12f}")
    print(f"[GEN] conditions={conditions}")
    print(f"[GEN] cuda_devices={cuda_devices} workers={workers}")

    all_condition_reports: dict[str, Any] = {}
    for condition in conditions:
        cond_dir = out_root / condition
        cond_dir.mkdir(parents=True, exist_ok=True)
        init_field = _resolve_or_build_init_field(
            condition=condition,
            nx=args.nx,
            ny=args.ny,
            dx=args.dx,
            python_bin=args.python_bin,
        )
        print(f"[GEN] condition={condition} init_field={init_field}")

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

        baseline = _run_case(
            out_dir=cond_dir,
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
            out_dir=cond_dir,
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
        if args.setpoint_anchor == "per_condition_init" and not (a_active_init > 0.0):
            raise RuntimeError(
                f"[{condition}] invalid init A_active probe for per_condition_init mode: {a_active_init}"
            )
        if args.setpoint_anchor == "source_init":
            setpoint_anchor = source_init_anchor
            setpoint_anchor_policy_id = SETPOINT_ANCHOR_SOURCE_POLICY_ID
        else:
            setpoint_anchor = float(a_active_init)
            setpoint_anchor_policy_id = SETPOINT_ANCHOR_LOCAL_POLICY_ID
        print(
            f"[GEN:{condition}] setpoint_anchor={setpoint_anchor:.12f} mode={args.setpoint_anchor} "
            f"policy={setpoint_anchor_policy_id}",
            flush=True,
        )

        rows: list[dict[str, Any]] = []
        lock = threading.Lock()
        progress = {"done": 0}
        n_cases = len(selected_configs)
        queues: dict[str, list[dict[str, float]]] = {d: [] for d in cuda_devices}
        for idx, cfg in enumerate(selected_configs):
            queues[cuda_devices[idx % len(cuda_devices)]].append(cfg)

        def _evaluate(cfg: dict[str, float], raw: dict[str, Any]) -> dict[str, Any]:
            ratios = raw["summary_pack"]["morphology_summary"].get("ratios", {})
            run = raw["run_summary"]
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
                "case_id": raw["case_id"],
                "setpoint_frac": cfg["setpoint_frac"],
                "setpoint_value": cfg["setpoint_frac"] * setpoint_anchor,
                "gain": cfg["gain"],
                "cap": cfg["cap"],
                "r_tail_over_init": r_tail,
                "p2r_tail_over_init": p2r_tail,
                "homeostat_saturation_fraction": sat_frac,
                "homeostat_validity": run.get("homeostat_validity"),
                "homeostat_invalid_reason": run.get("homeostat_invalid_reason"),
                "domain_cap_hit_fraction": cap_frac,
                "domain_scale_used_median": used_med,
                "domain_scale_used_max": used_max,
                "sat_ok": sat_ok,
                "cap_ok": cap_ok,
                "anti_mask_ok": anti_mask_ok,
                "morph_improved_vs_baseline": morph_improved,
                "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
                "claim_candidate": claim_candidate,
                "score": score,
                "telemetry_path": raw["telemetry_path"],
                "run_summary_path": str((cond_dir / "runs" / raw["case_id"] / "result.json").resolve()),
                "cuda_device": raw.get("cuda_device"),
            }

        def _worker(device_id: str, cfgs: list[dict[str, float]]) -> None:
            for cfg in cfgs:
                case_id = (
                    f"f{cfg['setpoint_frac']:.2f}_cap{cfg['cap']:.3f}_g{cfg['gain']:.3f}".replace(".", "p")
                )
                setpoint_value = cfg["setpoint_frac"] * setpoint_anchor
                raw = _run_case(
                    out_dir=cond_dir,
                    case_id=case_id,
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
                        str(cfg["gain"]),
                        "--homeostat-cap",
                        str(cfg["cap"]),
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
                        "RC_HOMEOSTAT_VALUE_A_ACTIVE": f"{setpoint_value:.16g}",
                        "RC_HOMEOSTAT_SATURATION_INVALID_THRESH": f"{args.saturation_threshold:.16g}",
                    },
                    cuda_device=device_id,
                )
                eval_row = _evaluate(cfg, raw)
                with lock:
                    rows.append(eval_row)
                    progress["done"] += 1
                    print(
                        f"[GEN:{condition}] ({progress['done']}/{n_cases}) case={case_id} "
                        f"gpu={device_id} sat={eval_row['homeostat_saturation_fraction']:.4f} "
                        f"validity={eval_row['homeostat_validity']}",
                        flush=True,
                    )

        with cf.ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [
                pool.submit(_worker, dev, queues[dev]) for dev in cuda_devices if queues[dev]
            ]
            for fut in cf.as_completed(futures):
                fut.result()

        rows = sorted(rows, key=lambda r: (-r["claim_candidate"], -r["score"]))
        survivors = [r for r in rows if r["claim_candidate"]]
        cond_report = {
            "condition": condition,
            "init_field": str(init_field.resolve()),
            "baseline_off": {
                "r_tail_over_init": baseline_r,
                "p2r_tail_over_init": baseline_p2r,
                "telemetry_path": baseline["telemetry_path"],
            },
            "a_active_init_probe": {
                "setpoint_value": a_active_init,
                "telemetry_path": init_probe["telemetry_path"],
            },
            "setpoint_anchor_mode": args.setpoint_anchor,
            "setpoint_anchor_policy_id": setpoint_anchor_policy_id,
            "setpoint_anchor_value": setpoint_anchor,
            "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
            "summary": {
                "rows": len(rows),
                "survivor_count": len(survivors),
                "valid_count": sum(1 for r in rows if r["homeostat_validity"] == "valid"),
                "sat_ok_count": sum(1 for r in rows if r["sat_ok"]),
            },
            "top_rows": rows[:10],
            "rows_all": rows,
        }
        (cond_dir / "condition_report.json").write_text(
            json.dumps(cond_report, indent=2, sort_keys=True), encoding="utf-8"
        )
        all_condition_reports[condition] = cond_report
        print(
            f"[GEN:{condition}] survivors={len(survivors)}/{len(rows)} "
            f"valid={cond_report['summary']['valid_count']}",
            flush=True,
        )

    final = {
        "source_sweep_report": str(args.source_sweep_report.resolve()),
        "policy_ids": {
            "candidate_set_policy_id": CANDIDATE_SET_POLICY_ID,
            "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
            "setpoint_anchor_source_policy_id": SETPOINT_ANCHOR_SOURCE_POLICY_ID,
            "setpoint_anchor_local_policy_id": SETPOINT_ANCHOR_LOCAL_POLICY_ID,
        },
        "selected_configs": selected_configs,
        "conditions": all_condition_reports,
    }
    (out_root / "generalization_report.json").write_text(
        json.dumps(final, indent=2, sort_keys=True), encoding="utf-8"
    )
    policy_manifest = {
        "source_sweep_report": str(args.source_sweep_report.resolve()),
        "source_generalization_report": str((out_root / "generalization_report.json").resolve()),
        "policy_ids": {
            "homeostat_validity_precedence_policy_id": (
                "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
            ),
            "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
            "low_bandwidth_policy_id": "domain_remap_interval_gate_v1",
            "A_active_policy_id": "A0_postRK2_preRemap_thr0p5_nomorph",
            "setpoint_anchor_source_policy_id": SETPOINT_ANCHOR_SOURCE_POLICY_ID,
            "setpoint_anchor_local_policy_id": SETPOINT_ANCHOR_LOCAL_POLICY_ID,
            "morph_proxy_policy_id": MORPH_PROXY_POLICY_ID,
            "candidate_set_policy_id": CANDIDATE_SET_POLICY_ID,
        },
        "threshold_manifest": {
            "saturation_eps": 1e-12,
            "saturation_invalid_threshold": float(args.saturation_threshold),
        },
        "candidate_set": selected_configs,
    }
    (out_root / "policy_manifest.json").write_text(
        json.dumps(policy_manifest, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(f"[DONE] report={out_root / 'generalization_report.json'}")
    print(f"[DONE] policy_manifest={out_root / 'policy_manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
