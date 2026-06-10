from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section6b_replay_evidence as s6b  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_fields_npz(path: Path, *, base: float) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    c_field = np.stack([np.full((2, 2), base + float(i), dtype=np.float32) for i in range(6)])
    c_steps = np.array([0, 2, 4, 6, 8, 10], dtype=np.int64)
    np.savez(
        path,
        post_core_pre_closure__C_field=c_field,
        post_core_pre_closure__C_field__steps=c_steps,
    )
    return path


def _anchors_payload(*, rb_on_fields: Path, rb_off_fields: Path, t_star_step: int = 4) -> dict:
    return {
        "schema_id": "anchors_v1",
        "anchor_count": 1,
        "anchors": [
            {
                "anchor_id": "cell-a::gic_0::row-a::t4",
                "landscape_id": "cell-a",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "source_row_id": "row-a",
                "t_star_step": int(t_star_step),
                "anchor_state_hash_sha256": "sha256:anchor-test",
                "source_run_paths": {
                    "RB_on": {"fields_npz": str(rb_on_fields)},
                    "RB_off": {"fields_npz": str(rb_off_fields)},
                },
            }
        ],
        "section12_watchlist": {"quantile_degenerate": "ok"},
    }


def _threshold_bundle() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test-thresholds",
        "threshold_families": {},
    }


def test_replay_evidence_passes_with_deterministic_probe(tmp_path: Path) -> None:
    rb_on_fields = _write_fields_npz(tmp_path / "runs" / "r1" / "RB_on" / "fields.npz", base=10.0)
    rb_off_fields = _write_fields_npz(tmp_path / "runs" / "r1" / "RB_off" / "fields.npz", base=20.0)

    anchors_payload = _anchors_payload(rb_on_fields=rb_on_fields, rb_off_fields=rb_off_fields)
    threshold_bundle = _threshold_bundle()
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_bundle)

    artifact = s6b.build_replay_runner_evidence(
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        threshold_bundle_payload=threshold_bundle,
        threshold_bundle_path=threshold_path,
        forward_probe_steps=2,
        replay_seed=7,
    )

    assert artifact["schema_id"] == "replay_runner_evidence_v1"
    assert artifact["anchor_count"] == 1
    assert artifact["anchor_count_pass"] == 1
    assert artifact["anchor_count_forward_replay_pass"] == 1
    assert artifact["replay_to_anchor_determinism_verdict"] == "pass"
    assert artifact["forward_replay_determinism_verdict"] == "pass"
    assert artifact["evidence_scope"] == "state_binding_and_forward_replay"
    assert artifact["replay_state_binding_evidence_present"] is True
    assert artifact["forward_replay_determinism_evidence_present"] is True
    assert artifact["replay_runner_integration_evidence_present"] is True
    assert artifact["section11_checks"]["replay_probe_determinism_hard_check_pass"] is True
    assert artifact["section11_checks"]["evidence_scope_consistency_hard_check_pass"] is True
    assert artifact["section12_watchlist"]["missing_replay_runner_evidence"] == "ok"
    assert artifact["section12_watchlist"]["forward_replay_determinism_insufficient"] == "ok"

    anchor_eval = artifact["anchor_evaluations"][0]
    assert anchor_eval["replay_to_anchor_determinism_status"] == "pass"
    assert anchor_eval["forward_replay_determinism_status"] == "pass"
    assert anchor_eval["evidence_scope"] == "state_binding_and_forward_replay"
    assert anchor_eval["replay_state_binding_evidence_present"] is True
    assert anchor_eval["forward_replay_determinism_evidence_present"] is True
    assert anchor_eval["replay_runner_evidence_present"] is True
    assert anchor_eval["launch_gate_update"]["launch_block_active_until_replay_evidence"] is False
    assert anchor_eval["launch_gate_update"]["launch_block_active_until_forward_replay_evidence"] is False
    for lane_probe in anchor_eval["lane_probes"]:
        assert lane_probe["status"] == "ok"
        assert lane_probe["state_series_key"] == "post_core_pre_closure__C_field"
        assert lane_probe["forward_probe_steps_evaluated"] == 2
        assert lane_probe["determinism_self_check_pass"] is True


def test_replay_evidence_fails_closed_when_restart_asset_missing(tmp_path: Path) -> None:
    rb_on_fields = _write_fields_npz(tmp_path / "runs" / "r1" / "RB_on" / "fields.npz", base=10.0)
    rb_off_fields = tmp_path / "runs" / "r1" / "RB_off" / "fields.npz"
    anchors_payload = _anchors_payload(rb_on_fields=rb_on_fields, rb_off_fields=rb_off_fields)
    threshold_bundle = _threshold_bundle()
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_bundle)

    artifact = s6b.build_replay_runner_evidence(
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        threshold_bundle_payload=threshold_bundle,
        threshold_bundle_path=threshold_path,
        forward_probe_steps=2,
        replay_seed=11,
    )

    assert artifact["replay_to_anchor_determinism_verdict"] == "insufficient"
    assert artifact["forward_replay_determinism_verdict"] == "insufficient"
    assert artifact["evidence_scope"] == "state_binding_only"
    assert artifact["replay_state_binding_evidence_present"] is False
    assert artifact["forward_replay_determinism_evidence_present"] is False
    assert artifact["replay_runner_integration_evidence_present"] is False
    assert "missing_asset:RB_off.fields_npz" in artifact["missing_assets"]
    assert artifact["section12_watchlist"]["missing_restart_state_assets"] == "warn"
    assert artifact["section12_watchlist"]["missing_replay_runner_evidence"] == "warn"
    assert artifact["section12_watchlist"]["forward_replay_determinism_insufficient"] == "warn"
    assert artifact["section11_checks"]["fail_closed_verdict_hard_check_pass"] is True

    anchor_eval = artifact["anchor_evaluations"][0]
    assert anchor_eval["replay_to_anchor_determinism_status"] == "insufficient"
    assert anchor_eval["forward_replay_determinism_status"] == "insufficient"
    assert anchor_eval["replay_state_binding_evidence_present"] is False
    assert anchor_eval["forward_replay_determinism_evidence_present"] is False
    assert anchor_eval["replay_runner_evidence_present"] is False
    assert anchor_eval["launch_gate_update"]["launch_block_active_until_replay_evidence"] is True
    assert anchor_eval["launch_gate_update"]["launch_block_active_until_forward_replay_evidence"] is True


def test_replay_evidence_marks_state_binding_only_when_tstar_terminal(tmp_path: Path) -> None:
    rb_on_fields = _write_fields_npz(tmp_path / "runs" / "r1" / "RB_on" / "fields.npz", base=10.0)
    rb_off_fields = _write_fields_npz(tmp_path / "runs" / "r1" / "RB_off" / "fields.npz", base=20.0)
    anchors_payload = _anchors_payload(rb_on_fields=rb_on_fields, rb_off_fields=rb_off_fields, t_star_step=10)
    threshold_bundle = _threshold_bundle()
    anchors_path = _write_json(tmp_path / "anchors.json", anchors_payload)
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_bundle)

    artifact = s6b.build_replay_runner_evidence(
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        threshold_bundle_payload=threshold_bundle,
        threshold_bundle_path=threshold_path,
        forward_probe_steps=2,
        replay_seed=1,
    )

    assert artifact["replay_to_anchor_determinism_verdict"] == "pass"
    assert artifact["forward_replay_determinism_verdict"] == "insufficient"
    assert artifact["evidence_scope"] == "state_binding_only"
    assert artifact["replay_state_binding_evidence_present"] is True
    assert artifact["forward_replay_determinism_evidence_present"] is False
    assert artifact["section12_watchlist"]["missing_replay_runner_evidence"] == "ok"
    assert artifact["section12_watchlist"]["forward_replay_determinism_insufficient"] == "warn"

    anchor_eval = artifact["anchor_evaluations"][0]
    assert anchor_eval["replay_to_anchor_determinism_status"] == "pass"
    assert anchor_eval["forward_replay_determinism_status"] == "insufficient"
    assert anchor_eval["evidence_scope"] == "state_binding_only"
    assert anchor_eval["launch_gate_update"]["launch_block_active_until_replay_evidence"] is False
    assert anchor_eval["launch_gate_update"]["launch_block_active_until_forward_replay_evidence"] is True
    for lane_probe in anchor_eval["lane_probes"]:
        assert lane_probe["forward_probe_steps_evaluated"] == 0
        assert any(msg.startswith("zero_forward_probe_steps:") for msg in lane_probe["warnings"])
