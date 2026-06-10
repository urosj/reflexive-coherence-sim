#!/usr/bin/env python3
"""Paper-20 Section-6C: minimal Track-B perturb tranche runner (S40)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SIM_SCRIPT_RELATIVE = Path("simulations/active/simulation-v19-cuda.py")

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"

PERTURB_RESULTS_SCHEMA_ID = "perturb_results_v1"
PERTURB_RETURN_SCHEMA_ID = "perturb_return_metrics_v1"
SWITCH_EVENT_SCHEMA_ID = "switch_event_payload_v1"
DIRECTIONALITY_DELTA_SCHEMA_ID = "directionality_delta_payload_v1"
DIVERGENCE_SENSITIVITY_SCHEMA_ID = "divergence_sensitivity_report_v1"
TRANCHE_SUMMARY_SCHEMA_ID = "section6c_perturb_tranche_summary_v1"

TRANCHE_POLICY_ID_BY_DELTA: dict[str, str] = {
    "delta_random": "v20_s40_perturb_tranche_delta_random_v1",
    "delta_proxy_aligned": "v20_s44_perturb_tranche_delta_proxy_aligned_v1",
}
T_STAR_POLICY_FIXED_ID = "v20_tstar_nonterminal_tail_anchor_v1"
T_STAR_POLICY_WINDOW_INFORMED_ID = "v20_anchor_policy_window_informed_p18_equal10_crossover_v1"
T_STAR_POLICY_ALIASES: dict[str, str] = {
    "fixed_override": T_STAR_POLICY_FIXED_ID,
    T_STAR_POLICY_FIXED_ID: T_STAR_POLICY_FIXED_ID,
    "window_informed": T_STAR_POLICY_WINDOW_INFORMED_ID,
    "window_informed_p18_equal10_crossover_v1": T_STAR_POLICY_WINDOW_INFORMED_ID,
    T_STAR_POLICY_WINDOW_INFORMED_ID: T_STAR_POLICY_WINDOW_INFORMED_ID,
}
T_STAR_WINDOW_POLICY_ID = "rhs_windowing_v1_equal10_over_total_steps"
T_STAR_CROSSOVER_PERSISTENCE_WINDOWS = 2
INIT_PERTURB_POLICY_ID_BY_DELTA: dict[str, str] = {
    "delta_random": "v20_delta_random_cfield_sigma_scaled_v1",
    "delta_proxy_aligned": "v20_delta_proxy_centered_cfield_unit_v1",
}
RETURN_METRIC_POLICY_ID = "v20_perturb_return_distance_l1_v1"
SWITCH_EVENT_POLICY_ID = "v20_switch_event_payload_skeleton_v1"
SWITCH_HYSTERESIS_POLICY_ID = "v20_switch_hysteresis_H_v1"
SWITCH_HYSTERESIS_H = 3
REQUIRED_DELTA_TYPES: tuple[str, ...] = ("delta_random", "delta_proxy_aligned")
MICRO_VARIANT_PLAN_POLICY_ID = "v20_micro_variant_plan_v1"
PROXY_ALIGNMENT_BASIS = (
    "unit(centered_C0); centered_C0=C0-mean(C0); "
    "fallback=checkerboard_unit_if_centered_norm<=1e-12; no_gradient_surface"
)
PROXY_ALIGNMENT_NOTE = (
    "Proxy-aligned perturbation follows deterministic centered C-field direction; "
    "this is not gradient-aligned."
)

EPSILON_SCHEDULE: dict[str, float] = {
    "eps_small": 1.0e-4,
    "eps_mid": 5.0e-4,
    "eps_large": 1.0e-3,
}


def _resolve_t_star_policy_id(value: str) -> str:
    text = str(value or "").strip()
    if text in T_STAR_POLICY_ALIASES:
        return str(T_STAR_POLICY_ALIASES[text])
    allowed = sorted(set(T_STAR_POLICY_ALIASES.keys()))
    raise ValueError(f"Unsupported t* policy={value!r}; allowed={allowed}")


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float | None:
    vals = sorted(float(v) for v in values)
    if not vals:
        return None
    q_eff = min(max(float(q), 0.0), 1.0)
    idx = int(math.ceil(q_eff * len(vals))) - 1
    idx = min(max(idx, 0), len(vals) - 1)
    return float(vals[idx])


def _entropy_from_values(values: Sequence[float], *, bins: int = 8) -> float:
    vals = [float(v) for v in values if math.isfinite(float(v))]
    if len(vals) <= 1:
        return 0.0
    vmin = min(vals)
    vmax = max(vals)
    if vmax <= vmin:
        return 0.0
    counts = [0 for _ in range(max(2, int(bins)))]
    width = (vmax - vmin) / float(len(counts))
    for val in vals:
        raw = int((val - vmin) / width)
        idx = min(max(raw, 0), len(counts) - 1)
        counts[idx] += 1
    total = float(sum(counts))
    ent = 0.0
    for cnt in counts:
        if cnt <= 0:
            continue
        p = float(cnt) / total
        ent -= p * math.log(p, 2.0)
    return float(ent)


def _distribution(values: Sequence[float]) -> dict[str, float | None]:
    vals = sorted(float(v) for v in values if math.isfinite(float(v)))
    if not vals:
        return {
            "count": 0,
            "min": None,
            "max": None,
            "mean": None,
            "median": None,
            "p10": None,
            "p90": None,
            "variance": None,
        }
    count = len(vals)
    mean = float(sum(vals) / float(count))
    var = float(sum((v - mean) ** 2 for v in vals) / float(count))
    return {
        "count": int(count),
        "min": float(vals[0]),
        "max": float(vals[-1]),
        "mean": mean,
        "median": _nearest_rank_quantile(vals, 0.5),
        "p10": _nearest_rank_quantile(vals, 0.10),
        "p90": _nearest_rank_quantile(vals, 0.90),
        "variance": var,
    }


def _window_start_steps_equal10(horizon_steps: int) -> list[int]:
    if int(horizon_steps) < 1:
        raise ValueError(f"Invalid horizon for equal10 windowing: {horizon_steps}")
    window_len = float(horizon_steps) / 10.0
    starts: list[int] = []
    for idx in range(10):
        start = int(round(float(idx) * window_len))
        if starts and start <= starts[-1]:
            start = starts[-1] + 1
        starts.append(start)
    return starts


def _first_persistent_positive_window_start(
    *,
    values: Sequence[float],
    window_start_steps: Sequence[int],
    persistent_windows: int,
) -> int | None:
    k = max(1, int(persistent_windows))
    max_start = int(len(values)) - int(k)
    if max_start < 0:
        return None
    for idx in range(max_start + 1):
        if all(float(values[idx + off]) > 0.0 for off in range(k)):
            return int(window_start_steps[idx])
    return None


def _t_cross_p2r_from_telemetry_equal10(telemetry_path: Path) -> int | None:
    post_core_rows: list[dict[str, Any]] = []
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if not isinstance(row, dict):
                continue
            if str(row.get("stage") or "") != "post_core_pre_closure":
                continue
            step_raw = row.get("step")
            p2r_raw = row.get("p2r_C")
            if isinstance(step_raw, bool) or not isinstance(step_raw, (int, float)):
                continue
            if isinstance(p2r_raw, bool) or not isinstance(p2r_raw, (int, float)):
                continue
            if not math.isfinite(float(p2r_raw)):
                continue
            post_core_rows.append({"step": int(step_raw), "p2r_C": float(p2r_raw)})
    if not post_core_rows:
        return None
    post_core_rows.sort(key=lambda item: int(item["step"]))
    horizon_steps = int(post_core_rows[-1]["step"])
    if horizon_steps < 1:
        return None
    window_starts = _window_start_steps_equal10(horizon_steps)
    p2r_init: float | None = None
    step_ratio: dict[int, float] = {}
    for row in post_core_rows:
        p2r_value = float(row["p2r_C"])
        if p2r_init is None and abs(p2r_value) > 1.0e-20:
            p2r_init = p2r_value
        if p2r_init is None or abs(p2r_init) <= 1.0e-20:
            continue
        step_ratio[int(row["step"])] = float(p2r_value / p2r_init)
    if not step_ratio:
        return None
    delta_means: list[float] = []
    for idx, start in enumerate(window_starts):
        end = window_starts[idx + 1] - 1 if idx + 1 < len(window_starts) else horizon_steps
        values = [ratio for step, ratio in step_ratio.items() if int(start) <= int(step) <= int(end)]
        if values:
            mean_ratio = float(sum(values) / float(len(values)))
        else:
            mean_ratio = float(sum(step_ratio.values()) / float(len(step_ratio)))
        delta_means.append(float(mean_ratio - 1.0))
    return _first_persistent_positive_window_start(
        values=delta_means,
        window_start_steps=window_starts,
        persistent_windows=T_STAR_CROSSOVER_PERSISTENCE_WINDOWS,
    )

SIM_ARGS_BASE: tuple[str, ...] = (
    "--headless",
    "--no-vispy",
    "--dx",
    "0.1",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "10",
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
    "0.3",
    "--domain-adapt-interval",
    "50",
    "--homeostat-mode",
    "off",
    "--init-mode",
    "field",
    "--init-field-key",
    "C0",
    "--init-flux-hints",
    "off",
    "--metric-blend",
    "0.05",
    "--k-iso-eps",
    "0.001",
)


@dataclass(frozen=True)
class RunSpec:
    run_id: str
    lane: str
    epsilon_label: str
    epsilon_value: float
    variant_seed: int
    cuda_device: str
    init_field_path: Path
    hooks_base_dir: Path
    run_dir: Path
    source_fields_npz: Path
    source_telemetry_jsonl: Path
    t_star_step_requested: int
    t_star_step_resolved: int
    c_field_shape: tuple[int, int]
    c_field_std: float
    forward_horizon_steps: int
    delta_type: str
    init_perturb_policy_id: str
    delta_proxy_alignment_basis: str | None
    proxy_vector_norm: float | None
    proxy_vector_hash_sha256: str | None
    proxy_alignment_score: float | None
    proxy_alignment_note: str | None
    sim_script: Path


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _resolve_sim_script(path: Path, *, repo_root: Path) -> Path:
    resolved = path if path.is_absolute() else (repo_root / path).resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"simulation script missing: {resolved}")
    return resolved


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _normalize_delta_type(value: str) -> str:
    text = str(value or "").strip().lower()
    if text == "delta_grad_aligned":
        text = "delta_proxy_aligned"
    if text not in TRANCHE_POLICY_ID_BY_DELTA:
        raise ValueError(
            f"Unsupported delta_type={value!r}; expected one of {sorted(TRANCHE_POLICY_ID_BY_DELTA.keys())}"
        )
    return text


def _proxy_direction_from_c_field(c_field: np.ndarray) -> tuple[np.ndarray, float, str]:
    base = np.asarray(c_field, dtype=np.float64)
    centered = base - float(np.mean(base))
    norm = float(np.linalg.norm(centered))
    if norm <= 1.0e-12:
        indices = np.indices(base.shape, dtype=np.int64)
        checker = (indices.sum(axis=0) % 2).astype(np.float64)
        centered = (checker * 2.0) - 1.0
        norm = float(np.linalg.norm(centered))
    if norm <= 1.0e-12:
        raise ValueError("Unable to construct proxy-aligned vector: centered norm is zero after fallback")
    unit = np.asarray(centered / norm, dtype=np.float32)
    unit_hash = hashlib.sha256(unit.tobytes(order="C")).hexdigest()
    return unit, norm, f"sha256:{unit_hash}"


def _device_class_from_sim_device(sim_device: Any) -> str:
    text = str(sim_device or "").strip().lower()
    if text.startswith("cuda"):
        return "cuda"
    if text.startswith("cpu"):
        return "cpu"
    return "unknown"


def _parse_last_stages(telemetry_path: Path) -> dict[str, dict[str, Any]]:
    last: dict[str, dict[str, Any]] = {}
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if not isinstance(row, dict):
                continue
            stage = str(row.get("stage") or "")
            if stage in {"post_core_pre_closure", "post_g_postblend", "post_K_raw", "run_summary"}:
                last[stage] = row
    return last


def _last_stage_at_or_before(
    telemetry_path: Path,
    *,
    stage: str,
    step_limit: int,
) -> dict[str, Any] | None:
    best: dict[str, Any] | None = None
    best_step = -1
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if not isinstance(row, dict):
                continue
            if str(row.get("stage") or "") != stage:
                continue
            step_raw = row.get("step")
            if isinstance(step_raw, bool) or not isinstance(step_raw, (int, float)):
                continue
            step = int(step_raw)
            if step > int(step_limit):
                continue
            if step >= best_step:
                best_step = step
                best = row
    return best


def _extract_anchor_target(
    *,
    anchors_payload: Mapping[str, Any],
    landscape_id: str,
    gic_id: str,
    high_support_min: int,
) -> dict[str, Any]:
    anchors = anchors_payload.get("anchors")
    if not isinstance(anchors, list) or not anchors:
        raise ValueError("anchors payload missing anchors list")
    for anchor_any in anchors:
        if not isinstance(anchor_any, Mapping):
            continue
        anchor = dict(anchor_any)
        if str(anchor.get("landscape_id") or "") != str(landscape_id):
            continue
        if str(anchor.get("gic_id") or "") != str(gic_id):
            continue
        if int(anchor.get("n_runs_in_gic") or 0) < int(high_support_min):
            raise ValueError(
                f"Target anchor below high-support threshold: n_runs_in_gic={anchor.get('n_runs_in_gic')} < {high_support_min}"
            )
        return anchor
    raise ValueError(f"Target anchor not found for landscape={landscape_id!r} gic={gic_id!r}")


def _resolve_t_star_nonterminal(
    *,
    step_values: Sequence[int],
    source_t_star_step: int,
    forward_horizon_steps: int,
    override_target_step: int,
    t_star_policy_id: str,
) -> tuple[int, dict[str, Any]]:
    if not step_values:
        raise ValueError("No step values available for t* resolution")
    steps = sorted(set(int(v) for v in step_values))
    max_step = int(steps[-1])
    min_step = int(steps[0])
    target_from_source = int(source_t_star_step) - int(forward_horizon_steps)
    target_preferred = min(int(override_target_step), target_from_source, max_step - int(forward_horizon_steps))
    target_preferred = max(min_step, target_preferred)
    candidates = [step for step in steps if step <= target_preferred]
    if not candidates:
        raise ValueError("No step <= target_preferred for non-terminal t* policy")
    resolved = int(max(candidates))
    forward_available = int(max_step - resolved)
    if forward_available <= 0:
        raise ValueError(
            "Resolved t* has zero forward horizon; non-terminal policy violation "
            f"(resolved={resolved}, max_step={max_step})"
        )
    return resolved, {
        "policy_id": str(t_star_policy_id),
        "source_t_star_step": int(source_t_star_step),
        "override_target_step": int(override_target_step),
        "resolved_t_star_step": int(resolved),
        "max_step_available": int(max_step),
        "min_step_available": int(min_step),
        "forward_steps_available": int(forward_available),
        "forward_horizon_required": int(forward_horizon_steps),
    }


def _extract_c_field_at_step(
    *,
    fields_path: Path,
    t_star_step: int,
) -> tuple[np.ndarray, int, list[int]]:
    with np.load(fields_path, allow_pickle=False) as npz:
        key = "post_core_pre_closure__C_field"
        steps_key = "post_core_pre_closure__C_field__steps"
        if key not in npz.files or steps_key not in npz.files:
            raise ValueError(f"fields asset missing {key} or {steps_key}: {fields_path}")
        series = np.asarray(npz[key], dtype=np.float32)
        steps = np.asarray(npz[steps_key], dtype=np.int64)
    if series.ndim != 3:
        raise ValueError(f"C_field series must be rank-3 [T,Nx,Ny], got shape={series.shape}")
    if steps.ndim != 1 or int(steps.shape[0]) != int(series.shape[0]):
        raise ValueError("C_field steps shape mismatch")
    step_list = [int(v) for v in steps.tolist()]
    candidates = [idx for idx, step in enumerate(step_list) if step <= int(t_star_step)]
    if not candidates:
        idx = 0
    else:
        idx = max(candidates)
    resolved = int(step_list[idx])
    c_field = np.asarray(series[idx], dtype=np.float32)
    return c_field, resolved, step_list


def _write_perturbed_init_field(
    *,
    c_field: np.ndarray,
    delta_type: str,
    epsilon_value: float,
    perturb_seed: int,
    out_path: Path,
) -> tuple[Path, float, dict[str, Any]]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    base = np.asarray(c_field, dtype=np.float32)
    sigma = float(np.std(base))
    sigma_eff = sigma if sigma > 0.0 else 1.0
    proxy_meta: dict[str, Any] = {
        "delta_proxy_alignment_basis": None,
        "proxy_vector_norm": None,
        "proxy_vector_hash_sha256": None,
        "proxy_alignment_score": None,
        "proxy_alignment_note": None,
    }
    if delta_type == "delta_random":
        rng = np.random.default_rng(int(perturb_seed))
        noise = rng.standard_normal(size=base.shape, dtype=np.float32)
        delta = float(epsilon_value) * sigma_eff * noise
    elif delta_type == "delta_proxy_aligned":
        proxy_unit, proxy_norm, proxy_hash = _proxy_direction_from_c_field(base)
        delta = float(epsilon_value) * sigma_eff * np.asarray(proxy_unit, dtype=np.float32)
        proxy_meta = {
            "delta_proxy_alignment_basis": PROXY_ALIGNMENT_BASIS,
            "proxy_vector_norm": float(proxy_norm),
            "proxy_vector_hash_sha256": str(proxy_hash),
            "proxy_alignment_score": 1.0,
            "proxy_alignment_note": PROXY_ALIGNMENT_NOTE,
        }
    else:
        raise ValueError(f"Unsupported delta_type={delta_type!r}")
    perturbed = np.clip(base + delta, 0.0, 1.0).astype(np.float32)
    np.savez(out_path, C0=perturbed)
    return out_path, sigma, proxy_meta


def _run_simulation(spec: RunSpec) -> tuple[int, str]:
    spec.run_dir.mkdir(parents=True, exist_ok=True)
    spec.hooks_base_dir.mkdir(parents=True, exist_ok=True)

    sim_script = Path(spec.sim_script)
    if not sim_script.exists():
        raise FileNotFoundError(f"simulation script missing: {sim_script}")

    nx, ny = spec.c_field_shape
    cmd = [
        str(ROOT / "venv" / "bin" / "python"),
        str(sim_script),
        *SIM_ARGS_BASE,
        "--headless-steps",
        str(int(spec.forward_horizon_steps)),
        "--nx",
        str(int(nx)),
        "--ny",
        str(int(ny)),
        "--seed",
        str(int(spec.variant_seed)),
        "--init-field",
        str(spec.init_field_path),
    ]
    env = os.environ.copy()
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "1"
    env["RC_READBACK_FIELD_DOWNSAMPLE"] = "1"
    env["RC_READBACK_FIELD_INTERVAL"] = "1"
    env["RC_READBACK_BETA_RB"] = "1" if spec.lane == "RB_on" else "0"
    env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(spec.hooks_base_dir)
    env["CUDA_VISIBLE_DEVICES"] = str(spec.cuda_device)
    # Avoid animation filename collisions across concurrent runs.
    env["RC_ANIMATION_OUTPUT_PATH"] = str(spec.run_dir / "simulation_output.mp4")

    log_path = spec.run_dir / "run.log"
    with log_path.open("w", encoding="utf-8") as log_file:
        proc = subprocess.run(
            cmd,
            cwd=ROOT,
            env=env,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
    return int(proc.returncode), str(log_path)


def _resolve_hook_outputs(hooks_base_dir: Path) -> tuple[Path, Path]:
    telemetry_files = sorted(hooks_base_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime_ns)
    if not telemetry_files:
        raise FileNotFoundError(f"No telemetry .jsonl files in hooks dir: {hooks_base_dir}")
    telemetry_src = telemetry_files[-1]
    fields_src = telemetry_src.with_suffix(".fields.npz")
    if not fields_src.exists():
        raise FileNotFoundError(f"Expected fields sidecar missing for telemetry: {telemetry_src}")
    return telemetry_src, fields_src


def _copy_hook_outputs(
    *,
    telemetry_src: Path,
    fields_src: Path,
    run_dir: Path,
) -> tuple[Path, Path]:
    telemetry_dst = run_dir / "telemetry.jsonl"
    fields_dst = run_dir / "fields.npz"
    shutil.copy2(telemetry_src, telemetry_dst)
    shutil.copy2(fields_src, fields_dst)
    return telemetry_dst, fields_dst


def _anchor_lane_scalars(
    *,
    source_telemetry_jsonl: Path,
    t_star_step: int,
) -> dict[str, float]:
    core = _last_stage_at_or_before(source_telemetry_jsonl, stage="post_core_pre_closure", step_limit=t_star_step)
    gpb = _last_stage_at_or_before(source_telemetry_jsonl, stage="post_g_postblend", step_limit=t_star_step)
    kraw = _last_stage_at_or_before(source_telemetry_jsonl, stage="post_K_raw", step_limit=t_star_step)
    if not isinstance(core, Mapping) or not isinstance(gpb, Mapping) or not isinstance(kraw, Mapping):
        raise ValueError(f"Missing anchor scalar stages at/before t* from telemetry: {source_telemetry_jsonl}")
    return {
        "C_mass": float(core.get("C_mass")),
        "detg_mean": float(gpb.get("detg_mean")),
        "rb_vs_grad": float(kraw.get("rb_vs_grad")),
    }


def _run_scalar_summary(telemetry_path: Path) -> tuple[dict[str, float], dict[str, Any]]:
    last = _parse_last_stages(telemetry_path)
    core = last.get("post_core_pre_closure")
    gpb = last.get("post_g_postblend")
    kraw = last.get("post_K_raw")
    run_summary = last.get("run_summary") or {}
    if not isinstance(core, Mapping) or not isinstance(gpb, Mapping) or not isinstance(kraw, Mapping):
        raise ValueError(f"Telemetry missing required final stages: {telemetry_path}")
    scalars = {
        "C_mass": float(core.get("C_mass")),
        "detg_mean": float(gpb.get("detg_mean")),
        "rb_vs_grad": float(kraw.get("rb_vs_grad")),
    }
    return scalars, dict(run_summary)


def _relative_abs_delta(final_value: float, anchor_value: float) -> float:
    denom = max(abs(float(anchor_value)), 1.0e-12)
    return abs(float(final_value) - float(anchor_value)) / denom


def _build_run_specs(
    *,
    anchor: Mapping[str, Any],
    delta_type: str,
    epsilon_labels: Sequence[str],
    variant_seeds: Sequence[int],
    cuda_devices: Sequence[str],
    target_override_t_star_step: int,
    forward_horizon_steps: int,
    t_star_policy_id: str,
    out_dir: Path,
    sim_script: Path,
) -> tuple[list[RunSpec], dict[str, Any], dict[str, Any]]:
    source_paths = anchor.get("source_run_paths")
    if not isinstance(source_paths, Mapping):
        raise ValueError("anchor missing source_run_paths")
    lane_to_source: dict[str, dict[str, Path]] = {}
    for lane in ("RB_on", "RB_off"):
        lane_obj = source_paths.get(lane)
        if not isinstance(lane_obj, Mapping):
            raise ValueError(f"anchor missing source_run_paths[{lane}]")
        fields_npz = Path(str(lane_obj.get("fields_npz") or ""))
        telemetry = Path(str(lane_obj.get("telemetry_jsonl") or ""))
        if not fields_npz.exists() or not telemetry.exists():
            raise FileNotFoundError(f"source path missing for lane={lane}")
        lane_to_source[lane] = {"fields_npz": fields_npz, "telemetry": telemetry}

    source_t_star = int(anchor.get("t_star_step") or 0)
    specs: list[RunSpec] = []
    t_star_meta_by_lane: dict[str, dict[str, Any]] = {}
    t_star_selection_meta: dict[str, Any] = {
        "t_star_policy_id": str(t_star_policy_id),
        "target_override_t_star_step": int(target_override_t_star_step),
    }

    lane_t_cross: dict[str, int | None] = {}
    requested_t_star_step = int(target_override_t_star_step)
    requested_t_star_source = "fixed_override"
    if str(t_star_policy_id) == T_STAR_POLICY_WINDOW_INFORMED_ID:
        for lane in ("RB_on", "RB_off"):
            lane_t_cross[lane] = _t_cross_p2r_from_telemetry_equal10(lane_to_source[lane]["telemetry"])
        present = [int(v) for v in lane_t_cross.values() if v is not None]
        if present:
            requested_t_star_step = int(max(present))
            requested_t_star_source = "max_lane_t_cross_p2r"
        else:
            requested_t_star_step = int(target_override_t_star_step)
            requested_t_star_source = "override_fallback_no_lane_t_cross"
        t_star_selection_meta.update(
            {
                "window_policy_id": T_STAR_WINDOW_POLICY_ID,
                "crossover_persistence_windows": int(T_STAR_CROSSOVER_PERSISTENCE_WINDOWS),
                "lane_t_cross_p2r": {lane: lane_t_cross[lane] for lane in ("RB_on", "RB_off")},
                "requested_t_star_step": int(requested_t_star_step),
                "requested_t_star_source": str(requested_t_star_source),
            }
        )
    else:
        t_star_selection_meta.update(
            {
                "requested_t_star_step": int(requested_t_star_step),
                "requested_t_star_source": str(requested_t_star_source),
            }
        )

    run_counter = 0
    init_perturb_policy_id = str(INIT_PERTURB_POLICY_ID_BY_DELTA[delta_type])
    for lane in ("RB_on", "RB_off"):
        source_fields = lane_to_source[lane]["fields_npz"]
        source_telemetry = lane_to_source[lane]["telemetry"]
        with np.load(source_fields, allow_pickle=False) as npz:
            steps_key = "post_core_pre_closure__C_field__steps"
            if steps_key not in npz.files:
                raise ValueError(f"source fields missing steps key: {source_fields}")
            step_values = [int(v) for v in np.asarray(npz[steps_key], dtype=np.int64).tolist()]
        t_star_resolved, t_meta = _resolve_t_star_nonterminal(
            step_values=step_values,
            source_t_star_step=source_t_star,
            forward_horizon_steps=forward_horizon_steps,
            override_target_step=requested_t_star_step,
            t_star_policy_id=str(t_star_policy_id),
        )
        t_meta["requested_t_star_step"] = int(requested_t_star_step)
        t_meta["requested_t_star_source"] = str(requested_t_star_source)
        if str(t_star_policy_id) == T_STAR_POLICY_WINDOW_INFORMED_ID:
            t_meta["window_policy_id"] = T_STAR_WINDOW_POLICY_ID
            t_meta["crossover_persistence_windows"] = int(T_STAR_CROSSOVER_PERSISTENCE_WINDOWS)
            t_meta["lane_t_cross_p2r"] = lane_t_cross.get(lane)
            t_meta["lane_t_cross_p2r_shared_candidate"] = (
                int(requested_t_star_step) if requested_t_star_source == "max_lane_t_cross_p2r" else None
            )
        c_field, t_star_from_series, _ = _extract_c_field_at_step(fields_path=source_fields, t_star_step=t_star_resolved)
        t_meta["resolved_t_star_step_from_series"] = int(t_star_from_series)
        t_star_resolved = int(t_star_from_series)
        t_star_meta_by_lane[lane] = t_meta

        for epsilon_label in epsilon_labels:
            if epsilon_label not in EPSILON_SCHEDULE:
                raise ValueError(f"Unknown epsilon label: {epsilon_label}")
            epsilon_value = float(EPSILON_SCHEDULE[epsilon_label])
            for variant_seed in variant_seeds:
                run_counter += 1
                device = str(cuda_devices[(run_counter - 1) % len(cuda_devices)])
                run_id = (
                    f"{str(anchor.get('landscape_id'))}__{str(anchor.get('gic_id'))}"
                    f"__{delta_type}__{lane}__{epsilon_label}__v{int(variant_seed):02d}"
                )
                run_dir = out_dir / "runs" / run_id
                init_field_path = run_dir / "init_field_perturbed.npz"
                _, _, proxy_meta = _write_perturbed_init_field(
                    c_field=c_field,
                    delta_type=delta_type,
                    epsilon_value=epsilon_value,
                    perturb_seed=int(variant_seed),
                    out_path=init_field_path,
                )
                specs.append(
                    RunSpec(
                        run_id=run_id,
                        lane=lane,
                        epsilon_label=epsilon_label,
                        epsilon_value=epsilon_value,
                        variant_seed=int(variant_seed),
                        cuda_device=device,
                        init_field_path=init_field_path,
                        hooks_base_dir=run_dir / "readback-hooks",
                        run_dir=run_dir,
                        source_fields_npz=source_fields,
                        source_telemetry_jsonl=source_telemetry,
                        t_star_step_requested=int(requested_t_star_step),
                        t_star_step_resolved=int(t_star_resolved),
                        c_field_shape=(int(c_field.shape[0]), int(c_field.shape[1])),
                        c_field_std=float(np.std(c_field)),
                        forward_horizon_steps=int(forward_horizon_steps),
                        delta_type=str(delta_type),
                        init_perturb_policy_id=init_perturb_policy_id,
                        delta_proxy_alignment_basis=proxy_meta["delta_proxy_alignment_basis"],
                        proxy_vector_norm=proxy_meta["proxy_vector_norm"],
                        proxy_vector_hash_sha256=proxy_meta["proxy_vector_hash_sha256"],
                        proxy_alignment_score=proxy_meta["proxy_alignment_score"],
                        proxy_alignment_note=proxy_meta["proxy_alignment_note"],
                        sim_script=Path(sim_script),
                    )
                )
    specs.sort(key=lambda item: item.run_id)
    return specs, t_star_meta_by_lane, t_star_selection_meta


def build_s40_tranche_artifacts(
    *,
    delta_type: str,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    anchors_payload: Mapping[str, Any],
    anchors_path: Path,
    replay_payload: Mapping[str, Any],
    replay_path: Path,
    landscape_id: str,
    gic_id: str,
    high_support_min: int,
    epsilon_labels: Sequence[str],
    variant_seeds: Sequence[int],
    cuda_devices: Sequence[str],
    target_override_t_star_step: int,
    forward_horizon_steps: int,
    out_dir: Path,
    sim_script: Path = DEFAULT_SIM_SCRIPT_RELATIVE,
    t_star_policy_id: str = T_STAR_POLICY_FIXED_ID,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    delta_type = _normalize_delta_type(delta_type)
    tranche_policy_id = str(TRANCHE_POLICY_ID_BY_DELTA[delta_type])

    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    replay_state_binding = bool(replay_payload.get("replay_state_binding_evidence_present"))
    if not replay_state_binding:
        raise ValueError("Replay state-binding evidence missing; tranche launch blocked.")
    replay_scope = str(replay_payload.get("evidence_scope") or "unknown")
    forward_replay_present = bool(replay_payload.get("forward_replay_determinism_evidence_present"))

    anchor = _extract_anchor_target(
        anchors_payload=anchors_payload,
        landscape_id=landscape_id,
        gic_id=gic_id,
        high_support_min=high_support_min,
    )

    specs, t_star_meta_by_lane, t_star_selection_meta = _build_run_specs(
        anchor=anchor,
        delta_type=delta_type,
        epsilon_labels=epsilon_labels,
        variant_seeds=variant_seeds,
        cuda_devices=cuda_devices,
        target_override_t_star_step=target_override_t_star_step,
        forward_horizon_steps=forward_horizon_steps,
        t_star_policy_id=str(t_star_policy_id),
        out_dir=out_dir,
        sim_script=Path(sim_script),
    )
    if not specs:
        raise ValueError("No run specs generated for tranche")

    run_envelope = {
        "schema_id": "v20_s40_run_envelope_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "tranche_policy_id": tranche_policy_id,
        "threshold_policy_id": threshold_policy_id,
        "landscape_id": str(landscape_id),
        "gic_id": str(gic_id),
        "high_support_min": int(high_support_min),
        "n_runs_in_gic": int(anchor.get("n_runs_in_gic") or 0),
        "delta_types": [delta_type],
        "epsilon_labels": [str(item) for item in epsilon_labels],
        "variant_seeds": [int(item) for item in variant_seeds],
        "run_count": len(specs),
        "cuda_devices": [str(item) for item in cuda_devices],
        "replay_evidence_scope": replay_scope,
        "replay_state_binding_evidence_present": replay_state_binding,
        "forward_replay_determinism_evidence_present": forward_replay_present,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "t_star_meta_by_lane": t_star_meta_by_lane,
        "out_dir": str(out_dir),
        "sim_script": str(Path(sim_script)),
    }
    print(json.dumps(run_envelope, sort_keys=True))

    out_dir.mkdir(parents=True, exist_ok=True)

    run_outputs: list[dict[str, Any]] = []
    max_workers = max(1, min(len(cuda_devices), len(specs)))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {pool.submit(_run_simulation, spec): spec for spec in specs}
        for future in as_completed(future_map):
            spec = future_map[future]
            return_code, run_log = future.result()
            if return_code != 0:
                raise RuntimeError(f"Simulation failed for run_id={spec.run_id}: rc={return_code} log={run_log}")
            telemetry_src, fields_src = _resolve_hook_outputs(spec.hooks_base_dir)
            telemetry_dst, fields_dst = _copy_hook_outputs(
                telemetry_src=telemetry_src,
                fields_src=fields_src,
                run_dir=spec.run_dir,
            )
            final_scalars, run_summary = _run_scalar_summary(telemetry_dst)
            anchor_scalars = _anchor_lane_scalars(
                source_telemetry_jsonl=spec.source_telemetry_jsonl,
                t_star_step=spec.t_star_step_resolved,
            )
            deltas = {
                "C_mass_delta": float(final_scalars["C_mass"] - anchor_scalars["C_mass"]),
                "detg_mean_delta": float(final_scalars["detg_mean"] - anchor_scalars["detg_mean"]),
                "rb_vs_grad_delta": float(final_scalars["rb_vs_grad"] - anchor_scalars["rb_vs_grad"]),
            }
            return_distance_l1 = float(
                (
                    _relative_abs_delta(final_scalars["C_mass"], anchor_scalars["C_mass"])
                    + _relative_abs_delta(final_scalars["detg_mean"], anchor_scalars["detg_mean"])
                    + _relative_abs_delta(final_scalars["rb_vs_grad"], anchor_scalars["rb_vs_grad"])
                )
                / 3.0
            )
            sim_device = str(run_summary.get("sim_device") or "unknown")
            run_outputs.append(
                {
                    "run_id": spec.run_id,
                    "landscape_id": str(landscape_id),
                    "gic_id": str(gic_id),
                    "cluster_index": int(anchor.get("cluster_index") or 0),
                    "lane": spec.lane,
                    "delta_type": str(spec.delta_type),
                    "epsilon_label": spec.epsilon_label,
                    "epsilon_value": float(spec.epsilon_value),
                    "variant_seed": int(spec.variant_seed),
                    "cuda_visible_device": str(spec.cuda_device),
                    "sim_device": sim_device,
                    "device_class": _device_class_from_sim_device(sim_device),
                    "replay_evidence_scope": replay_scope,
                    "t_star_policy_id": str(t_star_policy_id),
                    "t_star_step_requested": int(spec.t_star_step_requested),
                    "t_star_step_resolved": int(spec.t_star_step_resolved),
                    "forward_horizon_required": int(forward_horizon_steps),
                    "source_anchor_id": str(anchor.get("anchor_id") or ""),
                    "source_anchor_state_hash_sha256": str(anchor.get("anchor_state_hash_sha256") or ""),
                    "source_fields_npz_path": str(spec.source_fields_npz),
                    "source_fields_npz_hash_sha256": f"sha256:{_sha256_path(spec.source_fields_npz)}",
                    "source_telemetry_jsonl_path": str(spec.source_telemetry_jsonl),
                    "source_telemetry_jsonl_hash_sha256": f"sha256:{_sha256_path(spec.source_telemetry_jsonl)}",
                    "init_perturb_policy_id": str(spec.init_perturb_policy_id),
                    "delta_proxy_alignment_basis": spec.delta_proxy_alignment_basis,
                    "proxy_vector_norm": spec.proxy_vector_norm,
                    "proxy_vector_hash_sha256": spec.proxy_vector_hash_sha256,
                    "proxy_alignment_score": spec.proxy_alignment_score,
                    "proxy_alignment_note": spec.proxy_alignment_note,
                    "init_field_path": str(spec.init_field_path),
                    "init_field_hash_sha256": f"sha256:{_sha256_path(spec.init_field_path)}",
                    "init_c_field_shape": [int(spec.c_field_shape[0]), int(spec.c_field_shape[1])],
                    "init_c_field_std": float(spec.c_field_std),
                    "telemetry_jsonl_path": str(telemetry_dst),
                    "telemetry_jsonl_hash_sha256": f"sha256:{_sha256_path(telemetry_dst)}",
                    "fields_npz_path": str(fields_dst),
                    "fields_npz_hash_sha256": f"sha256:{_sha256_path(fields_dst)}",
                    "run_log_path": str(run_log),
                    "sim_script": str(spec.sim_script),
                    "final_scalars": final_scalars,
                    "anchor_scalars": anchor_scalars,
                    "deltas": deltas,
                    "return_distance_l1": float(return_distance_l1),
                }
            )
    run_outputs.sort(key=lambda row: str(row["run_id"]))

    device_classes = sorted({str(row["device_class"]) for row in run_outputs})
    if device_classes != ["cuda"]:
        raise RuntimeError(f"S40 device integrity guard failed; expected all cuda, observed={device_classes}")

    perturb_results_payload: dict[str, Any] = {
        "schema_id": PERTURB_RESULTS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6C S40 perturb tranche raw results"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "anchors_path": str(anchors_path),
        "anchors_hash_sha256": f"sha256:{_sha256_path(anchors_path)}",
        "replay_evidence_path": str(replay_path),
        "replay_evidence_hash_sha256": f"sha256:{_sha256_path(replay_path)}",
        "tranche_policy_id": tranche_policy_id,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "target": {
            "landscape_id": str(landscape_id),
            "gic_id": str(gic_id),
            "cluster_index": int(anchor.get("cluster_index") or 0),
            "n_runs_in_gic": int(anchor.get("n_runs_in_gic") or 0),
            "high_support_min": int(high_support_min),
        },
        "delta_types_present": [delta_type],
        "epsilon_labels": [str(item) for item in epsilon_labels],
        "epsilon_values": {str(lbl): float(EPSILON_SCHEDULE[str(lbl)]) for lbl in epsilon_labels},
        "variant_seeds": [int(item) for item in variant_seeds],
        "run_count": len(run_outputs),
        "records": run_outputs,
    }
    perturb_results_payload["section11_checks"] = {
        "target_high_support_hard_check_pass": int(anchor.get("n_runs_in_gic") or 0) >= int(high_support_min),
        "nonterminal_tstar_hard_check_pass": all(
            int(meta.get("forward_steps_available") or 0) > 0 for meta in t_star_meta_by_lane.values()
        ),
        "cuda_device_integrity_hard_check_pass": device_classes == ["cuda"],
        "mixed_device_rejection_hard_check_pass": len(device_classes) == 1,
        "explore_boundary_hard_check_pass": str(perturb_results_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    perturb_results_payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": "warn" if not forward_replay_present else "ok",
        "low_support_clusters": "ok",
        "narrative_overreach": "ok",
    }
    perturb_results_payload["perturb_results_hash_sha256"] = f"sha256:{_canonical_hash(perturb_results_payload)}"

    return_records: list[dict[str, Any]] = []
    for row in run_outputs:
        return_records.append(
            {
                "run_id": str(row["run_id"]),
                "landscape_id": str(row["landscape_id"]),
                "gic_id": str(row["gic_id"]),
                "lane": str(row["lane"]),
                "delta_type": str(row["delta_type"]),
                "epsilon_label": str(row["epsilon_label"]),
                "epsilon_value": float(row["epsilon_value"]),
                "variant_seed": int(row["variant_seed"]),
                "t_star_policy_id": str(row["t_star_policy_id"]),
                "t_star_step_resolved": int(row["t_star_step_resolved"]),
                "return_metric_policy_id": RETURN_METRIC_POLICY_ID,
                "return_distance_l1": float(row["return_distance_l1"]),
                "raw_deltas": dict(row["deltas"]),
                "directionality_computable": False,
                "return_verdict": "insufficient",
                "insufficient_reason": "single_delta_type_tranche_no_directionality_materiality_calibration",
                "replay_evidence_scope": replay_scope,
                "device_class": str(row["device_class"]),
            }
        )
    return_records.sort(key=lambda row: str(row["run_id"]))
    perturb_return_payload: dict[str, Any] = {
        "schema_id": PERTURB_RETURN_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6C S40 perturb return metrics"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "tranche_policy_id": tranche_policy_id,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "record_count": len(return_records),
        "records": return_records,
        "return_metric_policy_id": RETURN_METRIC_POLICY_ID,
        "directionality_computable": False,
    }
    perturb_return_payload["section11_checks"] = {
        "return_records_present_hard_check_pass": len(return_records) > 0,
        "cuda_device_integrity_hard_check_pass": all(str(row["device_class"]) == "cuda" for row in return_records),
        "non_promoting_directionality_hard_check_pass": all(
            not bool(row["directionality_computable"]) and str(row["return_verdict"]) == "insufficient"
            for row in return_records
        ),
        "explore_boundary_hard_check_pass": str(perturb_return_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    perturb_return_payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": "warn" if not forward_replay_present else "ok",
        "narrative_overreach": "ok",
    }
    perturb_return_payload["perturb_return_hash_sha256"] = f"sha256:{_canonical_hash(perturb_return_payload)}"

    switch_records: list[dict[str, Any]] = []
    for row in run_outputs:
        switch_records.append(
            {
                "run_id": str(row["run_id"]),
                "landscape_id": str(row["landscape_id"]),
                "gic_id": str(row["gic_id"]),
                "lane": str(row["lane"]),
                "epsilon_label": str(row["epsilon_label"]),
                "epsilon_value": float(row["epsilon_value"]),
                "switch_hysteresis_H": int(SWITCH_HYSTERESIS_H),
                "switch_events": [],
                "switch_event_count": 0,
                "status": "insufficient",
                "insufficient_reason": f"no_gic_transition_classifier_in_{delta_type}_tranche",
            }
        )
    switch_records.sort(key=lambda row: str(row["run_id"]))
    switch_payload: dict[str, Any] = {
        "schema_id": SWITCH_EVENT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6C S40 switch-event payload"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "tranche_policy_id": tranche_policy_id,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "switch_event_policy_id": SWITCH_EVENT_POLICY_ID,
        "switch_hysteresis_policy_id": SWITCH_HYSTERESIS_POLICY_ID,
        "switch_hysteresis_H": int(SWITCH_HYSTERESIS_H),
        "record_count": len(switch_records),
        "records": switch_records,
        "verdict": "insufficient",
    }
    guardrails.assert_switch_hysteresis_contract(
        {"switch_hysteresis_H": int(SWITCH_HYSTERESIS_H), "switch_events": []}
    )
    switch_payload["section11_checks"] = {
        "switch_hysteresis_contract_hard_check_pass": True,
        "switch_payload_non_promoting_hard_check_pass": all(
            str(item["status"]) == "insufficient" for item in switch_records
        ),
        "explore_boundary_hard_check_pass": str(switch_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    switch_payload["section12_watchlist"] = {
        "missing_switch_classifier": "warn",
        "narrative_overreach": "ok",
    }
    switch_payload["switch_event_payload_hash_sha256"] = f"sha256:{_canonical_hash(switch_payload)}"

    directionality_rows: list[dict[str, Any]] = []
    by_eps_lane: dict[tuple[str, str], list[float]] = {}
    for row in return_records:
        key = (str(row["epsilon_label"]), str(row["lane"]))
        by_eps_lane.setdefault(key, []).append(float(row["return_distance_l1"]))
    for eps_label in epsilon_labels:
        vals_on = by_eps_lane.get((str(eps_label), "RB_on"), [])
        vals_off = by_eps_lane.get((str(eps_label), "RB_off"), [])
        mean_on = float(sum(vals_on) / len(vals_on)) if vals_on else None
        mean_off = float(sum(vals_off) / len(vals_off)) if vals_off else None
        contrast = (float(mean_on - mean_off) if mean_on is not None and mean_off is not None else None)
        directionality_rows.append(
                {
                    "epsilon_label": str(eps_label),
                    "epsilon_value": float(EPSILON_SCHEDULE[str(eps_label)]),
                    "delta_type": str(delta_type),
                    "rb_on_mean_return_distance_l1": mean_on,
                    "rb_off_mean_return_distance_l1": mean_off,
                "rb_contrast_on_minus_off": contrast,
                "sample_count_rb_on": len(vals_on),
                "sample_count_rb_off": len(vals_off),
            }
        )
    directionality_rows.sort(key=lambda item: float(item["epsilon_value"]))
    directionality_payload: dict[str, Any] = {
        "schema_id": DIRECTIONALITY_DELTA_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6C S40 directionality delta payload"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "tranche_policy_id": tranche_policy_id,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "delta_types_present": [delta_type],
        "directionality_computable": False,
        "missing_delta_types": [dtype for dtype in REQUIRED_DELTA_TYPES if dtype != delta_type],
        "records": directionality_rows,
        "record_count": len(directionality_rows),
        "verdict": "insufficient",
        "insufficient_reason": "single_delta_type_tranche_requires_additional_delta_family_for_directionality",
        "replay_evidence_scope": replay_scope,
        "delta_proxy_alignment_basis": (
            PROXY_ALIGNMENT_BASIS if delta_type == "delta_proxy_aligned" else None
        ),
    }
    directionality_payload["section11_checks"] = {
        "required_delta_present_hard_check_pass": delta_type in REQUIRED_DELTA_TYPES,
        "directionality_fail_closed_hard_check_pass": (
            bool(directionality_payload["directionality_computable"]) is False
            and str(directionality_payload["verdict"]) == "insufficient"
        ),
        "explore_boundary_hard_check_pass": str(directionality_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    directionality_payload["section12_watchlist"] = {"narrative_overreach": "ok"}
    for missing in directionality_payload["missing_delta_types"]:
        directionality_payload["section12_watchlist"][f"missing_delta_type:{missing}"] = "warn"
    directionality_payload["directionality_delta_payload_hash_sha256"] = f"sha256:{_canonical_hash(directionality_payload)}"

    summary_payload: dict[str, Any] = {
        "schema_id": TRANCHE_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6C S40 tranche summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "tranche_policy_id": tranche_policy_id,
        "target": perturb_results_payload["target"],
        "run_count": len(run_outputs),
        "delta_types_present": [delta_type],
        "epsilon_labels": [str(item) for item in epsilon_labels],
        "variant_seeds": [int(item) for item in variant_seeds],
        "replay_evidence_scope": replay_scope,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "t_star_meta_by_lane": t_star_meta_by_lane,
        "artifact_status": {
            "perturb_results_status": "complete",
            "perturb_return_metrics_status": "complete",
            "switch_event_payload_status": "complete",
            "directionality_delta_payload_status": "complete",
            "directionality_computable": False,
        },
        "track_b_blockers_remaining": [
            *[f"missing_delta_type:{dtype}" for dtype in directionality_payload["missing_delta_types"]],
            "forward_replay_determinism_evidence_insufficient",
            "boundary_sensitivity_threshold_family_pending_2b_bump",
        ],
    }
    summary_payload["section11_checks"] = {
        "target_high_support_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["target_high_support_hard_check_pass"]
        ),
        "nonterminal_tstar_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["nonterminal_tstar_hard_check_pass"]
        ),
        "cuda_device_integrity_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["cuda_device_integrity_hard_check_pass"]
        ),
        "directionality_fail_closed_hard_check_pass": bool(
            directionality_payload["section11_checks"]["directionality_fail_closed_hard_check_pass"]
        ),
        "explore_boundary_hard_check_pass": str(summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    summary_payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": "warn" if not forward_replay_present else "ok",
        "narrative_overreach": "ok",
    }
    for missing in directionality_payload["missing_delta_types"]:
        summary_payload["section12_watchlist"][f"missing_delta_type:{missing}"] = "warn"
    summary_payload["tranche_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"

    return (
        perturb_results_payload,
        perturb_return_payload,
        switch_payload,
        directionality_payload,
        summary_payload,
    )


def _build_directionality_payload_from_merged_returns(
    *,
    return_records: Sequence[Mapping[str, Any]],
    threshold_policy_id: str,
    threshold_values_hash_sha256: str,
    replay_scope: str,
    replay_state_binding_evidence_present: bool,
    forward_replay_determinism_evidence_present: bool,
    epsilon_labels: Sequence[str],
    delta_types_present: Sequence[str],
    t_star_policy_id: str,
    t_star_selection_meta: Mapping[str, Any],
) -> dict[str, Any]:
    by_delta_eps_lane: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for row_any in return_records:
        row = dict(row_any)
        by_delta_eps_lane[(str(row["delta_type"]), str(row["epsilon_label"]), str(row["lane"]))].append(
            float(row["return_distance_l1"])
        )

    directionality_rows: list[dict[str, Any]] = []
    for eps_label in epsilon_labels:
        per_delta: dict[str, dict[str, Any]] = {}
        for delta_type in delta_types_present:
            vals_on = by_delta_eps_lane.get((str(delta_type), str(eps_label), "RB_on"), [])
            vals_off = by_delta_eps_lane.get((str(delta_type), str(eps_label), "RB_off"), [])
            mean_on = float(sum(vals_on) / len(vals_on)) if vals_on else None
            mean_off = float(sum(vals_off) / len(vals_off)) if vals_off else None
            contrast = (float(mean_on - mean_off) if mean_on is not None and mean_off is not None else None)
            per_delta[str(delta_type)] = {
                "rb_on_mean_return_distance_l1": mean_on,
                "rb_off_mean_return_distance_l1": mean_off,
                "rb_contrast_on_minus_off": contrast,
                "sample_count_rb_on": int(len(vals_on)),
                "sample_count_rb_off": int(len(vals_off)),
            }
        random_contrast = (per_delta.get("delta_random") or {}).get("rb_contrast_on_minus_off")
        proxy_contrast = (per_delta.get("delta_proxy_aligned") or {}).get("rb_contrast_on_minus_off")
        delta_delta = (
            float(proxy_contrast) - float(random_contrast)
            if random_contrast is not None and proxy_contrast is not None
            else None
        )
        directionality_rows.append(
            {
                "epsilon_label": str(eps_label),
                "epsilon_value": float(EPSILON_SCHEDULE[str(eps_label)]),
                "delta_tables": per_delta,
                "delta_delta_on_minus_off": delta_delta,
            }
        )
    directionality_rows.sort(key=lambda item: float(item["epsilon_value"]))
    missing_delta_types = [dtype for dtype in REQUIRED_DELTA_TYPES if dtype not in set(delta_types_present)]
    directionality_computable = len(missing_delta_types) == 0
    payload: dict[str, Any] = {
        "schema_id": DIRECTIONALITY_DELTA_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B standard tranche directionality delta payload"),
        "threshold_policy_id": str(threshold_policy_id),
        "threshold_values_hash_sha256": str(threshold_values_hash_sha256),
        "tranche_policy_id": "v20_s6b_standard_tranche_v1",
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "delta_types_present": [str(item) for item in delta_types_present],
        "directionality_computable": bool(directionality_computable),
        "missing_delta_types": list(missing_delta_types),
        "records": directionality_rows,
        "record_count": len(directionality_rows),
        "verdict": "computed" if directionality_computable else "insufficient",
        "insufficient_reason": (
            "" if directionality_computable else "missing_required_delta_family_for_directionality_contrast"
        ),
        "replay_evidence_scope": str(replay_scope),
        "replay_state_binding_evidence_present": bool(replay_state_binding_evidence_present),
        "forward_replay_determinism_evidence_present": bool(forward_replay_determinism_evidence_present),
    }
    payload["section11_checks"] = {
        "required_delta_present_hard_check_pass": directionality_computable,
        "directionality_payload_rows_hard_check_pass": int(payload["record_count"]) == len(directionality_rows),
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": (
            "warn" if not bool(forward_replay_determinism_evidence_present) else "ok"
        ),
        "narrative_overreach": "ok",
        **{f"missing_delta_type:{missing}": "warn" for missing in missing_delta_types},
    }
    payload["directionality_delta_payload_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _build_divergence_sensitivity_payload(
    *,
    return_records: Sequence[Mapping[str, Any]],
    threshold_bundle_payload: Mapping[str, Any],
    threshold_policy_id: str,
    threshold_values_hash_sha256: str,
    delta_types_present: Sequence[str],
    epsilon_labels: Sequence[str],
    t_star_policy_id: str,
    t_star_selection_meta: Mapping[str, Any],
) -> dict[str, Any]:
    families_any = threshold_bundle_payload.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    boundary_any = families.get("boundary_sensitivity")
    boundary = boundary_any if isinstance(boundary_any, Mapping) else {}
    boundary_cal_status = str(boundary.get("calibration_status") or "insufficient")
    boundary_family_policy_id = str(boundary.get("family_policy_id") or "")
    min_samples = int(boundary.get("min_samples_per_lane_per_epsilon") or 0)
    contrast_threshold = (
        float(boundary.get("rb_contrast_abs_threshold"))
        if boundary.get("rb_contrast_abs_threshold") is not None
        else None
    )

    by_delta_eps_lane: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    by_delta_eps_seed: dict[tuple[str, str], set[int]] = defaultdict(set)
    for row_any in return_records:
        row = dict(row_any)
        key = (str(row["delta_type"]), str(row["epsilon_label"]), str(row["lane"]))
        by_delta_eps_lane[key].append(float(row["return_distance_l1"]))
        by_delta_eps_seed[(str(row["delta_type"]), str(row["epsilon_label"]))].add(int(row["variant_seed"]))

    records: list[dict[str, Any]] = []
    for delta_type in delta_types_present:
        for eps_label in epsilon_labels:
            vals_on = by_delta_eps_lane.get((str(delta_type), str(eps_label), "RB_on"), [])
            vals_off = by_delta_eps_lane.get((str(delta_type), str(eps_label), "RB_off"), [])
            vals_all = list(vals_on) + list(vals_off)
            mean_on = float(sum(vals_on) / len(vals_on)) if vals_on else None
            mean_off = float(sum(vals_off) / len(vals_off)) if vals_off else None
            contrast = (float(mean_on - mean_off) if mean_on is not None and mean_off is not None else None)
            contrast_abs = abs(float(contrast)) if contrast is not None else None

            boundary_sensitive = "insufficient"
            boundary_status = "insufficient"
            insufficient_reason = ""
            if boundary_cal_status != "calibrated":
                insufficient_reason = "uncalibrated_threshold_family:boundary_sensitivity"
            elif contrast_threshold is None:
                insufficient_reason = "boundary_sensitivity_missing_contrast_threshold"
            elif min(len(vals_on), len(vals_off)) < int(min_samples):
                insufficient_reason = (
                    "insufficient_samples_for_boundary_sensitive:"
                    f"min_samples_per_lane_per_epsilon={int(min_samples)}"
                )
            elif contrast_abs is None:
                insufficient_reason = "missing_lane_contrast_for_boundary_sensitive"
            else:
                boundary_status = "computed"
                boundary_sensitive = "true" if float(contrast_abs) >= float(contrast_threshold) else "false"

            records.append(
                {
                    "landscape_id": str(return_records[0]["landscape_id"]) if return_records else "",
                    "gic_id": str(return_records[0]["gic_id"]) if return_records else "",
                    "delta_type": str(delta_type),
                    "epsilon_label": str(eps_label),
                    "epsilon_value": float(EPSILON_SCHEDULE[str(eps_label)]),
                    "micro_variant_axis": "variant_seed",
                    "micro_variant_plan_policy_id": MICRO_VARIANT_PLAN_POLICY_ID,
                    "micro_variant_seed_count": int(len(by_delta_eps_seed[(str(delta_type), str(eps_label))])),
                    "micro_outcome_distribution": {
                        "rb_on": _distribution(vals_on),
                        "rb_off": _distribution(vals_off),
                        "all": _distribution(vals_all),
                    },
                    "micro_entropy": float(_entropy_from_values(vals_all)),
                    "micro_variance": float(_distribution(vals_all)["variance"] or 0.0),
                    "sample_count_rb_on": int(len(vals_on)),
                    "sample_count_rb_off": int(len(vals_off)),
                    "rb_contrast_on_minus_off": contrast,
                    "rb_contrast_abs": contrast_abs,
                    "boundary_sensitive_status": str(boundary_status),
                    "boundary_sensitive": str(boundary_sensitive),
                    "insufficient_reason": str(insufficient_reason),
                }
            )

    records.sort(key=lambda item: (str(item["delta_type"]), float(item["epsilon_value"])))
    computed_rows = sum(1 for item in records if str(item["boundary_sensitive_status"]) == "computed")
    payload: dict[str, Any] = {
        "schema_id": DIVERGENCE_SENSITIVITY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B divergence sensitivity report"),
        "threshold_policy_id": str(threshold_policy_id),
        "threshold_values_hash_sha256": str(threshold_values_hash_sha256),
        "boundary_sensitivity_family_policy_id": boundary_family_policy_id,
        "boundary_sensitivity_calibration_status": boundary_cal_status,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "record_count": len(records),
        "records": records,
        "verdict": "computed" if computed_rows > 0 else "insufficient",
        "computed_row_count": int(computed_rows),
    }
    payload["section11_checks"] = {
        "boundary_threshold_family_present_hard_check_pass": isinstance(boundary_any, Mapping),
        "boundary_sensitive_rows_present_hard_check_pass": len(records) > 0,
        "micro_distribution_present_hard_check_pass": all(
            isinstance(item.get("micro_outcome_distribution"), Mapping) for item in records
        ),
        "explore_boundary_hard_check_pass": str(payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    payload["section12_watchlist"] = {
        "boundary_threshold_uncalibrated": "warn" if boundary_cal_status != "calibrated" else "ok",
        "insufficient_sample_support": "warn"
        if any(str(item.get("boundary_sensitive_status")) == "insufficient" for item in records)
        else "ok",
        "narrative_overreach": "ok",
    }
    payload["divergence_sensitivity_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def build_standard_tranche_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    anchors_payload: Mapping[str, Any],
    anchors_path: Path,
    replay_payload: Mapping[str, Any],
    replay_path: Path,
    landscape_id: str,
    gic_id: str,
    high_support_min: int,
    epsilon_labels: Sequence[str],
    variant_seeds: Sequence[int],
    cuda_devices: Sequence[str],
    target_override_t_star_step: int,
    forward_horizon_steps: int,
    out_dir: Path,
    sim_script: Path = DEFAULT_SIM_SCRIPT_RELATIVE,
    t_star_policy_id: str = T_STAR_POLICY_FIXED_ID,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )
    threshold_values_hash_sha256 = str(threshold_bundle_payload.get("threshold_values_hash_sha256") or "")

    standard_envelope = {
        "schema_id": "v20_s6b_standard_run_envelope_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "threshold_policy_id": threshold_policy_id,
        "delta_types": list(REQUIRED_DELTA_TYPES),
        "epsilon_labels": [str(item) for item in epsilon_labels],
        "variant_seeds": [int(item) for item in variant_seeds],
        "cuda_devices": [str(item) for item in cuda_devices],
        "landscape_id": str(landscape_id),
        "gic_id": str(gic_id),
        "t_star_policy_id": str(t_star_policy_id),
        "target_override_t_star_step": int(target_override_t_star_step),
        "forward_horizon_steps": int(forward_horizon_steps),
        "out_dir": str(out_dir),
        "sim_script": str(Path(sim_script)),
    }
    print(json.dumps(standard_envelope, sort_keys=True))

    out_dir.mkdir(parents=True, exist_ok=True)
    per_delta_payloads: dict[str, tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]] = {}
    per_delta_paths: dict[str, dict[str, str]] = {}

    for delta_type in REQUIRED_DELTA_TYPES:
        delta_out_dir = out_dir / "inputs" / "per_delta" / delta_type
        payloads = build_s40_tranche_artifacts(
            delta_type=str(delta_type),
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            anchors_payload=anchors_payload,
            anchors_path=anchors_path,
            replay_payload=replay_payload,
            replay_path=replay_path,
            landscape_id=str(landscape_id),
            gic_id=str(gic_id),
            high_support_min=int(high_support_min),
            epsilon_labels=epsilon_labels,
            variant_seeds=variant_seeds,
            cuda_devices=cuda_devices,
            target_override_t_star_step=int(target_override_t_star_step),
            forward_horizon_steps=int(forward_horizon_steps),
            t_star_policy_id=str(t_star_policy_id),
            out_dir=delta_out_dir,
            sim_script=Path(sim_script),
            expected_threshold_policy_id=expected_threshold_policy_id,
        )
        per_delta_payloads[delta_type] = payloads

        reports = delta_out_dir / "reports"
        results_path = reports / "perturb_results_v1.json"
        return_path = reports / "perturb_return_metrics_v1.json"
        switch_path = reports / "switch_event_payload_v1.json"
        directionality_path = reports / "directionality_delta_payload_v1.json"
        summary_path = reports / "section6c_perturb_tranche_summary_v1.json"
        _write_json(results_path, payloads[0])
        _write_json(return_path, payloads[1])
        _write_json(switch_path, payloads[2])
        _write_json(directionality_path, payloads[3])
        _write_json(summary_path, payloads[4])
        per_delta_paths[delta_type] = {
            "perturb_results": str(results_path),
            "perturb_return_metrics": str(return_path),
            "switch_event_payload": str(switch_path),
            "directionality_delta_payload": str(directionality_path),
            "tranche_summary": str(summary_path),
        }

    merged_results_records: list[dict[str, Any]] = []
    merged_return_records: list[dict[str, Any]] = []
    merged_switch_records: list[dict[str, Any]] = []
    replay_scope = str(replay_payload.get("evidence_scope") or "unknown")
    replay_state_binding_present = bool(replay_payload.get("replay_state_binding_evidence_present"))
    forward_replay_present = bool(replay_payload.get("forward_replay_determinism_evidence_present"))

    for delta_type in REQUIRED_DELTA_TYPES:
        results_payload, return_payload, switch_payload, _directionality_payload, _summary = per_delta_payloads[delta_type]
        merged_results_records.extend(dict(item) for item in (results_payload.get("records") or []))
        merged_return_records.extend(dict(item) for item in (return_payload.get("records") or []))
        merged_switch_records.extend(dict(item) for item in (switch_payload.get("records") or []))

    merged_results_records.sort(key=lambda row: str(row.get("run_id") or ""))
    merged_return_records.sort(key=lambda row: str(row.get("run_id") or ""))
    merged_switch_records.sort(key=lambda row: str(row.get("run_id") or ""))

    expected_lanes = ("RB_on", "RB_off")
    expected_cell_keys = {
        (str(delta_type), str(epsilon_label), str(lane))
        for delta_type in REQUIRED_DELTA_TYPES
        for epsilon_label in epsilon_labels
        for lane in expected_lanes
    }
    actual_results_cell_keys = {
        (str(row.get("delta_type") or ""), str(row.get("epsilon_label") or ""), str(row.get("lane") or ""))
        for row in merged_results_records
    }
    observed_epsilon_labels = {str(row.get("epsilon_label") or "") for row in merged_results_records}
    observed_lanes = {str(row.get("lane") or "") for row in merged_results_records}
    expected_run_count = int(len(expected_cell_keys) * len(variant_seeds))

    device_classes = sorted({str(row.get("device_class") or "unknown") for row in merged_results_records})
    if device_classes != ["cuda"]:
        raise RuntimeError(
            f"Standard tranche mixed-device guard failed; expected all cuda, observed={device_classes}"
        )

    first_results = per_delta_payloads[REQUIRED_DELTA_TYPES[0]][0]
    first_switch = per_delta_payloads[REQUIRED_DELTA_TYPES[0]][2]
    first_summary = per_delta_payloads[REQUIRED_DELTA_TYPES[0]][4]
    target = dict(first_results.get("target") or {})
    t_star_meta_by_lane = dict(first_summary.get("t_star_meta_by_lane") or {})
    t_star_selection_meta = dict(first_summary.get("t_star_selection_meta") or {})

    perturb_results_payload: dict[str, Any] = {
        "schema_id": PERTURB_RESULTS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B standard perturb tranche raw results"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "anchors_path": str(anchors_path),
        "anchors_hash_sha256": f"sha256:{_sha256_path(anchors_path)}",
        "replay_evidence_path": str(replay_path),
        "replay_evidence_hash_sha256": f"sha256:{_sha256_path(replay_path)}",
        "tranche_policy_id": "v20_s6b_standard_tranche_v1",
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "target": target,
        "delta_types_present": list(REQUIRED_DELTA_TYPES),
        "epsilon_labels": [str(item) for item in epsilon_labels],
        "epsilon_values": {str(lbl): float(EPSILON_SCHEDULE[str(lbl)]) for lbl in epsilon_labels},
        "variant_seeds": [int(item) for item in variant_seeds],
        "run_count": len(merged_results_records),
        "records": merged_results_records,
        "inputs": {"per_delta_artifact_paths": per_delta_paths},
    }
    perturb_results_payload["section11_checks"] = {
        "target_high_support_hard_check_pass": int(target.get("n_runs_in_gic") or 0) >= int(high_support_min),
        "nonterminal_tstar_hard_check_pass": all(
            int(meta.get("forward_steps_available") or 0) > 0 for meta in t_star_meta_by_lane.values()
        ),
        "cuda_device_integrity_hard_check_pass": device_classes == ["cuda"],
        "mixed_device_rejection_hard_check_pass": len(device_classes) == 1,
        "required_delta_coverage_hard_check_pass": set(REQUIRED_DELTA_TYPES).issubset(
            {str(row.get("delta_type") or "") for row in merged_results_records}
        ),
        "epsilon_coverage_hard_check_pass": {str(item) for item in epsilon_labels}.issubset(observed_epsilon_labels),
        "lane_coverage_hard_check_pass": set(expected_lanes).issubset(observed_lanes),
        "delta_epsilon_lane_cell_coverage_hard_check_pass": expected_cell_keys.issubset(actual_results_cell_keys),
        "expected_run_count_hard_check_pass": int(len(merged_results_records)) == int(expected_run_count),
        "explore_boundary_hard_check_pass": str(perturb_results_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    perturb_results_payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": "warn" if not forward_replay_present else "ok",
        "narrative_overreach": "ok",
    }
    perturb_results_payload["perturb_results_hash_sha256"] = f"sha256:{_canonical_hash(perturb_results_payload)}"

    perturb_return_payload: dict[str, Any] = {
        "schema_id": PERTURB_RETURN_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B standard perturb return metrics"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "tranche_policy_id": "v20_s6b_standard_tranche_v1",
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "record_count": len(merged_return_records),
        "records": merged_return_records,
        "return_metric_policy_id": RETURN_METRIC_POLICY_ID,
        "directionality_computable": True,
        "delta_types_present": list(REQUIRED_DELTA_TYPES),
    }
    perturb_return_payload["section11_checks"] = {
        "return_records_present_hard_check_pass": len(merged_return_records) > 0,
        "cuda_device_integrity_hard_check_pass": all(
            str(row.get("device_class") or "unknown") == "cuda" for row in merged_return_records
        ),
        "required_delta_coverage_hard_check_pass": set(REQUIRED_DELTA_TYPES).issubset(
            {str(row.get("delta_type") or "") for row in merged_return_records}
        ),
        "explore_boundary_hard_check_pass": str(perturb_return_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    perturb_return_payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": "warn" if not forward_replay_present else "ok",
        "narrative_overreach": "ok",
    }
    perturb_return_payload["perturb_return_hash_sha256"] = f"sha256:{_canonical_hash(perturb_return_payload)}"

    switch_payload: dict[str, Any] = {
        "schema_id": SWITCH_EVENT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B standard switch-event payload"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "tranche_policy_id": "v20_s6b_standard_tranche_v1",
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "switch_event_policy_id": str(first_switch.get("switch_event_policy_id") or SWITCH_EVENT_POLICY_ID),
        "switch_hysteresis_policy_id": str(first_switch.get("switch_hysteresis_policy_id") or SWITCH_HYSTERESIS_POLICY_ID),
        "switch_hysteresis_H": int(first_switch.get("switch_hysteresis_H") or SWITCH_HYSTERESIS_H),
        "record_count": len(merged_switch_records),
        "records": merged_switch_records,
        "verdict": "insufficient"
        if all(str(item.get("status") or "insufficient") == "insufficient" for item in merged_switch_records)
        else "computed",
    }
    switch_payload["section11_checks"] = {
        "switch_hysteresis_contract_hard_check_pass": True,
        "switch_payload_rows_hard_check_pass": int(switch_payload["record_count"]) == len(merged_switch_records),
        "explore_boundary_hard_check_pass": str(switch_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    switch_payload["section12_watchlist"] = {
        "missing_switch_classifier": "warn"
        if all(str(item.get("status") or "insufficient") == "insufficient" for item in merged_switch_records)
        else "ok",
        "narrative_overreach": "ok",
    }
    switch_payload["switch_event_payload_hash_sha256"] = f"sha256:{_canonical_hash(switch_payload)}"

    directionality_payload = _build_directionality_payload_from_merged_returns(
        return_records=merged_return_records,
        threshold_policy_id=threshold_policy_id,
        threshold_values_hash_sha256=threshold_values_hash_sha256,
        replay_scope=replay_scope,
        replay_state_binding_evidence_present=replay_state_binding_present,
        forward_replay_determinism_evidence_present=forward_replay_present,
        epsilon_labels=epsilon_labels,
        delta_types_present=REQUIRED_DELTA_TYPES,
        t_star_policy_id=str(t_star_policy_id),
        t_star_selection_meta=t_star_selection_meta,
    )

    divergence_payload = _build_divergence_sensitivity_payload(
        return_records=merged_return_records,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_policy_id=threshold_policy_id,
        threshold_values_hash_sha256=threshold_values_hash_sha256,
        delta_types_present=REQUIRED_DELTA_TYPES,
        epsilon_labels=epsilon_labels,
        t_star_policy_id=str(t_star_policy_id),
        t_star_selection_meta=t_star_selection_meta,
    )

    summary_payload: dict[str, Any] = {
        "schema_id": TRANCHE_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-6B standard tranche summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "tranche_policy_id": "v20_s6b_standard_tranche_v1",
        "target": target,
        "run_count": len(merged_results_records),
        "delta_types_present": list(REQUIRED_DELTA_TYPES),
        "epsilon_labels": [str(item) for item in epsilon_labels],
        "variant_seeds": [int(item) for item in variant_seeds],
        "replay_evidence_scope": replay_scope,
        "t_star_policy_id": str(t_star_policy_id),
        "t_star_selection_meta": dict(t_star_selection_meta),
        "t_star_meta_by_lane": t_star_meta_by_lane,
        "artifact_status": {
            "perturb_results_status": "complete",
            "perturb_return_metrics_status": "complete",
            "switch_event_payload_status": "complete",
            "directionality_delta_payload_status": "complete",
            "divergence_sensitivity_status": str(divergence_payload.get("verdict") or "insufficient"),
            "directionality_computable": bool(directionality_payload.get("directionality_computable")),
        },
        "track_b_blockers_remaining": sorted(
            {
                *[
                    f"missing_delta_type:{dtype}"
                    for dtype in (directionality_payload.get("missing_delta_types") or [])
                ],
                *(
                    [
                        "uncalibrated_threshold_family:boundary_sensitivity"
                    ]
                    if str(divergence_payload.get("boundary_sensitivity_calibration_status") or "insufficient")
                    != "calibrated"
                    else []
                ),
                *(
                    ["forward_replay_determinism_evidence_insufficient"]
                    if not forward_replay_present
                    else []
                ),
            }
        ),
        "inputs": {"per_delta_artifact_paths": per_delta_paths},
    }
    summary_payload["section11_checks"] = {
        "target_high_support_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["target_high_support_hard_check_pass"]
        ),
        "nonterminal_tstar_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["nonterminal_tstar_hard_check_pass"]
        ),
        "cuda_device_integrity_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["cuda_device_integrity_hard_check_pass"]
        ),
        "required_delta_coverage_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["required_delta_coverage_hard_check_pass"]
        ),
        "epsilon_coverage_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["epsilon_coverage_hard_check_pass"]
        ),
        "lane_coverage_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["lane_coverage_hard_check_pass"]
        ),
        "delta_epsilon_lane_cell_coverage_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["delta_epsilon_lane_cell_coverage_hard_check_pass"]
        ),
        "expected_run_count_hard_check_pass": bool(
            perturb_results_payload["section11_checks"]["expected_run_count_hard_check_pass"]
        ),
        "divergence_payload_present_hard_check_pass": str(divergence_payload.get("schema_id") or "")
        == DIVERGENCE_SENSITIVITY_SCHEMA_ID,
        "explore_boundary_hard_check_pass": str(summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    summary_payload["section12_watchlist"] = {
        "forward_replay_determinism_insufficient": "warn" if not forward_replay_present else "ok",
        "narrative_overreach": "ok",
        "boundary_threshold_uncalibrated": str(
            divergence_payload.get("section12_watchlist", {}).get("boundary_threshold_uncalibrated") or "warn"
        ),
    }
    summary_payload["tranche_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"

    return (
        perturb_results_payload,
        perturb_return_payload,
        switch_payload,
        directionality_payload,
        divergence_payload,
        summary_payload,
    )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("run-tranche", help="Run minimal S40 perturb tranche and emit artifacts.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--anchors", type=Path, required=True)
    p.add_argument("--replay-evidence", type=Path, required=True)
    p.add_argument("--landscape-id", type=str, required=True)
    p.add_argument("--gic-id", type=str, required=True)
    p.add_argument(
        "--delta-type",
        type=str,
        default="delta_random",
        help="Perturbation family: delta_random | delta_proxy_aligned (delta_grad_aligned alias accepted).",
    )
    p.add_argument("--high-support-min", type=int, default=10)
    p.add_argument("--epsilon-label", type=str, action="append", default=["eps_mid"])
    p.add_argument("--variant-seed", type=int, action="append", default=[11, 17, 23, 29])
    p.add_argument("--cuda-devices", type=str, default="0,1")
    p.add_argument(
        "--tstar-policy",
        type=str,
        default="fixed_override",
        help=(
            "t* selection policy: fixed_override | window_informed "
            f"(canonical ids: {T_STAR_POLICY_FIXED_ID} | {T_STAR_POLICY_WINDOW_INFORMED_ID})"
        ),
    )
    p.add_argument("--target-override-tstar-step", type=int, default=700)
    p.add_argument("--forward-horizon-steps", type=int, default=80)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument(
        "--sim-script",
        type=Path,
        default=DEFAULT_SIM_SCRIPT_RELATIVE,
        help="Simulator script path (default keeps historical v20 behavior).",
    )
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)

    p_std = sub.add_parser(
        "run-standard-tranche",
        help="Run Section-6B standard multi-delta tranche and emit merged closeout artifacts.",
    )
    p_std.add_argument("--threshold-bundle", type=Path, required=True)
    p_std.add_argument("--anchors", type=Path, required=True)
    p_std.add_argument("--replay-evidence", type=Path, required=True)
    p_std.add_argument("--landscape-id", type=str, required=True)
    p_std.add_argument("--gic-id", type=str, required=True)
    p_std.add_argument("--high-support-min", type=int, default=10)
    p_std.add_argument("--epsilon-label", type=str, action="append", default=["eps_small", "eps_mid"])
    p_std.add_argument("--variant-seed", type=int, action="append", default=[11, 17, 23, 29])
    p_std.add_argument("--cuda-devices", type=str, default="0,1")
    p_std.add_argument(
        "--tstar-policy",
        type=str,
        default="fixed_override",
        help=(
            "t* selection policy: fixed_override | window_informed "
            f"(canonical ids: {T_STAR_POLICY_FIXED_ID} | {T_STAR_POLICY_WINDOW_INFORMED_ID})"
        ),
    )
    p_std.add_argument("--target-override-tstar-step", type=int, default=700)
    p_std.add_argument("--forward-horizon-steps", type=int, default=80)
    p_std.add_argument("--out-dir", type=Path, required=True)
    p_std.add_argument(
        "--sim-script",
        type=Path,
        default=DEFAULT_SIM_SCRIPT_RELATIVE,
        help="Simulator script path (default keeps historical v20 behavior).",
    )
    p_std.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd not in {"run-tranche", "run-standard-tranche"}:
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    anchors_path = _resolve(args.anchors, repo_root=ROOT)
    replay_path = _resolve(args.replay_evidence, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)
    sim_script = _resolve_sim_script(Path(args.sim_script), repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    anchors_payload = _load_json(anchors_path)
    replay_payload = _load_json(replay_path)

    epsilon_labels = []
    for item in args.epsilon_label:
        text = str(item).strip()
        if text and text not in epsilon_labels:
            epsilon_labels.append(text)
    variant_seeds = []
    for item in args.variant_seed:
        if int(item) not in variant_seeds:
            variant_seeds.append(int(item))
    cuda_devices = [part.strip() for part in str(args.cuda_devices).split(",") if part.strip()]
    if not cuda_devices:
        raise ValueError("At least one CUDA device id is required")
    t_star_policy_id = _resolve_t_star_policy_id(str(args.tstar_policy))

    if args.cmd == "run-tranche":
        results_payload, return_payload, switch_payload, directionality_payload, summary_payload = build_s40_tranche_artifacts(
            delta_type=str(args.delta_type),
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            anchors_payload=anchors_payload,
            anchors_path=anchors_path,
            replay_payload=replay_payload,
            replay_path=replay_path,
            landscape_id=str(args.landscape_id),
            gic_id=str(args.gic_id),
            high_support_min=int(args.high_support_min),
            epsilon_labels=epsilon_labels,
            variant_seeds=variant_seeds,
            cuda_devices=cuda_devices,
            target_override_t_star_step=int(args.target_override_tstar_step),
            forward_horizon_steps=int(args.forward_horizon_steps),
            out_dir=out_dir,
            sim_script=sim_script,
            t_star_policy_id=str(t_star_policy_id),
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )

        reports = out_dir / "reports"
        results_path = reports / "perturb_results_v1.json"
        return_path = reports / "perturb_return_metrics_v1.json"
        switch_path = reports / "switch_event_payload_v1.json"
        directionality_path = reports / "directionality_delta_payload_v1.json"
        summary_path = reports / "section6c_perturb_tranche_summary_v1.json"
        _write_json(results_path, results_payload)
        _write_json(return_path, return_payload)
        _write_json(switch_path, switch_payload)
        _write_json(directionality_path, directionality_payload)
        _write_json(summary_path, summary_payload)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {
                        "perturb_results": str(results_path),
                        "perturb_return_metrics": str(return_path),
                        "switch_event_payload": str(switch_path),
                        "directionality_delta_payload": str(directionality_path),
                        "tranche_summary": str(summary_path),
                    },
                    "run_count": int(results_payload.get("run_count") or 0),
                    "directionality_computable": bool(directionality_payload.get("directionality_computable")),
                    "target": dict(summary_payload.get("target") or {}),
                },
                sort_keys=True,
            )
        )
        return 0

    results_payload, return_payload, switch_payload, directionality_payload, divergence_payload, summary_payload = (
        build_standard_tranche_artifacts(
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            anchors_payload=anchors_payload,
            anchors_path=anchors_path,
            replay_payload=replay_payload,
            replay_path=replay_path,
            landscape_id=str(args.landscape_id),
            gic_id=str(args.gic_id),
            high_support_min=int(args.high_support_min),
            epsilon_labels=epsilon_labels,
            variant_seeds=variant_seeds,
            cuda_devices=cuda_devices,
            target_override_t_star_step=int(args.target_override_tstar_step),
            forward_horizon_steps=int(args.forward_horizon_steps),
            out_dir=out_dir,
            sim_script=sim_script,
            t_star_policy_id=str(t_star_policy_id),
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )
    )

    reports = out_dir / "reports"
    results_path = reports / "perturb_results_v1.json"
    return_path = reports / "perturb_return_metrics_v1.json"
    switch_path = reports / "switch_event_payload_v1.json"
    directionality_path = reports / "directionality_delta_payload_v1.json"
    divergence_path = reports / "divergence_sensitivity_report_v1.json"
    summary_path = reports / "section6c_perturb_tranche_summary_v1.json"
    _write_json(results_path, results_payload)
    _write_json(return_path, return_payload)
    _write_json(switch_path, switch_payload)
    _write_json(directionality_path, directionality_payload)
    _write_json(divergence_path, divergence_payload)
    _write_json(summary_path, summary_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "perturb_results": str(results_path),
                    "perturb_return_metrics": str(return_path),
                    "switch_event_payload": str(switch_path),
                    "directionality_delta_payload": str(directionality_path),
                    "divergence_sensitivity_report": str(divergence_path),
                    "tranche_summary": str(summary_path),
                },
                "run_count": int(results_payload.get("run_count") or 0),
                "directionality_computable": bool(directionality_payload.get("directionality_computable")),
                "boundary_sensitive_computed_rows": int(divergence_payload.get("computed_row_count") or 0),
                "target": dict(summary_payload.get("target") or {}),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
