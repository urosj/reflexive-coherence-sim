#!/usr/bin/env python3
"""Appendix J readback-effect probe on post-split behavior (Paper-14 inspired beta triplet)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
PYTHON = ROOT / "venv" / "bin" / "python"

ACTION_POLICY_ID = "p22_appendix_c_action_policy_bifurcation_seedable_v1"
ACTION_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_action" / f"{ACTION_POLICY_ID}.json"
)
INSTRUMENTATION_POLICY_ID = "p22_appendix_c_instrumentation_policy_split_era_validation_v1"
INSTRUMENTATION_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_instrumentation"
    / f"{INSTRUMENTATION_POLICY_ID}.json"
)
SPLIT_POLICY_ID = "p22_appendix_c_split_execution_policy_v1"
SPLIT_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_split" / f"{SPLIT_POLICY_ID}.json"
)
FEEDBACK_POLICY_ID = "p22_appendix_c_split_feedback_execution_policy_v1"
FEEDBACK_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_split" / f"{FEEDBACK_POLICY_ID}.json"
)

SUMMARY_SCHEMA_ID = "p22_j_readback_postsplit_effect_summary_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
POLICY_ID = "p22_j_readback_postsplit_effect_policy_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S146-e082-i17-appendixje-readback-postsplit-effect-2026-03-24-r1"

CELL1_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
CELL4_PACKET = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"
CELL1_INIT = ROOT / "outputs" / "landscapes" / "cell-1-nx512" / "init_field.npz"
CELL4_INIT = ROOT / "outputs" / "landscapes" / "cell-4-nx512" / "init_field.npz"

STAGE_CORE = "post_core_pre_closure"
STAGE_FLUX = "post_divergence"
STAGE_CLOSURE = "post_closure"
TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")


@dataclass(frozen=True)
class Profile:
    name: str
    beta_rb: float
    null_mode: str = "off"
    delay_steps: int = 20
    shuffle_seed: int = 1


PROFILES: list[Profile] = [
    Profile(name="beta0_baseline", beta_rb=0.0),
    Profile(name="beta1_test", beta_rb=1.0),
    Profile(name="beta2_frg2", beta_rb=2.0),
]


@dataclass(frozen=True)
class CellCfg:
    cell: str
    packet_id: str
    init_field: Path
    spark_threshold_closure_slope: float


CELL_CFGS: dict[str, CellCfg] = {
    "cell1": CellCfg(cell="cell1", packet_id=CELL1_PACKET, init_field=CELL1_INIT, spark_threshold_closure_slope=0.35),
    "cell4": CellCfg(cell="cell4", packet_id=CELL4_PACKET, init_field=CELL4_INIT, spark_threshold_closure_slope=0.50),
}


@dataclass(frozen=True)
class EnvelopeCfg:
    name: str
    domain_adapt_interval: int
    homeostat_mode: str
    homeostat_target: str
    homeostat_setpoint: str
    homeostat_gain: float
    homeostat_cap: float
    homeostat_ema_gamma: float
    homeostat_source_shape: str
    homeostat_source_balance: str
    notes: str


ENVELOPES: dict[str, EnvelopeCfg] = {
    "s141": EnvelopeCfg(
        name="s141",
        domain_adapt_interval=3,
        homeostat_mode="domain",
        homeostat_target="A_active",
        homeostat_setpoint="VALUE",
        homeostat_gain=0.0005,
        homeostat_cap=0.02,
        homeostat_ema_gamma=0.02,
        homeostat_source_shape="mask_high",
        homeostat_source_balance="global",
        notes="appendix_j_authoritative_long_horizon_envelope",
    ),
    "s136": EnvelopeCfg(
        name="s136",
        domain_adapt_interval=50,
        homeostat_mode="off",
        homeostat_target="A_active",
        homeostat_setpoint="init",
        homeostat_gain=0.0,
        homeostat_cap=0.0,
        homeostat_ema_gamma=0.05,
        homeostat_source_shape="mask_high",
        homeostat_source_balance="global",
        notes="homeostat_off_adapt50_fixed_dt_envelope",
    ),
}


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


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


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


def _telemetry_from_stdout(stdout: str) -> Path:
    m = TELEMETRY_RE.search(stdout)
    if not m:
        raise ValueError("Missing telemetry marker in run stdout")
    p = Path(m.group("path"))
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return p


def _base_args(
    cell_cfg: CellCfg,
    env_cfg: EnvelopeCfg,
    split_mode: str,
    cadence: int,
    steps: int,
    expected_hash: str = "",
) -> list[str]:
    args: list[str] = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--storage-mode",
        "memory",
        "--snapshot-interval",
        "50",
        "--no-vispy",
        "--seed",
        "1",
        "--headless-steps",
        str(int(steps)),
        "--closure-mode",
        "soft",
        "--nonlocal-mode",
        "on",
        "--domain-mode",
        "adaptive",
        "--domain-adapt-strength",
        "0.30",
        "--domain-adapt-interval",
        str(int(env_cfg.domain_adapt_interval)),
        "--homeostat-mode",
        str(env_cfg.homeostat_mode),
        "--homeostat-target",
        str(env_cfg.homeostat_target),
        "--homeostat-setpoint",
        str(env_cfg.homeostat_setpoint),
        "--homeostat-gain",
        f"{float(env_cfg.homeostat_gain):.6g}",
        "--homeostat-cap",
        f"{float(env_cfg.homeostat_cap):.6g}",
        "--homeostat-ema-gamma",
        f"{float(env_cfg.homeostat_ema_gamma):.6g}",
        "--homeostat-source-shape",
        str(env_cfg.homeostat_source_shape),
        "--homeostat-source-balance",
        str(env_cfg.homeostat_source_balance),
        "--metric-blend",
        "0.05",
        "--k-iso-eps",
        "0.001",
        "--spark-softness",
        "0.08",
        "--spark-threshold-base",
        "0.50",
        "--spark-threshold-closure-slope",
        f"{float(cell_cfg.spark_threshold_closure_slope):.2f}",
        "--init-mode",
        "field",
        "--init-field",
        str(cell_cfg.init_field),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--normal-form-witness-every-n-steps",
        str(int(cadence)),
        "--appendix-c-event-enabled",
        "--appendix-c-event-policy-id",
        "p22_appendix_c_event_policy_report_only_v1",
        "--appendix-c-event-regime-label",
        "routeb_legible_split_support",
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        ACTION_POLICY_ID,
        "--appendix-c-action-policy-path",
        str(ACTION_POLICY_PATH),
        "--appendix-c-action-packet-id",
        str(cell_cfg.packet_id),
        "--appendix-c-instrumentation-enabled",
        "--appendix-c-instrumentation-policy-id",
        INSTRUMENTATION_POLICY_ID,
        "--appendix-c-instrumentation-policy-path",
        str(INSTRUMENTATION_POLICY_PATH),
        "--appendix-c-instrumentation-validation-path",
        "authoritative_acceptance",
        "--appendix-c-split-enabled",
        "--appendix-c-split-policy-id",
        SPLIT_POLICY_ID,
        "--appendix-c-split-policy-path",
        str(SPLIT_POLICY_PATH),
        "--appendix-c-split-packet-id",
        str(cell_cfg.packet_id),
        "--appendix-c-split-mode",
        str(split_mode),
        "--appendix-c-split-feedback-enabled",
        "--appendix-c-split-feedback-policy-id",
        FEEDBACK_POLICY_ID,
        "--appendix-c-split-feedback-policy-path",
        str(FEEDBACK_POLICY_PATH),
    ]
    if expected_hash:
        args.extend(["--appendix-c-split-expected-prepare-hash", str(expected_hash)])
    return args


def _run(cmd: list[str], env: dict[str, str], log_path: Path) -> tuple[int, str, str]:
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    stdout = proc.stdout or ""
    stderr = proc.stderr or ""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(stdout + stderr, encoding="utf-8")
    return int(proc.returncode), stdout, stderr


def _index_core(rows: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for row in rows:
        step = int(row.get("normal_form_step", row.get("step", 0)))
        out[step] = row
    return out


def _index_flux(rows: list[dict[str, Any]]) -> dict[int, float]:
    out: dict[int, float] = {}
    for row in rows:
        step = int(row.get("normal_form_step", row.get("step", 0)))
        try:
            out[step] = float(row.get("dCdt_flux_rms") or 0.0)
        except (TypeError, ValueError):
            out[step] = 0.0
    return out


def _index_n_active(rows: list[dict[str, Any]]) -> dict[int, float]:
    out: dict[int, float] = {}
    for row in rows:
        step = int(row.get("normal_form_step", row.get("step", 0)))
        try:
            out[step] = float(row.get("n_active") or 0.0)
        except (TypeError, ValueError):
            out[step] = 0.0
    return out


def _first_prepare_hash(core_rows: dict[int, dict[str, Any]]) -> str | None:
    for step in sorted(core_rows.keys()):
        row = core_rows[step]
        if str(row.get("appendix_c_split_status") or "") == "execution_eligible":
            h = str(row.get("appendix_c_split_prepare_hash") or "").strip()
            if h:
                return h
    return None


def _first_split_step(core_rows: dict[int, dict[str, Any]]) -> int | None:
    for step in sorted(core_rows.keys()):
        if str(core_rows[step].get("appendix_c_split_status") or "") == "split_executed":
            return int(step)
    return None


def _first_activation_step(core_rows: dict[int, dict[str, Any]]) -> int | None:
    for step in sorted(core_rows.keys()):
        row = core_rows[step]
        if bool(row.get("appendix_c_split_feedback_active")) or bool(
            row.get("appendix_c_split_feedback_core_coupling_applied")
        ):
            return int(step)
    return None


def _c_vec(row: dict[str, Any]) -> list[float]:
    return [
        float(row.get("p2r_C") or 0.0),
        float(row.get("Rg_C") or 0.0),
        float(row.get("C_rms") or 0.0),
        float(row.get("C_max") or 0.0),
    ]


def _l2_rel(a: list[float], b: list[float], eps: float = 1e-12) -> float:
    num = math.sqrt(sum((x - y) * (x - y) for x, y in zip(a, b)))
    den = max(math.sqrt(sum(y * y for y in b)), eps)
    return float(num / den)


def _compare_post(
    ref_core: dict[int, dict[str, Any]],
    ref_flux: dict[int, float],
    ref_n: dict[int, float],
    other_core: dict[int, dict[str, Any]],
    other_flux: dict[int, float],
    other_n: dict[int, float],
    start_step: int,
) -> dict[str, Any]:
    core_steps = sorted([s for s in set(ref_core) & set(other_core) if s >= start_step])
    flux_steps = sorted([s for s in set(ref_flux) & set(other_flux) if s >= start_step])
    n_steps = sorted([s for s in set(ref_n) & set(other_n) if s >= start_step])

    c_d = [_l2_rel(_c_vec(other_core[s]), _c_vec(ref_core[s])) for s in core_steps]
    dt_d = [abs(float(other_core[s].get("dt") or 0.0) - float(ref_core[s].get("dt") or 0.0)) for s in core_steps]
    f_d = [_l2_rel([other_flux[s]], [ref_flux[s]]) for s in flux_steps]
    n_d = [abs(other_n[s] - ref_n[s]) for s in n_steps]

    def stat(vals: list[float]) -> dict[str, float]:
        if not vals:
            return {"count": 0.0, "mean": 0.0, "max": 0.0}
        return {
            "count": float(len(vals)),
            "mean": float(sum(vals) / len(vals)),
            "max": float(max(vals)),
        }

    return {
        "start_step": int(start_step),
        "c_field_rel_l2": stat(c_d),
        "dt_abs": stat(dt_d),
        "flux_rel_l2": stat(f_d),
        "n_active_abs": stat(n_d),
    }


def _run_profile(
    profile: Profile,
    cell_cfg: CellCfg,
    env_cfg: EnvelopeCfg,
    *,
    cuda_device: str,
    steps: int,
    cadence: int,
    logs_dir: Path,
) -> dict[str, Any]:
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_BETA_RB"] = f"{float(profile.beta_rb):.6g}"
    env["RC_READBACK_NULL_MODE"] = str(profile.null_mode)
    env["RC_READBACK_DELAY_STEPS"] = str(int(profile.delay_steps))
    env["RC_READBACK_SHUFFLE_SEED"] = str(int(profile.shuffle_seed))

    # Prepare
    prepare_cmd = _base_args(cell_cfg, env_cfg, "split_execution_prepare_only", cadence, steps)
    prepare_log = logs_dir / f"{profile.name}-prepare.log"
    rc_p, stdout_p, _ = _run(prepare_cmd, env, prepare_log)
    if rc_p != 0:
        return {"profile": profile.name, "pass_basic": False, "error": "prepare_failed", "prepare_log": _rel(prepare_log)}
    tele_p = _telemetry_from_stdout(stdout_p)
    run_p = _read_run_summary(tele_p) or {}
    core_p = _index_core(_read_stage_rows(tele_p, STAGE_CORE))
    prepare_hash = _first_prepare_hash(core_p)
    if not prepare_hash:
        return {
            "profile": profile.name,
            "pass_basic": False,
            "error": "prepare_hash_missing",
            "prepare_log": _rel(prepare_log),
            "telemetry_prepare": _rel(tele_p),
        }

    # Execute
    execute_cmd = _base_args(cell_cfg, env_cfg, "execute_split", cadence, steps, expected_hash=prepare_hash)
    execute_log = logs_dir / f"{profile.name}-execute.log"
    rc_e, stdout_e, _ = _run(execute_cmd, env, execute_log)
    if rc_e != 0:
        return {"profile": profile.name, "pass_basic": False, "error": "execute_failed", "execute_log": _rel(execute_log)}
    tele_e = _telemetry_from_stdout(stdout_e)
    run_e = _read_run_summary(tele_e) or {}
    core_e = _index_core(_read_stage_rows(tele_e, STAGE_CORE))
    flux_e = _index_flux(_read_stage_rows(tele_e, STAGE_FLUX))
    clo_e = _index_n_active(_read_stage_rows(tele_e, STAGE_CLOSURE))

    split_step = _first_split_step(core_e)
    activation_step = _first_activation_step(core_e)
    return {
        "profile": profile.name,
        "pass_basic": True,
        "beta_rb": float(profile.beta_rb),
        "null_mode": profile.null_mode,
        "prepare_hash": prepare_hash,
        "prepare_log": _rel(prepare_log),
        "execute_log": _rel(execute_log),
        "telemetry_prepare": _rel(tele_p),
        "telemetry_execute": _rel(tele_e),
        "run_summary_prepare_focus": {
            "split_status_counts": run_p.get("appendix_c_split_status_counts"),
            "split_prepare_hash_digest": run_p.get("appendix_c_split_prepare_hash_digest"),
            "readback_beta_rb": run_p.get("readback_beta_rb"),
            "readback_null_mode": run_p.get("readback_null_mode"),
        },
        "run_summary_execute_focus": {
            "split_status_counts": run_e.get("appendix_c_split_status_counts"),
            "split_execute_action_fraction": run_e.get("appendix_c_split_execute_action_fraction"),
            "split_feedback_active_fraction": run_e.get("appendix_c_split_feedback_active_fraction"),
            "split_feedback_core_coupling_applied_fraction": run_e.get("appendix_c_split_feedback_core_coupling_applied_fraction"),
            "readback_beta_rb": run_e.get("readback_beta_rb"),
            "readback_null_mode": run_e.get("readback_null_mode"),
        },
        "split_step_execute": split_step,
        "activation_step_execute": activation_step,
        "core_execute": core_e,
        "flux_execute": flux_e,
        "n_active_execute": clo_e,
    }


def _strip_heavy(result: dict[str, Any]) -> dict[str, Any]:
    out = dict(result)
    out.pop("core_execute", None)
    out.pop("flux_execute", None)
    out.pop("n_active_execute", None)
    return out


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Probe readback effects on post-split Appendix-J lanes.")
    ap.add_argument("--cell", choices=["cell1", "cell4"], default="cell1")
    ap.add_argument("--envelope", choices=sorted(ENVELOPES.keys()), default="s141")
    ap.add_argument("--headless-steps", type=int, default=700)
    ap.add_argument("--cadence", type=int, default=10)
    ap.add_argument("--cuda-devices", type=str, default="0,1,2")
    ap.add_argument("--out-root", type=str, default=DEFAULT_OUT_ROOT)
    return ap.parse_args()


def main() -> int:
    args = _parse_args()
    if not SIM.exists():
        raise FileNotFoundError(f"Missing simulator: {SIM}")
    cell_cfg = CELL_CFGS[str(args.cell)]
    env_cfg = ENVELOPES[str(args.envelope)]

    out_root = Path(args.out_root)
    if not out_root.is_absolute():
        out_root = (ROOT / out_root).resolve()
    logs_dir = out_root / "logs"
    reports_dir = out_root / "reports"
    logs_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    devices = [d.strip() for d in str(args.cuda_devices).split(",") if d.strip()]
    if len(devices) < len(PROFILES):
        raise ValueError(f"Need at least {len(PROFILES)} CUDA devices for parallel profiles.")

    with ThreadPoolExecutor(max_workers=len(PROFILES)) as pool:
        futs = []
        for i, profile in enumerate(PROFILES):
            futs.append(
                pool.submit(
                    _run_profile,
                    profile,
                    cell_cfg,
                    env_cfg,
                    cuda_device=devices[i],
                    steps=int(args.headless_steps),
                    cadence=int(args.cadence),
                    logs_dir=logs_dir,
                )
            )
        results = [f.result() for f in futs]

    by_name = {str(r["profile"]): r for r in results}
    checks: dict[str, Any] = {}
    for p in PROFILES:
        key = p.name
        checks[f"{key}_pass_basic"] = bool(by_name.get(key, {}).get("pass_basic"))
    checks["all_profiles_pass_basic"] = bool(all(checks.values()))

    comparisons: dict[str, Any] = {}
    if checks["all_profiles_pass_basic"]:
        ref = by_name["beta1_test"]
        ref_core = ref["core_execute"]
        ref_flux = ref["flux_execute"]
        ref_n = ref["n_active_execute"]
        ref_activation = int(ref.get("activation_step_execute") or 0)
        for other_name in ("beta0_baseline", "beta2_frg2"):
            other = by_name[other_name]
            other_activation = int(other.get("activation_step_execute") or 0)
            start = max(ref_activation, other_activation)
            comparisons[f"{other_name}_vs_beta1_test"] = _compare_post(
                ref_core=ref_core,
                ref_flux=ref_flux,
                ref_n=ref_n,
                other_core=other["core_execute"],
                other_flux=other["flux_execute"],
                other_n=other["n_active_execute"],
                start_step=start,
            )

    summary_payload: dict[str, Any] = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "inputs": {
            "cell": cell_cfg.cell,
            "packet_id": cell_cfg.packet_id,
            "envelope": env_cfg.name,
            "envelope_notes": env_cfg.notes,
            "domain_adapt_interval": int(env_cfg.domain_adapt_interval),
            "homeostat_mode": env_cfg.homeostat_mode,
            "homeostat_setpoint": env_cfg.homeostat_setpoint,
            "headless_steps": int(args.headless_steps),
            "cadence": int(args.cadence),
            "cuda_devices": devices,
            "profiles": [
                {
                    "name": p.name,
                    "beta_rb": float(p.beta_rb),
                    "null_mode": p.null_mode,
                    "delay_steps": int(p.delay_steps),
                    "shuffle_seed": int(p.shuffle_seed),
                }
                for p in PROFILES
            ],
            "split_policy_id": SPLIT_POLICY_ID,
            "feedback_policy_id": FEEDBACK_POLICY_ID,
            "split_policy_sha256": _sha256(SPLIT_POLICY_PATH),
            "feedback_policy_sha256": _sha256(FEEDBACK_POLICY_PATH),
        },
        "profiles": [_strip_heavy(r) for r in results],
        "comparisons_post_activation": comparisons,
        "checks": checks,
        "scope": {
            "phase": "appendix_je_readback_postsplit_effect_probe",
            "lane": "explore_only",
            "non_promotion": True,
        },
    }

    summary_path = reports_dir / "p22_j_readback_postsplit_effect_summary_v1.json"
    _write_json(summary_path, summary_payload)

    manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "phase": "appendix_je_readback_postsplit_effect_probe",
        "root": _rel(out_root),
        "artifacts": [{"kind": "summary_json", "path": _rel(summary_path), "sha256": _sha256(summary_path)}],
    }
    manifest_path = reports_dir / "p22_j_readback_postsplit_effect_output_manifest_v1.json"
    _write_json(manifest_path, manifest_payload)

    print(_rel(summary_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
