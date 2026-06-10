from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_v19_calibration_sweep as sweep  # noqa: E402


def test_calibration_sweep_builds_deterministic_run_ids() -> None:
    specs = sweep.build_run_specs(
        nx_values=[512, 64, 128, 64],
        seeds=[43, 1, 42, 1],
        dx=0.1,
        steps=40,
    )
    assert [item["run_id"] for item in specs] == [
        "nx064_seed001",
        "nx064_seed042",
        "nx064_seed043",
        "nx128_seed001",
        "nx128_seed042",
        "nx128_seed043",
        "nx512_seed001",
        "nx512_seed042",
        "nx512_seed043",
    ]


def test_calibration_sweep_dry_run_writes_canonical_section3_root(tmp_path: Path) -> None:
    out_root = tmp_path / "outputs" / "v19-calibration-s3"
    cmd = [
        str(ROOT / "venv" / "bin" / "python"),
        str(ROOT / "experiments" / "scripts" / "run_v19_calibration_sweep.py"),
        "--calib-id",
        "contract-smoke",
        "--out-root",
        str(out_root),
    ]
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout
    payload = json.loads(proc.stdout.strip().splitlines()[-1])
    assert payload["status"] == "ok"
    reports_dir = out_root / "contract-smoke" / "reports"
    plan_path = reports_dir / "v19_calibration_run_plan.json"
    index_path = reports_dir / "v19_calibration_run_index.json"
    assert plan_path.exists()
    assert index_path.exists()
    index = json.loads(index_path.read_text(encoding="utf-8"))
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    assert len(index["rows"]) == 9
    assert all(str(row["status"]) == "planned" for row in index["rows"])
    pins = plan.get("contract_pins") or {}
    assert pins.get("guard_schema_version") == "v19_guard_v1"
    assert pins.get("v_guard_quantile_method") == "nearest_rank_kthvalue"
    assert pins.get("metric_reg_policy_id") == "v19_metric_reg_relative_spd_v1"
    assert pins.get("k_reg_policy_id") == "v19_k_reg_relative_spd_v1"
    assert pins.get("v_guard_claim_gate_enabled") is False
    assert pins.get("sim_device") == "cuda"
    assert plan.get("cuda_devices") == ["0"]


def test_calibration_sweep_refuses_reuse_without_opt_in(tmp_path: Path) -> None:
    out_root = tmp_path / "outputs" / "v19-calibration-s3"
    base_cmd = [
        str(ROOT / "venv" / "bin" / "python"),
        str(ROOT / "experiments" / "scripts" / "run_v19_calibration_sweep.py"),
        "--calib-id",
        "reuse-guard",
        "--out-root",
        str(out_root),
    ]
    first = subprocess.run(
        base_cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert first.returncode == 0, first.stdout
    second = subprocess.run(
        base_cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert second.returncode != 0
    assert "--allow-reuse-calib-id" in second.stdout


def test_calibration_sweep_cuda_contract_guard() -> None:
    sweep._assert_cuda_runtime(
        run_id="nx128_seed042",
        run_summary={"sim_device": "cuda"},
        cuda_visible_devices="0",
    )
    try:
        sweep._assert_cuda_runtime(
            run_id="nx128_seed042",
            run_summary={"sim_device": "cpu"},
            cuda_visible_devices="0",
        )
    except RuntimeError as exc:
        assert "did not execute on CUDA" in str(exc)
    else:
        raise AssertionError("Expected CUDA contract guard to fail for non-cuda run_summary")


def test_calibration_sweep_required_native_contract_guard(tmp_path: Path) -> None:
    run_summary = {
        "run_id": "nx128_seed042",
        "seed": 42,
        "nx": 128,
        "ny": 128,
        "dx": 0.1,
        "steps": 40,
        "sim_family": "v19",
        "sim_version": "v19",
        "sim_script_name": "simulation-v19-cuda.py",
        "sim_script_hash": "abc123",
        "sim_device": "cuda",
        "guard_schema_version": "v19_guard_v1",
    }
    try:
        sweep._assert_required_native_contract(
            run_id="nx128_seed042",
            run_summary=run_summary,
            run_summary_path=tmp_path / "run_summary.json",
        )
    except RuntimeError as exc:
        assert "failed required native contract" in str(exc)
    else:
        raise AssertionError("Expected required native contract guard to fail on missing keys")


def test_calibration_sweep_rejects_out_of_range_seed() -> None:
    try:
        sweep.build_run_specs(
            nx_values=[128],
            seeds=[0, (2**32)],
            dx=0.1,
            steps=40,
        )
    except ValueError as exc:
        assert "seed out of supported range" in str(exc)
    else:
        raise AssertionError("Expected out-of-range seed to fail run-spec construction")
