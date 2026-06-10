#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
FIELD_DUMP_RE = re.compile(r"^\[TELEMETRY\]\s+field_dump=(?P<path>.+)$", re.MULTILINE)
EPS = 1e-12
CANON_FLOAT_SIG_DIGITS = 12
CANON_FLOAT_ZERO_EPS = 1e-15

DEFAULT_THRESHOLDS = {
    "OCR_active_min": 0.05,
    "FRG_min": 0.005,
    "FRG1_min": 0.005,
    "FRG2_min": 0.005,
    "FRG_saturation_ratio_min": 0.6,
    "ALI_redundant_min": 0.90,
    "LCE_auc_min": 0.01,
    "DeltaRLI_auc_abs_min": 0.01,
    "seed_var_max": 0.10,
}
HOMEOSTAT_SEMANTIC_REQUIRED_KEYS = (
    "homeostat_saturation_invalid_threshold",
    "domain_cap_hit_invalid_threshold",
    "homeostat_saturation_step_policy_id",
    "homeostat_validity_precedence_policy_id",
    "low_bandwidth_policy_id",
    "A_active_policy_id",
)
HOMEOSTAT_THRESHOLD_MANIFEST_REQUIRED_KEYS = (
    "saturation_eps",
    "saturation_invalid_threshold",
    "domain_cap_hit_invalid_threshold",
    "validity_precedence_policy_id",
)


def _resolve_beta_triplet(
    *,
    beta_rb_baseline: float,
    beta_rb_test: float,
    frg_beta2: float | None,
) -> tuple[float, float, float, float, float]:
    """Resolve and validate Suite-A beta triplet."""
    baseline = float(beta_rb_baseline)
    beta1 = float(beta_rb_test)
    beta2 = float(frg_beta2) if frg_beta2 is not None else (2.0 * beta1 if beta1 > 0.0 else 1.0)
    if abs(beta1 - baseline) <= EPS:
        raise ValueError("Invalid beta triplet: --beta-rb must differ from --beta-rb-baseline.")
    if abs(beta2 - baseline) <= EPS:
        raise ValueError("Invalid beta triplet: --frg-beta2 must differ from --beta-rb-baseline.")
    if abs(beta2 - beta1) <= EPS:
        raise ValueError("Invalid beta triplet: --frg-beta2 must differ from --beta-rb.")
    delta_beta1 = beta1 - baseline
    delta_beta2 = beta2 - baseline
    return baseline, beta1, beta2, delta_beta1, delta_beta2


def _baseline_branch_label(beta_rb_baseline: float) -> str:
    return "off branch (`baseline/`)" if abs(float(beta_rb_baseline)) <= EPS else "reference branch (`baseline/`)"


def _canonicalize_sim_script(sim_script: str, root_dir: Path) -> str:
    """Prefer canonical simulator paths while preserving legacy aliases."""
    sim_path = Path(sim_script)
    sim_name = sim_path.name
    canonical_rel = Path("simulations/active") / sim_name
    canonical_abs = root_dir / canonical_rel
    if not canonical_abs.exists():
        return sim_script

    if sim_script == sim_name or sim_script.startswith(f"./{sim_name}"):
        print(f"[DEPRECATED] simulator path '{sim_script}' is a legacy alias; use '{canonical_rel}'.")
        return str(canonical_rel)
    return sim_script


def _sim_supports_video_out(sim_script: str) -> bool:
    name = Path(sim_script).name
    return name in {"simulation-v17-cuda.py", "simulation-v18-cuda.py"}


def _extract_paths(run_stdout: str, root_dir: Path) -> tuple[Path, Path | None]:
    hook_match = list(HOOK_STREAM_RE.finditer(run_stdout))
    if not hook_match:
        raise RuntimeError("No hook_stream path found in run output.")
    hook_path = Path(hook_match[-1].group("path").strip())
    if not hook_path.is_absolute():
        hook_path = (root_dir / hook_path).resolve()

    field_match = list(FIELD_DUMP_RE.finditer(run_stdout))
    field_path: Path | None = None
    if field_match:
        field_path = Path(field_match[-1].group("path").strip())
        if not field_path.is_absolute():
            field_path = (root_dir / field_path).resolve()
    return hook_path, field_path


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _extract_hook_metadata(rows: list[dict[str, Any]]) -> dict[str, Any]:
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            return row
    return {}


def _extract_last_stage_row(rows: list[dict[str, Any]], stage: str) -> dict[str, Any]:
    last: dict[str, Any] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") == stage:
            last = row
    return last


def _canonicalize_jsonish(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _canonicalize_jsonish(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, list):
        return [_canonicalize_jsonish(v) for v in value]
    if isinstance(value, tuple):
        return [_canonicalize_jsonish(v) for v in value]
    if isinstance(value, np.generic):
        return _canonicalize_jsonish(value.item())
    if isinstance(value, float):
        if not np.isfinite(value):
            return None
        # Quantize floats so canonical hashes remain stable across runtime/platform noise.
        out = float(f"{float(value):.{CANON_FLOAT_SIG_DIGITS}g}")
        if abs(out) < CANON_FLOAT_ZERO_EPS:
            out = 0.0
        return out
    if isinstance(value, (int, str, bool)) or value is None:
        return value
    return str(value)


def _hash_jsonish(value: Any) -> str:
    canonical = _canonicalize_jsonish(value)
    payload = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _eq_jsonish(a: Any, b: Any) -> bool:
    return _canonicalize_jsonish(a) == _canonicalize_jsonish(b)


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except Exception:
        return None
    if not np.isfinite(out):
        return None
    return out


def _first_not_none(*values: Any) -> Any:
    for value in values:
        if value is not None:
            return value
    return None


def _normalize_identity_path(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    text = os.path.normpath(text.replace("\\", "/"))
    return text.replace("\\", "/")


def _normalize_vortex_hash(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip().lower()
    return text if text else None


def _normalize_rot_params_for_envelope(params: Any) -> Any:
    if not isinstance(params, dict):
        return params
    out = dict(params)
    vortex_hash = _normalize_vortex_hash(out.get("rot_vortex_json_hash"))
    out["rot_vortex_json_hash"] = vortex_hash
    if vortex_hash is not None:
        out["rot_vortex_json_path"] = None
    else:
        out["rot_vortex_json_path"] = _normalize_identity_path(out.get("rot_vortex_json_path"))
    return out


def _normalize_homeostat_params_for_envelope(params: Any) -> Any:
    if not isinstance(params, dict):
        return params
    return _canonicalize_jsonish(params)


def _build_homeostat_semantics_manifest(
    *,
    metadata: dict[str, Any],
    run_summary: dict[str, Any],
    homeostat_params: dict[str, Any] | None,
    sidecar_payload: dict[str, Any] | None,
) -> dict[str, Any]:
    params = homeostat_params if isinstance(homeostat_params, dict) else {}
    metadata_semantics = metadata.get("homeostat_semantics_manifest")
    metadata_semantics_dict = metadata_semantics if isinstance(metadata_semantics, dict) else {}
    sidecar_resolved = sidecar_payload.get("resolved", {}) if isinstance(sidecar_payload, dict) else {}
    sidecar_thresholds = sidecar_payload.get("thresholds", {}) if isinstance(sidecar_payload, dict) else {}
    sidecar_active_area = sidecar_payload.get("active_area_policy", {}) if isinstance(sidecar_payload, dict) else {}
    sidecar_semantics = sidecar_payload.get("semantics_manifest", {}) if isinstance(sidecar_payload, dict) else {}
    threshold_manifest = params.get("homeostat_threshold_manifest")
    if not isinstance(threshold_manifest, dict):
        threshold_manifest = metadata_semantics_dict.get("homeostat_threshold_manifest")
    if not isinstance(threshold_manifest, dict):
        threshold_manifest = sidecar_semantics.get("homeostat_threshold_manifest")
    if not isinstance(threshold_manifest, dict):
        threshold_manifest = {
            "saturation_eps": _safe_float(sidecar_thresholds.get("saturation_eps")),
            "saturation_invalid_threshold": _safe_float(
                _first_not_none(
                    sidecar_thresholds.get("saturation_invalid_threshold"),
                    run_summary.get("homeostat_saturation_invalid_threshold"),
                    params.get("homeostat_saturation_invalid_threshold"),
                )
            ),
            "domain_cap_hit_invalid_threshold": _safe_float(
                _first_not_none(
                    sidecar_thresholds.get("domain_cap_hit_invalid_threshold"),
                    run_summary.get("domain_cap_hit_invalid_threshold"),
                    params.get("domain_cap_hit_invalid_threshold"),
                )
            ),
            "validity_precedence_policy_id": _first_not_none(
                sidecar_thresholds.get("validity_precedence_policy_id"),
                run_summary.get("homeostat_validity_precedence_policy_id"),
                params.get("homeostat_validity_precedence_policy_id"),
            ),
        }
    manifest = {
        "homeostat_saturation_invalid_threshold": _safe_float(
            _first_not_none(
                run_summary.get("homeostat_saturation_invalid_threshold"),
                params.get("homeostat_saturation_invalid_threshold"),
                metadata_semantics_dict.get("homeostat_saturation_invalid_threshold"),
                sidecar_semantics.get("homeostat_saturation_invalid_threshold"),
                sidecar_resolved.get("homeostat_saturation_invalid_threshold"),
            )
        ),
        "domain_cap_hit_invalid_threshold": _safe_float(
            _first_not_none(
                run_summary.get("domain_cap_hit_invalid_threshold"),
                params.get("domain_cap_hit_invalid_threshold"),
                metadata_semantics_dict.get("domain_cap_hit_invalid_threshold"),
                sidecar_semantics.get("domain_cap_hit_invalid_threshold"),
                sidecar_resolved.get("domain_cap_hit_invalid_threshold"),
            )
        ),
        "homeostat_saturation_step_policy_id": _first_not_none(
            run_summary.get("homeostat_saturation_step_policy_id"),
            params.get("homeostat_saturation_step_policy_id"),
            metadata_semantics_dict.get("homeostat_saturation_step_policy_id"),
            sidecar_semantics.get("homeostat_saturation_step_policy_id"),
            sidecar_resolved.get("homeostat_saturation_step_policy_id"),
        ),
        "homeostat_validity_precedence_policy_id": _first_not_none(
            run_summary.get("homeostat_validity_precedence_policy_id"),
            params.get("homeostat_validity_precedence_policy_id"),
            metadata_semantics_dict.get("homeostat_validity_precedence_policy_id"),
            sidecar_semantics.get("homeostat_validity_precedence_policy_id"),
            sidecar_resolved.get("homeostat_validity_precedence_policy_id"),
        ),
        "low_bandwidth_policy_id": _first_not_none(
            run_summary.get("low_bandwidth_policy_id"),
            metadata.get("low_bandwidth_policy_id"),
            metadata.get("homeostat_low_bandwidth_policy_id"),
            params.get("low_bandwidth_policy_id"),
            metadata_semantics_dict.get("low_bandwidth_policy_id"),
            sidecar_semantics.get("low_bandwidth_policy_id"),
            sidecar_resolved.get("low_bandwidth_policy_id"),
        ),
        "A_active_policy_id": _first_not_none(
            run_summary.get("A_active_policy_id"),
            metadata.get("A_active_policy_id"),
            params.get("A_active_policy_id"),
            metadata_semantics_dict.get("A_active_policy_id"),
            sidecar_semantics.get("A_active_policy_id"),
            sidecar_active_area.get("A_active_policy_id"),
        ),
        "homeostat_threshold_manifest": threshold_manifest if isinstance(threshold_manifest, dict) else None,
    }
    return _canonicalize_jsonish(manifest)


def _missing_homeostat_semantics_keys(semantics_manifest: Any) -> list[str]:
    if not isinstance(semantics_manifest, dict):
        return ["homeostat_semantics_manifest"]
    missing: list[str] = []
    for key in HOMEOSTAT_SEMANTIC_REQUIRED_KEYS:
        if semantics_manifest.get(key) is None:
            missing.append(key)
    thresholds = semantics_manifest.get("homeostat_threshold_manifest")
    if not isinstance(thresholds, dict):
        missing.append("homeostat_threshold_manifest")
    else:
        for key in HOMEOSTAT_THRESHOLD_MANIFEST_REQUIRED_KEYS:
            if thresholds.get(key) is None:
                missing.append(f"homeostat_threshold_manifest.{key}")
    return sorted(set(missing))


def _synth_rotation_config_from_rows(
    *,
    metadata: dict[str, Any],
    run_summary: dict[str, Any],
    dx_default: float,
) -> dict[str, Any] | None:
    rotation_mode = metadata.get("rotation_mode")
    rot_params = metadata.get("rot_params_resolved")
    if rotation_mode is None and not isinstance(rot_params, dict):
        return None
    rot_params_dict = rot_params if isinstance(rot_params, dict) else {}
    resolved = {
        "dx": _safe_float(metadata.get("dx")) or float(dx_default),
        "dt_policy": run_summary.get("dt_policy"),
        "dt": _safe_float(run_summary.get("dt_median")),
        "dt_min": _safe_float(run_summary.get("dt_min")),
        "dt_max": _safe_float(run_summary.get("dt_max")),
        "cap_speed_mode": rot_params_dict.get("rot_cap_speed_mode"),
        "cap_speed_used": _safe_float(run_summary.get("cap_speed_used_median")),
        "cap_speed_used_min": _safe_float(run_summary.get("cap_speed_used_min")),
        "cap_speed_used_median": _safe_float(run_summary.get("cap_speed_used_median")),
        "cap_speed_used_max": _safe_float(run_summary.get("cap_speed_used_max")),
        "omega": rot_params_dict.get("omega"),
        "sigma": rot_params_dict.get("rot_sigma_world"),
        "sigma_px": rot_params_dict.get("rot_sigma_px"),
        "vortex_json_hash": _normalize_vortex_hash(rot_params_dict.get("rot_vortex_json_hash")),
        "warmup_steps": rot_params_dict.get("rot_warmup_steps"),
        "warmup_ramp": rot_params_dict.get("rot_warmup_ramp"),
        "warmup_decay": rot_params_dict.get("rot_warmup_decay"),
        "memory_gamma": rot_params_dict.get("rot_memory_gamma"),
    }
    seed_spec = {
        "seed_kind": rot_params_dict.get("rot_seed_kind"),
        "seed_center_mode": rot_params_dict.get("rot_seed_center_mode"),
        "seed_center": rot_params_dict.get("rot_seed_center"),
        "seed_strength": rot_params_dict.get("rot_seed_strength"),
        "seed_radius": rot_params_dict.get("rot_seed_radius"),
        "seed_width": rot_params_dict.get("rot_seed_width"),
        "vortex_json_path": _normalize_identity_path(rot_params_dict.get("rot_vortex_json_path")),
        "vortex_json_hash": _normalize_vortex_hash(rot_params_dict.get("rot_vortex_json_hash")),
        "seed_specs_resolved": rot_params_dict.get("rot_seed_specs_resolved"),
    }
    return {
        "rotation_mode": rotation_mode,
        "rotation_version": "v1",
        "resolved": resolved,
        "provenance": {
            "rotation_source": metadata.get("rotation_source"),
            "psi_builder_source": metadata.get("psi_builder_source"),
            "uses_total_flux": False,
            "adds_runtime_J_rot": bool(metadata.get("rotation_mode") not in {"off", "seed_only"}),
            "runtime_J_rot_schedule": "warmup_only" if metadata.get("rotation_mode") == "warmup_vortex" else (
                "always_on" if metadata.get("rotation_mode") in {"reflexive_gradC", "reflexive_J2", "reflexive_J2_memory"} else "off"
            ),
        },
        "seed_spec": seed_spec,
        "audits": {
            "eps_warmup": _safe_float(run_summary.get("eps_warmup")),
            "theta_rot_med_thresh": _safe_float(metadata.get("theta_rot_med_thresh")),
            "theta_rot_q90_thresh": _safe_float(metadata.get("theta_rot_q90_thresh")),
            "rot_cfl_warn": _safe_float(metadata.get("rot_cfl_warn")),
            "rot_cfl_fail": _safe_float(metadata.get("rot_cfl_fail")),
        },
        "rot_params_resolved": rot_params_dict,
    }


def _ensure_rotation_sidecar(
    *,
    branch_dir: Path,
    metadata: dict[str, Any],
    run_summary: dict[str, Any],
    dx_default: float,
) -> tuple[Path | None, dict[str, Any] | None]:
    sidecar_path = branch_dir / "rotation_config.json"
    if sidecar_path.exists():
        try:
            return sidecar_path, json.loads(sidecar_path.read_text(encoding="utf-8"))
        except Exception:
            return sidecar_path, None
    payload = _synth_rotation_config_from_rows(
        metadata=metadata,
        run_summary=run_summary,
        dx_default=dx_default,
    )
    if payload is None:
        return None, None
    sidecar_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return sidecar_path, payload


def _synth_homeostat_config_from_rows(
    *,
    metadata: dict[str, Any],
    run_summary: dict[str, Any],
) -> dict[str, Any] | None:
    homeostat_mode = metadata.get("homeostat_mode", run_summary.get("homeostat_mode"))
    homeostat_params = metadata.get("homeostat_params_resolved")
    if homeostat_mode is None and not isinstance(homeostat_params, dict):
        return None
    homeostat_params_dict = homeostat_params if isinstance(homeostat_params, dict) else {}
    semantics_manifest = _build_homeostat_semantics_manifest(
        metadata=metadata,
        run_summary=run_summary,
        homeostat_params=homeostat_params_dict,
        sidecar_payload=None,
    )
    payload = {
        "homeostat_mode": homeostat_mode,
        "homeostat_source": metadata.get("homeostat_source", run_summary.get("homeostat_source")),
        "model_class": metadata.get("model_class", run_summary.get("model_class")),
        "homeostat_version": "v1",
        "resolved": {
            "dt_policy": run_summary.get("dt_policy"),
            "dt": _safe_float(run_summary.get("dt_median")),
            "dt_min": _safe_float(run_summary.get("dt_min")),
            "dt_max": _safe_float(run_summary.get("dt_max")),
            "dt_mean": _safe_float(run_summary.get("dt_mean")),
            "dt_hash": run_summary.get("dt_hash"),
            "dt_count": run_summary.get("dt_count"),
            "dt_unique_rounded": run_summary.get("dt_unique_rounded"),
            "homeostat_target": run_summary.get("homeostat_target") or homeostat_params_dict.get("homeostat_target"),
            "homeostat_setpoint_policy": run_summary.get("homeostat_setpoint_policy") or homeostat_params_dict.get("homeostat_setpoint"),
            "homeostat_setpoint_value": _safe_float(run_summary.get("homeostat_setpoint_value")),
            "homeostat_gain": _safe_float(homeostat_params_dict.get("homeostat_gain")),
            "homeostat_cap": _safe_float(homeostat_params_dict.get("homeostat_cap")),
            "homeostat_ema_gamma": _safe_float(homeostat_params_dict.get("homeostat_ema_gamma")),
            "homeostat_source_shape": homeostat_params_dict.get("homeostat_source_shape"),
            "homeostat_source_cap": _safe_float(homeostat_params_dict.get("homeostat_source_cap")),
            "homeostat_source_balance": homeostat_params_dict.get("homeostat_source_balance"),
            "domain_radius_max_ratio": _safe_float(run_summary.get("domain_radius_max_ratio")),
            "domain_cap_hit_invalid_threshold": _safe_float(run_summary.get("domain_cap_hit_invalid_threshold")),
            "homeostat_saturation_invalid_threshold": _safe_float(run_summary.get("homeostat_saturation_invalid_threshold")),
            "homeostat_saturation_step_policy_id": run_summary.get("homeostat_saturation_step_policy_id"),
            "homeostat_validity_precedence_policy_id": run_summary.get("homeostat_validity_precedence_policy_id"),
            "low_bandwidth_policy_id": run_summary.get("low_bandwidth_policy_id"),
        },
        "thresholds": {
            "saturation_invalid_threshold": _safe_float(run_summary.get("homeostat_saturation_invalid_threshold")),
            "domain_cap_hit_invalid_threshold": _safe_float(run_summary.get("domain_cap_hit_invalid_threshold")),
            "validity_precedence_policy_id": run_summary.get("homeostat_validity_precedence_policy_id"),
        },
        "active_area_policy": {
            "A_active_policy_id": run_summary.get("A_active_policy_id") or metadata.get("A_active_policy_id"),
            "A_active_threshold": _safe_float(run_summary.get("A_active_threshold") or metadata.get("A_active_threshold")),
            "A_active_mask_source": run_summary.get("A_active_mask_source") or metadata.get("A_active_mask_source"),
            "A_active_morph_cleanup": run_summary.get("A_active_morph_cleanup") or metadata.get("A_active_morph_cleanup"),
        },
        "provenance": {
            "homeostat_source_scope": run_summary.get("homeostat_source_scope") or metadata.get("homeostat_source_scope"),
            "allow_post_intervention_source": bool(
                run_summary.get("homeostat_allow_post_intervention_source")
                if run_summary.get("homeostat_allow_post_intervention_source") is not None
                else metadata.get("homeostat_allow_post_intervention_source", False)
            ),
            "uses_post_intervention_source": bool(
                run_summary.get("homeostat_uses_post_intervention_source")
                if run_summary.get("homeostat_uses_post_intervention_source") is not None
                else metadata.get("homeostat_uses_post_intervention_source", False)
            ),
            "source_guard_policy_id": run_summary.get("homeostat_source_guard_policy_id")
            or metadata.get("homeostat_source_guard_policy_id"),
        },
        "semantics_manifest": semantics_manifest,
        "homeostat_params_resolved": homeostat_params_dict,
        "homeostat_params_hash": metadata.get("homeostat_params_hash"),
    }
    payload["homeostat_config_hash"] = _hash_jsonish(
        {k: v for k, v in payload.items() if k != "homeostat_config_hash"}
    )
    return payload


def _ensure_homeostat_sidecar(
    *,
    branch_dir: Path,
    metadata: dict[str, Any],
    run_summary: dict[str, Any],
) -> tuple[Path | None, dict[str, Any] | None]:
    sidecar_path = branch_dir / "homeostat_config.json"
    if sidecar_path.exists():
        try:
            return sidecar_path, json.loads(sidecar_path.read_text(encoding="utf-8"))
        except Exception:
            return sidecar_path, None
    payload = _synth_homeostat_config_from_rows(
        metadata=metadata,
        run_summary=run_summary,
    )
    if payload is None:
        return None, None
    sidecar_path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return sidecar_path, payload


def _run_branch(
    *,
    root_dir: Path,
    python_bin: str,
    sim_script: str,
    sim_args: list[str],
    beta_rb: float,
    negctrl_lam_scale: float,
    branch_out_dir: Path,
    field_interval: int,
    field_downsample: int,
) -> dict[str, Path]:
    branch_out_dir.mkdir(parents=True, exist_ok=True)
    branch_animation_mp4 = (branch_out_dir / "simulation_output.mp4").resolve()
    branch_animation_gif = (branch_out_dir / "simulation_output.gif").resolve()

    env = os.environ.copy()
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "1"
    env["RC_READBACK_FIELD_INTERVAL"] = str(max(1, int(field_interval)))
    env["RC_READBACK_FIELD_DOWNSAMPLE"] = str(max(1, int(field_downsample)))
    env["RC_READBACK_BETA_RB"] = f"{beta_rb:.12g}"
    env["RC_NEGCTRL_LAM_SCALE"] = f"{negctrl_lam_scale:.12g}"

    branch_sim_args = list(sim_args)
    if _sim_supports_video_out(sim_script):
        branch_sim_args.extend(["--video-out", str(branch_animation_mp4)])
    cmd = [python_bin, sim_script, *branch_sim_args]
    proc = subprocess.run(
        cmd,
        cwd=root_dir,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    run_log = branch_out_dir / "run.log"
    run_log.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Run failed for beta_rb={beta_rb}: see {run_log}")

    telemetry_src, fields_src = _extract_paths(proc.stdout, root_dir)
    telemetry_dst = branch_out_dir / "telemetry.jsonl"
    shutil.copy2(telemetry_src, telemetry_dst)
    sidecar_src = telemetry_src.with_name("rotation_config.json")
    homeostat_sidecar_src_candidates = [
        telemetry_src.with_suffix(".homeostat_config.json"),
        telemetry_src.with_name("homeostat_config.json"),
    ]

    out_paths = {
        "run_log": run_log,
        "telemetry": telemetry_dst,
    }
    if sidecar_src.exists():
        sidecar_dst = branch_out_dir / "rotation_config.json"
        shutil.copy2(sidecar_src, sidecar_dst)
        out_paths["rotation_config"] = sidecar_dst
    for homeostat_sidecar_src in homeostat_sidecar_src_candidates:
        if not homeostat_sidecar_src.exists():
            continue
        homeostat_sidecar_dst = branch_out_dir / "homeostat_config.json"
        shutil.copy2(homeostat_sidecar_src, homeostat_sidecar_dst)
        out_paths["homeostat_config"] = homeostat_sidecar_dst
        break
    if fields_src is not None and fields_src.exists():
        fields_dst = branch_out_dir / "fields.npz"
        shutil.copy2(fields_src, fields_dst)
        out_paths["fields"] = fields_dst
    if branch_animation_mp4.exists():
        out_paths["animation_mp4"] = branch_animation_mp4
    if branch_animation_gif.exists():
        out_paths["animation_gif"] = branch_animation_gif
    return out_paths


def _rms(arr: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(arr), dtype=np.float64)))


def _common_steps(*series: dict[int, Any]) -> list[int]:
    if not series:
        return []
    keys = set(series[0].keys())
    for s in series[1:]:
        keys &= set(s.keys())
    return sorted(keys)


def _load_stage_series(npz_path: Path, key: str) -> dict[int, np.ndarray]:
    out: dict[int, np.ndarray] = {}
    with np.load(npz_path) as data:
        if key not in data:
            return out
        step_key = f"{key}__steps"
        if step_key not in data:
            return out
        frames = np.asarray(data[key], dtype=np.float32)
        steps = np.asarray(data[step_key], dtype=np.int64)
        for idx, step in enumerate(steps):
            out[int(step)] = frames[idx]
    return out


def _load_stage_scalar_series(rows: list[dict[str, Any]], stage: str, key: str) -> dict[int, float]:
    out: dict[int, float] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") != stage:
            continue
        if "step" not in row or key not in row:
            continue
        value = row.get(key)
        if value is None:
            continue
        try:
            out[int(row["step"])] = float(value)
        except Exception:
            continue
    return out


def _extract_enabled_step_indices(
    rows: list[dict[str, Any]],
    *,
    stage: str = "post_core_pre_closure",
    key: str = "homeostat_enabled",
    threshold: float = 0.5,
) -> list[int]:
    enabled: set[int] = set()
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") != stage:
            continue
        if "step" not in row or key not in row:
            continue
        value = row.get(key)
        if value is None:
            continue
        try:
            if float(value) > float(threshold):
                enabled.add(int(row["step"]))
        except Exception:
            continue
    return sorted(enabled)


def _first_scalar_divergence_step(
    reference: dict[int, float],
    candidate: dict[int, float],
    *,
    atol: float = 1e-12,
) -> int | None:
    for step in sorted(set(reference.keys()) | set(candidate.keys())):
        a = reference.get(step)
        b = candidate.get(step)
        if a is None or b is None:
            return int(step)
        if not np.isfinite(float(a)) or not np.isfinite(float(b)):
            if not (not np.isfinite(float(a)) and not np.isfinite(float(b))):
                return int(step)
            continue
        if abs(float(a) - float(b)) > float(atol):
            return int(step)
    return None


def _select_common_step(*series: dict[int, Any]) -> int | None:
    common = _common_steps(*series)
    if not common:
        return None
    return int(common[-1])


def _safe_delta(a: float | None, b: float | None) -> float | None:
    if a is None or b is None:
        return None
    return float(abs(a - b))


def _safe_value(series: dict[int, float], step: int) -> float | None:
    if step not in series:
        return None
    return float(series[step])


def _margin_ge(metric: float | None, threshold: float) -> float | None:
    if metric is None:
        return None
    return float(metric) - float(threshold)


def _margin_abs_ge(metric: float | None, threshold: float) -> float | None:
    if metric is None:
        return None
    return abs(float(metric)) - float(threshold)


def _load_post_k_term_series(rows: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    by_step: dict[int, dict[str, float]] = {}
    for row in rows:
        if row.get("record_type") == "hook_stream_metadata":
            continue
        if row.get("stage") != "post_K_raw":
            continue
        if "step" not in row:
            continue
        step = int(row["step"])
        cur = by_step.setdefault(step, {})
        for key in ("T_den_rms", "T_grad_rms", "T_id_rms", "T_rb_rms"):
            val = row.get(key)
            if val is None:
                continue
            try:
                cur[key] = float(val)
            except Exception:
                pass
    steps = sorted(by_step.keys())
    if not steps:
        empty_i = np.asarray([], dtype=np.int64)
        empty_f = np.asarray([], dtype=np.float64)
        return empty_i, empty_i, empty_f, empty_f, empty_f, empty_f
    first = steps[0]
    tau = np.asarray([s - first for s in steps], dtype=np.int64)
    t_den = np.asarray([by_step[s].get("T_den_rms", 0.0) for s in steps], dtype=np.float64)
    t_grad = np.asarray([by_step[s].get("T_grad_rms", 0.0) for s in steps], dtype=np.float64)
    t_id = np.asarray([by_step[s].get("T_id_rms", 0.0) for s in steps], dtype=np.float64)
    t_rb = np.asarray([by_step[s].get("T_rb_rms", 0.0) for s in steps], dtype=np.float64)
    return np.asarray(steps, dtype=np.int64), tau, t_den, t_grad, t_id, t_rb


def _compute_lce_series(
    baseline: dict[int, np.ndarray],
    rb: dict[int, np.ndarray],
    *,
    eps: float = EPS,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    common_steps = _common_steps(baseline, rb)
    if not common_steps:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    first = int(common_steps[0])
    steps = np.asarray(common_steps, dtype=np.int64)
    tau = steps - first
    vals = []
    for step in steps:
        b = baseline[int(step)]
        r = rb[int(step)]
        diff = _rms(r - b)
        denom = _rms(b) + eps
        vals.append(diff / denom)
    return steps, tau, np.asarray(vals, dtype=np.float64)


def _safe_auc(x: np.ndarray, y: np.ndarray) -> float | None:
    if x.size == 0 or y.size == 0:
        return None
    if x.size == 1:
        return float(y[0])
    return float(np.trapezoid(y, x))


def _top_mask(frame: np.ndarray, q_pct: float) -> np.ndarray:
    q = max(0.01, min(99.99, float(q_pct)))
    threshold = np.percentile(frame, 100.0 - q)
    return frame >= threshold


def _compute_ocr_global_series(t_rb: dict[int, float], t_grad: dict[int, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    steps = _common_steps(t_rb, t_grad)
    if not steps:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    first = steps[0]
    vals = [(t_rb[s] / (t_grad[s] + EPS)) for s in steps]
    return np.asarray(steps, dtype=np.int64), np.asarray([s - first for s in steps], dtype=np.int64), np.asarray(vals, dtype=np.float64)


def _compute_ocr_active_series(
    baseline_j: dict[int, np.ndarray],
    branch_rb_trace: dict[int, np.ndarray],
    branch_grad_trace: dict[int, np.ndarray],
    *,
    active_q_pct: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    steps = _common_steps(baseline_j, branch_rb_trace, branch_grad_trace)
    if not steps:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    first = steps[0]
    vals = []
    for step in steps:
        mask = _top_mask(np.abs(baseline_j[step]), active_q_pct)
        rb_val = _rms(branch_rb_trace[step][mask])
        grad_val = _rms(branch_grad_trace[step][mask])
        vals.append(rb_val / (grad_val + EPS))
    return np.asarray(steps, dtype=np.int64), np.asarray([s - first for s in steps], dtype=np.int64), np.asarray(vals, dtype=np.float64)


def _compute_active_mask_overlap_series(
    reference_j: dict[int, np.ndarray],
    branch_j: dict[int, np.ndarray],
    *,
    active_q_pct: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per-step Jaccard overlap between active-|J| masks in two branches."""
    steps = _common_steps(reference_j, branch_j)
    if not steps:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    first = steps[0]
    vals = []
    for step in steps:
        mask_ref = _top_mask(np.abs(reference_j[step]), active_q_pct)
        mask_branch = _top_mask(np.abs(branch_j[step]), active_q_pct)
        inter = float(np.logical_and(mask_ref, mask_branch).sum())
        union = float(np.logical_or(mask_ref, mask_branch).sum())
        vals.append(inter / (union + EPS))
    return np.asarray(steps, dtype=np.int64), np.asarray([s - first for s in steps], dtype=np.int64), np.asarray(vals, dtype=np.float64)


def _compute_frg_series(
    baseline_j: dict[int, np.ndarray],
    branch_j: dict[int, np.ndarray],
    *,
    beta_delta: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if abs(beta_delta) <= EPS:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    steps = _common_steps(baseline_j, branch_j)
    if not steps:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    first = steps[0]
    vals = []
    for step in steps:
        base = baseline_j[step]
        br = branch_j[step]
        num = _rms(br - base)
        den = abs(beta_delta) * (_rms(base) + EPS)
        vals.append(num / den)
    return np.asarray(steps, dtype=np.int64), np.asarray([s - first for s in steps], dtype=np.int64), np.asarray(vals, dtype=np.float64)


def _compute_frg_incremental_series(
    baseline_j: dict[int, np.ndarray],
    branch_j: dict[int, np.ndarray],
    *,
    beta_delta: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Incremental FRG from beta1->beta2 using beta1 branch as denominator baseline."""
    return _compute_frg_series(baseline_j, branch_j, beta_delta=beta_delta)


def _compute_ratio_series(
    numer_tau: np.ndarray,
    numer_vals: np.ndarray,
    denom_tau: np.ndarray,
    denom_vals: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute per-step ratio on shared tau support."""
    if numer_tau.size == 0 or denom_tau.size == 0 or numer_vals.size == 0 or denom_vals.size == 0:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    numer = {int(t): float(v) for t, v in zip(numer_tau.tolist(), numer_vals.tolist())}
    denom = {int(t): float(v) for t, v in zip(denom_tau.tolist(), denom_vals.tolist())}
    common_tau = sorted(set(numer.keys()) & set(denom.keys()))
    if not common_tau:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    ratio = np.asarray([numer[t] / (denom[t] + EPS) for t in common_tau], dtype=np.float64)
    return np.asarray(common_tau, dtype=np.int64), ratio


def _compute_frg_noise_series(
    run1_j: dict[int, np.ndarray],
    run2_j: dict[int, np.ndarray],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Same-beta repeat diagnostic used as FRG noise-floor witness."""
    steps = _common_steps(run1_j, run2_j)
    if not steps:
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), np.asarray([], dtype=np.float64)
    first = steps[0]
    vals = []
    for step in steps:
        j1 = run1_j[step]
        j2 = run2_j[step]
        vals.append(_rms(j2 - j1) / (_rms(j1) + EPS))
    return np.asarray(steps, dtype=np.int64), np.asarray([s - first for s in steps], dtype=np.int64), np.asarray(vals, dtype=np.float64)


def _tail_window_indices(n: int) -> np.ndarray:
    if n <= 0:
        return np.asarray([], dtype=np.int64)
    tail_n = min(500, max(1, n // 2))
    start = max(0, n - tail_n)
    return np.arange(start, n, dtype=np.int64)


def _safe_median(arr: np.ndarray) -> float | None:
    if arr.size == 0:
        return None
    return float(np.median(arr))


def _compute_core_mass_frac_frame(frame: np.ndarray, *, core_radius_fraction: float = 0.20) -> float:
    c = np.nan_to_num(np.asarray(frame, dtype=np.float64), nan=0.0, posinf=0.0, neginf=0.0)
    c = np.clip(c, a_min=0.0, a_max=None)
    total = float(np.sum(c))
    if total <= EPS:
        return float("nan")
    nx, ny = c.shape
    yy, xx = np.indices((nx, ny), dtype=np.float64)
    mux = float(np.sum(c * xx) / (total + EPS))
    muy = float(np.sum(c * yy) / (total + EPS))
    rr = np.sqrt((xx - mux) ** 2 + (yy - muy) ** 2)
    core_radius = max(1.0, float(core_radius_fraction) * float(min(nx, ny)))
    core_mass = float(np.sum(c[rr <= core_radius]))
    return core_mass / (total + EPS)


def _compute_core_mass_frac_series(c_series: dict[int, np.ndarray]) -> dict[int, float]:
    out: dict[int, float] = {}
    for step, frame in c_series.items():
        out[int(step)] = _compute_core_mass_frac_frame(frame)
    return out


def _compute_morphology_summary(
    *,
    rg_series: dict[int, float],
    aq_series: dict[int, float],
    p2r_series: dict[int, float],
    core_mass_series: dict[int, float],
) -> dict[str, Any]:
    steps = _common_steps(rg_series, aq_series, p2r_series, core_mass_series)
    if not steps:
        return {
            "samples": 0,
            "tail_samples": 0,
        }
    rg = np.asarray([float(rg_series[s]) for s in steps], dtype=np.float64)
    aq = np.asarray([float(aq_series[s]) for s in steps], dtype=np.float64)
    p2r = np.asarray([float(p2r_series[s]) for s in steps], dtype=np.float64)
    core = np.asarray([float(core_mass_series[s]) for s in steps], dtype=np.float64)
    tail_idx = _tail_window_indices(len(steps))

    rg_init = float(rg[0]) if rg.size else None
    aq_init = float(aq[0]) if aq.size else None
    p2r_init = float(p2r[0]) if p2r.size else None
    rg_tail_med = _safe_median(rg[tail_idx]) if tail_idx.size else None
    aq_tail_med = _safe_median(aq[tail_idx]) if tail_idx.size else None
    p2r_tail_med = _safe_median(p2r[tail_idx]) if tail_idx.size else None
    core_tail_med = _safe_median(core[tail_idx]) if tail_idx.size else None

    rg_tail_ratio = None if rg_init in (None, 0.0) or rg_tail_med is None else float(rg_tail_med / (rg_init + EPS))
    aq_tail_ratio = None if aq_init in (None, 0.0) or aq_tail_med is None else float(aq_tail_med / (aq_init + EPS))
    p2r_tail_ratio = None if p2r_init in (None, 0.0) or p2r_tail_med is None else float(p2r_tail_med / (p2r_init + EPS))

    return {
        "samples": int(len(steps)),
        "tail_samples": int(tail_idx.size),
        "steps_first": int(steps[0]),
        "steps_last": int(steps[-1]),
        "metrics_full": {
            "Rg_median": _safe_median(rg),
            "Aq_median": _safe_median(aq),
            "p2r_median": _safe_median(p2r),
            "core_mass_frac_median": _safe_median(core),
        },
        "metrics_tail": {
            "Rg_median": rg_tail_med,
            "Aq_median": aq_tail_med,
            "p2r_median": p2r_tail_med,
            "core_mass_frac_median": core_tail_med,
            "ringness_median": None if core_tail_med is None else float(1.0 - core_tail_med),
        },
        "ratios": {
            "R_tail_over_init": rg_tail_ratio,
            "A_tail_over_init": aq_tail_ratio,
            "p2r_tail_over_init": p2r_tail_ratio,
        },
    }


def _build_rotation_branch_packet(
    *,
    branch_name: str,
    branch_dir: Path,
    rows: list[dict[str, Any]],
    dx_default: float,
) -> dict[str, Any]:
    metadata = _extract_hook_metadata(rows)
    run_summary = _extract_last_stage_row(rows, "run_summary")
    sidecar_path, sidecar_payload = _ensure_rotation_sidecar(
        branch_dir=branch_dir,
        metadata=metadata,
        run_summary=run_summary,
        dx_default=dx_default,
    )
    rot_params = metadata.get("rot_params_resolved")
    if not isinstance(rot_params, dict) and isinstance(sidecar_payload, dict):
        rot_params = sidecar_payload.get("rot_params_resolved")
    rot_params_norm = _normalize_rot_params_for_envelope(rot_params)
    dt_policy = run_summary.get("dt_policy") or (
        sidecar_payload.get("resolved", {}).get("dt_policy") if isinstance(sidecar_payload, dict) else None
    )
    sidecar_resolved = sidecar_payload.get("resolved", {}) if isinstance(sidecar_payload, dict) else {}
    sidecar_seed = sidecar_payload.get("seed_spec", {}) if isinstance(sidecar_payload, dict) else {}
    rot_vortex_json_hash = _normalize_vortex_hash(run_summary.get("rot_vortex_json_hash"))
    if rot_vortex_json_hash is None:
        rot_vortex_json_hash = _normalize_vortex_hash(metadata.get("rot_vortex_json_hash"))
    if rot_vortex_json_hash is None and isinstance(rot_params, dict):
        rot_vortex_json_hash = _normalize_vortex_hash(rot_params.get("rot_vortex_json_hash"))
    if rot_vortex_json_hash is None:
        rot_vortex_json_hash = _normalize_vortex_hash(sidecar_payload.get("rot_vortex_json_hash")) if isinstance(sidecar_payload, dict) else None
    if rot_vortex_json_hash is None:
        rot_vortex_json_hash = _normalize_vortex_hash(sidecar_seed.get("vortex_json_hash"))
    if rot_vortex_json_hash is None:
        rot_vortex_json_hash = _normalize_vortex_hash(sidecar_resolved.get("vortex_json_hash"))

    rot_vortex_json_path = _normalize_identity_path(run_summary.get("rot_vortex_json_path"))
    if rot_vortex_json_path is None:
        rot_vortex_json_path = _normalize_identity_path(metadata.get("rot_vortex_json_path"))
    if rot_vortex_json_path is None and isinstance(rot_params, dict):
        rot_vortex_json_path = _normalize_identity_path(rot_params.get("rot_vortex_json_path"))
    if rot_vortex_json_path is None:
        rot_vortex_json_path = _normalize_identity_path(sidecar_seed.get("vortex_json_path"))

    hash_bundle = {
        "rotation_mode": metadata.get("rotation_mode"),
        "rotation_source": metadata.get("rotation_source"),
        "psi_builder_source": metadata.get("psi_builder_source"),
        "warmup_steps": metadata.get("warmup_steps"),
        "memory_gamma": metadata.get("memory_gamma"),
        "dt_policy": dt_policy,
        "rot_params_resolved": rot_params_norm,
        "rot_vortex_json_hash": rot_vortex_json_hash,
        "rot_vortex_json_path": None if rot_vortex_json_hash is not None else rot_vortex_json_path,
    }
    return {
        "branch": branch_name,
        "rotation_mode": metadata.get("rotation_mode"),
        "rotation_source": metadata.get("rotation_source"),
        "psi_builder_source": metadata.get("psi_builder_source"),
        "warmup_steps": metadata.get("warmup_steps"),
        "memory_gamma": metadata.get("memory_gamma"),
        "dt_policy": dt_policy,
        "rot_params_resolved": rot_params if isinstance(rot_params, dict) else None,
        "rot_params_resolved_norm": rot_params_norm,
        "rot_vortex_json_hash": rot_vortex_json_hash,
        "rot_vortex_json_path": rot_vortex_json_path,
        "rot_outside_domain_l1": _safe_float(run_summary.get("rot_outside_domain_l1_max")),
        "rotation_config_json": str(sidecar_path) if sidecar_path is not None else None,
        "rotation_config_hash": _hash_jsonish(hash_bundle),
        "rotation_config_payload": sidecar_payload,
    }


def _compute_rotation_envelope_guard(
    *,
    packets: dict[str, dict[str, Any]],
    mismatch_allowed: bool,
) -> tuple[bool, list[str], str | None, list[str]]:
    required = ("baseline", "rb", "rb2")
    issues: list[str] = []
    warnings: list[str] = []
    if any(name not in packets for name in required):
        return False, ["missing_branch_packets"], None, warnings
    ref = packets["baseline"]
    rot_mode = ref.get("rotation_mode")
    for name in required[1:]:
        cur = packets[name]
        if cur.get("rotation_mode") != rot_mode:
            issues.append(f"rotation_mode_mismatch:{name}")
    compare_keys = ("rotation_source", "psi_builder_source", "warmup_steps", "memory_gamma", "dt_policy")
    for key in compare_keys:
        ref_val = ref.get(key)
        for name in required[1:]:
            cur_val = packets[name].get(key)
            if cur_val != ref_val:
                issues.append(f"{key}_mismatch:{name}")
    ref_params = ref.get("rot_params_resolved_norm")
    for name in required[1:]:
        cur_params = packets[name].get("rot_params_resolved_norm")
        if not _eq_jsonish(ref_params, cur_params):
            issues.append(f"rot_params_resolved_mismatch:{name}")

    if rot_mode in {"reflexive_J2", "reflexive_J2_memory"}:
        for name in required:
            psi_src = packets[name].get("psi_builder_source")
            if psi_src != "J_RC":
                issues.append(f"psi_builder_source_invalid:{name}")

    for name in required:
        outside = packets[name].get("rot_outside_domain_l1")
        if outside is not None and abs(float(outside)) > 1e-12:
            issues.append(f"rot_outside_domain_l1_nonzero:{name}")

    ref_vortex_hash = _normalize_vortex_hash(ref.get("rot_vortex_json_hash"))
    ref_vortex_path = _normalize_identity_path(ref.get("rot_vortex_json_path"))
    for name in required[1:]:
        cur = packets[name]
        cur_vortex_hash = _normalize_vortex_hash(cur.get("rot_vortex_json_hash"))
        cur_vortex_path = _normalize_identity_path(cur.get("rot_vortex_json_path"))
        identity_used = any(v is not None for v in (ref_vortex_hash, ref_vortex_path, cur_vortex_hash, cur_vortex_path))
        if not identity_used:
            continue
        if ref_vortex_hash is not None and cur_vortex_hash is not None:
            if cur_vortex_hash != ref_vortex_hash:
                issues.append(f"rot_vortex_json_hash_mismatch:{name}")
            continue
        if cur_vortex_path != ref_vortex_path:
            issues.append(f"rot_vortex_json_path_mismatch:{name}")
        else:
            warnings.append(f"rot_vortex_json_hash_missing_fallback_path:{name}")

    ref_hash = ref.get("rotation_config_hash")
    if ref_hash is not None:
        for name in required[1:]:
            cur_hash = packets[name].get("rotation_config_hash")
            if cur_hash is not None and cur_hash != ref_hash:
                issues.append(f"rotation_config_hash_mismatch:{name}")

    issues = sorted(set(issues))
    warnings = sorted(set(warnings))
    clean = len(issues) == 0
    if not clean and not mismatch_allowed:
        return False, issues, None, warnings
    return clean, issues, ref_hash if clean else None, warnings


def _build_homeostat_branch_packet(
    *,
    branch_name: str,
    branch_dir: Path,
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    metadata = _extract_hook_metadata(rows)
    run_summary = _extract_last_stage_row(rows, "run_summary")
    sidecar_path, sidecar_payload = _ensure_homeostat_sidecar(
        branch_dir=branch_dir,
        metadata=metadata,
        run_summary=run_summary,
    )
    homeostat_params = metadata.get("homeostat_params_resolved")
    if not isinstance(homeostat_params, dict) and isinstance(sidecar_payload, dict):
        homeostat_params = sidecar_payload.get("homeostat_params_resolved")
    homeostat_params_norm = _normalize_homeostat_params_for_envelope(homeostat_params)
    homeostat_params_dict = homeostat_params if isinstance(homeostat_params, dict) else {}

    sidecar_resolved = sidecar_payload.get("resolved", {}) if isinstance(sidecar_payload, dict) else {}
    sidecar_provenance = sidecar_payload.get("provenance", {}) if isinstance(sidecar_payload, dict) else {}
    semantics_manifest = _build_homeostat_semantics_manifest(
        metadata=metadata,
        run_summary=run_summary,
        homeostat_params=homeostat_params_dict,
        sidecar_payload=sidecar_payload if isinstance(sidecar_payload, dict) else None,
    )
    missing_semantics_keys = _missing_homeostat_semantics_keys(semantics_manifest)
    dt_policy = run_summary.get("dt_policy") or sidecar_resolved.get("dt_policy")
    dt_hash = run_summary.get("dt_hash") or sidecar_resolved.get("dt_hash")
    mode = (
        metadata.get("homeostat_mode")
        if metadata.get("homeostat_mode") is not None
        else run_summary.get("homeostat_mode")
    )
    source = (
        metadata.get("homeostat_source")
        if metadata.get("homeostat_source") is not None
        else run_summary.get("homeostat_source")
    )
    model_class = (
        metadata.get("model_class")
        if metadata.get("model_class") is not None
        else run_summary.get("model_class")
    )
    has_homeostat_signal = bool(
        (mode is not None)
        or (source is not None)
        or (model_class is not None)
        or isinstance(homeostat_params, dict)
        or isinstance(sidecar_payload, dict)
        or (run_summary.get("homeostat_config_hash") is not None)
    )

    claimed_hash = None
    computed_hash = None
    if isinstance(sidecar_payload, dict):
        claimed_hash = sidecar_payload.get("homeostat_config_hash")
        computed_hash = _hash_jsonish(
            {k: v for k, v in sidecar_payload.items() if k != "homeostat_config_hash"}
        )
    homeostat_config_hash = (
        str(claimed_hash)
        if isinstance(claimed_hash, str) and claimed_hash.strip()
        else computed_hash
    )
    hash_verified = bool(
        isinstance(claimed_hash, str)
        and bool(claimed_hash.strip())
        and claimed_hash == computed_hash
    )

    if homeostat_config_hash is None and has_homeostat_signal:
        hash_bundle = {
            "homeostat_mode": mode,
            "homeostat_source": source,
            "model_class": model_class,
            "dt_policy": dt_policy,
            "dt_hash": dt_hash,
            "homeostat_params_resolved": homeostat_params_norm,
            "homeostat_semantics_manifest": semantics_manifest,
            "A_active_policy_id": (
                run_summary.get("A_active_policy_id")
                or metadata.get("A_active_policy_id")
            ),
            "homeostat_source_scope": (
                run_summary.get("homeostat_source_scope")
                or metadata.get("homeostat_source_scope")
            ),
            "homeostat_uses_post_intervention_source": (
                run_summary.get("homeostat_uses_post_intervention_source")
                if run_summary.get("homeostat_uses_post_intervention_source") is not None
                else metadata.get("homeostat_uses_post_intervention_source")
            ),
        }
        homeostat_config_hash = _hash_jsonish(hash_bundle)

    return {
        "branch": branch_name,
        "homeostat_mode": mode,
        "homeostat_source": source,
        "model_class": model_class,
        "dt_policy": dt_policy,
        "dt_hash": dt_hash,
        "homeostat_params_resolved": homeostat_params if isinstance(homeostat_params, dict) else None,
        "homeostat_params_resolved_norm": homeostat_params_norm,
        "homeostat_semantics_manifest": semantics_manifest,
        "homeostat_semantics_missing_keys": missing_semantics_keys,
        "homeostat_params_hash": (
            metadata.get("homeostat_params_hash")
            if metadata.get("homeostat_params_hash") is not None
            else (sidecar_payload.get("homeostat_params_hash") if isinstance(sidecar_payload, dict) else None)
        ),
        "homeostat_source_scope": (
            run_summary.get("homeostat_source_scope")
            if run_summary.get("homeostat_source_scope") is not None
            else (
                metadata.get("homeostat_source_scope")
                if metadata.get("homeostat_source_scope") is not None
                else sidecar_provenance.get("homeostat_source_scope")
            )
        ),
        "homeostat_allow_post_intervention_source": bool(
            run_summary.get("homeostat_allow_post_intervention_source")
            if run_summary.get("homeostat_allow_post_intervention_source") is not None
            else (
                metadata.get("homeostat_allow_post_intervention_source")
                if metadata.get("homeostat_allow_post_intervention_source") is not None
                else sidecar_provenance.get("allow_post_intervention_source", False)
            )
        ),
        "homeostat_uses_post_intervention_source": bool(
            run_summary.get("homeostat_uses_post_intervention_source")
            if run_summary.get("homeostat_uses_post_intervention_source") is not None
            else (
                metadata.get("homeostat_uses_post_intervention_source")
                if metadata.get("homeostat_uses_post_intervention_source") is not None
                else sidecar_provenance.get("uses_post_intervention_source", False)
            )
        ),
        "homeostat_source_guard_policy_id": (
            run_summary.get("homeostat_source_guard_policy_id")
            if run_summary.get("homeostat_source_guard_policy_id") is not None
            else (
                metadata.get("homeostat_source_guard_policy_id")
                if metadata.get("homeostat_source_guard_policy_id") is not None
                else sidecar_provenance.get("source_guard_policy_id")
            )
        ),
        "homeostat_config_json": str(sidecar_path) if sidecar_path is not None else None,
        "homeostat_config_hash": homeostat_config_hash,
        "homeostat_config_hash_claimed": claimed_hash if isinstance(claimed_hash, str) else None,
        "homeostat_config_hash_computed": computed_hash,
        "homeostat_config_hash_verified": hash_verified,
        "homeostat_config_payload": sidecar_payload,
    }


def _compute_homeostat_envelope_guard(
    *,
    packets: dict[str, dict[str, Any]],
    mismatch_allowed: bool,
) -> tuple[bool, list[str], str | None, list[str]]:
    required = ("baseline", "rb", "rb2")
    issues: list[str] = []
    warnings: list[str] = []
    if any(name not in packets for name in required):
        return False, ["missing_branch_packets"], None, warnings

    present = {
        name: any(
            packets[name].get(k) is not None
            for k in ("homeostat_mode", "homeostat_params_resolved_norm", "homeostat_config_hash")
        )
        for name in required
    }
    if not any(present.values()):
        return True, issues, None, warnings
    if not all(present.values()):
        for name in required:
            if not present[name]:
                issues.append(f"homeostat_missing_branch_packet:{name}")
        if not mismatch_allowed:
            return False, sorted(set(issues)), None, warnings
        return False, sorted(set(issues)), None, warnings

    ref = packets["baseline"]
    for key in ("homeostat_mode", "homeostat_source", "model_class", "dt_policy", "dt_hash"):
        ref_val = ref.get(key)
        for name in ("rb", "rb2"):
            cur_val = packets[name].get(key)
            if cur_val != ref_val:
                issues.append(f"{key}_mismatch:{name}")

    ref_params = ref.get("homeostat_params_resolved_norm")
    for name in ("rb", "rb2"):
        cur_params = packets[name].get("homeostat_params_resolved_norm")
        if not _eq_jsonish(cur_params, ref_params):
            issues.append(f"homeostat_params_resolved_mismatch:{name}")
    ref_semantics = ref.get("homeostat_semantics_manifest")
    for name in ("rb", "rb2"):
        cur_semantics = packets[name].get("homeostat_semantics_manifest")
        if not _eq_jsonish(cur_semantics, ref_semantics):
            issues.append(f"homeostat_semantics_manifest_mismatch:{name}")
    for name in required:
        missing_keys = packets[name].get("homeostat_semantics_missing_keys")
        if isinstance(missing_keys, list):
            for key in missing_keys:
                issues.append(f"homeostat_semantics_missing:{name}:{key}")

    ref_hash = ref.get("homeostat_config_hash")
    if ref_hash is not None:
        for name in ("rb", "rb2"):
            cur_hash = packets[name].get("homeostat_config_hash")
            if cur_hash is not None and cur_hash != ref_hash:
                issues.append(f"homeostat_config_hash_mismatch:{name}")

    for name in required:
        packet = packets[name]
        claimed = packet.get("homeostat_config_hash_claimed")
        computed = packet.get("homeostat_config_hash_computed")
        if claimed is not None and computed is not None and claimed != computed:
            issues.append(f"homeostat_config_hash_claim_mismatch:{name}")

        scope = str(packet.get("homeostat_source_scope") or "")
        uses_post = bool(packet.get("homeostat_uses_post_intervention_source"))
        allow_post = bool(packet.get("homeostat_allow_post_intervention_source"))
        if scope == "rc_only" and uses_post:
            issues.append(f"homeostat_provenance_violation_post_intervention_in_rc_only:{name}")
        if uses_post and not allow_post:
            issues.append(f"homeostat_provenance_violation_post_intervention_not_allowed:{name}")
        if scope == "rc_only" and not allow_post:
            guard = packet.get("homeostat_source_guard_policy_id")
            if guard is None:
                warnings.append(f"homeostat_provenance_guard_policy_id_missing:{name}")

    issues = sorted(set(issues))
    warnings = sorted(set(warnings))
    clean = len(issues) == 0
    if not clean and not mismatch_allowed:
        return False, issues, None, warnings
    return clean, issues, ref_hash if clean else None, warnings


def _compute_rli_series(
    baseline_j: dict[int, np.ndarray],
    rb_j: dict[int, np.ndarray],
    *,
    origin_q_pct: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int | None, float | None]:
    steps = _common_steps(baseline_j, rb_j)
    if not steps:
        empty = np.asarray([], dtype=np.float64)
        return np.asarray([], dtype=np.int64), np.asarray([], dtype=np.int64), empty, empty, empty, None, None
    origin_step = steps[0]
    origin_mask = _top_mask(np.abs(baseline_j[origin_step]), origin_q_pct)
    origin_coverage = float(np.mean(origin_mask.astype(np.float32)))
    rli_base = []
    rli_rb = []
    for step in steps:
        b = np.abs(baseline_j[step])
        r = np.abs(rb_j[step])
        b_all = float(np.sum(b))
        r_all = float(np.sum(r))
        rli_base.append(float(np.sum(b[origin_mask])) / (b_all + EPS))
        rli_rb.append(float(np.sum(r[origin_mask])) / (r_all + EPS))
    rli_base_arr = np.asarray(rli_base, dtype=np.float64)
    rli_rb_arr = np.asarray(rli_rb, dtype=np.float64)
    delta = rli_rb_arr - rli_base_arr
    first = steps[0]
    return (
        np.asarray(steps, dtype=np.int64),
        np.asarray([s - first for s in steps], dtype=np.int64),
        rli_base_arr,
        rli_rb_arr,
        delta,
        int(origin_step),
        origin_coverage,
    )


def _compute_ali_series(
    baseline_j_mag: dict[int, np.ndarray],
    branch_jx: dict[int, np.ndarray],
    branch_jy: dict[int, np.ndarray],
    branch_grad_dx: dict[int, np.ndarray],
    branch_grad_dy: dict[int, np.ndarray],
    *,
    active_q_pct: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    steps = _common_steps(baseline_j_mag, branch_jx, branch_jy, branch_grad_dx, branch_grad_dy)
    if not steps:
        empty_i = np.asarray([], dtype=np.int64)
        empty_f = np.asarray([], dtype=np.float64)
        return empty_i, empty_i, empty_f, empty_f, empty_f, empty_f
    first = steps[0]
    ali_global = []
    ali_active = []
    global_samples: list[np.ndarray] = []
    active_samples: list[np.ndarray] = []
    for step in steps:
        jx = branch_jx[step]
        jy = branch_jy[step]
        gdx = branch_grad_dx[step]
        gdy = branch_grad_dy[step]
        jmag = np.sqrt(jx * jx + jy * jy)
        gmag = np.sqrt(gdx * gdx + gdy * gdy)
        ali_map = np.abs(jx * gdx + jy * gdy) / (jmag * gmag + EPS)
        ali_map = np.nan_to_num(ali_map, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)
        mask = _top_mask(np.abs(baseline_j_mag[step]), active_q_pct)
        ali_global.append(float(np.mean(ali_map)))
        ali_active.append(float(np.mean(ali_map[mask])))
        global_samples.append(ali_map.ravel())
        active_samples.append(ali_map[mask].ravel())
    tau = np.asarray([s - first for s in steps], dtype=np.int64)
    return (
        np.asarray(steps, dtype=np.int64),
        tau,
        np.asarray(ali_global, dtype=np.float64),
        np.asarray(ali_active, dtype=np.float64),
        (np.concatenate(global_samples) if global_samples else np.asarray([], dtype=np.float64)),
        (np.concatenate(active_samples) if active_samples else np.asarray([], dtype=np.float64)),
    )


def _save_lce_plot(out_path: Path, tau: np.ndarray, lce_c: np.ndarray, lce_j: np.ndarray | None, lce_g: np.ndarray | None) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=120)
    if tau.size > 0:
        ax.plot(tau, lce_c, label="LCE_C", linewidth=2.0)
    if lce_j is not None and lce_j.size == tau.size:
        ax.plot(tau, lce_j, label="LCE_J", linewidth=1.7)
    if lce_g is not None and lce_g.size == tau.size:
        ax.plot(tau, lce_g, label="LCE_g", linewidth=1.7)
    ax.set_xlabel("tau (steps)")
    ax.set_ylabel("Normalized divergence")
    ax.set_title("Tier B lagged causal effects")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_ocr_plot(
    out_path: Path,
    tau: np.ndarray,
    ocr_global_base: np.ndarray,
    ocr_global_rb: np.ndarray,
    ocr_active_base: np.ndarray,
    ocr_active_rb: np.ndarray,
) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=120)
    if tau.size:
        ax.plot(tau, ocr_global_base, label="OCR_global baseline", linewidth=1.6)
        ax.plot(tau, ocr_global_rb, label="OCR_global rb", linewidth=1.8)
        ax.plot(tau, ocr_active_base, label="OCR_active baseline", linewidth=1.6, linestyle="--")
        ax.plot(tau, ocr_active_rb, label="OCR_active rb", linewidth=1.8, linestyle="--")
    ax.set_xlabel("tau (steps)")
    ax.set_ylabel("OCR")
    ax.set_title("OCR over time")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_ocr_term_energy_stack(
    out_path: Path,
    tau: np.ndarray,
    t_den_base: np.ndarray,
    t_grad_base: np.ndarray,
    t_id_base: np.ndarray,
    t_rb_base: np.ndarray,
    t_den_rb: np.ndarray,
    t_grad_rb: np.ndarray,
    t_id_rb: np.ndarray,
    t_rb_rb: np.ndarray,
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=120, sharey=True)
    labels = ["T_den_rms", "T_grad_rms", "T_id_rms", "T_rb_rms"]
    colors = ["#64748b", "#0ea5e9", "#22c55e", "#f97316"]
    if tau.size:
        axes[0].stackplot(
            tau,
            t_den_base,
            t_grad_base,
            t_id_base,
            t_rb_base,
            labels=labels,
            colors=colors,
            alpha=0.9,
        )
        axes[1].stackplot(
            tau,
            t_den_rb,
            t_grad_rb,
            t_id_rb,
            t_rb_rb,
            labels=labels,
            colors=colors,
            alpha=0.9,
        )
    axes[0].set_title("Baseline term energy")
    axes[1].set_title("Read-back term energy")
    axes[0].set_xlabel("tau (steps)")
    axes[1].set_xlabel("tau (steps)")
    axes[0].set_ylabel("RMS term magnitude")
    axes[0].grid(alpha=0.2)
    axes[1].grid(alpha=0.2)
    axes[1].legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_frg_beta_plot(out_path: Path, beta1: float, beta2: float, frg1: float | None, frg2: float | None) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=120)
    xs = [beta1, beta2]
    ys = [float(frg1 or 0.0), float(frg2 or 0.0)]
    ax.plot(xs, ys, marker="o", linewidth=1.8)
    ax.set_xscale("log")
    ax.set_xlabel("beta_rb")
    ax.set_ylabel("FRG (median)")
    ax.set_title("FRG(beta) sweep")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_frg_ratio_plot(out_path: Path, ratio: float | None) -> None:
    fig, ax = plt.subplots(figsize=(5.4, 4.2), dpi=120)
    ax.bar(["FRG2/FRG1"], [float(ratio or 0.0)], color="#2563eb")
    ax.set_title("FRG saturation ratio")
    ax.set_ylabel("ratio")
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_rli_plot(out_path: Path, tau: np.ndarray, rli_base: np.ndarray, rli_rb: np.ndarray, delta: np.ndarray) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=120)
    if tau.size:
        axes[0].plot(tau, rli_base, label="RLI baseline", linewidth=1.7)
        axes[0].plot(tau, rli_rb, label="RLI rb", linewidth=1.9)
        axes[0].set_title("RLI(tau)")
        axes[0].set_xlabel("tau (steps)")
        axes[0].set_ylabel("RLI")
        axes[0].grid(alpha=0.25)
        axes[0].legend()

        axes[1].plot(tau, delta, label="DeltaRLI", linewidth=1.9, color="#0f766e")
        axes[1].set_title("DeltaRLI(tau)")
        axes[1].set_xlabel("tau (steps)")
        axes[1].set_ylabel("DeltaRLI")
        axes[1].grid(alpha=0.25)
        axes[1].legend()
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_ali_over_time(
    out_path: Path,
    tau: np.ndarray,
    ali_global_base: np.ndarray,
    ali_active_base: np.ndarray,
    ali_global_rb: np.ndarray,
    ali_active_rb: np.ndarray,
    ali_global_neg: np.ndarray | None = None,
    ali_active_neg: np.ndarray | None = None,
) -> None:
    fig, ax = plt.subplots(figsize=(8.5, 4.6), dpi=120)
    if tau.size:
        ax.plot(tau, ali_global_base, label="ALI global baseline", linewidth=1.5)
        ax.plot(tau, ali_active_base, label="ALI active baseline", linewidth=1.5, linestyle="--")
        ax.plot(tau, ali_global_rb, label="ALI global rb", linewidth=1.8)
        ax.plot(tau, ali_active_rb, label="ALI active rb", linewidth=1.8, linestyle="--")
        if ali_global_neg is not None and ali_active_neg is not None:
            ax.plot(tau, ali_global_neg, label="ALI global neg", linewidth=1.6, color="#7c3aed")
            ax.plot(
                tau,
                ali_active_neg,
                label="ALI active neg",
                linewidth=1.6,
                linestyle="--",
                color="#7c3aed",
            )
    ax.set_xlabel("tau (steps)")
    ax.set_ylabel("ALI")
    ax.set_title("ALI over time")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_ali_hist(
    out_path: Path,
    rb_global_samples: np.ndarray,
    rb_active_samples: np.ndarray,
    neg_global_samples: np.ndarray | None = None,
    neg_active_samples: np.ndarray | None = None,
) -> None:
    fig, ax = plt.subplots(figsize=(7.0, 4.4), dpi=120)
    if rb_global_samples.size:
        ax.hist(rb_global_samples, bins=50, density=True, alpha=0.45, label="rb global")
    if rb_active_samples.size:
        ax.hist(rb_active_samples, bins=50, density=True, alpha=0.45, label="rb active")
    if neg_global_samples is not None and neg_global_samples.size:
        ax.hist(neg_global_samples, bins=50, density=True, alpha=0.35, label="neg global")
    if neg_active_samples is not None and neg_active_samples.size:
        ax.hist(neg_active_samples, bins=50, density=True, alpha=0.35, label="neg active")
    ax.set_xlabel("ALI")
    ax.set_ylabel("density")
    ax.set_title("ALI distribution (masked vs global)")
    ax.grid(alpha=0.2)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_divergence_map(out_path: Path, diff_map: np.ndarray, title: str) -> None:
    fig, ax = plt.subplots(figsize=(6, 4.5), dpi=120)
    im = ax.imshow(diff_map, cmap="magma", origin="lower")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_heatmap_with_mask(
    out_path: Path,
    value_map: np.ndarray,
    title: str,
    mask: np.ndarray | None = None,
) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 4.6), dpi=120)
    im = ax.imshow(value_map, cmap="magma", origin="lower")
    if mask is not None:
        ax.contour(mask.astype(float), levels=[0.5], colors="cyan", linewidths=0.4)
    ax.set_title(title)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_delta_distributions(
    out_path: Path,
    delta_j_map: np.ndarray | None,
    delta_g_map: np.ndarray | None,
    mask: np.ndarray | None,
) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), dpi=120)
    if delta_j_map is not None:
        axes[0].hist(delta_j_map.ravel(), bins=40, alpha=0.6, label="global", density=True)
        if mask is not None:
            axes[0].hist(delta_j_map[mask], bins=40, alpha=0.6, label="mask", density=True)
        axes[0].set_title("DeltaJ distribution")
        axes[0].legend()
    if delta_g_map is not None:
        axes[1].hist(delta_g_map.ravel(), bins=40, alpha=0.6, label="global", density=True)
        if mask is not None:
            axes[1].hist(delta_g_map[mask], bins=40, alpha=0.6, label="mask", density=True)
        axes[1].set_title("DeltaG distribution")
        axes[1].legend()
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_cai_waterfall(out_path: Path, cai: dict[str, float | None]) -> None:
    labels = [
        "DeltaJ_preClamp",
        "DeltaJ_postClamp",
        "DeltaK_raw",
        "DeltaK_reg",
        "DeltaG_preBlend",
        "DeltaG_postBlend",
    ]
    vals = [float(cai.get(k) or 0.0) for k in labels]
    fig, ax = plt.subplots(figsize=(8, 4), dpi=120)
    ax.bar(labels, vals, color="#3b82f6")
    ax.set_ylabel("Counterfactual delta")
    ax.set_title("CAI Stage Deltas")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _save_missing_figure_placeholder(out_path: Path, title: str) -> None:
    fig, ax = plt.subplots(figsize=(6.0, 4.0), dpi=120)
    ax.text(0.5, 0.5, "not available in this run", ha="center", va="center")
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def _load_thresholds(args: argparse.Namespace) -> dict[str, float]:
    thresholds = dict(DEFAULT_THRESHOLDS)
    cfg: dict[str, Any] = {}
    if args.thresholds_json:
        cfg_path = Path(args.thresholds_json)
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        for key, val in cfg.items():
            if key in thresholds and val is not None:
                thresholds[key] = float(val)

    # Compatibility between legacy (FRG_min) and strict (FRG1/FRG2) threshold files.
    if "FRG_min" in cfg:
        if "FRG1_min" not in cfg:
            thresholds["FRG1_min"] = float(cfg["FRG_min"])
        if "FRG2_min" not in cfg:
            thresholds["FRG2_min"] = float(cfg["FRG_min"])
    else:
        if "FRG1_min" in cfg:
            thresholds["FRG_min"] = float(cfg["FRG1_min"])
        elif "FRG2_min" in cfg:
            thresholds["FRG_min"] = float(cfg["FRG2_min"])

    overrides = {
        "OCR_active_min": args.ocr_active_min,
        "FRG_saturation_ratio_min": args.frg_saturation_ratio_min,
        "ALI_redundant_min": args.ali_redundant_min,
        "LCE_auc_min": args.lce_auc_min,
        "DeltaRLI_auc_abs_min": args.delta_rli_auc_abs_min,
        "seed_var_max": args.seed_var_max,
    }
    for key, val in overrides.items():
        if val is not None:
            thresholds[key] = float(val)

    if args.frg_min is not None:
        frg_min = float(args.frg_min)
        thresholds["FRG_min"] = frg_min
        if args.frg1_min is None:
            thresholds["FRG1_min"] = frg_min
        if args.frg2_min is None:
            thresholds["FRG2_min"] = frg_min
    if args.frg1_min is not None:
        thresholds["FRG1_min"] = float(args.frg1_min)
    if args.frg2_min is not None:
        thresholds["FRG2_min"] = float(args.frg2_min)
    return thresholds


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Paper-14 Tier B paired-trajectory lag + core metric diagnostics.")
    parser.add_argument("--sim-script", default="simulations/active/simulation-v16-cuda.py")
    parser.add_argument("--python-bin", default=str(Path("venv/bin/python")))
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--nx", type=int, default=128)
    parser.add_argument("--ny", type=int, default=128)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--storage-mode", default="memory")
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--beta-rb-baseline", type=float, default=0.0, help="Baseline beta for branch 'baseline' (default: 0.0).")
    parser.add_argument("--beta-rb", type=float, default=1.0)
    parser.add_argument("--frg-beta2", type=float, default=None, help="Second beta for FRG2 (default: 2*beta-rb).")
    parser.add_argument("--frg-suite", choices=["A", "B"], default="A", help="FRG suite label for this run (TierB supports only A).")
    parser.add_argument("--beta-star", type=float, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--beta-delta", type=float, default=None, help=argparse.SUPPRESS)
    parser.add_argument("--run-negative-control", action="store_true", help="Run matched-scale lambda negative-control branches.")
    parser.add_argument("--negctrl-lam-scale-per-beta", type=float, default=0.10, help="Lambda scale slope for matched beta sweep.")
    parser.add_argument("--negctrl-lam-scale1", type=float, default=None, help="Explicit lambda scale for control branch 1.")
    parser.add_argument("--negctrl-lam-scale2", type=float, default=None, help="Explicit lambda scale for control branch 2.")
    parser.add_argument("--active-q-pct", type=float, default=5.0)
    parser.add_argument("--rli-origin-q-pct", type=float, default=5.0)
    parser.add_argument("--field-interval", type=int, default=1)
    parser.add_argument("--field-downsample", type=int, default=2)
    parser.add_argument("--run-noise-floor", action="store_true", help="Run a repeated baseline branch and compute FRG noise floor.")
    parser.add_argument(
        "--rotation-mode-mismatch-allowed",
        action="store_true",
        help="Allow rotation envelope mismatches across baseline/rb/rb2 (default: strict disallow).",
    )
    parser.add_argument(
        "--homeostat-mode-mismatch-allowed",
        action="store_true",
        help="Allow homeostat envelope mismatches across baseline/rb/rb2 (default: strict disallow).",
    )
    parser.add_argument("--out-dir", default="outputs/readback-baseline/tierB-smoke")
    parser.add_argument("--sim-extra-args", default="")

    parser.add_argument("--thresholds-json", default="")
    parser.add_argument("--ocr-active-min", type=float, default=None)
    parser.add_argument("--frg-min", type=float, default=None)
    parser.add_argument("--frg1-min", type=float, default=None)
    parser.add_argument("--frg2-min", type=float, default=None)
    parser.add_argument("--frg-saturation-ratio-min", type=float, default=None)
    parser.add_argument("--ali-redundant-min", type=float, default=None)
    parser.add_argument("--lce-auc-min", type=float, default=None)
    parser.add_argument("--delta-rli-auc-abs-min", type=float, default=None)
    parser.add_argument("--seed-var-max", type=float, default=None)
    args = parser.parse_args()

    frg_suite_explicit = "--frg-suite" in sys.argv
    if args.frg_suite == "B":
        parser.error("TierB supports only --frg-suite A. Use experiments/scripts/run_readback_tierC.py for Suite B.")
    if args.beta_star is not None or args.beta_delta is not None:
        parser.error("TierB does not accept operating-point controls (--beta-star/--beta-delta). Use run_readback_tierC.py.")
    if abs(float(args.beta_rb_baseline)) > EPS and (not frg_suite_explicit or args.frg_suite != "A"):
        parser.error("Nonzero --beta-rb-baseline requires explicit '--frg-suite A'.")

    root_dir = Path(__file__).resolve().parent.parent.parent
    args.sim_script = _canonicalize_sim_script(args.sim_script, root_dir)
    out_root = (root_dir / args.out_dir / Path(args.sim_script).stem / f"seed-{args.seed}").resolve()
    baseline_dir = out_root / "baseline"
    rb1_dir = out_root / "rb"
    rb2_dir = out_root / "rb2"
    figures_dir = out_root / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    thresholds = _load_thresholds(args)
    thresholds_source = str(Path(args.thresholds_json).resolve()) if args.thresholds_json else "DEFAULT_THRESHOLDS"
    try:
        beta_rb_baseline, beta_rb_1, beta_rb_2, delta_beta1, delta_beta2 = _resolve_beta_triplet(
            beta_rb_baseline=args.beta_rb_baseline,
            beta_rb_test=args.beta_rb,
            frg_beta2=args.frg_beta2,
        )
    except ValueError as exc:
        parser.error(str(exc))
    baseline_branch_label = _baseline_branch_label(beta_rb_baseline)
    negctrl_scale_1 = (
        float(args.negctrl_lam_scale1)
        if args.negctrl_lam_scale1 is not None
        else (1.0 + float(args.negctrl_lam_scale_per_beta) * beta_rb_1)
    )
    negctrl_scale_2 = (
        float(args.negctrl_lam_scale2)
        if args.negctrl_lam_scale2 is not None
        else (1.0 + float(args.negctrl_lam_scale_per_beta) * beta_rb_2)
    )

    sim_args = [
        "--headless",
        "--headless-steps",
        str(args.steps),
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
        args.storage_mode,
    ]
    extra_args = shlex.split(args.sim_extra_args) if args.sim_extra_args else []
    sim_args.extend(extra_args)

    baseline_paths = _run_branch(
        root_dir=root_dir,
        python_bin=args.python_bin,
        sim_script=args.sim_script,
        sim_args=sim_args,
        beta_rb=beta_rb_baseline,
        negctrl_lam_scale=1.0,
        branch_out_dir=baseline_dir,
        field_interval=args.field_interval,
        field_downsample=args.field_downsample,
    )
    baseline_repeat_dir = out_root / "baseline_repeat"
    baseline_repeat_paths = None
    if args.run_noise_floor:
        baseline_repeat_paths = _run_branch(
            root_dir=root_dir,
            python_bin=args.python_bin,
            sim_script=args.sim_script,
            sim_args=sim_args,
            beta_rb=beta_rb_baseline,
            negctrl_lam_scale=1.0,
            branch_out_dir=baseline_repeat_dir,
            field_interval=args.field_interval,
            field_downsample=args.field_downsample,
        )
    rb1_paths = _run_branch(
        root_dir=root_dir,
        python_bin=args.python_bin,
        sim_script=args.sim_script,
        sim_args=sim_args,
        beta_rb=beta_rb_1,
        negctrl_lam_scale=1.0,
        branch_out_dir=rb1_dir,
        field_interval=args.field_interval,
        field_downsample=args.field_downsample,
    )
    rb2_paths = _run_branch(
        root_dir=root_dir,
        python_bin=args.python_bin,
        sim_script=args.sim_script,
        sim_args=sim_args,
        beta_rb=beta_rb_2,
        negctrl_lam_scale=1.0,
        branch_out_dir=rb2_dir,
        field_interval=args.field_interval,
        field_downsample=args.field_downsample,
    )

    neg1_dir = out_root / "neg1"
    neg2_dir = out_root / "neg2"
    neg1_paths = None
    neg2_paths = None
    if args.run_negative_control:
        neg1_paths = _run_branch(
            root_dir=root_dir,
            python_bin=args.python_bin,
            sim_script=args.sim_script,
            sim_args=sim_args,
            beta_rb=0.0,
            negctrl_lam_scale=negctrl_scale_1,
            branch_out_dir=neg1_dir,
            field_interval=args.field_interval,
            field_downsample=args.field_downsample,
        )
        if abs(negctrl_scale_2 - negctrl_scale_1) <= EPS:
            neg2_paths = neg1_paths
        else:
            neg2_paths = _run_branch(
                root_dir=root_dir,
                python_bin=args.python_bin,
                sim_script=args.sim_script,
                sim_args=sim_args,
                beta_rb=0.0,
                negctrl_lam_scale=negctrl_scale_2,
                branch_out_dir=neg2_dir,
                field_interval=args.field_interval,
                field_downsample=args.field_downsample,
            )

    if "fields" not in baseline_paths or "fields" not in rb1_paths:
        raise RuntimeError("Tier B requires field dumps from baseline and rb branches.")

    base_rows = _read_jsonl(baseline_paths["telemetry"])
    rb1_rows = _read_jsonl(rb1_paths["telemetry"])
    rb2_rows = _read_jsonl(rb2_paths["telemetry"])
    neg1_rows = _read_jsonl(neg1_paths["telemetry"]) if neg1_paths is not None else []

    dt_series_by_branch = {
        "baseline": _load_stage_scalar_series(base_rows, "post_core_pre_closure", "dt"),
        "rb": _load_stage_scalar_series(rb1_rows, "post_core_pre_closure", "dt"),
        "rb2": _load_stage_scalar_series(rb2_rows, "post_core_pre_closure", "dt"),
    }
    dt_sample_count_by_branch = {
        name: int(len(series))
        for name, series in dt_series_by_branch.items()
    }
    dt_step_indices_by_branch = {
        name: sorted(int(step) for step in series.keys())
        for name, series in dt_series_by_branch.items()
    }
    dt_common_sample_count_by_branch = {
        "baseline": int(len(dt_series_by_branch["baseline"])),
        "rb": int(len(_common_steps(dt_series_by_branch["baseline"], dt_series_by_branch["rb"]))),
        "rb2": int(len(_common_steps(dt_series_by_branch["baseline"], dt_series_by_branch["rb2"]))),
    }
    dt_first_divergence_step_by_branch = {
        "baseline": None,
        "rb": _first_scalar_divergence_step(
            dt_series_by_branch["baseline"],
            dt_series_by_branch["rb"],
        ),
        "rb2": _first_scalar_divergence_step(
            dt_series_by_branch["baseline"],
            dt_series_by_branch["rb2"],
        ),
    }
    homeostat_enabled_step_indices_by_branch = {
        "baseline": _extract_enabled_step_indices(base_rows),
        "rb": _extract_enabled_step_indices(rb1_rows),
        "rb2": _extract_enabled_step_indices(rb2_rows),
    }
    homeostat_enabled_step_count_by_branch = {
        name: int(len(indices))
        for name, indices in homeostat_enabled_step_indices_by_branch.items()
    }

    rotation_branch_packets = {
        "baseline": _build_rotation_branch_packet(
            branch_name="baseline",
            branch_dir=baseline_dir,
            rows=base_rows,
            dx_default=float(args.dx),
        ),
        "rb": _build_rotation_branch_packet(
            branch_name="rb",
            branch_dir=rb1_dir,
            rows=rb1_rows,
            dx_default=float(args.dx),
        ),
        "rb2": _build_rotation_branch_packet(
            branch_name="rb2",
            branch_dir=rb2_dir,
            rows=rb2_rows,
            dx_default=float(args.dx),
        ),
    }
    (
        rotation_envelope_clean,
        rotation_envelope_issues,
        rotation_config_hash,
        rotation_envelope_warnings,
    ) = _compute_rotation_envelope_guard(
        packets=rotation_branch_packets,
        mismatch_allowed=bool(args.rotation_mode_mismatch_allowed),
    )
    if (not rotation_envelope_clean) and (not bool(args.rotation_mode_mismatch_allowed)):
        raise RuntimeError(
            "Rotation envelope mismatch across baseline/rb/rb2 under strict policy: "
            + ", ".join(rotation_envelope_issues)
        )
    homeostat_branch_packets = {
        "baseline": _build_homeostat_branch_packet(
            branch_name="baseline",
            branch_dir=baseline_dir,
            rows=base_rows,
        ),
        "rb": _build_homeostat_branch_packet(
            branch_name="rb",
            branch_dir=rb1_dir,
            rows=rb1_rows,
        ),
        "rb2": _build_homeostat_branch_packet(
            branch_name="rb2",
            branch_dir=rb2_dir,
            rows=rb2_rows,
        ),
    }
    (
        homeostat_envelope_clean,
        homeostat_envelope_issues,
        homeostat_config_hash,
        homeostat_envelope_warnings,
    ) = _compute_homeostat_envelope_guard(
        packets=homeostat_branch_packets,
        mismatch_allowed=bool(args.homeostat_mode_mismatch_allowed),
    )
    if (not homeostat_envelope_clean) and (not bool(args.homeostat_mode_mismatch_allowed)):
        raise RuntimeError(
            "Homeostat envelope mismatch across baseline/rb/rb2 under strict policy: "
            + ", ".join(homeostat_envelope_issues)
        )
    frg_envelope_clean = bool(rotation_envelope_clean and homeostat_envelope_clean)

    base_j_pre_rms = _load_stage_scalar_series(base_rows, "post_J_preclamp", "J_rms_pre")
    rb_j_pre_rms = _load_stage_scalar_series(rb1_rows, "post_J_preclamp", "J_rms_pre")
    base_j_post_rms = _load_stage_scalar_series(base_rows, "post_J_postclamp", "J_rms")
    rb_j_post_rms = _load_stage_scalar_series(rb1_rows, "post_J_postclamp", "J_rms")
    base_k_raw_rb = _load_stage_scalar_series(base_rows, "post_K_raw", "T_rb_rms")
    rb_k_raw_rb = _load_stage_scalar_series(rb1_rows, "post_K_raw", "T_rb_rms")
    base_k_reg_det = _load_stage_scalar_series(base_rows, "post_K_regularized", "detK_mean")
    rb_k_reg_det = _load_stage_scalar_series(rb1_rows, "post_K_regularized", "detK_mean")
    base_g_pre_rms = _load_stage_scalar_series(base_rows, "post_g_preblend", "g_new_rms")
    rb_g_pre_rms = _load_stage_scalar_series(rb1_rows, "post_g_preblend", "g_new_rms")
    base_g_post_det = _load_stage_scalar_series(base_rows, "post_g_postblend", "detg_mean")
    rb_g_post_det = _load_stage_scalar_series(rb1_rows, "post_g_postblend", "detg_mean")
    base_l_proxy = _load_stage_scalar_series(base_rows, "post_phi", "L_proxy_scalar")
    rb_l_proxy = _load_stage_scalar_series(rb1_rows, "post_phi", "L_proxy_scalar")

    base_c = _load_stage_series(Path(baseline_paths["fields"]), "post_core_pre_closure__C_field")
    rb1_c = _load_stage_series(Path(rb1_paths["fields"]), "post_core_pre_closure__C_field")
    rb2_c = _load_stage_series(Path(rb2_paths["fields"]), "post_core_pre_closure__C_field") if "fields" in rb2_paths else {}
    neg1_c = _load_stage_series(Path(neg1_paths["fields"]), "post_core_pre_closure__C_field") if neg1_paths is not None else {}
    neg2_c = _load_stage_series(Path(neg2_paths["fields"]), "post_core_pre_closure__C_field") if neg2_paths is not None else {}

    base_rg = _load_stage_scalar_series(base_rows, "post_core_pre_closure", "Rg_C")
    base_aq = _load_stage_scalar_series(base_rows, "post_core_pre_closure", "Aq_C")
    base_p2r = _load_stage_scalar_series(base_rows, "post_core_pre_closure", "p2r_C")
    rb_rg = _load_stage_scalar_series(rb1_rows, "post_core_pre_closure", "Rg_C")
    rb_aq = _load_stage_scalar_series(rb1_rows, "post_core_pre_closure", "Aq_C")
    rb_p2r = _load_stage_scalar_series(rb1_rows, "post_core_pre_closure", "p2r_C")
    rb2_rg = _load_stage_scalar_series(rb2_rows, "post_core_pre_closure", "Rg_C")
    rb2_aq = _load_stage_scalar_series(rb2_rows, "post_core_pre_closure", "Aq_C")
    rb2_p2r = _load_stage_scalar_series(rb2_rows, "post_core_pre_closure", "p2r_C")
    base_core_mass = _compute_core_mass_frac_series(base_c)
    rb_core_mass = _compute_core_mass_frac_series(rb1_c)
    rb2_core_mass = _compute_core_mass_frac_series(rb2_c)
    morphology_by_branch = {
        "baseline": _compute_morphology_summary(
            rg_series=base_rg,
            aq_series=base_aq,
            p2r_series=base_p2r,
            core_mass_series=base_core_mass,
        ),
        "rb": _compute_morphology_summary(
            rg_series=rb_rg,
            aq_series=rb_aq,
            p2r_series=rb_p2r,
            core_mass_series=rb_core_mass,
        ),
        "rb2": _compute_morphology_summary(
            rg_series=rb2_rg,
            aq_series=rb2_aq,
            p2r_series=rb2_p2r,
            core_mass_series=rb2_core_mass,
        ),
    }
    support_q_meta = _extract_hook_metadata(rb1_rows).get("field_support_q")
    steps_c, tau_lce, lce_c = _compute_lce_series(base_c, rb1_c)
    if tau_lce.size == 0:
        raise RuntimeError("No overlapping C_field steps found for Tier B.")

    base_j = _load_stage_series(Path(baseline_paths["fields"]), "post_J_postclamp__J_mag_field")
    rb1_j = _load_stage_series(Path(rb1_paths["fields"]), "post_J_postclamp__J_mag_field")
    rb2_j = _load_stage_series(Path(rb2_paths["fields"]), "post_J_postclamp__J_mag_field") if "fields" in rb2_paths else {}
    baseline_repeat_j = (
        _load_stage_series(Path(baseline_repeat_paths["fields"]), "post_J_postclamp__J_mag_field")
        if baseline_repeat_paths is not None and "fields" in baseline_repeat_paths
        else {}
    )
    neg1_j = _load_stage_series(Path(neg1_paths["fields"]), "post_J_postclamp__J_mag_field") if neg1_paths is not None else {}
    neg2_j = _load_stage_series(Path(neg2_paths["fields"]), "post_J_postclamp__J_mag_field") if neg2_paths is not None else {}

    base_jx = _load_stage_series(Path(baseline_paths["fields"]), "post_J_postclamp__Jx_field")
    base_jy = _load_stage_series(Path(baseline_paths["fields"]), "post_J_postclamp__Jy_field")
    rb1_jx = _load_stage_series(Path(rb1_paths["fields"]), "post_J_postclamp__Jx_field")
    rb1_jy = _load_stage_series(Path(rb1_paths["fields"]), "post_J_postclamp__Jy_field")
    neg1_jx = _load_stage_series(Path(neg1_paths["fields"]), "post_J_postclamp__Jx_field") if neg1_paths is not None else {}
    neg1_jy = _load_stage_series(Path(neg1_paths["fields"]), "post_J_postclamp__Jy_field") if neg1_paths is not None else {}

    base_grad_dx = _load_stage_series(Path(baseline_paths["fields"]), "post_gradC__gradC_dx_field")
    base_grad_dy = _load_stage_series(Path(baseline_paths["fields"]), "post_gradC__gradC_dy_field")
    rb1_grad_dx = _load_stage_series(Path(rb1_paths["fields"]), "post_gradC__gradC_dx_field")
    rb1_grad_dy = _load_stage_series(Path(rb1_paths["fields"]), "post_gradC__gradC_dy_field")
    neg1_grad_dx = _load_stage_series(Path(neg1_paths["fields"]), "post_gradC__gradC_dx_field") if neg1_paths is not None else {}
    neg1_grad_dy = _load_stage_series(Path(neg1_paths["fields"]), "post_gradC__gradC_dy_field") if neg1_paths is not None else {}

    _, tau_j, lce_j = _compute_lce_series(base_j, rb1_j)
    lce_j_use = lce_j if tau_j.size == tau_lce.size and np.all(tau_j == tau_lce) else None

    base_g = _load_stage_series(Path(baseline_paths["fields"]), "post_g_postblend__G_frob_field")
    rb1_g = _load_stage_series(Path(rb1_paths["fields"]), "post_g_postblend__G_frob_field")
    neg1_g = _load_stage_series(Path(neg1_paths["fields"]), "post_g_postblend__G_frob_field") if neg1_paths is not None else {}
    _, tau_g, lce_g = _compute_lce_series(base_g, rb1_g)
    lce_g_use = lce_g if tau_g.size == tau_lce.size and np.all(tau_g == tau_lce) else None

    base_rb_trace = _load_stage_series(Path(baseline_paths["fields"]), "post_K_raw__T_rb_trace_field")
    rb1_rb_trace = _load_stage_series(Path(rb1_paths["fields"]), "post_K_raw__T_rb_trace_field")
    neg1_rb_trace = _load_stage_series(Path(neg1_paths["fields"]), "post_K_raw__T_rb_trace_field") if neg1_paths is not None else {}
    base_grad_trace = _load_stage_series(Path(baseline_paths["fields"]), "post_K_raw__T_grad_trace_field")
    rb1_grad_trace = _load_stage_series(Path(rb1_paths["fields"]), "post_K_raw__T_grad_trace_field")
    neg1_grad_trace = _load_stage_series(Path(neg1_paths["fields"]), "post_K_raw__T_grad_trace_field") if neg1_paths is not None else {}

    base_t_rb = _load_stage_scalar_series(base_rows, "post_K_raw", "T_rb_rms")
    base_t_grad = _load_stage_scalar_series(base_rows, "post_K_raw", "T_grad_rms")
    rb1_t_rb = _load_stage_scalar_series(rb1_rows, "post_K_raw", "T_rb_rms")
    rb1_t_grad = _load_stage_scalar_series(rb1_rows, "post_K_raw", "T_grad_rms")
    rb1_t_rb_cv = _load_stage_scalar_series(rb1_rows, "post_K_raw", "T_rb_cv")
    neg1_t_rb = _load_stage_scalar_series(neg1_rows, "post_K_raw", "T_rb_rms") if neg1_rows else {}
    neg1_t_grad = _load_stage_scalar_series(neg1_rows, "post_K_raw", "T_grad_rms") if neg1_rows else {}
    base_k_steps, base_k_tau, base_t_den, base_t_grad_series, base_t_id, base_t_rb_series = _load_post_k_term_series(base_rows)
    rb_k_steps, rb_k_tau, rb_t_den, rb_t_grad_series, rb_t_id, rb_t_rb_series = _load_post_k_term_series(rb1_rows)

    _, tau_ocr_base, ocr_global_base = _compute_ocr_global_series(base_t_rb, base_t_grad)
    _, tau_ocr_rb, ocr_global_rb = _compute_ocr_global_series(rb1_t_rb, rb1_t_grad)
    _, tau_ocr_active_base, ocr_active_base = _compute_ocr_active_series(
        base_j, base_rb_trace, base_grad_trace, active_q_pct=args.active_q_pct
    )
    _, tau_ocr_active_rb, ocr_active_rb = _compute_ocr_active_series(
        base_j, rb1_rb_trace, rb1_grad_trace, active_q_pct=args.active_q_pct
    )
    tau_ocr_neg = np.asarray([], dtype=np.int64)
    ocr_global_neg = np.asarray([], dtype=np.float64)
    ocr_active_neg = np.asarray([], dtype=np.float64)
    if args.run_negative_control and neg1_paths is not None:
        _, tau_ocr_neg, ocr_global_neg = _compute_ocr_global_series(neg1_t_rb, neg1_t_grad)
        _, _, ocr_active_neg = _compute_ocr_active_series(
            base_j, neg1_rb_trace, neg1_grad_trace, active_q_pct=args.active_q_pct
        )

    _, tau_frg1, frg1_series = _compute_frg_series(base_j, rb1_j, beta_delta=delta_beta1)
    _, tau_frg2, frg2_series = _compute_frg_series(base_j, rb2_j, beta_delta=delta_beta2)
    tau_frg_ratio_stepwise, frg_ratio_stepwise = _compute_ratio_series(tau_frg2, frg2_series, tau_frg1, frg1_series)
    neg_frg1_series = np.asarray([], dtype=np.float64)
    neg_frg2_series = np.asarray([], dtype=np.float64)
    if args.run_negative_control and neg1_paths is not None:
        _, _, neg_frg1_series = _compute_frg_series(base_j, neg1_j, beta_delta=abs(negctrl_scale_1 - 1.0))
        if neg2_paths is not None:
            _, _, neg_frg2_series = _compute_frg_series(base_j, neg2_j, beta_delta=abs(negctrl_scale_2 - 1.0))
    frg1_median = float(np.median(frg1_series)) if frg1_series.size else None
    frg2_median = float(np.median(frg2_series)) if frg2_series.size else None
    _, _, frg_inc_1to2_series = _compute_frg_incremental_series(
        baseline_j=rb1_j,
        branch_j=rb2_j,
        beta_delta=beta_rb_2 - beta_rb_1,
    )
    frg_inc_1to2 = float(np.median(frg_inc_1to2_series)) if frg_inc_1to2_series.size else None
    frg_saturation_ratio = None
    if frg1_median is not None:
        frg_saturation_ratio = float((frg2_median or 0.0) / (frg1_median + EPS))
    frg_ratio_stepwise_median = float(np.median(frg_ratio_stepwise)) if frg_ratio_stepwise.size else None
    neg_frg1_median = float(np.median(neg_frg1_series)) if neg_frg1_series.size else None
    neg_frg2_median = float(np.median(neg_frg2_series)) if neg_frg2_series.size else None
    neg_frg_saturation_ratio = None
    if neg_frg1_median is not None:
        neg_frg_saturation_ratio = float((neg_frg2_median or 0.0) / (neg_frg1_median + EPS))

    _, tau_rli, rli_base, rli_rb, delta_rli, rli_origin_step, rli_origin_coverage = _compute_rli_series(
        base_j, rb1_j, origin_q_pct=args.rli_origin_q_pct
    )
    tau_rli_neg = np.asarray([], dtype=np.int64)
    rli_neg = np.asarray([], dtype=np.float64)
    delta_rli_neg = np.asarray([], dtype=np.float64)
    if args.run_negative_control and neg1_paths is not None:
        _, tau_rli_neg, _, rli_neg, delta_rli_neg, _, _ = _compute_rli_series(
            base_j, neg1_j, origin_q_pct=args.rli_origin_q_pct
        )

    _, tau_mask_ovl_rb_ref, active_mask_overlap_rb_ref = _compute_active_mask_overlap_series(
        base_j, rb1_j, active_q_pct=args.active_q_pct
    )
    _, tau_mask_ovl_rb2_ref, active_mask_overlap_rb2_ref = _compute_active_mask_overlap_series(
        base_j, rb2_j, active_q_pct=args.active_q_pct
    )
    _, tau_mask_ovl_rb2_rb, active_mask_overlap_rb2_rb = _compute_active_mask_overlap_series(
        rb1_j, rb2_j, active_q_pct=args.active_q_pct
    )
    active_mask_overlap_rb_ref_median = float(np.median(active_mask_overlap_rb_ref)) if active_mask_overlap_rb_ref.size else None
    active_mask_overlap_rb2_ref_median = float(np.median(active_mask_overlap_rb2_ref)) if active_mask_overlap_rb2_ref.size else None
    active_mask_overlap_rb2_rb_median = float(np.median(active_mask_overlap_rb2_rb)) if active_mask_overlap_rb2_rb.size else None

    _, tau_frg_noise, frg_noise_series = _compute_frg_noise_series(base_j, baseline_repeat_j)
    frg_noise_median = float(np.median(frg_noise_series)) if frg_noise_series.size else None

    _, tau_ali_base, ali_global_base, ali_active_base, ali_global_samples_base, ali_active_samples_base = _compute_ali_series(
        base_j, base_jx, base_jy, base_grad_dx, base_grad_dy, active_q_pct=args.active_q_pct
    )
    _, tau_ali_rb, ali_global_rb, ali_active_rb, ali_global_samples_rb, ali_active_samples_rb = _compute_ali_series(
        base_j, rb1_jx, rb1_jy, rb1_grad_dx, rb1_grad_dy, active_q_pct=args.active_q_pct
    )
    tau_ali_neg = np.asarray([], dtype=np.int64)
    ali_global_neg = np.asarray([], dtype=np.float64)
    ali_active_neg = np.asarray([], dtype=np.float64)
    ali_global_samples_neg = np.asarray([], dtype=np.float64)
    ali_active_samples_neg = np.asarray([], dtype=np.float64)
    if args.run_negative_control and neg1_paths is not None:
        _, tau_ali_neg, ali_global_neg, ali_active_neg, ali_global_samples_neg, ali_active_samples_neg = _compute_ali_series(
            base_j,
            neg1_jx,
            neg1_jy,
            neg1_grad_dx,
            neg1_grad_dy,
            active_q_pct=args.active_q_pct,
        )

    # Align OCR for plotting
    if (
        tau_ocr_base.size == tau_ocr_rb.size == tau_ocr_active_base.size == tau_ocr_active_rb.size
        and tau_ocr_base.size > 0
        and np.all(tau_ocr_base == tau_ocr_rb)
        and np.all(tau_ocr_base == tau_ocr_active_base)
        and np.all(tau_ocr_base == tau_ocr_active_rb)
    ):
        tau_ocr_plot = tau_ocr_base
    else:
        tau_ocr_plot = np.asarray([], dtype=np.int64)
        ocr_global_base = np.asarray([], dtype=np.float64)
        ocr_global_rb = np.asarray([], dtype=np.float64)
        ocr_active_base = np.asarray([], dtype=np.float64)
        ocr_active_rb = np.asarray([], dtype=np.float64)

    _save_lce_plot(figures_dir / "lce_lag_curves.png", tau_lce, lce_c, lce_j_use, lce_g_use)
    if (
        base_k_steps.size == rb_k_steps.size
        and base_k_steps.size > 0
        and np.all(base_k_steps == rb_k_steps)
    ):
        _save_ocr_term_energy_stack(
            figures_dir / "ocr_term_energy_stack.png",
            base_k_tau,
            base_t_den,
            base_t_grad_series,
            base_t_id,
            base_t_rb_series,
            rb_t_den,
            rb_t_grad_series,
            rb_t_id,
            rb_t_rb_series,
        )
    _save_ocr_plot(
        figures_dir / "ocr_over_time.png",
        tau_ocr_plot,
        ocr_global_base,
        ocr_global_rb,
        ocr_active_base,
        ocr_active_rb,
    )
    _save_frg_beta_plot(figures_dir / "frg_vs_beta.png", beta_rb_1, beta_rb_2, frg1_median, frg2_median)
    _save_frg_ratio_plot(figures_dir / "frg_saturation_ratio.png", frg_saturation_ratio)
    _save_rli_plot(figures_dir / "rli_curves.png", tau_rli, rli_base, rli_rb, delta_rli)
    if (
        tau_ali_base.size == tau_ali_rb.size
        and tau_ali_base.size > 0
        and np.all(tau_ali_base == tau_ali_rb)
    ):
        neg_global_plot = None
        neg_active_plot = None
        if tau_ali_neg.size == tau_ali_base.size and np.all(tau_ali_neg == tau_ali_base):
            neg_global_plot = ali_global_neg
            neg_active_plot = ali_active_neg
        _save_ali_over_time(
            figures_dir / "ali_over_time.png",
            tau_ali_base,
            ali_global_base,
            ali_active_base,
            ali_global_rb,
            ali_active_rb,
            ali_global_neg=neg_global_plot,
            ali_active_neg=neg_active_plot,
        )
    _save_ali_hist(
        figures_dir / "ali_hist.png",
        ali_global_samples_rb,
        ali_active_samples_rb,
        neg_global_samples=ali_global_samples_neg if ali_global_samples_neg.size else None,
        neg_active_samples=ali_active_samples_neg if ali_active_samples_neg.size else None,
    )

    required_exact_figures = [
        "ocr_term_energy_stack.png",
        "ocr_over_time.png",
        "frg_vs_beta.png",
        "frg_saturation_ratio.png",
        "lce_lag_curves.png",
        "rli_curves.png",
        "ali_over_time.png",
        "ali_hist.png",
    ]
    for name in required_exact_figures:
        target = figures_dir / name
        if not target.exists():
            _save_missing_figure_placeholder(target, name)

    for tau_target in (1, 2, 5):
        step_target = int(steps_c[0] + tau_target)
        if step_target in base_c and step_target in rb1_c:
            diff_map = np.abs(rb1_c[step_target] - base_c[step_target]).astype(np.float32)
            _save_divergence_map(
                figures_dir / f"lce_divergence_map_tau{tau_target}.png",
                diff_map,
                f"|C_rb - C_0| at tau={tau_target}",
            )

    tiera_step = _select_common_step(base_j, rb1_j)
    if tiera_step is None and steps_c.size > 0:
        tiera_step = int(steps_c[-1])
    if tiera_step is None:
        tiera_step = 0

    delta_j_map = None
    delta_g_map = None
    active_mask = None
    if tiera_step in base_j and tiera_step in rb1_j:
        delta_j_map = np.abs(rb1_j[tiera_step] - base_j[tiera_step]).astype(np.float32)
        active_mask = _top_mask(np.abs(base_j[tiera_step]), args.active_q_pct)
        _save_heatmap_with_mask(
            figures_dir / f"tierA_deltaJ_heatmap_t{tiera_step}.png",
            delta_j_map,
            f"DeltaJ_map @ step {tiera_step}",
            active_mask,
        )
    else:
        _save_missing_figure_placeholder(
            figures_dir / f"tierA_deltaJ_heatmap_t{tiera_step}.png",
            f"DeltaJ_map @ step {tiera_step}",
        )

    if tiera_step in base_g and tiera_step in rb1_g:
        delta_g_map = np.abs(rb1_g[tiera_step] - base_g[tiera_step]).astype(np.float32)
        _save_heatmap_with_mask(
            figures_dir / f"tierA_deltaG_heatmap_t{tiera_step}.png",
            delta_g_map,
            f"DeltaG_map @ step {tiera_step}",
            active_mask,
        )
    else:
        _save_missing_figure_placeholder(
            figures_dir / f"tierA_deltaG_heatmap_t{tiera_step}.png",
            f"DeltaG_map @ step {tiera_step}",
        )

    _save_delta_distributions(
        figures_dir / f"tierA_delta_distributions_t{tiera_step}.png",
        delta_j_map,
        delta_g_map,
        active_mask,
    )

    delta_j_tiera = _safe_delta(_safe_value(base_j_post_rms, tiera_step), _safe_value(rb_j_post_rms, tiera_step))
    delta_g_tiera = _safe_delta(_safe_value(base_g_pre_rms, tiera_step), _safe_value(rb_g_pre_rms, tiera_step))
    delta_l_tiera = _safe_delta(_safe_value(base_l_proxy, tiera_step), _safe_value(rb_l_proxy, tiera_step))
    cai = {
        "DeltaJ_preClamp": _safe_delta(_safe_value(base_j_pre_rms, tiera_step), _safe_value(rb_j_pre_rms, tiera_step)),
        "DeltaJ_postClamp": _safe_delta(_safe_value(base_j_post_rms, tiera_step), _safe_value(rb_j_post_rms, tiera_step)),
        "DeltaK_raw": _safe_delta(_safe_value(base_k_raw_rb, tiera_step), _safe_value(rb_k_raw_rb, tiera_step)),
        "DeltaK_reg": _safe_delta(_safe_value(base_k_reg_det, tiera_step), _safe_value(rb_k_reg_det, tiera_step)),
        "DeltaG_preBlend": _safe_delta(_safe_value(base_g_pre_rms, tiera_step), _safe_value(rb_g_pre_rms, tiera_step)),
        "DeltaG_postBlend": _safe_delta(_safe_value(base_g_post_det, tiera_step), _safe_value(rb_g_post_det, tiera_step)),
    }
    _save_cai_waterfall(figures_dir / f"cai_waterfall_t{tiera_step}.png", cai)

    ocr_global_median_rb = float(np.median(ocr_global_rb)) if ocr_global_rb.size else None
    ocr_active_median_rb = float(np.median(ocr_active_rb)) if ocr_active_rb.size else None
    ocr_global_median_neg = float(np.median(ocr_global_neg)) if ocr_global_neg.size else None
    ocr_active_median_neg = float(np.median(ocr_active_neg)) if ocr_active_neg.size else None
    delta_rli_mean = float(np.mean(delta_rli)) if delta_rli.size else None
    delta_rli_auc = _safe_auc(tau_rli.astype(np.float64), delta_rli) if tau_rli.size else None
    delta_rli_mean_neg = float(np.mean(delta_rli_neg)) if delta_rli_neg.size else None
    delta_rli_auc_neg = _safe_auc(tau_rli_neg.astype(np.float64), delta_rli_neg) if tau_rli_neg.size else None
    ali_global_median_rb = float(np.median(ali_global_rb)) if ali_global_rb.size else None
    ali_active_median_rb = float(np.median(ali_active_rb)) if ali_active_rb.size else None
    ali_global_median_neg = float(np.median(ali_global_neg)) if ali_global_neg.size else None
    ali_active_median_neg = float(np.median(ali_active_neg)) if ali_active_neg.size else None

    ocr_mask_source = "off" if abs(beta_rb_baseline) <= EPS else "reference"
    rb_run_summary = _extract_last_stage_row(rb1_rows, "run_summary")
    rb_rot_cfl_status = str(rb_run_summary.get("rot_cfl_status") or "ok")
    rb_forcing_like = bool(rb_run_summary.get("forcing_like")) if "forcing_like" in rb_run_summary else False
    rb_rot_saturation_frac = _safe_float(rb_run_summary.get("rot_saturation_frac"))
    rb_rot_saturation_frac_max = _safe_float(rb_run_summary.get("rot_saturation_frac_max"))
    if rb_rot_saturation_frac_max is None:
        rb_rot_saturation_frac_max = 0.10

    flags = {
        "RB_dominated": (
            None if ocr_active_median_rb is None else bool(ocr_active_median_rb < thresholds["OCR_active_min"])
        ),
        "Saturation_clamp": (
            None if frg_saturation_ratio is None else bool(frg_saturation_ratio < thresholds["FRG_saturation_ratio_min"])
        ),
        "Redundant_channel": (
            None
            if ali_active_median_rb is None or frg1_median is None
            else bool(
                ali_active_median_rb >= thresholds["ALI_redundant_min"]
                and frg1_median < thresholds["FRG_min"]
            )
        ),
        "Non_reproducible": None,    # multi-seed variance gate lands in later iterations
        "Closure_dependent": None,   # closure stratification lands in later iterations
        "Negative_control_fail": None,
        "CFL_risk": rb_rot_cfl_status in {"warn", "fail"},
        "FRG_envelope_dirty": not bool(frg_envelope_clean),
    }

    rb_morph = morphology_by_branch.get("rb", {})
    rb_morph_ratios = rb_morph.get("ratios", {}) if isinstance(rb_morph, dict) else {}
    rb_morph_tail = rb_morph.get("metrics_tail", {}) if isinstance(rb_morph, dict) else {}
    r_tail_ratio = _safe_float(rb_morph_ratios.get("R_tail_over_init")) if isinstance(rb_morph_ratios, dict) else None
    a_tail_ratio = _safe_float(rb_morph_ratios.get("A_tail_over_init")) if isinstance(rb_morph_ratios, dict) else None
    p2r_tail_ratio = _safe_float(rb_morph_ratios.get("p2r_tail_over_init")) if isinstance(rb_morph_ratios, dict) else None
    core_tail = _safe_float(rb_morph_tail.get("core_mass_frac_median")) if isinstance(rb_morph_tail, dict) else None
    implosion = False
    if r_tail_ratio is not None and r_tail_ratio < 0.85:
        implosion = True
    if a_tail_ratio is not None and a_tail_ratio < 0.85:
        implosion = True
    if (p2r_tail_ratio is not None and core_tail is not None) and (p2r_tail_ratio > 1.25 and core_tail > 0.70):
        implosion = True
    non_implosion_pass = not implosion
    clamp_dependent = bool(flags["Saturation_clamp"] is True)
    if (rb_rot_saturation_frac is not None) and (rb_rot_saturation_frac_max is not None):
        clamp_dependent = clamp_dependent or bool(rb_rot_saturation_frac > rb_rot_saturation_frac_max)
    cfl_fail = rb_rot_cfl_status == "fail"

    validity_reasons: list[str] = []
    validity_precedence = [
        "CFL_fail",
        "forcing_like",
        "clamp_dependent",
        "implosion",
    ]
    if cfl_fail:
        validity_label = "invalid"
        validity_reason = "CFL_fail"
        validity_reasons.append("CFL-risk")
    elif rb_forcing_like:
        validity_label = "invalid_for_rc_claims"
        validity_reason = "forcing_like"
        validity_reasons.append("forcing-like")
    elif clamp_dependent:
        validity_label = "warning"
        validity_reason = "clamp_dependent"
        validity_reasons.append("clamp-dependent")
    elif implosion:
        validity_label = "phenotype_failure"
        validity_reason = "implosion"
        validity_reasons.append("implosion")
    else:
        validity_label = "valid"
        validity_reason = "pass"
    rationale_labels = {
        "implosion": bool(implosion),
        "forcing_like": bool(rb_forcing_like),
        "CFL_risk": bool(rb_rot_cfl_status in {"warn", "fail"}),
        "CFL_fail": bool(cfl_fail),
        "clamp_dependent": bool(clamp_dependent),
    }
    rationale_ordered = [
        label for label in validity_precedence if rationale_labels.get(label, False)
    ]

    frg_pass = frg1_median is not None and frg1_median >= thresholds["FRG_min"]
    frg1_pass_strict = frg1_median is not None and frg1_median >= thresholds["FRG1_min"]
    frg2_pass_strict = frg2_median is not None and frg2_median >= thresholds["FRG2_min"]
    lce_auc = _safe_auc(tau_lce.astype(np.float64), lce_c)
    lce_pass = lce_auc is not None and lce_auc >= thresholds["LCE_auc_min"]
    ocr_pass_strict = ocr_active_median_rb is not None and ocr_active_median_rb >= thresholds["OCR_active_min"]
    frg_ratio_pass_strict = (
        frg_saturation_ratio is not None and frg_saturation_ratio >= thresholds["FRG_saturation_ratio_min"]
    )
    drli_pass_strict = (
        delta_rli_auc is not None and abs(delta_rli_auc) >= thresholds["DeltaRLI_auc_abs_min"]
    )
    strict_gates = {
        "OCR_active": bool(ocr_pass_strict),
        "FRG1": bool(frg1_pass_strict),
        "FRG2": bool(frg2_pass_strict),
        "FRG_ratio": bool(frg_ratio_pass_strict),
        "LCE_auc": bool(lce_pass),
        "|DeltaRLI_auc|": bool(drli_pass_strict),
    }
    strict_margins = {
        "OCR_active": _margin_ge(ocr_active_median_rb, thresholds["OCR_active_min"]),
        "FRG1": _margin_ge(frg1_median, thresholds["FRG1_min"]),
        "FRG2": _margin_ge(frg2_median, thresholds["FRG2_min"]),
        "FRG_ratio": _margin_ge(frg_saturation_ratio, thresholds["FRG_saturation_ratio_min"]),
        "LCE_auc": _margin_ge(lce_auc, thresholds["LCE_auc_min"]),
        "|DeltaRLI_auc|": _margin_abs_ge(delta_rli_auc, thresholds["DeltaRLI_auc_abs_min"]),
    }
    strict_failed_thresholds = [name for name, ok in strict_gates.items() if not ok]
    paper15_effective = bool(all(strict_gates.values()))
    decision_strict = "Effective" if paper15_effective else "Not-effective"
    negative_control_pass = None
    contrast = None
    if args.run_negative_control and neg1_paths is not None:
        frg_adv = (frg1_median or 0.0) - (neg_frg1_median or 0.0)
        loop_adv = abs(delta_rli_auc or 0.0) - abs(delta_rli_auc_neg or 0.0)
        ali_adv = abs((ali_active_median_rb or 0.0) - (ali_global_median_rb or 0.0)) - abs(
            (ali_active_median_neg or 0.0) - (ali_global_median_neg or 0.0)
        )
        contrast_score = int(frg_adv > 0.0) + int(loop_adv > 0.0) + int(ali_adv > 0.0)
        negative_control_pass = contrast_score >= 2
        flags["Negative_control_fail"] = not negative_control_pass
        contrast = {
            "rb": {
                "OCR_active_median": ocr_active_median_rb,
                "FRG1_median": frg1_median,
                "FRG2_median": frg2_median,
                "FRG_saturation_ratio": frg_saturation_ratio,
                "DeltaRLI_auc": delta_rli_auc,
                "ALI_active_median": ali_active_median_rb,
                "ALI_global_median": ali_global_median_rb,
            },
            "negative_control": {
                "lam_scale1": negctrl_scale_1,
                "lam_scale2": negctrl_scale_2,
                "OCR_active_median": ocr_active_median_neg,
                "FRG1_median": neg_frg1_median,
                "FRG2_median": neg_frg2_median,
                "FRG_saturation_ratio": neg_frg_saturation_ratio,
                "DeltaRLI_auc": delta_rli_auc_neg,
                "ALI_active_median": ali_active_median_neg,
                "ALI_global_median": ali_global_median_neg,
            },
            "advantages": {
                "frg_adv": frg_adv,
                "loop_adv": loop_adv,
                "ali_adv": ali_adv,
                "contrast_score": contrast_score,
            },
            "pass": negative_control_pass,
        }

    if not frg_pass and not lce_pass:
        decision_loose = "Formal-only"
    elif frg_pass and lce_pass and not bool(flags["Saturation_clamp"]) and not bool(flags["Redundant_channel"]):
        decision_loose = "Effective"
    else:
        decision_loose = "Weak-effective"
    if negative_control_pass is False and decision_loose == "Effective":
        decision_loose = "Weak-effective"
    frg_attribution = "beta_only_attributable" if frg_envelope_clean else "non_attributable_rotation_envelope"
    if (not frg_envelope_clean) and decision_loose == "Effective":
        decision_loose = "Weak-effective"

    # Composite score is a ranking heuristic (not a truth predicate).
    tau_rb = 1e-6
    tau_cv = 0.05
    tau_frg = float(thresholds["FRG_min"])
    tau_lce_min = float(thresholds["LCE_auc_min"])
    ocr_lo = 0.01
    ocr_hi = 5.0

    presence = (
        float(np.mean(rb_t_rb_series > tau_rb))
        if rb_t_rb_series.size
        else 0.0
    )
    rb_cv_vals = np.asarray(
        [float(v) for _, v in sorted(rb1_t_rb_cv.items())],
        dtype=np.float64,
    )
    structure = (
        float(np.mean(rb_cv_vals > tau_cv))
        if rb_cv_vals.size
        else 0.0
    )
    dominance = (
        float(np.mean((ocr_global_rb >= ocr_lo) & (ocr_global_rb <= ocr_hi)))
        if ocr_global_rb.size
        else 0.0
    )
    causal_frg = (
        float(np.mean(frg1_series > tau_frg))
        if frg1_series.size
        else 0.0
    )
    causal_lce = (
        float(np.mean(lce_c > tau_lce_min))
        if lce_c.size
        else 0.0
    )
    causal = causal_frg * causal_lce
    readback_score = float(presence * structure * dominance * causal)

    np.savez_compressed(
        out_root / "series.npz",
        steps=steps_c,
        tau=tau_lce,
        LCE_C=lce_c,
        LCE_J=(lce_j_use if lce_j_use is not None else np.asarray([], dtype=np.float64)),
        LCE_g=(lce_g_use if lce_g_use is not None else np.asarray([], dtype=np.float64)),
        LCE_G=(lce_g_use if lce_g_use is not None else np.asarray([], dtype=np.float64)),
        OCR_global_rb=ocr_global_rb,
        OCR_active_rb=ocr_active_rb,
        T_den_baseline=base_t_den,
        T_grad_baseline=base_t_grad_series,
        T_id_baseline=base_t_id,
        T_rb_baseline=base_t_rb_series,
        T_den_rb=rb_t_den,
        T_grad_rb=rb_t_grad_series,
        T_id_rb=rb_t_id,
        T_rb_rb=rb_t_rb_series,
        FRG1=frg1_series,
        FRG2=frg2_series,
        FRG_ratio_stepwise_tau=tau_frg_ratio_stepwise,
        FRG_ratio_stepwise=frg_ratio_stepwise,
        FRG_inc_1to2=frg_inc_1to2_series,
        FRG_noise=frg_noise_series,
        FRG_noise_tau=tau_frg_noise,
        active_mask_overlap_rb_ref=active_mask_overlap_rb_ref,
        active_mask_overlap_rb2_ref=active_mask_overlap_rb2_ref,
        active_mask_overlap_rb2_rb=active_mask_overlap_rb2_rb,
        active_mask_overlap_tau_rb_ref=tau_mask_ovl_rb_ref,
        active_mask_overlap_tau_rb2_ref=tau_mask_ovl_rb2_ref,
        active_mask_overlap_tau_rb2_rb=tau_mask_ovl_rb2_rb,
        FRG1_neg=neg_frg1_series,
        FRG2_neg=neg_frg2_series,
        RLI_baseline=rli_base,
        RLI_rb=rli_rb,
        DeltaRLI=delta_rli,
        RLI_neg=rli_neg,
        DeltaRLI_neg=delta_rli_neg,
        ALI_global_baseline=ali_global_base,
        ALI_active_baseline=ali_active_base,
        ALI_global_rb=ali_global_rb,
        ALI_active_rb=ali_active_rb,
        ALI_global_neg=ali_global_neg,
        ALI_active_neg=ali_active_neg,
    )

    video_path_by_branch = {
        "baseline": (
            str(baseline_paths["animation_mp4"])
            if "animation_mp4" in baseline_paths
            else (str(baseline_paths["animation_gif"]) if "animation_gif" in baseline_paths else None)
        ),
        "rb": (
            str(rb1_paths["animation_mp4"])
            if "animation_mp4" in rb1_paths
            else (str(rb1_paths["animation_gif"]) if "animation_gif" in rb1_paths else None)
        ),
        "rb2": (
            str(rb2_paths["animation_mp4"])
            if "animation_mp4" in rb2_paths
            else (str(rb2_paths["animation_gif"]) if "animation_gif" in rb2_paths else None)
        ),
    }

    scores = {
        "frg_suite": "A",
        "sim_script": args.sim_script,
        "seed": args.seed,
        "steps": args.steps,
        "tierA_snapshot_step": tiera_step,
        "DeltaJ": delta_j_tiera,
        "DeltaG": delta_g_tiera,
        "DeltaL": delta_l_tiera,
        "CAI": cai,
        "beta_rb_baseline": beta_rb_baseline,
        "beta_rb_test": beta_rb_1,
        "beta_rb_frg2": beta_rb_2,
        "delta_beta1": delta_beta1,
        "delta_beta2": delta_beta2,
        "ocr_mask_q": float(args.active_q_pct),
        "ocr_mask_source": ocr_mask_source,
        "baseline_branch_label": baseline_branch_label,
        "frg_envelope_clean": bool(frg_envelope_clean),
        "rotation_envelope_clean": bool(rotation_envelope_clean),
        "homeostat_envelope_clean": bool(homeostat_envelope_clean),
        "frg_attribution": frg_attribution,
        "rotation_mode_mismatch_allowed": bool(args.rotation_mode_mismatch_allowed),
        "homeostat_mode_mismatch_allowed": bool(args.homeostat_mode_mismatch_allowed),
        "rotation_envelope_issues": rotation_envelope_issues,
        "rotation_envelope_warnings": rotation_envelope_warnings,
        "homeostat_envelope_issues": homeostat_envelope_issues,
        "homeostat_envelope_warnings": homeostat_envelope_warnings,
        "rotation_config_hash": rotation_config_hash,
        "homeostat_config_hash": homeostat_config_hash,
        "rotation_config_hash_by_branch": {
            name: packet.get("rotation_config_hash")
            for name, packet in rotation_branch_packets.items()
        },
        "homeostat_config_hash_by_branch": {
            name: packet.get("homeostat_config_hash")
            for name, packet in homeostat_branch_packets.items()
        },
        "rot_vortex_json_hash_by_branch": {
            name: packet.get("rot_vortex_json_hash")
            for name, packet in rotation_branch_packets.items()
        },
        "rot_vortex_json_path_by_branch": {
            name: packet.get("rot_vortex_json_path")
            for name, packet in rotation_branch_packets.items()
        },
        "rotation_mode_by_branch": {
            name: packet.get("rotation_mode")
            for name, packet in rotation_branch_packets.items()
        },
        "homeostat_mode_by_branch": {
            name: packet.get("homeostat_mode")
            for name, packet in homeostat_branch_packets.items()
        },
        "homeostat_source_by_branch": {
            name: packet.get("homeostat_source")
            for name, packet in homeostat_branch_packets.items()
        },
        "rot_params_resolved_by_branch": {
            name: packet.get("rot_params_resolved")
            for name, packet in rotation_branch_packets.items()
        },
        "homeostat_params_resolved_by_branch": {
            name: packet.get("homeostat_params_resolved")
            for name, packet in homeostat_branch_packets.items()
        },
        "homeostat_semantics_manifest_by_branch": {
            name: packet.get("homeostat_semantics_manifest")
            for name, packet in homeostat_branch_packets.items()
        },
        "homeostat_semantics_missing_by_branch": {
            name: packet.get("homeostat_semantics_missing_keys")
            for name, packet in homeostat_branch_packets.items()
        },
        "dt_policy_by_branch": {
            name: packet.get("dt_policy")
            for name, packet in rotation_branch_packets.items()
        },
        "homeostat_dt_policy_by_branch": {
            name: packet.get("dt_policy")
            for name, packet in homeostat_branch_packets.items()
        },
        "homeostat_dt_hash_by_branch": {
            name: packet.get("dt_hash")
            for name, packet in homeostat_branch_packets.items()
        },
        "dt_sample_count_by_branch": dt_sample_count_by_branch,
        "dt_step_indices_by_branch": dt_step_indices_by_branch,
        "dt_common_sample_count_by_branch": dt_common_sample_count_by_branch,
        "dt_first_divergence_step_by_branch": dt_first_divergence_step_by_branch,
        "homeostat_enabled_step_indices_by_branch": homeostat_enabled_step_indices_by_branch,
        "homeostat_enabled_step_count_by_branch": homeostat_enabled_step_count_by_branch,
        "rotation_sidecar_by_branch": {
            name: packet.get("rotation_config_json")
            for name, packet in rotation_branch_packets.items()
        },
        "homeostat_sidecar_by_branch": {
            name: packet.get("homeostat_config_json")
            for name, packet in homeostat_branch_packets.items()
        },
        "video_path_by_branch": video_path_by_branch,
        "FRG1_A": frg1_median,
        "FRG2_A": frg2_median,
        "FRG_ratio_A": frg_saturation_ratio,
        "FRG_ratio_A_stepwise_median": frg_ratio_stepwise_median,
        "FRG_ratio_A_stepwise_count": int(frg_ratio_stepwise.size),
        "FRG_inc_1to2": frg_inc_1to2,
        "OCR_global_A": ocr_global_median_rb,
        "OCR_active_A": ocr_active_median_rb,
        "active_mask_overlap_rb_ref_median": active_mask_overlap_rb_ref_median,
        "active_mask_overlap_rb2_ref_median": active_mask_overlap_rb2_ref_median,
        "active_mask_overlap_rb2_rb_median": active_mask_overlap_rb2_rb_median,
        "active_mask_overlap_samples_rb_ref": int(active_mask_overlap_rb_ref.size),
        "active_mask_overlap_samples_rb2_ref": int(active_mask_overlap_rb2_ref.size),
        "active_mask_overlap_samples_rb2_rb": int(active_mask_overlap_rb2_rb.size),
        "FRG_noise": frg_noise_median,
        "FRG_noise_median": frg_noise_median,
        "FRG_noise_samples": int(frg_noise_series.size),
        "FRG_noise_enabled": bool(args.run_noise_floor),
        "trajectory_length": int(tau_lce.size),
        "OCR_global_median_rb": ocr_global_median_rb,
        "OCR_active_median_rb": ocr_active_median_rb,
        "OCR_global_median_neg": ocr_global_median_neg,
        "OCR_active_median_neg": ocr_active_median_neg,
        "FRG1_median": frg1_median,
        "FRG2_median": frg2_median,
        "FRG_saturation_ratio": frg_saturation_ratio,
        "FRG_saturation_ratio_stepwise_median": frg_ratio_stepwise_median,
        "FRG1_median_neg": neg_frg1_median,
        "FRG2_median_neg": neg_frg2_median,
        "FRG_saturation_ratio_neg": neg_frg_saturation_ratio,
        "RLI_origin_step": rli_origin_step,
        "RLI_origin_coverage": rli_origin_coverage,
        "DeltaRLI_mean": delta_rli_mean,
        "DeltaRLI_auc": delta_rli_auc,
        "DeltaRLI_mean_neg": delta_rli_mean_neg,
        "DeltaRLI_auc_neg": delta_rli_auc_neg,
        "LCE_C_max": float(np.max(lce_c)),
        "LCE_C_auc": lce_auc,
        "LCE_J_max": float(np.max(lce_j_use)) if lce_j_use is not None and lce_j_use.size else None,
        "LCE_J_auc": _safe_auc(tau_lce.astype(np.float64), lce_j_use) if lce_j_use is not None else None,
        "LCE_g_max": float(np.max(lce_g_use)) if lce_g_use is not None and lce_g_use.size else None,
        "LCE_g_auc": _safe_auc(tau_lce.astype(np.float64), lce_g_use) if lce_g_use is not None else None,
        "LCE_G_max": float(np.max(lce_g_use)) if lce_g_use is not None and lce_g_use.size else None,
        "LCE_G_auc": _safe_auc(tau_lce.astype(np.float64), lce_g_use) if lce_g_use is not None else None,
        "ALI_global_median_rb": ali_global_median_rb,
        "ALI_active_median_rb": ali_active_median_rb,
        "ALI_global_median_neg": ali_global_median_neg,
        "ALI_active_median_neg": ali_active_median_neg,
        "negative_control": contrast,
        "negative_control_pass": negative_control_pass,
        "morphology_by_branch": morphology_by_branch,
        "morphology_support_q": _safe_float(support_q_meta),
        "morphology_metric_contract": {
            "Rg": "mass-weighted radius proxy (from post_core_pre_closure::Rg_C)",
            "Aq": "support fraction at fixed support_q policy (from post_core_pre_closure::Aq_C)",
            "p2r": "max(C)/(rms(C)+eps) (from post_core_pre_closure::p2r_C)",
            "core_mass_frac": "COM-centered core mass fraction (computed from C_field frames)",
            "source_file": "simulations/helpers/field_persistence_metrics.py",
            "version_tag": "paper16-v1",
        },
        "non_implosion_pass": bool(non_implosion_pass),
        "implosion_detected": bool(implosion),
        "validity_label": validity_label,
        "validity_reason": validity_reason,
        "validity_precedence": validity_precedence,
        "validity_reasons": validity_reasons,
        "rationale_labels": rationale_labels,
        "rationale_ordered": rationale_ordered,
        "forcing_like": bool(rb_forcing_like),
        "rot_cfl_status_rb": rb_rot_cfl_status,
        "rot_saturation_frac_rb": rb_rot_saturation_frac,
        "rot_saturation_frac_max_rb": rb_rot_saturation_frac_max,
        "readback_score": readback_score,
        "readback_score_components": {
            "presence": presence,
            "structure": structure,
            "dominance": dominance,
            "causal": causal,
            "causal_frg": causal_frg,
            "causal_lce": causal_lce,
            "thresholds": {
                "tau_rb": tau_rb,
                "tau_cv": tau_cv,
                "tau_frg": tau_frg,
                "tau_lce": tau_lce_min,
                "ocr_lo": ocr_lo,
                "ocr_hi": ocr_hi,
            },
        },
        "readback_score_label": "ranking_heuristic_not_truth_predicate",
        "thresholds_source": thresholds_source,
        "thresholds": thresholds,
        "flags": flags,
        # Legacy Tier-B label: kept for backwards compatibility.
        "decision": decision_loose,
        "decision_loose": decision_loose,
        "decision_loose_A": decision_loose,
        "decision_strict": decision_strict,
        "decision_strict_A": decision_strict,
        "paper15_effective": paper15_effective,
        "strict_gates": strict_gates,
        "strict_margins": strict_margins,
        "strict_margin_OCR": strict_margins["OCR_active"],
        "strict_margin_FRG1": strict_margins["FRG1"],
        "strict_margin_FRG2": strict_margins["FRG2"],
        "strict_margin_FRG_ratio": strict_margins["FRG_ratio"],
        "strict_margin_LCE": strict_margins["LCE_auc"],
        "strict_margin_abs_DeltaRLI": strict_margins["|DeltaRLI_auc|"],
        "strict_failed_thresholds": strict_failed_thresholds,
        "artifacts": {
            "baseline_telemetry": str(baseline_paths["telemetry"]),
            "rb_telemetry": str(rb1_paths["telemetry"]),
            "rb2_telemetry": str(rb2_paths["telemetry"]),
            "baseline_repeat_telemetry": str(baseline_repeat_paths["telemetry"]) if baseline_repeat_paths is not None else None,
            "neg1_telemetry": str(neg1_paths["telemetry"]) if neg1_paths is not None else None,
            "neg2_telemetry": str(neg2_paths["telemetry"]) if neg2_paths is not None else None,
            "baseline_rotation_config": rotation_branch_packets["baseline"].get("rotation_config_json"),
            "rb_rotation_config": rotation_branch_packets["rb"].get("rotation_config_json"),
            "rb2_rotation_config": rotation_branch_packets["rb2"].get("rotation_config_json"),
            "baseline_homeostat_config": homeostat_branch_packets["baseline"].get("homeostat_config_json"),
            "rb_homeostat_config": homeostat_branch_packets["rb"].get("homeostat_config_json"),
            "rb2_homeostat_config": homeostat_branch_packets["rb2"].get("homeostat_config_json"),
            "baseline_fields": str(baseline_paths["fields"]),
            "rb_fields": str(rb1_paths["fields"]),
            "rb2_fields": str(rb2_paths["fields"]),
            "baseline_repeat_fields": str(baseline_repeat_paths["fields"]) if baseline_repeat_paths is not None and "fields" in baseline_repeat_paths else None,
            "neg1_fields": str(neg1_paths["fields"]) if neg1_paths is not None else None,
            "neg2_fields": str(neg2_paths["fields"]) if neg2_paths is not None else None,
            "video_path_by_branch": video_path_by_branch,
            "baseline_video": video_path_by_branch["baseline"],
            "rb_video": video_path_by_branch["rb"],
            "rb2_video": video_path_by_branch["rb2"],
            "figures_dir": str(figures_dir),
            "series": str(out_root / "series.npz"),
            "morphology_source": "simulations/helpers/field_persistence_metrics.py",
        },
    }
    (out_root / "scores.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")
    if contrast is not None:
        contrast_path = out_root / "contrast.json"
        contrast_path.write_text(json.dumps(contrast, indent=2), encoding="utf-8")
        contrast_lines = [
            "# Read-back vs Negative-Control Contrast",
            "",
            f"- pass: `{contrast['pass']}`",
            f"- contrast_score: `{contrast['advantages']['contrast_score']}`",
            "",
            "| metric | read-back | negative-control |",
            "|---|---:|---:|",
            f"| OCR_active_median | {contrast['rb']['OCR_active_median']} | {contrast['negative_control']['OCR_active_median']} |",
            f"| FRG1_median | {contrast['rb']['FRG1_median']} | {contrast['negative_control']['FRG1_median']} |",
            f"| FRG2_median | {contrast['rb']['FRG2_median']} | {contrast['negative_control']['FRG2_median']} |",
            f"| DeltaRLI_auc | {contrast['rb']['DeltaRLI_auc']} | {contrast['negative_control']['DeltaRLI_auc']} |",
            f"| ALI_active_median | {contrast['rb']['ALI_active_median']} | {contrast['negative_control']['ALI_active_median']} |",
            "",
            "| advantage | value |",
            "|---|---:|",
            f"| frg_adv | {contrast['advantages']['frg_adv']} |",
            f"| loop_adv | {contrast['advantages']['loop_adv']} |",
            f"| ali_adv | {contrast['advantages']['ali_adv']} |",
            "",
        ]
        (out_root / "contrast.md").write_text("\n".join(contrast_lines), encoding="utf-8")

    report_lines = [
        "# Tier B Lagged + Core Metrics Report",
        "",
        "#### 0) Run metadata",
        f"- sim_script: `{args.sim_script}`",
        f"- seed: `{args.seed}`",
        f"- nx,ny,dx: `{args.nx},{args.ny},{args.dx}`",
        f"- steps: `{args.steps}`",
        f"- snapshot_interval: `{args.snapshot_interval}`",
        "",
        "#### 1) Parameter summary",
        f"- frg_suite: `A`",
        f"- beta_rb baseline/test/frg2: `{beta_rb_baseline} / {beta_rb_1} / {beta_rb_2}`",
        f"- delta_beta1/delta_beta2: `{delta_beta1}` / `{delta_beta2}`",
        f"- baseline/ semantics: `{baseline_branch_label}`",
        f"- ocr_mask_source / ocr_mask_q: `{ocr_mask_source}` / `{args.active_q_pct}`",
        f"- frg_envelope_clean: `{frg_envelope_clean}`",
        f"- rotation_envelope_clean: `{rotation_envelope_clean}`",
        f"- homeostat_envelope_clean: `{homeostat_envelope_clean}`",
        f"- frg_attribution: `{frg_attribution}`",
        f"- rotation_envelope_issues: `{rotation_envelope_issues}`",
        f"- rotation_envelope_warnings: `{rotation_envelope_warnings}`",
        f"- homeostat_envelope_issues: `{homeostat_envelope_issues}`",
        f"- homeostat_envelope_warnings: `{homeostat_envelope_warnings}`",
        f"- homeostat_config_hash: `{homeostat_config_hash}`",
        "- Gate scope: Suite A strict gates (OCR/FRG1/FRG2/FRG_ratio/LCE/|DeltaRLI|).",
        f"- active_q_pct: `{args.active_q_pct}`",
        f"- rli_origin_q_pct: `{args.rli_origin_q_pct}`",
        f"- field_interval: `{args.field_interval}`",
        f"- field_downsample: `{args.field_downsample}`",
        f"- run_noise_floor: `{bool(args.run_noise_floor)}`",
        "",
        "#### 2) Executive summary (1 screen)",
        f"- Decision (legacy / loose): `{decision_loose}`",
        f"- Decision (strict Paper-15): `{decision_strict}`",
        f"- strict_failed_thresholds: `{strict_failed_thresholds}`",
        f"- strict_margins: `{strict_margins}`",
        f"- OCR_active median: `{ocr_active_median_rb}`",
        f"- FRG1/FRG2: `{frg1_median}` / `{frg2_median}`",
        f"- FRG_inc_1to2: `{frg_inc_1to2}`",
        f"- FRG saturation ratio (ratio-of-medians): `{frg_saturation_ratio}`",
        f"- FRG saturation ratio (per-step ratio median): `{frg_ratio_stepwise_median}`",
        f"- Active-mask overlap rb/ref, rb2/ref, rb2/rb (medians): `{active_mask_overlap_rb_ref_median}` / `{active_mask_overlap_rb2_ref_median}` / `{active_mask_overlap_rb2_rb_median}`",
        f"- FRG_noise (same-beta repeat): `{frg_noise_median}` (enabled: `{bool(args.run_noise_floor)}`)",
        f"- LCE_C AUC: `{lce_auc}`",
        f"- DeltaRLI mean/AUC: `{delta_rli_mean}` / `{delta_rli_auc}`",
        f"- ALI global/active medians: `{ali_global_median_rb}` / `{ali_active_median_rb}`",
        f"- CAI bottleneck snapshot step: `{tiera_step}`",
        f"- Negative-control pass: `{negative_control_pass}`",
        f"- readback_score (ranking heuristic): `{readback_score}`",
        f"- validity_label / reason: `{validity_label}` / `{validity_reason}`",
        f"- non_implosion_pass: `{non_implosion_pass}`",
        f"- morphology ratios (rb): `R_tail/R_init={r_tail_ratio}`, `A_tail/A_init={a_tail_ratio}`, `p2r_tail/p2r_init={p2r_tail_ratio}`",
        f"- core_mass_frac_tail_median (rb): `{core_tail}`",
        "",
        "#### 3) Tier A: Counterfactual snapshot results",
        f"- step: `{tiera_step}`",
        f"- DeltaJ: `{delta_j_tiera}`",
        f"- DeltaG: `{delta_g_tiera}`",
        f"- DeltaL: `{delta_l_tiera}`",
        f"- `figures/tierA_deltaJ_heatmap_t{tiera_step}.png`",
        f"- `figures/tierA_deltaG_heatmap_t{tiera_step}.png`",
        f"- `figures/tierA_delta_distributions_t{tiera_step}.png`",
        "",
        "#### 4) OCR: Term dominance over time",
        "- `figures/ocr_term_energy_stack.png`",
        "- `figures/ocr_over_time.png`",
        "",
        "#### 5) FRG: Gain and saturation",
        "- `figures/frg_vs_beta.png`",
        "- `figures/frg_saturation_ratio.png`",
        "- Suite A `FRG_ratio` is a global concavity indicator across the turn-on envelope (`baseline -> rb -> rb2`).",
        "- In this implementation, normalized local linearity would target ratio near `1`; Suite A ratio is not a local operating-point test.",
        "",
        "#### 6) Tier B: Lagged causal effects (experience accumulation)",
        "- `figures/lce_lag_curves.png`",
        "- `figures/lce_divergence_map_tau1.png` (if available)",
        "- `figures/lce_divergence_map_tau2.png` (if available)",
        "- `figures/lce_divergence_map_tau5.png` (if available)",
        "",
        "#### 7) RLI: Return / loop closure",
        "- `figures/rli_curves.png`",
        "",
        "#### 8) CAI: Attenuation bottleneck",
        *(f"- {k}: `{v}`" for k, v in cai.items()),
        f"- `figures/cai_waterfall_t{tiera_step}.png`",
        "",
        "#### 9) ALI: Redundancy / alignment",
        "- `figures/ali_over_time.png`",
        "- `figures/ali_hist.png`",
        "",
        "#### 10) Cross-version fingerprints (when running experiment matrix)",
        "- matrix output is produced by `experiments/scripts/run_readback_matrix.py`.",
        "- for single Tier B runs this section is informational only.",
        "",
        "#### 11) Notes / anomalies (auto + manual)",
        f"- RB_dominated: `{flags['RB_dominated']}`",
        f"- Saturation_clamp: `{flags['Saturation_clamp']}`",
        f"- Redundant_channel: `{flags['Redundant_channel']}`",
        f"- Negative_control_fail: `{flags['Negative_control_fail']}`",
        f"- Non_reproducible: `{flags['Non_reproducible']}`",
        f"- Closure_dependent: `{flags['Closure_dependent']}`",
        f"- rationale_labels: `{rationale_labels}`",
        f"- rationale_ordered: `{rationale_ordered}`",
        "",
        "## Thresholds",
        f"- thresholds_source: `{thresholds_source}`",
        *(f"- {k}: `{v}`" for k, v in thresholds.items()),
        "",
    ]
    (out_root / "report.md").write_text("\n".join(report_lines), encoding="utf-8")

    print(f"[OK] Tier B run complete: {out_root}")
    print(f"[OK] scores.json: {out_root / 'scores.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
