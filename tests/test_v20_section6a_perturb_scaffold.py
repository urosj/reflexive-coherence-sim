from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section6a_perturb_scaffold as s6a  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    return path


def _telemetry_rows(*, detg_mean: float, c_mass: float, rb_vs_grad: float) -> list[dict]:
    return [
        {"stage": "post_gradC", "step": 1, "gradC_dx_field": None, "gradC_dy_field": None},
        {"stage": "post_K_raw", "step": 5, "rb_vs_grad": rb_vs_grad, "rb_term_metric_update_norm": 1.0e-6},
        {"stage": "post_g_postblend", "step": 5, "detg_mean": detg_mean, "detg_min": detg_mean / 10.0},
        {"stage": "post_core_pre_closure", "step": 5, "C_mass": c_mass, "C_rms": 0.2, "Rg_C": 1.5},
        {"stage": "run_summary", "step": 5},
    ]


def _feature_manifest(tmp_path: Path, *, with_rb_off_fields: bool = True) -> tuple[dict, dict, dict]:
    run1_on = tmp_path / "runs" / "r1" / "RB_on" / "seed-1"
    run1_off = tmp_path / "runs" / "r1" / "RB_off" / "seed-1"
    run2_on = tmp_path / "runs" / "r2" / "RB_on" / "seed-2"
    run2_off = tmp_path / "runs" / "r2" / "RB_off" / "seed-2"

    on1_tel = _write_jsonl(run1_on / "telemetry.jsonl", _telemetry_rows(detg_mean=10.0, c_mass=100.0, rb_vs_grad=0.2))
    off1_tel = _write_jsonl(run1_off / "telemetry.jsonl", _telemetry_rows(detg_mean=9.0, c_mass=98.0, rb_vs_grad=0.1))
    on2_tel = _write_jsonl(run2_on / "telemetry.jsonl", _telemetry_rows(detg_mean=8.0, c_mass=95.0, rb_vs_grad=0.4))
    off2_tel = _write_jsonl(run2_off / "telemetry.jsonl", _telemetry_rows(detg_mean=7.5, c_mass=93.0, rb_vs_grad=0.3))

    for path in (run1_on / "fields.npz", run1_off / "fields.npz", run2_on / "fields.npz"):
        path.write_bytes(b"npz")
    if with_rb_off_fields:
        (run2_off / "fields.npz").write_bytes(b"npz")

    feature_manifest = {
        "schema_id": "gic_feature_manifest_v1",
        "feature_vector_columns": ["A_rb_injection_witness", "B_rb_alignment_axis"],
        "feature_rows": [
            {
                "row_id": "cell-a__seed1__env",
                "pairing_key": {"landscape_id": "cell-a", "seed": 1, "envelope_hash": "env"},
                "scaled_features": {"A_rb_injection_witness": 0.0, "B_rb_alignment_axis": 0.0},
                "sources": {
                    "summary_json": str(tmp_path / "summary-r1.json"),
                    "rb_on_telemetry_jsonl": str(on1_tel),
                    "rb_off_telemetry_jsonl": str(off1_tel),
                },
            },
            {
                "row_id": "cell-a__seed2__env",
                "pairing_key": {"landscape_id": "cell-a", "seed": 2, "envelope_hash": "env"},
                "scaled_features": {"A_rb_injection_witness": 1.0, "B_rb_alignment_axis": 1.0},
                "sources": {
                    "summary_json": str(tmp_path / "summary-r2.json"),
                    "rb_on_telemetry_jsonl": str(on2_tel),
                    "rb_off_telemetry_jsonl": str(off2_tel),
                },
            },
        ],
    }

    assignments = {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-a",
                "quantile_guardrail": {"quantile_degenerate": True},
                "assignments": [
                    {"row_id": "cell-a__seed1__env", "gic_id": "gic_0", "cluster_index": 0},
                    {"row_id": "cell-a__seed2__env", "gic_id": "gic_0", "cluster_index": 0},
                ],
            }
        ],
    }

    threshold_bundle = {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "pre_calibration_safe_defaults": {"boundary_sensitive": "insufficient"},
        "threshold_families": {},
    }
    return feature_manifest, assignments, threshold_bundle


def test_section6a_deterministic_anchor_and_plan(tmp_path: Path) -> None:
    feature_manifest, assignments, threshold_bundle = _feature_manifest(tmp_path, with_rb_off_fields=True)
    feature_path = _write_json(tmp_path / "feature.json", feature_manifest)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments)
    bundle_path = _write_json(tmp_path / "bundle.json", threshold_bundle)

    anchors, plan, inventory = s6a.build_section6a_artifacts(
        feature_manifest_payload=feature_manifest,
        feature_manifest_path=feature_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold_bundle,
        threshold_bundle_path=bundle_path,
    )

    assert anchors["anchor_count"] == 1
    anchor = anchors["anchors"][0]
    assert anchor["source_row_id"] == "cell-a__seed1__env"  # deterministic tie-break by row_id
    assert anchor["t_star_step"] == 5
    assert str(anchor["anchor_state_hash_sha256"]).startswith("sha256:")
    assert anchor["replay_to_anchor_prelaunch_check"]["launch_block_active_until_replay_evidence"] is True
    assert "missing_asset:gradient_surface_for_anchor" in anchor["missing_assets"]
    assert "missing_asset:replay_runner_integration_evidence" in anchor["missing_assets"]

    assert plan["schema_id"] == "perturb_plan_v1"
    assert plan["perturb_families_requested"] == ["delta_random", "delta_proxy_aligned", "delta_orthogonal"]
    assert plan["proxy_alignment_policy_id"] == "v20_proxy_alignment_feature_space_centroid_axis_v1"
    assert "delta_proxy_aligned" in plan["family_availability"]
    assert plan["boundary_sensitivity_contract"]["threshold_family_present"] is False
    assert "missing_threshold_family:boundary_sensitivity" in plan["boundary_sensitivity_contract"]["missing_assets"]
    assert plan["launch_gates"]["track_b_execution_ready"] is False

    assert inventory["readiness"]["restart_state_assets_all_present"] is True
    assert inventory["readiness"]["gradient_surfaces_all_present"] is False
    assert inventory["readiness"]["track_b_ready"] is False


def test_section6a_inventory_marks_missing_restart_asset(tmp_path: Path) -> None:
    feature_manifest, assignments, threshold_bundle = _feature_manifest(tmp_path, with_rb_off_fields=False)
    selected_off_tel = Path(str(feature_manifest["feature_rows"][0]["sources"]["rb_off_telemetry_jsonl"]))
    selected_off_fields = selected_off_tel.parent / "fields.npz"
    if selected_off_fields.exists():
        selected_off_fields.unlink()
    feature_path = _write_json(tmp_path / "feature.json", feature_manifest)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments)
    bundle_path = _write_json(tmp_path / "bundle.json", threshold_bundle)

    anchors, _, inventory = s6a.build_section6a_artifacts(
        feature_manifest_payload=feature_manifest,
        feature_manifest_path=feature_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold_bundle,
        threshold_bundle_path=bundle_path,
    )

    assert any("missing_asset:RB_off.fields_npz" in item for item in anchors["missing_assets"])
    assert inventory["section12_watchlist"]["missing_restart_state_assets"] == "warn"
    assert inventory["readiness"]["restart_state_assets_all_present"] is False
