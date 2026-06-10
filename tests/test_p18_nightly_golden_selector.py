from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_nightly_smoke  # noqa: E402


def _lock_payload(*, sim_family: str) -> dict[str, object]:
    return {
        "sim_family": sim_family,
        "envelope": {
            "sim_script": f"simulations/active/simulation-{sim_family}-cuda.py",
        },
    }


def test_selector_uses_explicit_path_override() -> None:
    explicit = (ROOT / "experiments" / "scripts" / "manifests" / "p18_golden_nightly_digest_v1.json").resolve()
    resolved = run_p18_nightly_smoke._resolve_golden_digest_path(
        explicit_path=explicit,
        policy={},
        lock_payload=_lock_payload(sim_family="v19"),
        run_mode="claim",
    )
    assert resolved == explicit


def test_selector_uses_policy_mapping_for_v19() -> None:
    resolved = run_p18_nightly_smoke._resolve_golden_digest_path(
        explicit_path=None,
        policy={
            "golden_digest_by_sim_family": {
                "default": "experiments/scripts/manifests/p18_golden_nightly_digest_v1.json",
                "v19": "experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json",
            }
        },
        lock_payload=_lock_payload(sim_family="v19"),
        run_mode="claim",
    )
    expected = (ROOT / "experiments" / "scripts" / "manifests" / "p18_golden_nightly_digest_v2_v19.json").resolve()
    assert resolved == expected


def test_selector_falls_back_to_default_golden() -> None:
    resolved = run_p18_nightly_smoke._resolve_golden_digest_path(
        explicit_path=None,
        policy={},
        lock_payload=_lock_payload(sim_family="v18"),
        run_mode="explore",
    )
    assert resolved == run_p18_nightly_smoke.DEFAULT_GOLDEN.resolve()


def test_selector_claim_mode_rejects_unknown_family() -> None:
    with pytest.raises(run_p18_nightly_smoke.NightlyError) as excinfo:
        run_p18_nightly_smoke._resolve_golden_digest_path(
            explicit_path=None,
            policy={
                "golden_digest_by_sim_family": {
                    "default": "experiments/scripts/manifests/p18_golden_nightly_digest_v1.json",
                    "v19": "experiments/scripts/manifests/p18_golden_nightly_digest_v2_v19.json",
                }
            },
            lock_payload=_lock_payload(sim_family="unknown"),
            run_mode="claim",
        )
    assert "sim_family" in str(excinfo.value)


def test_load_golden_rejects_expected_payload_hash_mismatch(tmp_path: Path) -> None:
    bad = {
        "schema_id": "p18_nightly_golden_digest_v1",
        "golden_digest_id": "test",
        "nightly_policy_id": "p18_nightly_policy_v1",
        "normalization_policy_id": "p18_report_normalization_v1",
        "expected_payload_sha256": "deadbeef",
        "expected": {
            "schema_id": "p18_nightly_digest_v1",
            "normalization_policy_id": "p18_report_normalization_v1",
        },
    }
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(bad), encoding="utf-8")
    with pytest.raises(run_p18_nightly_smoke.NightlyError) as excinfo:
        run_p18_nightly_smoke._load_golden(path)
    assert "expected_payload_sha256 mismatch" in str(excinfo.value)
