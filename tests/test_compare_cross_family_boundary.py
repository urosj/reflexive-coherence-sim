from __future__ import annotations

import json
import hashlib
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_p18_crosspaper_checks.py"


def _sha256_json(payload: dict[str, object]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _write_lock_manifest(path: Path, *, allow_cross_sim_family: bool) -> None:
    payload = {
        "campaign_id": "cross-family-boundary-smoke",
        "analysis_bundle_lineage_id": "lineage-v1",
        "envelope": {
            "envelope_hash": "envelope-hash-v1",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
        },
        "crosspaper": {
            "mode": "provisional",
            "required_papers": [13],
            "policy_id": "p18_crosspaper_policy_v1",
            "allow_cross_sim_family": allow_cross_sim_family,
        },
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _run_crosspaper(*, campaign_root: Path, lock_path: Path, mode: str = "claim") -> dict[str, str]:
    proc = subprocess.run(
        [
            sys.executable,
            str(RUNNER_PATH),
            "--manifest",
            str(lock_path),
            "--campaign-root",
            str(campaign_root),
            "--mode",
            mode,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    if not lines:
        raise AssertionError("Crosspaper runner produced no output")
    return {
        "stdout": proc.stdout,
        "status_line": lines[-1],
        "exit_code": str(proc.returncode),
    }


def _write_done(reports_dir: Path, subiter_id: str, manifest_hash: str, lineage: str, row_plan_hash: str) -> None:
    sim_identity = {
        "sim_family": "v19",
        "sim_version": "v19",
        "sim_script": "simulations/active/simulation-v19-cuda.py",
        "sim_script_name": "simulation-v19-cuda.py",
        "sim_script_hash": "v19-script-hash-smoke",
    }
    payload = {
        "subiter_id": subiter_id,
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "sim_identity": sim_identity,
    }
    if subiter_id == "1C":
        payload["row_plan_hash"] = row_plan_hash
    (reports_dir / f"{subiter_id}.done.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _setup_minimal_explore_root(campaign_root: Path, *, lock_path: Path, manifest_hash: str) -> None:
    reports_dir = campaign_root / "reports"
    stage1_dir = campaign_root / "stage1_fast"
    reports_dir.mkdir(parents=True, exist_ok=True)
    stage1_dir.mkdir(parents=True, exist_ok=True)

    lineage = "lineage-v1"
    envelope_hash = "envelope-hash-v1"
    row_plan_hash = "row-plan-v1"
    row_id = "row-1"
    required_done = ("1A", "1B", "1C", "1D", "2C1")
    for subiter_id in required_done:
        _write_done(reports_dir, subiter_id, manifest_hash, lineage, row_plan_hash)

    threshold_bundle_payload = {"bundle": "threshold-v1"}
    policy_bundle_payload = {"bundle": "policy-v1"}
    threshold_bundle_path = campaign_root / "manifest" / "threshold_bundle.json"
    policy_bundle_path = campaign_root / "manifest" / "policy_bundle.json"
    threshold_bundle_path.write_text(json.dumps(threshold_bundle_payload), encoding="utf-8")
    policy_bundle_path.write_text(json.dumps(policy_bundle_payload), encoding="utf-8")
    lock_payload = json.loads(lock_path.read_text(encoding="utf-8"))
    lock_payload["threshold_bundle"] = {
        "bundle_path": str(threshold_bundle_path),
        "bundle_hash": _sha256_json(threshold_bundle_payload),
    }
    lock_payload["policy_bundle"] = {
        "bundle_path": str(policy_bundle_path),
        "bundle_hash": _sha256_json(policy_bundle_payload),
    }
    lock_payload["fixed_knobs"] = {
        "closure_mode": "soft",
        "nonlocal_mode": "off",
        "domain_mode": "fixed",
    }
    lock_payload["envelope"].update(
        {
            "cell": "cell-c2",
            "init_field": "fields/cell-c2/init.npy",
            "nx": 64,
            "ny": 64,
            "dx": 0.1,
        }
    )
    lock_path.write_text(json.dumps(lock_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    bundle_hashes = lock_payload["threshold_bundle"]["bundle_hash"], lock_payload["policy_bundle"]["bundle_hash"]
    bundle_hashes_payload = {
        "threshold_bundle": bundle_hashes[0],
        "policy_bundle": bundle_hashes[1],
    }
    common_identity = {
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "row_plan_hash": row_plan_hash,
        "bundle_hashes": bundle_hashes_payload,
        "sim_identity": {
            "sim_family": "v19",
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "sim_script_name": "simulation-v19-cuda.py",
            "sim_script_hash": "v19-script-hash-smoke",
        },
    }

    campaign_digest = {
        **common_identity,
        "schema_id": "campaign_digest_v1",
        "claim_eligible": False,
    }
    campaign_verdict = {
        **common_identity,
        "schema_id": "campaign_verdict_v1",
        "claim_eligible": False,
    }
    promotion_report = {
        **common_identity,
        "schema_id": "promotion_report_v1",
        "stage2_selected_row_ids": [row_id],
        "ranked_rows": [{"row_id": row_id}],
    }
    analysis_bundle_resolved = {
        **common_identity,
        "schema_id": "analysis_bundle_resolved_v1",
    }
    scalar_series = {
        **common_identity,
        "schema_id": "scalar_series_v1",
    }
    stage1_rows = {
        "schema_id": "stage1_rows_v1",
        "rows": [
            {
                "row_id": row_id,
                "row_kind": "sweep",
                "seed": 1,
                "envelope_hash": envelope_hash,
                "metrics": {
                    "operator_shift_flag": False,
                },
                "row_result_path": "",
            }
        ],
    }
    operator_series = {
        **common_identity,
        "schema_id": "operator_series_v1",
        "rows": [
            {
                "row_id": row_id,
                "operator_metrics": {
                    "J_clamp_hit_fraction": 0.0,
                    "dt_adv_fallback_fraction": 0.0,
                },
            }
        ],
    }
    for name, payload in (
        ("campaign_digest.json", campaign_digest),
        ("campaign_verdict.json", campaign_verdict),
        ("promotion_report.json", promotion_report),
        ("2C1.analysis_bundle_resolved.json", analysis_bundle_resolved),
        ("2C1.scalar_series.json", scalar_series),
        ("2D1.operator_series.json", operator_series),
    ):
        (reports_dir / name).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (stage1_dir / "rows.json").write_text(json.dumps(stage1_rows, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def test_compare_blocks_cross_family_by_default(tmp_path: Path) -> None:
    campaign_root = tmp_path / "campaign-default-block"
    (campaign_root / "manifest").mkdir(parents=True, exist_ok=True)
    (campaign_root / "manifest" / "campaign_manifest_hash.txt").write_text("hash-v1\n", encoding="utf-8")
    lock_path = campaign_root / "manifest" / "campaign_manifest.lock.json"
    _write_lock_manifest(lock_path, allow_cross_sim_family=False)

    result = _run_crosspaper(campaign_root=campaign_root, lock_path=lock_path, mode="claim")
    payload = json.loads(result["status_line"])
    assert result["exit_code"] == "2"
    assert payload["status"] == "error"
    assert payload["failure_code"] == "failed_cross_family_compare_blocked"
    assert "campaign_sim_family=v19" in payload["message"]
    assert "reference_sim_family=v18" in payload["message"]


def test_compare_allows_cross_family_with_opt_in(tmp_path: Path) -> None:
    campaign_root = tmp_path / "campaign-opt-in"
    manifest_hash = "hash-v1"
    (campaign_root / "manifest").mkdir(parents=True, exist_ok=True)
    (campaign_root / "manifest" / "campaign_manifest_hash.txt").write_text(manifest_hash + "\n", encoding="utf-8")
    lock_path = campaign_root / "manifest" / "campaign_manifest.lock.json"
    _write_lock_manifest(lock_path, allow_cross_sim_family=True)
    _setup_minimal_explore_root(campaign_root, lock_path=lock_path, manifest_hash=manifest_hash)

    result = _run_crosspaper(campaign_root=campaign_root, lock_path=lock_path, mode="explore")
    payload = json.loads(result["status_line"])
    assert result["exit_code"] == "0"
    assert payload["status"] == "ok"
    verdict = json.loads((campaign_root / "reports" / "3B.crosspaper_verdict.json").read_text(encoding="utf-8"))
    digest = json.loads((campaign_root / "reports" / "campaign_digest.json").read_text(encoding="utf-8"))
    assert verdict["cross_family_opt_in"] is True
    assert verdict["campaign_sim_family"] == "v19"
    assert verdict["reference_sim_family"] == "v18"
    assert digest["crosspaper_verdict"]["cross_family_opt_in"] is True
