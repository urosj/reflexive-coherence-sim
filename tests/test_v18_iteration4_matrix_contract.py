from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "experiments" / "scripts" / "run_v18_iteration4_matrix.py"
WRAPPER_PATH = ROOT / "experiments" / "scripts" / "run_v18_iteration4_matrix.sh"
MANIFEST_PATH = (
    ROOT
    / "experiments"
    / "scripts"
    / "manifests"
    / "homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json"
)
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"


def test_iteration4_matrix_runner_contract() -> None:
    text = SCRIPT_PATH.read_text(encoding="utf-8")
    assert "run_readback_tierC.py" in text
    assert "verify_readback_audit_packet.py" in text
    assert "iteration4_matrix_rows.tsv" in text
    assert "matrix_manifest.json" in text
    assert "homeostat_envelope_clean" in text
    assert "frg_envelope_clean" in text
    assert "attribution_status" in text


def test_iteration4_matrix_wrapper_contract() -> None:
    text = WRAPPER_PATH.read_text(encoding="utf-8")
    assert "run_v18_iteration4_matrix.py" in text
    assert "USE_DEFAULT_SUBSET" in text
    assert "CUDA_DEVICES" in text
    assert "VERIFY_EACH" in text


def test_iteration4_matrix_uses_frozen_candidate_policy_manifest() -> None:
    payload = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert payload.get("candidate_set_policy_id") == "iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1"
    candidate_set = payload.get("candidate_set")
    assert isinstance(candidate_set, list) and len(candidate_set) >= 3


def test_tierb_prefers_per_telemetry_homeostat_sidecar_path() -> None:
    text = TIERB_PATH.read_text(encoding="utf-8")
    assert 'with_suffix(".homeostat_config.json")' in text
