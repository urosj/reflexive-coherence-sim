#!/usr/bin/env python3
"""Paper-18 Sub-Iteration 3C nightly regression integrity runner."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MANIFEST = ROOT / "experiments/scripts/manifests/p18_campaign_manifest_v1.iter2a.example.json"
DEFAULT_POLICY = ROOT / "experiments/scripts/manifests/p18_nightly_policy_v1.json"
DEFAULT_GOLDEN = ROOT / "experiments/scripts/manifests/p18_golden_nightly_digest_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs" / "p18-nightly"
SUBITER_ID = "3C"
NIGHTLY_DIGEST_SCHEMA_ID = "p18_nightly_digest_v1"
NIGHTLY_GOLDEN_SCHEMA_ID = "p18_nightly_golden_digest_v1"
NIGHTLY_DIFF_SCHEMA_ID = "p18_nightly_digest_diff_v1"
NORMALIZATION_POLICY_ID = "p18_report_normalization_v1"

REPORT_NORMALIZATION_DROP_EXACT = {
    "generated_at",
    "timestamp",
    "promotion_report_hash",
    "row_result_hash_raw",
    "taxonomy_histogram",
    "operator_regime_histogram",
    "artifacts",
}
REPORT_NORMALIZATION_DROP_SUFFIXES = ("_path", "_paths")

ANALYSIS_INCONSISTENCY_CODES = {
    "failed_scalar_inconsistency",
    "failed_missing_metric_policy",
    "failed_nan_policy_violation",
    "failed_cross_lineage_aggregation_blocked",
    "failed_policy_id_mismatch",
    "failed_digest_consistency",
}
REQUIRED_ENVELOPE_KEYS = (
    "sim_script",
    "cell",
    "init_field",
    "nx",
    "ny",
    "dx",
    "steps_fast",
    "steps_long",
)


@dataclass
class NightlyError(Exception):
    failure_code: str
    message: str

    def __str__(self) -> str:
        return f"{self.failure_code}: {self.message}"



def _utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _normalize_payload_for_report_compare(value: Any) -> Any:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for key, item in value.items():
            if key in REPORT_NORMALIZATION_DROP_EXACT:
                continue
            if any(key.endswith(suffix) for suffix in REPORT_NORMALIZATION_DROP_SUFFIXES):
                continue
            out[key] = _normalize_payload_for_report_compare(item)
        return out
    if isinstance(value, list):
        return [_normalize_payload_for_report_compare(item) for item in value]
    return value


def _normalized_json_hash(payload: dict[str, Any]) -> str:
    return sha256_json(_normalize_payload_for_report_compare(payload))


def load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise NightlyError("failed_nightly_setup", f"Missing JSON: {path}") from exc
    except json.JSONDecodeError as exc:
        raise NightlyError("failed_nightly_setup", f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise NightlyError("failed_nightly_setup", f"JSON object required: {path}")
    return payload


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n", encoding="utf-8")


def _clear_failure_artifacts(*, reports_dir: Path, subiter_id: str) -> None:
    for path in (
        reports_dir / f"{subiter_id}.failure.json",
        reports_dir / "failure_code.txt",
    ):
        if path.exists():
            path.unlink()


def _write_failure(
    *,
    reports_dir: Path,
    subiter_id: str,
    failure_code: str,
    message: str,
    manifest_hash: str | None,
    analysis_bundle_lineage_id: str | None,
    run_root: Path,
    nightly_digest_path: Path,
    nightly_diff_path: Path,
) -> None:
    done_path = reports_dir / f"{subiter_id}.done.json"
    if done_path.exists():
        done_path.unlink()
    payload = {
        "subiter_id": subiter_id,
        "status": "error",
        "failure_code": failure_code,
        "message": message,
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": analysis_bundle_lineage_id,
        "timestamp": _utc_now_iso(),
        "nightly_digest_path": str(nightly_digest_path),
        "nightly_diff_path": str(nightly_diff_path),
        "run_root": str(run_root),
    }
    write_json(reports_dir / f"{subiter_id}.failure.json", payload)
    (reports_dir / "failure_code.txt").write_text(failure_code + "\n", encoding="utf-8")


def _parse_json_stdout(stdout: str) -> dict[str, Any]:
    lines = [line.strip() for line in stdout.splitlines() if line.strip()]
    if not lines:
        return {}
    candidate = lines[-1]
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _classify_command_failure(*, step: str, failure_code: str | None) -> str:
    fc = str(failure_code or "")
    if step in {"analysis", "analysis-stage", "taxonomy", "operator-diagnostics", "operator-diagnostics-exploration"} and fc in ANALYSIS_INCONSISTENCY_CODES:
        return "failed_analysis_inconsistency"
    if step in {"boundary-probes", "crosspaper"}:
        return "failed_crosspaper_change"
    return "failed_execution"


def _run_cmd(
    *,
    cmd: list[str],
    log_path: Path,
    cwd: Path,
    env: dict[str, str],
    step: str,
) -> dict[str, Any]:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(proc.stdout, encoding="utf-8")
    parsed = _parse_json_stdout(proc.stdout)
    if proc.returncode != 0:
        classified = _classify_command_failure(step=step, failure_code=str(parsed.get("failure_code") or ""))
        failure_code = str(parsed.get("failure_code") or "unknown")
        raise NightlyError(
            classified,
            (
                f"step={step} exit={proc.returncode} failure_code={failure_code} "
                f"log={log_path}"
            ),
        )
    return parsed


def _mk_run_root(*, out_root: Path, run_id: str | None) -> Path:
    ts = run_id if run_id else time.strftime("%Y%m%d-%H%M%S")
    run_root = out_root / ts
    if run_root.exists():
        raise NightlyError("failed_nightly_setup", f"Nightly run root already exists: {run_root}")
    run_root.mkdir(parents=True, exist_ok=False)
    return run_root


def _apply_retention(*, out_root: Path, keep_last: int) -> None:
    if keep_last <= 0 or not out_root.exists():
        return
    run_dirs = [path for path in out_root.iterdir() if path.is_dir()]
    run_dirs.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    for stale_dir in run_dirs[keep_last:]:
        shutil.rmtree(stale_dir, ignore_errors=True)


def _resolve_comparison_mode(*, requested_mode: str, simulator_executed: bool, execution_mode: str) -> str:
    if requested_mode != "auto":
        return requested_mode
    if (not simulator_executed) and ("synthetic" in execution_mode):
        return "synthetic_strict_hash"
    return "simulator_stage2_set"


def _resolve_promotion_compare_strategy(*, resolved_mode: str, simulator_require_top1_match: bool) -> str:
    if resolved_mode == "synthetic_strict_hash":
        return "hash"
    if resolved_mode == "simulator_stage2_set":
        return "stage2_set+top1" if simulator_require_top1_match else "stage2_set"
    return "unknown"


def _resolve_crosspaper_compare_strategy(*, compare_crosspaper_mode: str) -> str:
    if compare_crosspaper_mode == "off":
        return "disabled"
    if compare_crosspaper_mode == "mapping_only":
        return "mapping_hash"
    return "verdict_hash"


def _mismatch(*, key_path: str, category: str, expected: Any, observed: Any) -> dict[str, Any]:
    return {
        "key_path": key_path,
        "key": key_path,
        "category": category,
        "expected": expected,
        "observed": observed,
    }


def _mismatch_category_counts(mismatches: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in mismatches:
        category = str(item.get("category") or "unknown")
        counts[category] = counts.get(category, 0) + 1
    return counts


def _crosspaper_artifact_candidates(*, run_mode: str) -> list[tuple[Path, Path]]:
    reports = Path("reports")
    return [
        (reports / "3B.crosspaper_verdict.json", reports / "3B.crosspaper_envelope_mapping.json"),
    ]


def _load_optional_explore_taxonomy_digest_payload(
    *,
    campaign_root: Path,
    manifest_hash: str,
    analysis_bundle_lineage_id: str,
    envelope_hash: str,
    expected_bundle_hashes: dict[str, str],
) -> dict[str, Any]:
    reports_dir = campaign_root / "reports"
    done_path = reports_dir / "2B.explore.done.json"
    taxonomy_path = reports_dir / "2B.explore_taxonomy.json"
    done_exists = done_path.exists()
    taxonomy_exists = taxonomy_path.exists()
    if not done_exists and not taxonomy_exists:
        return {"present": False}
    if done_exists != taxonomy_exists:
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            (
                "Explore taxonomy artifacts are partial; require both "
                "reports/2B.explore.done.json and reports/2B.explore_taxonomy.json"
            ),
        )
    done_payload = load_json(done_path)
    taxonomy_payload = load_json(taxonomy_path)

    if str(done_payload.get("subiter_id") or "") != "2B.explore":
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore.done.json subiter_id must be '2B.explore'",
        )
    for label, payload in (
        ("2B.explore.done.json", done_payload),
        ("2B.explore_taxonomy.json", taxonomy_payload),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash != manifest_hash:
            raise NightlyError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} manifest_hash mismatch against campaign identity",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage != analysis_bundle_lineage_id:
            raise NightlyError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} analysis_bundle_lineage_id mismatch against campaign identity",
            )
        payload_envelope_hash = str(payload.get("envelope_hash") or "")
        if payload_envelope_hash and payload_envelope_hash != envelope_hash:
            raise NightlyError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} envelope_hash mismatch against campaign identity",
            )
        taxonomy_mode = str(payload.get("taxonomy_mode") or "")
        if taxonomy_mode != "exploration_non_claim":
            raise NightlyError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} taxonomy_mode must be exploration_non_claim",
            )
        if payload.get("claim_eligible") is not False:
            raise NightlyError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} claim_eligible must be false",
            )
        observed_bundle_hashes = _bundle_hashes_view(payload.get("bundle_hashes"))
        if any(observed_bundle_hashes.values()) and observed_bundle_hashes != expected_bundle_hashes:
            raise NightlyError(
                "failed_prerequisite_mismatch_2B_explore",
                (
                    f"{label} bundle_hashes mismatch against lock manifest: "
                    f"expected={expected_bundle_hashes} observed={observed_bundle_hashes}"
                ),
            )

    taxonomy_rows = taxonomy_payload.get("rows")
    if not isinstance(taxonomy_rows, list):
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore_taxonomy.json rows must be a list",
        )
    policy_id = str(taxonomy_payload.get("taxonomy_policy_id") or "")
    policy_hash = str(taxonomy_payload.get("taxonomy_policy_hash") or "")
    if not policy_id or not policy_hash:
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore_taxonomy.json must include taxonomy_policy_id and taxonomy_policy_hash",
        )
    done_taxonomy_hash = str(done_payload.get("taxonomy_hash") or "")
    observed_taxonomy_hash = str(taxonomy_payload.get("taxonomy_hash") or "")
    if done_taxonomy_hash and observed_taxonomy_hash and done_taxonomy_hash != observed_taxonomy_hash:
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            (
                "2B.explore taxonomy_hash mismatch between done payload and taxonomy payload: "
                f"done={done_taxonomy_hash} taxonomy={observed_taxonomy_hash}"
            ),
        )
    done_row_plan_hash = str(done_payload.get("row_plan_hash") or "")
    taxonomy_row_plan_hash = str(taxonomy_payload.get("row_plan_hash") or "")
    if not done_row_plan_hash or not taxonomy_row_plan_hash:
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore artifacts must include row_plan_hash in done and taxonomy payloads",
        )
    if done_row_plan_hash != taxonomy_row_plan_hash:
        raise NightlyError(
            "failed_prerequisite_mismatch_2B_explore",
            (
                "2B.explore row_plan_hash mismatch between done payload and taxonomy payload: "
                f"done={done_row_plan_hash} taxonomy={taxonomy_row_plan_hash}"
            ),
        )
    return {
        "present": True,
        "subiter_id": "2B.explore",
        "taxonomy_mode": "exploration_non_claim",
        "claim_eligible": False,
        "taxonomy_policy_id": policy_id,
        "taxonomy_policy_hash": policy_hash,
        "taxonomy_hash": observed_taxonomy_hash or done_taxonomy_hash,
        "taxonomy_histogram": (
            taxonomy_payload.get("taxonomy_histogram")
            if isinstance(taxonomy_payload.get("taxonomy_histogram"), dict)
            else {}
        ),
        "row_count": len(taxonomy_rows),
    }


def _write_finalists_from_promotion(*, campaign_root: Path) -> Path:
    promotion = load_json(campaign_root / "reports" / "promotion_report.json")
    stage2_row_ids = [
        str(item)
        for item in (promotion.get("stage2_selected_row_ids") or [])
        if str(item)
    ]
    if not stage2_row_ids:
        raise NightlyError("failed_execution", "promotion_report.stage2_selected_row_ids is empty")
    finalists_payload = {
        "schema_id": "p18_boundary_probe_finalists_v1",
        "source": "promotion_report.stage2_selected_row_ids",
        "row_ids": stage2_row_ids,
    }
    finalists_path = campaign_root / "reports" / "3A.finalists.json"
    write_json(finalists_path, finalists_payload)
    return finalists_path


def _collect_nightly_digest(
    *,
    campaign_root: Path,
    subiter_id: str,
    run_mode: str,
    profile: str,
    compare_crosspaper_mode: str,
    policy_id: str,
    comparison_mode_id: str,
) -> dict[str, Any]:
    manifest_hash = (campaign_root / "manifest" / "campaign_manifest_hash.txt").read_text(encoding="utf-8").strip()
    lock_payload = load_json(campaign_root / "manifest" / "campaign_manifest.lock.json")
    campaign_digest = load_json(campaign_root / "reports" / "campaign_digest.json")
    campaign_verdict = load_json(campaign_root / "reports" / "campaign_verdict.json")
    promotion_report = load_json(campaign_root / "reports" / "promotion_report.json")

    ranked_rows = promotion_report.get("ranked_rows")
    top1_row_id = ""
    if isinstance(ranked_rows, list) and ranked_rows and isinstance(ranked_rows[0], dict):
        top1_row_id = str(ranked_rows[0].get("row_id") or "")
    stage2_set = sorted(str(x) for x in (promotion_report.get("stage2_selected_row_ids") or []) if str(x))

    digest_without_crosspaper = dict(campaign_digest)
    digest_without_crosspaper.pop("crosspaper_verdict", None)
    expected_bundle_hashes = {
        "policy_bundle": str(((lock_payload.get("policy_bundle") or {}).get("bundle_hash") or "")),
        "threshold_bundle": str(((lock_payload.get("threshold_bundle") or {}).get("bundle_hash") or "")),
    }
    sim_identity = _sim_identity_from_lock(lock_payload)

    out: dict[str, Any] = {
        "schema_id": NIGHTLY_DIGEST_SCHEMA_ID,
        "normalization_policy_id": NORMALIZATION_POLICY_ID,
        "subiter_id": subiter_id,
        "policy_id": policy_id,
        "comparison_mode_id": comparison_mode_id,
        "profile": profile,
        "run_mode": run_mode,
        "compare_crosspaper_mode": compare_crosspaper_mode,
        "campaign_id": str(lock_payload.get("campaign_id") or ""),
        "sim_family": sim_identity["sim_family"],
        "sim_version": sim_identity["sim_version"],
        "sim_script_name": sim_identity["sim_script_name"],
        "sim_script_hash": sim_identity["sim_script_hash"],
        "sim_identity": sim_identity,
        "manifest_hash": manifest_hash,
        "envelope_hash": str((lock_payload.get("envelope") or {}).get("envelope_hash") or ""),
        "analysis_bundle_lineage_id": str(lock_payload.get("analysis_bundle_lineage_id") or ""),
        "row_plan_hash": str(campaign_digest.get("row_plan_hash") or ""),
        "bundle_hashes": {
            "policy_bundle": expected_bundle_hashes["policy_bundle"],
            "threshold_bundle": expected_bundle_hashes["threshold_bundle"],
        },
        "bundle_ids": {
            "policy_bundle": str(((lock_payload.get("policy_bundle") or {}).get("bundle_id") or "")),
            "threshold_bundle": str(((lock_payload.get("threshold_bundle") or {}).get("bundle_id") or "")),
        },
        "execution_mode": str(campaign_verdict.get("execution_mode") or campaign_digest.get("execution_mode") or ""),
        "simulator_executed": bool(campaign_verdict.get("simulator_executed")),
        "baseline_health_status": str(campaign_verdict.get("baseline_health_status") or ""),
        "baseline_health_policy_id": str(
            campaign_verdict.get("baseline_health_policy_id")
            or campaign_digest.get("baseline_health_policy_id")
            or lock_payload.get("baseline_health_policy_id")
            or ""
        ),
        "claim_eligible": bool(
            campaign_verdict.get("claim_eligible")
            if campaign_verdict.get("claim_eligible") is not None
            else campaign_digest.get("claim_eligible")
        ),
        "promotion_report_hash_normalized": _normalized_json_hash(promotion_report),
        "campaign_verdict_hash_normalized": _normalized_json_hash(campaign_verdict),
        "campaign_digest_hash_normalized": _normalized_json_hash(campaign_digest),
        "campaign_digest_hash_normalized_wo_crosspaper": _normalized_json_hash(digest_without_crosspaper),
        "stage2_selected_row_ids_set": stage2_set,
        "top1_row_id": top1_row_id,
        "counts": campaign_digest.get("counts") if isinstance(campaign_digest.get("counts"), dict) else {},
        "taxonomy_histogram": campaign_digest.get("taxonomy_histogram") if isinstance(campaign_digest.get("taxonomy_histogram"), dict) else {},
        "crosspaper": {
            "present": False,
            "status": "not_run",
        },
        "explore_taxonomy": {
            "present": False,
        },
    }
    if run_mode == "explore":
        out["explore_taxonomy"] = _load_optional_explore_taxonomy_digest_payload(
            campaign_root=campaign_root,
            manifest_hash=manifest_hash,
            analysis_bundle_lineage_id=str(lock_payload.get("analysis_bundle_lineage_id") or ""),
            envelope_hash=str((lock_payload.get("envelope") or {}).get("envelope_hash") or ""),
            expected_bundle_hashes=expected_bundle_hashes,
        )

    cp_verdict_path: Path | None = None
    cp_mapping_path: Path | None = None
    for verdict_rel, mapping_rel in _crosspaper_artifact_candidates(run_mode=run_mode):
        candidate_verdict = campaign_root / verdict_rel
        candidate_mapping = campaign_root / mapping_rel
        if candidate_verdict.exists() and candidate_mapping.exists():
            cp_verdict_path = candidate_verdict
            cp_mapping_path = candidate_mapping
            break
    if cp_verdict_path is not None and cp_mapping_path is not None:
        cp_verdict = load_json(cp_verdict_path)
        cp_mapping = load_json(cp_mapping_path)
        out["crosspaper"] = {
            "present": True,
            "status": str(cp_verdict.get("status") or ""),
            "crosspaper_mode": str(cp_verdict.get("crosspaper_mode") or ""),
            "crosspaper_verdict_hash": str(cp_verdict.get("crosspaper_verdict_hash") or ""),
            "crosspaper_mapping_hash": str(cp_mapping.get("mapping_hash") or ""),
            "crosspaper_verdict_hash_normalized": _normalized_json_hash(cp_verdict),
            "crosspaper_mapping_hash_normalized": _normalized_json_hash(cp_mapping),
            "subiter_id": str(cp_verdict.get("subiter_id") or ""),
        }
    return out


def _bundle_hashes_view(value: Any) -> dict[str, str]:
    if not isinstance(value, dict):
        value = {}
    return {
        "policy_bundle": str(value.get("policy_bundle") or ""),
        "threshold_bundle": str(value.get("threshold_bundle") or ""),
    }


def _bundle_ids_view(value: Any) -> dict[str, str]:
    if not isinstance(value, dict):
        value = {}
    return {
        "policy_bundle": str(value.get("policy_bundle") or ""),
        "threshold_bundle": str(value.get("threshold_bundle") or ""),
    }


def _infer_sim_family_from_lock(lock_payload: dict[str, Any]) -> str:
    envelope = lock_payload.get("envelope")
    if not isinstance(envelope, dict):
        return "unknown"
    declared = str(lock_payload.get("sim_family") or envelope.get("sim_family") or "").strip().lower()
    if declared:
        return declared
    sim_script = Path(str(envelope.get("sim_script") or "")).name.lower()
    if sim_script.startswith("simulation-v19"):
        return "v19"
    if sim_script.startswith("simulation-v18"):
        return "v18"
    if sim_script.startswith("simulation-v"):
        digits: list[str] = []
        for char in sim_script[len("simulation-v") :]:
            if char.isdigit():
                digits.append(char)
                continue
            break
        if digits:
            return "v" + "".join(digits)
    return "unknown"


def _sim_identity_from_lock(lock_payload: dict[str, Any]) -> dict[str, str]:
    envelope = lock_payload.get("envelope")
    if not isinstance(envelope, dict):
        envelope = {}
    sim_script = str(envelope.get("sim_script") or "")
    sim_family = _infer_sim_family_from_lock(lock_payload)
    sim_version = str(lock_payload.get("sim_version") or sim_family or "unknown")
    return {
        "sim_family": sim_family,
        "sim_version": sim_version,
        "sim_script": sim_script,
        "sim_script_name": str(envelope.get("sim_script_name") or Path(sim_script).name),
        "sim_script_hash": str(envelope.get("sim_script_hash") or ""),
    }


def _envelope_hash_inputs_from_lock(lock_payload: dict[str, Any]) -> dict[str, Any]:
    envelope = lock_payload.get("envelope")
    if not isinstance(envelope, dict):
        raise NightlyError("failed_nightly_setup", "lock payload missing envelope object")
    out: dict[str, Any] = {}
    for key in REQUIRED_ENVELOPE_KEYS:
        if key not in envelope:
            raise NightlyError("failed_nightly_setup", f"lock payload envelope missing key {key!r}")
        out[key] = envelope[key]
    out["simulator_lane"] = _infer_sim_family_from_lock(lock_payload)
    return out


def _manifest_hash_from_lock(lock_payload: dict[str, Any]) -> str:
    payload = copy.deepcopy(lock_payload)
    threshold_bundle = payload.get("threshold_bundle")
    if isinstance(threshold_bundle, dict):
        threshold_bundle.pop("bundle_path", None)
    policy_bundle = payload.get("policy_bundle")
    if isinstance(policy_bundle, dict):
        policy_bundle.pop("bundle_path", None)
    return sha256_json(payload)


def _prepare_locked_manifest_root(
    *,
    lock_source_path: Path,
    campaign_root: Path,
) -> dict[str, str]:
    lock_payload = load_json(lock_source_path)
    manifest_hash = _manifest_hash_from_lock(lock_payload)
    envelope_inputs = _envelope_hash_inputs_from_lock(lock_payload)
    envelope_hash_observed = str(((lock_payload.get("envelope") or {}).get("envelope_hash") or ""))
    envelope_hash_expected = sha256_json(envelope_inputs)
    if envelope_hash_observed and envelope_hash_observed != envelope_hash_expected:
        raise NightlyError(
            "failed_nightly_setup",
            (
                "manifest-lock envelope_hash mismatch against canonical inputs: "
                f"observed={envelope_hash_observed} expected={envelope_hash_expected}"
            ),
        )
    envelope_hash = envelope_hash_observed or envelope_hash_expected

    manifest_dir = campaign_root / "manifest"
    reports_dir = campaign_root / "reports"
    write_json(manifest_dir / "campaign_manifest.lock.json", lock_payload)
    (manifest_dir / "campaign_manifest_hash.txt").write_text(manifest_hash + "\n", encoding="utf-8")
    write_json(manifest_dir / "envelope_hash_inputs.json", envelope_inputs)
    (manifest_dir / "envelope_hash.txt").write_text(envelope_hash + "\n", encoding="utf-8")
    done_payload = {
        "subiter_id": "1A",
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": str(lock_payload.get("analysis_bundle_lineage_id") or ""),
        "timestamp": _utc_now_iso(),
        "envelope_hash": envelope_hash,
        "sim_identity": _sim_identity_from_lock(lock_payload),
        "source": "manifest_lock_json",
        "source_lock_path": str(lock_source_path.resolve()),
    }
    write_json(reports_dir / "1A.done.json", done_payload)
    return {
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": str(lock_payload.get("analysis_bundle_lineage_id") or ""),
    }


def _compare_digests(
    *,
    observed: dict[str, Any],
    golden: dict[str, Any],
    comparison_mode: str,
    comparison_mode_resolved: str,
    compare_crosspaper_mode: str,
    simulator_require_top1_match: bool,
    allow_cross_sim_family_compare: bool,
) -> list[dict[str, Any]]:
    mismatches: list[dict[str, Any]] = []

    for key in ("schema_id", "normalization_policy_id"):
        expected = golden.get(key)
        observed_value = observed.get(key)
        if expected != observed_value:
            mismatches.append(_mismatch(key_path=key, category="schema", expected=expected, observed=observed_value))
    if mismatches:
        return mismatches

    observed_sim_family = str(observed.get("sim_family") or "").strip().lower()
    golden_sim_family = str(golden.get("sim_family") or "").strip().lower()
    if (
        observed_sim_family
        and golden_sim_family
        and observed_sim_family != golden_sim_family
        and (not allow_cross_sim_family_compare)
    ):
        mismatches.append(
            _mismatch(
                key_path="sim_family",
                category="cross_family",
                expected=golden_sim_family,
                observed=observed_sim_family,
            )
        )
        return mismatches

    identity_keys = (
        "run_mode",
        "campaign_id",
        "manifest_hash",
        "envelope_hash",
        "analysis_bundle_lineage_id",
        "row_plan_hash",
        "baseline_health_policy_id",
        "claim_eligible",
    )
    for key in identity_keys:
        expected = golden.get(key)
        observed_value = observed.get(key)
        if expected != observed_value:
            mismatches.append(_mismatch(key_path=key, category="identity", expected=expected, observed=observed_value))
    if _bundle_hashes_view(golden.get("bundle_hashes")) != _bundle_hashes_view(observed.get("bundle_hashes")):
        mismatches.append(
            _mismatch(
                key_path="bundle_hashes",
                category="identity",
                expected=_bundle_hashes_view(golden.get("bundle_hashes")),
                observed=_bundle_hashes_view(observed.get("bundle_hashes")),
            )
        )
    if _bundle_ids_view(golden.get("bundle_ids")) != _bundle_ids_view(observed.get("bundle_ids")):
        mismatches.append(
            _mismatch(
                key_path="bundle_ids",
                category="identity",
                expected=_bundle_ids_view(golden.get("bundle_ids")),
                observed=_bundle_ids_view(observed.get("bundle_ids")),
            )
        )
    if any(item["category"] == "identity" for item in mismatches):
        return mismatches

    effective_mode = comparison_mode_resolved

    if effective_mode == "synthetic_strict_hash":
        digest_key = (
            "campaign_digest_hash_normalized"
            if compare_crosspaper_mode != "off"
            else "campaign_digest_hash_normalized_wo_crosspaper"
        )
        for key in (
            "promotion_report_hash_normalized",
            "campaign_verdict_hash_normalized",
            digest_key,
        ):
            if golden.get(key) != observed.get(key):
                mismatches.append(
                    _mismatch(
                        key_path=key,
                        category="promotion",
                        expected=golden.get(key),
                        observed=observed.get(key),
                    )
                )
    elif effective_mode == "simulator_stage2_set":
        expected_set = sorted(str(x) for x in (golden.get("stage2_selected_row_ids_set") or []) if str(x))
        observed_set = sorted(str(x) for x in (observed.get("stage2_selected_row_ids_set") or []) if str(x))
        if expected_set != observed_set:
            mismatches.append(
                _mismatch(
                    key_path="stage2_selected_row_ids_set",
                    category="promotion",
                    expected=expected_set,
                    observed=observed_set,
                )
            )
        if simulator_require_top1_match:
            if str(golden.get("top1_row_id") or "") != str(observed.get("top1_row_id") or ""):
                mismatches.append(
                    _mismatch(
                        key_path="top1_row_id",
                        category="promotion",
                        expected=str(golden.get("top1_row_id") or ""),
                        observed=str(observed.get("top1_row_id") or ""),
                    )
                )
    else:
        raise NightlyError("failed_nightly_setup", f"Unsupported comparison mode: {effective_mode}")

    expected_crosspaper = golden.get("crosspaper") if isinstance(golden.get("crosspaper"), dict) else {}
    observed_crosspaper = observed.get("crosspaper") if isinstance(observed.get("crosspaper"), dict) else {}
    if compare_crosspaper_mode != "off":
        if bool(expected_crosspaper.get("present")) != bool(observed_crosspaper.get("present")):
            mismatches.append(
                _mismatch(
                    key_path="crosspaper.present",
                    category="crosspaper",
                    expected=bool(expected_crosspaper.get("present")),
                    observed=bool(observed_crosspaper.get("present")),
                )
            )
        elif bool(observed_crosspaper.get("present")):
            if compare_crosspaper_mode == "mapping_only":
                key = "crosspaper_mapping_hash_normalized"
            else:
                key = "crosspaper_verdict_hash_normalized"
            if str(expected_crosspaper.get(key) or "") != str(observed_crosspaper.get(key) or ""):
                mismatches.append(
                    _mismatch(
                        key_path=f"crosspaper.{key}",
                        category="crosspaper",
                        expected=str(expected_crosspaper.get(key) or ""),
                        observed=str(observed_crosspaper.get(key) or ""),
                    )
                )

    if str(golden.get("baseline_health_status") or "") != str(observed.get("baseline_health_status") or ""):
        mismatches.append(
            _mismatch(
                key_path="baseline_health_status",
                category="promotion",
                expected=str(golden.get("baseline_health_status") or ""),
                observed=str(observed.get("baseline_health_status") or ""),
            )
        )

    if str(observed.get("run_mode") or "") == "explore":
        expected_explore_tax = golden.get("explore_taxonomy") if isinstance(golden.get("explore_taxonomy"), dict) else {}
        observed_explore_tax = observed.get("explore_taxonomy") if isinstance(observed.get("explore_taxonomy"), dict) else {}
        if bool(expected_explore_tax.get("present")) != bool(observed_explore_tax.get("present")):
            mismatches.append(
                _mismatch(
                    key_path="explore_taxonomy.present",
                    category="identity",
                    expected=bool(expected_explore_tax.get("present")),
                    observed=bool(observed_explore_tax.get("present")),
                )
            )
        elif bool(observed_explore_tax.get("present")):
            for key in ("taxonomy_mode", "taxonomy_policy_id", "taxonomy_policy_hash", "taxonomy_hash"):
                if str(expected_explore_tax.get(key) or "") != str(observed_explore_tax.get(key) or ""):
                    mismatches.append(
                        _mismatch(
                            key_path=f"explore_taxonomy.{key}",
                            category="identity",
                            expected=str(expected_explore_tax.get(key) or ""),
                            observed=str(observed_explore_tax.get(key) or ""),
                        )
                    )

    return mismatches


def _failure_code_from_mismatches(mismatches: list[dict[str, Any]]) -> str:
    categories = {str(item.get("category") or "") for item in mismatches}
    if "schema" in categories:
        return "failed_nightly_schema_mismatch"
    if "cross_family" in categories:
        return "failed_cross_family_compare_blocked"
    if "identity" in categories:
        return "failed_identity_drift"
    if "crosspaper" in categories:
        return "failed_crosspaper_change"
    if "promotion" in categories:
        return "failed_promotion_change"
    return "failed_regression_integrity"


def _load_policy(path: Path) -> dict[str, Any]:
    payload = load_json(path)
    if str(payload.get("schema_id") or "") != "p18_nightly_policy_v1":
        raise NightlyError("failed_nightly_setup", f"Unsupported nightly policy schema: {path}")
    return payload


def _resolve_golden_digest_path(
    *,
    explicit_path: Path | None,
    policy: dict[str, Any],
    lock_payload: dict[str, Any],
    run_mode: str,
) -> Path:
    if explicit_path is not None:
        return explicit_path.resolve()

    mapping = policy.get("golden_digest_by_sim_family")
    if isinstance(mapping, dict):
        sim_family = _infer_sim_family_from_lock(lock_payload)
        if run_mode == "claim" and sim_family in {"", "unknown"}:
            raise NightlyError(
                "failed_nightly_setup",
                "Claim-mode golden selection requires explicit/known sim_family in lock payload.",
            )
        candidate_raw = mapping.get(sim_family)
        if not isinstance(candidate_raw, str) or not candidate_raw.strip():
            candidate_raw = mapping.get("default")
        if isinstance(candidate_raw, str) and candidate_raw.strip():
            candidate = Path(candidate_raw.strip())
            if not candidate.is_absolute():
                candidate = ROOT / candidate
            return candidate.resolve()

    return DEFAULT_GOLDEN.resolve()


def _load_golden(path: Path) -> dict[str, Any]:
    payload = load_json(path)
    if str(payload.get("schema_id") or "") != NIGHTLY_GOLDEN_SCHEMA_ID:
        raise NightlyError("failed_nightly_setup", f"Unsupported golden digest schema: {path}")
    expected = payload.get("expected")
    if not isinstance(expected, dict):
        raise NightlyError("failed_nightly_setup", "Golden digest missing expected object")
    if not str(expected.get("schema_id") or ""):
        raise NightlyError("failed_nightly_setup", "Golden digest expected.schema_id is required")
    if not str(expected.get("normalization_policy_id") or ""):
        raise NightlyError("failed_nightly_setup", "Golden digest expected.normalization_policy_id is required")
    expected_payload_sha256 = payload.get("expected_payload_sha256")
    if expected_payload_sha256 is not None:
        expected_payload_sha256 = str(expected_payload_sha256).strip().lower()
        computed = sha256_json(expected)
        if expected_payload_sha256 != computed:
            raise NightlyError(
                "failed_nightly_setup",
                (
                    "Golden digest expected_payload_sha256 mismatch: "
                    f"declared={expected_payload_sha256} computed={computed} path={path}"
                ),
            )
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-json", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--manifest-lock-json", type=Path, default=None)
    parser.add_argument("--policy-json", type=Path, default=DEFAULT_POLICY)
    parser.add_argument("--golden-digest-json", type=Path, default=None)
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT)
    parser.add_argument("--run-id", type=str, default=None)
    parser.add_argument("--python-bin", type=str, default=str(ROOT / "venv" / "bin" / "python"))
    parser.add_argument("--profile", choices=("core", "full"), default=None)
    parser.add_argument(
        "--comparison-mode",
        choices=("auto", "synthetic_strict_hash", "simulator_stage2_set"),
        default=None,
    )
    parser.add_argument(
        "--compare-crosspaper-mode",
        choices=("off", "mapping_only", "verdict_hash"),
        default=None,
    )
    parser.add_argument(
        "--execution-backend",
        choices=("synthetic", "simulator"),
        default="synthetic",
    )
    parser.add_argument(
        "--mode",
        choices=("claim", "explore"),
        default="claim",
        help="Nightly execution mode. claim runs claim-path phases; explore runs exploration-path phases.",
    )
    parser.add_argument("--sim-python-bin", type=str, default=None)
    parser.add_argument("--simulator-storage-mode", choices=("memory", "disk"), default="memory")
    parser.add_argument("--simulator-snapshot-interval", type=int, default=100)
    parser.add_argument("--simulator-timeout-seconds", type=int, default=0)
    parser.add_argument("--simulator-require-knob-application", action="store_true")
    parser.add_argument("--retain-last", type=int, default=None)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    manifest_hash_for_failure: str | None = None
    lineage_for_failure: str | None = None
    run_root: Path | None = None
    nightly_digest_path: Path | None = None
    nightly_diff_path: Path | None = None
    reports_dir: Path | None = None
    retain_last = 0

    try:
        policy = _load_policy(args.policy_json.resolve())

        profile = args.profile or str(policy.get("default_profile") or "core")
        if profile not in {"core", "full"}:
            raise NightlyError("failed_nightly_setup", f"Unsupported profile: {profile}")

        comparison_mode = args.comparison_mode or str(policy.get("comparison_mode_default") or "auto")
        compare_crosspaper_mode = (
            args.compare_crosspaper_mode
            or str(((policy.get("crosspaper_compare_mode_by_profile") or {}).get(profile) or "off"))
        )
        simulator_require_top1_match = bool(
            (policy.get("simulator_promotion_policy") or {}).get("require_top1_match", True)
        )
        allow_cross_sim_family_compare = policy.get("allow_cross_sim_family_compare", False)
        if not isinstance(allow_cross_sim_family_compare, bool):
            raise NightlyError(
                "failed_nightly_setup",
                "nightly policy allow_cross_sim_family_compare must be boolean",
            )
        retain_last = int(args.retain_last if args.retain_last is not None else policy.get("retention_keep_last", 0))
        run_mode = str(args.mode or "claim")

        run_root = _mk_run_root(out_root=args.out_root.resolve(), run_id=args.run_id)
        reports_dir = run_root / "reports"
        logs_dir = run_root / "logs"
        reports_dir.mkdir(parents=True, exist_ok=True)
        logs_dir.mkdir(parents=True, exist_ok=True)
        nightly_digest_path = run_root / "nightly_digest.json"
        nightly_diff_path = run_root / "nightly_digest_diff.json"

        env = dict(os.environ)
        campaign_root = run_root / "campaign"
        campaign_root.mkdir(parents=True, exist_ok=False)
        if args.manifest_lock_json is not None:
            lock_result = _prepare_locked_manifest_root(
                lock_source_path=args.manifest_lock_json.resolve(),
                campaign_root=campaign_root,
            )
            write_json(
                logs_dir / "00_lock_manifest.log",
                {
                    "status": "ok",
                    "step": "lock-manifest",
                    "source": "manifest_lock_json",
                    "manifest_lock_json": str(args.manifest_lock_json.resolve()),
                    **lock_result,
                },
            )
        else:
            lock_cmd = [
                args.python_bin,
                str(ROOT / "experiments/scripts/p18.py"),
                "lock-manifest",
                "--manifest",
                str(args.manifest_json.resolve()),
                "--out",
                str(campaign_root),
            ]
            lock_result = _run_cmd(
                cmd=lock_cmd,
                log_path=logs_dir / "00_lock_manifest.log",
                cwd=ROOT,
                env=env,
                step="lock-manifest",
            )
        manifest_hash_for_failure = str(lock_result.get("manifest_hash") or "")
        lineage_for_failure = str(lock_result.get("analysis_bundle_lineage_id") or "")
        lock_path = campaign_root / "manifest" / "campaign_manifest.lock.json"
        lock_payload = load_json(lock_path)
        golden_digest_path = _resolve_golden_digest_path(
            explicit_path=(args.golden_digest_json.resolve() if args.golden_digest_json is not None else None),
            policy=policy,
            lock_payload=lock_payload,
            run_mode=run_mode,
        )
        golden_payload = _load_golden(golden_digest_path)
        golden_expected = golden_payload["expected"]

        base_steps: list[tuple[str, str]] = [
            ("dependency-check", "dependency-check"),
            ("stage-run", "stage-run"),
            ("determinism-audit", "determinism-audit"),
        ]
        if run_mode == "claim":
            base_steps.extend(
                [
                    ("robustness", "robustness"),
                    ("analysis", "analysis"),
                    ("taxonomy", "taxonomy"),
                    ("operator-diagnostics", "operator-diagnostics"),
                ]
            )
        else:
            base_steps.extend(
                [
                    ("analysis-stage", "analysis-stage"),
                    ("operator-diagnostics-exploration", "operator-diagnostics-exploration"),
                    ("taxonomy", "taxonomy"),
                ]
            )
        phase_steps: list[tuple[str, list[str]]] = []
        for step_name, phase_name in base_steps:
            cmd = [
                args.python_bin,
                str(ROOT / "experiments/scripts/run_p18_campaign.py"),
                "--manifest",
                str(lock_path),
                "--phase",
                phase_name,
                "--out-dir",
                str(campaign_root),
                "--execution-backend",
                str(args.execution_backend),
            ]
            if phase_name == "determinism-audit":
                cmd.extend(
                    [
                        "--rerun-root",
                        str(campaign_root / "reports" / "nightly_determinism_rerun"),
                    ]
                )
            if phase_name == "taxonomy":
                cmd.extend(["--mode", run_mode])
            phase_steps.append((step_name, cmd))
        if args.execution_backend == "simulator":
            extra_sim_args = [
                "--sim-python-bin",
                str(args.sim_python_bin or args.python_bin),
                "--simulator-storage-mode",
                str(args.simulator_storage_mode),
                "--simulator-snapshot-interval",
                str(int(args.simulator_snapshot_interval)),
                "--simulator-timeout-seconds",
                str(int(args.simulator_timeout_seconds)),
            ]
            if args.simulator_require_knob_application:
                extra_sim_args.append("--simulator-require-knob-application")
            phase_steps = [(step, cmd + extra_sim_args) for step, cmd in phase_steps]
        for step, cmd in phase_steps:
            _run_cmd(
                cmd=cmd,
                log_path=logs_dir / f"{step}.log",
                cwd=ROOT,
                env=env,
                step=step,
            )

        if profile == "full":
            if run_mode == "claim":
                finalists_path = _write_finalists_from_promotion(campaign_root=campaign_root)
                _run_cmd(
                    cmd=[
                        args.python_bin,
                        str(ROOT / "experiments/scripts/generate_p18_boundary_probes.py"),
                        "--manifest",
                        str(lock_path),
                        "--rows",
                        str(finalists_path),
                        "--out-dir",
                        str(campaign_root),
                    ],
                    log_path=logs_dir / "boundary-probes.log",
                    cwd=ROOT,
                    env=env,
                    step="boundary-probes",
                )
            _run_cmd(
                cmd=[
                    args.python_bin,
                    str(ROOT / "experiments/scripts/run_p18_crosspaper_checks.py"),
                    "--manifest",
                    str(lock_path),
                    "--campaign-root",
                    str(campaign_root),
                    "--mode",
                    run_mode,
                ],
                log_path=logs_dir / "crosspaper.log",
                cwd=ROOT,
                env=env,
                step="crosspaper",
            )

        observed = _collect_nightly_digest(
            campaign_root=campaign_root,
            subiter_id=SUBITER_ID,
            run_mode=run_mode,
            profile=profile,
            compare_crosspaper_mode=compare_crosspaper_mode,
            policy_id=str(policy.get("nightly_policy_id") or ""),
            comparison_mode_id=comparison_mode,
        )
        comparison_mode_resolved = _resolve_comparison_mode(
            requested_mode=comparison_mode,
            simulator_executed=bool(observed.get("simulator_executed")),
            execution_mode=str(observed.get("execution_mode") or ""),
        )
        observed["comparison_mode_resolved"] = comparison_mode_resolved
        observed["promotion_compare_strategy"] = _resolve_promotion_compare_strategy(
            resolved_mode=comparison_mode_resolved,
            simulator_require_top1_match=simulator_require_top1_match,
        )
        observed["crosspaper_compare_strategy"] = _resolve_crosspaper_compare_strategy(
            compare_crosspaper_mode=compare_crosspaper_mode
        )
        observed["nightly_digest_hash"] = sha256_json(observed)
        write_json(nightly_digest_path, observed)

        mismatches = _compare_digests(
            observed=observed,
            golden=golden_expected,
            comparison_mode=comparison_mode,
            comparison_mode_resolved=comparison_mode_resolved,
            compare_crosspaper_mode=compare_crosspaper_mode,
            simulator_require_top1_match=simulator_require_top1_match,
            allow_cross_sim_family_compare=allow_cross_sim_family_compare,
        )
        diff_payload = {
            "schema_id": NIGHTLY_DIFF_SCHEMA_ID,
            "normalization_policy_id": NORMALIZATION_POLICY_ID,
            "subiter_id": SUBITER_ID,
            "profile": profile,
            "comparison_mode_requested": comparison_mode,
            "comparison_mode_resolved": comparison_mode_resolved,
            "promotion_compare_strategy": str(observed.get("promotion_compare_strategy") or ""),
            "compare_crosspaper_mode": compare_crosspaper_mode,
            "crosspaper_compare_strategy": str(observed.get("crosspaper_compare_strategy") or ""),
            "allow_cross_sim_family_compare": allow_cross_sim_family_compare,
            "simulator_executed": bool(observed.get("simulator_executed")),
            "golden_digest_path": str(golden_digest_path),
            "nightly_digest_path": str(nightly_digest_path),
            "mismatch_count": len(mismatches),
            "mismatch_category_counts": _mismatch_category_counts(mismatches),
            "mismatches": mismatches,
        }
        write_json(nightly_diff_path, diff_payload)

        if mismatches:
            failure_code = _failure_code_from_mismatches(mismatches)
            raise NightlyError(
                failure_code,
                f"Nightly comparison mismatch_count={len(mismatches)} (see {nightly_diff_path})",
            )

        done_payload = {
            "subiter_id": SUBITER_ID,
            "manifest_hash": str(observed.get("manifest_hash") or ""),
            "analysis_bundle_lineage_id": str(observed.get("analysis_bundle_lineage_id") or ""),
            "timestamp": _utc_now_iso(),
            "sim_identity": (observed.get("sim_identity") if isinstance(observed.get("sim_identity"), dict) else {}),
            "nightly_digest_hash": str(observed.get("nightly_digest_hash") or ""),
            "nightly_digest_path": str(nightly_digest_path),
            "nightly_diff_path": str(nightly_diff_path),
            "profile": profile,
            "comparison_mode": comparison_mode,
            "compare_crosspaper_mode": compare_crosspaper_mode,
            "status": "pass",
            "run_mode": run_mode,
        }
        done_path = reports_dir / f"{SUBITER_ID}.done.json"
        write_json(done_path, done_payload)
        write_json(
            reports_dir / f"{SUBITER_ID}.done_marker_checks.json",
            {
                "schema_id": "p18_iter3c_done_marker_checks_v1",
                "subiter_id": SUBITER_ID,
                "checks": [
                    {
                        "root": str(run_root),
                        "has_done": True,
                        "has_failure": False,
                        "failure_code": None,
                    }
                ],
            },
        )
        _clear_failure_artifacts(reports_dir=reports_dir, subiter_id=SUBITER_ID)
        _apply_retention(out_root=args.out_root.resolve(), keep_last=retain_last)
        print(
            json.dumps(
                {
                    "status": "ok",
                    "subiter_id": SUBITER_ID,
                    "run_root": str(run_root),
                    "nightly_digest_path": str(nightly_digest_path),
                    "nightly_diff_path": str(nightly_diff_path),
                    "done_path": str(done_path),
                    "profile": profile,
                    "run_mode": run_mode,
                },
                sort_keys=True,
            )
        )
        return 0
    except NightlyError as exc:
        if reports_dir is None:
            run_root = (args.out_root.resolve() / (args.run_id or time.strftime("%Y%m%d-%H%M%S")))
            reports_dir = run_root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        nightly_digest_path = nightly_digest_path or (reports_dir.parent / "nightly_digest.json")
        nightly_diff_path = nightly_diff_path or (reports_dir.parent / "nightly_digest_diff.json")
        _write_failure(
            reports_dir=reports_dir,
            subiter_id=SUBITER_ID,
            failure_code=exc.failure_code,
            message=exc.message,
            manifest_hash=manifest_hash_for_failure,
            analysis_bundle_lineage_id=lineage_for_failure,
            run_root=reports_dir.parent,
            nightly_digest_path=nightly_digest_path,
            nightly_diff_path=nightly_diff_path,
        )
        print(
            json.dumps(
                {
                    "status": "error",
                    "failure_code": exc.failure_code,
                    "message": exc.message,
                    "run_root": str(reports_dir.parent),
                },
                sort_keys=True,
            )
        )
        _apply_retention(out_root=args.out_root.resolve(), keep_last=retain_last)
        return 2
    except Exception as exc:  # pragma: no cover - defensive
        failure = NightlyError("failed_nightly_setup", str(exc))
        reports_dir = (run_root / "reports") if run_root else (args.out_root.resolve() / "reports")
        reports_dir.mkdir(parents=True, exist_ok=True)
        nightly_digest_path = nightly_digest_path or (reports_dir.parent / "nightly_digest.json")
        nightly_diff_path = nightly_diff_path or (reports_dir.parent / "nightly_digest_diff.json")
        _write_failure(
            reports_dir=reports_dir,
            subiter_id=SUBITER_ID,
            failure_code=failure.failure_code,
            message=failure.message,
            manifest_hash=manifest_hash_for_failure,
            analysis_bundle_lineage_id=lineage_for_failure,
            run_root=reports_dir.parent,
            nightly_digest_path=nightly_digest_path,
            nightly_diff_path=nightly_diff_path,
        )
        print(
            json.dumps(
                {
                    "status": "error",
                    "failure_code": failure.failure_code,
                    "message": failure.message,
                    "run_root": str(reports_dir.parent),
                },
                sort_keys=True,
            )
        )
        _apply_retention(out_root=args.out_root.resolve(), keep_last=retain_last)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
