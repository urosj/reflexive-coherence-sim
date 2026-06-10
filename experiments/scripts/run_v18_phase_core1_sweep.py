#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.scripts.homeostat_iter1_parity import build_summary_pack

HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


@dataclass(frozen=True)
class CaseSpec:
    case_id: str
    family: str
    knobs: dict[str, Any]
    env: dict[str, str]
    extra_args: list[str]


def _parse_csv_floats(raw: str, *, arg_name: str) -> list[float]:
    vals: list[float] = []
    for token in raw.split(","):
        t = token.strip()
        if not t:
            continue
        try:
            vals.append(float(t))
        except ValueError as exc:
            raise argparse.ArgumentTypeError(f"Invalid float in {arg_name}: {t}") from exc
    if not vals:
        raise argparse.ArgumentTypeError(f"{arg_name} produced an empty value list")
    return vals


def _fmt_case_suffix(v: float) -> str:
    txt = f"{v:.6g}"
    return txt.replace("-", "m").replace(".", "p")


def _build_equal_windows(total_steps: int, window_count: int) -> list[dict[str, Any]]:
    if total_steps < 1:
        raise ValueError("total_steps must be >= 1")
    if window_count < 1:
        raise ValueError("window_count must be >= 1")
    windows: list[dict[str, Any]] = []
    for k in range(window_count):
        lo = (k * total_steps) // window_count + 1
        hi = ((k + 1) * total_steps) // window_count
        if hi < lo:
            continue
        windows.append(
            {
                "index": k,
                "id": f"w{k:02d}_{lo:04d}_{hi:04d}",
                "lo": lo,
                "hi": hi,
            }
        )
    return windows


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


def _safe_ratio(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    if abs(b) < 1e-18:
        return None
    return a / b


def _window_means(
    telemetry_path: Path,
    *,
    total_steps: int,
    window_count: int,
) -> dict[str, Any]:
    windows = _build_equal_windows(total_steps=total_steps, window_count=window_count)
    by_stage: dict[str, dict[int, list[dict[str, Any]]]] = {
        "post_core_pre_closure": {},
        "post_gradC": {},
        "post_J_postclamp": {},
        "post_divergence": {},
        "post_phi": {},
        "post_K_raw": {},
    }
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            stage = row.get("stage")
            step = row.get("step")
            if stage not in by_stage or not isinstance(step, int):
                continue
            by_stage[stage].setdefault(step, []).append(row)

    out: dict[str, Any] = {"windowing_policy_id": "rhs_windowing_v1_equal10_over_total_steps"}
    out["windows"] = {}
    out["windows_meta"] = windows
    for w in windows:
        w_name = w["id"]
        steps = list(range(int(w["lo"]), int(w["hi"]) + 1))
        enabled_steps: set[int] = set()
        for s in steps:
            rows = by_stage["post_core_pre_closure"].get(s, [])
            if not rows:
                continue
            if float(rows[-1].get("homeostat_enabled", 0.0)) > 0.5:
                enabled_steps.add(s)

        def stage_mean(stage: str, key: str, mode: str) -> float | None:
            vals: list[float] = []
            for s in steps:
                use = (
                    mode == "all"
                    or (mode == "enabled" and s in enabled_steps)
                    or (mode == "non_enabled" and s not in enabled_steps)
                )
                if not use:
                    continue
                for row in by_stage[stage].get(s, []):
                    v = row.get(key)
                    if isinstance(v, (int, float)):
                        vals.append(float(v))
            if not vals:
                return None
            return mean(vals)

        out["windows"][w_name] = {}
        for mode in ("all", "enabled", "non_enabled"):
            grad = stage_mean("post_gradC", "gradC_rms", mode)
            jrms = stage_mean("post_J_postclamp", "J_rms", mode)
            div = stage_mean("post_divergence", "dCdt_flux_rms", mode)
            phi = stage_mean("post_phi", "phi_rms", mode)
            p2r = stage_mean("post_core_pre_closure", "p2r_C", mode)
            rm = stage_mean("post_core_pre_closure", "R_M", mode)
            tgrad = stage_mean("post_K_raw", "T_grad_rms", mode)
            trb = stage_mean("post_K_raw", "T_rb_rms", mode)
            out["windows"][w_name][mode] = {
                "n_steps": len(
                    [
                        s
                        for s in steps
                        if mode == "all"
                        or (mode == "enabled" and s in enabled_steps)
                        or (mode == "non_enabled" and s not in enabled_steps)
                    ]
                ),
                "p2r_C": p2r,
                "R_M": rm,
                "gradC_rms": grad,
                "J_rms": jrms,
                "dCdt_flux_rms": div,
                "phi_rms": phi,
                "T_grad_rms": tgrad,
                "T_rb_rms": trb,
                "J_over_grad": _safe_ratio(jrms, grad),
                "div_over_J": _safe_ratio(div, jrms),
                "phi_over_grad": _safe_ratio(phi, grad),
                "Trb_over_Tgrad": _safe_ratio(trb, tgrad),
            }
    return out


def _run_case(
    *,
    out_dir: Path,
    case_id: str,
    sim_script: str,
    python_bin: str,
    common_args: list[str],
    extra_args: list[str],
    env_overrides: dict[str, str],
    cuda_device: str,
    total_steps: int,
    window_count: int,
) -> dict[str, Any]:
    case_dir = out_dir / "runs" / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    log_path = case_dir / "run.log"
    cmd = [python_bin, sim_script, *common_args]
    if Path(sim_script).name in {"simulation-v18-cuda.py", "simulation-v17-cuda.py"}:
        cmd.extend(["--video-out", str((case_dir / "simulation_output.mp4").resolve())])
    cmd.extend(extra_args)

    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "0"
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
    wall = time.perf_counter() - t0
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"{case_id} failed with code={proc.returncode}; see {log_path}")

    telemetry = _find_hook_stream(proc.stdout)
    run_summary = _read_run_summary(telemetry)
    summary_pack = build_summary_pack(telemetry_path=telemetry)
    window_fingerprint = _window_means(
        telemetry,
        total_steps=total_steps,
        window_count=window_count,
    )

    result = {
        "case_id": case_id,
        "command": cmd,
        "env_overrides": dict(sorted(env_overrides.items())),
        "cuda_device": str(cuda_device),
        "telemetry_path": str(telemetry),
        "run_summary": run_summary,
        "summary_pack": summary_pack,
        "window_fingerprint": window_fingerprint,
        "wall_seconds": wall,
    }
    (case_dir / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    return result


def _delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return a - b


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase-Core-1 mini sweep for cell-4 f100 late-drift tuning")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / "v18-phase-core1-seed42")
    ap.add_argument("--python-bin", default=str(ROOT / "venv" / "bin" / "python"))
    ap.add_argument("--sim-script", default="simulations/active/simulation-v18-cuda.py")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--cuda-device", default="0")
    ap.add_argument("--window-count", type=int, default=10)
    ap.add_argument(
        "--family",
        choices=["all", "kiso", "fluxbeta", "nonlocal", "flux_nonlocal_combo"],
        default="all",
        help="Select which knob family to run. Default runs all Phase-Core-1 families.",
    )
    ap.add_argument(
        "--kiso-scales",
        default="1.0,1.1",
        help="Comma-separated multipliers for k_iso_eps base (used when family=all or kiso).",
    )
    ap.add_argument(
        "--kiso-base",
        type=float,
        default=0.001,
        help="Base k_iso_eps before applying --kiso-scales.",
    )
    ap.add_argument(
        "--fluxbeta-values",
        default="0.7,1.0,1.3",
        help="Comma-separated RC_READBACK_BETA_RB values (used when family=all or fluxbeta).",
    )
    ap.add_argument(
        "--nonlocal-values",
        default="0.035,0.050,0.065",
        help="Comma-separated nonlocal-strength values (used when family=all or nonlocal).",
    )
    args = ap.parse_args()

    ts = time.strftime("%Y%m%d-%H%M%S")
    out_dir = args.out_dir.resolve() / ts
    out_dir.mkdir(parents=True, exist_ok=True)

    init_field = ROOT / "outputs/landscapes/cell-4-nx512/init_field.npz"
    if not init_field.exists():
        raise FileNotFoundError(f"Missing init field: {init_field}")

    common_args = [
        "--headless",
        "--no-vispy",
        "--headless-steps",
        str(args.steps),
        "--nx",
        "512",
        "--ny",
        "512",
        "--dx",
        "0.1",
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

    print(f"[PHASE-CORE-1] out_dir={out_dir}")

    baseline = _run_case(
        out_dir=out_dir,
        case_id="baseline-off",
        sim_script=args.sim_script,
        python_bin=args.python_bin,
        common_args=common_args,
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
            "0.02",
            "--homeostat-source-shape",
            "mask_high",
            "--homeostat-source-cap",
            "0.0",
            "--homeostat-source-balance",
            "global",
        ],
        env_overrides={},
        cuda_device=args.cuda_device,
        total_steps=args.steps,
        window_count=args.window_count,
    )

    init_probe = _run_case(
        out_dir=out_dir,
        case_id="init-probe-domain-init",
        sim_script=args.sim_script,
        python_bin=args.python_bin,
        common_args=common_args,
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
            "0.02",
            "--homeostat-source-shape",
            "mask_high",
            "--homeostat-source-cap",
            "0.0",
            "--homeostat-source-balance",
            "global",
        ],
        env_overrides={},
        cuda_device=args.cuda_device,
        total_steps=args.steps,
        window_count=args.window_count,
    )

    a_init = float(init_probe["run_summary"].get("homeostat_setpoint_value", 0.0))
    if not (a_init > 1e-12):
        raise RuntimeError(f"Degenerate A_active init probe for seed={args.seed}: {a_init}")
    value_setpoint = 100.0 * a_init
    print(f"[PHASE-CORE-1] A_active_init={a_init:.12g} VALUE_setpoint={value_setpoint:.12g}")

    fluxbeta_values = _parse_csv_floats(args.fluxbeta_values, arg_name="--fluxbeta-values")
    nonlocal_values = _parse_csv_floats(args.nonlocal_values, arg_name="--nonlocal-values")
    kiso_scales = _parse_csv_floats(args.kiso_scales, arg_name="--kiso-scales")

    cases: list[CaseSpec] = []
    if args.family == "flux_nonlocal_combo":
        for fb in fluxbeta_values:
            fb_suffix = _fmt_case_suffix(fb)
            for nl in nonlocal_values:
                nl_suffix = _fmt_case_suffix(nl)
                cases.append(
                    CaseSpec(
                        f"combo-fb{fb_suffix}-nl{nl_suffix}",
                        "flux_nonlocal_combo",
                        {"RC_READBACK_BETA_RB": fb, "nonlocal_strength": nl},
                        {"RC_READBACK_BETA_RB": f"{fb:.16g}"},
                        ["--nonlocal-strength", f"{nl:.16g}"],
                    )
                )
    else:
        if args.family in {"all", "fluxbeta"}:
            for v in fluxbeta_values:
                suffix = _fmt_case_suffix(v)
                cases.append(
                    CaseSpec(
                        f"fluxbeta-{suffix}",
                        "flux_beta",
                        {"RC_READBACK_BETA_RB": v},
                        {"RC_READBACK_BETA_RB": f"{v:.16g}"},
                        [],
                    )
                )
        if args.family in {"all", "nonlocal"}:
            for v in nonlocal_values:
                suffix = _fmt_case_suffix(v)
                cases.append(
                    CaseSpec(
                        f"nonlocal-{suffix}",
                        "nonlocal_strength",
                        {"nonlocal_strength": v},
                        {},
                        ["--nonlocal-strength", f"{v:.16g}"],
                    )
                )
        if args.family in {"all", "kiso"}:
            for scale in kiso_scales:
                eps = args.kiso_base * scale
                suffix = _fmt_case_suffix(scale)
                cases.append(
                    CaseSpec(
                        f"kiso-{suffix}",
                        "k_iso_eps_proxy",
                        {"k_iso_scale": scale, "k_iso_eps": eps},
                        {},
                        ["--k-iso-eps", f"{eps:.16g}"],
                    )
                )
    if not cases:
        raise RuntimeError(f"No cases generated for family={args.family}")

    base_ratios = baseline["summary_pack"]["morphology_summary"].get("ratios", {})
    base_r_tail = float(base_ratios.get("R_tail_over_init", 0.0))
    base_p2r_tail = float(base_ratios.get("p2r_tail_over_init", 0.0))
    base_fp = baseline["window_fingerprint"]

    rows: list[dict[str, Any]] = []
    for idx, case in enumerate(cases, start=1):
        print(f"[PHASE-CORE-1] ({idx}/{len(cases)}) case={case.case_id}", flush=True)
        res = _run_case(
            out_dir=out_dir,
            case_id=case.case_id,
            sim_script=args.sim_script,
            python_bin=args.python_bin,
            common_args=common_args,
            extra_args=[
                "--homeostat-mode",
                "domain",
                "--homeostat-target",
                "A_active",
                "--homeostat-setpoint",
                "VALUE",
                "--homeostat-gain",
                "0.01",
                "--homeostat-cap",
                "0.05",
                "--homeostat-ema-gamma",
                "0.02",
                "--homeostat-source-shape",
                "mask_high",
                "--homeostat-source-cap",
                "0.0",
                "--homeostat-source-balance",
                "global",
                *case.extra_args,
            ],
            env_overrides={"RC_HOMEOSTAT_VALUE_A_ACTIVE": f"{value_setpoint:.16g}", **case.env},
            cuda_device=args.cuda_device,
            total_steps=args.steps,
            window_count=args.window_count,
        )
        ratios = res["summary_pack"]["morphology_summary"].get("ratios", {})
        run = res["run_summary"]
        fp = res["window_fingerprint"]

        windows_meta = base_fp.get("windows_meta", [])
        window_ids = [w["id"] for w in windows_meta]
        first_w = window_ids[0] if window_ids else None
        last_w = window_ids[-1] if window_ids else None

        def w_delta(window: str | None, mode: str, key: str) -> float | None:
            if window is None:
                return None
            return _delta(
                fp.get("windows", {}).get(window, {}).get(mode, {}).get(key),
                base_fp.get("windows", {}).get(window, {}).get(mode, {}).get(key),
            )

        series_div: list[float | None] = [w_delta(wid, "all", "div_over_J") for wid in window_ids]
        series_p2r: list[float | None] = [w_delta(wid, "all", "p2r_C") for wid in window_ids]
        series_j_over_grad: list[float | None] = [w_delta(wid, "all", "J_over_grad") for wid in window_ids]

        row = {
            "case_id": case.case_id,
            "family": case.family,
            "knobs": case.knobs,
            "r_tail_over_init": float(ratios.get("R_tail_over_init", 0.0)),
            "p2r_tail_over_init": float(ratios.get("p2r_tail_over_init", 0.0)),
            "delta_r_tail": float(ratios.get("R_tail_over_init", 0.0)) - base_r_tail,
            "delta_p2r_tail": float(ratios.get("p2r_tail_over_init", 0.0)) - base_p2r_tail,
            "homeostat_validity": run.get("homeostat_validity"),
            "homeostat_saturation_fraction": float(run.get("homeostat_saturation_fraction", 0.0)),
            "domain_cap_hit_fraction": float(run.get("domain_cap_hit_fraction", 0.0)),
            "window_ids": window_ids,
            "delta_div_over_J_by_window": series_div,
            "delta_p2r_by_window": series_p2r,
            "delta_J_over_grad_by_window": series_j_over_grad,
            "delta_div_over_J_first_window": w_delta(first_w, "all", "div_over_J"),
            "delta_div_over_J_last_window": w_delta(last_w, "all", "div_over_J"),
            "delta_div_over_J_drift_last_minus_first": _delta(
                w_delta(last_w, "all", "div_over_J"), w_delta(first_w, "all", "div_over_J")
            ),
            "delta_p2r_first_window": w_delta(first_w, "all", "p2r_C"),
            "delta_p2r_last_window": w_delta(last_w, "all", "p2r_C"),
            "delta_div_over_J_last_window_enabled": w_delta(last_w, "enabled", "div_over_J"),
            "delta_div_over_J_last_window_non_enabled": w_delta(last_w, "non_enabled", "div_over_J"),
            "delta_J_over_grad_last_window": w_delta(last_w, "all", "J_over_grad"),
            "delta_phi_over_grad_last_window": w_delta(last_w, "all", "phi_over_grad"),
            "result_path": str((out_dir / "runs" / case.case_id / "result.json").resolve()),
        }
        rows.append(row)

    rows_sorted = sorted(
        rows,
        key=lambda r: (
            float("inf")
            if r["delta_div_over_J_last_window"] is None
            else r["delta_div_over_J_last_window"]
        ),
    )
    report = {
        "study": "phase_core_1_minisweep_seed42",
        "windowing_policy_id": "rhs_windowing_v1_equal10_over_total_steps",
        "window_count": args.window_count,
        "note": (
            "No direct diffusion coefficient knob is exposed in v18 CLI/runtime. "
            "k_iso_eps is included as a conservative operator-regularization proxy lane."
        ),
        "seed": args.seed,
        "steps": args.steps,
        "cuda_device": str(args.cuda_device),
        "envelope": {
            "init_field": str(init_field.resolve()),
            "closure_mode": "soft",
            "nonlocal_mode": "on",
            "domain_mode": "adaptive",
            "domain_adapt_strength": 0.30,
            "domain_adapt_interval": 50,
        },
        "baseline": {
            "r_tail_over_init": base_r_tail,
            "p2r_tail_over_init": base_p2r_tail,
            "telemetry_path": baseline["telemetry_path"],
            "result_path": str((out_dir / "runs" / "baseline-off" / "result.json").resolve()),
        },
        "setpoint": {
            "a_active_init_probe": a_init,
            "value_setpoint": value_setpoint,
            "policy": "VALUE = 100 * local_init_probe",
            "init_probe_result_path": str((out_dir / "runs" / "init-probe-domain-init" / "result.json").resolve()),
        },
        "rows": rows,
        "rows_sorted_by_last_window_delta_div_over_J": rows_sorted,
    }
    (out_dir / "phase_core1_report.json").write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")

    header = (
        "case_id,family,delta_r_tail,delta_p2r_tail,last_window_delta_div_over_J,"
        "div_over_J_drift_last_minus_first,last_window_delta_p2r,homeostat_validity,saturation,cap_hit"
    )
    lines = [header]
    for r in rows_sorted:
        lines.append(
            f"{r['case_id']},{r['family']},{r['delta_r_tail']:.8f},{r['delta_p2r_tail']:.8f},"
            f"{r['delta_div_over_J_last_window'] if r['delta_div_over_J_last_window'] is not None else ''},"
            f"{r['delta_div_over_J_drift_last_minus_first'] if r['delta_div_over_J_drift_last_minus_first'] is not None else ''},"
            f"{r['delta_p2r_last_window'] if r['delta_p2r_last_window'] is not None else ''},"
            f"{r['homeostat_validity']},{r['homeostat_saturation_fraction']:.8f},{r['domain_cap_hit_fraction']:.8f}"
        )
    (out_dir / "phase_core1_rows.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[DONE] out_dir={out_dir}")
    print(f"[DONE] report={out_dir / 'phase_core1_report.json'}")
    print(f"[DONE] rows_csv={out_dir / 'phase_core1_rows.csv'}")
    if rows_sorted:
        top = rows_sorted[0]
        print(
            f"[TOP] case={top['case_id']} last_window_delta_div_over_J={top['delta_div_over_J_last_window']} "
            f"last_window_delta_p2r={top['delta_p2r_last_window']} delta_p2r_tail={top['delta_p2r_tail']:.6f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
