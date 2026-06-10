from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-v19-cuda.py"
TELEMETRY_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


def _run_smoke_once(base_dir: Path) -> dict[str, object]:
    if base_dir.exists():
        shutil.rmtree(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(base_dir.resolve())
    proc = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--headless",
            "--no-vispy",
            "--headless-steps",
            "3",
            "--nx",
            "64",
            "--ny",
            "64",
            "--snapshot-interval",
            "100",
            "--storage-mode",
            "memory",
            "--seed",
            "1",
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout
    match = TELEMETRY_RE.search(proc.stdout)
    assert match is not None, proc.stdout
    telemetry_path = Path(match.group("path").strip())
    if not telemetry_path.is_absolute():
        telemetry_path = (ROOT / telemetry_path).resolve()
    rows = [
        json.loads(line)
        for line in telemetry_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    run_summary = {}
    for row in rows:
        if isinstance(row, dict) and row.get("stage") == "run_summary":
            run_summary = row
    assert isinstance(run_summary, dict) and run_summary
    return run_summary


def _determinism_subset(run_summary: dict[str, object]) -> dict[str, object]:
    keys = (
        "guard_schema_version",
        "v_guard_mode",
        "v_guard_quantile_q",
        "v_guard_quantile_method",
        "v_guard_reference_stat",
        "v_guard_stage",
        "v_guard_radius_floor",
        "v_guard_radius_mean",
        "v_guard_radius_p95",
        "v_guard_floor_active_frac",
        "v_guard_scale_mean",
        "v_guard_scale_p95",
        "v_guard_severity_mean",
        "v_guard_severity_p95",
        "v_guard_nonfinite_input_frac_mean",
        "v_guard_nonfinite_input_frac_p95",
        "metric_reg_mode",
        "metric_detg_ref_method",
        "metric_detg_ref_quantile",
        "metric_reg_severity_mean",
        "metric_reg_severity_p95",
        "metric_reg_severity_step_mean",
        "metric_reg_severity_step_p95",
        "K_reg_mode",
        "K_reg_severity_mean",
        "K_reg_severity_p95",
        "K_reg_severity_step_mean",
        "K_reg_severity_step_p95",
        "homeostat_sat_severity_mean",
        "homeostat_sat_severity_p95",
        "domain_scale_cap_severity_mean",
        "I_cap_severity_mean",
        "I_birth_gate_pressure_mean",
        "C_primary_upper_cap_mode",
        "C_primary_upper_clip_applied_frac",
    )
    return {key: run_summary.get(key) for key in keys}


def test_v19_velocity_guard_quantile_is_deterministic_for_fixed_seed() -> None:
    run_a = _run_smoke_once(ROOT / "outputs" / "v19-section1-determinism-smoke" / "run-a")
    run_b = _run_smoke_once(ROOT / "outputs" / "v19-section1-determinism-smoke" / "run-b")

    subset_a = _determinism_subset(run_a)
    subset_b = _determinism_subset(run_b)
    assert subset_a == subset_b

    digest_a = hashlib.sha256(
        json.dumps(subset_a, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    ).hexdigest()
    digest_b = hashlib.sha256(
        json.dumps(subset_b, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    ).hexdigest()
    assert digest_a == digest_b

    assert subset_a["v_guard_quantile_method"] == "nearest_rank_kthvalue"
    assert subset_a["v_guard_reference_stat"] == "p95(|v|)"
    assert subset_a["v_guard_stage"] == "post_phi_gradient_pre_J_transport"
    assert float(subset_a["v_guard_radius_p95"]) >= float(subset_a["v_guard_radius_floor"])
    assert subset_a["metric_detg_ref_method"] == "nearest_rank_quantile_finite_fill0"
    assert subset_a["C_primary_upper_cap_mode"] == "nonneg_only_primary"
