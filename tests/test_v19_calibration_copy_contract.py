from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_campaign  # noqa: E402


def test_v19_calibration_copy_is_hash_stable_and_provenance_complete(tmp_path: Path) -> None:
    threshold_payload = {
        "v19_calibration_bundle": {
            "bundle_id": "v19_claim_calibration_bundle_v1",
        }
    }

    reports_a = tmp_path / "a" / "reports"
    reports_b = tmp_path / "b" / "reports"
    reports_a.mkdir(parents=True, exist_ok=True)
    reports_b.mkdir(parents=True, exist_ok=True)

    copy_a = run_p18_campaign._copy_v19_calibration_bundle_to_reports(
        reports_dir=reports_a,
        threshold_payload=threshold_payload,
    )
    copy_b = run_p18_campaign._copy_v19_calibration_bundle_to_reports(
        reports_dir=reports_b,
        threshold_payload=threshold_payload,
    )

    assert copy_a["bundle_id"] == "v19_claim_calibration_bundle_v1"
    assert copy_b["bundle_id"] == "v19_claim_calibration_bundle_v1"
    assert copy_a["bundle_hash_canonical_json_sha256"] == copy_b["bundle_hash_canonical_json_sha256"]
    assert copy_a["source_bundle_sha256_raw"] == copy_b["source_bundle_sha256_raw"]
    assert copy_a["copied_bundle_sha256_raw"] == copy_b["copied_bundle_sha256_raw"]
    assert copy_a["raw_hash_match"] is True
    assert copy_b["raw_hash_match"] is True

    record_a = json.loads((reports_a / "v19_claim_calibration_copy.json").read_text(encoding="utf-8"))
    record_b = json.loads((reports_b / "v19_claim_calibration_copy.json").read_text(encoding="utf-8"))
    for key in (
        "schema_id",
        "bundle_id",
        "bundle_hash",
        "bundle_hash_canonical_json_sha256",
        "source_bundle_sha256_raw",
        "copied_bundle_sha256_raw",
        "raw_hash_match",
    ):
        assert record_a[key] == record_b[key]


def test_v19_calibration_copy_refuses_overwrite_without_opt_in(tmp_path: Path) -> None:
    threshold_payload = {
        "v19_calibration_bundle": {
            "bundle_id": "v19_claim_calibration_bundle_v1",
        }
    }
    reports = tmp_path / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    run_p18_campaign._copy_v19_calibration_bundle_to_reports(
        reports_dir=reports,
        threshold_payload=threshold_payload,
    )
    try:
        run_p18_campaign._copy_v19_calibration_bundle_to_reports(
            reports_dir=reports,
            threshold_payload=threshold_payload,
        )
    except OSError as exc:
        assert "copy_allow_overwrite=true" in str(exc)
    else:
        raise AssertionError("expected overwrite refusal on second copy call")


def test_v19_calibration_copy_allows_overwrite_with_opt_in(tmp_path: Path) -> None:
    threshold_payload = {
        "v19_calibration_bundle": {
            "bundle_id": "v19_claim_calibration_bundle_v1",
            "copy_allow_overwrite": True,
        }
    }
    reports = tmp_path / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    run_p18_campaign._copy_v19_calibration_bundle_to_reports(
        reports_dir=reports,
        threshold_payload=threshold_payload,
    )
    second = run_p18_campaign._copy_v19_calibration_bundle_to_reports(
        reports_dir=reports,
        threshold_payload=threshold_payload,
    )
    assert second["bundle_id"] == "v19_claim_calibration_bundle_v1"
