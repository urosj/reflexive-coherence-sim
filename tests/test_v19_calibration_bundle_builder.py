from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_v19_calibration_bundle as builder  # noqa: E402
import p19_guardrails as guard  # noqa: E402


def _write_run_summary(
    run_dir: Path,
    *,
    run_id: str,
    nx: int,
    seed: int,
    j_mean: float,
    j_p95: float,
    sim_device: str = "cuda",
) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "run_id": run_id,
        "seed": seed,
        "nx": nx,
        "ny": nx,
        "dx": 0.1,
        "steps": 30,
        "sim_family": "v19",
        "sim_version": "v19",
        "sim_script_name": "simulation-v19-cuda.py",
        "sim_script_hash": "abc123",
        "sim_device": sim_device,
        "guard_schema_version": guard.V19_GUARD_SCHEMA_VERSION,
        "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
        "K_reg_policy_id": "v19_k_reg_relative_spd_v1",
        "v_guard_quantile_method": "nearest_rank_kthvalue",
        "J_guard_step_witness_stage": "post_J_guard",
        "v_guard_step_witness_stage": "post_v_guard",
        "metric_reg_step_witness_stage": "post_closure",
        "K_reg_step_witness_stage": "post_closure",
        "J_guard_severity_mean": j_mean,
        "J_guard_severity_p95": j_p95,
        "dt_adv_fallback_fraction": 0.0,
        "C_emergency_fallback_frac": 0.0,
        "v_guard_severity_mean": 0.02,
        "v_guard_severity_p95": 0.04,
    }
    (run_dir / "run_summary.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def test_bundle_integrity_matches_fixed_run_set_and_hashes(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    _write_run_summary(runs_root / "nx064_seed001", run_id="nx064_seed001", nx=64, seed=1, j_mean=0.01, j_p95=0.03)
    _write_run_summary(runs_root / "nx128_seed042", run_id="nx128_seed042", nx=128, seed=42, j_mean=0.02, j_p95=0.04)
    _write_run_summary(runs_root / "nx512_seed043", run_id="nx512_seed043", nx=512, seed=43, j_mean=0.03, j_p95=0.05)

    records = builder.collect_run_records([runs_root])
    bundle = builder.build_bundle(
        records=records,
        bundle_id="v19_claim_calibration_bundle_test_v1",
        policy_id="p19_claim_calibration_policy_test_v1",
        recipe_id="v1_percentile95",
        q_warn=0.95,
        q_invalid=0.99,
    )
    assert guard.validate_v19_calibration_bundle(bundle) == []
    assert builder.validate_bundle_integrity(bundle=bundle, records=records) == []
    assert bundle["n_runs_total"] == 3
    assert bundle["n_runs_used_for_thresholds"] == 3
    assert bundle["n_runs_ignored"] == 0
    assert bundle["device_class"] == "cuda"
    assert bundle["calibration_axes"] == ["fixed_dx_vary_L"]
    assert bundle["calibration_confidence"] == "partial"
    for metric_name, payload in (bundle.get("thresholds") or {}).items():
        assert 0.0 <= float(payload["warn"]) <= 1.0, metric_name
        assert 0.0 <= float(payload["invalid"]) <= 1.0, metric_name
        assert float(payload["warn"]) <= float(payload["invalid"]), metric_name


def test_bundle_integrity_detects_run_summary_hash_drift(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    run_dir = runs_root / "nx064_seed001"
    _write_run_summary(run_dir, run_id="nx064_seed001", nx=64, seed=1, j_mean=0.01, j_p95=0.03)
    records = builder.collect_run_records([runs_root])
    bundle = builder.build_bundle(
        records=records,
        bundle_id="v19_claim_calibration_bundle_test_v1",
        policy_id="p19_claim_calibration_policy_test_v1",
        recipe_id="v1_percentile95",
        q_warn=0.95,
        q_invalid=0.99,
    )
    run_summary = json.loads((run_dir / "run_summary.json").read_text(encoding="utf-8"))
    run_summary["J_guard_severity_mean"] = 0.99
    (run_dir / "run_summary.json").write_text(json.dumps(run_summary, indent=2, sort_keys=True), encoding="utf-8")
    records_after = builder.collect_run_records([runs_root])
    errors = builder.validate_bundle_integrity(bundle=bundle, records=records_after)
    assert any("run_summary_hash mismatch" in item for item in errors)


def test_builder_rejects_missing_required_native_metric(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    run_dir = runs_root / "nx064_seed001"
    _write_run_summary(run_dir, run_id="nx064_seed001", nx=64, seed=1, j_mean=0.01, j_p95=0.03)
    payload = json.loads((run_dir / "run_summary.json").read_text(encoding="utf-8"))
    payload.pop("J_guard_severity_mean", None)
    (run_dir / "run_summary.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    try:
        builder.collect_run_records([runs_root])
    except ValueError as exc:
        assert "J_guard_severity_mean" in str(exc)
        assert "run_id=nx064_seed001" in str(exc)
    else:
        raise AssertionError("collect_run_records must fail on missing required native metric")


def test_builder_output_is_deterministic_for_same_run_set(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    _write_run_summary(runs_root / "run_c", run_id="nx512_seed043", nx=512, seed=43, j_mean=0.03, j_p95=0.05)
    _write_run_summary(runs_root / "run_a", run_id="nx064_seed001", nx=64, seed=1, j_mean=0.01, j_p95=0.03)
    _write_run_summary(runs_root / "run_b", run_id="nx128_seed042", nx=128, seed=42, j_mean=0.02, j_p95=0.04)
    records_a = builder.collect_run_records([runs_root])
    records_b = builder.collect_run_records([runs_root])
    bundle_a = builder.build_bundle(
        records=records_a,
        bundle_id="v19_claim_calibration_bundle_test_v1",
        policy_id="p19_claim_calibration_policy_test_v1",
        recipe_id="v1_percentile95",
        q_warn=0.95,
        q_invalid=0.99,
    )
    bundle_b = builder.build_bundle(
        records=records_b,
        bundle_id="v19_claim_calibration_bundle_test_v1",
        policy_id="p19_claim_calibration_policy_test_v1",
        recipe_id="v1_percentile95",
        q_warn=0.95,
        q_invalid=0.99,
    )
    table_a = builder.build_calibration_table(records_a)
    table_b = builder.build_calibration_table(records_b)
    assert table_a == table_b
    assert guard.calibration_bundle_hash(bundle_a) == guard.calibration_bundle_hash(bundle_b)


def test_builder_refuses_overwrite_without_allow_flag(tmp_path: Path) -> None:
    existing = tmp_path / "bundle.json"
    existing.write_text("{}", encoding="utf-8")
    try:
        builder._assert_bundle_write_allowed(bundle_path=existing, allow_overwrite=False)
    except FileExistsError as exc:
        assert "--allow-overwrite" in str(exc)
    else:
        raise AssertionError("Expected overwrite guard to raise FileExistsError")


def test_suggest_next_bundle_id_advances_existing_versions(tmp_path: Path) -> None:
    golden_dir = tmp_path / "golden"
    golden_dir.mkdir(parents=True, exist_ok=True)
    (golden_dir / "v19_claim_calibration_bundle_v1.json").write_text("{}", encoding="utf-8")
    (golden_dir / "v19_claim_calibration_bundle_v3.json").write_text("{}", encoding="utf-8")
    next_id = builder.suggest_next_bundle_id(golden_dir=golden_dir)
    assert next_id == "v19_claim_calibration_bundle_v4"


def test_builder_rejects_mixed_device_classes_by_default(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    _write_run_summary(
        runs_root / "nx064_seed001",
        run_id="nx064_seed001",
        nx=64,
        seed=1,
        j_mean=0.01,
        j_p95=0.03,
        sim_device="cuda",
    )
    _write_run_summary(
        runs_root / "nx128_seed042",
        run_id="nx128_seed042",
        nx=128,
        seed=42,
        j_mean=0.02,
        j_p95=0.04,
        sim_device="cpu",
    )
    records = builder.collect_run_records([runs_root])
    errors = builder.validate_device_class_contract(records, expected_device_class="cuda", allow_mixed_device_classes=False)
    assert errors
    assert "mixed sim_device classes are not allowed" in "; ".join(errors)


def test_builder_accepts_uniform_expected_device_class(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    _write_run_summary(
        runs_root / "nx064_seed001",
        run_id="nx064_seed001",
        nx=64,
        seed=1,
        j_mean=0.01,
        j_p95=0.03,
        sim_device="cuda",
    )
    _write_run_summary(
        runs_root / "nx128_seed042",
        run_id="nx128_seed042",
        nx=128,
        seed=42,
        j_mean=0.02,
        j_p95=0.04,
        sim_device="cuda",
    )
    records = builder.collect_run_records([runs_root])
    assert builder.validate_device_class_contract(records, expected_device_class="cuda", allow_mixed_device_classes=False) == []


def test_validate_threshold_contract_rejects_non_monotone_thresholds() -> None:
    errors = builder.validate_threshold_contract(
        {
            "J_guard_severity_mean": {
                "warn": 0.8,
                "invalid": 0.2,
                "enabled": True,
            }
        }
    )
    assert errors
    assert "monotonicity violation" in "; ".join(errors)


def test_validate_semantic_pin_contract_detects_mismatch(tmp_path: Path) -> None:
    runs_root = tmp_path / "runs"
    _write_run_summary(
        runs_root / "nx064_seed001",
        run_id="nx064_seed001",
        nx=64,
        seed=1,
        j_mean=0.01,
        j_p95=0.03,
    )
    _write_run_summary(
        runs_root / "nx128_seed042",
        run_id="nx128_seed042",
        nx=128,
        seed=42,
        j_mean=0.02,
        j_p95=0.04,
    )
    payload = json.loads((runs_root / "nx128_seed042" / "run_summary.json").read_text(encoding="utf-8"))
    payload["metric_reg_policy_id"] = "v19_metric_reg_relative_spd_v2_drift"
    (runs_root / "nx128_seed042" / "run_summary.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    records = builder.collect_run_records([runs_root])
    errors, mismatches = builder.validate_semantic_pin_contract(records)
    assert errors
    assert mismatches
    assert any(item.get("key") == "metric_reg_policy_id" for item in mismatches)


def test_infer_calibration_axes_detects_two_axis_coverage() -> None:
    envelopes = [
        {"nx": 64, "ny": 64, "dx": 0.1, "steps": 2000},
        {"nx": 128, "ny": 128, "dx": 0.1, "steps": 2000},
        {"nx": 64, "ny": 64, "dx": 0.2, "steps": 2000},
    ]
    axes, confidence = builder.infer_calibration_axes(envelopes)
    assert set(axes) == {"fixed_dx_vary_L", "fixed_L_vary_dx"}
    assert confidence == "high"
