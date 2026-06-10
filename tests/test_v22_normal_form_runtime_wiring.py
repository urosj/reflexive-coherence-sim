from __future__ import annotations

import os
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_v22_runtime_wiring_tokens_present() -> None:
    src = (ROOT / "simulations/active/simulation-v22-cuda.py").read_text(encoding="utf-8")
    required = [
        "--normal-form-witness-enabled",
        "--normal-form-authoritative-fitting-surface",
        "--normal-form-comparison-surface",
        "normal_form_witness_enabled",
        "normal_form_authoritative_fitting_surface",
        "normal_form_authoritative_fitting_surface_policy_id",
        "normal_form_witness_policy_id",
        "RUNTIME_WITNESS_SURFACE",
        "RUNTIME_WITNESS_KIND",
        "V_GUARD_CLAIM_GATE_ENABLED = False",
        "--v-guard-claim-gate-enabled",
        "--v-guard-claim-gate-policy-id",
        "p25_v_guard_claim_gate_explicit_optin_v1",
        "does not change v-guard mechanics or PDE evolution",
        "OPERATOR_TENSOR_TELEMETRY_CONTRACT_ID = \"p28c_operator_tensor_telemetry_contract_v1\"",
        "OPERATOR_TENSOR_TELEMETRY_CONTRACT_VERSION = \"1.0.0\"",
        "OPERATOR_TENSOR_DUMP_ENV = \"RC_READBACK_OPERATOR_TENSOR_DUMP\"",
        "OPERATOR_TENSOR_DUMP_ENABLED = os.environ.get(OPERATOR_TENSOR_DUMP_ENV, \"0\").strip() == \"1\"",
        "p28c_step4_read_only_payloads_flag_gated",
        "def _operator_tensor_payload",
        "K_raw_xx_field=K_raw_xx",
        "g_xx_field=g_xx",
        "OPERATOR_TENSOR_REQUIRED_FIELD_KEYS",
        "operator_tensor_required_fields_emitted",
        "operator_tensor_missing_preferred_tensor_fields",
        "operator_tensor_l4_availability_hint",
        "operator_tensor_runtime_script_hash",
        "operator_tensor_coordinate_convention",
        "operator_tensor_stage_semantics",
        "P29_NATIVE_C_CHECKPOINT_CONTRACT_ID = \"p29c_native_c_checkpoint_contract_v1\"",
        "P29_NATIVE_C_CHECKPOINT_DUMP_ENV = \"RC_P29_NATIVE_C_CHECKPOINT_DUMP\"",
        "P29_NATIVE_C_CHECKPOINT_STEPS_ENV = \"RC_P29_NATIVE_C_CHECKPOINT_STEPS\"",
        "P29_NATIVE_C_CHECKPOINT_ROLES_ENV = \"RC_P29_NATIVE_C_CHECKPOINT_ROLES\"",
        "P29_NATIVE_C_CHECKPOINT_DIR_ENV = \"RC_P29_NATIVE_C_CHECKPOINT_DIR\"",
        "def _parse_p29_native_c_checkpoint_config",
        "p29c_step3_flag_plumbing_no_export",
        "export_enabled_in_this_step",
        "p29_native_c_checkpoint_dump_enabled",
        "p29_native_c_checkpoint_availability_hint",
        "p29_native_c_checkpoint_replay_authority",
        "def _maybe_export_p29_native_c_checkpoint",
        "np.savez_compressed(npz_path, C0=arr.astype(np.float32, copy=False))",
        "\"axis0_semantics\": \"x\"",
        "\"axis1_semantics\": \"y\"",
        "\"runtime_envelope_id\": envelope_id",
        "\"runtime_script_hash\": SIM_SCRIPT_HASH",
        "\"npz_path\": str(npz_path)",
        "def _load_p29_native_c_checkpoint_reload_provenance",
        "P29_NATIVE_C_CHECKPOINT_RELOAD_PROVENANCE = _load_p29_native_c_checkpoint_reload_provenance()",
        "p29_native_c_checkpoint_reload_provenance",
        "\"init_source\": INIT_SOURCE",
        "\"domain_mode\": domain_mode",
        "p29c_step4_read_only_native_C_export_flag_gated",
        "[P29C_CHECKPOINT]",
    ]
    for token in required:
        assert token in src, token


def test_v22_help_exposes_default_off_v_guard_claim_gate_optin() -> None:
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "simulations/active/simulation-v22-cuda.py"),
        "--help",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout
    assert "--v-guard-claim-gate-enabled" in proc.stdout
    assert "Default off" in proc.stdout


def test_phaseb_runtime_parity_recheck_script_help() -> None:
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_phaseb_runtime_parity_readability_recheck.py"),
        "--help",
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout
    assert "runtime parity/readability recheck" in proc.stdout.lower()


def test_p29_native_c_checkpoint_flag_rejects_invalid_value_before_run() -> None:
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "simulations/active/simulation-v22-cuda.py"),
        "--headless",
        "--headless-steps",
        "1",
        "--nx",
        "16",
        "--ny",
        "16",
        "--storage-mode",
        "memory",
        "--snapshot-interval",
        "100",
    ]
    env = os.environ.copy()
    env["RC_P29_NATIVE_C_CHECKPOINT_DUMP"] = "true"
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc.returncode != 0
    assert "RC_P29_NATIVE_C_CHECKPOINT_DUMP must be exactly '1'" in proc.stdout
    assert "[HEADLESS DONE]" not in proc.stdout


def test_p29_native_c_checkpoint_enabled_without_steps_is_non_crashing_metadata_only() -> None:
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "simulations/active/simulation-v22-cuda.py"),
        "--headless",
        "--headless-steps",
        "1",
        "--nx",
        "16",
        "--ny",
        "16",
        "--storage-mode",
        "memory",
        "--snapshot-interval",
        "100",
    ]
    env = os.environ.copy()
    env["RC_P29_NATIVE_C_CHECKPOINT_DUMP"] = "1"
    env.pop("RC_P29_NATIVE_C_CHECKPOINT_STEPS", None)
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout
    assert "[HEADLESS DONE]" in proc.stdout
    assert '"p29_native_c_checkpoint_dump_enabled":true' in proc.stdout
    assert '"p29_native_c_checkpoint_requested_steps":[]' in proc.stdout
    assert '"p29_native_c_checkpoint_export_enabled":false' in proc.stdout
