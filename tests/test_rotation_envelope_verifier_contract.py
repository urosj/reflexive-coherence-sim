from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERIFY_PATH = ROOT / "experiments" / "scripts" / "verify_readback_audit_packet.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _write_telemetry(
    path: Path,
    *,
    rotation_mode: str,
    rotation_source: str,
    psi_builder_source: str,
    warmup_steps: int,
    memory_gamma: float | None,
    rot_params_resolved: dict[str, object],
    dt_policy: str = "fixed",
    rot_outside_domain_l1: float = 0.0,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "record_type": "hook_stream_metadata",
            "rotation_mode": rotation_mode,
            "rotation_source": rotation_source,
            "psi_builder_source": psi_builder_source,
            "warmup_steps": warmup_steps,
            "memory_gamma": memory_gamma,
            "rot_params_resolved": rot_params_resolved,
        },
        {
            "stage": "run_summary",
            "dt_policy": dt_policy,
            "rot_outside_domain_l1_max": rot_outside_domain_l1,
        },
    ]
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


def _scores_with_artifacts(base: Path, rb: Path, rb2: Path) -> dict[str, object]:
    return {
        "frg_suite": "A",
        "frg_envelope_clean": False,
        "artifacts": {
            "baseline_telemetry": str(base),
            "rb_telemetry": str(rb),
            "rb2_telemetry": str(rb2),
        },
    }


def test_verify_rotation_envelope_detects_mode_mismatch(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_rotation_mode_mismatch")
    tmp = tmp_path / "mode_mismatch"
    tmp.mkdir(parents=True, exist_ok=True)
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"

    _write_telemetry(
        base_t,
        rotation_mode="off",
        rotation_source="none",
        psi_builder_source="none",
        warmup_steps=0,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "off", "rot_cap_speed_mode": "auto"},
    )
    _write_telemetry(
        rb_t,
        rotation_mode="reflexive_gradC",
        rotation_source="reflexive_state",
        psi_builder_source="gradC",
        warmup_steps=0,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "reflexive_gradC", "rot_cap_speed_mode": "auto"},
    )
    _write_telemetry(
        rb2_t,
        rotation_mode="reflexive_gradC",
        rotation_source="reflexive_state",
        psi_builder_source="gradC",
        warmup_steps=0,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "reflexive_gradC", "rot_cap_speed_mode": "auto"},
    )
    errs = mod._validate_rotation_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("rotation_mode_mismatch" in err for err in errs)


def test_verify_rotation_envelope_detects_warmup_and_cap_drift(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_rotation_warmup_cap_mismatch")
    tmp = tmp_path / "warmup_cap_mismatch"
    tmp.mkdir(parents=True, exist_ok=True)
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"

    _write_telemetry(
        base_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=100,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "warmup_vortex", "rot_warmup_steps": 100, "rot_cap_speed_mode": "auto"},
    )
    _write_telemetry(
        rb_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=120,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "warmup_vortex", "rot_warmup_steps": 120, "rot_cap_speed_mode": "auto"},
    )
    _write_telemetry(
        rb2_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=100,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "warmup_vortex", "rot_warmup_steps": 100, "rot_cap_speed_mode": "explicit", "rot_cap_speed_explicit": 0.2},
    )

    errs = mod._validate_rotation_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("warmup_steps_mismatch" in err for err in errs)
    assert any("rot_params_resolved_mismatch" in err for err in errs)


def test_verify_rotation_envelope_prefers_vortex_content_hash_over_path(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_rotation_vortex_hash_preferred")
    tmp = tmp_path / "vortex_hash_preferred"
    tmp.mkdir(parents=True, exist_ok=True)
    spec_a = tmp / "a.json"
    spec_b = tmp / "nested" / "b.json"
    spec_b.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps({"vortices": [{"kind": "ring", "center": "auto_com"}]}, sort_keys=True)
    spec_a.write_text(body, encoding="utf-8")
    spec_b.write_text(body, encoding="utf-8")
    content_hash = hashlib.sha256(spec_a.read_bytes()).hexdigest()

    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"
    _write_telemetry(
        base_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=5,
        memory_gamma=None,
        rot_params_resolved={
            "rotation_mode": "warmup_vortex",
            "rot_warmup_steps": 5,
            "rot_cap_speed_mode": "auto",
            "rot_vortex_json_path": str(spec_a),
            "rot_vortex_json_hash": content_hash,
        },
    )
    _write_telemetry(
        rb_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=5,
        memory_gamma=None,
        rot_params_resolved={
            "rotation_mode": "warmup_vortex",
            "rot_warmup_steps": 5,
            "rot_cap_speed_mode": "auto",
            "rot_vortex_json_path": str(spec_b),
            "rot_vortex_json_hash": content_hash,
        },
    )
    _write_telemetry(
        rb2_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=5,
        memory_gamma=None,
        rot_params_resolved={
            "rotation_mode": "warmup_vortex",
            "rot_warmup_steps": 5,
            "rot_cap_speed_mode": "auto",
            "rot_vortex_json_path": str(spec_b),
            "rot_vortex_json_hash": content_hash,
        },
    )

    errs = mod._validate_rotation_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert errs == []


def test_verify_rotation_envelope_rejects_vortex_hash_mismatch_even_with_same_path(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_rotation_vortex_hash_mismatch")
    tmp = tmp_path / "vortex_hash_mismatch"
    tmp.mkdir(parents=True, exist_ok=True)
    shared_path = str(tmp / "shared.json")
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"

    _write_telemetry(
        base_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=5,
        memory_gamma=None,
        rot_params_resolved={
            "rotation_mode": "warmup_vortex",
            "rot_warmup_steps": 5,
            "rot_cap_speed_mode": "auto",
            "rot_vortex_json_path": shared_path,
            "rot_vortex_json_hash": "hash-a",
        },
    )
    _write_telemetry(
        rb_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=5,
        memory_gamma=None,
        rot_params_resolved={
            "rotation_mode": "warmup_vortex",
            "rot_warmup_steps": 5,
            "rot_cap_speed_mode": "auto",
            "rot_vortex_json_path": shared_path,
            "rot_vortex_json_hash": "hash-b",
        },
    )
    _write_telemetry(
        rb2_t,
        rotation_mode="warmup_vortex",
        rotation_source="warmup_vortex",
        psi_builder_source="prescribed",
        warmup_steps=5,
        memory_gamma=None,
        rot_params_resolved={
            "rotation_mode": "warmup_vortex",
            "rot_warmup_steps": 5,
            "rot_cap_speed_mode": "auto",
            "rot_vortex_json_path": shared_path,
            "rot_vortex_json_hash": "hash-a",
        },
    )

    errs = mod._validate_rotation_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
    )
    assert any("rot_vortex_json_hash_mismatch" in err for err in errs)


def test_verify_rotation_envelope_warns_when_falling_back_to_path_identity(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_rotation_vortex_path_fallback_warning")
    tmp = tmp_path / "vortex_path_fallback"
    tmp.mkdir(parents=True, exist_ok=True)
    shared_path = str(tmp / "shared.json")
    base_t = tmp / "baseline.jsonl"
    rb_t = tmp / "rb.jsonl"
    rb2_t = tmp / "rb2.jsonl"

    for target in (base_t, rb_t, rb2_t):
        _write_telemetry(
            target,
            rotation_mode="warmup_vortex",
            rotation_source="warmup_vortex",
            psi_builder_source="prescribed",
            warmup_steps=5,
            memory_gamma=None,
            rot_params_resolved={
                "rotation_mode": "warmup_vortex",
                "rot_warmup_steps": 5,
                "rot_cap_speed_mode": "auto",
                "rot_vortex_json_path": shared_path,
            },
        )

    warnings: list[str] = []
    errs = mod._validate_rotation_envelope_from_scores(
        _scores_with_artifacts(base_t, rb_t, rb2_t),
        mismatch_allowed=False,
        collect_warnings=warnings,
    )
    assert errs == []
    assert any("rot_vortex_json_hash_missing_fallback_path" in w for w in warnings)


def test_verify_run_dir_rejects_false_clean_attribution_on_rotation_drift(tmp_path: Path) -> None:
    mod = _load_module(VERIFY_PATH, "verify_rotation_false_clean")
    run_dir = tmp_path / "packet" / "simulation-v17-cuda" / "seed-1"
    figures = run_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    report_lines = ["# Report", ""]
    report_lines.extend(mod.REQUIRED_REPORT_SECTIONS)
    (run_dir / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    for fig in mod.REQUIRED_FIGURE_EXACT:
        (figures / fig).write_text("x", encoding="utf-8")
    for pattern in mod.REQUIRED_FIGURE_GLOBS:
        name = pattern.replace("*", "1")
        (figures / name).write_text("x", encoding="utf-8")

    base_t = run_dir / "baseline.jsonl"
    rb_t = run_dir / "rb.jsonl"
    rb2_t = run_dir / "rb2.jsonl"
    _write_telemetry(
        base_t,
        rotation_mode="off",
        rotation_source="none",
        psi_builder_source="none",
        warmup_steps=0,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "off"},
    )
    _write_telemetry(
        rb_t,
        rotation_mode="reflexive_gradC",
        rotation_source="reflexive_state",
        psi_builder_source="gradC",
        warmup_steps=0,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "reflexive_gradC"},
    )
    _write_telemetry(
        rb2_t,
        rotation_mode="reflexive_gradC",
        rotation_source="reflexive_state",
        psi_builder_source="gradC",
        warmup_steps=0,
        memory_gamma=None,
        rot_params_resolved={"rotation_mode": "reflexive_gradC"},
    )

    scores = {
        "frg_suite": "A",
        "frg_envelope_clean": True,
        "artifacts": {
            "baseline_telemetry": str(base_t),
            "rb_telemetry": str(rb_t),
            "rb2_telemetry": str(rb2_t),
        },
    }
    (run_dir / "scores.json").write_text(json.dumps(scores), encoding="utf-8")

    result = mod._check_run_dir(
        run_dir,
        rotation_mode_mismatch_allowed=False,
        homeostat_mode_mismatch_allowed=False,
    )
    assert result["ok"] is False
    assert any("frg_envelope_clean=true" in err for err in result["score_errors"])
