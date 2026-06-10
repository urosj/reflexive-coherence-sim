from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section8_claim_lane_boundary as s8  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _make_claim_surface_lock(*, repo_root: Path, files: list[Path], lock_path: Path) -> Path:
    snapshot = {f.relative_to(repo_root).as_posix(): s8._sha256_path(f) for f in files}
    payload = {
        "schema_id": "v21_claim_surface_lock_v1",
        "snapshot_hash_sha256": f"sha256:{s8._canonical_hash(snapshot)}",
        "snapshot": dict(sorted(snapshot.items())),
    }
    return _write_json(lock_path, payload)


def _build_base_repo(tmp_path: Path) -> dict[str, Path]:
    repo = tmp_path / "repo"
    policy_ids = _write_json(
        repo / "experiments" / "scripts" / "manifests" / "p18_policy_ids_v1.json",
        {
            "schema_id": "p18_policy_ids_v1",
            "runtime_policy_ids": {
                "v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_v3",
                "v19_calibration_bundle_id": "v19_claim_calibration_bundle_v5",
                "baseline_health_policy_id_default": "p18_baseline_health_claim_v1",
            },
        },
    )
    thresholds = _write_json(
        repo / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json",
        {
            "schema_id": "p18_thresholds_v1",
            "v19_calibration_bundle": {
                "bundle_id": "v19_claim_calibration_bundle_v5",
                "path": "experiments/policies/calibration/v19/golden/v19_claim_calibration_bundle_v5.json",
            },
        },
    )
    lineage = _write_json(
        repo / "experiments" / "policies" / "lineage" / "v19" / "v19_lineage_freeze_v1.json",
        {"schema_id": "v19_lineage_freeze_v1", "family": "v19"},
    )
    calib = _write_json(
        repo / "experiments" / "policies" / "calibration" / "v19" / "golden" / "v19_claim_calibration_bundle_v5.json",
        {"schema_id": "v19_claim_calibration_bundle_v5", "family": "v19"},
    )
    sim_source = _write_text(
        repo / "simulations" / "active" / "simulation-v21-cuda.py",
        '\n'.join(
            [
                'SIM_FAMILY = "v21"',
                'V_GUARD_CLAIM_GATE_POLICY_ID = "v21_v_guard_claim_gate_disabled_explore_v1"',
            ]
        )
        + "\n",
    )
    explore_payload = _write_json(
        repo / "outputs" / "Sx" / "v21-clean-root" / "reports" / "packet.json",
        {
            "schema_id": "example_v1",
            "interpretation_scope": {"level": "A", "non_promotion": True},
            "sim_family": "v21",
            "policy_id": "v21_test_policy_v1",
        },
    )
    claim_files = [policy_ids, thresholds, lineage, calib]
    lock = _make_claim_surface_lock(
        repo_root=repo,
        files=claim_files,
        lock_path=repo / "experiments" / "policies" / "lineage" / "v19" / "locks" / "v19_claim_surface_lock_v1.json",
    )
    return {
        "repo": repo,
        "policy_ids": policy_ids,
        "sim_source": sim_source,
        "lock": lock,
        "explore_root": explore_payload.parents[2],
    }


def _build_report_from_repo(paths: dict[str, Path]) -> dict:
    repo = paths["repo"]
    return s8.build_report(
        repo_root=repo,
        sim_source_path=paths["sim_source"],
        policy_ids_manifest_path=paths["policy_ids"],
        claim_surface_lock_path=paths["lock"],
        claim_manifest_paths=[
            "experiments/scripts/manifests/p18_policy_ids_v1.json",
            "experiments/scripts/manifests/p18_thresholds_v1.json",
        ],
        claim_lineage_globs=[
            "experiments/policies/lineage/v19/*.json",
            "experiments/policies/calibration/v19/golden/*.json",
        ],
        explore_output_roots=[paths["explore_root"]],
    )


def test_build_report_passes_with_clean_boundary(tmp_path: Path) -> None:
    payload = _build_report_from_repo(_build_base_repo(tmp_path))
    hard = payload["hard_checks"]
    assert hard["all_pass"] is True
    assert hard["claim_surface_snapshot_matches_lock_hard_check_pass"] is True
    assert hard["v21_source_no_v19_claim_policy_id_hard_check_pass"] is True
    assert hard["v21_claim_gate_policy_scope_hard_check_pass"] is True
    assert hard["explore_outputs_no_claim_lane_id_contamination_hard_check_pass"] is True
    assert payload["fail_closed_reasons"] == []


def test_build_report_fails_on_v19_claim_policy_id_in_v21_source(tmp_path: Path) -> None:
    paths = _build_base_repo(tmp_path)
    paths["sim_source"].write_text(
        'SIM_FAMILY = "v21"\nV_GUARD_CLAIM_GATE_POLICY_ID = "v19_v_guard_claim_gate_pending_calibration"\n',
        encoding="utf-8",
    )
    payload = _build_report_from_repo(paths)
    assert payload["hard_checks"]["v21_source_no_v19_claim_policy_id_hard_check_pass"] is False
    assert payload["hard_checks"]["v21_claim_gate_policy_scope_hard_check_pass"] is False
    assert "v21 source contains disallowed v19/p19 claim policy id" in payload["fail_closed_reasons"]
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_on_v21_token_in_claim_surface(tmp_path: Path) -> None:
    paths = _build_base_repo(tmp_path)
    thresholds = paths["repo"] / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json"
    thresholds.write_text(
        json.dumps(
            {
                "schema_id": "p18_thresholds_v1",
                "bad_ref": "outputs/v21-claim-contamination",
            }
        )
        + "\n",
        encoding="utf-8",
    )
    lock = _make_claim_surface_lock(
        repo_root=paths["repo"],
        files=[
            paths["repo"] / "experiments" / "scripts" / "manifests" / "p18_policy_ids_v1.json",
            thresholds,
            paths["repo"] / "experiments" / "policies" / "lineage" / "v19" / "v19_lineage_freeze_v1.json",
            paths["repo"]
            / "experiments"
            / "policies"
            / "calibration"
            / "v19"
            / "golden"
            / "v19_claim_calibration_bundle_v5.json",
        ],
        lock_path=paths["lock"],
    )
    paths["lock"] = lock
    payload = _build_report_from_repo(paths)
    assert payload["hard_checks"]["claim_surface_no_v21_artifact_reference_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_on_explore_claim_lane_contamination(tmp_path: Path) -> None:
    paths = _build_base_repo(tmp_path)
    contam = paths["repo"] / "outputs" / "Sx" / "v21-clean-root" / "reports" / "contam.json"
    _write_json(
        contam,
        {
            "schema_id": "example_v1",
            "claim_lane_id": "accidental",
        },
    )
    payload = _build_report_from_repo(paths)
    assert payload["hard_checks"]["explore_outputs_no_claim_lane_id_contamination_hard_check_pass"] is False
    assert "explore outputs contaminated with claim-lane key" in payload["fail_closed_reasons"]
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_claim_surface_snapshot_drifts_from_lock(tmp_path: Path) -> None:
    paths = _build_base_repo(tmp_path)
    thresholds = paths["repo"] / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json"
    payload = json.loads(thresholds.read_text(encoding="utf-8"))
    payload["extra"] = "drift"
    thresholds.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    report = _build_report_from_repo(paths)
    assert report["hard_checks"]["claim_surface_snapshot_matches_lock_hard_check_pass"] is False
    assert "claim-lane surface drift detected (lock mismatch)" in report["fail_closed_reasons"]
    assert report["hard_checks"]["all_pass"] is False


def test_build_report_fails_on_explore_markdown_disallowed_policy_id(tmp_path: Path) -> None:
    paths = _build_base_repo(tmp_path)
    contam = paths["repo"] / "outputs" / "Sx" / "v21-clean-root" / "reports" / "summary.md"
    _write_text(contam, "Policy leak: p19_claim_calibration_policy_v3\n")
    payload = _build_report_from_repo(paths)
    assert payload["hard_checks"]["explore_outputs_no_v19_claim_policy_id_contamination_hard_check_pass"] is False
    assert "explore outputs contaminated with disallowed claim policy id" in payload["fail_closed_reasons"]
    assert payload["hard_checks"]["all_pass"] is False


def test_build_report_fails_when_v21_claim_gate_policy_scope_drifts(tmp_path: Path) -> None:
    paths = _build_base_repo(tmp_path)
    paths["sim_source"].write_text(
        'SIM_FAMILY = "v21"\nV_GUARD_CLAIM_GATE_POLICY_ID = "v21_misc_claim_gate_v1"\n',
        encoding="utf-8",
    )
    payload = _build_report_from_repo(paths)
    assert payload["hard_checks"]["v21_source_no_v19_claim_policy_id_hard_check_pass"] is True
    assert payload["hard_checks"]["v21_claim_gate_policy_scope_hard_check_pass"] is False
    assert "v21 claim-gate policy id scope drifted from explore-only boundary id" in payload["fail_closed_reasons"]
    assert payload["hard_checks"]["all_pass"] is False
