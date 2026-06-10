from __future__ import annotations

import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SIM_V17_PATH = ROOT / "simulations" / "active" / "simulation-v17-cuda.py"
MATRIX_RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_v17_iteration5_matrix.py"
MATRIX_WRAPPER_PATH = ROOT / "experiments" / "scripts" / "run_v17_iteration5_matrix.sh"
P13_P14_COMPARE_PATH = ROOT / "experiments" / "scripts" / "run_v17_iteration5_p13_p14_compare.py"
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"
TIERC_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierC.py"
PRESET_MANIFEST_PATH = (
    ROOT / "experiments" / "scripts" / "manifests" / "homeostat_cli_presets_v1_v2.json"
)
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
SIM_PYTHON = ROOT / "venv" / "bin" / "python"


def _python_bin() -> str:
    return str(SIM_PYTHON) if SIM_PYTHON.exists() else sys.executable


def _load_manifest() -> dict[str, object]:
    return json.loads(PRESET_MANIFEST_PATH.read_text(encoding="utf-8"))


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run_v17_with_args(preset_args: str, *, steps: int = 6) -> tuple[dict[str, object], dict[str, object], Path]:
    cmd = [
        _python_bin(),
        str(SIM_V17_PATH),
        "--headless",
        "--no-vispy",
        "--headless-steps",
        str(steps),
        "--nx",
        "24",
        "--ny",
        "24",
        "--dx",
        "0.1",
        "--seed",
        "1",
        "--snapshot-interval",
        "100",
        "--storage-mode",
        "memory",
        "--closure-mode",
        "off",
        "--nonlocal-mode",
        "off",
        *shlex.split(preset_args),
    ]
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "0"
    env["RC_HOMEOSTAT_VALUE_A_ACTIVE"] = "0.15"
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"simulation-v17 run failed ({proc.returncode})\n{proc.stdout}")

    matches = list(HOOK_STREAM_RE.finditer(proc.stdout))
    if not matches:
        raise AssertionError(f"missing hook_stream path\n{proc.stdout}")
    telemetry_path = Path(matches[-1].group("path").strip())
    if not telemetry_path.is_absolute():
        telemetry_path = (ROOT / telemetry_path).resolve()

    metadata: dict[str, object] | None = None
    run_summary: dict[str, object] | None = None
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                metadata = row
            elif row.get("stage") == "run_summary":
                run_summary = row
    if metadata is None or run_summary is None:
        raise AssertionError("expected metadata + run_summary in telemetry")
    return metadata, run_summary, telemetry_path


def test_iteration5_matrix_runner_and_wrapper_contract() -> None:
    runner = MATRIX_RUNNER_PATH.read_text(encoding="utf-8")
    wrapper = MATRIX_WRAPPER_PATH.read_text(encoding="utf-8")

    assert "run_readback_tierC.py" in runner
    assert "verify_readback_audit_packet.py" in runner
    assert "iteration5_matrix_rows.json" in runner
    assert "iteration5_matrix_rows.tsv" in runner
    assert "matrix_manifest.json" in runner
    assert "homeostat_value_a_active" in runner
    assert "--cases" in runner

    assert "run_v17_iteration5_matrix.py" in wrapper
    assert "CUDA_DEVICES" in wrapper
    assert "PARALLEL_WORKERS" in wrapper
    assert "VERIFY_EACH" in wrapper
    assert "HOMEOSTAT_VALUE_A_ACTIVE" in wrapper


def test_iteration5_p13_p14_compare_runner_contract() -> None:
    text = P13_P14_COMPARE_PATH.read_text(encoding="utf-8")
    assert "extract_field_persistence.py" in text
    assert "classify_field_failure_mode.py" in text
    assert "score_persistence.py" in text
    assert "score_organism_persistence.py" in text
    assert "iteration5_p13_p14_rows.json" in text
    assert "p13_p14_manifest.json" in text


def test_iteration5_preset_manifest_contract() -> None:
    payload = _load_manifest()
    assert payload.get("manifest_id") == "homeostat_cli_presets_v1_v2_sat0p10_seedstrict_v1"

    presets = payload.get("presets")
    assert isinstance(presets, dict)
    for key in (
        "v18_baseline_off",
        "v18_h1_conservative",
        "v18_h2_exploratory_disabled",
        "v17_v2_combined_conservative",
    ):
        assert key in presets

    policy_ids = payload.get("policy_ids")
    assert isinstance(policy_ids, dict)
    assert policy_ids.get("homeostat_validity_precedence_policy_id") == (
        "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    assert policy_ids.get("homeostat_saturation_step_policy_id") == "clamp_delta_action_eps1e-12_v1"

    threshold_manifest = payload.get("threshold_manifest")
    assert isinstance(threshold_manifest, dict)
    assert threshold_manifest.get("saturation_invalid_threshold") == 0.1
    assert threshold_manifest.get("domain_cap_hit_invalid_threshold") == 0.1


def test_v17_homeostat_off_rotation_semantics_are_preserved() -> None:
    presets = _load_manifest()["presets"]
    preset = presets["v18_baseline_off"]
    metadata, run_summary, _ = _run_v17_with_args(
        (
            "--rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com "
            "--rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03 "
            + str(preset["args"])
        )
    )

    assert metadata.get("rotation_mode") == "seed_only"
    assert metadata.get("rotation_source") == "seed_only"
    assert metadata.get("homeostat_mode") == "off"
    assert metadata.get("homeostat_source") == "none"
    assert str(metadata.get("model_class") or "").startswith("rotation_")

    assert run_summary.get("homeostat_enabled_fraction") == 0.0
    assert run_summary.get("homeostat_engaged_fraction") == 0.0


def test_v17_combined_preset_emits_sidecars_and_stable_hashes() -> None:
    presets = _load_manifest()["presets"]
    args = str(presets["v17_v2_combined_conservative"]["args"])

    _, run_summary_a, telemetry_a = _run_v17_with_args(args)
    _, run_summary_b, telemetry_b = _run_v17_with_args(args)

    for key in ("rotation_config_hash", "homeostat_config_hash", "intervention_config_hash"):
        assert isinstance(run_summary_a.get(key), str) and run_summary_a.get(key)
        assert run_summary_a.get(key) == run_summary_b.get(key)

    assert run_summary_a.get("homeostat_mode") == "domain"
    assert run_summary_a.get("homeostat_setpoint_policy") == "VALUE"
    assert float(run_summary_a.get("homeostat_enabled_fraction") or 0.0) >= 0.99

    for telemetry in (telemetry_a, telemetry_b):
        assert telemetry.with_suffix(".homeostat_config.json").exists()
        assert telemetry.with_suffix(".intervention_config.json").exists()
        assert telemetry.with_name("rotation_config.json").exists()


def test_v17_compute_pipeline_order_contract_is_additive_and_pre_domain() -> None:
    src = SIM_V17_PATH.read_text(encoding="utf-8")

    idx_jrc = src.index("Jx_rc = C * (g_xx*v_up + g_xy*v_vp)")
    idx_rot_call = src.index("Jx_rot, Jy_rot, u_rot_x, u_rot_y, rot_meta = _compute_rotation_flux(")
    idx_jtotal_x = src.index("Jx = Jx_rc + Jx_rot")
    idx_jtotal_y = src.index("Jy = Jy_rc + Jy_rot")
    idx_step_core = src.index("C, g_xx, g_xy, g_yy, dt, vu, vv, operator_state = step_core(")
    idx_step_domain = src.index("C, g_xx, g_xy, g_yy, I_cont, I_tensor, n_active, domain_state = step_domain(")

    assert idx_jrc < idx_rot_call < idx_jtotal_x < idx_jtotal_y
    assert src.index("Jx_rc=Jx_rc", idx_rot_call) > idx_rot_call
    assert src.index("Jy_rc=Jy_rc", idx_rot_call) > idx_rot_call
    assert idx_step_core < idx_step_domain


def test_v17_combined_intervention_sidecar_has_canonical_identity_payload() -> None:
    tierb_mod = _load_module(TIERB_PATH, "tierb_hash_mod_v17_intervention_identity")
    presets = _load_manifest()["presets"]
    args = str(presets["v17_v2_combined_conservative"]["args"])

    _, run_summary, telemetry = _run_v17_with_args(args)
    intervention_path = telemetry.with_suffix(".intervention_config.json")
    assert intervention_path.exists(), f"missing intervention sidecar: {intervention_path}"
    payload = json.loads(intervention_path.read_text(encoding="utf-8"))

    assert payload.get("rotation_config_hash") == run_summary.get("rotation_config_hash")
    assert payload.get("homeostat_config_hash") == run_summary.get("homeostat_config_hash")
    assert payload.get("intervention_config_hash") == run_summary.get("intervention_config_hash")
    assert payload.get("dt_policy") == run_summary.get("dt_policy")
    assert payload.get("dt_hash") == run_summary.get("dt_hash")

    semantics = payload.get("homeostat_semantics_manifest")
    assert isinstance(semantics, dict), "missing homeostat_semantics_manifest"
    for key in (
        "homeostat_saturation_step_policy_id",
        "homeostat_validity_precedence_policy_id",
        "low_bandwidth_policy_id",
        "A_active_policy_id",
    ):
        assert semantics.get(key) is not None, f"missing semantics key: {key}"

    claimed_hash = payload.get("intervention_config_hash")
    assert isinstance(claimed_hash, str) and claimed_hash
    canonical_hash = tierb_mod._hash_jsonish(
        {k: v for k, v in payload.items() if k != "intervention_config_hash"}
    )
    assert claimed_hash == canonical_hash


def test_readback_outputs_include_dt_alignment_diagnostic_witness_fields() -> None:
    tierb_src = TIERB_PATH.read_text(encoding="utf-8")
    tierc_src = TIERC_PATH.read_text(encoding="utf-8")
    for key in (
        "dt_sample_count_by_branch",
        "dt_step_indices_by_branch",
        "dt_common_sample_count_by_branch",
        "dt_first_divergence_step_by_branch",
        "homeostat_enabled_step_indices_by_branch",
        "homeostat_enabled_step_count_by_branch",
    ):
        assert key in tierb_src
        assert key in tierc_src


def test_tierb_prefers_per_telemetry_homeostat_sidecar_candidate_order() -> None:
    tierb_src = TIERB_PATH.read_text(encoding="utf-8")
    per_telemetry = 'telemetry_src.with_suffix(".homeostat_config.json")'
    legacy = 'telemetry_src.with_name("homeostat_config.json")'
    assert per_telemetry in tierb_src
    assert legacy in tierb_src
    assert tierb_src.index(per_telemetry) < tierb_src.index(legacy)
