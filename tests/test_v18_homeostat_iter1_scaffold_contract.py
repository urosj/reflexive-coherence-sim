from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
SIM_V16_PATH = ROOT / "simulations" / "active" / "simulation-v16-cuda.py"
SIM_V18_PATH = ROOT / "simulations" / "active" / "simulation-v18-cuda.py"
BASELINE_SCRIPT_PATH = ROOT / "experiments" / "scripts" / "run_v18_iter1_baselines.sh"
PARITY_UTIL_PATH = ROOT / "experiments" / "scripts" / "homeostat_iter1_parity.py"
ITER2_HARNESS_SCRIPT_PATH = ROOT / "experiments" / "scripts" / "run_v18_iter2_imploder_harness.sh"
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"
SIM_PYTHON = ROOT / "venv" / "bin" / "python"
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


def _python_bin() -> str:
    return str(SIM_PYTHON) if SIM_PYTHON.exists() else sys.executable


def _parse_args_fn_or_skip() -> ast.FunctionDef:
    if not SIM_V18_PATH.exists():
        pytest.skip("simulation-v18-cuda.py not present yet")
    tree = ast.parse(SIM_V18_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "_parse_args":
            return node
    raise AssertionError("Expected _parse_args() in simulation-v18-cuda.py")


def _add_argument_calls(parse_fn: ast.FunctionDef) -> dict[str, ast.Call]:
    out: dict[str, ast.Call] = {}
    for node in ast.walk(parse_fn):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute) or node.func.attr != "add_argument":
            continue
        if not node.args:
            continue
        first = node.args[0]
        if not isinstance(first, ast.Constant) or not isinstance(first.value, str):
            continue
        flag = first.value
        if flag.startswith("--"):
            out[flag] = node
    return out


def _kw_constant(call: ast.Call, key: str):
    for kw in call.keywords:
        if kw.arg != key:
            continue
        val = kw.value
        if isinstance(val, ast.Constant):
            return val.value
        if isinstance(val, (ast.List, ast.Tuple)):
            out = []
            for elt in val.elts:
                if isinstance(elt, ast.Constant):
                    out.append(elt.value)
            return out
    return None


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run_sim(sim_path: Path, *, steps: int, extra_args: list[str] | None = None) -> tuple[dict[str, object], Path, str]:
    if not sim_path.exists():
        raise AssertionError(f"Missing simulation script: {sim_path}")
    args = extra_args or []
    cmd = [
        _python_bin(),
        str(sim_path),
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
        "--domain-mode",
        "fixed",
        *args,
    ]
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_FIELD_DUMP"] = "0"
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
        raise AssertionError(f"Run failed ({proc.returncode}). Output:\n{proc.stdout}")

    match = list(HOOK_STREAM_RE.finditer(proc.stdout))
    if not match:
        raise AssertionError(f"No hook_stream path in output:\n{proc.stdout}")
    telemetry_path = Path(match[-1].group("path").strip())
    if not telemetry_path.is_absolute():
        telemetry_path = (ROOT / telemetry_path).resolve()
    if not telemetry_path.exists():
        raise AssertionError(f"Missing telemetry file: {telemetry_path}")

    metadata: dict[str, object] | None = None
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                metadata = row
                break
    if metadata is None:
        raise AssertionError("No hook_stream_metadata row found")
    return metadata, telemetry_path, proc.stdout


def _load_telemetry_rows(path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                continue
            rows.append(row)
    return rows


def test_v18_lane_and_baseline_freeze_script_exist() -> None:
    assert SIM_V18_PATH.exists(), "Missing simulation-v18-cuda.py"
    assert BASELINE_SCRIPT_PATH.exists(), "Missing run_v18_iter1_baselines.sh"
    assert PARITY_UTIL_PATH.exists(), "Missing homeostat_iter1_parity.py"
    assert ITER2_HARNESS_SCRIPT_PATH.exists(), "Missing run_v18_iter2_imploder_harness.sh"


def test_v18_homeostat_cli_surface_contract() -> None:
    parse_fn = _parse_args_fn_or_skip()
    calls = _add_argument_calls(parse_fn)

    required_flags = {
        "--homeostat-mode",
        "--homeostat-target",
        "--homeostat-setpoint",
        "--homeostat-gain",
        "--homeostat-cap",
        "--homeostat-ema-gamma",
        "--homeostat-source-shape",
        "--homeostat-source-cap",
        "--homeostat-source-balance",
    }
    missing = sorted(required_flags - set(calls.keys()))
    assert not missing, f"Missing v18 homeostat CLI flags: {missing}"

    mode_choices = set(_kw_constant(calls["--homeostat-mode"], "choices") or [])
    assert mode_choices == {"off", "domain", "balanced", "domain_plus_balanced"}
    assert _kw_constant(calls["--homeostat-mode"], "default") == "off"

    target_choices = set(_kw_constant(calls["--homeostat-target"], "choices") or [])
    assert target_choices == {"A_active", "Rg", "core_mass_frac"}
    assert _kw_constant(calls["--homeostat-target"], "default") == "A_active"

    setpoint_choices = set(_kw_constant(calls["--homeostat-setpoint"], "choices") or [])
    assert setpoint_choices == {"init", "EMA", "VALUE"}
    assert _kw_constant(calls["--homeostat-setpoint"], "default") == "init"


def test_v18_metadata_fields_are_wired_in_telemetry_and_snapshot_meta() -> None:
    text = SIM_V18_PATH.read_text(encoding="utf-8")
    for key in (
        '"model_class": MODEL_CLASS',
        '"homeostat_mode": HOMEOSTAT_MODE',
        '"homeostat_source": HOMEOSTAT_SOURCE',
        '"homeostat_params_resolved": HOMEOSTAT_PARAMS_RESOLVED',
        '"homeostat_params_canonicalization": HOMEOSTAT_PARAMS_CANONICALIZATION',
        "'model_class': MODEL_CLASS",
        "'homeostat_mode': HOMEOSTAT_MODE",
        "'homeostat_source': HOMEOSTAT_SOURCE",
        "'homeostat_params_resolved': HOMEOSTAT_PARAMS_RESOLVED",
        "'homeostat_params_canonicalization': HOMEOSTAT_PARAMS_CANONICALIZATION",
    ):
        assert key in text


def test_v18_runtime_metadata_includes_required_homeostat_keys() -> None:
    metadata, _, _ = _run_sim(
        SIM_V18_PATH,
        steps=4,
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
            "0.05",
            "--homeostat-source-shape",
            "mask_high",
            "--homeostat-source-cap",
            "0.0",
            "--homeostat-source-balance",
            "global",
        ],
    )
    assert metadata.get("model_class") == "rc_v16"
    assert metadata.get("homeostat_mode") == "off"
    assert metadata.get("homeostat_source") == "none"
    resolved = metadata.get("homeostat_params_resolved")
    assert isinstance(resolved, dict)
    assert resolved.get("homeostat_mode") == "off"
    assert resolved.get("homeostat_target") == "A_active"
    assert resolved.get("homeostat_setpoint") == "init"
    assert resolved.get("homeostat_saturation_invalid_threshold") == 0.1
    assert resolved.get("homeostat_saturation_step_policy_id") == "clamp_delta_action_eps1e-12_v1"
    assert (
        resolved.get("homeostat_validity_precedence_policy_id")
        == "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    manifest = resolved.get("homeostat_threshold_manifest")
    assert isinstance(manifest, dict)
    assert manifest.get("saturation_eps") == 1e-12
    assert manifest.get("saturation_invalid_threshold") == 0.1
    assert (
        manifest.get("validity_precedence_policy_id")
        == "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    semantics_manifest = metadata.get("homeostat_semantics_manifest")
    assert isinstance(semantics_manifest, dict)
    assert semantics_manifest.get("homeostat_saturation_step_policy_id") == "clamp_delta_action_eps1e-12_v1"
    assert (
        semantics_manifest.get("homeostat_validity_precedence_policy_id")
        == "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    assert semantics_manifest.get("low_bandwidth_policy_id") == "domain_remap_interval_gate_v1"


def test_v18_homeostat_bundle_canonical_hash_is_stable() -> None:
    text = SIM_V18_PATH.read_text(encoding="utf-8")
    assert "_assert_homeostat_runtime_contract()" in text
    assert '"homeostat_params_canonicalization": HOMEOSTAT_PARAMS_CANONICALIZATION' in text

    metadata_a, _, _ = _run_sim(SIM_V18_PATH, steps=4, extra_args=["--homeostat-mode", "off"])
    metadata_b, _, _ = _run_sim(SIM_V18_PATH, steps=4, extra_args=["--homeostat-mode", "off"])

    resolved_a = metadata_a.get("homeostat_params_resolved")
    resolved_b = metadata_b.get("homeostat_params_resolved")
    assert isinstance(resolved_a, dict)
    assert isinstance(resolved_b, dict)
    assert resolved_a == resolved_b

    canonical = metadata_a.get("homeostat_params_canonicalization")
    assert isinstance(canonical, dict)
    assert canonical.get("json_sort_keys") is True
    assert canonical.get("json_separators") == [",", ":"]
    assert canonical.get("json_ensure_ascii") is True
    assert canonical.get("json_allow_nan") is False

    expected_hash = hashlib.sha256(
        json.dumps(
            resolved_a,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()
    assert metadata_a.get("homeostat_params_hash") == expected_hash
    assert metadata_b.get("homeostat_params_hash") == expected_hash


def test_v18_h1_domain_controller_is_bounded_and_emits_domain_witnesses() -> None:
    _, telemetry_path, _ = _run_sim(
        SIM_V18_PATH,
        steps=8,
        extra_args=[
            "--domain-mode",
            "adaptive",
            "--domain-adapt-strength",
            "0.3",
            "--domain-adapt-interval",
            "1",
            "--homeostat-mode",
            "domain",
            "--homeostat-target",
            "A_active",
            "--homeostat-setpoint",
            "VALUE",
            "--homeostat-gain",
            "10.0",
            "--homeostat-cap",
            "0.05",
        ],
    )
    rows = _load_telemetry_rows(telemetry_path)
    post_rows = [r for r in rows if r.get("stage") == "post_core_pre_closure"]
    assert post_rows, "Expected post_core_pre_closure rows"

    saw_saturation = False
    for row in post_rows:
        action = float(row.get("homeostat_action", 0.0))
        cap_used = float(row.get("homeostat_cap_used", 0.0))
        sat = float(row.get("homeostat_saturation_frac_step", 0.0))
        scale_policy = float(row.get("domain_scale_policy", 0.0))
        scale_used = float(row.get("domain_scale_used", 0.0))
        scale_ratio = float(row.get("domain_scale_ratio", 1.0))
        enabled = float(row.get("homeostat_enabled", 0.0))

        assert abs(action) <= 0.0500001
        assert 0.0 <= cap_used <= 1.0
        assert sat in (0.0, 1.0)
        assert scale_policy > 0.0
        assert scale_used > 0.0
        assert abs(scale_ratio - (scale_used / scale_policy)) <= 1e-6
        assert enabled in (0.0, 1.0)
        saw_saturation = saw_saturation or (sat > 0.5)

    assert saw_saturation, "Expected at least one saturated step in high-gain/capped run"

    run_summary_rows = [r for r in rows if r.get("stage") == "run_summary"]
    assert run_summary_rows, "Expected run_summary row with homeostat aggregates"
    summary = run_summary_rows[-1]
    assert "domain_cap_hit_fraction" in summary
    assert "domain_cap_hit_invalid_threshold" in summary
    assert "homeostat_saturation_invalid_threshold" in summary
    assert "homeostat_validity_precedence_policy_id" in summary
    assert "homeostat_validity" in summary
    assert summary.get("homeostat_saturation_step_policy_id") == "clamp_delta_action_eps1e-12_v1"
    assert (
        summary.get("homeostat_validity_precedence_policy_id")
        == "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    assert summary.get("low_bandwidth_policy_id") == "domain_remap_interval_gate_v1"

    sat_frac = float(summary.get("homeostat_saturation_fraction", 0.0))
    sat_thresh = float(summary.get("homeostat_saturation_invalid_threshold", 1.0))
    cap_frac = float(summary.get("domain_cap_hit_fraction", 0.0))
    cap_thresh = float(summary.get("domain_cap_hit_invalid_threshold", 1.0))
    if sat_frac > sat_thresh and cap_frac <= cap_thresh:
        assert summary.get("homeostat_validity") == "invalid_for_rc_claims"
        assert summary.get("homeostat_invalid_reason") == "saturation"


def test_v18_homeostat_sidecar_and_hash_are_emitted_and_canonical() -> None:
    tierb_mod = _load_module(TIERB_PATH, "tierb_homeostat_hash_mod")
    _, telemetry_path, _ = _run_sim(
        SIM_V18_PATH,
        steps=8,
        extra_args=[
            "--homeostat-mode",
            "domain",
            "--homeostat-target",
            "A_active",
            "--homeostat-setpoint",
            "VALUE",
            "--homeostat-gain",
            "0.002",
            "--homeostat-cap",
            "0.05",
        ],
    )
    rows = _load_telemetry_rows(telemetry_path)
    run_summary_rows = [r for r in rows if r.get("stage") == "run_summary"]
    assert run_summary_rows, "Expected run_summary row"
    summary = run_summary_rows[-1]

    sidecar_path_raw = summary.get("homeostat_config_json")
    assert isinstance(sidecar_path_raw, str) and sidecar_path_raw, "Missing homeostat_config_json path"
    sidecar_path = Path(sidecar_path_raw)
    assert sidecar_path.name.endswith(".homeostat_config.json")
    assert sidecar_path.exists(), f"Missing sidecar file: {sidecar_path}"
    payload = json.loads(sidecar_path.read_text(encoding="utf-8"))
    assert payload.get("homeostat_mode") == "domain"
    assert payload.get("model_class") == "homeostat_domain_v1"
    semantics = payload.get("semantics_manifest")
    assert isinstance(semantics, dict), "Missing sidecar semantics_manifest"
    assert semantics.get("homeostat_saturation_step_policy_id") == "clamp_delta_action_eps1e-12_v1"
    assert (
        semantics.get("homeostat_validity_precedence_policy_id")
        == "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    assert semantics.get("low_bandwidth_policy_id") == "domain_remap_interval_gate_v1"
    threshold_manifest = semantics.get("homeostat_threshold_manifest")
    assert isinstance(threshold_manifest, dict), "Missing homeostat_threshold_manifest in semantics_manifest"
    assert threshold_manifest.get("saturation_invalid_threshold") == 0.1
    assert threshold_manifest.get("saturation_eps") == 1e-12

    claimed_hash = payload.get("homeostat_config_hash")
    assert isinstance(claimed_hash, str) and claimed_hash
    canonical_hash = tierb_mod._hash_jsonish({k: v for k, v in payload.items() if k != "homeostat_config_hash"})
    assert claimed_hash == canonical_hash
    assert summary.get("homeostat_config_hash") == claimed_hash
    assert summary.get("dt_policy") in {"fixed", "adaptive", "unknown"}
    assert "dt_hash" in summary


def test_v18_off_parity_matches_v16_on_dt_hash_and_morphology_summary() -> None:
    if not SIM_V16_PATH.exists():
        pytest.skip("simulation-v16-cuda.py not present")
    parity_mod = _load_module(PARITY_UTIL_PATH, "homeostat_iter1_parity_mod")

    _, tele_v16, _ = _run_sim(SIM_V16_PATH, steps=8)
    _, tele_v18, _ = _run_sim(
        SIM_V18_PATH,
        steps=8,
        extra_args=["--homeostat-mode", "off"],
    )

    v16_pack = parity_mod.build_summary_pack(telemetry_path=tele_v16)
    v18_pack = parity_mod.build_summary_pack(telemetry_path=tele_v18)
    parity = parity_mod.build_parity_report(v16_pack=v16_pack, v18_pack=v18_pack, morph_tol=1e-12)

    checks = parity.get("checks", {})
    assert checks.get("dt_ok") is True, f"dt parity failed: {json.dumps(parity, indent=2, sort_keys=True)}"
    assert checks.get("morph_ok") is True, f"morph parity failed: {json.dumps(parity, indent=2, sort_keys=True)}"
    assert checks.get("off_parity_pass") is True


def test_v18_baseline_freeze_script_enforces_homeostat_off_and_writes_envelope_lock() -> None:
    text = BASELINE_SCRIPT_PATH.read_text(encoding="utf-8")
    assert 'HOMEOSTAT_MODE="${HOMEOSTAT_MODE:-off}"' in text
    assert "baseline freeze requires HOMEOSTAT_MODE=off" in text
    assert '--homeostat-mode "${HOMEOSTAT_MODE}"' in text
    assert "envelope_lock.json" in text


def test_v18_iter2_imploder_harness_script_contract() -> None:
    text = ITER2_HARNESS_SCRIPT_PATH.read_text(encoding="utf-8")
    assert 'OUT_DIR="${OUT_DIR:-${ROOT_DIR}/outputs/v18-iter2-imploder-harness}"' in text
    assert '--init-mode field' in text
    assert '--homeostat-mode off' in text
    assert '--homeostat-mode domain' in text
    assert "imploder_harness_report.json" in text
    assert "baseline_imploder_proxy" in text
    assert "homeostat_saturation_invalid_threshold" in text
    assert "homeostat_validity_precedence_policy_id" in text
