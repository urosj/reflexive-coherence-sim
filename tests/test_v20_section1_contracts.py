from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section1_contracts as s1  # noqa: E402


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _build_fixture(tmp_path: Path) -> tuple[Path, Path]:
    matrix_spec = {
        "sim_script": "simulations/active/simulation-v19-cuda.py",
        "nx": 128,
        "ny": 128,
        "dx": 0.1,
        "steps": 20,
        "k_iso_eps": 0.001,
        "snapshot_interval": 10,
        "domain_mode": "adaptive",
        "nonlocal_mode": "on",
        "init_field": str(tmp_path / "outputs" / "landscapes" / "cell-test" / "init_field.npz"),
    }
    matrix_spec_path = tmp_path / "matrix_spec.json"
    _write_json(matrix_spec_path, matrix_spec)

    # Ensure init_field parent exists for landscape-id derivation.
    (tmp_path / "outputs" / "landscapes" / "cell-test").mkdir(parents=True, exist_ok=True)

    on_tel = tmp_path / "RB_on" / "seed-1" / "telemetry.jsonl"
    off_tel = tmp_path / "RB_off" / "seed-1" / "telemetry.jsonl"
    on_rows = [
        {"stage": "post_K_raw", "step": 1, "rb_term_metric_update_norm": 2.0e-6},
        {"stage": "post_K_raw", "step": 2, "rb_term_metric_update_norm": 1.5e-6},
        {"stage": "post_g_postblend", "step": 1, "detg_mean": 1.0e-3},
        {"stage": "post_g_postblend", "step": 2, "detg_mean": 2.0e-3},
        {
            "stage": "run_summary",
            "rb_term_metric_update_norm_early200_mean": 3.0e-6,
            "rb_term_metric_update_norm_tail200_mean": 1.75e-6,
            "sim_device": "cuda",
            "guard_schema_version": "v19_guard_v1",
        },
    ]
    off_rows = [
        {"stage": "post_K_raw", "step": 1, "rb_term_metric_update_norm": 1.0e-6},
        {"stage": "post_K_raw", "step": 2, "rb_term_metric_update_norm": 1.0e-6},
        {"stage": "post_g_postblend", "step": 1, "detg_mean": 8.0e-4},
        {"stage": "post_g_postblend", "step": 2, "detg_mean": 1.6e-3},
        {
            "stage": "run_summary",
            "rb_term_metric_update_norm_early200_mean": 1.5e-6,
            "rb_term_metric_update_norm_tail200_mean": 1.0e-6,
            "sim_device": "cuda",
            "guard_schema_version": "v19_guard_v1",
        },
    ]
    _write_jsonl(on_tel, on_rows)
    _write_jsonl(off_tel, off_rows)
    on_persistence = tmp_path / "RB_on" / "seed-1" / "persistence_score.json"
    off_persistence = tmp_path / "RB_off" / "seed-1" / "persistence_score.json"
    _write_json(on_persistence, {"score": 0.9})
    _write_json(off_persistence, {"score": 0.8})

    summary = {
        "schema_id": "v19_readback_persistence_controls_summary_v1",
        "spec_path": str(matrix_spec_path),
        "per_run": [
            {
                "condition": "RB_on",
                "seed": 1,
                "paths": {
                    "telemetry_jsonl": str(on_tel),
                    "persistence_score_json": str(on_persistence),
                },
                "readback_metrics": {
                    "rb_vs_grad_tail_window": {"median": 0.01},
                    "rb_term_metric_update_norm_tail200_mean": 1.75e-6,
                    "rb_term_metric_update_norm_early200_mean": 3.0e-6,
                },
                "persistence_metrics": {"turnover_norm": 0.2},
            },
            {
                "condition": "RB_off",
                "seed": 1,
                "paths": {
                    "telemetry_jsonl": str(off_tel),
                    "persistence_score_json": str(off_persistence),
                },
                "readback_metrics": {
                    "rb_vs_grad_tail_window": {"median": 0.005},
                    "rb_term_metric_update_norm_tail200_mean": 1.0e-6,
                    "rb_term_metric_update_norm_early200_mean": 1.5e-6,
                },
                "persistence_metrics": {"turnover_norm": 0.15},
            },
        ],
    }
    summary_path = tmp_path / "summary.json"
    _write_json(summary_path, summary)
    return summary_path, matrix_spec_path


def test_build_telemetry_inventory_has_header_and_counts(tmp_path: Path) -> None:
    summary_path, _ = _build_fixture(tmp_path)
    payload = s1.build_telemetry_inventory(
        summary_paths=[summary_path],
        required_native_keys=(
            "rb_term_metric_update_norm_early200_mean",
            "rb_term_metric_update_norm_tail200_mean",
            "sim_device",
            "guard_schema_version",
        ),
        tail_window=200,
        early_window=200,
    )
    assert payload["schema_id"] == "telemetry_key_inventory_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["n_run_rows"] == 2
    assert payload["required_key_missing_by_run"] == []
    assert payload["inventory_hash_sha256"].startswith("sha256:")


def test_build_feature_contract_has_contract_hash() -> None:
    payload = s1.build_feature_vector_contract(tail_window=200, early_window=200)
    assert payload["schema_id"] == "gic_feature_vector_contract_v1"
    assert payload["contract_version_id"] == "v20_gic_feature_vector_contract_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["contract_hash_sha256"].startswith("sha256:")
    classes = [item["class"] for item in payload["feature_classes"]]
    assert classes == ["A", "B", "C", "D", "E"]
    assert payload["feature_vector_columns"] == list(s1.FEATURE_KEYS)
    assert payload["scaling_policy"]["applies_to"] == "feature_vector_columns"


def test_build_feature_smoke_is_deterministic(tmp_path: Path) -> None:
    summary_path, _ = _build_fixture(tmp_path)
    payload = s1.build_feature_vector_smoke(
        summary_paths=[summary_path],
        max_pairs=3,
        tail_window=200,
        early_window=200,
    )
    assert payload["schema_id"] == "feature_vector_build_smoke_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["selected_pair_count"] == 1
    assert payload["determinism_check"]["deterministic"] is True
    assert payload["failure_mode_checks"]["missing_required_feature_key_raises"] is True
    row = payload["feature_rows"][0]
    assert sorted(row["features"].keys()) == sorted(s1.FEATURE_KEYS)


def test_build_feature_manifest_has_history_scaler_and_derivation_contract(tmp_path: Path) -> None:
    summary_path, _ = _build_fixture(tmp_path)
    payload = s1.build_gic_feature_manifest(
        summary_paths=[summary_path],
        tail_window=200,
        early_window=200,
    )
    assert payload["schema_id"] == "gic_feature_manifest_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["feature_vector_version_id"] == "gic_feature_vec_v0"
    assert payload["basin_geom_accum_policy_id"] == s1.GEOM_ACCUM_POLICY_ID
    assert payload["rb_injection_accum_policy_id"] == s1.RB_INJECTION_ACCUM_POLICY_ID
    assert payload["quantile_policy"]["method"] == "nearest_rank"
    assert payload["derivation_contract"]["pairing_key_fields"] == ["landscape_id", "seed", "envelope_hash"]
    assert payload["determinism_check"]["deterministic"] is True
    assert payload["feature_manifest_hash_sha256"].startswith("sha256:")
    assert payload["feature_vector_columns"] == list(s1.FEATURE_KEYS)
    assert payload["scaling_policy"]["applies_to"] == "feature_vector_columns"
    assert payload["scaling_policy"]["sidecar_lens_scaling"] == "not_scaled_reporting_only"
    row = payload["feature_rows"][0]
    assert "history_depth" in row
    assert "basin_geom_accum_tail200_norm_rb_on" in row["history_depth"]
    assert "rb_injection_accum_tail200_norm_rb_on" in row["history_depth"]
    assert "detg_valid_tail_sample_count_rb_on" in row["history_depth"]
    assert "detg_valid_early_sample_count_rb_on" in row["history_depth"]
    assert "detg_floor_hit_count_tail_rb_on" in row["history_depth"]
    assert "detg_nonfinite_count_tail_rb_on" in row["history_depth"]
    assert "history_metric_degenerate_local" in row["history_depth"]
    assert "history_metric_degenerate_reason_local" in row["history_depth"]
    assert sorted(row["scaled_features"].keys()) == sorted(s1.FEATURE_KEYS)
    feature_def_keys = [item["feature_key"] for item in payload["feature_definitions"]]
    assert sorted(feature_def_keys) == sorted(s1.FEATURE_KEYS)
    sidecar_lenses = payload["sidecar_lenses"]
    assert [item["lens_key"] for item in sidecar_lenses] == [
        "basin_geom_accum_tail200",
        "basin_geom_accum_tail200_norm",
        "rb_injection_accum_tail200_norm",
    ]
    validity = payload["history_metric_validity"]
    assert validity["history_axis_metric"] == "basin_geom_accum_tail200_norm"
    assert validity["history_metric_degenerate"] is False
    assert validity["degenerate_reason"] is None
    assert validity["fallback_used"] is False
    assert validity["history_axis_exists_in_rb_off"] is True
    assert validity["detg_floor_policy_id"] == s1.DETG_FLOOR_POLICY_ID
    scaler = payload["scaler_metadata"]
    assert scaler["fit_row_count"] == 1
    assert len(scaler["fit_rows"]) == 1
    assert scaler["scaler_fit_hash_sha256"].startswith("sha256:")
    assert scaler["iqr_floor"] == 1e-12
    history_summary = payload["history_depth_summary"]
    assert history_summary["basin_geom_accum_policy_id"] == s1.GEOM_ACCUM_POLICY_ID
    assert history_summary["rb_injection_accum_policy_id"] == s1.RB_INJECTION_ACCUM_POLICY_ID
    assert history_summary["provisional_gic_aggregates"]


def test_history_metric_fallback_when_rb_off_geom_accum_degenerate(tmp_path: Path) -> None:
    summary_path, _ = _build_fixture(tmp_path)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    off_tel = Path(summary["per_run"][1]["paths"]["telemetry_jsonl"])
    rows = []
    for line in off_tel.read_text(encoding="utf-8").splitlines():
        obj = json.loads(line)
        if obj.get("stage") == "post_g_postblend":
            obj["detg_mean"] = 1.0e-3
        rows.append(obj)
    _write_jsonl(off_tel, rows)

    payload = s1.build_gic_feature_manifest(
        summary_paths=[summary_path],
        tail_window=200,
        early_window=200,
    )
    validity = payload["history_metric_validity"]
    assert validity["history_metric_degenerate"] is True
    assert isinstance(validity["degenerate_reason"], str)
    assert validity["fallback_used"] is True
    assert validity["effective_basin_geom_accum_policy_id"] == s1.GEOM_ACCUM_FALLBACK_POLICY_ID
    row = payload["feature_rows"][0]["history_depth"]
    assert row["basin_geom_accum_tail200_fallback_norm_rb_off"] == row["basin_geom_accum_tail200_fallback_rb_off"]
