from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import p18_manifest  # noqa: E402
import run_p18_campaign  # noqa: E402


def test_infer_simulator_lane_from_script_identity() -> None:
    assert p18_manifest._infer_simulator_lane(sim_script="simulations/active/simulation-v18-cuda.py") == "v18"
    assert p18_manifest._infer_simulator_lane(sim_script="simulations/active/simulation-v19-cuda.py") == "v19"
    assert p18_manifest._infer_simulator_lane(sim_script="simulations/active/simulation-v21-cuda.py") == "v21"
    assert p18_manifest._infer_simulator_lane(sim_script="simulations/active/custom.py") == "unknown"


def test_envelope_hash_inputs_embed_inferred_lane() -> None:
    payload = {
        "envelope": {
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "cell": "cell-c2",
            "init_field": "fields/cell-c2/init.npy",
            "nx": 64,
            "ny": 64,
            "dx": 0.1,
            "steps_fast": 400,
            "steps_long": 1200,
        }
    }
    inputs = p18_manifest._envelope_hash_inputs_from_manifest(payload)
    assert inputs["simulator_lane"] == "v19"


def test_v19_lane_requires_v19_threshold_contract() -> None:
    errors_missing = run_p18_campaign._validate_v19_threshold_contract(threshold_payload={})
    assert errors_missing
    assert any("v19_bucket_valve" in item for item in errors_missing)
    assert any("v19_calibration_bundle" in item for item in errors_missing)

    errors_valid = run_p18_campaign._validate_v19_threshold_contract(
        threshold_payload={
            "v19_bucket_valve": {"fallback_invalid_threshold": 0.1},
            "v19_calibration_bundle": {
                "bundle_id": "v19_claim_calibration_bundle_v1",
                "policy_id": "p19_claim_calibration_policy_v1",
            },
            "v19_calibration_policies": {
                "p19_claim_calibration_policy_v1": {
                    "bundle_id": "v19_claim_calibration_bundle_v1",
                    "bucket_valve": {"fallback_invalid_threshold": 0.1},
                    "required_runtime_provenance": {
                        "guard_schema_version": "v19_guard_v1",
                        "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
                    },
                }
            },
        },
        runtime_policy_ids={
            "v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_v1",
        },
    )
    assert errors_valid == []


def test_lock_manifest_emits_sim_family_and_script_identity_for_v19_script(tmp_path: Path) -> None:
    source_manifest = ROOT / "experiments" / "scripts" / "manifests" / "p18_campaign_manifest_v1.example.json"
    payload = json.loads(source_manifest.read_text(encoding="utf-8"))
    payload["campaign_id"] = "v19-lock-identity-smoke"
    payload["envelope"]["sim_script"] = "simulations/active/simulation-v19-cuda.py"
    payload.pop("baseline_health_policy_id", None)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    result = p18_manifest.lock_manifest(
        manifest_path=manifest_path,
        out_root=tmp_path / "campaign",
        policy_bundle_path=None,
        threshold_bundle_path=None,
    )
    lock_path = Path(result["lock_path"])
    lock_payload = json.loads(lock_path.read_text(encoding="utf-8"))
    assert lock_payload["baseline_health_policy_id"] == "p19_baseline_health_claim_calibrated_v1"
    assert lock_payload["sim_family"] == "v19"
    assert lock_payload["sim_version"] == "v19"
    assert lock_payload["envelope"]["sim_family"] == "v19"
    assert lock_payload["envelope"]["sim_script_name"] == "simulation-v19-cuda.py"
    assert isinstance(lock_payload["envelope"]["sim_script_hash"], str)
    assert len(lock_payload["envelope"]["sim_script_hash"]) == 64
    done_payload = json.loads(Path(result["done_path"]).read_text(encoding="utf-8"))
    sim_identity = done_payload.get("sim_identity")
    assert isinstance(sim_identity, dict)
    assert sim_identity["sim_family"] == "v19"
    assert sim_identity["sim_version"] == "v19"
    assert sim_identity["sim_script_name"] == "simulation-v19-cuda.py"
    assert isinstance(sim_identity["sim_script_hash"], str)
    assert len(sim_identity["sim_script_hash"]) == 64
