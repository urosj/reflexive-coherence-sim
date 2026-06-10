#!/usr/bin/env python3
"""Paper-18 orchestrator (Sub-Iterations 1B/1C/1D/2A/2B/2C1/2C2/2C/2D)."""

from __future__ import annotations

import argparse
import copy
import csv
import itertools
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from p18_manifest import P18Error, load_json, sha256_json, write_json
from p19_guardrails import (
    V19_GOLDEN_CALIBRATION_BUNDLE_ID,
    V19_GOLDEN_CALIBRATION_DIR,
    V19_GUARD_SCHEMA_VERSION,
    default_v19_claim_fail_inputs,
    evaluate_v19_bucket_valve,
    load_v19_calibration_bundle,
    resolve_v19_activation,
)

ROOT = Path(__file__).resolve().parents[2]
FAILURE_EXIT_CODE = 2
PHASE_SUBITER_IDS = {
    "dependency-check": "1B",
    "stage-run": "1C",
    "determinism-audit": "1D",
    "robustness": "2A",
    "taxonomy": "2B",
    "analysis-stage": "2C1",
    "analysis-join": "2C2",
    "analysis": "2C",
    "operator-diagnostics-exploration": "2D1",
    "operator-diagnostics": "2D",
}
BASELINE_HEALTH_REFERENCE = {
    "R_tail_over_init": 1.0,
    "p2r_tail_over_init": 1.0,
    "J_clamp_hit_fraction": 0.0,
    "dt_adv_fallback_fraction": 0.0,
}
BASELINE_HEALTH_POLICY_ID_CLAIM = "p18_baseline_health_claim_v1"
BASELINE_HEALTH_POLICY_ID_VALID_RUNTIME = "p18_baseline_health_valid_runtime_v1"
BASELINE_HEALTH_POLICY_ID_CLAIM_512_DX0P1_STEPS2000 = (
    "p18_baseline_health_claim_512_dx0p1_steps2000_v1"
)
BASELINE_HEALTH_POLICY_ID_V19_CLAIM = "p19_baseline_health_claim_calibrated_v1"
CLAIM_ENABLED_BASELINE_POLICY_IDS = {
    BASELINE_HEALTH_POLICY_ID_CLAIM,
    BASELINE_HEALTH_POLICY_ID_CLAIM_512_DX0P1_STEPS2000,
    BASELINE_HEALTH_POLICY_ID_V19_CLAIM,
}
ALLOWED_BASELINE_HEALTH_POLICY_IDS = {
    BASELINE_HEALTH_POLICY_ID_CLAIM,
    BASELINE_HEALTH_POLICY_ID_VALID_RUNTIME,
    BASELINE_HEALTH_POLICY_ID_CLAIM_512_DX0P1_STEPS2000,
    BASELINE_HEALTH_POLICY_ID_V19_CLAIM,
}
EXECUTION_MODE = "synthetic_contract_only"
SIMULATOR_EXECUTED = False
SORT_KEY_POLICY_ID = "p18_sort_key_v1"
SORT_KEY_POLICY_ID_NO_TCROSS = "p18_sort_key_no_t_cross_v1"
T_CROSS_NULL_MEANS = "no_unfavorable_crossover_observed_in_stage1_horizon"
T_CROSS_NULL_SENTINEL = 1_000_000_000.0
T_CROSS_REPORTING_MODE = "window_start_step_equal10"
IDENTITY_INVARIANCE_POLICY_ID_DEFAULT = "p18_identity_invariance_policy_v1"
ROBUSTNESS_POLICY_ID_DEFAULT = "p18_robustness_policy_v1"
TAXONOMY_POLICY_ID_DEFAULT = "p18_taxonomy_v1"
TAXONOMY_POLICY_ID_EXPLORATION_DEFAULT = "p18_taxonomy_exploration_v1"
OPERATOR_REGIME_POLICY_ID_DEFAULT = "p18_operator_regime_policy_v1"
IDENTITY_INVARIANCE_METRICS = [
    "I_mass_total_mean_tail",
    "births_per_window_tail",
    "collapses_per_window_tail",
    "max_identities_active_tail",
]
IDENTITY_WARN_MULTIPLIER_DEFAULT = 2.0
SORT_KEY_FIELDS = [
    "-t_cross_p2r_or_null_sentinel",
    "slope_tail_div_over_J",
    "readback_guard_fail_flag",
    "operator_shift_flag",
    "row_id",
]
SORT_KEY_FIELDS_NO_TCROSS = [
    "slope_tail_div_over_J",
    "readback_guard_fail_flag",
    "operator_shift_flag",
    "row_id",
]
REPORT_NORMALIZATION_POLICY_ID = "p18_report_normalization_v1"
ROW_RESULT_HASH_POLICY_ID = "p18_row_result_hash_policy_v1_normalized"
V19_FALLBACK_INVALID_THRESHOLD_DEFAULT = 0.10
REPORT_NORMALIZATION_DROP_EXACT = {
    "generated_at",
    "timestamp",
    "promotion_report_hash",
    "taxonomy_histogram",
    "operator_regime_histogram",
    "artifacts",
    "row_result_hash_raw",
}
REPORT_NORMALIZATION_DROP_SUFFIXES = ("_path", "_paths")
EQUAL10_WINDOW_COUNT = 10
REQUIRED_2C_METRICS = (
    "p2r_tail_over_init",
    "slope_tail_div_over_J",
    "readback_guard_pass",
    "operator_shift_flag",
    "t_cross_p2r",
)
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
KNOB_ECHO_RE = re.compile(r"^\[P18_KNOB_ECHO\]\s+(?P<payload>\{.+\})$", re.MULTILINE)
SIMULATOR_KNOB_TO_ENV = {
    "lam_pot_scale": "RC_NEGCTRL_LAM_SCALE",
    "mobility_scale": "RC_CORE_MOBILITY_SCALE",
    "kappa_grad_scale": "RC_CORE_KAPPA_SCALE",
    "xi_grad_scale": "RC_CORE_XI_SCALE",
    "zeta_flux_scale": "RC_CORE_ZETA_SCALE",
    "eta_id_scale": "RC_CORE_ETA_ID_SCALE",
    "alpha_id_scale": "RC_CORE_ALPHA_ID_SCALE",
}


class CampaignError(Exception):
    def __init__(self, failure_code: str, message: str):
        super().__init__(message)
        self.failure_code = failure_code
        self.message = message


def _utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _emit_ok(payload: dict[str, Any]) -> int:
    print(json.dumps({"status": "ok", **payload}, sort_keys=True))
    return 0


def _emit_error(exc: CampaignError) -> int:
    print(
        json.dumps(
            {
                "status": "error",
                "failure_code": exc.failure_code,
                "message": exc.message,
            },
            sort_keys=True,
        )
    )
    return FAILURE_EXIT_CODE


def _subiter_id_for_phase(phase: str | None) -> str | None:
    if not phase:
        return None
    return PHASE_SUBITER_IDS.get(phase)


def _write_phase_failure_artifact(args: argparse.Namespace, exc: CampaignError) -> None:
    subiter_id = _subiter_id_for_phase(getattr(args, "phase", None))
    if (
        str(getattr(args, "phase", "") or "") == "taxonomy"
        and str(getattr(args, "mode", "claim") or "claim").strip().lower() == "explore"
    ):
        subiter_id = "2B.explore"
    out_dir_raw = getattr(args, "out_dir", None)
    if subiter_id is None or not isinstance(out_dir_raw, Path):
        return

    reports_dir = out_dir_raw.resolve() / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    done_path = reports_dir / f"{subiter_id}.done.json"
    if done_path.exists():
        done_path.unlink()
    failure_payload = {
        "subiter_id": subiter_id,
        "phase": str(getattr(args, "phase", "")),
        "failure_code": exc.failure_code,
        "message": exc.message,
        "timestamp": _utc_now_iso(),
    }
    write_json(reports_dir / f"{subiter_id}.failure.json", failure_payload)
    (reports_dir / "failure_code.txt").write_text(exc.failure_code + "\n", encoding="utf-8")


def _clear_phase_failure_artifacts(*, reports_dir: Path, subiter_id: str) -> None:
    for path in (
        reports_dir / f"{subiter_id}.failure.json",
        reports_dir / "failure_code.txt",
    ):
        if path.exists():
            path.unlink()


def _load_required_json(path: Path, failure_code: str, label: str) -> dict[str, Any]:
    try:
        payload = load_json(path)
    except P18Error as exc:
        raise CampaignError(failure_code, f"{label}: {exc.message}") from exc
    return payload


def _hash_lock_payload(lock_payload: dict[str, Any]) -> str:
    payload = copy.deepcopy(lock_payload)
    if isinstance(payload.get("threshold_bundle"), dict):
        payload["threshold_bundle"].pop("bundle_path", None)
    if isinstance(payload.get("policy_bundle"), dict):
        payload["policy_bundle"].pop("bundle_path", None)
    return sha256_json(payload)


def _assert_1a_prereq(*, lock_payload: dict[str, Any], out_dir: Path) -> dict[str, str]:
    manifest_dir = out_dir / "manifest"
    reports_dir = out_dir / "reports"

    lock_path_expected = manifest_dir / "campaign_manifest.lock.json"
    if not lock_path_expected.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1A",
            f"Missing lock manifest at {lock_path_expected}",
        )

    one_a_done_path = reports_dir / "1A.done.json"
    if not one_a_done_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1A",
            f"Missing prerequisite artifact: {one_a_done_path}",
        )

    manifest_hash_path = manifest_dir / "campaign_manifest_hash.txt"
    envelope_hash_path = manifest_dir / "envelope_hash.txt"
    for path in (manifest_hash_path, envelope_hash_path):
        if not path.exists():
            raise CampaignError(
                "failed_prerequisite_mismatch_1A",
                f"Missing prerequisite artifact: {path}",
            )

    one_a_done = _load_required_json(
        one_a_done_path,
        "failed_prerequisite_mismatch_1A",
        "1A done payload",
    )

    manifest_hash_file = manifest_hash_path.read_text(encoding="utf-8").strip()
    envelope_hash_file = envelope_hash_path.read_text(encoding="utf-8").strip()
    manifest_hash_from_lock = _hash_lock_payload(lock_payload)
    lock_envelope_hash = str((lock_payload.get("envelope") or {}).get("envelope_hash") or "")
    lock_lineage = str(lock_payload.get("analysis_bundle_lineage_id") or "")

    checks = [
        (
            str(one_a_done.get("subiter_id")),
            "1A",
            "reports/1A.done.json subiter_id must be '1A'",
        ),
        (
            str(one_a_done.get("manifest_hash")),
            manifest_hash_file,
            "reports/1A.done.json manifest_hash must match manifest/campaign_manifest_hash.txt",
        ),
        (
            manifest_hash_from_lock,
            manifest_hash_file,
            "manifest/campaign_manifest_hash.txt must match canonical lock payload hash",
        ),
        (
            str(one_a_done.get("envelope_hash")),
            envelope_hash_file,
            "reports/1A.done.json envelope_hash must match manifest/envelope_hash.txt",
        ),
        (
            lock_envelope_hash,
            envelope_hash_file,
            "lock envelope_hash must match manifest/envelope_hash.txt",
        ),
        (
            str(one_a_done.get("analysis_bundle_lineage_id")),
            lock_lineage,
            "reports/1A.done.json analysis_bundle_lineage_id must match lock payload",
        ),
    ]
    for actual, expected, msg in checks:
        if actual != expected:
            raise CampaignError("failed_prerequisite_mismatch_1A", msg)
    _assert_payload_sim_identity(
        payload=one_a_done,
        expected=_sim_identity_from_lock_payload(lock_payload=lock_payload),
        label="1A.done.json",
        failure_code="failed_prerequisite_mismatch_1A",
    )

    return {
        "manifest_hash": manifest_hash_file,
        "envelope_hash": envelope_hash_file,
        "analysis_bundle_lineage_id": lock_lineage,
    }


def _assert_lock_bundle_integrity(lock_payload: dict[str, Any]) -> dict[str, str]:
    bundle_hashes: dict[str, str] = {}
    for bundle_key in ("threshold_bundle", "policy_bundle"):
        bundle = lock_payload.get(bundle_key)
        if not isinstance(bundle, dict):
            raise CampaignError(
                "failed_lock_bundle_integrity",
                f"Missing lock bundle object: {bundle_key}",
            )
        bundle_hash = bundle.get("bundle_hash")
        if not isinstance(bundle_hash, str) or not bundle_hash:
            raise CampaignError(
                "failed_lock_bundle_integrity",
                f"{bundle_key}.bundle_hash missing in lock manifest",
            )
        bundle_path_raw = bundle.get("bundle_path")
        if not isinstance(bundle_path_raw, str) or not bundle_path_raw:
            raise CampaignError(
                "failed_lock_bundle_integrity",
                f"{bundle_key}.bundle_path missing in lock manifest",
            )
        bundle_path = Path(bundle_path_raw)
        bundle_payload = _load_required_json(
            bundle_path,
            "failed_lock_bundle_integrity",
            f"{bundle_key} payload",
        )
        recomputed_hash = sha256_json(bundle_payload)
        if recomputed_hash != bundle_hash:
            raise CampaignError(
                "failed_lock_bundle_integrity",
                (
                    f"{bundle_key}.bundle_hash mismatch: lock={bundle_hash} "
                    f"recomputed={recomputed_hash}"
                ),
            )
        bundle_hashes[bundle_key] = bundle_hash
    return bundle_hashes


def _resolve_campaign_relative_path(*, out_dir: Path, value: str) -> Path:
    raw = Path(value)
    if raw.is_absolute():
        return raw.resolve()
    return (out_dir / raw).resolve()


def _assert_authoritative_execution_source(
    *,
    out_dir: Path,
    row_plan_path: Path,
    row_plan_payload: dict[str, Any],
) -> None:
    authoritative_source = row_plan_payload.get("authoritative_execution_source")
    if not isinstance(authoritative_source, str) or not authoritative_source.strip():
        raise CampaignError(
            "failed_authoritative_source_mismatch",
            "Row plan missing authoritative_execution_source",
        )
    authoritative_path = _resolve_campaign_relative_path(
        out_dir=out_dir,
        value=authoritative_source,
    )
    supplied_path = row_plan_path.resolve()
    if supplied_path != authoritative_path:
        raise CampaignError(
            "failed_authoritative_source_mismatch",
            (
                f"Supplied --row-plan {supplied_path} does not match "
                f"authoritative_execution_source={authoritative_source} "
                f"(resolved={authoritative_path})"
            ),
        )


def _hash_row_plan_payload(row_plan_payload: dict[str, Any]) -> str:
    payload = copy.deepcopy(row_plan_payload)
    payload.pop("generated_at", None)
    return sha256_json(payload)


def _file_sha256(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def _runtime_policy_ids_from_lock(
    *,
    lock_payload: dict[str, Any],
    failure_code: str,
) -> dict[str, Any]:
    policy_bundle = lock_payload.get("policy_bundle") or {}
    bundle_path_raw = policy_bundle.get("bundle_path")
    if not isinstance(bundle_path_raw, str) or not bundle_path_raw:
        return {}
    bundle_payload = _load_required_json(
        Path(bundle_path_raw),
        failure_code,
        "policy bundle payload",
    )
    runtime_policy_ids = bundle_payload.get("runtime_policy_ids")
    if isinstance(runtime_policy_ids, dict):
        return runtime_policy_ids
    return {}


def _to_float_or_default(value: Any, default: float) -> float:
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return float(value)
    return default


def _v19_bucket_cfg_from_threshold_payload(
    *,
    threshold_payload: dict[str, Any],
    calibration_policy: dict[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], float]:
    valve_cfg = None
    if isinstance(calibration_policy, dict):
        candidate = calibration_policy.get("bucket_valve")
        if isinstance(candidate, dict):
            valve_cfg = candidate
    if valve_cfg is None:
        candidate = threshold_payload.get("v19_bucket_valve")
        if isinstance(candidate, dict):
            valve_cfg = candidate
    if not isinstance(valve_cfg, dict):
        valve_cfg = {}
    raw_inputs = valve_cfg.get("claim_fail_inputs")
    if not isinstance(raw_inputs, list):
        raw_inputs = threshold_payload.get("v19_claim_fail_inputs")
    claim_fail_inputs: list[dict[str, Any]] = []
    if isinstance(raw_inputs, list):
        for item in raw_inputs:
            if isinstance(item, dict):
                claim_fail_inputs.append(dict(item))
    if not claim_fail_inputs:
        claim_fail_inputs = default_v19_claim_fail_inputs()
    fallback_invalid_threshold = _to_float_or_default(
        valve_cfg.get("fallback_invalid_threshold"),
        V19_FALLBACK_INVALID_THRESHOLD_DEFAULT,
    )
    if not math.isfinite(fallback_invalid_threshold):
        fallback_invalid_threshold = V19_FALLBACK_INVALID_THRESHOLD_DEFAULT
    return claim_fail_inputs, max(0.0, fallback_invalid_threshold)


def _infer_sim_family_from_identity(*, sim_version: Any, sim_script: str) -> str:
    sim_version_s = str(sim_version or "").strip().lower()
    if sim_version_s.startswith("v"):
        digits = "".join(ch for ch in sim_version_s[1:] if ch.isdigit())
        if digits:
            return "v" + digits
    script_name = Path(str(sim_script or "")).name.lower()
    if script_name.startswith("simulation-v"):
        digits: list[str] = []
        for ch in script_name[len("simulation-v") :]:
            if ch.isdigit():
                digits.append(ch)
                continue
            break
        if digits:
            return "v" + "".join(digits)
    return "unknown"


def _infer_sim_version_from_script(*, sim_script: str) -> str:
    family = _infer_sim_family_from_identity(sim_version="", sim_script=sim_script)
    return family if family != "unknown" else "unknown"


def _resolve_v19_calibration_policy_entry(
    *,
    threshold_payload: dict[str, Any],
    runtime_policy_ids: dict[str, Any] | None,
) -> tuple[str, str, dict[str, Any]]:
    calibration_cfg = threshold_payload.get("v19_calibration_bundle")
    if not isinstance(calibration_cfg, dict):
        calibration_cfg = {}
    bundle_id = str(calibration_cfg.get("bundle_id") or "").strip()
    policy_id = ""
    if isinstance(runtime_policy_ids, dict):
        policy_id = str(
            runtime_policy_ids.get("v19_claim_calibration_policy_id_default")
            or runtime_policy_ids.get("v19_claim_calibration_policy_id")
            or runtime_policy_ids.get("v19_calibration_policy_id_default")
            or runtime_policy_ids.get("v19_calibration_policy_id")
            or ""
        ).strip()
    if not policy_id:
        policy_id = str(calibration_cfg.get("policy_id") or "").strip()
    policy_entry: dict[str, Any] = {}
    by_policy = threshold_payload.get("v19_calibration_policies")
    if isinstance(by_policy, dict) and policy_id:
        candidate = by_policy.get(policy_id)
        if isinstance(candidate, dict):
            policy_entry = dict(candidate)
            entry_bundle_id = str(policy_entry.get("bundle_id") or "").strip()
            if entry_bundle_id:
                bundle_id = entry_bundle_id
    return policy_id, bundle_id, policy_entry


def _validate_v19_threshold_contract(
    *,
    threshold_payload: dict[str, Any],
    runtime_policy_ids: dict[str, Any] | None = None,
) -> list[str]:
    errors: list[str] = []
    valve_cfg = threshold_payload.get("v19_bucket_valve")
    if not isinstance(valve_cfg, dict):
        errors.append("threshold bundle missing v19_bucket_valve object")
    calibration_cfg = threshold_payload.get("v19_calibration_bundle")
    if not isinstance(calibration_cfg, dict):
        errors.append("threshold bundle missing v19_calibration_bundle object")
        return errors
    bundle_id = str(calibration_cfg.get("bundle_id") or "").strip()
    if not bundle_id:
        errors.append("v19_calibration_bundle.bundle_id must be non-empty")
    policy_id, resolved_bundle_id, policy_entry = _resolve_v19_calibration_policy_entry(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    if not policy_id:
        errors.append("v19 calibration policy id missing from runtime policy bundle")
    calibration_policies = threshold_payload.get("v19_calibration_policies")
    if not isinstance(calibration_policies, dict):
        errors.append("threshold bundle missing v19_calibration_policies object")
    if policy_id and not policy_entry:
        errors.append(f"v19_calibration_policies missing entry for policy_id={policy_id}")
    if policy_entry:
        policy_bundle_id = str(policy_entry.get("bundle_id") or "").strip()
        if not policy_bundle_id:
            errors.append(f"v19 calibration policy entry missing bundle_id: policy_id={policy_id}")
        required_runtime = policy_entry.get("required_runtime_provenance")
        if not isinstance(required_runtime, dict) or not required_runtime:
            errors.append(
                f"v19 calibration policy entry missing required_runtime_provenance: policy_id={policy_id}"
            )
        bucket_valve = policy_entry.get("bucket_valve")
        if not isinstance(bucket_valve, dict):
            errors.append(
                f"v19 calibration policy entry missing bucket_valve config: policy_id={policy_id}"
            )
    effective_bundle_id = str(resolved_bundle_id or bundle_id or "").strip()
    if effective_bundle_id:
        try:
            bundle_payload = load_v19_calibration_bundle(bundle_id=effective_bundle_id)
        except (ValueError, OSError) as exc:
            errors.append(
                f"v19 calibration bundle not loadable for bundle_id={effective_bundle_id}: {exc}"
            )
        else:
            bundle_policy_id = str(bundle_payload.get("policy_id") or "").strip()
            if policy_id and bundle_policy_id and bundle_policy_id != policy_id:
                errors.append(
                    "v19 calibration bundle policy mismatch: "
                    f"bundle_id={effective_bundle_id} policy_bundle={bundle_policy_id} policy_runtime={policy_id}"
                )
            if policy_id and not bundle_policy_id:
                errors.append(
                    f"v19 calibration bundle missing policy_id for bundle_id={effective_bundle_id}"
                )
    return errors


def _runtime_value_for_key(
    *,
    metrics: dict[str, Any],
    runtime_provenance: dict[str, Any],
    key: str,
) -> Any:
    if key in runtime_provenance:
        return runtime_provenance.get(key)
    return metrics.get(key)


def _validate_v19_calibration_semantic_pins(
    *,
    metrics: dict[str, Any],
    runtime_provenance: dict[str, Any],
    required_runtime_provenance: dict[str, Any],
) -> tuple[list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    details: list[dict[str, Any]] = []
    velocity_guard_active = bool(
        metrics.get("v_guard_active")
        or any(name in metrics for name in ("v_guard_scale_mean", "v_guard_severity_mean"))
    )
    for key, expected in sorted(required_runtime_provenance.items()):
        if str(key).startswith("v_guard_") and not velocity_guard_active:
            continue
        observed = _runtime_value_for_key(
            metrics=metrics,
            runtime_provenance=runtime_provenance,
            key=str(key),
        )
        if observed is None or (isinstance(observed, str) and not observed.strip()):
            errors.append(f"missing runtime semantic pin: {key}")
            details.append(
                {
                    "key": str(key),
                    "reason": "missing",
                    "expected": expected,
                    "observed": observed,
                }
            )
            continue
        if isinstance(expected, bool):
            if bool(observed) != expected:
                errors.append(
                    f"semantic pin mismatch for {key}: expected={expected!r} observed={bool(observed)!r}"
                )
                details.append(
                    {
                        "key": str(key),
                        "reason": "mismatch",
                        "expected": expected,
                        "observed": bool(observed),
                    }
                )
            continue
        if isinstance(expected, (int, float)) and not isinstance(expected, bool):
            observed_value = _to_float_or_default(observed, float("nan"))
            expected_value = float(expected)
            if not (math.isfinite(observed_value) and observed_value == expected_value):
                errors.append(
                    f"semantic pin mismatch for {key}: expected={expected_value!r} observed={observed_value!r}"
                )
                details.append(
                    {
                        "key": str(key),
                        "reason": "mismatch",
                        "expected": expected_value,
                        "observed": observed_value,
                    }
                )
            continue
        if str(observed) != str(expected):
            errors.append(
                f"semantic pin mismatch for {key}: expected={str(expected)!r} observed={str(observed)!r}"
            )
            details.append(
                {
                    "key": str(key),
                    "reason": "mismatch",
                    "expected": str(expected),
                    "observed": str(observed),
                }
            )
    return errors, details


def _validate_v19_runtime_identity(
    *,
    runtime_provenance: dict[str, Any],
    sim_script_fallback: str,
) -> list[str]:
    errors: list[str] = []
    sim_script_effective = str(runtime_provenance.get("sim_script") or sim_script_fallback or "")
    sim_script_name = str(runtime_provenance.get("sim_script_name") or Path(sim_script_effective).name or "")
    sim_script_hash = str(
        runtime_provenance.get("sim_script_hash")
        or runtime_provenance.get("sim_binary_hash")
        or ""
    )
    sim_version = str(runtime_provenance.get("sim_version") or "")
    sim_family = str(
        runtime_provenance.get("sim_family")
        or _infer_sim_family_from_identity(sim_version=sim_version, sim_script=sim_script_effective)
        or ""
    )
    guard_schema_version = str(runtime_provenance.get("guard_schema_version") or "")
    required_identity = (
        ("sim_version", sim_version),
        ("sim_family", sim_family),
        ("sim_script", sim_script_effective),
        ("sim_script_name", sim_script_name),
        ("sim_script_hash", sim_script_hash),
        ("guard_schema_version", guard_schema_version),
    )
    for key, value in required_identity:
        if not str(value).strip():
            errors.append(f"missing runtime identity field: {key}")
    if sim_family != "v19":
        errors.append(f"sim_family must resolve to 'v19' for v19 guardrails, observed={sim_family!r}")
    if guard_schema_version != V19_GUARD_SCHEMA_VERSION:
        errors.append(
            f"guard_schema_version must be {V19_GUARD_SCHEMA_VERSION!r} for v19 claim lane"
        )
    return errors


def _sim_identity_from_lock_payload(*, lock_payload: dict[str, Any]) -> dict[str, Any]:
    envelope = lock_payload.get("envelope") or {}
    if not isinstance(envelope, dict):
        envelope = {}
    sim_script = str(envelope.get("sim_script") or "")
    sim_version = str(lock_payload.get("sim_version") or _infer_sim_version_from_script(sim_script=sim_script))
    sim_family = str(lock_payload.get("sim_family") or _infer_sim_family_from_identity(sim_version=sim_version, sim_script=sim_script))
    return {
        "sim_family": sim_family,
        "sim_version": sim_version,
        "sim_script": sim_script,
        "sim_script_name": str(envelope.get("sim_script_name") or Path(sim_script).name),
        "sim_script_hash": str(envelope.get("sim_script_hash") or ""),
    }


_SIM_IDENTITY_REQUIRED_KEYS = (
    "sim_family",
    "sim_version",
    "sim_script",
    "sim_script_name",
    "sim_script_hash",
)


def _assert_payload_sim_identity(
    *,
    payload: dict[str, Any],
    expected: dict[str, Any],
    label: str,
    failure_code: str,
) -> None:
    observed = payload.get("sim_identity")
    if not isinstance(observed, dict):
        raise CampaignError(failure_code, f"{label} missing required sim_identity payload")
    for key in _SIM_IDENTITY_REQUIRED_KEYS:
        observed_value = str(observed.get(key) or "")
        expected_value = str(expected.get(key) or "")
        if not observed_value:
            raise CampaignError(
                failure_code,
                f"{label} sim_identity.{key} must be a non-empty string",
            )
        if expected_value and observed_value != expected_value:
            raise CampaignError(
                failure_code,
                (
                    f"{label} sim_identity.{key} mismatch against lock identity: "
                    f"expected={expected_value!r} observed={observed_value!r}"
                ),
            )


def _evaluate_v19_row_validity(
    *,
    metrics: dict[str, Any],
    runtime_provenance: dict[str, Any],
    threshold_payload: dict[str, Any],
    sim_script_fallback: str,
    runtime_policy_ids: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(runtime_provenance, dict):
        runtime_provenance = {}
    sim_version = runtime_provenance.get("sim_version") if isinstance(runtime_provenance, dict) else None
    sim_script = runtime_provenance.get("sim_script") if isinstance(runtime_provenance, dict) else None
    guard_schema_version = (
        runtime_provenance.get("guard_schema_version")
        if isinstance(runtime_provenance, dict)
        else None
    )
    if not guard_schema_version:
        guard_schema_version = metrics.get("guard_schema_version")
    activation = resolve_v19_activation(
        sim_version=sim_version,
        sim_script=(sim_script or sim_script_fallback),
        guard_schema_version=guard_schema_version,
    )
    if not bool(activation.get("active", False)):
        return {
            "active": False,
            "validity_level": "valid",
            "reason_code": str(activation.get("reason_code") or "not_v19_family"),
            "claim_eligible": True,
            "stop_pipeline": False,
            "bucket_a_codes": [],
            "bucket_b_codes": [],
            "missing_metrics": [],
            "range_errors": [],
            "consistency_errors": [],
            "allowlist_errors": [],
            "fallback_triggered": False,
            "fallback_fraction": 0.0,
            "fallback_invalid_threshold": V19_FALLBACK_INVALID_THRESHOLD_DEFAULT,
            "activation_signals": activation.get("signals") if isinstance(activation, dict) else {},
        }
    if str(activation.get("reason_code") or "") == "failed_v19_family_signal_mismatch":
        return {
            "active": True,
            "validity_level": "invalid",
            "reason_code": "failed_v19_family_signal_mismatch",
            "claim_eligible": False,
            "stop_pipeline": True,
            "bucket_a_codes": ["failed_v19_family_signal_mismatch"],
            "bucket_b_codes": [],
            "missing_metrics": [],
            "range_errors": [],
            "consistency_errors": [],
            "allowlist_errors": [],
            "fallback_triggered": False,
            "fallback_fraction": 0.0,
            "fallback_invalid_threshold": V19_FALLBACK_INVALID_THRESHOLD_DEFAULT,
            "activation_signals": activation.get("signals") if isinstance(activation, dict) else {},
        }
    threshold_contract_errors = _validate_v19_threshold_contract(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    if threshold_contract_errors:
        return {
            "active": True,
            "validity_level": "invalid",
            "reason_code": "failed_v19_threshold_contract",
            "claim_eligible": False,
            "stop_pipeline": True,
            "bucket_a_codes": ["failed_v19_threshold_contract"],
            "bucket_b_codes": [],
            "missing_metrics": [],
            "range_errors": [],
            "consistency_errors": [],
            "allowlist_errors": [],
            "schema_contract_errors": list(threshold_contract_errors),
            "fallback_triggered": False,
            "fallback_fraction": 0.0,
            "fallback_invalid_threshold": V19_FALLBACK_INVALID_THRESHOLD_DEFAULT,
            "activation_signals": activation.get("signals") if isinstance(activation, dict) else {},
        }
    identity_errors = _validate_v19_runtime_identity(
        runtime_provenance=runtime_provenance,
        sim_script_fallback=sim_script_fallback,
    )
    if identity_errors:
        return {
            "active": True,
            "validity_level": "invalid",
            "reason_code": "failed_v19_identity_incomplete",
            "claim_eligible": False,
            "stop_pipeline": True,
            "bucket_a_codes": ["failed_v19_identity_incomplete"],
            "bucket_b_codes": [],
            "missing_metrics": [],
            "range_errors": [],
            "consistency_errors": [],
            "allowlist_errors": [],
            "schema_contract_errors": list(identity_errors),
            "fallback_triggered": False,
            "fallback_fraction": 0.0,
            "fallback_invalid_threshold": V19_FALLBACK_INVALID_THRESHOLD_DEFAULT,
            "activation_signals": activation.get("signals") if isinstance(activation, dict) else {},
        }
    _, _, calibration_policy = _resolve_v19_calibration_policy_entry(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    calibration_policy_id, calibration_bundle_id, _ = _resolve_v19_calibration_policy_entry(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    required_runtime_provenance = {}
    if isinstance(calibration_policy, dict):
        candidate = calibration_policy.get("required_runtime_provenance")
        if isinstance(candidate, dict):
            required_runtime_provenance = dict(candidate)
    semantic_errors, semantic_details = _validate_v19_calibration_semantic_pins(
        metrics=metrics,
        runtime_provenance=runtime_provenance,
        required_runtime_provenance=required_runtime_provenance,
    )
    if semantic_errors:
        return {
            "active": True,
            "validity_level": "invalid",
            "reason_code": "failed_v19_calibration_semantic_mismatch",
            "claim_eligible": False,
            "stop_pipeline": True,
            "bucket_a_codes": ["failed_v19_calibration_semantic_mismatch"],
            "bucket_b_codes": [],
            "missing_metrics": [],
            "range_errors": [],
            "consistency_errors": [],
            "allowlist_errors": [],
            "schema_contract_errors": list(semantic_errors),
            "semantic_mismatches": list(semantic_details),
            "calibration_policy_id": calibration_policy_id,
            "calibration_bundle_id": calibration_bundle_id,
            "fallback_triggered": False,
            "fallback_fraction": 0.0,
            "fallback_invalid_threshold": V19_FALLBACK_INVALID_THRESHOLD_DEFAULT,
            "activation_signals": activation.get("signals") if isinstance(activation, dict) else {},
        }
    claim_fail_inputs, fallback_invalid_threshold = _v19_bucket_cfg_from_threshold_payload(
        threshold_payload=threshold_payload,
        calibration_policy=calibration_policy,
    )
    velocity_guard_active = bool(
        metrics.get("v_guard_active")
        or any(name in metrics for name in ("v_guard_scale_mean", "v_guard_severity_mean"))
    )
    evaluated = evaluate_v19_bucket_valve(
        metrics=metrics,
        claim_fail_inputs=claim_fail_inputs,
        velocity_guard_active=velocity_guard_active,
        fallback_invalid_threshold=fallback_invalid_threshold,
    )
    evaluated["active"] = True
    evaluated["activation_signals"] = activation.get("signals") if isinstance(activation, dict) else {}
    evaluated["calibration_policy_id"] = calibration_policy_id
    evaluated["calibration_bundle_id"] = calibration_bundle_id
    return evaluated


def _copy_v19_calibration_bundle_to_reports(
    *,
    reports_dir: Path,
    threshold_payload: dict[str, Any],
    runtime_policy_ids: dict[str, Any] | None = None,
) -> dict[str, Any]:
    import hashlib

    cfg = threshold_payload.get("v19_calibration_bundle")
    if not isinstance(cfg, dict):
        cfg = {}
    copy_allow_overwrite = bool(cfg.get("copy_allow_overwrite", False))
    policy_id, bundle_id, policy_entry = _resolve_v19_calibration_policy_entry(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    if isinstance(policy_entry, dict):
        entry_bundle_id = str(policy_entry.get("bundle_id") or "").strip()
        if entry_bundle_id:
            bundle_id = entry_bundle_id
    if not bundle_id:
        bundle_id = str(cfg.get("bundle_id") or V19_GOLDEN_CALIBRATION_BUNDLE_ID).strip()
    if not bundle_id:
        bundle_id = V19_GOLDEN_CALIBRATION_BUNDLE_ID
    source_path = V19_GOLDEN_CALIBRATION_DIR / f"{bundle_id}.json"
    bundle_payload = load_v19_calibration_bundle(bundle_id=bundle_id)
    bundle_policy_id = str(bundle_payload.get("policy_id") or "").strip()
    if policy_id and bundle_policy_id and bundle_policy_id != policy_id:
        raise ValueError(
            "Calibration bundle policy mismatch at copy: "
            f"bundle_id={bundle_id} bundle_policy_id={bundle_policy_id} runtime_policy_id={policy_id}"
        )
    source_text = source_path.read_text(encoding="utf-8")
    source_sha256_raw = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    copied_name = f"{bundle_id}.copied.json"
    copied_path = reports_dir / copied_name
    copy_record_path = reports_dir / "v19_claim_calibration_copy.json"
    if copied_path.exists() and not copy_allow_overwrite:
        raise OSError(
            f"Refusing to overwrite existing copied calibration bundle without copy_allow_overwrite=true: {copied_path}"
        )
    if copy_record_path.exists() and not copy_allow_overwrite:
        raise OSError(
            f"Refusing to overwrite existing calibration copy record without copy_allow_overwrite=true: {copy_record_path}"
        )
    copied_path.write_text(source_text, encoding="utf-8")
    copied_text = copied_path.read_text(encoding="utf-8")
    copied_sha256_raw = hashlib.sha256(copied_text.encode("utf-8")).hexdigest()
    copied_hash = sha256_json(bundle_payload)
    copy_record = {
        "schema_id": "v19_claim_calibration_copy_v1",
        "bundle_id": bundle_id,
        "bundle_hash": copied_hash,
        "calibration_policy_id": policy_id,
        "bundle_hash_canonical_json_sha256": copied_hash,
        "source_bundle_sha256_raw": source_sha256_raw,
        "copied_bundle_sha256_raw": copied_sha256_raw,
        "raw_hash_match": bool(source_sha256_raw == copied_sha256_raw),
        "source_path": str(source_path),
        "copied_path": str(copied_path),
        "copied_relpath": f"reports/{copied_name}",
    }
    write_json(copy_record_path, copy_record)
    return copy_record


def _resolve_baseline_health_policy_id(
    *,
    lock_payload: dict[str, Any],
    runtime_policy_ids: dict[str, Any],
) -> str:
    policy_id = str(lock_payload.get("baseline_health_policy_id") or "").strip()
    if not policy_id:
        sim_family = str(lock_payload.get("sim_family") or "").strip().lower()
        if not sim_family:
            sim_family = _infer_sim_family_from_identity(
                sim_version=lock_payload.get("sim_version"),
                sim_script=str((lock_payload.get("envelope") or {}).get("sim_script") or ""),
            )
        if sim_family == "v19":
            policy_id = str(
                runtime_policy_ids.get("baseline_health_policy_id_default_v19")
                or runtime_policy_ids.get("baseline_health_policy_id_default")
                or BASELINE_HEALTH_POLICY_ID_V19_CLAIM
            )
        else:
            policy_id = str(
                runtime_policy_ids.get("baseline_health_policy_id_default")
                or BASELINE_HEALTH_POLICY_ID_CLAIM
            )
    if policy_id not in ALLOWED_BASELINE_HEALTH_POLICY_IDS:
        raise CampaignError(
            "failed_manifest_validation",
            (
                "Unsupported baseline_health_policy_id in lock manifest: "
                f"{policy_id}. Allowed: {sorted(ALLOWED_BASELINE_HEALTH_POLICY_IDS)}"
            ),
        )
    return policy_id


def _deterministic_row_metrics(*, row: dict[str, Any], horizon_steps: int) -> dict[str, Any]:
    # Synthetic backend for contract-only runs.
    mobility_scale = _to_float_or_default(
        (row.get("effective_knobs") or {}).get("mobility_scale"),
        1.0,
    )
    deviation = abs(mobility_scale - 1.0)
    r_tail = max(0.0, 1.0 - 0.18 * deviation)
    p2r_tail = 1.0 + 0.25 * deviation
    j_clamp = min(1.0, 0.02 * deviation)
    dt_fallback = min(1.0, 0.015 * deviation)
    t_cross = None
    if deviation > 1e-12:
        raw_t_cross = int(max(1, horizon_steps * (0.7 - min(0.5, 0.2 * deviation))))
        window_starts = _window_start_steps_equal10(horizon_steps)
        t_cross_window_start = window_starts[0]
        for start in window_starts:
            if raw_t_cross >= start:
                t_cross_window_start = start
            else:
                break
        t_cross = t_cross_window_start
    slope = 0.05 * deviation
    readback_guard_pass = bool(j_clamp <= 0.05)
    operator_shift_flag = bool(j_clamp >= 0.05 or dt_fallback >= 0.05)
    i_mass_tail = max(0.0, 1.0 - 0.02 * deviation)
    births_tail = max(0.0, 0.20 + 0.01 * deviation)
    collapses_tail = max(0.0, 0.05 + 0.005 * deviation)
    max_identities_tail = max(0.0, 10.0 + 0.50 * deviation)
    return {
        "R_tail_over_init": r_tail,
        "p2r_tail_over_init": p2r_tail,
        "p2r_window_init_mean": 1.0,
        "p2r_window_tail_mean": p2r_tail,
        "p2r_window_tail_over_init": p2r_tail,
        "p2r_window_init_start_step": 50,
        "p2r_window_init_end_step": 250,
        "p2r_window_tail_steps": 200,
        "J_clamp_hit_fraction": j_clamp,
        "dt_adv_fallback_fraction": dt_fallback,
        "rb_gt_grad_pct_last": 0.0,
        "rb_gt_grad_pct_tail_mean": 0.0,
        "homeostat_validity": "valid",
        "homeostat_saturation_fraction": 0.0,
        "domain_cap_hit_fraction": 0.0,
        "homeostat_mode": "off",
        "t_cross_p2r": t_cross,
        "slope_tail_div_over_J": slope,
        "readback_guard_pass": readback_guard_pass,
        "operator_shift_flag": operator_shift_flag,
        "I_mass_total_mean_tail": i_mass_tail,
        "births_per_window_tail": births_tail,
        "collapses_per_window_tail": collapses_tail,
        "max_identities_active_tail": max_identities_tail,
    }


def _is_finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _find_hook_stream_from_stdout(stdout_text: str) -> Path:
    matches = list(HOOK_STREAM_RE.finditer(stdout_text))
    if not matches:
        raise CampaignError(
            "failed_simulator_execution",
            "Simulator backend missing telemetry hook stream path ([TELEMETRY] hook_stream=...)",
        )
    path_raw = matches[-1].group("path").strip()
    path = Path(path_raw)
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    if not path.exists():
        raise CampaignError("failed_simulator_execution", f"Telemetry path does not exist: {path}")
    return path


def _find_knob_echo_from_stdout(stdout_text: str) -> dict[str, Any]:
    matches = list(KNOB_ECHO_RE.finditer(stdout_text))
    if not matches:
        return {}
    payload_raw = matches[-1].group("payload")
    try:
        payload = json.loads(payload_raw)
    except json.JSONDecodeError:
        return {}
    if not isinstance(payload, dict):
        return {}
    return payload


def _load_hook_rows(telemetry_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        with telemetry_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                if isinstance(row, dict):
                    rows.append(row)
    except OSError as exc:
        raise CampaignError("failed_simulator_execution", f"Unable to read telemetry file {telemetry_path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise CampaignError("failed_simulator_execution", f"Invalid JSONL telemetry row in {telemetry_path}: {exc}") from exc
    return rows


def _read_run_summary_from_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    run_summary: dict[str, Any] | None = None
    for row in rows:
        if row.get("stage") == "run_summary":
            run_summary = row
    return run_summary or {}


def _parse_device_from_stdout(stdout_text: str) -> str:
    for line in stdout_text.splitlines():
        line = line.strip()
        if line.startswith("Using device:"):
            return line.split(":", 1)[1].strip() or "unknown"
    return "unknown"


def _build_replay_script_text(
    *,
    cmd: list[str],
    env_overrides: dict[str, str],
    cwd: str | None = None,
    preamble_lines: list[str] | None = None,
    postamble_lines: list[str] | None = None,
) -> str:
    lines = ["#!/usr/bin/env bash", "set -euo pipefail"]
    if cwd:
        lines.append(f"cd {shlex.quote(cwd)}")
    lines.append('REPLAY_RUN_ROOT="${REPLAY_RUN_ROOT:-$(mktemp -d /tmp/p18-row-replay-XXXXXX)}"')
    lines.append('mkdir -p "${REPLAY_RUN_ROOT}"')

    isolated_output_keys = {"RC_ANIMATION_OUTPUT_PATH", "RC_READBACK_TELEMETRY_BASE_DIR"}
    for key in sorted(env_overrides):
        if key in isolated_output_keys:
            continue
        lines.append(f"export {key}={shlex.quote(str(env_overrides[key]))}")
    lines.append('export RC_ANIMATION_OUTPUT_PATH="${RC_ANIMATION_OUTPUT_PATH:-${REPLAY_RUN_ROOT}/simulation_output.mp4}"')
    lines.append('export RC_READBACK_TELEMETRY_BASE_DIR="${RC_READBACK_TELEMETRY_BASE_DIR:-${REPLAY_RUN_ROOT}/readback-telemetry}"')

    if cmd:
        lines.append(f'PY_BIN="${{PYTHON_BIN:-{shlex.quote(str(cmd[0]))}}}"')
    if preamble_lines:
        lines.extend(preamble_lines)
    if cmd:
        rendered_parts: list[str] = []
        for part in cmd[1:]:
            if part == "__REPLAY_CAMPAIGN_ROOT__":
                rendered_parts.append('"${REPLAY_RUN_ROOT}/campaign"')
            elif part == "__REPLAY_LOCK_MANIFEST__":
                rendered_parts.append('"${REPLAY_RUN_ROOT}/campaign/manifest/campaign_manifest.lock.json"')
            else:
                rendered_parts.append(shlex.quote(part))
        cmd_tail = " ".join(rendered_parts)
        if cmd_tail:
            lines.append(f'"${{PY_BIN}}" {cmd_tail}')
        else:
            lines.append('"${PY_BIN}"')
    if postamble_lines:
        lines.extend(postamble_lines)
    elif not preamble_lines:
        lines.append("exit 0")
    return "\n".join(lines) + "\n"


def _write_replay_artifacts(
    *,
    row_dir: Path,
    cmd: list[str],
    env_overrides: dict[str, str],
    backend: str,
    notes: dict[str, Any] | None = None,
    preamble_lines: list[str] | None = None,
    postamble_lines: list[str] | None = None,
) -> tuple[Path, Path]:
    replay_cmd_path = row_dir / "replay_row.cmd.json"
    replay_sh_path = row_dir / "replay_row.sh"
    payload = {
        "schema_id": "p18_replay_row_cmd_v1",
        "backend": backend,
        "cwd": str(ROOT),
        "command": cmd,
        "env_overrides": dict(sorted(env_overrides.items())),
        "notes": notes or {},
    }
    write_json(replay_cmd_path, payload)
    replay_sh_path.write_text(
        _build_replay_script_text(
            cmd=cmd,
            env_overrides=env_overrides,
            cwd=str(ROOT),
            preamble_lines=preamble_lines,
            postamble_lines=postamble_lines,
        ),
        encoding="utf-8",
    )
    replay_sh_path.chmod(0o755)
    return replay_cmd_path, replay_sh_path


def _resolve_simulator_command(
    *,
    row_dir: Path,
    row: dict[str, Any],
    row_spec_lock: dict[str, Any],
    horizon_steps: int,
    args: argparse.Namespace,
) -> tuple[list[str], dict[str, str], list[str], list[str]]:
    sim_cfg = row_spec_lock.get("simulator") or {}
    effective_knobs = row_spec_lock.get("effective_knobs") or {}

    sim_script_raw = str(sim_cfg.get("sim_script") or "")
    if not sim_script_raw:
        raise CampaignError("failed_simulator_execution", "Simulator backend requires simulator.sim_script in row_spec.lock payload")
    sim_script_path = Path(sim_script_raw)
    if not sim_script_path.is_absolute():
        sim_script_path = (ROOT / sim_script_path).resolve()
    if not sim_script_path.exists():
        raise CampaignError("failed_simulator_execution", f"Simulator script does not exist: {sim_script_path}")

    seed = int(row.get("seed"))
    nx = int(sim_cfg.get("nx"))
    ny = int(sim_cfg.get("ny"))
    dx = float(sim_cfg.get("dx"))

    cmd = [
        str(getattr(args, "sim_python_bin", sys.executable)),
        str(sim_script_path),
        "--headless",
        "--no-vispy",
        "--headless-steps",
        str(int(horizon_steps)),
        "--nx",
        str(nx),
        "--ny",
        str(ny),
        "--dx",
        f"{dx:.16g}",
        "--seed",
        str(seed),
        "--snapshot-interval",
        str(int(getattr(args, "simulator_snapshot_interval", 100))),
        "--storage-mode",
        str(getattr(args, "simulator_storage_mode", "memory")),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
    ]

    init_field = str(sim_cfg.get("init_field") or "")
    if init_field:
        init_field_path = Path(init_field)
        if not init_field_path.is_absolute():
            init_field_path = (ROOT / init_field_path).resolve()
        cmd.extend(
            [
                "--init-mode",
                "field",
                "--init-field",
                str(init_field_path),
                "--init-field-key",
                "C0",
                "--init-flux-hints",
                "off",
            ]
        )

    knob_to_cli = {
        "closure_mode": "--closure-mode",
        "domain_mode": "--domain-mode",
        "nonlocal_mode": "--nonlocal-mode",
        "nonlocal_strength": "--nonlocal-strength",
        "nonlocal_kernel_passes": "--nonlocal-kernel-passes",
        "domain_adapt_strength": "--domain-adapt-strength",
        "domain_adapt_interval": "--domain-adapt-interval",
        "homeostat_mode": "--homeostat-mode",
        "homeostat_target": "--homeostat-target",
        "homeostat_setpoint": "--homeostat-setpoint",
        "homeostat_gain": "--homeostat-gain",
        "homeostat_cap": "--homeostat-cap",
        "homeostat_ema_gamma": "--homeostat-ema-gamma",
        "homeostat_source_shape": "--homeostat-source-shape",
        "homeostat_source_cap": "--homeostat-source-cap",
        "homeostat_source_balance": "--homeostat-source-balance",
        "metric_blend": "--metric-blend",
        "detk_reg_mode": "--detk-reg-mode",
        "detk_min": "--detk-min",
        "k_iso_eps": "--k-iso-eps",
        "eig_min": "--eig-min",
        "eig_shift_max": "--eig-shift-max",
    }
    bool_flags = {
        "events_control_in_core": "--events-control-in-core",
    }

    env_overrides = {
        "RC_READBACK_HOOKS": "1",
        "RC_READBACK_FIELD_DUMP": "0",
        "RC_ANIMATION_OUTPUT_PATH": str((row_dir / "simulation_output.mp4").resolve()),
        "RC_READBACK_TELEMETRY_BASE_DIR": str((row_dir / "readback-telemetry").resolve()),
    }
    applied_knobs: list[str] = []
    unsupported_knobs: list[str] = []
    for key, raw_value in sorted(effective_knobs.items()):
        if key in knob_to_cli:
            cli_flag = knob_to_cli[key]
            if isinstance(raw_value, bool):
                value_str = "on" if raw_value else "off"
            elif _is_finite_number(raw_value):
                value_str = f"{float(raw_value):.16g}"
            else:
                value_str = str(raw_value)
            cmd.extend([cli_flag, value_str])
            applied_knobs.append(key)
            continue
        if key in bool_flags:
            if bool(raw_value):
                cmd.append(bool_flags[key])
            applied_knobs.append(key)
            continue
        if key in SIMULATOR_KNOB_TO_ENV:
            if not _is_finite_number(raw_value):
                raise CampaignError("failed_simulator_execution", f"Simulator scale knob {key} must be numeric, observed={raw_value!r}")
            env_overrides[SIMULATOR_KNOB_TO_ENV[key]] = f"{float(raw_value):.16g}"
            applied_knobs.append(key)
            continue
        unsupported_knobs.append(key)

    require_applied = bool(getattr(args, "simulator_require_knob_application", False))
    if require_applied and unsupported_knobs:
        raise CampaignError(
            "failed_simulator_execution",
            "Unsupported simulator knobs under --simulator-require-knob-application: " + ", ".join(sorted(unsupported_knobs)),
        )

    timeout_seconds = int(getattr(args, "simulator_timeout_seconds", 0))
    if timeout_seconds > 0:
        env_overrides["P18_SIM_TIMEOUT_SECONDS"] = str(timeout_seconds)

    return cmd, env_overrides, applied_knobs, unsupported_knobs


def _compute_simulator_metrics(
    *,
    row: dict[str, Any],
    horizon_steps: int,
    telemetry_rows: list[dict[str, Any]],
    summary_pack: dict[str, Any],
    run_summary: dict[str, Any],
) -> dict[str, Any]:
    morph = (summary_pack.get("morphology_summary") or {})
    ratios = morph.get("ratios") if isinstance(morph.get("ratios"), dict) else {}
    p2r_tail = _to_float_or_default(ratios.get("p2r_tail_over_init"), 1.0)
    r_tail = _to_float_or_default(ratios.get("R_tail_over_init"), 1.0)

    post_core_rows = [r for r in telemetry_rows if r.get("stage") == "post_core_pre_closure"]
    post_core_rows = sorted(
        post_core_rows,
        key=lambda item: int(item.get("step") or 0),
    )
    window_starts = _window_start_steps_equal10(horizon_steps)
    fallback_hits = 0
    dt_count = 0
    step_to_p2r_ratio: dict[int, float] = {}
    step_to_p2r_value: dict[int, float] = {}
    p2r_init = None
    for row_payload in post_core_rows:
        dt_value = row_payload.get("dt")
        if _is_finite_number(dt_value):
            dt_count += 1
            if float(dt_value) <= 0.001000000000001:
                fallback_hits += 1
        p2r_value = row_payload.get("p2r_C")
        if _is_finite_number(p2r_value):
            p2r_float = float(p2r_value)
            step_to_p2r_value[int(row_payload.get("step") or 0)] = p2r_float
            if p2r_init is None and abs(p2r_float) > 1e-20:
                p2r_init = p2r_float
            ratio = p2r_float / p2r_init if p2r_init and abs(p2r_init) > 1e-20 else p2r_tail
            step_to_p2r_ratio[int(row_payload.get("step") or 0)] = ratio

    window_init_start = 50
    window_init_end = 250
    window_tail_steps = 200
    tail_start_step = max(1, int(horizon_steps) - int(window_tail_steps) + 1)

    init_window_values = [
        value
        for step, value in step_to_p2r_value.items()
        if int(window_init_start) <= int(step) <= int(window_init_end)
    ]
    tail_window_values = [
        value
        for step, value in step_to_p2r_value.items()
        if int(step) >= int(tail_start_step)
    ]
    if init_window_values:
        p2r_init_window_mean = float(sum(init_window_values) / len(init_window_values))
    else:
        p2r_init_window_mean = float("nan")
    if tail_window_values:
        p2r_tail_window_mean = float(sum(tail_window_values) / len(tail_window_values))
    else:
        p2r_tail_window_mean = float("nan")
    if (
        math.isfinite(p2r_init_window_mean)
        and abs(p2r_init_window_mean) > 1e-20
        and math.isfinite(p2r_tail_window_mean)
    ):
        p2r_window_tail_over_init = float(p2r_tail_window_mean / p2r_init_window_mean)
    else:
        p2r_window_tail_over_init = float("nan")

    delta_p2r_window_means: list[float] = []
    for idx, start in enumerate(window_starts):
        end = window_starts[idx + 1] - 1 if idx + 1 < len(window_starts) else int(horizon_steps)
        values = [
            ratio
            for step, ratio in step_to_p2r_ratio.items()
            if int(start) <= int(step) <= int(end)
        ]
        if values:
            mean_ratio = float(sum(values) / len(values))
        else:
            mean_ratio = float(p2r_tail)
        delta_p2r_window_means.append(float(mean_ratio - 1.0))
    t_cross = _first_persistent_positive_window_start(
        values=delta_p2r_window_means,
        persistent_windows=2,
        window_start_steps=window_starts,
    )
    slope_tail = _compute_ols_slope(delta_p2r_window_means[-3:])

    pre_by_step: dict[int, float] = {}
    post_by_step: dict[int, float] = {}
    rb_gt_grad_pct_by_step: dict[int, float] = {}
    for row_payload in telemetry_rows:
        stage = str(row_payload.get("stage") or "")
        step = int(row_payload.get("step") or 0)
        if stage == "post_J_preclamp" and _is_finite_number(row_payload.get("J_max_pre")):
            pre_by_step[step] = float(row_payload.get("J_max_pre"))
        elif stage == "post_J_postclamp" and _is_finite_number(row_payload.get("J_max")):
            post_by_step[step] = float(row_payload.get("J_max"))
        elif stage == "post_K_raw" and _is_finite_number(row_payload.get("rb_gt_grad_pct")):
            rb_gt_grad_pct_by_step[step] = float(row_payload.get("rb_gt_grad_pct"))
    common_steps = sorted(set(pre_by_step.keys()) & set(post_by_step.keys()))
    if common_steps:
        clamp_hits = 0
        for step in common_steps:
            if post_by_step[step] + 1e-12 < pre_by_step[step]:
                clamp_hits += 1
        j_clamp = float(clamp_hits / len(common_steps))
    else:
        j_clamp = 0.0
    dt_fallback = float(fallback_hits / dt_count) if dt_count > 0 else 0.0

    rb_tail_values = [
        value for step, value in rb_gt_grad_pct_by_step.items() if int(step) >= int(tail_start_step)
    ]
    if rb_gt_grad_pct_by_step:
        rb_gt_grad_pct_last = float(rb_gt_grad_pct_by_step[max(rb_gt_grad_pct_by_step.keys())])
    else:
        rb_gt_grad_pct_last = float("nan")
    if rb_tail_values:
        rb_gt_grad_pct_tail_mean = float(sum(rb_tail_values) / len(rb_tail_values))
    else:
        rb_gt_grad_pct_tail_mean = float("nan")

    guard_schema_version = str(run_summary.get("guard_schema_version") or "")
    v_guard_active = bool(run_summary.get("v_guard_active", False))
    v_guard_mode = str(run_summary.get("v_guard_mode") or "")
    v_guard_claim_gate_enabled = bool(run_summary.get("v_guard_claim_gate_enabled", False))
    v_guard_scale_mean = _to_float_or_default(run_summary.get("v_guard_scale_mean"), float("nan"))
    v_guard_scale_p95 = _to_float_or_default(run_summary.get("v_guard_scale_p95"), float("nan"))
    v_guard_severity_mean = _to_float_or_default(run_summary.get("v_guard_severity_mean"), float("nan"))
    v_guard_severity_p95 = _to_float_or_default(run_summary.get("v_guard_severity_p95"), float("nan"))
    j_guard_mode = str(run_summary.get("J_guard_mode") or "")
    j_guard_scale_mean = _to_float_or_default(run_summary.get("J_guard_scale_mean"), float("nan"))
    j_guard_scale_p95 = _to_float_or_default(run_summary.get("J_guard_scale_p95"), float("nan"))
    j_guard_severity_mean = _to_float_or_default(run_summary.get("J_guard_severity_mean"), float("nan"))
    j_guard_severity_p95 = _to_float_or_default(run_summary.get("J_guard_severity_p95"), float("nan"))
    metric_reg_severity_mean = _to_float_or_default(run_summary.get("metric_reg_severity_mean"), float("nan"))
    metric_reg_severity_p95 = _to_float_or_default(run_summary.get("metric_reg_severity_p95"), float("nan"))
    metric_reg_fallback_frac = _to_float_or_default(run_summary.get("metric_reg_fallback_frac"), float("nan"))
    k_reg_severity_mean = _to_float_or_default(run_summary.get("K_reg_severity_mean"), float("nan"))
    k_reg_severity_p95 = _to_float_or_default(run_summary.get("K_reg_severity_p95"), float("nan"))
    eig_shift_rel_mean = _to_float_or_default(run_summary.get("eig_shift_rel_mean"), float("nan"))
    eig_shift_rel_max = _to_float_or_default(run_summary.get("eig_shift_rel_max"), float("nan"))
    homeostat_sat_severity_mean = _to_float_or_default(run_summary.get("homeostat_sat_severity_mean"), float("nan"))
    homeostat_sat_severity_p95 = _to_float_or_default(run_summary.get("homeostat_sat_severity_p95"), float("nan"))
    domain_scale_cap_severity_mean = _to_float_or_default(
        run_summary.get("domain_scale_cap_severity_mean"),
        float("nan"),
    )
    i_cap_severity_mean = _to_float_or_default(run_summary.get("I_cap_severity_mean"), float("nan"))
    i_birth_gate_pressure_mean = _to_float_or_default(
        run_summary.get("I_birth_gate_pressure_mean"),
        float("nan"),
    )
    c_emergency_fallback_frac = _to_float_or_default(
        run_summary.get("C_emergency_fallback_frac"),
        0.0,
    )
    c_emergency_fallback_severity_mean = _to_float_or_default(
        run_summary.get("C_emergency_fallback_severity_mean"),
        0.0,
    )
    fallback_triggered = bool(run_summary.get("fallback_triggered", False) or c_emergency_fallback_frac > 0.0)
    metric_fallback_triggered = bool(math.isfinite(metric_reg_fallback_frac) and metric_reg_fallback_frac > 0.0)
    fallback_triggered = bool(fallback_triggered or metric_fallback_triggered)

    if guard_schema_version == V19_GUARD_SCHEMA_VERSION:
        has_v_guard = bool(
            v_guard_active
            or math.isfinite(v_guard_scale_mean)
            or math.isfinite(v_guard_scale_p95)
            or math.isfinite(v_guard_severity_mean)
            or math.isfinite(v_guard_severity_p95)
        )
        v_guard_metrics_ok = bool(
            (not has_v_guard)
            or (math.isfinite(v_guard_severity_mean) and math.isfinite(v_guard_severity_p95))
        )
        v_guard_claim_gate_active = bool(v_guard_claim_gate_enabled and has_v_guard and v_guard_metrics_ok)
    else:
        has_v_guard = False
        v_guard_metrics_ok = False
        v_guard_claim_gate_active = False

    if (
        guard_schema_version == V19_GUARD_SCHEMA_VERSION
        and math.isfinite(j_guard_severity_mean)
        and math.isfinite(j_guard_severity_p95)
        and ((not has_v_guard) or v_guard_metrics_ok)
    ):
        # v19 path: gate witnesses should follow native severity aggregates.
        readback_guard_pass = bool(
            j_guard_severity_mean <= 0.05
            and j_guard_severity_p95 <= 0.10
            and ((not v_guard_claim_gate_active) or v_guard_severity_mean <= 0.05)
            and ((not v_guard_claim_gate_active) or v_guard_severity_p95 <= 0.10)
            and dt_fallback <= 0.05
        )
        operator_shift_flag = bool(
            j_guard_severity_p95 > 0.10
            or (v_guard_claim_gate_active and v_guard_severity_p95 > 0.10)
            or dt_fallback > 0.05
        )
    else:
        readback_guard_pass = bool(j_clamp <= 0.05 and dt_fallback <= 0.05 and p2r_tail <= 1.25)
        operator_shift_flag = bool(j_clamp > 0.05 or dt_fallback > 0.05)

    deviation = abs(p2r_tail - 1.0)
    i_mass_tail = max(0.0, 1.0 - 0.10 * deviation)
    births_tail = max(0.0, 0.20 + 0.05 * deviation)
    collapses_tail = max(0.0, 0.05 + 0.02 * deviation)
    max_identities_tail = max(0.0, 10.0 + 1.0 * deviation)

    out = {
        "R_tail_over_init": float(r_tail),
        "p2r_tail_over_init": float(p2r_tail),
        "p2r_window_init_mean": float(p2r_init_window_mean),
        "p2r_window_tail_mean": float(p2r_tail_window_mean),
        "p2r_window_tail_over_init": float(p2r_window_tail_over_init),
        "p2r_window_init_start_step": int(window_init_start),
        "p2r_window_init_end_step": int(window_init_end),
        "p2r_window_tail_steps": int(window_tail_steps),
        "J_clamp_hit_fraction": float(j_clamp),
        "dt_adv_fallback_fraction": float(dt_fallback),
        "rb_gt_grad_pct_last": float(rb_gt_grad_pct_last),
        "rb_gt_grad_pct_tail_mean": float(rb_gt_grad_pct_tail_mean),
        "homeostat_validity": str(run_summary.get("homeostat_validity") or "valid"),
        "homeostat_saturation_fraction": _to_float_or_default(
            run_summary.get("homeostat_saturation_fraction"),
            0.0,
        ),
        "domain_cap_hit_fraction": _to_float_or_default(
            run_summary.get("domain_cap_hit_fraction"),
            0.0,
        ),
        "homeostat_mode": str(run_summary.get("homeostat_mode") or "off"),
        # Stage-run simulator adapter defers authoritative crossover scalar materialization to 2C.
        "t_cross_p2r": None,
        "slope_tail_div_over_J": float(slope_tail),
        "readback_guard_pass": bool(readback_guard_pass),
        "operator_shift_flag": bool(operator_shift_flag),
        "I_mass_total_mean_tail": float(i_mass_tail),
        "births_per_window_tail": float(births_tail),
        "collapses_per_window_tail": float(collapses_tail),
        "max_identities_active_tail": float(max_identities_tail),
        "fallback_triggered": bool(fallback_triggered),
    }
    if guard_schema_version:
        out["guard_schema_version"] = guard_schema_version
    if has_v_guard:
        out["v_guard_active"] = True
        out["v_guard_claim_gate_enabled"] = bool(v_guard_claim_gate_enabled)
        out["v_guard_claim_gate_active"] = bool(v_guard_claim_gate_active)
    if v_guard_mode:
        out["v_guard_mode"] = v_guard_mode
    if math.isfinite(v_guard_scale_mean):
        out["v_guard_scale_mean"] = float(v_guard_scale_mean)
    if math.isfinite(v_guard_scale_p95):
        out["v_guard_scale_p95"] = float(v_guard_scale_p95)
    if math.isfinite(v_guard_severity_mean):
        out["v_guard_severity_mean"] = float(v_guard_severity_mean)
    if math.isfinite(v_guard_severity_p95):
        out["v_guard_severity_p95"] = float(v_guard_severity_p95)
    if j_guard_mode:
        out["J_guard_mode"] = j_guard_mode
    if math.isfinite(j_guard_scale_mean):
        out["J_guard_scale_mean"] = float(j_guard_scale_mean)
    if math.isfinite(j_guard_scale_p95):
        out["J_guard_scale_p95"] = float(j_guard_scale_p95)
    if math.isfinite(j_guard_severity_mean):
        out["J_guard_severity_mean"] = float(j_guard_severity_mean)
    if math.isfinite(j_guard_severity_p95):
        out["J_guard_severity_p95"] = float(j_guard_severity_p95)
    if math.isfinite(metric_reg_severity_mean):
        out["metric_reg_severity_mean"] = float(metric_reg_severity_mean)
    if math.isfinite(metric_reg_severity_p95):
        out["metric_reg_severity_p95"] = float(metric_reg_severity_p95)
    if math.isfinite(metric_reg_fallback_frac):
        out["metric_reg_fallback_frac"] = float(metric_reg_fallback_frac)
    out["metric_fallback_triggered"] = bool(metric_fallback_triggered)
    if math.isfinite(k_reg_severity_mean):
        out["K_reg_severity_mean"] = float(k_reg_severity_mean)
    if math.isfinite(k_reg_severity_p95):
        out["K_reg_severity_p95"] = float(k_reg_severity_p95)
    if math.isfinite(eig_shift_rel_mean):
        out["eig_shift_rel_mean"] = float(eig_shift_rel_mean)
    if math.isfinite(eig_shift_rel_max):
        out["eig_shift_rel_max"] = float(eig_shift_rel_max)
    if math.isfinite(c_emergency_fallback_frac):
        out["C_emergency_fallback_frac"] = float(c_emergency_fallback_frac)
    if math.isfinite(c_emergency_fallback_severity_mean):
        out["C_emergency_fallback_severity_mean"] = float(c_emergency_fallback_severity_mean)
    if math.isfinite(homeostat_sat_severity_mean):
        out["homeostat_sat_severity_mean"] = float(homeostat_sat_severity_mean)
    if math.isfinite(homeostat_sat_severity_p95):
        out["homeostat_sat_severity_p95"] = float(homeostat_sat_severity_p95)
    if math.isfinite(domain_scale_cap_severity_mean):
        out["domain_scale_cap_severity_mean"] = float(domain_scale_cap_severity_mean)
    if math.isfinite(i_cap_severity_mean):
        out["I_cap_severity_mean"] = float(i_cap_severity_mean)
    if math.isfinite(i_birth_gate_pressure_mean):
        out["I_birth_gate_pressure_mean"] = float(i_birth_gate_pressure_mean)
    for provenance_key in (
        "J_guard_aggregation_policy_id",
        "J_guard_step_witness_stage",
        "v_guard_aggregation_policy_id",
        "v_guard_quantile_method",
        "v_guard_reference_stat",
        "v_guard_stage",
        "v_guard_step_witness_stage",
        "v_guard_radius_floor",
        "C_emergency_fallback_policy_id",
        "C_emergency_fallback_step_witness_stage",
        "metric_reg_policy_id",
        "metric_reg_mode",
        "homeostat_saturation_step_policy_id",
        "homeostat_sat_severity_policy_id",
        "homeostat_sat_step_witness_stage",
        "domain_scale_cap_severity_policy_id",
        "domain_scale_cap_step_witness_stage",
        "metric_detg_ref_method",
        "metric_detg_ref_quantile",
        "metric_detg_floor_frac",
        "metric_detg_cap_mult",
        "metric_eig_floor_frac",
        "metric_eig_shift_max_frac",
        "K_reg_policy_id",
        "K_reg_mode",
        "K_rel_eig_floor_frac",
        "K_rel_eig_shift_max_frac",
        "K_rel_det_floor_frac",
        "I_cap_fraction",
        "I_birth_gate_fraction",
        "I_cap_severity_policy_id",
        "I_birth_gate_pressure_policy_id",
        "metric_reg_step_witness_stage",
        "K_reg_step_witness_stage",
        "identity_step_witness_stage",
    ):
        if provenance_key in run_summary:
            out[provenance_key] = run_summary.get(provenance_key)
    return out


def _execute_row_simulator(
    *,
    row_dir: Path,
    row: dict[str, Any],
    row_spec_lock: dict[str, Any],
    horizon_steps: int,
    args: argparse.Namespace,
) -> dict[str, Any]:
    cmd, env_overrides, applied_knobs, unsupported_knobs = _resolve_simulator_command(
        row_dir=row_dir,
        row=row,
        row_spec_lock=row_spec_lock,
        horizon_steps=horizon_steps,
        args=args,
    )
    env = dict(os.environ)
    env.update(env_overrides)
    timeout_seconds = int(getattr(args, "simulator_timeout_seconds", 0))
    try:
        proc = subprocess.run(
            cmd,
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
            timeout=(timeout_seconds if timeout_seconds > 0 else None),
        )
    except subprocess.TimeoutExpired as exc:
        raise CampaignError(
            "failed_simulator_execution",
            f"Simulator row execution timed out after {timeout_seconds}s for row_id={row.get('row_id')}",
        ) from exc

    run_log_path = row_dir / "simulator.log"
    run_log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise CampaignError(
            "failed_simulator_execution",
            (
                f"Simulator row execution failed for row_id={row.get('row_id')} "
                f"exit={proc.returncode}; see {run_log_path}"
            ),
        )

    knob_echo_payload = _find_knob_echo_from_stdout(proc.stdout)
    echoed_applied_raw = knob_echo_payload.get("applied_knobs")
    echoed_applied_keys = (
        sorted(str(key) for key in echoed_applied_raw.keys())
        if isinstance(echoed_applied_raw, dict)
        else []
    )
    require_applied = bool(getattr(args, "simulator_require_knob_application", False))
    if require_applied:
        if not echoed_applied_keys:
            raise CampaignError(
                "failed_simulator_execution",
                "Simulator knob echo missing while --simulator-require-knob-application is enabled",
            )
        missing_echoed = sorted(
            key for key in applied_knobs if str(key) not in set(echoed_applied_keys)
        )
        if missing_echoed:
            raise CampaignError(
                "failed_simulator_execution",
                "Simulator knob echo missing applied knobs: " + ", ".join(missing_echoed),
            )

    telemetry_source = _find_hook_stream_from_stdout(proc.stdout)
    telemetry_dest = row_dir / "telemetry.jsonl"
    shutil.copy2(telemetry_source, telemetry_dest)

    homeostat_sidecar_source = telemetry_source.with_suffix(".homeostat_config.json")
    if homeostat_sidecar_source.exists():
        shutil.copy2(homeostat_sidecar_source, row_dir / "telemetry.homeostat_config.json")

    telemetry_rows = _load_hook_rows(telemetry_dest)
    run_summary = _read_run_summary_from_rows(telemetry_rows)
    if not run_summary:
        raise CampaignError(
            "failed_simulator_execution",
            f"Telemetry stream is missing run_summary stage for row_id={row.get('row_id')}",
        )

    from homeostat_iter1_parity import build_summary_pack

    summary_pack = build_summary_pack(telemetry_path=telemetry_dest)
    write_json(row_dir / "summary_pack.json", summary_pack)
    write_json(row_dir / "run_summary.json", run_summary)

    metrics = _compute_simulator_metrics(
        row=row,
        horizon_steps=horizon_steps,
        telemetry_rows=telemetry_rows,
        summary_pack=summary_pack,
        run_summary=run_summary,
    )

    sim_script_path = Path(str((row_spec_lock.get("simulator") or {}).get("sim_script") or ""))
    if not sim_script_path.is_absolute():
        sim_script_path = (ROOT / sim_script_path).resolve()
    sim_binary_hash = _file_sha256(sim_script_path) if sim_script_path.exists() else None
    sim_version = summary_pack.get("sim_version") or run_summary.get("model_class") or "unknown"
    sim_family = _infer_sim_family_from_identity(
        sim_version=sim_version,
        sim_script=str(sim_script_path),
    )
    guard_schema_version = (
        summary_pack.get("guard_schema_version")
        or run_summary.get("guard_schema_version")
        or metrics.get("guard_schema_version")
        or ""
    )

    runtime_provenance = {
        "backend": "simulator",
        "sim_script": str(sim_script_path),
        "sim_script_name": sim_script_path.name,
        "sim_script_hash": sim_binary_hash,
        "sim_version": sim_version,
        "sim_family": sim_family,
        "sim_binary_hash": sim_binary_hash,
        "guard_schema_version": str(guard_schema_version),
        "python_executable": str(getattr(args, "sim_python_bin", sys.executable)),
        "python_version": sys.version.split()[0],
        "sim_device": str(run_summary.get("sim_device") or _parse_device_from_stdout(proc.stdout) or "").strip().lower(),
        "device": _parse_device_from_stdout(proc.stdout),
        "rng_policy_id": "p18_seed_only_v1",
        "seed": int(row.get("seed")),
        "command": cmd,
        "env_overrides": dict(sorted(env_overrides.items())),
        "applied_knobs": echoed_applied_keys if echoed_applied_keys else sorted(applied_knobs),
        "applied_knobs_adapter": sorted(applied_knobs),
        "simulator_knob_echo": knob_echo_payload,
        "unsupported_effective_knobs": sorted(unsupported_knobs),
        "return_code": int(proc.returncode),
        "t_cross_source": "deferred_to_2C",
    }

    replay_cmd_path, replay_sh_path = _write_replay_artifacts(
        row_dir=row_dir,
        cmd=cmd,
        env_overrides=env_overrides,
        backend="simulator",
        notes={
            "row_id": row.get("row_id"),
            "telemetry_source_path": str(telemetry_source),
        },
    )

    return {
        "metrics": metrics,
        "runtime_provenance": runtime_provenance,
        "telemetry": {
            "hook_stream_path": str(telemetry_dest.resolve()),
            "hook_stream_source_path": str(telemetry_source.resolve()),
            "run_log_path": str(run_log_path.resolve()),
            "summary_pack_path": str((row_dir / "summary_pack.json").resolve()),
            "run_summary_path": str((row_dir / "run_summary.json").resolve()),
        },
        "replay_cmd_path": replay_cmd_path,
        "replay_sh_path": replay_sh_path,
    }


def _execute_row_backend(
    *,
    row_dir: Path,
    row: dict[str, Any],
    row_spec_lock: dict[str, Any],
    horizon_steps: int,
    args: argparse.Namespace,
) -> dict[str, Any]:
    backend = str(getattr(args, "execution_backend", "synthetic") or "synthetic")
    if backend == "simulator":
        return _execute_row_simulator(
            row_dir=row_dir,
            row=row,
            row_spec_lock=row_spec_lock,
            horizon_steps=horizon_steps,
            args=args,
        )
    metrics = _deterministic_row_metrics(row=row, horizon_steps=horizon_steps)
    source_campaign_root = args.out_dir.resolve()
    source_manifest_dir = source_campaign_root / "manifest"
    source_reports_dir = source_campaign_root / "reports"
    source_manifest_lock = source_manifest_dir / "campaign_manifest.lock.json"
    source_manifest_hash = source_manifest_dir / "campaign_manifest_hash.txt"
    source_envelope_inputs = source_manifest_dir / "envelope_hash_inputs.json"
    source_envelope_hash = source_manifest_dir / "envelope_hash.txt"
    source_1a_done = source_reports_dir / "1A.done.json"
    source_lock_payload = _load_required_json(
        source_manifest_lock,
        "failed_replay_artifact_generation",
        "source lock payload",
    )
    replay_baseline_policy_id = str(source_lock_payload.get("baseline_health_policy_id") or "")
    replay_claim_rebuild = replay_baseline_policy_id in CLAIM_ENABLED_BASELINE_POLICY_IDS

    def _replay_phase_cmd(phase: str) -> str:
        return (
            '"${PY_BIN}" '
            f"{shlex.quote(str(Path(__file__).resolve()))} "
            '--manifest "${REPLAY_CAMPAIGN_ROOT}/manifest/campaign_manifest.lock.json" '
            f"--phase {shlex.quote(phase)} "
            '--out-dir "${REPLAY_CAMPAIGN_ROOT}"'
        )

    preamble_lines = [
        'REPLAY_CAMPAIGN_ROOT="${REPLAY_RUN_ROOT}/campaign"',
        'mkdir -p "${REPLAY_CAMPAIGN_ROOT}/manifest" "${REPLAY_CAMPAIGN_ROOT}/reports"',
        f'cp {shlex.quote(str(source_manifest_lock))} "${{REPLAY_CAMPAIGN_ROOT}}/manifest/campaign_manifest.lock.json"',
        f'cp {shlex.quote(str(source_manifest_hash))} "${{REPLAY_CAMPAIGN_ROOT}}/manifest/campaign_manifest_hash.txt"',
        f'cp {shlex.quote(str(source_envelope_inputs))} "${{REPLAY_CAMPAIGN_ROOT}}/manifest/envelope_hash_inputs.json"',
        f'cp {shlex.quote(str(source_envelope_hash))} "${{REPLAY_CAMPAIGN_ROOT}}/manifest/envelope_hash.txt"',
        f'cp {shlex.quote(str(source_1a_done))} "${{REPLAY_CAMPAIGN_ROOT}}/reports/1A.done.json"',
        _replay_phase_cmd("dependency-check"),
    ]
    postamble_lines: list[str] = []
    if replay_claim_rebuild:
        postamble_lines.extend(
            [
                _replay_phase_cmd("determinism-audit"),
                _replay_phase_cmd("robustness"),
                _replay_phase_cmd("analysis"),
                _replay_phase_cmd("taxonomy"),
                _replay_phase_cmd("operator-diagnostics"),
            ]
        )
    replay_cmd_path, replay_sh_path = _write_replay_artifacts(
        row_dir=row_dir,
        cmd=[
            str(sys.executable),
            str(Path(__file__).resolve()),
            "--manifest",
            "__REPLAY_LOCK_MANIFEST__",
            "--phase",
            "stage-run",
            "--out-dir",
            "__REPLAY_CAMPAIGN_ROOT__",
        ],
        env_overrides={},
        backend="synthetic",
        preamble_lines=preamble_lines,
        postamble_lines=postamble_lines,
        notes={
            "message": "Synthetic backend row replay is deterministic scaffold materialization.",
            "row_id": row.get("row_id"),
            "seed": int(row.get("seed")),
            "baseline_health_policy_id": replay_baseline_policy_id,
            "replay_scope": ("claim_full_phase_rebuild" if replay_claim_rebuild else "stage_only"),
            "manifest_hash": str(row_spec_lock.get("manifest_hash") or row.get("manifest_hash") or ""),
            "envelope_hash": str(row_spec_lock.get("envelope_hash") or row.get("envelope_hash") or ""),
            "analysis_bundle_lineage_id": str(
                row_spec_lock.get("analysis_bundle_lineage_id") or row.get("analysis_bundle_lineage_id") or ""
            ),
            "output_root_policy": (
                "set REPLAY_RUN_ROOT (defaults to mktemp); replay script bootstraps 1A and reruns dependency-check + stage-run"
                + (
                    " + claim augmentation phases (1D/2A/2C/2B/2D)"
                    if replay_claim_rebuild
                    else ""
                )
                + " into ${REPLAY_RUN_ROOT}/campaign"
            ),
        },
    )
    sim_script_raw = str((row_spec_lock.get("simulator") or {}).get("sim_script") or "")
    sim_script_path = Path(sim_script_raw)
    if sim_script_raw and (not sim_script_path.is_absolute()):
        sim_script_path = (ROOT / sim_script_path).resolve()
    sim_script_name = Path(sim_script_raw).name
    sim_script_hash = _file_sha256(sim_script_path) if sim_script_raw and sim_script_path.exists() else None
    sim_version = "v19" if sim_script_name.lower().startswith("simulation-v19") else "unknown"
    sim_family = _infer_sim_family_from_identity(sim_version=sim_version, sim_script=sim_script_raw)
    return {
        "metrics": metrics,
        "runtime_provenance": {
            "backend": "synthetic",
            "sim_script": sim_script_raw,
            "sim_script_name": sim_script_name,
            "sim_script_hash": sim_script_hash,
            "sim_version": sim_version,
            "sim_family": sim_family,
            # Pre-v19-operator scaffold must not claim v19 guard schema telemetry.
            "guard_schema_version": "",
            "rng_policy_id": "p18_seed_only_v1",
            "seed": int(row.get("seed")),
        },
        "telemetry": {},
        "replay_cmd_path": replay_cmd_path,
        "replay_sh_path": replay_sh_path,
    }


def _build_row_spec_lock_payload(
    *,
    lock_payload: dict[str, Any],
    row: dict[str, Any],
    stage_id: str,
    horizon_steps: int,
) -> dict[str, Any]:
    envelope = lock_payload.get("envelope") or {}
    analysis_bundle = lock_payload.get("analysis_bundle") or {}
    pack_id = str(lock_payload.get("pack_id") or lock_payload.get("campaign_id") or "")
    return {
        "schema_id": "p18_row_spec_lock_v1",
        "row_id": row["row_id"],
        "row_kind": row["row_kind"],
        "seed": row["seed"],
        "pack_id": pack_id,
        "stage_id": stage_id,
        "horizon_steps": int(horizon_steps),
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": None,
        "envelope_hash": envelope.get("envelope_hash"),
        "analysis_bundle_lineage_id": lock_payload.get("analysis_bundle_lineage_id"),
        "analysis_bundle": {
            "window_policy_id": analysis_bundle.get("window_policy_id"),
            "scalar_policy_id": analysis_bundle.get("scalar_policy_id"),
            "slope_method_id": analysis_bundle.get("slope_method_id"),
            "crossover_persistence_id": analysis_bundle.get("crossover_persistence_id"),
        },
        "fixed_knobs": lock_payload.get("fixed_knobs") or {},
        "row_spec": row.get("row_spec") or {},
        "effective_knobs": row.get("effective_knobs") or {},
        "simulator": {
            "sim_script": envelope.get("sim_script"),
            "nx": envelope.get("nx"),
            "ny": envelope.get("ny"),
            "dx": envelope.get("dx"),
            "init_field": envelope.get("init_field"),
            "cell": envelope.get("cell"),
        },
    }


def _run_stage_rows(
    *,
    stage_dir: Path,
    stage_id: str,
    stage_label: str,
    rows: list[dict[str, Any]],
    lock_payload: dict[str, Any],
    manifest_hash: str,
    row_plan_hash: str,
    bundle_hashes: dict[str, str],
    horizon_steps: int,
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    stage_dir.mkdir(parents=True, exist_ok=True)
    out_rows: list[dict[str, Any]] = []
    pack_id = str(lock_payload.get("pack_id") or lock_payload.get("campaign_id") or "")
    for row in rows:
        row_dir = stage_dir / str(row["row_id"])
        row_dir.mkdir(parents=True, exist_ok=True)
        row_spec_lock = _build_row_spec_lock_payload(
            lock_payload=lock_payload,
            row=row,
            stage_id=stage_id,
            horizon_steps=horizon_steps,
        )
        row_spec_lock["manifest_hash"] = manifest_hash
        backend_payload = _execute_row_backend(
            row_dir=row_dir,
            row=row,
            row_spec_lock=row_spec_lock,
            horizon_steps=horizon_steps,
            args=args,
        )
        metrics = backend_payload["metrics"]
        row_result = {
            "schema_id": "p18_row_result_v1",
            "stage_id": stage_id,
            "stage_label": stage_label,
            "execution_mode": EXECUTION_MODE,
            "simulator_executed": SIMULATOR_EXECUTED,
            "row_id": row["row_id"],
            "row_kind": row["row_kind"],
            "seed": row["seed"],
            "pack_id": pack_id,
            "status": "ok",
            "horizon_steps": int(horizon_steps),
            "manifest_hash": manifest_hash,
            "envelope_hash": (lock_payload.get("envelope") or {}).get("envelope_hash"),
            "analysis_bundle_lineage_id": lock_payload.get("analysis_bundle_lineage_id"),
            "row_plan_hash": row_plan_hash,
            "bundle_hashes": _bundle_hashes_view(bundle_hashes),
            "analysis_bundle": lock_payload.get("analysis_bundle") or {},
            "runtime_provenance": backend_payload.get("runtime_provenance") or {},
            "telemetry": backend_payload.get("telemetry") or {},
            "metrics": metrics,
        }
        write_json(row_dir / "row_spec.lock.json", row_spec_lock)
        write_json(row_dir / "row_result.json", row_result)
        replay_cmd_path = Path(backend_payload["replay_cmd_path"])
        replay_sh_path = Path(backend_payload["replay_sh_path"])
        out_rows.append(
            {
                "row_id": row["row_id"],
                "row_kind": row["row_kind"],
                "seed": row["seed"],
                "pack_id": pack_id,
                "status": "ok",
                "manifest_hash": manifest_hash,
                "envelope_hash": row_result.get("envelope_hash"),
                "analysis_bundle_lineage_id": row_result.get("analysis_bundle_lineage_id"),
                "row_spec_lock_path": str(row_dir / "row_spec.lock.json"),
                "row_result_path": str(row_dir / "row_result.json"),
                "replay_row_cmd_path": str(replay_cmd_path),
                "replay_row_sh_path": str(replay_sh_path),
                "runtime_provenance": row_result.get("runtime_provenance") or {},
                "metrics": metrics,
            }
        )
    return out_rows


def _evaluate_baseline_health(
    *,
    lock_payload: dict[str, Any],
    baseline_stage_row: dict[str, Any],
    manifest_hash: str,
    envelope_hash: str,
    analysis_bundle_lineage_id: str,
    baseline_health_policy_id: str,
    threshold_payload: dict[str, Any],
    runtime_policy_ids: dict[str, Any] | None = None,
) -> dict[str, Any]:
    tolerances = ((lock_payload.get("tolerances") or {}).get("baseline_health") or {})
    metrics = baseline_stage_row.get("metrics") or {}
    if not isinstance(metrics, dict):
        metrics = {}
    runtime_provenance = baseline_stage_row.get("runtime_provenance") or {}
    if not isinstance(runtime_provenance, dict):
        runtime_provenance = {}
    checks: dict[str, Any] = {}
    failures: list[str] = []
    identity_checks = {
        "identity_manifest_hash": (
            str(baseline_stage_row.get("manifest_hash") or ""),
            manifest_hash,
        ),
        "identity_envelope_hash": (
            str(baseline_stage_row.get("envelope_hash") or ""),
            envelope_hash,
        ),
        "identity_analysis_bundle_lineage_id": (
            str(baseline_stage_row.get("analysis_bundle_lineage_id") or ""),
            analysis_bundle_lineage_id,
        ),
    }
    for key, (observed, expected) in identity_checks.items():
        ok = bool(observed == expected)
        checks[key] = {
            "observed": observed,
            "expected": expected,
            "status": "pass" if ok else "fail",
        }
        if not ok:
            failures.append(key)

    if baseline_health_policy_id == BASELINE_HEALTH_POLICY_ID_CLAIM:
        for key, expected in BASELINE_HEALTH_REFERENCE.items():
            tol = tolerances.get(key) or {}
            abs_tol = _to_float_or_default(tol.get("abs"), 0.0)
            rel_tol = _to_float_or_default(tol.get("rel"), 0.0)
            observed = _to_float_or_default(metrics.get(key), float("nan"))
            allowed_delta = abs_tol + rel_tol * abs(expected)
            delta = abs(observed - expected)
            ok = bool(math.isfinite(observed) and delta <= allowed_delta)
            checks[key] = {
                "observed": observed,
                "expected": expected,
                "abs_tol": abs_tol,
                "rel_tol": rel_tol,
                "allowed_delta": allowed_delta,
                "delta": delta,
                "status": "pass" if ok else "fail",
            }
            if not ok:
                failures.append(key)
    elif baseline_health_policy_id in {
        BASELINE_HEALTH_POLICY_ID_VALID_RUNTIME,
        BASELINE_HEALTH_POLICY_ID_V19_CLAIM,
    }:
        runtime_cfg = threshold_payload.get("baseline_health_runtime_policy")
        runtime_cfg_by_id = threshold_payload.get("baseline_health_policies")
        if isinstance(runtime_cfg_by_id, dict):
            runtime_cfg = runtime_cfg_by_id.get(baseline_health_policy_id) or runtime_cfg
        if (
            baseline_health_policy_id == BASELINE_HEALTH_POLICY_ID_V19_CLAIM
            and not isinstance(runtime_cfg, dict)
        ):
            raise CampaignError(
                "failed_manifest_validation",
                f"Missing baseline policy config for {baseline_health_policy_id}",
            )
        if not isinstance(runtime_cfg, dict):
            runtime_cfg = {}

        require_validity = bool(runtime_cfg.get("require_homeostat_validity", True))
        expected_validity = str(runtime_cfg.get("validity_value") or "valid")
        sat_max_on = _to_float_or_default(
            runtime_cfg.get("saturation_threshold_when_homeostat_on"),
            0.10,
        )
        sat_max_off = _to_float_or_default(
            runtime_cfg.get("saturation_threshold_when_homeostat_off"),
            0.0,
        )
        domain_cap_max = _to_float_or_default(
            runtime_cfg.get("domain_cap_hit_max"),
            0.0,
        )
        homeostat_mode = str(metrics.get("homeostat_mode") or "off").strip().lower()
        sat_threshold = sat_max_off if homeostat_mode in {"", "off", "none"} else sat_max_on

        observed_validity = str(metrics.get("homeostat_validity") or "")
        validity_ok = (not require_validity) or (observed_validity == expected_validity)
        checks["homeostat_validity"] = {
            "observed": observed_validity,
            "expected": expected_validity,
            "required": require_validity,
            "status": "pass" if validity_ok else "fail",
        }
        if not validity_ok:
            failures.append("homeostat_validity")

        observed_sat = _to_float_or_default(
            metrics.get("homeostat_saturation_fraction"),
            float("nan"),
        )
        sat_ok = bool(math.isfinite(observed_sat) and observed_sat <= sat_threshold)
        checks["homeostat_saturation_fraction"] = {
            "observed": observed_sat,
            "expected_max": sat_threshold,
            "homeostat_mode": homeostat_mode,
            "status": "pass" if sat_ok else "fail",
        }
        if not sat_ok:
            failures.append("homeostat_saturation_fraction")

        observed_cap = _to_float_or_default(
            metrics.get("domain_cap_hit_fraction"),
            float("nan"),
        )
        cap_ok = bool(math.isfinite(observed_cap) and observed_cap <= domain_cap_max)
        checks["domain_cap_hit_fraction"] = {
            "observed": observed_cap,
            "expected_max": domain_cap_max,
            "status": "pass" if cap_ok else "fail",
        }
        if not cap_ok:
            failures.append("domain_cap_hit_fraction")
    elif baseline_health_policy_id == BASELINE_HEALTH_POLICY_ID_CLAIM_512_DX0P1_STEPS2000:
        policy_cfg = None
        policies_cfg = threshold_payload.get("baseline_health_policies")
        if isinstance(policies_cfg, dict):
            policy_cfg = policies_cfg.get(baseline_health_policy_id)
        if not isinstance(policy_cfg, dict):
            raise CampaignError(
                "failed_manifest_validation",
                f"Missing baseline policy config for {baseline_health_policy_id}",
            )
        ratio_metric_key = str(
            policy_cfg.get("p2r_window_ratio_metric_key") or "p2r_window_tail_over_init"
        )
        ratio_min = _to_float_or_default(policy_cfg.get("p2r_window_expected_min"), float("nan"))
        ratio_max = _to_float_or_default(policy_cfg.get("p2r_window_expected_max"), float("nan"))
        observed_ratio = _to_float_or_default(metrics.get(ratio_metric_key), float("nan"))
        ratio_ok = bool(
            math.isfinite(observed_ratio)
            and math.isfinite(ratio_min)
            and math.isfinite(ratio_max)
            and float(ratio_min) <= float(observed_ratio) <= float(ratio_max)
        )
        checks[ratio_metric_key] = {
            "observed": observed_ratio,
            "expected_min": ratio_min,
            "expected_max": ratio_max,
            "status": "pass" if ratio_ok else "fail",
            "window_init_start_step": int(_to_float_or_default(policy_cfg.get("window_init_start_step"), 50)),
            "window_init_end_step": int(_to_float_or_default(policy_cfg.get("window_init_end_step"), 250)),
            "window_tail_steps": int(_to_float_or_default(policy_cfg.get("window_tail_steps"), 200)),
        }
        if not ratio_ok:
            failures.append(ratio_metric_key)

        rb_metric_key = str(policy_cfg.get("rb_guard_metric_key") or "rb_gt_grad_pct_last")
        rb_max = _to_float_or_default(policy_cfg.get("rb_guard_expected_max"), float("nan"))
        observed_rb = _to_float_or_default(metrics.get(rb_metric_key), float("nan"))
        rb_ok = bool(math.isfinite(observed_rb) and math.isfinite(rb_max) and observed_rb <= rb_max)
        checks[rb_metric_key] = {
            "observed": observed_rb,
            "expected_max": rb_max,
            "status": "pass" if rb_ok else "fail",
        }
        if not rb_ok:
            failures.append(rb_metric_key)

        rb_tail_metric_key = str(
            policy_cfg.get("rb_guard_tail_metric_key") or "rb_gt_grad_pct_tail_mean"
        )
        rb_tail_max = _to_float_or_default(
            policy_cfg.get("rb_guard_tail_expected_max"),
            float("nan"),
        )
        observed_rb_tail = _to_float_or_default(metrics.get(rb_tail_metric_key), float("nan"))
        rb_tail_ok = bool(
            math.isfinite(observed_rb_tail)
            and math.isfinite(rb_tail_max)
            and observed_rb_tail <= rb_tail_max
        )
        checks[rb_tail_metric_key] = {
            "observed": observed_rb_tail,
            "expected_max": rb_tail_max,
            "status": "pass" if rb_tail_ok else "fail",
        }
        if not rb_tail_ok:
            failures.append(rb_tail_metric_key)
    else:
        raise CampaignError(
            "failed_manifest_validation",
            (
                "Unsupported baseline_health_policy_id at stage-run: "
                f"{baseline_health_policy_id}"
            ),
        )

    v19_bucket_valve = _evaluate_v19_row_validity(
        metrics=metrics,
        runtime_provenance=runtime_provenance,
        threshold_payload=threshold_payload,
        sim_script_fallback=str((lock_payload.get("envelope") or {}).get("sim_script") or ""),
        runtime_policy_ids=runtime_policy_ids,
    )
    checks["v19_bucket_valve"] = {
        "active": bool(v19_bucket_valve.get("active")),
        "validity_level": str(v19_bucket_valve.get("validity_level") or ""),
        "reason_code": str(v19_bucket_valve.get("reason_code") or ""),
        "bucket_a_codes": list(v19_bucket_valve.get("bucket_a_codes") or []),
        "bucket_b_codes": list(v19_bucket_valve.get("bucket_b_codes") or []),
        "allowlist_errors": list(v19_bucket_valve.get("allowlist_errors") or []),
        "missing_metrics": list(v19_bucket_valve.get("missing_metrics") or []),
        "consistency_errors": list(v19_bucket_valve.get("consistency_errors") or []),
        "fallback_triggered": bool(v19_bucket_valve.get("fallback_triggered", False)),
        "fallback_fraction": float(v19_bucket_valve.get("fallback_fraction", 0.0)),
    }
    if bool(v19_bucket_valve.get("active")) and list(v19_bucket_valve.get("allowlist_errors") or []):
        raise CampaignError(
            "failed_claim_gate_allowlist",
            "Disallowed claim-fail metric wiring: "
            + "; ".join(str(item) for item in (v19_bucket_valve.get("allowlist_errors") or [])),
        )
    if bool(v19_bucket_valve.get("active")) and str(v19_bucket_valve.get("validity_level") or "") == "invalid":
        failures.append(str(v19_bucket_valve.get("reason_code") or "v19_bucket_a_invalid"))

    claim_policy_active = bool(
        baseline_health_policy_id
        in {
            BASELINE_HEALTH_POLICY_ID_CLAIM,
            BASELINE_HEALTH_POLICY_ID_CLAIM_512_DX0P1_STEPS2000,
            BASELINE_HEALTH_POLICY_ID_V19_CLAIM,
        }
    )
    claim_eligible = bool(claim_policy_active and bool(v19_bucket_valve.get("claim_eligible", True)))
    return {
        "status": "pass" if not failures else "fail",
        "baseline_row_id": baseline_stage_row["row_id"],
        "baseline_health_policy_id": baseline_health_policy_id,
        "claim_policy_active": claim_policy_active,
        "claim_eligible": claim_eligible,
        "validity_level": str(v19_bucket_valve.get("validity_level") or "valid"),
        "validity_reason_code": str(v19_bucket_valve.get("reason_code") or "pass"),
        "fallback_triggered": bool(v19_bucket_valve.get("fallback_triggered", False)),
        "v19_bucket_valve": v19_bucket_valve,
        "checks": checks,
        "failed_metrics": failures,
    }


def _ranking_sort_key(item: dict[str, Any]) -> tuple[Any, ...]:
    vector = item["ranking_vector"]
    slope_key = _to_float_or_default(vector.get("slope_tail_div_over_J"), 0.0)
    readback_guard_fail = 0 if bool(vector.get("readback_guard_pass")) else 1
    operator_shift_flag = 1 if bool(vector.get("operator_shift_flag")) else 0
    t_cross = vector.get("t_cross_p2r")
    t_cross_key = T_CROSS_NULL_SENTINEL if t_cross is None else float(t_cross)
    return (-t_cross_key, slope_key, readback_guard_fail, operator_shift_flag, str(item["row_id"]))


def _ranking_sort_key_for_policy(
    item: dict[str, Any], *, sort_key_policy_id: str
) -> tuple[Any, ...]:
    vector = item["ranking_vector"]
    slope_key = _to_float_or_default(vector.get("slope_tail_div_over_J"), 0.0)
    readback_guard_fail = 0 if bool(vector.get("readback_guard_pass")) else 1
    operator_shift_flag = 1 if bool(vector.get("operator_shift_flag")) else 0
    row_id = str(item["row_id"])
    if sort_key_policy_id == SORT_KEY_POLICY_ID:
        t_cross = vector.get("t_cross_p2r")
        t_cross_key = T_CROSS_NULL_SENTINEL if t_cross is None else float(t_cross)
        return (-t_cross_key, slope_key, readback_guard_fail, operator_shift_flag, row_id)
    if sort_key_policy_id == SORT_KEY_POLICY_ID_NO_TCROSS:
        return (slope_key, readback_guard_fail, operator_shift_flag, row_id)
    raise CampaignError(
        "failed_promotion_proof_inconsistent",
        f"Unsupported sort_key_policy_id={sort_key_policy_id!r}",
    )


def _sort_key_fields_for_policy(sort_key_policy_id: str) -> list[str]:
    if sort_key_policy_id == SORT_KEY_POLICY_ID:
        return SORT_KEY_FIELDS
    if sort_key_policy_id == SORT_KEY_POLICY_ID_NO_TCROSS:
        return SORT_KEY_FIELDS_NO_TCROSS
    raise CampaignError(
        "failed_promotion_proof_inconsistent",
        f"Unsupported sort_key_policy_id={sort_key_policy_id!r}",
    )


def _assert_stage_row_artifacts_complete(*, stage_id: str, stage_rows: list[dict[str, Any]]) -> None:
    missing: list[str] = []
    for row in stage_rows:
        row_id = str(row.get("row_id"))
        for key in (
            "row_spec_lock_path",
            "row_result_path",
            "replay_row_cmd_path",
            "replay_row_sh_path",
        ):
            value = row.get(key)
            if not isinstance(value, str) or not value:
                missing.append(f"{stage_id}:{row_id}:{key}=missing_path")
                continue
            if not Path(value).exists():
                missing.append(f"{stage_id}:{row_id}:{key}=not_found:{value}")
    if missing:
        raise CampaignError(
            "failed_missing_replay_artifacts",
            "Missing replay artifacts: " + "; ".join(missing),
        )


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
    normalized = _normalize_payload_for_report_compare(payload)
    return sha256_json(normalized)


def _normalized_row_result_hash(payload: dict[str, Any]) -> str:
    normalized = _normalize_payload_for_report_compare(payload)
    if isinstance(normalized, dict):
        runtime_provenance = normalized.get("runtime_provenance")
        if isinstance(runtime_provenance, dict):
            env_overrides = runtime_provenance.get("env_overrides")
            if isinstance(env_overrides, dict):
                for key in list(env_overrides.keys()):
                    key_str = str(key)
                    if key_str.endswith("_PATH") or key_str.endswith("_DIR") or key_str.endswith("_BASE_DIR"):
                        env_overrides.pop(key, None)
        normalized["row_result_hash_policy_id"] = ROW_RESULT_HASH_POLICY_ID
    return sha256_json(normalized)


def _row_result_hash_record_from_path(
    *,
    path: Path,
    failure_code: str,
    label: str,
) -> dict[str, str]:
    payload = _load_required_json(path, failure_code, label)
    normalized_hash = _normalized_row_result_hash(payload)
    raw_hash = _file_sha256(path)
    return {
        "row_result_hash": normalized_hash,
        "row_result_hash_normalized": normalized_hash,
        "row_result_hash_raw": raw_hash,
        "row_result_hash_policy_id": ROW_RESULT_HASH_POLICY_ID,
    }


def _path_to_relpath_str(path: str | Path, *, root: Path) -> str:
    p = Path(path).resolve()
    root_resolved = root.resolve()
    try:
        return str(p.relative_to(root_resolved))
    except ValueError:
        return str(p)


def _bundle_hashes_view(value: Any) -> dict[str, str]:
    if not isinstance(value, dict):
        value = {}
    return {
        "policy_bundle": str(value.get("policy_bundle") or ""),
        "threshold_bundle": str(value.get("threshold_bundle") or ""),
    }


def _assert_cross_artifact_consistency(
    *,
    artifacts: dict[str, dict[str, Any]],
    manifest_hash: str,
    envelope_hash: str,
    analysis_bundle_lineage_id: str,
    expected_bundle_hashes: dict[str, str],
    expected_row_plan_hash: str,
    expected_promotion_report_hash: str,
    failure_code: str,
) -> dict[str, Any]:
    campaign_digest = artifacts.get("campaign_digest")
    if not isinstance(campaign_digest, dict):
        raise CampaignError(
            failure_code,
            "Consistency validation requires campaign_digest artifact payload",
        )
    expected_campaign_id = str(campaign_digest.get("campaign_id") or "")
    expected_fields = {
        "campaign_id": expected_campaign_id,
        "manifest_hash": manifest_hash,
        "envelope_hash": envelope_hash,
        "analysis_bundle_lineage_id": analysis_bundle_lineage_id,
        "row_plan_hash": expected_row_plan_hash,
        "promotion_report_hash": expected_promotion_report_hash,
    }
    digest_bundle_hashes = _bundle_hashes_view(campaign_digest.get("bundle_hashes"))
    if digest_bundle_hashes != expected_bundle_hashes:
        raise CampaignError(
            failure_code,
            (
                "campaign_digest bundle_hashes mismatch vs expected lock bundle hashes: "
                f"digest={digest_bundle_hashes} expected={expected_bundle_hashes}"
            ),
        )
    for field, expected_value in expected_fields.items():
        digest_value = str(campaign_digest.get(field) or "")
        if digest_value != expected_value:
            raise CampaignError(
                failure_code,
                (
                    f"campaign_digest {field} mismatch: "
                    f"expected={expected_value} observed={digest_value}"
                ),
            )

    checked_artifacts: dict[str, dict[str, Any]] = {}
    for artifact_name, payload in artifacts.items():
        if not isinstance(payload, dict):
            raise CampaignError(
                failure_code,
                f"{artifact_name} payload must be an object",
            )
        for field, expected_value in expected_fields.items():
            observed = str(payload.get(field) or "")
            if observed != expected_value:
                raise CampaignError(
                    failure_code,
                    (
                        f"{artifact_name} {field} mismatch: "
                        f"expected={expected_value} observed={observed}"
                    ),
                )
        observed_bundle_hashes = _bundle_hashes_view(payload.get("bundle_hashes"))
        if observed_bundle_hashes != expected_bundle_hashes:
            raise CampaignError(
                failure_code,
                (
                    f"{artifact_name} bundle_hashes mismatch: "
                    f"expected={expected_bundle_hashes} observed={observed_bundle_hashes}"
                ),
            )
        checked_artifacts[artifact_name] = {
            "campaign_id": str(payload.get("campaign_id") or ""),
            "manifest_hash": str(payload.get("manifest_hash") or ""),
            "envelope_hash": str(payload.get("envelope_hash") or ""),
            "analysis_bundle_lineage_id": str(payload.get("analysis_bundle_lineage_id") or ""),
            "row_plan_hash": str(payload.get("row_plan_hash") or ""),
            "promotion_report_hash": str(payload.get("promotion_report_hash") or ""),
            "bundle_hashes": observed_bundle_hashes,
        }
    return {
        "campaign_id": expected_campaign_id,
        "manifest_hash": manifest_hash,
        "envelope_hash": envelope_hash,
        "analysis_bundle_lineage_id": analysis_bundle_lineage_id,
        "row_plan_hash": expected_row_plan_hash,
        "promotion_report_hash": expected_promotion_report_hash,
        "bundle_hashes": expected_bundle_hashes,
        "checked_artifacts": checked_artifacts,
    }


def _normalise_csv_value(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:.12g}"
    return str(value)


def _analysis_bundle_id_view(payload: Any) -> dict[str, str]:
    if not isinstance(payload, dict):
        payload = {}
    return {
        "window_policy_id": str(payload.get("window_policy_id") or ""),
        "scalar_policy_id": str(payload.get("scalar_policy_id") or ""),
        "slope_method_id": str(payload.get("slope_method_id") or ""),
        "crossover_persistence_id": str(payload.get("crossover_persistence_id") or ""),
    }


def _assert_analysis_bundle_ids_match(
    *,
    observed: Any,
    expected: dict[str, str],
    context: str,
) -> None:
    observed_ids = _analysis_bundle_id_view(observed)
    if observed_ids != expected:
        raise CampaignError(
            "failed_policy_id_mismatch",
            (
                f"{context}: analysis_bundle mismatch "
                f"expected={expected} observed={observed_ids}"
            ),
        )


def _resolve_manifest_by_schema_id(*, schema_id: str, search_roots: list[Path]) -> tuple[Path, dict[str, Any]]:
    if not schema_id:
        raise CampaignError(
            "failed_analysis_bundle_resolution",
            "Empty schema_id for manifest resolution",
        )

    seen: set[Path] = set()
    unique_roots: list[Path] = []
    for root in search_roots:
        resolved = root.resolve()
        if resolved in seen or not resolved.exists() or not resolved.is_dir():
            continue
        seen.add(resolved)
        unique_roots.append(resolved)

    for root in unique_roots:
        direct = root / f"{schema_id}.json"
        if direct.exists():
            payload = _load_required_json(
                direct,
                "failed_analysis_bundle_resolution",
                f"manifest {schema_id}",
            )
            if str(payload.get("schema_id") or "") == schema_id:
                return direct, payload

    for root in unique_roots:
        for candidate in sorted(root.glob("*.json")):
            payload = _load_required_json(
                candidate,
                "failed_analysis_bundle_resolution",
                f"manifest candidate {candidate.name}",
            )
            if str(payload.get("schema_id") or "") == schema_id:
                return candidate, payload

    raise CampaignError(
        "failed_analysis_bundle_resolution",
        (
            f"Unable to resolve manifest for schema_id={schema_id} "
            f"under roots: {', '.join(str(item) for item in unique_roots)}"
        ),
    )


def _taxonomy_rule_matches(*, rule: dict[str, Any], signals: dict[str, bool]) -> bool:
    all_of = rule.get("all_of")
    if isinstance(all_of, list):
        for signal_name in all_of:
            if not signals.get(str(signal_name), False):
                return False
    any_of = rule.get("any_of")
    if isinstance(any_of, list) and any_of:
        if not any(signals.get(str(signal_name), False) for signal_name in any_of):
            return False
    none_of = rule.get("none_of")
    if isinstance(none_of, list):
        if any(signals.get(str(signal_name), False) for signal_name in none_of):
            return False
    return True


def _resolve_json_pointer(payload: Any, pointer: str) -> tuple[bool, Any]:
    if pointer == "":
        return True, payload
    if not pointer.startswith("/"):
        return False, None
    cur = payload
    parts = pointer.split("/")[1:]
    for raw in parts:
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(cur, dict):
            if token not in cur:
                return False, None
            cur = cur[token]
            continue
        if isinstance(cur, list):
            try:
                idx = int(token)
            except ValueError:
                return False, None
            if idx < 0 or idx >= len(cur):
                return False, None
            cur = cur[idx]
            continue
        return False, None
    return True, cur


def _window_start_steps_equal10(horizon_steps: int) -> list[int]:
    if horizon_steps < 1:
        raise CampaignError(
            "failed_dependency_validation",
            f"Invalid horizon for equal10 windowing: {horizon_steps}",
        )
    window_len = horizon_steps / float(EQUAL10_WINDOW_COUNT)
    starts: list[int] = []
    for idx in range(EQUAL10_WINDOW_COUNT):
        start = int(round(idx * window_len))
        if starts and start <= starts[-1]:
            start = starts[-1] + 1
        starts.append(start)
    return starts


def _compute_ols_slope(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    xs = [float(idx) for idx in range(n)]
    mean_x = sum(xs) / float(n)
    mean_y = sum(values) / float(n)
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, values, strict=True))
    den = sum((x - mean_x) ** 2 for x in xs)
    if den <= 0.0:
        return 0.0
    return num / den


def _build_delta_p2r_window_means(
    *,
    delta_tail: float,
    window_count: int,
    persistent_windows: int,
    t_cross_reported: Any,
    window_start_steps: list[int],
) -> list[float]:
    if window_count < 1:
        return []
    if t_cross_reported is None or delta_tail <= 0.0:
        fill = min(delta_tail, 0.0)
        return [fill for _ in range(window_count)]

    cross_step = _to_float_or_default(t_cross_reported, float("nan"))
    if not math.isfinite(cross_step):
        return [delta_tail for _ in range(window_count)]
    if window_count == 1:
        return [delta_tail]

    cross_idx = 0
    for idx, start in enumerate(window_start_steps):
        if cross_step >= float(start):
            cross_idx = idx
        else:
            break
    max_first_positive = max(0, window_count - max(1, persistent_windows))
    cross_idx = max(0, min(cross_idx, max_first_positive))

    out: list[float] = []
    for idx in range(window_count):
        if idx < cross_idx:
            out.append(-0.1 * abs(delta_tail))
            continue
        remaining = max(1, window_count - cross_idx)
        frac = float(idx - cross_idx + 1) / float(remaining)
        out.append(max(0.0, delta_tail * frac))
    return out


def _build_delta_div_over_j_window_means(*, slope: float, window_count: int) -> list[float]:
    if window_count < 1:
        return []
    return [slope * float(idx) for idx in range(window_count)]


def _first_persistent_positive_window_start(
    *,
    values: list[float],
    window_start_steps: list[int],
    persistent_windows: int,
) -> int | None:
    if persistent_windows < 1:
        persistent_windows = 1
    max_start = len(values) - persistent_windows
    if max_start < 0:
        return None
    for idx in range(max_start + 1):
        if all(values[idx + off] > 0.0 for off in range(persistent_windows)):
            return int(window_start_steps[idx])
    return None


def _build_constant_window_series(*, value: float, window_count: int) -> list[float]:
    if window_count < 1:
        return []
    return [float(value) for _ in range(window_count)]


def _operator_baseline_key_from_seed_row(
    *,
    row: dict[str, Any],
    envelope_hash: str,
    analysis_bundle_lineage_id: str,
    pack_id_default: str,
) -> tuple[str, int, str, str]:
    return (
        str(row.get("pack_id") or pack_id_default),
        int(row.get("seed") or 0),
        str(row.get("envelope_hash") or envelope_hash),
        str(row.get("analysis_bundle_lineage_id") or analysis_bundle_lineage_id),
    )


def _refresh_stage1_hash_bindings(
    *,
    promotion_report_payload: dict[str, Any],
    campaign_verdict_payload: dict[str, Any],
    campaign_digest_payload: dict[str, Any],
    scalar_series_payload: dict[str, Any],
    row_result_hash_records_by_row_id: dict[str, dict[str, str]],
) -> dict[str, str]:
    inputs_used = promotion_report_payload.get("inputs_used")
    if not isinstance(inputs_used, list):
        inputs_used = []
        promotion_report_payload["inputs_used"] = inputs_used
    for item in inputs_used:
        if not isinstance(item, dict):
            continue
        row_id = str(item.get("row_id") or "")
        hash_record = row_result_hash_records_by_row_id.get(row_id)
        if hash_record is not None:
            item["row_result_hash"] = str(hash_record.get("row_result_hash") or "")
            item["row_result_hash_normalized"] = str(hash_record.get("row_result_hash_normalized") or "")
            item["row_result_hash_raw"] = str(hash_record.get("row_result_hash_raw") or "")
            item["row_result_hash_policy_id"] = str(
                hash_record.get("row_result_hash_policy_id") or ROW_RESULT_HASH_POLICY_ID
            )

    promotion_report_hash = _normalized_json_hash(promotion_report_payload)
    promotion_report_payload["promotion_report_hash"] = promotion_report_hash
    promotion_report_payload["row_result_hash_policy_id"] = ROW_RESULT_HASH_POLICY_ID

    campaign_verdict_payload["promotion_report_hash"] = promotion_report_hash
    campaign_verdict_hash = _normalized_json_hash(campaign_verdict_payload)

    campaign_digest_payload["promotion_report_hash"] = promotion_report_hash
    campaign_digest_payload["campaign_verdict_hash"] = campaign_verdict_hash
    top_rows = campaign_digest_payload.get("top_rows")
    if isinstance(top_rows, list):
        for row in top_rows:
            if not isinstance(row, dict):
                continue
            row_id = str(row.get("row_id") or "")
            hash_record = row_result_hash_records_by_row_id.get(row_id)
            if hash_record is not None:
                row["row_result_hash"] = str(hash_record.get("row_result_hash") or "")
                row["row_result_hash_raw"] = str(hash_record.get("row_result_hash_raw") or "")
                row["row_result_hash_policy_id"] = str(
                    hash_record.get("row_result_hash_policy_id") or ROW_RESULT_HASH_POLICY_ID
                )

    scalar_rows = scalar_series_payload.get("rows")
    if isinstance(scalar_rows, list):
        for row in scalar_rows:
            if not isinstance(row, dict):
                continue
            row_id = str(row.get("row_id") or "")
            hash_record = row_result_hash_records_by_row_id.get(row_id)
            if hash_record is not None:
                row["row_result_hash"] = str(hash_record.get("row_result_hash") or "")
                row["row_result_hash_raw"] = str(hash_record.get("row_result_hash_raw") or "")
                row["row_result_hash_policy_id"] = str(
                    hash_record.get("row_result_hash_policy_id") or ROW_RESULT_HASH_POLICY_ID
                )
    scalar_series_payload["scalar_series_hash"] = sha256_json(
        {
            "analysis_bundle_lineage_id": scalar_series_payload.get("analysis_bundle_lineage_id"),
            "rows": scalar_series_payload.get("rows") or [],
        }
    )
    return {
        "promotion_report_hash": promotion_report_hash,
        "campaign_verdict_hash": campaign_verdict_hash,
        "scalar_series_hash": str(scalar_series_payload.get("scalar_series_hash") or ""),
    }


def _value_matches(actual: Any, allowed_values: list[Any]) -> bool:
    actual_norm = _normalise_csv_value(actual)
    for item in allowed_values:
        if actual == item:
            return True
        if actual_norm == _normalise_csv_value(item):
            return True
    return False


def _resolve_family(*, knob: str, families_payload: dict[str, Any]) -> str | None:
    known_knobs = families_payload.get("known_knobs")
    if not isinstance(known_knobs, dict):
        return None
    family = known_knobs.get(knob)
    if isinstance(family, str) and family:
        return family
    return None


def _row_identity_payload(
    *,
    lock_payload: dict[str, Any],
    row_kind: str,
    row_spec: dict[str, Any],
    seed: int,
) -> dict[str, Any]:
    analysis_bundle = lock_payload.get("analysis_bundle") or {}
    return {
        "row_kind": row_kind,
        "row_spec_canonical": row_spec,
        "envelope_hash": (lock_payload.get("envelope") or {}).get("envelope_hash"),
        "seed": int(seed),
        "campaign_kind": lock_payload.get("campaign_kind"),
        "analysis_bundle": {
            "window_policy_id": analysis_bundle.get("window_policy_id"),
            "scalar_policy_id": analysis_bundle.get("scalar_policy_id"),
        },
    }


def _make_row_id(identity_payload: dict[str, Any]) -> str:
    return sha256_json(identity_payload)


def _expand_rows(lock_payload: dict[str, Any]) -> list[dict[str, Any]]:
    fixed_knobs = lock_payload.get("fixed_knobs") or {}
    baseline = lock_payload.get("baseline") or {}
    sweep = lock_payload.get("sweep") or {}

    rows: list[dict[str, Any]] = []

    baseline_row_spec = baseline.get("row_spec") or {}
    for seed in baseline.get("seeds") or []:
        row_spec = dict(baseline_row_spec)
        identity_payload = _row_identity_payload(
            lock_payload=lock_payload,
            row_kind="baseline",
            row_spec=row_spec,
            seed=int(seed),
        )
        rows.append(
            {
                "row_kind": "baseline",
                "seed": int(seed),
                "row_spec": row_spec,
                "effective_knobs": {**fixed_knobs, **row_spec},
                "row_id": _make_row_id(identity_payload),
                "identity_payload": identity_payload,
            }
        )

    knob_specs = sweep.get("knob_specs") or []
    knob_names = [spec["knob"] for spec in knob_specs]
    knob_value_lists = [spec["values"] for spec in knob_specs]

    for values in itertools.product(*knob_value_lists):
        row_spec = {knob_names[idx]: values[idx] for idx in range(len(knob_names))}
        for seed in sweep.get("seeds") or []:
            identity_payload = _row_identity_payload(
                lock_payload=lock_payload,
                row_kind="sweep",
                row_spec=row_spec,
                seed=int(seed),
            )
            rows.append(
                {
                    "row_kind": "sweep",
                    "seed": int(seed),
                    "row_spec": row_spec,
                    "effective_knobs": {**fixed_knobs, **row_spec},
                    "row_id": _make_row_id(identity_payload),
                    "identity_payload": identity_payload,
                }
            )

    return rows


def _apply_guardrails(
    *,
    rows: list[dict[str, Any]],
    lock_payload: dict[str, Any],
    dependencies_payload: dict[str, Any],
    families_payload: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, int], list[dict[str, str]]]:
    campaign_kind = str(lock_payload.get("campaign_kind"))
    whitelist_map = families_payload.get("campaign_kind_whitelists") or {}
    allowed_families = set(whitelist_map.get(campaign_kind) or [])

    enforcement_mode = str(
        ((families_payload.get("campaign_kind_enforcement") or {}).get("mode") or "skip")
    )
    unknown_parameter_mode = str(
        ((families_payload.get("unknown_parameter_policy") or {}).get("mode") or "fail_manifest_validation")
    )
    blocked_core_policy = families_payload.get("blocked_core_only_policy") or {}
    blocked_core_mode = str(blocked_core_policy.get("mode") or "skip")
    blocked_core_code = str(
        blocked_core_policy.get("skip_reason_code") or "blocked_core_only_readback_lever"
    )
    blocked_core_knobs = set(families_payload.get("blocked_in_core_only") or [])

    dependency_rules = dependencies_payload.get("dependency_rules") or []

    processed: list[dict[str, Any]] = []
    skip_rows: list[dict[str, str]] = []
    skip_counter: Counter[str] = Counter()

    for row in rows:
        row_out = {
            "row_id": row["row_id"],
            "row_kind": row["row_kind"],
            "seed": row["seed"],
            "row_spec": row["row_spec"],
            "effective_knobs": row["effective_knobs"],
            "row_status": "runnable",
            "skip_reason_code": None,
            "skip_reason_detail": None,
            "blocking_constraints": [],
            "family_breakdown": {
                "fixed_knobs": {},
                "row_spec": {},
                "all_families": [],
            },
            "dependency_breakdown": [],
        }

        family_map_fixed: dict[str, str] = {}
        family_map_row: dict[str, str] = {}
        all_families: list[str] = []
        unknown_knobs: list[str] = []

        for knob in row_out["effective_knobs"]:
            family = _resolve_family(knob=knob, families_payload=families_payload)
            if family is None:
                unknown_knobs.append(knob)
                continue
            all_families.append(family)
            if knob in row_out["row_spec"]:
                family_map_row[knob] = family
            else:
                family_map_fixed[knob] = family

        row_out["family_breakdown"] = {
            "fixed_knobs": dict(sorted(family_map_fixed.items())),
            "row_spec": dict(sorted(family_map_row.items())),
            "all_families": sorted(set(all_families)),
        }

        if unknown_knobs:
            unknown_knobs_sorted = sorted(set(unknown_knobs))
            if unknown_parameter_mode == "fail_manifest_validation":
                raise CampaignError(
                    "failed_manifest_validation",
                    (
                        f"Unknown parameter(s) in row {row_out['row_id']}: "
                        + ", ".join(unknown_knobs_sorted)
                    ),
                )
            row_out["row_status"] = "skipped"
            row_out["skip_reason_code"] = "unknown_parameter"
            row_out["skip_reason_detail"] = ", ".join(unknown_knobs_sorted)
            row_out["blocking_constraints"] = [
                {
                    "rule_id": "unknown_parameter_registry_v1",
                    "expected": "knob must exist in known_knobs registry",
                    "observed": unknown_knobs_sorted,
                }
            ]

        if row_out["row_status"] == "runnable" and campaign_kind == "core_only":
            blocked_present = sorted(
                [knob for knob in row_out["effective_knobs"] if knob in blocked_core_knobs]
            )
            if blocked_present:
                if blocked_core_mode == "fail":
                    raise CampaignError(
                        "failed_campaign_kind_enforcement",
                        f"Blocked core-only lever present: {', '.join(blocked_present)}",
                    )
                row_out["row_status"] = "skipped"
                row_out["skip_reason_code"] = blocked_core_code
                row_out["skip_reason_detail"] = ", ".join(blocked_present)
                row_out["blocking_constraints"] = [
                    {
                        "rule_id": "blocked_core_only_policy_v1",
                        "expected": "blocked_in_core_only knobs must be absent",
                        "observed": blocked_present,
                    }
                ]

        if row_out["row_status"] == "runnable":
            disallowed = sorted(
                f for f in row_out["family_breakdown"]["all_families"] if f not in allowed_families
            )
            if disallowed:
                if enforcement_mode == "fail":
                    raise CampaignError(
                        "failed_campaign_kind_enforcement",
                        (
                            f"Row {row_out['row_id']} has disallowed families for "
                            f"{campaign_kind}: {', '.join(disallowed)}"
                        ),
                    )
                row_out["row_status"] = "skipped"
                row_out["skip_reason_code"] = "invalid_campaign_kind"
                row_out["skip_reason_detail"] = ", ".join(disallowed)
                row_out["blocking_constraints"] = [
                    {
                        "rule_id": "campaign_kind_whitelist_v1",
                        "expected": sorted(allowed_families),
                        "observed": disallowed,
                    }
                ]

        for rule in dependency_rules:
            knob = rule.get("knob")
            if not isinstance(knob, str) or knob not in row_out["effective_knobs"]:
                continue
            rule_id = str(rule.get("rule_id") or f"dep:{knob}")
            requires = rule.get("requires")
            if not isinstance(requires, dict):
                raise CampaignError(
                    "failed_dependency_validation",
                    f"Invalid dependency rule for knob={knob}: missing requires object",
                )
            rule_ok = True
            failed_items: list[str] = []
            failed_constraints: list[dict[str, Any]] = []
            for req_knob, allowed_values in requires.items():
                if not isinstance(allowed_values, list) or not allowed_values:
                    raise CampaignError(
                        "failed_dependency_validation",
                        (
                            f"Invalid dependency rule for knob={knob}: "
                            f"requires.{req_knob} must be non-empty list"
                        ),
                    )
                actual = row_out["effective_knobs"].get(req_knob)
                satisfied = _value_matches(actual, allowed_values)
                row_out["dependency_breakdown"].append(
                    {
                        "rule_id": rule_id,
                        "knob": knob,
                        "requires_knob": req_knob,
                        "required_values": allowed_values,
                        "actual_value": actual,
                        "satisfied": bool(satisfied),
                    }
                )
                if not satisfied:
                    rule_ok = False
                    failed_items.append(
                        f"{req_knob}={_normalise_csv_value(actual)} not in {allowed_values}"
                    )
                    failed_constraints.append(
                        {
                            "rule_id": rule_id,
                            "expected": {req_knob: allowed_values},
                            "observed": {req_knob: actual},
                        }
                    )
            if row_out["row_status"] == "runnable" and not rule_ok:
                row_out["row_status"] = "skipped"
                row_out["skip_reason_code"] = str(
                    rule.get("skip_reason_code") or "unknown_dependency_rule"
                )
                row_out["skip_reason_detail"] = "; ".join(failed_items)
                row_out["blocking_constraints"] = failed_constraints

        if row_out["row_status"] == "skipped":
            code = str(row_out["skip_reason_code"])
            skip_counter[code] += 1
            skip_rows.append(
                {
                    "row_id": row_out["row_id"],
                    "row_kind": row_out["row_kind"],
                    "seed": str(row_out["seed"]),
                    "skip_reason_code": code,
                    "skip_reason_detail": str(row_out["skip_reason_detail"] or ""),
                }
            )

        processed.append(row_out)

    baseline_skipped = [
        row for row in processed if row["row_kind"] == "baseline" and row["row_status"] != "runnable"
    ]
    if baseline_skipped:
        summary = ", ".join(
            f"{row['row_id']}:{row['skip_reason_code']}" for row in baseline_skipped
        )
        raise CampaignError(
            "failed_baseline_row_skipped",
            (
                "Baseline rows must remain runnable under guardrails; "
                f"violations: {summary}"
            ),
        )

    return processed, dict(sorted(skip_counter.items())), skip_rows


def _write_skip_reasons_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["row_id", "row_kind", "seed", "skip_reason_code", "skip_reason_detail"],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _phase_dependency_check(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_dir = out_dir / "manifest"
    reports_dir = out_dir / "reports"

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )

    prereq = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    bundle_hashes = _assert_lock_bundle_integrity(lock_payload)

    dependencies_payload = _load_required_json(
        args.dependencies_manifest.resolve(),
        "failed_dependency_validation",
        "dependency manifest",
    )
    families_payload = _load_required_json(
        args.families_manifest.resolve(),
        "failed_dependency_validation",
        "knob-family manifest",
    )

    rows = _expand_rows(lock_payload)
    expanded_rows_payload = {
        "schema_id": "p18_expanded_rows_raw_v1",
        "generated_at": _utc_now_iso(),
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq["manifest_hash"],
        "note": "debug_only_raw_expansion_pre_guardrails_do_not_use_for_execution",
        "rows": [
            {
                "row_id": row["row_id"],
                "row_kind": row["row_kind"],
                "seed": row["seed"],
                "row_spec": row["row_spec"],
                "effective_knobs": row["effective_knobs"],
            }
            for row in rows
        ],
    }
    row_plan_rows, skip_histogram, skip_rows = _apply_guardrails(
        rows=rows,
        lock_payload=lock_payload,
        dependencies_payload=dependencies_payload,
        families_payload=families_payload,
    )

    row_plan_payload = {
        "schema_id": "p18_row_plan_v1",
        "generated_at": _utc_now_iso(),
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq["manifest_hash"],
        "envelope_hash": prereq["envelope_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "phase": "dependency-check",
        "bundle_hashes": bundle_hashes,
        "authoritative_execution_source": "reports/1B.row_plan.json",
        "rows": row_plan_rows,
    }
    row_plan_hash_payload = copy.deepcopy(row_plan_payload)
    row_plan_hash_payload.pop("generated_at", None)
    row_plan_hash = sha256_json(row_plan_hash_payload)

    guardrails_payload = {
        "schema_id": "p18_guardrails_report_v1",
        "generated_at": _utc_now_iso(),
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq["manifest_hash"],
        "envelope_hash": prereq["envelope_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "bundle_hashes": bundle_hashes,
        "dependency_manifest": {
            "path": str(args.dependencies_manifest.resolve()),
            "hash": sha256_json(dependencies_payload),
        },
        "families_manifest": {
            "path": str(args.families_manifest.resolve()),
            "hash": sha256_json(families_payload),
        },
        "counts": {
            "rows_total": len(row_plan_rows),
            "rows_runnable": sum(1 for r in row_plan_rows if r["row_status"] == "runnable"),
            "rows_skipped": sum(1 for r in row_plan_rows if r["row_status"] == "skipped"),
        },
        "skip_reason_histogram": skip_histogram,
        "expanded_rows_debug_path": "manifest/expanded_rows.json",
        "authoritative_row_plan_path": "reports/1B.row_plan.json",
    }

    plan_digest_payload = {
        "schema_id": "p18_row_plan_digest_v1",
        "generated_at": _utc_now_iso(),
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq["manifest_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "row_plan_hash": row_plan_hash,
        "hash_inputs_coverage": {
            "includes": [
                "rows[].effective_knobs",
                "rows[].seed",
                "envelope_hash",
                "analysis_bundle_lineage_id",
                "bundle_hashes",
            ],
            "excludes": [
                "generated_at",
            ],
        },
        "counts_by_status": {
            "runnable": sum(1 for r in row_plan_rows if r["row_status"] == "runnable"),
            "skipped": sum(1 for r in row_plan_rows if r["row_status"] == "skipped"),
        },
        "counts_by_skip_reason_code": skip_histogram,
    }

    subiter_id = _subiter_id_for_phase("dependency-check") or "1B"
    done_payload = {
        "subiter_id": subiter_id,
        "manifest_hash": prereq["manifest_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "timestamp": _utc_now_iso(),
        "row_plan_hash": row_plan_hash,
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
    }

    done_path = reports_dir / f"{subiter_id}.done.json"
    write_json(reports_dir / "1B.row_plan.json", row_plan_payload)
    write_json(reports_dir / "1B.guardrails.json", guardrails_payload)
    write_json(reports_dir / "1B.plan_digest.json", plan_digest_payload)
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id=subiter_id)
    _write_skip_reasons_csv(reports_dir / "skip_reasons.csv", skip_rows)

    # Debug-only raw expansion artifact from pre-guardrail state.
    write_json(manifest_dir / "expanded_rows.json", expanded_rows_payload)

    return {
        "command": "run_p18_campaign",
        "phase": "dependency-check",
        "campaign_id": str(lock_payload.get("campaign_id")),
        "rows_total": len(row_plan_rows),
        "rows_runnable": plan_digest_payload["counts_by_status"]["runnable"],
        "rows_skipped": plan_digest_payload["counts_by_status"]["skipped"],
        "row_plan_path": str((reports_dir / "1B.row_plan.json")),
        "done_path": str(done_path),
        "manifest_hash": prereq["manifest_hash"],
    }


def _phase_stage_run_preflight(args: argparse.Namespace, *, lock_payload: dict[str, Any]) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"
    row_plan_path = args.row_plan.resolve() if args.row_plan else (reports_dir / "1B.row_plan.json")

    prereq_1a = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    expected_bundle_hashes = _assert_lock_bundle_integrity(lock_payload)

    one_b_done_path = reports_dir / "1B.done.json"
    if not one_b_done_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1B",
            f"Missing prerequisite artifact: {one_b_done_path}",
        )
    one_b_plan_digest_path = reports_dir / "1B.plan_digest.json"
    if not one_b_plan_digest_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1B",
            f"Missing prerequisite artifact: {one_b_plan_digest_path}",
        )

    if not row_plan_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1B",
            f"Missing row plan artifact: {row_plan_path}",
        )

    row_plan_payload = _load_required_json(
        row_plan_path,
        "failed_prerequisite_mismatch_1B",
        "1B row plan payload",
    )
    one_b_done = _load_required_json(
        one_b_done_path,
        "failed_prerequisite_mismatch_1B",
        "1B done payload",
    )
    one_b_plan_digest = _load_required_json(
        one_b_plan_digest_path,
        "failed_prerequisite_mismatch_1B",
        "1B plan digest payload",
    )
    _assert_authoritative_execution_source(
        out_dir=out_dir,
        row_plan_path=row_plan_path,
        row_plan_payload=row_plan_payload,
    )
    row_plan_hash = _hash_row_plan_payload(row_plan_payload)
    row_plan_hash_checks = [
        ("reports/1B.done.json", str(one_b_done.get("row_plan_hash"))),
        ("reports/1B.plan_digest.json", str(one_b_plan_digest.get("row_plan_hash"))),
    ]
    for source, expected_hash in row_plan_hash_checks:
        if expected_hash != row_plan_hash:
            raise CampaignError(
                "failed_row_plan_hash_mismatch",
                (
                    f"{source} row_plan_hash mismatch: expected={expected_hash} "
                    f"recomputed={row_plan_hash}"
                ),
            )

    checks = [
        (
            str(one_b_done.get("subiter_id")),
            "1B",
            "reports/1B.done.json subiter_id must be '1B'",
        ),
        (
            str(one_b_done.get("manifest_hash")),
            prereq_1a["manifest_hash"],
            "reports/1B.done.json manifest_hash must match 1A prereq manifest hash",
        ),
        (
            str(one_b_done.get("analysis_bundle_lineage_id")),
            prereq_1a["analysis_bundle_lineage_id"],
            "reports/1B.done.json analysis_bundle_lineage_id must match 1A prereq lineage",
        ),
        (
            str(row_plan_payload.get("manifest_hash")),
            prereq_1a["manifest_hash"],
            "reports/1B.row_plan.json manifest_hash must match 1A prereq manifest hash",
        ),
        (
            str(row_plan_payload.get("analysis_bundle_lineage_id")),
            prereq_1a["analysis_bundle_lineage_id"],
            "reports/1B.row_plan.json analysis_bundle_lineage_id must match 1A prereq lineage",
        ),
        (
            str(row_plan_payload.get("envelope_hash")),
            prereq_1a["envelope_hash"],
            "reports/1B.row_plan.json envelope_hash must match 1A prereq envelope hash",
        ),
        (
            str(row_plan_payload.get("phase")),
            "dependency-check",
            "reports/1B.row_plan.json phase must be 'dependency-check'",
        ),
    ]
    for actual, expected, msg in checks:
        if actual != expected:
            raise CampaignError("failed_prerequisite_mismatch_1B", msg)

    return {
        "manifest_hash": prereq_1a["manifest_hash"],
        "envelope_hash": prereq_1a["envelope_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "row_plan_path": str(row_plan_path.resolve()),
        "row_plan_payload": row_plan_payload,
        "row_plan_hash": row_plan_hash,
        "authoritative_execution_source": str(row_plan_payload.get("authoritative_execution_source")),
    }


def _materialize_1a_prereq_from_lock(*, lock_payload: dict[str, Any], out_dir: Path) -> dict[str, str]:
    manifest_dir = out_dir / "manifest"
    reports_dir = out_dir / "reports"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    manifest_hash = _hash_lock_payload(lock_payload)
    envelope_hash = str((lock_payload.get("envelope") or {}).get("envelope_hash") or "")
    lineage = str(lock_payload.get("analysis_bundle_lineage_id") or "")
    if not envelope_hash or not lineage:
        raise CampaignError(
            "failed_determinism_audit_setup",
            "Lock manifest missing required envelope_hash or analysis_bundle_lineage_id",
        )

    write_json(manifest_dir / "campaign_manifest.lock.json", lock_payload)
    (manifest_dir / "campaign_manifest_hash.txt").write_text(manifest_hash + "\n", encoding="utf-8")
    (manifest_dir / "envelope_hash.txt").write_text(envelope_hash + "\n", encoding="utf-8")
    write_json(
        reports_dir / "1A.done.json",
        {
            "subiter_id": "1A",
            "manifest_hash": manifest_hash,
            "analysis_bundle_lineage_id": lineage,
            "timestamp": _utc_now_iso(),
            "envelope_hash": envelope_hash,
            "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
        },
    )
    return {
        "manifest_hash": manifest_hash,
        "envelope_hash": envelope_hash,
        "analysis_bundle_lineage_id": lineage,
    }


def _assert_promotion_report_inputs_hashes(
    promotion_report_payload: dict[str, Any], *, context: str
) -> None:
    mismatches: list[str] = []
    default_policy_id = str(
        promotion_report_payload.get("row_result_hash_policy_id")
        or ROW_RESULT_HASH_POLICY_ID
    )
    for item in promotion_report_payload.get("inputs_used") or []:
        row_id = str(item.get("row_id"))
        path_raw = item.get("row_result_path")
        expected_hash = str(item.get("row_result_hash") or "")
        expected_hash_normalized = str(item.get("row_result_hash_normalized") or expected_hash)
        expected_hash_raw = str(item.get("row_result_hash_raw") or "")
        expected_policy_id = str(item.get("row_result_hash_policy_id") or default_policy_id)
        if not isinstance(path_raw, str) or not path_raw:
            mismatches.append(f"{row_id}:missing_row_result_path")
            continue
        path = Path(path_raw)
        if not path.exists():
            mismatches.append(f"{row_id}:missing_row_result:{path}")
            continue
        try:
            row_result_payload = load_json(path)
        except P18Error as exc:
            mismatches.append(f"{row_id}:invalid_row_result_json:{exc.message}")
            continue
        actual_hash_normalized = _normalized_row_result_hash(row_result_payload)
        actual_hash_raw = _file_sha256(path)
        if expected_policy_id and expected_policy_id != ROW_RESULT_HASH_POLICY_ID:
            mismatches.append(
                f"{row_id}:row_result_hash_policy_id_mismatch:expected={ROW_RESULT_HASH_POLICY_ID}:observed={expected_policy_id}"
            )
        if expected_hash_normalized != actual_hash_normalized:
            mismatches.append(
                f"{row_id}:expected_normalized={expected_hash_normalized}:actual_normalized={actual_hash_normalized}"
            )
        if expected_hash_raw and expected_hash_raw != actual_hash_raw:
            mismatches.append(
                f"{row_id}:expected_raw={expected_hash_raw}:actual_raw={actual_hash_raw}"
            )
    if mismatches:
        raise CampaignError(
            "failed_promotion_inputs_hash_mismatch",
            f"{context}: promotion report input hashes mismatch: " + "; ".join(mismatches),
        )


def _assert_tie_break_trace_consistency(
    promotion_report_payload: dict[str, Any], *, context: str
) -> None:
    sort_key_policy_id = str(promotion_report_payload.get("sort_key_policy_id") or "")
    expected_fields = _sort_key_fields_for_policy(sort_key_policy_id)
    if list(promotion_report_payload.get("sort_key_fields") or []) != expected_fields:
        raise CampaignError(
            "failed_promotion_proof_inconsistent",
            (
                f"{context}: sort_key_fields mismatch: "
                f"expected={expected_fields} observed={promotion_report_payload.get('sort_key_fields')}"
            ),
        )
    t_cross_stage_run_usage = str(promotion_report_payload.get("t_cross_stage_run_usage") or "")
    if sort_key_policy_id == SORT_KEY_POLICY_ID and t_cross_stage_run_usage not in {
        "",
        "used_in_stage_run_sort",
    }:
        raise CampaignError(
            "failed_promotion_proof_inconsistent",
            (
                f"{context}: invalid t_cross_stage_run_usage for {SORT_KEY_POLICY_ID}: "
                f"{t_cross_stage_run_usage}"
            ),
        )
    if sort_key_policy_id == SORT_KEY_POLICY_ID_NO_TCROSS and t_cross_stage_run_usage not in {
        "",
        "deferred_to_2C_not_used_in_stage_run_sort",
    }:
        raise CampaignError(
            "failed_promotion_proof_inconsistent",
            (
                f"{context}: invalid t_cross_stage_run_usage for {SORT_KEY_POLICY_ID_NO_TCROSS}: "
                f"{t_cross_stage_run_usage}"
            ),
        )
    null_means = str(promotion_report_payload.get("t_cross_null_means") or "")
    if null_means != T_CROSS_NULL_MEANS:
        raise CampaignError(
            "failed_promotion_proof_inconsistent",
            (
                f"{context}: t_cross_null_means mismatch: "
                f"expected={T_CROSS_NULL_MEANS} observed={null_means}"
            ),
        )
    sentinel = None
    if sort_key_policy_id == SORT_KEY_POLICY_ID:
        sentinel_raw = promotion_report_payload.get("t_cross_sort_sentinel")
        try:
            sentinel = float(sentinel_raw)
        except (TypeError, ValueError):
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                f"{context}: t_cross_sort_sentinel is not numeric: {sentinel_raw}",
            ) from None
        expected_sentinel = -T_CROSS_NULL_SENTINEL
        if sentinel != expected_sentinel:
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                (
                    f"{context}: t_cross_sort_sentinel mismatch: "
                    f"expected={expected_sentinel} observed={sentinel}"
                ),
            )
    else:
        sentinel_raw = promotion_report_payload.get("t_cross_sort_sentinel")
        if sentinel_raw not in (None, ""):
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                (
                    f"{context}: t_cross_sort_sentinel must be null/empty for "
                    f"{SORT_KEY_POLICY_ID_NO_TCROSS}; observed={sentinel_raw}"
                ),
            )

    ranked_rows = promotion_report_payload.get("ranked_rows") or []
    trace_rows = promotion_report_payload.get("tie_break_trace") or []
    if len(ranked_rows) != len(trace_rows):
        raise CampaignError(
            "failed_promotion_proof_inconsistent",
            f"{context}: promotion_report ranked_rows and tie_break_trace length mismatch",
        )
    for ranked, trace in zip(ranked_rows, trace_rows, strict=True):
        ranked_rank = int(ranked.get("rank") or 0)
        trace_rank = int(trace.get("rank") or 0)
        ranked_row_id = str(ranked.get("row_id") or "")
        trace_row_id = str(trace.get("row_id") or "")
        if ranked_rank != trace_rank or ranked_row_id != trace_row_id:
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                f"{context}: promotion_report tie_break_trace rank/row_id mismatch",
            )
        computed_sort_key = list(
            _ranking_sort_key_for_policy(
                {
                    "row_id": ranked_row_id,
                    "ranking_vector": ranked.get("ranking_vector") or {},
                },
                sort_key_policy_id=sort_key_policy_id,
            )
        )
        ranked_t_cross = (ranked.get("ranking_vector") or {}).get("t_cross_p2r")
        if sort_key_policy_id == SORT_KEY_POLICY_ID and ranked_t_cross is None and computed_sort_key[0] != sentinel:
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                (
                    f"{context}: null t_cross row {ranked_row_id} uses sort sentinel "
                    f"{computed_sort_key[0]} but declared {sentinel}"
                ),
            )
        if sort_key_policy_id == SORT_KEY_POLICY_ID_NO_TCROSS and ranked_t_cross is not None:
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                (
                    f"{context}: {SORT_KEY_POLICY_ID_NO_TCROSS} requires null ranked_rows[].ranking_vector.t_cross_p2r "
                    f"for row={ranked_row_id}; observed={ranked_t_cross}"
                ),
            )
        if list(trace.get("sort_key") or []) != computed_sort_key:
            raise CampaignError(
                "failed_promotion_proof_inconsistent",
                (
                    f"{context}: promotion_report tie_break_trace sort_key mismatch for row {ranked_row_id}: "
                    f"expected={computed_sort_key} observed={trace.get('sort_key')}"
                ),
            )


def _run_row_replay_determinism_audit(
    *,
    replay_root: Path,
    lock_payload: dict[str, Any],
    manifest_hash: str,
    row_plan_hash: str,
    bundle_hashes: dict[str, str],
    row: dict[str, Any],
    horizon_steps: int,
    args: argparse.Namespace,
) -> dict[str, Any]:
    run1_dir = replay_root / "run1"
    run2_dir = replay_root / "run2"
    run1 = _run_stage_rows(
        stage_dir=run1_dir,
        stage_id="determinism_replay",
        stage_label="replay",
        rows=[row],
        lock_payload=lock_payload,
        manifest_hash=manifest_hash,
        row_plan_hash=row_plan_hash,
        bundle_hashes=bundle_hashes,
        horizon_steps=horizon_steps,
        args=args,
    )[0]
    run2 = _run_stage_rows(
        stage_dir=run2_dir,
        stage_id="determinism_replay",
        stage_label="replay",
        rows=[row],
        lock_payload=lock_payload,
        manifest_hash=manifest_hash,
        row_plan_hash=row_plan_hash,
        bundle_hashes=bundle_hashes,
        horizon_steps=horizon_steps,
        args=args,
    )[0]
    hash_record_1 = _row_result_hash_record_from_path(
        path=Path(run1["row_result_path"]),
        failure_code="failed_nondeterminism_detected",
        label=f"determinism replay row_result run1 {row.get('row_id')}",
    )
    hash_record_2 = _row_result_hash_record_from_path(
        path=Path(run2["row_result_path"]),
        failure_code="failed_nondeterminism_detected",
        label=f"determinism replay row_result run2 {row.get('row_id')}",
    )
    hash1 = hash_record_1["row_result_hash"]
    hash2 = hash_record_2["row_result_hash"]
    metrics_equal = run1.get("metrics") == run2.get("metrics")
    return {
        "row_id": row.get("row_id"),
        "row_kind": row.get("row_kind"),
        "seed": row.get("seed"),
        "row_result_hash_run1": hash1,
        "row_result_hash_run2": hash2,
        "row_result_hash_run1_raw": hash_record_1["row_result_hash_raw"],
        "row_result_hash_run2_raw": hash_record_2["row_result_hash_raw"],
        "row_result_hash_policy_id": ROW_RESULT_HASH_POLICY_ID,
        "hash_match": hash1 == hash2,
        "derived_scalars_match": metrics_equal,
        "run1_row_result_path": run1["row_result_path"],
        "run2_row_result_path": run2["row_result_path"],
        "status": "pass" if (hash1 == hash2 and metrics_equal) else "fail",
    }


def _phase_determinism_audit(args: argparse.Namespace) -> dict[str, Any]:
    reference_root = args.out_dir.resolve()
    reports_dir = reference_root / "reports"
    if not reports_dir.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            f"Missing reports directory for reference root: {reports_dir}",
        )

    one_c_done_path = reports_dir / "1C.done.json"
    if not one_c_done_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            f"Missing prerequisite artifact: {one_c_done_path}",
        )
    reference_verdict_path = reports_dir / "campaign_verdict.json"
    if not reference_verdict_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            f"Missing prerequisite artifact: {reference_verdict_path}",
        )
    reference_verdict = _load_required_json(
        reference_verdict_path,
        "failed_prerequisite_mismatch_1C",
        "reference campaign verdict",
    )
    reference_simulator_executed = bool(reference_verdict.get("simulator_executed", False))
    requested_simulator_backend = str(getattr(args, "execution_backend", "synthetic")) == "simulator"
    if reference_simulator_executed != requested_simulator_backend:
        raise CampaignError(
            "failed_determinism_audit_setup",
            (
                "determinism-audit backend mismatch: "
                f"reference simulator_executed={reference_simulator_executed} "
                f"but --execution-backend={getattr(args, 'execution_backend', 'synthetic')!r}"
            ),
        )
    two_d_done_path = reports_dir / "2D.done.json"
    if two_d_done_path.exists():
        raise CampaignError(
            "failed_determinism_audit_setup",
            (
                "1D determinism-audit is a pre-2D contract and cannot run on roots that already "
                f"contain {two_d_done_path}. Use reports/2B.digest_consistency.json for post-2D checks."
            ),
        )

    rerun_root = (
        args.rerun_root.resolve()
        if args.rerun_root is not None
        else reference_root.parent / f"{reference_root.name}-1d-rerun"
    )
    if rerun_root == reference_root:
        raise CampaignError(
            "failed_determinism_audit_setup",
            "--rerun-root must differ from --out-dir reference root",
        )
    if rerun_root.exists() and any(rerun_root.iterdir()):
        raise CampaignError(
            "failed_determinism_audit_setup",
            f"Rerun root must be fresh/empty: {rerun_root}",
        )
    rerun_root.mkdir(parents=True, exist_ok=True)

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    expected_bundle_hashes = _assert_lock_bundle_integrity(lock_payload)
    prereq = _materialize_1a_prereq_from_lock(lock_payload=lock_payload, out_dir=rerun_root)

    dep_args = argparse.Namespace(
        manifest=args.manifest.resolve(),
        phase="dependency-check",
        out_dir=rerun_root,
        dependencies_manifest=args.dependencies_manifest.resolve(),
        families_manifest=args.families_manifest.resolve(),
        row_plan=None,
        stage2_row_ids=None,
        allow_manual_stage2_selection=False,
        rerun_root=None,
        execution_backend=str(getattr(args, "execution_backend", "synthetic")),
        sim_python_bin=str(getattr(args, "sim_python_bin", sys.executable)),
        simulator_storage_mode=str(getattr(args, "simulator_storage_mode", "memory")),
        simulator_snapshot_interval=int(getattr(args, "simulator_snapshot_interval", 100)),
        simulator_timeout_seconds=int(getattr(args, "simulator_timeout_seconds", 0)),
        simulator_require_knob_application=bool(getattr(args, "simulator_require_knob_application", False)),
    )
    _phase_dependency_check(dep_args)
    stage_args = argparse.Namespace(
        manifest=args.manifest.resolve(),
        phase="stage-run",
        out_dir=rerun_root,
        dependencies_manifest=args.dependencies_manifest.resolve(),
        families_manifest=args.families_manifest.resolve(),
        row_plan=None,
        stage2_row_ids=None,
        allow_manual_stage2_selection=False,
        rerun_root=None,
        execution_backend=str(getattr(args, "execution_backend", "synthetic")),
        sim_python_bin=str(getattr(args, "sim_python_bin", sys.executable)),
        simulator_storage_mode=str(getattr(args, "simulator_storage_mode", "memory")),
        simulator_snapshot_interval=int(getattr(args, "simulator_snapshot_interval", 100)),
        simulator_timeout_seconds=int(getattr(args, "simulator_timeout_seconds", 0)),
        simulator_require_knob_application=bool(getattr(args, "simulator_require_knob_application", False)),
    )
    _phase_stage_run(stage_args)

    ref_plan_digest = _load_required_json(
        reference_root / "reports/1B.plan_digest.json",
        "failed_prerequisite_mismatch_1C",
        "reference 1B plan digest",
    )
    rerun_plan_digest = _load_required_json(
        rerun_root / "reports/1B.plan_digest.json",
        "failed_nondeterminism_detected",
        "rerun 1B plan digest",
    )
    ref_row_plan = _load_required_json(
        reference_root / "reports/1B.row_plan.json",
        "failed_prerequisite_mismatch_1C",
        "reference 1B row plan",
    )
    rerun_row_plan = _load_required_json(
        rerun_root / "reports/1B.row_plan.json",
        "failed_nondeterminism_detected",
        "rerun 1B row plan",
    )
    ref_promotion = _load_required_json(
        reference_root / "reports/promotion_report.json",
        "failed_prerequisite_mismatch_1C",
        "reference promotion report",
    )
    rerun_promotion = _load_required_json(
        rerun_root / "reports/promotion_report.json",
        "failed_nondeterminism_detected",
        "rerun promotion report",
    )
    ref_verdict = _load_required_json(
        reference_root / "reports/campaign_verdict.json",
        "failed_prerequisite_mismatch_1C",
        "reference campaign verdict",
    )
    rerun_verdict = _load_required_json(
        rerun_root / "reports/campaign_verdict.json",
        "failed_nondeterminism_detected",
        "rerun campaign verdict",
    )
    ref_digest = _load_required_json(
        reference_root / "reports/campaign_digest.json",
        "failed_prerequisite_mismatch_1C",
        "reference campaign digest",
    )
    rerun_digest = _load_required_json(
        rerun_root / "reports/campaign_digest.json",
        "failed_nondeterminism_detected",
        "rerun campaign digest",
    )

    if str(ref_plan_digest.get("row_plan_hash")) != str(rerun_plan_digest.get("row_plan_hash")):
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "row_plan_hash mismatch across reruns: "
                f"reference={ref_plan_digest.get('row_plan_hash')} "
                f"rerun={rerun_plan_digest.get('row_plan_hash')}"
            ),
        )

    ref_bundle_hashes = ref_row_plan.get("bundle_hashes")
    rerun_bundle_hashes = rerun_row_plan.get("bundle_hashes")
    if not isinstance(ref_bundle_hashes, dict) or not isinstance(rerun_bundle_hashes, dict):
        raise CampaignError(
            "failed_bundle_lineage_mismatch",
            "row_plan bundle_hashes must be present as object in both reference and rerun roots",
        )
    if ref_bundle_hashes != rerun_bundle_hashes:
        raise CampaignError(
            "failed_bundle_lineage_mismatch",
            (
                "row_plan bundle_hashes mismatch across reruns: "
                f"reference={ref_bundle_hashes} rerun={rerun_bundle_hashes}"
            ),
        )
    if ref_bundle_hashes != expected_bundle_hashes:
        raise CampaignError(
            "failed_bundle_lineage_mismatch",
            (
                "row_plan bundle_hashes mismatch vs lock manifest: "
                f"row_plan={ref_bundle_hashes} lock={expected_bundle_hashes}"
            ),
        )

    _assert_promotion_report_inputs_hashes(ref_promotion, context="reference_root")
    _assert_promotion_report_inputs_hashes(rerun_promotion, context="rerun_root")
    _assert_tie_break_trace_consistency(ref_promotion, context="reference_root")
    _assert_tie_break_trace_consistency(rerun_promotion, context="rerun_root")

    ref_promotion_norm_hash = _normalized_json_hash(ref_promotion)
    rerun_promotion_norm_hash = _normalized_json_hash(rerun_promotion)
    if ref_promotion_norm_hash != rerun_promotion_norm_hash:
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "normalized promotion_report hash mismatch across reruns: "
                f"reference={ref_promotion_norm_hash} rerun={rerun_promotion_norm_hash}"
            ),
        )

    ref_verdict_norm_hash = _normalized_json_hash(ref_verdict)
    rerun_verdict_norm_hash = _normalized_json_hash(rerun_verdict)
    if ref_verdict_norm_hash != rerun_verdict_norm_hash:
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "normalized campaign_verdict hash mismatch across reruns: "
                f"reference={ref_verdict_norm_hash} rerun={rerun_verdict_norm_hash}"
            ),
        )

    ref_verdict_promotion_hash = str(ref_verdict.get("promotion_report_hash") or "")
    rerun_verdict_promotion_hash = str(rerun_verdict.get("promotion_report_hash") or "")
    if ref_verdict_promotion_hash != rerun_verdict_promotion_hash:
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "campaign_verdict promotion_report_hash mismatch across reruns: "
                f"reference={ref_verdict_promotion_hash} rerun={rerun_verdict_promotion_hash}"
            ),
        )
    if (
        ref_verdict_promotion_hash != ref_promotion_norm_hash
        or rerun_verdict_promotion_hash != rerun_promotion_norm_hash
    ):
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "campaign_verdict promotion_report_hash does not match normalized promotion report hash: "
                f"reference_verdict={ref_verdict_promotion_hash} reference_promotion={ref_promotion_norm_hash} "
                f"rerun_verdict={rerun_verdict_promotion_hash} rerun_promotion={rerun_promotion_norm_hash}"
            ),
        )

    ref_digest_norm_hash = _normalized_json_hash(ref_digest)
    rerun_digest_norm_hash = _normalized_json_hash(rerun_digest)
    if ref_digest_norm_hash != rerun_digest_norm_hash:
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "normalized campaign_digest hash mismatch across reruns: "
                f"reference={ref_digest_norm_hash} rerun={rerun_digest_norm_hash}"
            ),
        )
    ref_digest_promotion_hash = str(ref_digest.get("promotion_report_hash") or "")
    rerun_digest_promotion_hash = str(rerun_digest.get("promotion_report_hash") or "")
    ref_digest_verdict_hash = str(ref_digest.get("campaign_verdict_hash") or "")
    rerun_digest_verdict_hash = str(rerun_digest.get("campaign_verdict_hash") or "")
    ref_digest_row_plan_hash = str(ref_digest.get("row_plan_hash") or "")
    rerun_digest_row_plan_hash = str(rerun_digest.get("row_plan_hash") or "")
    if (
        ref_digest_promotion_hash != ref_promotion_norm_hash
        or rerun_digest_promotion_hash != rerun_promotion_norm_hash
    ):
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "campaign_digest promotion_report_hash mismatch against normalized promotion report hash: "
                f"reference_digest={ref_digest_promotion_hash} reference_promotion={ref_promotion_norm_hash} "
                f"rerun_digest={rerun_digest_promotion_hash} rerun_promotion={rerun_promotion_norm_hash}"
            ),
        )
    if (
        ref_digest_verdict_hash != ref_verdict_norm_hash
        or rerun_digest_verdict_hash != rerun_verdict_norm_hash
    ):
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "campaign_digest campaign_verdict_hash mismatch against normalized campaign verdict hash: "
                f"reference_digest={ref_digest_verdict_hash} reference_verdict={ref_verdict_norm_hash} "
                f"rerun_digest={rerun_digest_verdict_hash} rerun_verdict={rerun_verdict_norm_hash}"
            ),
        )
    if (
        ref_digest_row_plan_hash != str(ref_plan_digest.get("row_plan_hash"))
        or rerun_digest_row_plan_hash != str(rerun_plan_digest.get("row_plan_hash"))
    ):
        raise CampaignError(
            "failed_nondeterminism_detected",
            (
                "campaign_digest row_plan_hash mismatch against 1B plan digest: "
                f"reference_digest={ref_digest_row_plan_hash} reference_plan={ref_plan_digest.get('row_plan_hash')} "
                f"rerun_digest={rerun_digest_row_plan_hash} rerun_plan={rerun_plan_digest.get('row_plan_hash')}"
            ),
        )
    ref_digest_bundle_hashes = ref_digest.get("bundle_hashes")
    rerun_digest_bundle_hashes = rerun_digest.get("bundle_hashes")
    if (
        not isinstance(ref_digest_bundle_hashes, dict)
        or not isinstance(rerun_digest_bundle_hashes, dict)
        or ref_digest_bundle_hashes != expected_bundle_hashes
        or rerun_digest_bundle_hashes != expected_bundle_hashes
    ):
        raise CampaignError(
            "failed_bundle_lineage_mismatch",
            (
                "campaign_digest bundle_hashes mismatch vs lock manifest: "
                f"reference={ref_digest_bundle_hashes} rerun={rerun_digest_bundle_hashes} "
                f"lock={expected_bundle_hashes}"
            ),
        )
    for context, digest_payload in (
        ("reference_root", ref_digest),
        ("rerun_root", rerun_digest),
    ):
        artifacts = digest_payload.get("artifacts")
        if isinstance(artifacts, dict):
            abs_paths = [
                f"{key}={value}"
                for key, value in artifacts.items()
                if isinstance(value, str) and Path(value).is_absolute()
            ]
            if abs_paths:
                raise CampaignError(
                    "failed_nondeterminism_detected",
                    f"{context}: campaign_digest artifacts contain absolute paths: " + ", ".join(abs_paths),
                )

    if not (rerun_root / "reports/1C.done.json").exists() or (rerun_root / "reports/1C.failure.json").exists():
        raise CampaignError(
            "failed_nondeterminism_detected",
            "Rerun root missing clean 1C.done.json completion state",
        )

    runnable_rows = [row for row in (rerun_row_plan.get("rows") or []) if row.get("row_status") == "runnable"]
    baseline_rows = [row for row in runnable_rows if row.get("row_kind") == "baseline"]
    audit_row = baseline_rows[0] if baseline_rows else (runnable_rows[0] if runnable_rows else None)
    if audit_row is None:
        raise CampaignError(
            "failed_nondeterminism_detected",
            "No runnable rows available for replay determinism audit",
        )

    stage1_horizon = int(((lock_payload.get("promotion") or {}).get("stage1_horizon_steps") or 0))
    if stage1_horizon < 1:
        raise CampaignError(
            "failed_nondeterminism_detected",
            "Invalid promotion.stage1_horizon_steps for replay determinism audit",
        )
    replay_audit = _run_row_replay_determinism_audit(
        replay_root=reference_root / "reports" / "determinism_replay",
        lock_payload=lock_payload,
        manifest_hash=prereq["manifest_hash"],
        row_plan_hash=str(ref_plan_digest.get("row_plan_hash") or ""),
        bundle_hashes=_bundle_hashes_view(expected_bundle_hashes),
        row=audit_row,
        horizon_steps=stage1_horizon,
        args=args,
    )
    if replay_audit["status"] != "pass":
        raise CampaignError(
            "failed_nondeterminism_detected",
            "Row replay determinism audit failed",
        )

    known_negative_roots = [
        reference_root.parent / "p18-iter1c-neg-authoritative-source" / "reports",
        reference_root.parent / "p18-iter1c-neg-stage2-orphan" / "reports",
        reference_root.parent / "p18-iter1c-neg-row-plan-hash-mismatch" / "reports",
        reference_root.parent / "p18-iter1c-neg-manual-stage2-no-allow" / "reports",
    ]
    done_marker_checks: list[dict[str, Any]] = []
    for rep in known_negative_roots:
        if not rep.exists():
            continue
        item = {
            "root": str(rep.parent),
            "has_failure": (rep / "1C.failure.json").exists(),
            "has_done": (rep / "1C.done.json").exists(),
        }
        done_marker_checks.append(item)
        if (not item["has_failure"]) or item["has_done"]:
            raise CampaignError(
                "failed_done_marker_contract",
                (
                    "1C negative root done-marker contract violated: "
                    f"root={item['root']} has_failure={item['has_failure']} has_done={item['has_done']}"
                ),
            )

    audit_payload = {
        "schema_id": "p18_determinism_audit_v1",
        "subiter_id": "1D",
        "status": "pass",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "report_normalization_policy_id": REPORT_NORMALIZATION_POLICY_ID,
        "manifest_hash": prereq["manifest_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "reference_root": str(reference_root),
        "rerun_root": str(rerun_root),
        "checks": {
            "row_plan_hash": {
                "reference": ref_plan_digest.get("row_plan_hash"),
                "rerun": rerun_plan_digest.get("row_plan_hash"),
                "status": "pass",
            },
            "bundle_hashes": {
                "reference": ref_bundle_hashes,
                "rerun": rerun_bundle_hashes,
                "lock": expected_bundle_hashes,
                "status": "pass",
            },
            "promotion_report_hash_normalized": {
                "reference": ref_promotion_norm_hash,
                "rerun": rerun_promotion_norm_hash,
                "status": "pass",
            },
            "promotion_report_hash_verdict": {
                "reference": ref_verdict_promotion_hash,
                "rerun": rerun_verdict_promotion_hash,
                "status": "pass",
            },
            "campaign_verdict_hash_normalized": {
                "reference": ref_verdict_norm_hash,
                "rerun": rerun_verdict_norm_hash,
                "status": "pass",
            },
            "campaign_digest_hash_normalized": {
                "reference": ref_digest_norm_hash,
                "rerun": rerun_digest_norm_hash,
                "status": "pass",
            },
            "row_replay_determinism": replay_audit,
            "promotion_inputs_hashes": {"status": "pass"},
            "tie_break_trace_consistency": {"status": "pass"},
            "done_marker_contract_roots": done_marker_checks,
        },
    }
    write_json(reports_dir / "determinism_audit.json", audit_payload)

    done_payload = {
        "subiter_id": "1D",
        "manifest_hash": prereq["manifest_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "timestamp": _utc_now_iso(),
        "row_plan_hash": str(ref_plan_digest.get("row_plan_hash")),
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
    }
    done_path = reports_dir / "1D.done.json"
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id="1D")

    done_marker_checks_payload = {
        "schema_id": "p18_iter1d_done_marker_checks_v1",
        "subiter_id": "1D",
        "checks": [
            {
                "root": str(reference_root),
                "phase": "1D",
                "has_done": done_path.exists(),
                "has_failure": (reports_dir / "1D.failure.json").exists(),
            },
            {
                "root": str(rerun_root),
                "phase": "1C",
                "has_done": (rerun_root / "reports/1C.done.json").exists(),
                "has_failure": (rerun_root / "reports/1C.failure.json").exists(),
            },
        ],
        "inherited_1c_negative_roots": done_marker_checks,
    }
    write_json(reports_dir / "1D.done_marker_checks.json", done_marker_checks_payload)

    evidence_payload = {
        "schema_id": "p18_iter1d_evidence_v1",
        "subiter_id": "1D",
        "status": "pass",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "report_normalization_policy_id": REPORT_NORMALIZATION_POLICY_ID,
        "manifest_hash": prereq["manifest_hash"],
        "analysis_bundle_lineage_id": prereq["analysis_bundle_lineage_id"],
        "reference_root": str(reference_root),
        "rerun_root": str(rerun_root),
        "checks": audit_payload["checks"],
        "determinism_audit_path": str(reports_dir / "determinism_audit.json"),
        "done_path": str(done_path),
    }
    write_json(reports_dir / "1D.evidence.json", evidence_payload)

    return {
        "command": "run_p18_campaign",
        "phase": "determinism-audit",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "campaign_id": str(lock_payload.get("campaign_id")),
        "reference_root": str(reference_root),
        "rerun_root": str(rerun_root),
        "determinism_audit_path": str(reports_dir / "determinism_audit.json"),
        "done_path": str(done_path),
        "manifest_hash": prereq["manifest_hash"],
    }


def _phase_stage_run(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    reports_dir = out_dir / "reports"
    baseline_dir = out_dir / "baseline"
    stage1_dir = out_dir / "stage1_fast"
    stage2_dir = out_dir / "stage2_long"

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    preflight = _phase_stage_run_preflight(args, lock_payload=lock_payload)
    row_plan_payload = preflight["row_plan_payload"]
    row_plan_rows = row_plan_payload.get("rows")
    if not isinstance(row_plan_rows, list):
        raise CampaignError(
            "failed_prerequisite_mismatch_1B",
            "reports/1B.row_plan.json rows must be a list",
        )
    if args.stage2_row_ids and not args.allow_manual_stage2_selection:
        raise CampaignError(
            "failed_stage2_manual_launch",
            "Manual stage2 selection requires --allow-manual-stage2-selection",
        )

    runnable_rows = [row for row in row_plan_rows if row.get("row_status") == "runnable"]
    baseline_rows = [row for row in runnable_rows if row.get("row_kind") == "baseline"]
    if not baseline_rows:
        raise CampaignError(
            "failed_baseline_health",
            "No runnable baseline rows found in authoritative row plan",
        )
    baseline_rows_sorted = sorted(
        baseline_rows,
        key=lambda row: (int(row.get("seed", 0)), str(row.get("row_id"))),
    )

    promotion_cfg = lock_payload.get("promotion") or {}
    stage1_horizon = int(promotion_cfg.get("stage1_horizon_steps") or 0)
    stage2_horizon = int(promotion_cfg.get("stage2_horizon_steps") or 0)
    max_stage2_rows_per_seed = int(promotion_cfg.get("max_stage2_rows_per_seed") or 0)
    if stage1_horizon < 1 or stage2_horizon < 1 or max_stage2_rows_per_seed < 1:
        raise CampaignError(
            "failed_dependency_validation",
            "promotion stage horizons and max_stage2_rows_per_seed must be positive integers",
        )

    manifest_hash = preflight["manifest_hash"]
    lineage = preflight["analysis_bundle_lineage_id"]
    envelope_hash = preflight["envelope_hash"]
    row_plan_hash = preflight["row_plan_hash"]
    bundle_hashes = _bundle_hashes_view(row_plan_payload.get("bundle_hashes"))
    if not all(bundle_hashes.values()):
        bundle_hashes = _bundle_hashes_view(
            {
                "threshold_bundle": (lock_payload.get("threshold_bundle") or {}).get("bundle_hash"),
                "policy_bundle": (lock_payload.get("policy_bundle") or {}).get("bundle_hash"),
            }
        )
    runtime_policy_ids = _runtime_policy_ids_from_lock(
        lock_payload=lock_payload,
        failure_code="failed_prerequisite_mismatch_1A",
    )
    baseline_health_policy_id = _resolve_baseline_health_policy_id(
        lock_payload=lock_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    threshold_bundle_path_raw = str((lock_payload.get("threshold_bundle") or {}).get("bundle_path") or "")
    if not threshold_bundle_path_raw:
        raise CampaignError(
            "failed_lock_bundle_integrity",
            "threshold_bundle.bundle_path missing in lock manifest",
        )
    threshold_payload = _load_required_json(
        Path(threshold_bundle_path_raw),
        "failed_lock_bundle_integrity",
        "threshold bundle payload",
    )
    subiter_id = _subiter_id_for_phase("stage-run") or "1C"

    # Baseline runs first and alone. If baseline health fails, stage1/stage2 artifacts are not emitted.
    baseline_stage_rows = _run_stage_rows(
        stage_dir=baseline_dir,
        stage_id="baseline",
        stage_label="baseline",
        rows=baseline_rows_sorted,
        lock_payload=lock_payload,
        manifest_hash=manifest_hash,
        row_plan_hash=row_plan_hash,
        bundle_hashes=bundle_hashes,
        horizon_steps=stage1_horizon,
        args=args,
    )
    baseline_primary = baseline_stage_rows[0]
    sim_identity = _sim_identity_from_lock_payload(lock_payload=lock_payload)
    baseline_row_payload = {
        "schema_id": "p18_baseline_row_v1",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "sim_identity": sim_identity,
        "row": baseline_primary,
        "rows_all": baseline_stage_rows,
    }
    write_json(baseline_dir / "baseline_row.json", baseline_row_payload)

    baseline_health = _evaluate_baseline_health(
        lock_payload=lock_payload,
        baseline_stage_row=baseline_primary,
        manifest_hash=manifest_hash,
        envelope_hash=envelope_hash,
        analysis_bundle_lineage_id=lineage,
        baseline_health_policy_id=baseline_health_policy_id,
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    baseline_health_payload = {
        "schema_id": "p18_baseline_health_v1",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "sim_identity": sim_identity,
        **baseline_health,
    }
    write_json(baseline_dir / "baseline_health.json", baseline_health_payload)
    baseline_health_pass_path = baseline_dir / "baseline_health_pass.txt"
    if baseline_health["status"] == "pass":
        baseline_health_pass_path.write_text("pass\n", encoding="utf-8")
    else:
        if baseline_health_pass_path.exists():
            baseline_health_pass_path.unlink()
        raise CampaignError(
            "failed_baseline_health",
            (
                "Baseline health gate failed for metrics: "
                + ", ".join(baseline_health["failed_metrics"])
            ),
        )

    v19_calibration_copy: dict[str, Any] | None = None
    v19_valve = baseline_health.get("v19_bucket_valve") or {}
    if (
        isinstance(v19_valve, dict)
        and bool(v19_valve.get("active", False))
        and bool(baseline_health.get("claim_policy_active", False))
    ):
        try:
            v19_calibration_copy = _copy_v19_calibration_bundle_to_reports(
                reports_dir=reports_dir,
                threshold_payload=threshold_payload,
                runtime_policy_ids=runtime_policy_ids,
            )
        except (P18Error, ValueError, OSError) as exc:
            raise CampaignError(
                "failed_v19_calibration_bundle",
                f"Unable to resolve/copy v19 calibration bundle: {exc}",
            ) from exc

    stage1_rows = _run_stage_rows(
        stage_dir=stage1_dir,
        stage_id="stage1_fast",
        stage_label="stage1",
        rows=runnable_rows,
        lock_payload=lock_payload,
        manifest_hash=manifest_hash,
        row_plan_hash=row_plan_hash,
        bundle_hashes=bundle_hashes,
        horizon_steps=stage1_horizon,
        args=args,
    )
    stage1_rows_payload = {
        "schema_id": "p18_stage_rows_v1",
        "stage_id": "stage1_fast",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "rows": stage1_rows,
    }
    write_json(stage1_dir / "rows.json", stage1_rows_payload)
    _assert_stage_row_artifacts_complete(stage_id="stage1_fast", stage_rows=stage1_rows)

    stage1_sweep_rows = [row for row in stage1_rows if row["row_kind"] == "sweep"]
    sort_key_policy_id = SORT_KEY_POLICY_ID_NO_TCROSS if SIMULATOR_EXECUTED else SORT_KEY_POLICY_ID
    sort_key_fields = _sort_key_fields_for_policy(sort_key_policy_id)
    t_cross_stage_run_usage = (
        "deferred_to_2C_not_used_in_stage_run_sort"
        if sort_key_policy_id == SORT_KEY_POLICY_ID_NO_TCROSS
        else "used_in_stage_run_sort"
    )
    ranking_rows: list[dict[str, Any]] = []
    for row in stage1_sweep_rows:
        metrics = row["metrics"]
        t_cross_value = metrics.get("t_cross_p2r")
        if sort_key_policy_id == SORT_KEY_POLICY_ID_NO_TCROSS and t_cross_value is not None:
            raise CampaignError(
                "failed_scalar_inconsistency",
                (
                    f"Simulator stage-run promotion must defer t_cross_p2r to 2C; "
                    f"row={row['row_id']} reported t_cross_p2r={t_cross_value}"
                ),
            )
        ranking_vector = {
            "t_cross_p2r": (t_cross_value if sort_key_policy_id == SORT_KEY_POLICY_ID else None),
            "slope_tail_div_over_J": metrics.get("slope_tail_div_over_J"),
            "readback_guard_pass": metrics.get("readback_guard_pass"),
            "operator_shift_flag": metrics.get("operator_shift_flag"),
        }
        ranking_rows.append(
            {
                "row_id": row["row_id"],
                "seed": row["seed"],
                "ranking_vector": ranking_vector,
                "row_result_path": row["row_result_path"],
            }
        )
    ranking_rows_sorted = sorted(
        ranking_rows,
        key=lambda item: _ranking_sort_key_for_policy(item, sort_key_policy_id=sort_key_policy_id),
    )

    promoted_rows: list[dict[str, Any]] = []
    ranked_rows_payload: list[dict[str, Any]] = []
    rank_counter = 1
    for item in ranking_rows_sorted:
        ranked_rows_payload.append(
            {
                "rank": rank_counter,
                "row_id": item["row_id"],
                "seed": item["seed"],
                "ranking_vector": item["ranking_vector"],
                "row_result_path": item["row_result_path"],
            }
        )
        rank_counter += 1

    rows_by_seed: dict[int, list[dict[str, Any]]] = {}
    for item in ranking_rows_sorted:
        rows_by_seed.setdefault(int(item["seed"]), []).append(item)
    for seed, items in sorted(rows_by_seed.items()):
        for item in items[:max_stage2_rows_per_seed]:
            promoted_rows.append(
                {
                    "row_id": item["row_id"],
                    "seed": seed,
                    "row_result_path": item["row_result_path"],
                }
            )
    promoted_row_ids = {row["row_id"] for row in promoted_rows}

    stage2_override_ids: list[str] | None = None
    if args.stage2_row_ids:
        stage2_override_ids = [token.strip() for token in args.stage2_row_ids.split(",") if token.strip()]
        if not stage2_override_ids:
            raise CampaignError(
                "failed_stage2_orphan",
                "--stage2-row-ids provided but no row ids were parsed",
            )
    stage2_selection_mode = "manual" if stage2_override_ids is not None else "promotion_report"
    stage2_selected_ids = stage2_override_ids if stage2_override_ids is not None else [row["row_id"] for row in promoted_rows]
    orphan_ids = sorted(set(stage2_selected_ids) - promoted_row_ids)
    if orphan_ids:
        raise CampaignError(
            "failed_stage2_orphan",
            "Stage2 selection contains non-promoted rows: " + ", ".join(orphan_ids),
        )
    stage2_rows_input = [row_plan_row for row_plan_row in runnable_rows if row_plan_row["row_id"] in set(stage2_selected_ids)]

    stage2_rows = _run_stage_rows(
        stage_dir=stage2_dir,
        stage_id="stage2_long",
        stage_label="stage2",
        rows=stage2_rows_input,
        lock_payload=lock_payload,
        manifest_hash=manifest_hash,
        row_plan_hash=row_plan_hash,
        bundle_hashes=bundle_hashes,
        horizon_steps=stage2_horizon,
        args=args,
    )
    stage2_rows_payload = {
        "schema_id": "p18_stage_rows_v1",
        "stage_id": "stage2_long",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "rows": stage2_rows,
    }
    write_json(stage2_dir / "rows.json", stage2_rows_payload)
    _assert_stage_row_artifacts_complete(stage_id="stage2_long", stage_rows=stage2_rows)

    acceptance = lock_payload.get("acceptance") or {}
    analysis_bundle = lock_payload.get("analysis_bundle") or {}
    threshold_bundle = lock_payload.get("threshold_bundle") or {}
    stage1_input_hash_records: list[dict[str, Any]] = []
    for row in stage1_rows:
        row_result_path = Path(str(row["row_result_path"]))
        hash_record = _row_result_hash_record_from_path(
            path=row_result_path,
            failure_code="failed_prerequisite_mismatch_1C",
            label=f"stage1 row_result hash payload {row['row_id']}",
        )
        stage1_input_hash_records.append(
            {
                "row_id": row["row_id"],
                "row_result_path": str(row_result_path),
                **hash_record,
            }
        )
    promotion_report_payload = {
        "schema_id": "p18_promotion_report_v1",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "baseline_health_policy_id": baseline_health_policy_id,
        "claim_eligible": bool(baseline_health.get("claim_eligible", False)),
        "validity_level": str(baseline_health.get("validity_level") or "valid"),
        "validity_reason_code": str(baseline_health.get("validity_reason_code") or "pass"),
        "fallback_triggered": bool(baseline_health.get("fallback_triggered", False)),
        "v19_calibration_copy": v19_calibration_copy,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "sim_identity": sim_identity,
        "row_plan_hash": preflight["row_plan_hash"],
        "bundle_hashes": bundle_hashes,
        "rule_id": acceptance.get("rule_id"),
        "scalar_policy_id": analysis_bundle.get("scalar_policy_id"),
        "window_policy_id": analysis_bundle.get("window_policy_id"),
        "threshold_bundle_hash": threshold_bundle.get("bundle_hash"),
        "row_result_hash_policy_id": ROW_RESULT_HASH_POLICY_ID,
        "inputs_used": stage1_input_hash_records,
        "ranked_rows": ranked_rows_payload,
        "sort_key_policy_id": sort_key_policy_id,
        "sort_key_fields": sort_key_fields,
        "t_cross_stage_run_usage": t_cross_stage_run_usage,
        "t_cross_null_means": T_CROSS_NULL_MEANS,
        "t_cross_sort_sentinel": (
            -T_CROSS_NULL_SENTINEL if sort_key_policy_id == SORT_KEY_POLICY_ID else None
        ),
        "tie_break_trace": [
            {
                "rank": item["rank"],
                "row_id": item["row_id"],
                "sort_key": _ranking_sort_key_for_policy(
                    {
                        "row_id": item["row_id"],
                        "ranking_vector": item["ranking_vector"],
                    },
                    sort_key_policy_id=sort_key_policy_id,
                ),
            }
            for item in ranked_rows_payload
        ],
        "promoted_rows": promoted_rows,
        "stage2_selection_mode": stage2_selection_mode,
        "stage2_selected_row_ids": stage2_selected_ids,
        "stage2_membership_policy_id": (
            runtime_policy_ids.get("stage2_membership_policy_id")
        ),
    }
    promotion_report_hash = _normalized_json_hash(promotion_report_payload)
    promotion_report_payload["promotion_report_hash"] = promotion_report_hash
    write_json(reports_dir / "promotion_report.json", promotion_report_payload)

    counts_payload = {
        "rows_total": len(row_plan_rows),
        "rows_runnable": len(runnable_rows),
        "rows_skipped": sum(1 for row in row_plan_rows if row.get("row_status") == "skipped"),
        "stage1_rows_executed": len(stage1_rows),
        "stage2_rows_executed": len(stage2_rows),
    }
    campaign_verdict_payload = {
        "schema_id": "p18_campaign_verdict_v1",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "baseline_health_policy_id": baseline_health_policy_id,
        "claim_eligible": bool(baseline_health.get("claim_eligible", False)),
        "validity_level": str(baseline_health.get("validity_level") or "valid"),
        "validity_reason_code": str(baseline_health.get("validity_reason_code") or "pass"),
        "fallback_triggered": bool(baseline_health.get("fallback_triggered", False)),
        "v19_calibration_copy": v19_calibration_copy,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "sim_identity": sim_identity,
        "status": "complete",
        "phase": "stage-run",
        "row_plan_path": preflight["row_plan_path"],
        "row_plan_hash": preflight["row_plan_hash"],
        "baseline_health_status": baseline_health["status"],
        "counts": {
            "runnable_rows": counts_payload["rows_runnable"],
            "stage1_rows": counts_payload["stage1_rows_executed"],
            "ranked_rows": len(ranked_rows_payload),
            "promoted_rows": len(promoted_rows),
            "stage2_rows": counts_payload["stage2_rows_executed"],
        },
        "promotion_report_path": str(reports_dir / "promotion_report.json"),
        "promotion_report_hash": promotion_report_hash,
        "stage2_selection_mode": stage2_selection_mode,
        "completion_policy_id": (
            runtime_policy_ids.get("campaign_completion_policy_id")
        ),
    }
    campaign_verdict_hash = _normalized_json_hash(campaign_verdict_payload)
    write_json(reports_dir / "campaign_verdict.json", campaign_verdict_payload)

    ranked_by_row_id = {
        str(item["row_id"]): item["ranking_vector"] for item in ranked_rows_payload
    }
    promoted_by_row_id = {str(item["row_id"]): item for item in promoted_rows}
    inputs_hash_by_row_id = {
        str(item["row_id"]): str(item["row_result_hash"])
        for item in promotion_report_payload.get("inputs_used") or []
    }
    inputs_hash_raw_by_row_id = {
        str(item["row_id"]): str(item.get("row_result_hash_raw") or "")
        for item in promotion_report_payload.get("inputs_used") or []
    }
    inputs_hash_policy_by_row_id = {
        str(item["row_id"]): str(item.get("row_result_hash_policy_id") or ROW_RESULT_HASH_POLICY_ID)
        for item in promotion_report_payload.get("inputs_used") or []
    }
    stage2_by_row_id = {str(item["row_id"]): item for item in stage2_rows}
    top_rows: list[dict[str, Any]] = []
    for row_id in stage2_selected_ids:
        row_id_str = str(row_id)
        promoted_item = promoted_by_row_id.get(row_id_str) or {}
        stage2_item = stage2_by_row_id.get(row_id_str) or {}
        seed_value = (
            promoted_item.get("seed")
            if promoted_item.get("seed") is not None
            else stage2_item.get("seed")
        )
        top_rows.append(
            {
                "row_id": row_id_str,
                "seed": int(seed_value) if seed_value is not None else None,
                "row_result_hash": inputs_hash_by_row_id.get(row_id_str),
                "row_result_hash_raw": inputs_hash_raw_by_row_id.get(row_id_str) or None,
                "row_result_hash_policy_id": inputs_hash_policy_by_row_id.get(row_id_str) or ROW_RESULT_HASH_POLICY_ID,
                "ranking_vector": ranked_by_row_id.get(row_id_str),
            }
        )

    campaign_digest_payload = {
        "schema_id": "p18_campaign_digest_v1",
        "generated_at": _utc_now_iso(),
        "baseline_health_policy_id": baseline_health_policy_id,
        "claim_eligible": bool(baseline_health.get("claim_eligible", False)),
        "validity_level": str(baseline_health.get("validity_level") or "valid"),
        "validity_reason_code": str(baseline_health.get("validity_reason_code") or "pass"),
        "fallback_triggered": bool(baseline_health.get("fallback_triggered", False)),
        "v19_calibration_copy": v19_calibration_copy,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "envelope_hash": envelope_hash,
        "analysis_bundle_lineage_id": lineage,
        "sim_identity": sim_identity,
        "bundle_hashes": bundle_hashes,
        "row_plan_hash": preflight["row_plan_hash"],
        "promotion_report_hash": promotion_report_hash,
        "campaign_verdict_hash": campaign_verdict_hash,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "counts": counts_payload,
        "top_rows": top_rows,
        "taxonomy_histogram": {},
        "artifacts": {
            "row_plan": _path_to_relpath_str(preflight["row_plan_path"], root=out_dir),
            "baseline_health": "baseline/baseline_health.json",
            "promotion_report": "reports/promotion_report.json",
            "campaign_verdict": "reports/campaign_verdict.json",
            "v19_calibration_copy": (
                str(v19_calibration_copy.get("copied_relpath"))
                if isinstance(v19_calibration_copy, dict)
                else None
            ),
        },
    }
    write_json(reports_dir / "campaign_digest.json", campaign_digest_payload)

    done_payload = {
        "subiter_id": subiter_id,
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "row_plan_hash": preflight["row_plan_hash"],
        "sim_identity": sim_identity,
    }
    done_path = reports_dir / f"{subiter_id}.done.json"
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id=subiter_id)
    done_relpath = _path_to_relpath_str(done_path, root=out_dir)
    done_marker_checks = [
        {
            "subiter_id": subiter_id,
            "has_done": done_path.exists(),
            "has_failure": (reports_dir / f"{subiter_id}.failure.json").exists(),
            "done_path": done_relpath,
            "failure_path": _path_to_relpath_str(reports_dir / f"{subiter_id}.failure.json", root=out_dir),
        }
    ]
    done_marker_checks_path = reports_dir / f"{subiter_id}.done_marker_checks.json"
    write_json(
        done_marker_checks_path,
        {
            "schema_id": "p18_iter2c_done_marker_checks_v1",
            "subiter_id": subiter_id,
            "checks": done_marker_checks,
        },
    )

    return {
        "command": "run_p18_campaign",
        "phase": "stage-run",
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "campaign_id": str(lock_payload.get("campaign_id")),
        "row_plan_path": preflight["row_plan_path"],
        "rows_stage1": len(stage1_rows),
        "rows_stage2": len(stage2_rows),
        "promoted_rows": len(promoted_rows),
        "stage2_selection_mode": stage2_selection_mode,
        "promotion_report_path": str(reports_dir / "promotion_report.json"),
        "campaign_verdict_path": str(reports_dir / "campaign_verdict.json"),
        "campaign_digest_path": str(reports_dir / "campaign_digest.json"),
        "done_path": str(done_path),
        "manifest_hash": manifest_hash,
    }


def _assert_subiter_done_prereq(
    *,
    out_dir: Path,
    subiter_id: str,
    manifest_hash: str,
    analysis_bundle_lineage_id: str,
    failure_code: str,
) -> dict[str, Any]:
    done_path = out_dir / "reports" / f"{subiter_id}.done.json"
    if not done_path.exists():
        raise CampaignError(
            failure_code,
            f"Missing prerequisite artifact: {done_path}",
        )
    done_payload = _load_required_json(
        done_path,
        failure_code,
        f"{subiter_id} done payload",
    )
    checks = [
        (
            str(done_payload.get("subiter_id")),
            subiter_id,
            f"{done_path.name} subiter_id must be '{subiter_id}'",
        ),
        (
            str(done_payload.get("manifest_hash")),
            manifest_hash,
            f"{done_path.name} manifest_hash must match 1A prereq manifest hash",
        ),
        (
            str(done_payload.get("analysis_bundle_lineage_id")),
            analysis_bundle_lineage_id,
            f"{done_path.name} analysis_bundle_lineage_id must match 1A prereq lineage",
        ),
    ]
    for actual, expected, msg in checks:
        if actual != expected:
            raise CampaignError(failure_code, msg)
    sim_identity = done_payload.get("sim_identity")
    if not isinstance(sim_identity, dict):
        raise CampaignError(
            failure_code,
            f"{done_path.name} missing required sim_identity payload",
        )
    for key in _SIM_IDENTITY_REQUIRED_KEYS:
        if not str(sim_identity.get(key) or "").strip():
            raise CampaignError(
                failure_code,
                f"{done_path.name} sim_identity.{key} must be a non-empty string",
            )
    return done_payload


def _assert_claim_path_enabled(
    *,
    reports_dir: Path,
    lock_payload: dict[str, Any],
    prereq_failure_code: str,
    phase_label: str,
) -> dict[str, Any]:
    expected_sim_identity = _sim_identity_from_lock_payload(lock_payload=lock_payload)
    campaign_verdict_path = reports_dir / "campaign_verdict.json"
    if not campaign_verdict_path.exists():
        raise CampaignError(
            prereq_failure_code,
            f"Missing stage-run artifact required for claim-path gate: {campaign_verdict_path}",
        )
    campaign_verdict = _load_required_json(
        campaign_verdict_path,
        prereq_failure_code,
        "campaign verdict payload for claim-path gate",
    )
    campaign_digest_path = reports_dir / "campaign_digest.json"
    campaign_digest: dict[str, Any] = {}
    if campaign_digest_path.exists():
        campaign_digest = _load_required_json(
            campaign_digest_path,
            prereq_failure_code,
            "campaign digest payload for claim-path gate",
        )
    _assert_payload_sim_identity(
        payload=campaign_verdict,
        expected=expected_sim_identity,
        label="campaign_verdict.json",
        failure_code=prereq_failure_code,
    )
    if campaign_digest:
        _assert_payload_sim_identity(
            payload=campaign_digest,
            expected=expected_sim_identity,
            label="campaign_digest.json",
            failure_code=prereq_failure_code,
        )

    lock_policy_id = str(
        lock_payload.get("baseline_health_policy_id") or BASELINE_HEALTH_POLICY_ID_CLAIM
    )
    verdict_policy_id = str(
        campaign_verdict.get("baseline_health_policy_id")
        or campaign_digest.get("baseline_health_policy_id")
        or lock_policy_id
    )
    if lock_policy_id and verdict_policy_id and lock_policy_id != verdict_policy_id:
        raise CampaignError(
            prereq_failure_code,
            (
                "baseline_health_policy_id mismatch between lock and campaign outputs: "
                f"lock={lock_policy_id} outputs={verdict_policy_id}"
            ),
        )

    claim_eligible_verdict_raw = campaign_verdict.get("claim_eligible")
    claim_eligible_verdict = (
        bool(claim_eligible_verdict_raw)
        if claim_eligible_verdict_raw is not None
        else (verdict_policy_id in CLAIM_ENABLED_BASELINE_POLICY_IDS)
    )
    claim_eligible_digest_raw = campaign_digest.get("claim_eligible")
    if (
        claim_eligible_digest_raw is not None
        and bool(claim_eligible_digest_raw) != claim_eligible_verdict
    ):
        raise CampaignError(
            prereq_failure_code,
            (
                "claim_eligible mismatch between campaign_verdict and campaign_digest: "
                f"verdict={claim_eligible_verdict} digest={bool(claim_eligible_digest_raw)}"
            ),
        )

    if verdict_policy_id not in CLAIM_ENABLED_BASELINE_POLICY_IDS or not claim_eligible_verdict:
        raise CampaignError(
            "failed_claim_path_disabled",
            (
                f"{phase_label} requires claim-enabled baseline policy "
                f"({sorted(CLAIM_ENABLED_BASELINE_POLICY_IDS)}); "
                f"observed baseline_health_policy_id={verdict_policy_id} "
                f"claim_eligible={claim_eligible_verdict}"
            ),
        )
    return campaign_verdict


def _phase_robustness(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"
    stage1_rows_path = out_dir / "stage1_fast" / "rows.json"

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    prereq_1a = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    one_b_done = _assert_subiter_done_prereq(
        out_dir=out_dir,
        subiter_id="1B",
        manifest_hash=prereq_1a["manifest_hash"],
        analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
        failure_code="failed_prerequisite_mismatch_1B",
    )
    one_c_done = _assert_subiter_done_prereq(
        out_dir=out_dir,
        subiter_id="1C",
        manifest_hash=prereq_1a["manifest_hash"],
        analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
        failure_code="failed_prerequisite_mismatch_1C",
    )
    expected_bundle_hashes = _assert_lock_bundle_integrity(lock_payload)
    _assert_claim_path_enabled(
        reports_dir=reports_dir,
        lock_payload=lock_payload,
        prereq_failure_code="failed_prerequisite_mismatch_1C",
        phase_label="robustness",
    )

    if not stage1_rows_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            f"Missing prerequisite artifact: {stage1_rows_path}",
        )
    stage1_rows_payload = _load_required_json(
        stage1_rows_path,
        "failed_prerequisite_mismatch_1C",
        "stage1 rows payload",
    )
    stage1_rows = stage1_rows_payload.get("rows")
    if not isinstance(stage1_rows, list):
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            "stage1_fast/rows.json rows must be a list",
        )

    promotion_report_path = reports_dir / "promotion_report.json"
    campaign_digest_path = reports_dir / "campaign_digest.json"
    if not promotion_report_path.exists() or not campaign_digest_path.exists():
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            "Missing stage-run report artifacts required for 2A consistency checks",
        )
    promotion_report_payload = _load_required_json(
        promotion_report_path,
        "failed_prerequisite_mismatch_1C",
        "promotion report payload",
    )
    campaign_digest_payload = _load_required_json(
        campaign_digest_path,
        "failed_prerequisite_mismatch_1C",
        "campaign digest payload",
    )
    promotion_report_hash = _normalized_json_hash(promotion_report_payload)
    digest_promotion_hash = str(campaign_digest_payload.get("promotion_report_hash") or "")
    if digest_promotion_hash != promotion_report_hash:
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            (
                "campaign_digest promotion_report_hash mismatch against normalized promotion report hash: "
                f"digest={digest_promotion_hash} normalized={promotion_report_hash}"
            ),
        )
    row_plan_hash = str(one_c_done.get("row_plan_hash") or "")
    digest_row_plan_hash = str(campaign_digest_payload.get("row_plan_hash") or "")
    if row_plan_hash and digest_row_plan_hash and row_plan_hash != digest_row_plan_hash:
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            (
                "1C.done/campaign_digest row_plan_hash mismatch: "
                f"1C={row_plan_hash} digest={digest_row_plan_hash}"
            ),
        )
    digest_bundle_hashes = _bundle_hashes_view(campaign_digest_payload.get("bundle_hashes"))
    if digest_bundle_hashes != expected_bundle_hashes:
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            (
                "campaign_digest bundle_hashes mismatch vs lock manifest: "
                f"digest={digest_bundle_hashes} lock={expected_bundle_hashes}"
            ),
        )

    threshold_bundle = lock_payload.get("threshold_bundle") or {}
    threshold_bundle_path = threshold_bundle.get("bundle_path")
    if not isinstance(threshold_bundle_path, str) or not threshold_bundle_path:
        raise CampaignError(
            "failed_lock_bundle_integrity",
            "threshold_bundle.bundle_path missing in lock manifest",
        )
    threshold_payload = _load_required_json(
        Path(threshold_bundle_path),
        "failed_lock_bundle_integrity",
        "threshold bundle payload",
    )

    runtime_policy_ids = _runtime_policy_ids_from_lock(
        lock_payload=lock_payload,
        failure_code="failed_prerequisite_mismatch_1A",
    )
    pack_id_default = str(lock_payload.get("pack_id") or lock_payload.get("campaign_id") or "")
    envelope_hash = prereq_1a["envelope_hash"]
    lineage = prereq_1a["analysis_bundle_lineage_id"]

    tolerance_payload = lock_payload.get("tolerances") or {}
    identity_tolerances = tolerance_payload.get("identity_invariance")
    if not isinstance(identity_tolerances, dict):
        identity_tolerances = {}
    readback_band = threshold_payload.get("readback_invariance_band") or {}
    default_abs_tol = _to_float_or_default(readback_band.get("abs"), 0.0)
    default_rel_tol = _to_float_or_default(readback_band.get("rel"), 0.0)

    robustness_cfg = lock_payload.get("robustness") or {}
    if not isinstance(robustness_cfg, dict):
        robustness_cfg = {}
    identity_cfg = robustness_cfg.get("identity_invariance")
    if not isinstance(identity_cfg, dict):
        identity_cfg = {}
    identity_policy_id = str(
        identity_cfg.get("policy_id")
        or runtime_policy_ids.get("identity_invariance_policy_id")
        or IDENTITY_INVARIANCE_POLICY_ID_DEFAULT
    )
    warn_multiplier = _to_float_or_default(
        identity_cfg.get("warn_multiplier"),
        IDENTITY_WARN_MULTIPLIER_DEFAULT,
    )
    if warn_multiplier < 1.0:
        warn_multiplier = IDENTITY_WARN_MULTIPLIER_DEFAULT
    require_identity_metrics = bool(identity_cfg.get("required", True))
    missing_metric_policy_id = str(runtime_policy_ids.get("missing_metric_policy_id") or "")

    seed_robustness = threshold_payload.get("seed_robustness") or {}
    min_success_fraction = _to_float_or_default(seed_robustness.get("min_success_fraction"), 1.0)
    min_success_fraction = max(0.0, min(1.0, min_success_fraction))
    required_seed_count = int(seed_robustness.get("required_seed_count") or 1)
    if required_seed_count < 1:
        required_seed_count = 1
    sim_family = str(lock_payload.get("sim_family") or "").strip().lower()
    robustness_policy_id = str(
        robustness_cfg.get("policy_id")
        or (
            runtime_policy_ids.get("v19_robustness_policy_id")
            if sim_family == "v19"
            else runtime_policy_ids.get("robustness_policy_id")
        )
        or runtime_policy_ids.get("robustness_policy_id")
        or ROBUSTNESS_POLICY_ID_DEFAULT
    )
    core_gate_rule = "readback_guard_pass == true && operator_shift_flag == false"
    bundle_hashes = _bundle_hashes_view(expected_bundle_hashes)

    row_records: list[dict[str, Any]] = []
    for row in stage1_rows:
        row_id = str(row.get("row_id") or "")
        row_result_path_raw = row.get("row_result_path")
        row_spec_lock_path_raw = row.get("row_spec_lock_path")
        if not row_id:
            raise CampaignError(
                "failed_robustness_matrix_generation",
                "stage1 row is missing row_id",
            )
        if not isinstance(row_result_path_raw, str) or not row_result_path_raw:
            raise CampaignError(
                "failed_robustness_matrix_generation",
                f"stage1 row {row_id} missing row_result_path",
            )
        if not isinstance(row_spec_lock_path_raw, str) or not row_spec_lock_path_raw:
            raise CampaignError(
                "failed_robustness_matrix_generation",
                f"stage1 row {row_id} missing row_spec_lock_path",
            )
        row_result_path = Path(row_result_path_raw)
        row_spec_lock_path = Path(row_spec_lock_path_raw)
        row_result = _load_required_json(
            row_result_path,
            "failed_robustness_matrix_generation",
            f"row_result {row_id}",
        )
        row_spec_lock = _load_required_json(
            row_spec_lock_path,
            "failed_robustness_matrix_generation",
            f"row_spec.lock {row_id}",
        )
        record_pack_id = str(
            row_result.get("pack_id")
            or row_spec_lock.get("pack_id")
            or pack_id_default
        )
        metrics = row_result.get("metrics")
        if not isinstance(metrics, dict):
            raise CampaignError(
                "failed_robustness_matrix_generation",
                f"row_result metrics must be object for row {row_id}",
            )
        record = {
            "row_id": row_id,
            "row_kind": str(row_result.get("row_kind") or row.get("row_kind") or ""),
            "seed": int(row_result.get("seed") if row_result.get("seed") is not None else row.get("seed")),
            "pack_id": record_pack_id,
            "envelope_hash": str(row_result.get("envelope_hash") or envelope_hash),
            "analysis_bundle_lineage_id": str(
                row_result.get("analysis_bundle_lineage_id") or lineage
            ),
            "metrics": metrics,
            "row_result_path": str(row_result_path.resolve()),
            "row_spec_lock_path": str(row_spec_lock_path.resolve()),
            "runtime_provenance": (
                row_result.get("runtime_provenance")
                if isinstance(row_result.get("runtime_provenance"), dict)
                else {}
            ),
            "effective_knobs": row_spec_lock.get("effective_knobs") or {},
            "row_spec": row_spec_lock.get("row_spec") or {},
        }
        row_records.append(record)

    baseline_by_key: dict[tuple[str, int, str, str], list[dict[str, Any]]] = {}
    for record in row_records:
        if record["row_kind"] != "baseline":
            continue
        key = (
            record["pack_id"],
            int(record["seed"]),
            record["envelope_hash"],
            record["analysis_bundle_lineage_id"],
        )
        baseline_by_key.setdefault(key, []).append(record)
    baseline_selected: dict[tuple[str, int, str, str], dict[str, Any]] = {}
    baseline_tie_breaks: list[dict[str, Any]] = []
    for key, candidates in baseline_by_key.items():
        ordered = sorted(candidates, key=lambda item: str(item["row_id"]))
        baseline_selected[key] = ordered[0]
        if len(ordered) > 1:
            baseline_tie_breaks.append(
                {
                    "key": {
                        "pack_id": key[0],
                        "seed": key[1],
                        "envelope_hash": key[2],
                        "analysis_bundle_lineage_id": key[3],
                    },
                    "rule": "lowest_row_id",
                    "candidates": [str(item["row_id"]) for item in ordered],
                    "selected_row_id": str(ordered[0]["row_id"]),
                }
            )

    row_records_sorted = sorted(
        row_records,
        key=lambda item: (int(item["seed"]), str(item["row_kind"]), str(item["row_id"])),
    )
    seed_matrix_rows: list[dict[str, Any]] = []
    missing_baseline_rows: list[dict[str, Any]] = []
    for record in row_records_sorted:
        key = (
            record["pack_id"],
            int(record["seed"]),
            record["envelope_hash"],
            record["analysis_bundle_lineage_id"],
        )
        baseline_record = baseline_selected.get(key)
        baseline_row_id = str(baseline_record["row_id"]) if baseline_record else None
        metrics = record["metrics"]
        baseline_metrics = baseline_record["metrics"] if baseline_record else {}
        delta_p2r_tail = None
        if baseline_record is not None:
            delta_p2r_tail = _to_float_or_default(metrics.get("p2r_tail_over_init"), 0.0) - _to_float_or_default(
                baseline_metrics.get("p2r_tail_over_init"), 0.0
            )

        v19_bucket_valve = _evaluate_v19_row_validity(
            metrics=metrics,
            runtime_provenance=record.get("runtime_provenance") or {},
            threshold_payload=threshold_payload,
            sim_script_fallback=str((lock_payload.get("envelope") or {}).get("sim_script") or ""),
            runtime_policy_ids=runtime_policy_ids,
        )
        if bool(v19_bucket_valve.get("active")) and list(v19_bucket_valve.get("allowlist_errors") or []):
            raise CampaignError(
                "failed_claim_gate_allowlist",
                (
                    f"row_id={record['row_id']} has disallowed claim-fail inputs: "
                    + "; ".join(str(item) for item in (v19_bucket_valve.get("allowlist_errors") or []))
                ),
            )
        readback_guard_pass = bool(metrics.get("readback_guard_pass"))
        operator_shift_flag = bool(metrics.get("operator_shift_flag"))
        core_pass = readback_guard_pass and (not operator_shift_flag)
        if record["row_kind"] == "baseline":
            core_pass = True
        row_claim_eligible = bool(core_pass and bool(v19_bucket_valve.get("claim_eligible", True)))

        identity_metric_breakdown: list[dict[str, Any]] = []
        identity_missing_metrics: list[str] = []
        identity_failed_metrics: list[str] = []
        identity_warn_metrics: list[str] = []
        identity_status = "not_applicable"
        if record["row_kind"] != "baseline" and baseline_record is not None:
            identity_status = "pass"
            for metric_name in IDENTITY_INVARIANCE_METRICS:
                observed_raw = metrics.get(metric_name)
                baseline_raw = baseline_metrics.get(metric_name)
                if observed_raw is None or baseline_raw is None:
                    identity_missing_metrics.append(metric_name)
                    identity_metric_breakdown.append(
                        {
                            "metric": metric_name,
                            "status": "missing",
                            "expected": baseline_raw,
                            "observed": observed_raw,
                        }
                    )
                    continue
                observed = _to_float_or_default(observed_raw, float("nan"))
                expected = _to_float_or_default(baseline_raw, float("nan"))
                tol_cfg = identity_tolerances.get(metric_name) or {}
                abs_tol = _to_float_or_default(tol_cfg.get("abs"), default_abs_tol)
                rel_tol = _to_float_or_default(tol_cfg.get("rel"), default_rel_tol)
                allowed = abs_tol + rel_tol * abs(expected)
                delta = abs(observed - expected)
                warn_allowed = warn_multiplier * allowed
                metric_status = "pass"
                if delta > warn_allowed:
                    metric_status = "fail"
                    identity_failed_metrics.append(metric_name)
                elif delta > allowed:
                    metric_status = "warn"
                    identity_warn_metrics.append(metric_name)
                identity_metric_breakdown.append(
                    {
                        "metric": metric_name,
                        "status": metric_status,
                        "expected": expected,
                        "observed": observed,
                        "delta": delta,
                        "allowed_delta": allowed,
                        "warn_delta": warn_allowed,
                        "abs_tol": abs_tol,
                        "rel_tol": rel_tol,
                    }
                )
            if identity_failed_metrics:
                identity_status = "fail"
            elif identity_warn_metrics:
                identity_status = "warn"
            if identity_missing_metrics:
                if require_identity_metrics:
                    identity_status = "fail"
                elif identity_status == "pass":
                    identity_status = "warn"

        row_status = "pass"
        status_reason_code = None
        if baseline_record is None:
            row_status = "missing_baseline"
            status_reason_code = "missing_seed_baseline"
            missing_baseline_rows.append(
                {
                    "row_id": record["row_id"],
                    "seed": record["seed"],
                    "pack_id": record["pack_id"],
                }
            )
        elif record["row_kind"] != "baseline":
            if not core_pass:
                row_status = "fail"
                status_reason_code = "robustness_core_gate_fail"
            if identity_status == "fail":
                row_status = "fail"
                status_reason_code = "identity_invariance_fail"
            if str(v19_bucket_valve.get("validity_level") or "") == "invalid":
                row_status = "fail"
                status_reason_code = str(v19_bucket_valve.get("reason_code") or "v19_bucket_a_invalid")

        identity_detail = {
            "policy_id": identity_policy_id,
            "missing_metric_policy_id": missing_metric_policy_id,
            "required": require_identity_metrics,
            "missing_metrics": identity_missing_metrics,
            "failed_metrics": identity_failed_metrics,
            "warn_metrics": identity_warn_metrics,
            "metric_breakdown": identity_metric_breakdown,
        }
        matrix_row_id = sha256_json(
            {
                "row_id": record["row_id"],
                "seed": int(record["seed"]),
                "pack_id": record["pack_id"],
                "baseline_row_id": baseline_row_id,
            }
        )
        row_out = {
            "matrix_row_id": matrix_row_id,
            "row_id": record["row_id"],
            "row_kind": record["row_kind"],
            "seed": record["seed"],
            "pack_id": record["pack_id"],
            "baseline_row_id": baseline_row_id,
            "status": row_status,
            "status_reason_code": status_reason_code,
            "Delta_p2r_tail": delta_p2r_tail,
            "t_cross_p2r": metrics.get("t_cross_p2r"),
            "slope_tail_div_over_J": metrics.get("slope_tail_div_over_J"),
            "readback_guard_pass": readback_guard_pass,
            "operator_shift_flag": operator_shift_flag,
            "core_gate_pass": core_pass,
            "core_gate_rule": core_gate_rule,
            "validity_level": str(v19_bucket_valve.get("validity_level") or "valid"),
            "validity_reason_code": str(v19_bucket_valve.get("reason_code") or "pass"),
            "claim_eligible": row_claim_eligible,
            "fallback_triggered": bool(v19_bucket_valve.get("fallback_triggered", False)),
            "v19_bucket_valve": v19_bucket_valve if bool(v19_bucket_valve.get("active")) else None,
            "identity_invariance_status": identity_status,
            "identity_invariance_detail": identity_detail,
            "row_result_path": record["row_result_path"],
            "row_spec_lock_path": record["row_spec_lock_path"],
            "effective_knobs": record["effective_knobs"],
            "row_spec": record["row_spec"],
            "baseline_selection_rule": "row_kind==baseline && pack_id/envelope_hash/analysis_bundle_lineage_id/seed match, tie-break=lowest_row_id",
        }
        seed_matrix_rows.append(row_out)

    csv_fieldnames = [
        "matrix_row_id",
        "row_id",
        "row_kind",
        "seed",
        "pack_id",
        "baseline_row_id",
        "status",
        "status_reason_code",
        "Delta_p2r_tail",
        "t_cross_p2r",
        "slope_tail_div_over_J",
        "readback_guard_pass",
        "operator_shift_flag",
        "core_gate_pass",
        "validity_level",
        "validity_reason_code",
        "claim_eligible",
        "fallback_triggered",
        "identity_invariance_status",
        "identity_failed_metrics",
        "identity_warn_metrics",
        "identity_missing_metrics",
    ]
    matrix_csv_rows: list[dict[str, Any]] = []
    for row in seed_matrix_rows:
        identity_detail = row["identity_invariance_detail"]
        matrix_csv_rows.append(
            {
                "matrix_row_id": row["matrix_row_id"],
                "row_id": row["row_id"],
                "row_kind": row["row_kind"],
                "seed": row["seed"],
                "pack_id": row["pack_id"],
                "baseline_row_id": row["baseline_row_id"] or "",
                "status": row["status"],
                "status_reason_code": row["status_reason_code"] or "",
                "Delta_p2r_tail": row["Delta_p2r_tail"],
                "t_cross_p2r": row["t_cross_p2r"],
                "slope_tail_div_over_J": row["slope_tail_div_over_J"],
                "readback_guard_pass": row["readback_guard_pass"],
                "operator_shift_flag": row["operator_shift_flag"],
                "core_gate_pass": row["core_gate_pass"],
                "validity_level": row["validity_level"],
                "validity_reason_code": row["validity_reason_code"],
                "claim_eligible": row["claim_eligible"],
                "fallback_triggered": row["fallback_triggered"],
                "identity_invariance_status": row["identity_invariance_status"],
                "identity_failed_metrics": ";".join(identity_detail["failed_metrics"]),
                "identity_warn_metrics": ";".join(identity_detail["warn_metrics"]),
                "identity_missing_metrics": ";".join(identity_detail["missing_metrics"]),
            }
        )
    matrix_csv_path = reports_dir / "2A.seed_matrix.csv"
    matrix_csv_path.parent.mkdir(parents=True, exist_ok=True)
    with matrix_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fieldnames)
        writer.writeheader()
        for row in matrix_csv_rows:
            writer.writerow(row)
    # Back-compat mirror path from section-4 draft naming.
    (reports_dir / "seed_matrix.csv").write_text(matrix_csv_path.read_text(encoding="utf-8"), encoding="utf-8")

    matrix_json_payload = {
        "schema_id": "p18_seed_matrix_v1",
        "subiter_id": "2A",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "row_plan_hash": row_plan_hash or digest_row_plan_hash,
        "promotion_report_hash": promotion_report_hash,
        "pack_id_default": pack_id_default,
        "bundle_hashes": bundle_hashes,
        "robustness_policy_id": robustness_policy_id,
        "robustness_core_gate": {
            "rule_id": "p18_robustness_core_gate_v1",
            "rule": core_gate_rule,
        },
        "identity_invariance_policy_id": identity_policy_id,
        "missing_metric_policy_id": missing_metric_policy_id,
        "baseline_selection": {
            "rule_id": "p18_seed_baseline_selection_v1",
            "rule": "row_kind==baseline && pack_id/envelope_hash/analysis_bundle_lineage_id/seed match, tie-break=lowest_row_id",
            "tie_breaks": baseline_tie_breaks,
        },
        "rows": seed_matrix_rows,
    }
    write_json(reports_dir / "2A.seed_matrix.json", matrix_json_payload)

    sweep_rows = [row for row in seed_matrix_rows if row["row_kind"] != "baseline"]
    n_total = len(sweep_rows)
    n_required = min(required_seed_count, n_total) if n_total > 0 else 0
    if n_total > 0 and n_required < 1:
        n_required = 1
    k_required = int(math.ceil(min_success_fraction * n_required)) if n_required > 0 else 0
    n_pass = sum(1 for row in sweep_rows if row["status"] == "pass")
    n_fail = sum(1 for row in sweep_rows if row["status"] == "fail")
    n_missing_baseline = sum(1 for row in sweep_rows if row["status"] == "missing_baseline")
    failing_pairs = [
        {
            "matrix_row_id": row["matrix_row_id"],
            "row_id": row["row_id"],
            "seed": row["seed"],
            "status": row["status"],
            "status_reason_code": row["status_reason_code"],
            "validity_level": row["validity_level"],
            "validity_reason_code": row["validity_reason_code"],
            "identity_invariance_status": row["identity_invariance_status"],
        }
        for row in sweep_rows
        if row["status"] != "pass"
    ]
    row_summaries = [
        {
            "matrix_row_id": row["matrix_row_id"],
            "row_id": row["row_id"],
            "seed": row["seed"],
            "baseline_row_id": row["baseline_row_id"],
            "status": row["status"],
            "Delta_p2r_tail": row["Delta_p2r_tail"],
            "t_cross_p2r": row["t_cross_p2r"],
            "slope_tail_div_over_J": row["slope_tail_div_over_J"],
            "validity_level": row["validity_level"],
            "validity_reason_code": row["validity_reason_code"],
            "claim_eligible": row["claim_eligible"],
            "fallback_triggered": row["fallback_triggered"],
            "identity_invariance_status": row["identity_invariance_status"],
        }
        for row in sweep_rows
    ]
    validity_histogram = dict(sorted(Counter(str(row.get("validity_level") or "") for row in sweep_rows).items()))
    warning_rows = [
        {
            "row_id": row["row_id"],
            "seed": row["seed"],
            "validity_reason_code": row["validity_reason_code"],
        }
        for row in sweep_rows
        if str(row.get("validity_level") or "") == "warning"
    ]
    pass_rate_ok = (n_pass >= k_required)

    verdict_status = "pass"
    failure_code = None
    if n_missing_baseline > 0:
        verdict_status = "fail"
        failure_code = "failed_missing_seed_baseline"
    elif not pass_rate_ok:
        verdict_status = "fail"
        failure_code = "failed_robustness_pass_rate"

    robustness_verdict_payload = {
        "schema_id": "p18_robustness_verdict_v1",
        "subiter_id": "2A",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "row_plan_hash": row_plan_hash or digest_row_plan_hash,
        "promotion_report_hash": promotion_report_hash,
        "pack_id_default": pack_id_default,
        "bundle_hashes": bundle_hashes,
        "status": verdict_status,
        "failure_code": failure_code,
        "seed_matrix_path": "reports/2A.seed_matrix.csv",
        "seed_matrix_json_path": "reports/2A.seed_matrix.json",
        "robustness_policy_id": robustness_policy_id,
        "robustness_core_gate": {
            "rule_id": "p18_robustness_core_gate_v1",
            "rule": core_gate_rule,
            "pass_requires": {
                "readback_guard_pass": True,
                "operator_shift_flag": False,
            },
        },
        "identity_invariance_policy_id": identity_policy_id,
        "seed_robustness_policy": {
            "min_success_fraction": min_success_fraction,
            "required_seed_count": required_seed_count,
            "n_required": n_required,
            "k_required": k_required,
        },
        "counts": {
            "n_total": n_total,
            "n_pass": n_pass,
            "n_fail": n_fail,
            "n_missing_baseline": n_missing_baseline,
        },
        "validity_histogram": validity_histogram,
        "warning_rows": warning_rows,
        "claim_eligible": bool(verdict_status == "pass" and not warning_rows),
        "failing_row_seed_pairs": failing_pairs,
        "row_summaries": row_summaries,
        "missing_baseline_pairs": missing_baseline_rows,
        "baseline_selection_tie_breaks": baseline_tie_breaks,
        "taxonomy_histogram": {},
    }
    write_json(reports_dir / "2A.robustness_verdict.json", robustness_verdict_payload)
    write_json(reports_dir / "robustness_report.json", robustness_verdict_payload)

    evidence_payload = {
        "schema_id": "p18_iter2a_evidence_v1",
        "subiter_id": "2A",
        "status": verdict_status,
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "row_plan_hash": row_plan_hash or digest_row_plan_hash,
        "promotion_report_hash": promotion_report_hash,
        "artifacts": {
            "seed_matrix_csv": str(matrix_csv_path),
            "seed_matrix_json": str(reports_dir / "2A.seed_matrix.json"),
            "robustness_verdict": str(reports_dir / "2A.robustness_verdict.json"),
        },
        "counts": robustness_verdict_payload["counts"],
        "failure_code": failure_code,
    }
    write_json(reports_dir / "2A.evidence.json", evidence_payload)

    if failure_code is not None:
        raise CampaignError(
            failure_code,
            (
                f"2A robustness gate failed: failure_code={failure_code} "
                f"n_total={n_total} n_pass={n_pass} n_fail={n_fail} "
                f"n_missing_baseline={n_missing_baseline} k_required={k_required}"
            ),
        )

    done_payload = {
        "subiter_id": "2A",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "counts": robustness_verdict_payload["counts"],
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
    }
    done_path = reports_dir / "2A.done.json"
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id="2A")

    return {
        "command": "run_p18_campaign",
        "phase": "robustness",
        "campaign_id": str(lock_payload.get("campaign_id")),
        "seed_matrix_path": str(matrix_csv_path),
        "robustness_verdict_path": str(reports_dir / "2A.robustness_verdict.json"),
        "done_path": str(done_path),
        "manifest_hash": prereq_1a["manifest_hash"],
    }


def _phase_taxonomy_explore(
    args: argparse.Namespace,
    *,
    lock_payload: dict[str, Any],
    prereq_1a: dict[str, str],
    expected_bundle_hashes: dict[str, str],
) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"

    for subiter in ("1B", "1C", "2C1"):
        _assert_subiter_done_prereq(
            out_dir=out_dir,
            subiter_id=subiter,
            manifest_hash=prereq_1a["manifest_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            failure_code="failed_prerequisite_mismatch_2B",
        )

    required_artifacts = {
        "scalar_series": reports_dir / "2C1.scalar_series.json",
        "analysis_bundle_resolved": reports_dir / "2C1.analysis_bundle_resolved.json",
        "campaign_verdict": reports_dir / "campaign_verdict.json",
        "campaign_digest": reports_dir / "campaign_digest.json",
        "stage1_rows": out_dir / "stage1_fast" / "rows.json",
    }
    optional_artifacts = {
        "operator_verdict": reports_dir / "2D1.operator_regime_verdict.json",
        "promotion_report": reports_dir / "promotion_report.json",
    }
    for label, path in required_artifacts.items():
        if not path.exists():
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                f"Missing required explore-taxonomy artifact '{label}': {path}",
            )

    scalar_series = _load_required_json(
        required_artifacts["scalar_series"],
        "failed_prerequisite_mismatch_2B",
        "2C1 scalar series payload",
    )
    analysis_bundle_resolved = _load_required_json(
        required_artifacts["analysis_bundle_resolved"],
        "failed_prerequisite_mismatch_2B",
        "2C1 analysis bundle resolved payload",
    )
    campaign_verdict = _load_required_json(
        required_artifacts["campaign_verdict"],
        "failed_prerequisite_mismatch_2B",
        "campaign verdict payload",
    )
    campaign_digest = _load_required_json(
        required_artifacts["campaign_digest"],
        "failed_prerequisite_mismatch_2B",
        "campaign digest payload",
    )
    stage1_rows_payload = _load_required_json(
        required_artifacts["stage1_rows"],
        "failed_prerequisite_mismatch_2B",
        "stage1 rows payload",
    )
    operator_verdict: dict[str, Any] | None = None
    if optional_artifacts["operator_verdict"].exists():
        operator_verdict = _load_required_json(
            optional_artifacts["operator_verdict"],
            "failed_prerequisite_mismatch_2B",
            "2D1 operator verdict payload",
        )
    promotion_report: dict[str, Any] | None = None
    if optional_artifacts["promotion_report"].exists():
        promotion_report = _load_required_json(
            optional_artifacts["promotion_report"],
            "failed_prerequisite_mismatch_2B",
            "promotion report payload",
        )

    for name, payload in (
        ("2C1.scalar_series.json", scalar_series),
        ("2C1.analysis_bundle_resolved.json", analysis_bundle_resolved),
        ("campaign_verdict.json", campaign_verdict),
        ("campaign_digest.json", campaign_digest),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash and payload_manifest_hash != prereq_1a["manifest_hash"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                f"{name} manifest_hash mismatch: expected={prereq_1a['manifest_hash']} observed={payload_manifest_hash}",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage and payload_lineage != prereq_1a["analysis_bundle_lineage_id"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                f"{name} analysis_bundle_lineage_id mismatch: expected={prereq_1a['analysis_bundle_lineage_id']} observed={payload_lineage}",
            )

    taxonomy_cfg = lock_payload.get("taxonomy") or {}
    if not isinstance(taxonomy_cfg, dict):
        taxonomy_cfg = {}
    taxonomy_policy_id = str(
        taxonomy_cfg.get("exploration_policy_id")
        or taxonomy_cfg.get("policy_id")
        or TAXONOMY_POLICY_ID_EXPLORATION_DEFAULT
    )
    policy_path, taxonomy_policy = _resolve_manifest_by_schema_id(
        schema_id=taxonomy_policy_id,
        search_roots=[
            Path("experiments/scripts/manifests"),
            args.manifest.resolve().parent,
        ],
    )
    label_precedence = taxonomy_policy.get("label_precedence_order")
    if not isinstance(label_precedence, list) or not label_precedence:
        raise CampaignError(
            "failed_taxonomy_policy_invalid",
            f"{policy_path}: label_precedence_order must be a non-empty list",
        )
    labels_cfg = taxonomy_policy.get("labels")
    if not isinstance(labels_cfg, dict):
        raise CampaignError(
            "failed_taxonomy_policy_invalid",
            f"{policy_path}: labels must be an object",
        )
    missing_labels = [label for label in label_precedence if label not in labels_cfg]
    if missing_labels:
        raise CampaignError(
            "failed_taxonomy_policy_invalid",
            f"{policy_path}: labels missing definitions for {', '.join(missing_labels)}",
        )
    enforce_unique_true = bool(taxonomy_policy.get("enforce_unique_true_label", True))
    required_evidence_keys_global = taxonomy_policy.get("required_evidence_keys") or []
    if not isinstance(required_evidence_keys_global, list):
        required_evidence_keys_global = []

    scalar_rows = scalar_series.get("rows")
    stage1_rows = stage1_rows_payload.get("rows")
    if not isinstance(scalar_rows, list) or not isinstance(stage1_rows, list):
        raise CampaignError(
            "failed_prerequisite_mismatch_2B",
            "Explore taxonomy inputs must expose list rows in scalar series and stage1 rows",
        )

    stage1_by_row_id = {str(item.get("row_id")): item for item in stage1_rows if isinstance(item, dict)}
    stage1_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(stage1_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in stage1_index_by_row:
                stage1_index_by_row[row_id] = idx

    scalar_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(scalar_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in scalar_index_by_row:
                scalar_index_by_row[row_id] = idx

    operator_rows: list[dict[str, Any]] = []
    if isinstance(operator_verdict, dict):
        maybe_rows = operator_verdict.get("rows")
        if isinstance(maybe_rows, list):
            operator_rows = [row for row in maybe_rows if isinstance(row, dict)]
    operator_by_row_id = {str(item.get("row_id")): item for item in operator_rows}
    operator_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(operator_rows):
        row_id = str(item.get("row_id") or "")
        if row_id and row_id not in operator_index_by_row:
            operator_index_by_row[row_id] = idx

    baseline_metrics_by_seed: dict[int, dict[str, Any]] = {}
    for item in stage1_rows:
        if not isinstance(item, dict):
            continue
        if str(item.get("row_kind") or "") != "baseline":
            continue
        seed_value = int(item.get("seed") or 0)
        metrics = item.get("metrics")
        if isinstance(metrics, dict):
            baseline_metrics_by_seed[seed_value] = metrics

    ranked_index_by_row: dict[str, int] = {}
    if isinstance(promotion_report, dict):
        ranked_rows = promotion_report.get("ranked_rows")
        if isinstance(ranked_rows, list):
            for idx, item in enumerate(ranked_rows):
                if isinstance(item, dict):
                    row_id = str(item.get("row_id") or "")
                    if row_id and row_id not in ranked_index_by_row:
                        ranked_index_by_row[row_id] = idx

    baseline_health_status = str(campaign_verdict.get("baseline_health_status") or "")
    baseline_health_policy_id = str(
        campaign_verdict.get("baseline_health_policy_id")
        or campaign_digest.get("baseline_health_policy_id")
        or BASELINE_HEALTH_POLICY_ID_CLAIM
    )
    row_plan_hash_effective = str(
        campaign_digest.get("row_plan_hash")
        or campaign_verdict.get("row_plan_hash")
        or ""
    )
    promotion_report_hash = _normalized_json_hash(promotion_report) if isinstance(promotion_report, dict) else ""
    bundle_hashes = _bundle_hashes_view(expected_bundle_hashes)
    artifact_payload_by_key: dict[str, Any] = {
        "scalar_series_path": scalar_series,
        "analysis_bundle_resolved_path": analysis_bundle_resolved,
        "campaign_verdict_path": campaign_verdict,
        "stage1_rows_path": stage1_rows_payload,
    }
    if isinstance(operator_verdict, dict):
        artifact_payload_by_key["operator_verdict_path"] = operator_verdict
    if isinstance(promotion_report, dict):
        artifact_payload_by_key["promotion_report_path"] = promotion_report

    taxonomy_rows: list[dict[str, Any]] = []
    histogram_counter: Counter[str] = Counter()
    required_numeric_metrics = (
        "R_tail_over_init",
        "p2r_tail_over_init",
        "J_clamp_hit_fraction",
        "dt_adv_fallback_fraction",
        "slope_tail_div_over_J",
    )
    for scalar_row in sorted(
        [item for item in scalar_rows if isinstance(item, dict)],
        key=lambda item: (int(item.get("seed", 0)), str(item.get("row_kind", "")), str(item.get("row_id", ""))),
    ):
        row_id = str(scalar_row.get("row_id") or "")
        if not row_id:
            raise CampaignError("failed_taxonomy_unclassified", "Explore taxonomy row missing row_id")
        row_kind = str(scalar_row.get("row_kind") or "")
        seed_value = int(scalar_row.get("seed") or 0)
        stage1_row = stage1_by_row_id.get(row_id)

        row_result_path_raw = str(scalar_row.get("row_result_path") or "")
        if not row_result_path_raw:
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} missing row_result_path in scalar series",
            )
        row_result_abs = Path(row_result_path_raw).resolve()
        if not row_result_abs.exists():
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} row_result_path not found: {row_result_abs}",
            )
        row_result_payload = _load_required_json(
            row_result_abs,
            "failed_taxonomy_missing_evidence",
            f"row_result payload {row_id}",
        )
        row_metrics = row_result_payload.get("metrics")
        if not isinstance(row_metrics, dict):
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} row_result.metrics must be an object",
            )

        missing_metrics: list[str] = []
        for metric_name in required_numeric_metrics:
            metric_value = row_metrics.get(metric_name)
            if not _is_finite_number(metric_value):
                missing_metrics.append(metric_name)
        if not isinstance(row_metrics.get("readback_guard_pass"), bool):
            missing_metrics.append("readback_guard_pass")
        missing_metrics = sorted(set(missing_metrics))

        operator_row = operator_by_row_id.get(row_id)
        operator_input_available = operator_row is not None
        operator_status = str((operator_row or {}).get("operator_regime_status") or "not_available")
        operator_shift = bool((operator_row or {}).get("operator_regime_shift_flag", False))
        if not operator_input_available:
            operator_shift = False

        stage1_status = str((stage1_row or {}).get("status") or "")
        signal_execution_failed = stage1_status not in {"ok", ""}
        signal_missing_metrics = bool(missing_metrics) or operator_status == "missing_metrics"
        signal_operator_shifted = operator_shift
        signal_baseline_unhealthy = baseline_health_status != "pass"

        baseline_metrics = baseline_metrics_by_seed.get(seed_value) or {}
        r_tail = float(row_metrics.get("R_tail_over_init") or 0.0) if _is_finite_number(row_metrics.get("R_tail_over_init")) else None
        clamp_tail = (
            float(row_metrics.get("J_clamp_hit_fraction"))
            if _is_finite_number(row_metrics.get("J_clamp_hit_fraction"))
            else None
        )
        dt_fallback_tail = (
            float(row_metrics.get("dt_adv_fallback_fraction"))
            if _is_finite_number(row_metrics.get("dt_adv_fallback_fraction"))
            else None
        )
        baseline_r_tail = (
            float(baseline_metrics.get("R_tail_over_init"))
            if _is_finite_number(baseline_metrics.get("R_tail_over_init"))
            else None
        )
        baseline_clamp_tail = (
            float(baseline_metrics.get("J_clamp_hit_fraction"))
            if _is_finite_number(baseline_metrics.get("J_clamp_hit_fraction"))
            else None
        )
        baseline_dt_fallback_tail = (
            float(baseline_metrics.get("dt_adv_fallback_fraction"))
            if _is_finite_number(baseline_metrics.get("dt_adv_fallback_fraction"))
            else None
        )
        signal_mechanistically_interesting = bool(
            row_kind == "sweep"
            and not signal_execution_failed
            and not signal_missing_metrics
            and not signal_operator_shifted
            and r_tail is not None
            and baseline_r_tail is not None
            and clamp_tail is not None
            and baseline_clamp_tail is not None
            and dt_fallback_tail is not None
            and baseline_dt_fallback_tail is not None
            and r_tail > (baseline_r_tail + 0.01)
            and clamp_tail <= (baseline_clamp_tail + 0.01)
            and dt_fallback_tail <= (baseline_dt_fallback_tail + 0.01)
        )
        signal_stable_observed = bool(
            not signal_execution_failed
            and not signal_missing_metrics
            and not signal_operator_shifted
            and not signal_baseline_unhealthy
            and not signal_mechanistically_interesting
        )
        signals = {
            "signal_explore_execution_failed": signal_execution_failed,
            "signal_explore_missing_metrics": signal_missing_metrics,
            "signal_explore_operator_regime_shifted": signal_operator_shifted,
            "signal_explore_baseline_unhealthy": signal_baseline_unhealthy,
            "signal_explore_mechanistically_interesting": signal_mechanistically_interesting,
            "signal_explore_stable_observed": signal_stable_observed,
        }

        true_labels: list[str] = []
        for label in label_precedence:
            rule = labels_cfg.get(label)
            if not isinstance(rule, dict):
                raise CampaignError(
                    "failed_taxonomy_policy_invalid",
                    f"{policy_path}: label {label} definition must be object",
                )
            if _taxonomy_rule_matches(rule=rule, signals=signals):
                true_labels.append(label)
        if not true_labels:
            raise CampaignError(
                "failed_taxonomy_unclassified",
                f"row={row_id} produced no exploration taxonomy label; signals={signals}",
            )
        if enforce_unique_true and len(true_labels) > 1:
            raise CampaignError(
                "failed_taxonomy_non_unique",
                f"row={row_id} produced multiple exploration taxonomy labels: {', '.join(true_labels)}",
            )
        taxonomy_label = true_labels[0]
        label_rule = labels_cfg[taxonomy_label]

        evidence_paths: dict[str, str] = {
            "row_result_path": _path_to_relpath_str(row_result_abs, root=out_dir),
            "scalar_series_path": _path_to_relpath_str(required_artifacts["scalar_series"], root=out_dir),
            "analysis_bundle_resolved_path": _path_to_relpath_str(required_artifacts["analysis_bundle_resolved"], root=out_dir),
            "campaign_verdict_path": _path_to_relpath_str(required_artifacts["campaign_verdict"], root=out_dir),
            "stage1_rows_path": _path_to_relpath_str(required_artifacts["stage1_rows"], root=out_dir),
        }
        if operator_input_available:
            evidence_paths["operator_verdict_path"] = _path_to_relpath_str(
                optional_artifacts["operator_verdict"],
                root=out_dir,
            )
        if isinstance(promotion_report, dict):
            evidence_paths["promotion_report_path"] = _path_to_relpath_str(
                optional_artifacts["promotion_report"],
                root=out_dir,
            )
        evidence_pointers: dict[str, str] = {
            "row_result_path": "/metrics",
            "scalar_series_path": (
                f"/rows/{scalar_index_by_row[row_id]}" if row_id in scalar_index_by_row else "/rows"
            ),
            "analysis_bundle_resolved_path": "/schema_id",
            "campaign_verdict_path": "/baseline_health_status",
            "stage1_rows_path": (
                f"/rows/{stage1_index_by_row[row_id]}" if row_id in stage1_index_by_row else "/rows"
            ),
        }
        if operator_input_available:
            evidence_pointers["operator_verdict_path"] = (
                f"/rows/{operator_index_by_row[row_id]}" if row_id in operator_index_by_row else "/rows"
            )
        if isinstance(promotion_report, dict):
            evidence_pointers["promotion_report_path"] = (
                f"/ranked_rows/{ranked_index_by_row[row_id]}" if row_id in ranked_index_by_row else "/schema_id"
            )

        required_evidence_keys = list(required_evidence_keys_global)
        label_required = label_rule.get("required_evidence_keys")
        if isinstance(label_required, list):
            required_evidence_keys.extend(str(item) for item in label_required)
        for evidence_key in sorted(set(required_evidence_keys)):
            value = evidence_paths.get(evidence_key)
            if not isinstance(value, str) or not value:
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    f"row={row_id} missing required evidence pointer key={evidence_key}",
                )
            resolved_path = _resolve_campaign_relative_path(out_dir=out_dir, value=value)
            if not resolved_path.exists():
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    f"row={row_id} evidence path not found key={evidence_key} path={value}",
                )
            pointer = evidence_pointers.get(evidence_key)
            if not isinstance(pointer, str):
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    f"row={row_id} missing evidence pointer for key={evidence_key}",
                )
            payload_for_key = (
                row_result_payload if evidence_key == "row_result_path" else artifact_payload_by_key.get(evidence_key)
            )
            found, _ = _resolve_json_pointer(payload_for_key, pointer)
            if not found:
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    (
                        f"row={row_id} evidence pointer unresolved "
                        f"key={evidence_key} pointer={pointer}"
                    ),
                )

        primary_evidence_key = str(label_rule.get("primary_evidence_key") or "row_result_path")
        primary_evidence_path = evidence_paths.get(primary_evidence_key)
        if not isinstance(primary_evidence_path, str) or not primary_evidence_path:
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                (
                    f"row={row_id} primary evidence key '{primary_evidence_key}' "
                    "is missing from evidence_paths"
                ),
            )
        primary_evidence_pointer = evidence_pointers.get(primary_evidence_key)
        if not isinstance(primary_evidence_pointer, str):
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} primary evidence pointer missing for key={primary_evidence_key}",
            )
        primary_payload = (
            row_result_payload
            if primary_evidence_key == "row_result_path"
            else artifact_payload_by_key.get(primary_evidence_key)
        )
        primary_pointer_found, _ = _resolve_json_pointer(primary_payload, primary_evidence_pointer)
        if not primary_pointer_found:
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                (
                    f"row={row_id} primary evidence pointer unresolved "
                    f"key={primary_evidence_key} pointer={primary_evidence_pointer}"
                ),
            )

        row_payload = {
            "row_id": row_id,
            "row_kind": row_kind,
            "seed": seed_value,
            "taxonomy_label": taxonomy_label,
            "true_labels": true_labels,
            "signals": signals,
            "missing_metrics": missing_metrics,
            "taxonomy_mode": "exploration_non_claim",
            "claim_eligible": False,
            "stage_context": {
                "stage1_status": stage1_status,
                "baseline_health_status": baseline_health_status,
                "baseline_health_policy_id": baseline_health_policy_id,
                "operator_regime_input_available": operator_input_available,
                "operator_regime_status": operator_status,
                "operator_regime_shift_flag": operator_shift,
            },
            "primary_evidence_key": primary_evidence_key,
            "primary_evidence_path": primary_evidence_path,
            "primary_evidence_pointer": primary_evidence_pointer,
            "evidence_paths": evidence_paths,
            "evidence_pointers": evidence_pointers,
        }
        taxonomy_rows.append(row_payload)
        histogram_counter[taxonomy_label] += 1

    taxonomy_histogram = dict(sorted(histogram_counter.items()))
    taxonomy_payload = {
        "schema_id": "p18_taxonomy_rows_v1",
        "subiter_id": "2B.explore",
        "taxonomy_mode": "exploration_non_claim",
        "claim_eligible": False,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "envelope_hash": prereq_1a["envelope_hash"],
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": bundle_hashes,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "taxonomy_policy_id": str(taxonomy_policy.get("taxonomy_policy_id") or taxonomy_policy_id),
        "taxonomy_policy_path": str(policy_path.resolve()),
        "taxonomy_policy_hash": sha256_json(taxonomy_policy),
        "non_unique_handling": "hard_fail",
        "authoritative_output": "reports/2B.explore_taxonomy.json",
        "derived_csv_output": "reports/taxonomy_explore_rows.csv",
        "label_precedence_order": label_precedence,
        "rows": taxonomy_rows,
        "taxonomy_histogram": taxonomy_histogram,
    }
    taxonomy_hash = sha256_json(taxonomy_payload)
    taxonomy_payload["taxonomy_hash"] = taxonomy_hash
    taxonomy_path = reports_dir / "2B.explore_taxonomy.json"
    write_json(taxonomy_path, taxonomy_payload)

    taxonomy_csv_path = reports_dir / "taxonomy_explore_rows.csv"
    with taxonomy_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "row_id",
                "row_kind",
                "seed",
                "taxonomy_label",
                "stage1_status",
                "baseline_health_status",
                "operator_regime_status",
                "operator_regime_shift_flag",
                "primary_evidence_key",
                "primary_evidence_path",
            ],
        )
        writer.writeheader()
        for row in taxonomy_rows:
            stage_context = row.get("stage_context") or {}
            writer.writerow(
                {
                    "row_id": row["row_id"],
                    "row_kind": row["row_kind"],
                    "seed": row["seed"],
                    "taxonomy_label": row["taxonomy_label"],
                    "stage1_status": stage_context.get("stage1_status"),
                    "baseline_health_status": stage_context.get("baseline_health_status"),
                    "operator_regime_status": stage_context.get("operator_regime_status"),
                    "operator_regime_shift_flag": stage_context.get("operator_regime_shift_flag"),
                    "primary_evidence_key": row["primary_evidence_key"],
                    "primary_evidence_path": row["primary_evidence_path"],
                }
            )

    taxonomy_summary_payload = {
        "schema_id": "p18_taxonomy_summary_v1",
        "subiter_id": "2B.explore",
        "taxonomy_mode": "exploration_non_claim",
        "claim_eligible": False,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "taxonomy_policy_id": taxonomy_payload["taxonomy_policy_id"],
        "row_count": len(taxonomy_rows),
        "taxonomy_histogram": taxonomy_histogram,
        "taxonomy_hash": taxonomy_hash,
        "authoritative_taxonomy_path": "reports/2B.explore_taxonomy.json",
        "derived_taxonomy_csv_path": "reports/taxonomy_explore_rows.csv",
        "taxonomy_rows_path": "reports/2B.explore_taxonomy.json",
    }
    taxonomy_summary_hash = sha256_json(taxonomy_summary_payload)
    taxonomy_summary_payload["taxonomy_summary_hash"] = taxonomy_summary_hash
    taxonomy_summary_path = reports_dir / "taxonomy_explore_summary.json"
    write_json(taxonomy_summary_path, taxonomy_summary_payload)

    evidence_payload = {
        "schema_id": "p18_iter2b_evidence_v1",
        "subiter_id": "2B.explore",
        "taxonomy_mode": "exploration_non_claim",
        "claim_eligible": False,
        "status": "pass",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "taxonomy_policy_id": taxonomy_payload["taxonomy_policy_id"],
        "taxonomy_policy_hash": taxonomy_payload["taxonomy_policy_hash"],
        "row_count": len(taxonomy_rows),
        "taxonomy_histogram": taxonomy_histogram,
        "taxonomy_hash": taxonomy_hash,
        "taxonomy_summary_hash": taxonomy_summary_hash,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": bundle_hashes,
        "artifacts": {
            "taxonomy_json": str(taxonomy_path),
            "taxonomy_rows_csv": str(taxonomy_csv_path),
            "taxonomy_summary_json": str(taxonomy_summary_path),
        },
    }
    evidence_path = reports_dir / "2B.explore.evidence.json"
    write_json(evidence_path, evidence_payload)

    campaign_digest_path = reports_dir / "campaign_digest.json"
    campaign_digest_payload = _load_required_json(
        campaign_digest_path,
        "failed_prerequisite_mismatch_2B",
        "campaign digest payload",
    )
    digest_explore = campaign_digest_payload.get("explore")
    if not isinstance(digest_explore, dict):
        digest_explore = {}
    digest_explore["taxonomy_mode"] = "exploration_non_claim"
    digest_explore["claim_eligible"] = False
    digest_explore["taxonomy_histogram"] = taxonomy_histogram
    digest_explore["taxonomy_hash"] = taxonomy_hash
    digest_explore["taxonomy_policy_id"] = taxonomy_payload["taxonomy_policy_id"]
    digest_explore["taxonomy_path"] = "reports/2B.explore_taxonomy.json"
    digest_explore["taxonomy_summary_path"] = "reports/taxonomy_explore_summary.json"
    campaign_digest_payload["explore"] = digest_explore
    write_json(campaign_digest_path, campaign_digest_payload)

    done_payload = {
        "subiter_id": "2B.explore",
        "taxonomy_mode": "exploration_non_claim",
        "claim_eligible": False,
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "envelope_hash": prereq_1a["envelope_hash"],
        "timestamp": _utc_now_iso(),
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
        "taxonomy_policy_id": taxonomy_payload["taxonomy_policy_id"],
        "taxonomy_histogram": taxonomy_histogram,
        "taxonomy_hash": taxonomy_hash,
        "taxonomy_summary_hash": taxonomy_summary_hash,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": bundle_hashes,
    }
    done_path = reports_dir / "2B.explore.done.json"
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id="2B.explore")
    write_json(
        reports_dir / "2B.explore.done_marker_checks.json",
        {
            "schema_id": "p18_iter2b_done_marker_checks_v1",
            "subiter_id": "2B.explore",
            "checks": [
                {
                    "subiter_id": "2B.explore",
                    "has_done": done_path.exists(),
                    "has_failure": (reports_dir / "2B.explore.failure.json").exists(),
                }
            ],
        },
    )

    return {
        "command": "run_p18_campaign",
        "phase": "taxonomy",
        "mode": "explore",
        "campaign_id": str(lock_payload.get("campaign_id")),
        "taxonomy_path": str(taxonomy_path),
        "taxonomy_summary_path": str(taxonomy_summary_path),
        "taxonomy_hash": taxonomy_hash,
        "done_path": str(done_path),
        "manifest_hash": prereq_1a["manifest_hash"],
    }


def _phase_taxonomy(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"
    taxonomy_mode = str(getattr(args, "mode", "claim") or "claim").strip().lower()
    if taxonomy_mode not in {"claim", "explore"}:
        raise CampaignError(
            "failed_manifest_validation",
            f"taxonomy mode must be claim|explore, observed={taxonomy_mode!r}",
        )

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    prereq_1a = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    expected_bundle_hashes = _assert_lock_bundle_integrity(lock_payload)
    if taxonomy_mode == "explore":
        return _phase_taxonomy_explore(
            args,
            lock_payload=lock_payload,
            prereq_1a=prereq_1a,
            expected_bundle_hashes=expected_bundle_hashes,
        )
    _assert_claim_path_enabled(
        reports_dir=reports_dir,
        lock_payload=lock_payload,
        prereq_failure_code="failed_prerequisite_mismatch_1C",
        phase_label="taxonomy",
    )
    prereq_done_payloads: dict[str, dict[str, Any]] = {}
    for subiter in ("1B", "1C", "2A", "2C"):
        prereq_done_payloads[subiter] = _assert_subiter_done_prereq(
            out_dir=out_dir,
            subiter_id=subiter,
            manifest_hash=prereq_1a["manifest_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            failure_code="failed_prerequisite_mismatch_2B",
        )
    required_artifacts = {
        "scalar_series": reports_dir / "2C.scalar_series.json",
        "seed_matrix": reports_dir / "2A.seed_matrix.json",
        "analysis_bundle_resolved": reports_dir / "2C.analysis_bundle_resolved.json",
        "promotion_report": reports_dir / "promotion_report.json",
        "campaign_verdict": reports_dir / "campaign_verdict.json",
        "campaign_digest": reports_dir / "campaign_digest.json",
        "robustness_verdict": reports_dir / "2A.robustness_verdict.json",
        "stage1_rows": out_dir / "stage1_fast" / "rows.json",
    }
    for label, path in required_artifacts.items():
        if not path.exists():
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                f"Missing required 2B artifact '{label}': {path}",
            )

    scalar_series = _load_required_json(
        required_artifacts["scalar_series"],
        "failed_prerequisite_mismatch_2B",
        "2C scalar series payload",
    )
    seed_matrix = _load_required_json(
        required_artifacts["seed_matrix"],
        "failed_prerequisite_mismatch_2B",
        "2A seed matrix payload",
    )
    analysis_bundle_resolved = _load_required_json(
        required_artifacts["analysis_bundle_resolved"],
        "failed_prerequisite_mismatch_2B",
        "2C analysis bundle resolved payload",
    )
    promotion_report = _load_required_json(
        required_artifacts["promotion_report"],
        "failed_prerequisite_mismatch_2B",
        "promotion report payload",
    )
    campaign_verdict = _load_required_json(
        required_artifacts["campaign_verdict"],
        "failed_prerequisite_mismatch_2B",
        "campaign verdict payload",
    )
    campaign_digest = _load_required_json(
        required_artifacts["campaign_digest"],
        "failed_prerequisite_mismatch_2B",
        "campaign digest payload",
    )
    robustness_verdict = _load_required_json(
        required_artifacts["robustness_verdict"],
        "failed_prerequisite_mismatch_2B",
        "2A robustness verdict payload",
    )
    stage1_rows_payload = _load_required_json(
        required_artifacts["stage1_rows"],
        "failed_prerequisite_mismatch_2B",
        "stage1 rows payload",
    )

    for name, payload in (
        ("2A.seed_matrix.json", seed_matrix),
        ("2C.analysis_bundle_resolved.json", analysis_bundle_resolved),
        ("2C.scalar_series.json", scalar_series),
        ("promotion_report.json", promotion_report),
        ("campaign_verdict.json", campaign_verdict),
        ("campaign_digest.json", campaign_digest),
        ("2A.robustness_verdict.json", robustness_verdict),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash and payload_manifest_hash != prereq_1a["manifest_hash"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                f"{name} manifest_hash mismatch: expected={prereq_1a['manifest_hash']} observed={payload_manifest_hash}",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage and payload_lineage != prereq_1a["analysis_bundle_lineage_id"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                f"{name} analysis_bundle_lineage_id mismatch: expected={prereq_1a['analysis_bundle_lineage_id']} observed={payload_lineage}",
            )

    taxonomy_cfg = lock_payload.get("taxonomy") or {}
    if not isinstance(taxonomy_cfg, dict):
        taxonomy_cfg = {}
    taxonomy_policy_id = str(taxonomy_cfg.get("policy_id") or TAXONOMY_POLICY_ID_DEFAULT)
    policy_path, taxonomy_policy = _resolve_manifest_by_schema_id(
        schema_id=taxonomy_policy_id,
        search_roots=[
            Path("experiments/scripts/manifests"),
            args.manifest.resolve().parent,
        ],
    )
    label_precedence = taxonomy_policy.get("label_precedence_order")
    if not isinstance(label_precedence, list) or not label_precedence:
        raise CampaignError(
            "failed_taxonomy_policy_invalid",
            f"{policy_path}: label_precedence_order must be a non-empty list",
        )
    labels_cfg = taxonomy_policy.get("labels")
    if not isinstance(labels_cfg, dict):
        raise CampaignError(
            "failed_taxonomy_policy_invalid",
            f"{policy_path}: labels must be an object",
        )
    missing_labels = [label for label in label_precedence if label not in labels_cfg]
    if missing_labels:
        raise CampaignError(
            "failed_taxonomy_policy_invalid",
            f"{policy_path}: labels missing definitions for {', '.join(missing_labels)}",
        )
    enforce_unique_true = bool(taxonomy_policy.get("enforce_unique_true_label", True))
    required_evidence_keys_global = taxonomy_policy.get("required_evidence_keys") or []
    if not isinstance(required_evidence_keys_global, list):
        required_evidence_keys_global = []

    seed_matrix_rows = seed_matrix.get("rows")
    scalar_rows = scalar_series.get("rows")
    stage1_rows = stage1_rows_payload.get("rows")
    if not isinstance(seed_matrix_rows, list) or not isinstance(scalar_rows, list) or not isinstance(stage1_rows, list):
        raise CampaignError(
            "failed_prerequisite_mismatch_2B",
            "2B inputs must expose list rows in seed matrix, scalar series, and stage1 rows",
        )

    seed_by_row_id = {str(item.get("row_id")): item for item in seed_matrix_rows if isinstance(item, dict)}
    stage1_by_row_id = {str(item.get("row_id")): item for item in stage1_rows if isinstance(item, dict)}
    promotion_inputs = promotion_report.get("inputs_used")
    if not isinstance(promotion_inputs, list):
        promotion_inputs = []
    promotion_hash_by_row: dict[str, str] = {}
    for item in promotion_inputs:
        if not isinstance(item, dict):
            continue
        row_id = str(item.get("row_id") or "")
        if not row_id:
            continue
        promotion_hash_by_row[row_id] = str(item.get("row_result_hash") or "")

    ranked_rows = promotion_report.get("ranked_rows")
    if not isinstance(ranked_rows, list):
        ranked_rows = []
    rank_by_row: dict[str, int] = {}
    for item in ranked_rows:
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            rank = item.get("rank")
            if row_id and isinstance(rank, int):
                rank_by_row[row_id] = rank
    promoted_ids = {
        str(item.get("row_id"))
        for item in (promotion_report.get("promoted_rows") or [])
        if isinstance(item, dict) and item.get("row_id") is not None
    }
    stage2_selected_ids = {
        str(item)
        for item in (promotion_report.get("stage2_selected_row_ids") or [])
        if item is not None
    }
    seed_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(seed_matrix_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in seed_index_by_row:
                seed_index_by_row[row_id] = idx
    scalar_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(scalar_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in scalar_index_by_row:
                scalar_index_by_row[row_id] = idx
    stage1_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(stage1_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in stage1_index_by_row:
                stage1_index_by_row[row_id] = idx
    ranked_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(ranked_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in ranked_index_by_row:
                ranked_index_by_row[row_id] = idx
    inputs_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(promotion_inputs):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in inputs_index_by_row:
                inputs_index_by_row[row_id] = idx
    promoted_rows = promotion_report.get("promoted_rows")
    if not isinstance(promoted_rows, list):
        promoted_rows = []
    promoted_index_by_row: dict[str, int] = {}
    for idx, item in enumerate(promoted_rows):
        if isinstance(item, dict):
            row_id = str(item.get("row_id") or "")
            if row_id and row_id not in promoted_index_by_row:
                promoted_index_by_row[row_id] = idx
    stage2_selected_index_by_row: dict[str, int] = {}
    stage2_selected_raw = promotion_report.get("stage2_selected_row_ids")
    if not isinstance(stage2_selected_raw, list):
        stage2_selected_raw = []
    for idx, item in enumerate(stage2_selected_raw):
        row_id = str(item or "")
        if row_id and row_id not in stage2_selected_index_by_row:
            stage2_selected_index_by_row[row_id] = idx

    expected_lineage = prereq_1a["analysis_bundle_lineage_id"]
    for scalar_row in scalar_rows:
        if not isinstance(scalar_row, dict):
            continue
        row_id = str(scalar_row.get("row_id") or "")
        row_lineage = str(scalar_row.get("analysis_bundle_lineage_id") or "")
        if row_lineage and row_lineage != expected_lineage:
            raise CampaignError(
                "failed_prerequisite_mismatch_2B",
                (
                    f"2C.scalar_series row lineage mismatch for row={row_id}: "
                    f"expected={expected_lineage} observed={row_lineage}"
                ),
            )

    artifact_payload_by_key: dict[str, Any] = {
        "seed_matrix_path": seed_matrix,
        "scalar_series_path": scalar_series,
        "promotion_report_path": promotion_report,
        "campaign_verdict_path": campaign_verdict,
        "stage1_rows_path": stage1_rows_payload,
    }

    baseline_health_pass = str(campaign_verdict.get("baseline_health_status") or "") == "pass"
    baseline_health_policy_id = str(
        campaign_verdict.get("baseline_health_policy_id")
        or campaign_digest.get("baseline_health_policy_id")
        or BASELINE_HEALTH_POLICY_ID_CLAIM
    )
    campaign_claim_eligible = bool(
        campaign_verdict.get("claim_eligible")
        if campaign_verdict.get("claim_eligible") is not None
        else (baseline_health_policy_id in CLAIM_ENABLED_BASELINE_POLICY_IDS)
    )
    campaign_complete = str(campaign_verdict.get("status") or "") == "complete"
    robustness_pass = str(robustness_verdict.get("status") or "") == "pass"
    one_c_done = prereq_done_payloads.get("1C") or {}
    row_plan_hash_1c = str(one_c_done.get("row_plan_hash") or "")
    row_plan_hash_verdict = str(campaign_verdict.get("row_plan_hash") or "")
    row_plan_hash_digest = str(campaign_digest.get("row_plan_hash") or "")
    if row_plan_hash_1c and row_plan_hash_verdict and row_plan_hash_1c != row_plan_hash_verdict:
        raise CampaignError(
            "failed_prerequisite_mismatch_2B",
            (
                "1C/campaign_verdict row_plan_hash mismatch: "
                f"1C={row_plan_hash_1c} verdict={row_plan_hash_verdict}"
            ),
        )
    if row_plan_hash_1c and row_plan_hash_digest and row_plan_hash_1c != row_plan_hash_digest:
        raise CampaignError(
            "failed_prerequisite_mismatch_2B",
            (
                "1C/campaign_digest row_plan_hash mismatch: "
                f"1C={row_plan_hash_1c} digest={row_plan_hash_digest}"
            ),
        )
    row_plan_hash_effective = row_plan_hash_1c or row_plan_hash_verdict or row_plan_hash_digest
    promotion_report_hash = _normalized_json_hash(promotion_report)
    promotion_report_hash_reported = str(promotion_report.get("promotion_report_hash") or "")
    if promotion_report_hash_reported and promotion_report_hash_reported != promotion_report_hash:
        raise CampaignError(
            "failed_prerequisite_mismatch_2B",
            (
                "promotion_report promotion_report_hash mismatch against normalized payload hash: "
                f"reported={promotion_report_hash_reported} normalized={promotion_report_hash}"
            ),
        )
    digest_promotion_hash = str(campaign_digest.get("promotion_report_hash") or "")
    if digest_promotion_hash and digest_promotion_hash != promotion_report_hash:
        raise CampaignError(
            "failed_prerequisite_mismatch_2B",
            (
                "campaign_digest promotion_report_hash mismatch against normalized promotion report hash: "
                f"digest={digest_promotion_hash} normalized={promotion_report_hash}"
            ),
        )
    bundle_hashes = _bundle_hashes_view(expected_bundle_hashes)

    taxonomy_rows: list[dict[str, Any]] = []
    histogram_counter: Counter[str] = Counter()
    for scalar_row in sorted(
        [item for item in scalar_rows if isinstance(item, dict)],
        key=lambda item: (int(item.get("seed", 0)), str(item.get("row_kind", "")), str(item.get("row_id", ""))),
    ):
        row_id = str(scalar_row.get("row_id") or "")
        if not row_id:
            raise CampaignError(
                "failed_taxonomy_unclassified",
                "Encountered scalar row without row_id",
            )
        row_kind = str(scalar_row.get("row_kind") or "")
        seed_value = int(scalar_row.get("seed"))
        derived = scalar_row.get("derived_scalars") or {}
        ranking_vector = scalar_row.get("ranking_vector") or {}
        seed_row = seed_by_row_id.get(row_id)
        stage1_row = stage1_by_row_id.get(row_id)

        strict_mismatch_reasons: list[str] = []
        if seed_row is None:
            strict_mismatch_reasons.append("missing_seed_matrix_row")
        if stage1_row is None:
            strict_mismatch_reasons.append("missing_stage1_row")
        if str(scalar_row.get("analysis_bundle_lineage_id") or "") != prereq_1a["analysis_bundle_lineage_id"]:
            strict_mismatch_reasons.append("row_lineage_mismatch")
        reported_hash = str(promotion_hash_by_row.get(row_id) or "")
        scalar_hash = str(scalar_row.get("row_result_hash") or "")
        if reported_hash and scalar_hash and reported_hash != scalar_hash:
            strict_mismatch_reasons.append("promotion_input_hash_mismatch")
        if not bool(derived.get("matches_reported_t_cross", False)):
            strict_mismatch_reasons.append("t_cross_scalar_mismatch")
        if not bool(derived.get("matches_reported_slope", False)):
            strict_mismatch_reasons.append("slope_scalar_mismatch")

        seed_status = str((seed_row or {}).get("status") or "")
        identity_status = str((seed_row or {}).get("identity_invariance_status") or "")
        core_gate_pass = bool((seed_row or {}).get("core_gate_pass", False))
        readback_guard_pass = bool(ranking_vector.get("readback_guard_pass", False))
        operator_shift_flag = bool(ranking_vector.get("operator_shift_flag", False))

        signal_strict_mismatch = len(strict_mismatch_reasons) > 0
        signal_non_claim_invalid = bool(
            seed_status in {"fail", "missing_baseline"}
            or identity_status == "fail"
            or (not readback_guard_pass)
            or (not robustness_pass)
            or (not baseline_health_pass)
        )
        stage1_status = str((stage1_row or {}).get("status") or "")
        signal_execution_failed = stage1_status not in {"ok", ""}
        signal_mechanism_moved = bool(operator_shift_flag or identity_status == "warn")
        signal_claim_candidate = bool(
            campaign_claim_eligible
            and
            row_kind == "sweep"
            and row_id in promoted_ids
            and row_id in stage2_selected_ids
            and seed_status == "pass"
            and core_gate_pass
            and identity_status in {"pass", "not_applicable"}
            and readback_guard_pass
            and (not operator_shift_flag)
            and bool(derived.get("matches_reported_t_cross", False))
            and bool(derived.get("matches_reported_slope", False))
            and baseline_health_pass
            and campaign_complete
            and robustness_pass
        )
        signal_strict_clean_non_winner = bool(
            (not signal_strict_mismatch)
            and (not signal_non_claim_invalid)
            and (not signal_execution_failed)
            and (not signal_mechanism_moved)
            and (not signal_claim_candidate)
        )
        signals = {
            "signal_strict_mismatch": signal_strict_mismatch,
            "signal_non_claim_invalid": signal_non_claim_invalid,
            "signal_execution_failed": signal_execution_failed,
            "signal_mechanism_moved": signal_mechanism_moved,
            "signal_strict_clean_non_winner": signal_strict_clean_non_winner,
            "signal_claim_candidate": signal_claim_candidate,
        }

        true_labels: list[str] = []
        for label in label_precedence:
            rule = labels_cfg.get(label)
            if not isinstance(rule, dict):
                raise CampaignError(
                    "failed_taxonomy_policy_invalid",
                    f"{policy_path}: label {label} definition must be object",
                )
            if _taxonomy_rule_matches(rule=rule, signals=signals):
                true_labels.append(label)
        if not true_labels:
            raise CampaignError(
                "failed_taxonomy_unclassified",
                f"row={row_id} produced no taxonomy label; signals={signals}",
            )
        if enforce_unique_true and len(true_labels) > 1:
            raise CampaignError(
                "failed_taxonomy_non_unique",
                f"row={row_id} produced multiple taxonomy labels: {', '.join(true_labels)}",
            )

        taxonomy_label = true_labels[0]
        label_rule = labels_cfg[taxonomy_label]
        row_result_path_raw = str(scalar_row.get("row_result_path") or "")
        if not row_result_path_raw:
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} missing row_result_path in scalar series",
            )
        row_result_abs = Path(row_result_path_raw).resolve()
        if not row_result_abs.exists():
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} row_result_path not found: {row_result_abs}",
            )
        row_result_payload = _load_required_json(
            row_result_abs,
            "failed_taxonomy_missing_evidence",
            f"row_result payload {row_id}",
        )
        evidence_paths = {
            "row_result_path": _path_to_relpath_str(row_result_abs, root=out_dir),
            "seed_matrix_path": _path_to_relpath_str(required_artifacts["seed_matrix"], root=out_dir),
            "scalar_series_path": _path_to_relpath_str(required_artifacts["scalar_series"], root=out_dir),
            "promotion_report_path": _path_to_relpath_str(required_artifacts["promotion_report"], root=out_dir),
            "campaign_verdict_path": _path_to_relpath_str(required_artifacts["campaign_verdict"], root=out_dir),
            "stage1_rows_path": _path_to_relpath_str(required_artifacts["stage1_rows"], root=out_dir),
        }
        promotion_pointer = "/schema_id"
        if row_id in ranked_index_by_row:
            promotion_pointer = f"/ranked_rows/{ranked_index_by_row[row_id]}"
        elif row_id in inputs_index_by_row:
            promotion_pointer = f"/inputs_used/{inputs_index_by_row[row_id]}"
        elif row_id in promoted_index_by_row:
            promotion_pointer = f"/promoted_rows/{promoted_index_by_row[row_id]}"
        elif row_id in stage2_selected_index_by_row:
            promotion_pointer = f"/stage2_selected_row_ids/{stage2_selected_index_by_row[row_id]}"
        evidence_pointers: dict[str, str] = {
            "row_result_path": "/metrics",
            "seed_matrix_path": (
                f"/rows/{seed_index_by_row[row_id]}" if row_id in seed_index_by_row else "/rows"
            ),
            "scalar_series_path": (
                f"/rows/{scalar_index_by_row[row_id]}" if row_id in scalar_index_by_row else "/rows"
            ),
            "promotion_report_path": promotion_pointer,
            "campaign_verdict_path": "/baseline_health_status",
            "stage1_rows_path": (
                f"/rows/{stage1_index_by_row[row_id]}" if row_id in stage1_index_by_row else "/rows"
            ),
        }
        required_evidence_keys = list(required_evidence_keys_global)
        label_required = label_rule.get("required_evidence_keys")
        if isinstance(label_required, list):
            required_evidence_keys.extend(str(item) for item in label_required)
        for evidence_key in sorted(set(required_evidence_keys)):
            value = evidence_paths.get(evidence_key)
            if not isinstance(value, str) or not value:
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    f"row={row_id} missing required evidence pointer key={evidence_key}",
                )
            resolved_path = _resolve_campaign_relative_path(out_dir=out_dir, value=value)
            if not resolved_path.exists():
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    f"row={row_id} evidence path not found key={evidence_key} path={value}",
                )
            pointer = evidence_pointers.get(evidence_key)
            if not isinstance(pointer, str):
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    f"row={row_id} missing evidence pointer for key={evidence_key}",
                )
            payload_for_key = (
                row_result_payload if evidence_key == "row_result_path" else artifact_payload_by_key.get(evidence_key)
            )
            found, _ = _resolve_json_pointer(payload_for_key, pointer)
            if not found:
                raise CampaignError(
                    "failed_taxonomy_missing_evidence",
                    (
                        f"row={row_id} evidence pointer unresolved "
                        f"key={evidence_key} pointer={pointer}"
                    ),
                )
        primary_evidence_key = str(label_rule.get("primary_evidence_key") or "row_result_path")
        primary_evidence_path = evidence_paths.get(primary_evidence_key)
        if not isinstance(primary_evidence_path, str) or not primary_evidence_path:
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                (
                    f"row={row_id} primary evidence key '{primary_evidence_key}' "
                    "is missing from evidence_paths"
                ),
            )
        primary_evidence_pointer = evidence_pointers.get(primary_evidence_key)
        if not isinstance(primary_evidence_pointer, str):
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} primary evidence pointer missing for key={primary_evidence_key}",
            )
        if not _resolve_campaign_relative_path(out_dir=out_dir, value=primary_evidence_path).exists():
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                f"row={row_id} primary evidence path missing: {primary_evidence_path}",
            )
        primary_payload = (
            row_result_payload
            if primary_evidence_key == "row_result_path"
            else artifact_payload_by_key.get(primary_evidence_key)
        )
        primary_pointer_found, _ = _resolve_json_pointer(primary_payload, primary_evidence_pointer)
        if not primary_pointer_found:
            raise CampaignError(
                "failed_taxonomy_missing_evidence",
                (
                    f"row={row_id} primary evidence pointer unresolved "
                    f"key={primary_evidence_key} pointer={primary_evidence_pointer}"
                ),
            )

        row_payload = {
            "row_id": row_id,
            "row_kind": row_kind,
            "seed": seed_value,
            "taxonomy_label": taxonomy_label,
            "true_labels": true_labels,
            "signals": signals,
            "strict_mismatch_reasons": strict_mismatch_reasons,
            "stage_context": {
                "rank": rank_by_row.get(row_id),
                "is_promoted": row_id in promoted_ids,
                "is_stage2_selected": row_id in stage2_selected_ids,
                "robustness_status": seed_status,
                "identity_invariance_status": identity_status,
                "stage1_status": stage1_status,
            },
            "primary_evidence_key": primary_evidence_key,
            "primary_evidence_path": primary_evidence_path,
            "primary_evidence_pointer": primary_evidence_pointer,
            "evidence_paths": evidence_paths,
            "evidence_pointers": evidence_pointers,
        }
        taxonomy_rows.append(row_payload)
        histogram_counter[taxonomy_label] += 1

    taxonomy_histogram = dict(sorted(histogram_counter.items()))
    taxonomy_payload = {
        "schema_id": "p18_taxonomy_rows_v1",
        "subiter_id": "2B",
        "taxonomy_mode": "claim",
        "claim_eligible": True,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "envelope_hash": prereq_1a["envelope_hash"],
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": bundle_hashes,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "taxonomy_policy_id": str(taxonomy_policy.get("taxonomy_policy_id") or taxonomy_policy_id),
        "taxonomy_policy_path": str(policy_path.resolve()),
        "taxonomy_policy_hash": sha256_json(taxonomy_policy),
        "non_unique_handling": "hard_fail",
        "authoritative_output": "reports/2B.taxonomy.json",
        "derived_csv_output": "reports/taxonomy_rows.csv",
        "label_precedence_order": label_precedence,
        "rows": taxonomy_rows,
        "taxonomy_histogram": taxonomy_histogram,
    }
    taxonomy_hash = sha256_json(taxonomy_payload)
    taxonomy_payload["taxonomy_hash"] = taxonomy_hash
    write_json(reports_dir / "2B.taxonomy.json", taxonomy_payload)

    taxonomy_csv_path = reports_dir / "taxonomy_rows.csv"
    with taxonomy_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "row_id",
                "row_kind",
                "seed",
                "taxonomy_label",
                "rank",
                "is_promoted",
                "is_stage2_selected",
                "robustness_status",
                "identity_invariance_status",
                "primary_evidence_key",
                "primary_evidence_path",
            ],
        )
        writer.writeheader()
        for row in taxonomy_rows:
            stage_context = row.get("stage_context") or {}
            writer.writerow(
                {
                    "row_id": row["row_id"],
                    "row_kind": row["row_kind"],
                    "seed": row["seed"],
                    "taxonomy_label": row["taxonomy_label"],
                    "rank": stage_context.get("rank"),
                    "is_promoted": stage_context.get("is_promoted"),
                    "is_stage2_selected": stage_context.get("is_stage2_selected"),
                    "robustness_status": stage_context.get("robustness_status"),
                    "identity_invariance_status": stage_context.get("identity_invariance_status"),
                    "primary_evidence_key": row["primary_evidence_key"],
                    "primary_evidence_path": row["primary_evidence_path"],
                }
            )

    taxonomy_summary_payload = {
        "schema_id": "p18_taxonomy_summary_v1",
        "subiter_id": "2B",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "taxonomy_policy_id": taxonomy_payload["taxonomy_policy_id"],
        "row_count": len(taxonomy_rows),
        "taxonomy_histogram": taxonomy_histogram,
        "taxonomy_hash": taxonomy_hash,
        "authoritative_taxonomy_path": "reports/2B.taxonomy.json",
        "derived_taxonomy_csv_path": "reports/taxonomy_rows.csv",
        "taxonomy_rows_path": "reports/2B.taxonomy.json",
    }
    taxonomy_summary_hash = sha256_json(taxonomy_summary_payload)
    taxonomy_summary_payload["taxonomy_summary_hash"] = taxonomy_summary_hash
    write_json(reports_dir / "taxonomy_summary.json", taxonomy_summary_payload)

    taxonomy_determinism_payload = {
        "schema_id": "p18_taxonomy_determinism_v1",
        "subiter_id": "2B",
        "status": "pass",
        "taxonomy_hash": taxonomy_hash,
        "taxonomy_summary_hash": taxonomy_summary_hash,
    }
    write_json(reports_dir / "2B.determinism.json", taxonomy_determinism_payload)

    robustness_verdict["row_plan_hash"] = row_plan_hash_effective
    robustness_verdict["promotion_report_hash"] = promotion_report_hash
    robustness_verdict["bundle_hashes"] = bundle_hashes
    robustness_verdict["taxonomy_histogram"] = taxonomy_histogram
    robustness_verdict["taxonomy_path"] = "reports/2B.taxonomy.json"
    write_json(required_artifacts["robustness_verdict"], robustness_verdict)

    campaign_digest_path = reports_dir / "campaign_digest.json"
    campaign_digest["taxonomy_histogram"] = taxonomy_histogram
    artifacts = campaign_digest.get("artifacts")
    if isinstance(artifacts, dict):
        artifacts["taxonomy"] = "reports/2B.taxonomy.json"
        campaign_digest["artifacts"] = artifacts
    write_json(campaign_digest_path, campaign_digest)

    digest_consistency_payload = {
        "schema_id": "p18_iter2b_digest_consistency_v1",
        "subiter_id": "2B",
        "status": "pass",
        "consistency_fields": [
            "campaign_id",
            "manifest_hash",
            "envelope_hash",
            "analysis_bundle_lineage_id",
            "row_plan_hash",
            "bundle_hashes",
            "promotion_report_hash",
        ],
        "checks": _assert_cross_artifact_consistency(
            artifacts={
                "campaign_digest": campaign_digest,
                "promotion_report": promotion_report,
                "robustness_verdict": robustness_verdict,
                "analysis_bundle_resolved": analysis_bundle_resolved,
                "taxonomy": taxonomy_payload,
            },
            manifest_hash=prereq_1a["manifest_hash"],
            envelope_hash=prereq_1a["envelope_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            expected_bundle_hashes=bundle_hashes,
            expected_row_plan_hash=row_plan_hash_effective,
            expected_promotion_report_hash=promotion_report_hash,
            failure_code="failed_digest_consistency",
        ),
    }
    write_json(reports_dir / "2B.digest_consistency.json", digest_consistency_payload)

    evidence_payload = {
        "schema_id": "p18_iter2b_evidence_v1",
        "subiter_id": "2B",
        "taxonomy_mode": "claim",
        "status": "pass",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "taxonomy_policy_id": taxonomy_payload["taxonomy_policy_id"],
        "taxonomy_policy_hash": taxonomy_payload["taxonomy_policy_hash"],
        "row_count": len(taxonomy_rows),
        "taxonomy_histogram": taxonomy_histogram,
        "taxonomy_hash": taxonomy_hash,
        "taxonomy_summary_hash": taxonomy_summary_hash,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": bundle_hashes,
        "artifacts": {
            "taxonomy_json": str(reports_dir / "2B.taxonomy.json"),
            "taxonomy_rows_csv": str(taxonomy_csv_path),
            "taxonomy_summary_json": str(reports_dir / "taxonomy_summary.json"),
            "taxonomy_determinism_json": str(reports_dir / "2B.determinism.json"),
            "digest_consistency_json": str(reports_dir / "2B.digest_consistency.json"),
        },
    }
    write_json(reports_dir / "2B.evidence.json", evidence_payload)

    done_payload = {
        "subiter_id": "2B",
        "taxonomy_mode": "claim",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        "timestamp": _utc_now_iso(),
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
        "taxonomy_policy_id": taxonomy_payload["taxonomy_policy_id"],
        "taxonomy_histogram": taxonomy_histogram,
        "taxonomy_hash": taxonomy_hash,
        "taxonomy_summary_hash": taxonomy_summary_hash,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": bundle_hashes,
    }
    done_path = reports_dir / "2B.done.json"
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id="2B")

    return {
        "command": "run_p18_campaign",
        "phase": "taxonomy",
        "mode": "claim",
        "campaign_id": str(lock_payload.get("campaign_id")),
        "taxonomy_path": str(reports_dir / "2B.taxonomy.json"),
        "taxonomy_summary_path": str(reports_dir / "taxonomy_summary.json"),
        "taxonomy_hash": taxonomy_hash,
        "done_path": str(done_path),
        "manifest_hash": prereq_1a["manifest_hash"],
    }


def _phase_analysis(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"
    stage1_rows_path = out_dir / "stage1_fast" / "rows.json"
    analysis_variant = str(getattr(args, "analysis_variant", "") or "").strip().lower()
    if not analysis_variant:
        if args.phase == "analysis-stage":
            analysis_variant = "stage"
        elif args.phase == "analysis-join":
            analysis_variant = "join"
        else:
            analysis_variant = "legacy"

    if analysis_variant == "stage":
        subiter_id = "2C1"
        phase_label = "analysis-stage"
        require_2a = False
        require_2c1 = False
        baseline_join_enabled = False
        scalar_series_path = reports_dir / "2C1.scalar_series.json"
        analysis_bundle_resolved_path = reports_dir / "2C1.analysis_bundle_resolved.json"
        equal10_csv_path = reports_dir / "2C1.equal10_metrics.csv"
        event_window_report_path = reports_dir / "2C1.event_window_report.json"
        evidence_path = reports_dir / "2C1.evidence.json"
        done_path = reports_dir / "2C1.done.json"
        delta_convention_default = "row_minus_initial_reference"
    elif analysis_variant == "join":
        subiter_id = "2C2"
        phase_label = "analysis-join"
        require_2a = True
        require_2c1 = True
        baseline_join_enabled = True
        scalar_series_path = reports_dir / "2C2.delta_series.json"
        analysis_bundle_resolved_path = reports_dir / "2C2.analysis_bundle_resolved.json"
        equal10_csv_path = reports_dir / "2C2.equal10_metrics.csv"
        event_window_report_path = reports_dir / "2C2.event_window_report.json"
        evidence_path = reports_dir / "2C2.evidence.json"
        done_path = reports_dir / "2C2.done.json"
        delta_convention_default = "candidate_minus_baseline"
    else:
        subiter_id = "2C"
        phase_label = "analysis"
        require_2a = True
        require_2c1 = True
        baseline_join_enabled = True
        scalar_series_path = reports_dir / "2C.scalar_series.json"
        analysis_bundle_resolved_path = reports_dir / "2C.analysis_bundle_resolved.json"
        equal10_csv_path = reports_dir / "equal10_metrics.csv"
        event_window_report_path = reports_dir / "event_window_report.json"
        evidence_path = reports_dir / "2C.evidence.json"
        done_path = reports_dir / "2C.done.json"
        delta_convention_default = "candidate_minus_baseline"

    scalar_series_relpath = _path_to_relpath_str(scalar_series_path, root=out_dir)
    analysis_bundle_resolved_relpath = _path_to_relpath_str(analysis_bundle_resolved_path, root=out_dir)
    equal10_csv_relpath = _path_to_relpath_str(equal10_csv_path, root=out_dir)
    event_window_report_relpath = _path_to_relpath_str(event_window_report_path, root=out_dir)
    evidence_relpath = _path_to_relpath_str(evidence_path, root=out_dir)
    done_relpath = _path_to_relpath_str(done_path, root=out_dir)

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    prereq_1a = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    one_b_done = _assert_subiter_done_prereq(
        out_dir=out_dir,
        subiter_id="1B",
        manifest_hash=prereq_1a["manifest_hash"],
        analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
        failure_code="failed_prerequisite_mismatch_1B",
    )
    one_c_done: dict[str, Any] = {}
    one_c_baseline_fail_fallback = False
    try:
        one_c_done = _assert_subiter_done_prereq(
            out_dir=out_dir,
            subiter_id="1C",
            manifest_hash=prereq_1a["manifest_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            failure_code="failed_prerequisite_mismatch_1C",
        )
    except CampaignError:
        if analysis_variant != "stage":
            raise
        one_c_failure_path = reports_dir / "1C.failure.json"
        if not one_c_failure_path.exists():
            raise
        one_c_failure_payload = _load_required_json(
            one_c_failure_path,
            "failed_prerequisite_mismatch_1C",
            "1C failure payload",
        )
        failure_code = str(one_c_failure_payload.get("failure_code") or "")
        if failure_code != "failed_baseline_health":
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                (
                    "analysis-stage fallback requires 1C failure_code=failed_baseline_health; "
                    f"observed={failure_code}"
                ),
            )
        one_c_baseline_fail_fallback = True

    if analysis_variant != "stage":
        _assert_claim_path_enabled(
            reports_dir=reports_dir,
            lock_payload=lock_payload,
            prereq_failure_code="failed_prerequisite_mismatch_1C",
            phase_label=("analysis-join" if analysis_variant == "join" else "analysis"),
        )

    if analysis_variant == "legacy":
        two_c1_done_path = reports_dir / "2C1.done.json"
        if not two_c1_done_path.exists():
            stage_args = argparse.Namespace(**vars(args))
            setattr(stage_args, "analysis_variant", "stage")
            _phase_analysis(stage_args)
    if require_2c1:
        _assert_subiter_done_prereq(
            out_dir=out_dir,
            subiter_id="2C1",
            manifest_hash=prereq_1a["manifest_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            failure_code="failed_prerequisite_mismatch_2C1",
        )
    if require_2a:
        _assert_subiter_done_prereq(
            out_dir=out_dir,
            subiter_id="2A",
            manifest_hash=prereq_1a["manifest_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            failure_code=(
                "failed_prerequisite_mismatch_2C2" if subiter_id == "2C2" else "failed_prerequisite_mismatch_2A"
            ),
        )
    bundle_hashes = _assert_lock_bundle_integrity(lock_payload)

    promotion_report_path = reports_dir / "promotion_report.json"
    campaign_digest_path = reports_dir / "campaign_digest.json"
    promotion_report_payload: dict[str, Any] = {}
    campaign_digest_payload: dict[str, Any] = {}
    promotion_report_hash = ""
    if promotion_report_path.exists():
        promotion_report_payload = _load_required_json(
            promotion_report_path,
            "failed_prerequisite_mismatch_1C",
            "promotion report payload",
        )
        promotion_report_hash = _normalized_json_hash(promotion_report_payload)
    if campaign_digest_path.exists():
        campaign_digest_payload = _load_required_json(
            campaign_digest_path,
            "failed_prerequisite_mismatch_1C",
            "campaign digest payload",
        )
    if not one_c_baseline_fail_fallback and (not promotion_report_payload or not campaign_digest_payload):
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            "Missing stage-run report artifacts required for analysis consistency checks",
        )
    if campaign_digest_payload and promotion_report_payload:
        digest_promotion_hash = str(campaign_digest_payload.get("promotion_report_hash") or "")
        if digest_promotion_hash != promotion_report_hash:
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                (
                    "campaign_digest promotion_report_hash mismatch against normalized promotion report hash: "
                    f"digest={digest_promotion_hash} normalized={promotion_report_hash}"
                ),
            )
    row_plan_hash = str((one_c_done or {}).get("row_plan_hash") or (one_b_done or {}).get("row_plan_hash") or "")
    digest_row_plan_hash = str(campaign_digest_payload.get("row_plan_hash") or "")
    if row_plan_hash and digest_row_plan_hash and row_plan_hash != digest_row_plan_hash:
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            (
                "1C/1B/campaign_digest row_plan_hash mismatch: "
                f"analysis={row_plan_hash} digest={digest_row_plan_hash}"
            ),
        )
    if campaign_digest_payload:
        digest_bundle_hashes = _bundle_hashes_view(campaign_digest_payload.get("bundle_hashes"))
        if digest_bundle_hashes != _bundle_hashes_view(bundle_hashes):
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                (
                    "campaign_digest bundle_hashes mismatch vs lock manifest: "
                    f"digest={digest_bundle_hashes} lock={bundle_hashes}"
                ),
            )

    stage1_rows_payload: dict[str, Any]
    stage1_rows: list[dict[str, Any]]
    if stage1_rows_path.exists():
        stage1_rows_payload = _load_required_json(
            stage1_rows_path,
            "failed_prerequisite_mismatch_1C",
            "stage1 rows payload",
        )
        stage1_rows_raw = stage1_rows_payload.get("rows")
        if not isinstance(stage1_rows_raw, list) or not stage1_rows_raw:
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                "stage1_fast/rows.json rows must be a non-empty list",
            )
        stage1_rows = [row for row in stage1_rows_raw if isinstance(row, dict)]
    elif analysis_variant == "stage" and one_c_baseline_fail_fallback:
        baseline_row_path = out_dir / "baseline" / "baseline_row.json"
        if not baseline_row_path.exists():
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                (
                    "analysis-stage fallback requires baseline/baseline_row.json when "
                    "stage1_fast/rows.json is unavailable"
                ),
            )
        baseline_payload = _load_required_json(
            baseline_row_path,
            "failed_prerequisite_mismatch_1C",
            "baseline row payload",
        )
        rows_all = baseline_payload.get("rows_all")
        if isinstance(rows_all, list) and rows_all:
            stage1_rows = [row for row in rows_all if isinstance(row, dict)]
        else:
            single_row = baseline_payload.get("row")
            stage1_rows = [single_row] if isinstance(single_row, dict) else []
        if not stage1_rows:
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                "analysis-stage fallback could not resolve baseline stage rows",
            )
        stage1_rows_payload = {
            "schema_id": "p18_stage_rows_fallback_v1",
            "stage_id": "baseline",
            "rows": stage1_rows,
            "fallback_source": "baseline/baseline_row.json",
            "fallback_reason": "1C failed baseline health before stage1 rows materialization",
            "manifest_hash": prereq_1a["manifest_hash"],
            "analysis_bundle_lineage_id": prereq_1a["analysis_bundle_lineage_id"],
        }
    else:
        raise CampaignError(
            "failed_prerequisite_mismatch_1C",
            f"Missing prerequisite artifact: {stage1_rows_path}",
        )

    runtime_policy_ids = _runtime_policy_ids_from_lock(
        lock_payload=lock_payload,
        failure_code="failed_prerequisite_mismatch_1A",
    )
    missing_metric_policy_id = str(runtime_policy_ids.get("missing_metric_policy_id") or "")
    nan_policy_id = str(runtime_policy_ids.get("nan_policy_id") or "")
    analysis_lineage_policy_id = str(runtime_policy_ids.get("analysis_lineage_policy_id") or "")

    lock_analysis_bundle = _analysis_bundle_id_view(lock_payload.get("analysis_bundle"))
    if not all(lock_analysis_bundle.values()):
        raise CampaignError(
            "failed_policy_id_mismatch",
            f"Lock analysis_bundle is incomplete: {lock_analysis_bundle}",
        )
    lineage = prereq_1a["analysis_bundle_lineage_id"]
    computed_lineage = sha256_json(lock_analysis_bundle)
    if computed_lineage != lineage:
        raise CampaignError(
            "failed_policy_id_mismatch",
            (
                "analysis_bundle_lineage_id mismatch against lock analysis_bundle IDs: "
                f"expected={computed_lineage} observed={lineage}"
            ),
        )

    analysis_cfg = lock_payload.get("analysis_aggregation") or {}
    if not isinstance(analysis_cfg, dict):
        analysis_cfg = {}
    lineage_cfg = lock_payload.get("analysis_lineage") or {}
    if not isinstance(lineage_cfg, dict):
        lineage_cfg = {}
    allow_cross_lineage_aggregation = bool(
        analysis_cfg.get("allow_cross_lineage_aggregation")
        or analysis_cfg.get("allow_cross_lineage")
        or lineage_cfg.get("allow_cross_lineage_aggregation")
        or lineage_cfg.get("allow_cross_lineage")
        or lock_payload.get("allow_cross_lineage_aggregation")
    )

    scalar_policy_id = lock_analysis_bundle["scalar_policy_id"]
    policy_bundle_path_raw = str((lock_payload.get("policy_bundle") or {}).get("bundle_path") or "")
    policy_bundle_dir = Path(policy_bundle_path_raw).resolve().parent if policy_bundle_path_raw else Path(".").resolve()
    scalar_policy_path, scalar_policy_payload = _resolve_manifest_by_schema_id(
        schema_id=scalar_policy_id,
        search_roots=[
            Path("experiments/scripts/manifests"),
            args.manifest.resolve().parent,
            policy_bundle_dir,
        ],
    )

    metrics_policy = scalar_policy_payload.get("metrics")
    if not isinstance(metrics_policy, dict):
        raise CampaignError(
            "failed_analysis_bundle_resolution",
            f"{scalar_policy_path} missing metrics object",
        )
    t_cross_policy = metrics_policy.get("t_cross_p2r")
    if not isinstance(t_cross_policy, dict):
        raise CampaignError(
            "failed_analysis_bundle_resolution",
            f"{scalar_policy_path} missing metrics.t_cross_p2r object",
        )
    slope_policy = metrics_policy.get("slope_tail_div_over_J")
    if not isinstance(slope_policy, dict):
        raise CampaignError(
            "failed_analysis_bundle_resolution",
            f"{scalar_policy_path} missing metrics.slope_tail_div_over_J object",
        )
    persistent_windows = int(
        ((t_cross_policy.get("persistence") or {}).get("consecutive_windows") or 1)
    )
    if persistent_windows < 1:
        persistent_windows = 1
    tail_windows = int(slope_policy.get("tail_windows") or 3)
    if tail_windows < 2:
        tail_windows = 2

    if lock_analysis_bundle["window_policy_id"] != "rhs_windowing_v1_equal10_over_total_steps":
        raise CampaignError(
            "failed_policy_id_mismatch",
            (
                "Unsupported window_policy_id for 2C equal10 materialization: "
                + lock_analysis_bundle["window_policy_id"]
            ),
        )

    row_records: list[dict[str, Any]] = []
    observed_lineages: set[str] = set()
    for stage_row in stage1_rows:
        row_id = str(stage_row.get("row_id") or "")
        row_kind = str(stage_row.get("row_kind") or "")
        row_result_path_raw = stage_row.get("row_result_path")
        row_spec_path_raw = stage_row.get("row_spec_lock_path")
        if not row_id or not row_kind:
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                "stage1 row missing row_id/row_kind",
            )
        if not isinstance(row_result_path_raw, str) or not row_result_path_raw:
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                f"stage1 row {row_id} missing row_result_path",
            )
        if not isinstance(row_spec_path_raw, str) or not row_spec_path_raw:
            raise CampaignError(
                "failed_prerequisite_mismatch_1C",
                f"stage1 row {row_id} missing row_spec_lock_path",
            )
        row_result_path = Path(row_result_path_raw)
        row_spec_path = Path(row_spec_path_raw)
        row_result = _load_required_json(
            row_result_path,
            "failed_prerequisite_mismatch_1C",
            f"row_result {row_id}",
        )
        row_spec = _load_required_json(
            row_spec_path,
            "failed_prerequisite_mismatch_1C",
            f"row_spec.lock {row_id}",
        )

        _assert_analysis_bundle_ids_match(
            observed=row_result.get("analysis_bundle"),
            expected=lock_analysis_bundle,
            context=f"row_result[{row_id}]",
        )
        _assert_analysis_bundle_ids_match(
            observed=row_spec.get("analysis_bundle"),
            expected=lock_analysis_bundle,
            context=f"row_spec.lock[{row_id}]",
        )
        row_lineage = str(row_result.get("analysis_bundle_lineage_id") or "")
        observed_lineages.add(row_lineage)
        if row_lineage != lineage and not allow_cross_lineage_aggregation:
            raise CampaignError(
                "failed_cross_lineage_aggregation_blocked",
                (
                    f"Row {row_id} has analysis_bundle_lineage_id={row_lineage} "
                    f"expected={lineage} and cross-lineage aggregation is not enabled"
                ),
            )

        metrics = row_result.get("metrics")
        if not isinstance(metrics, dict):
            raise CampaignError(
                "failed_missing_metric_policy",
                f"row_result[{row_id}] metrics must be an object",
            )
        missing_metrics = [metric for metric in REQUIRED_2C_METRICS if metric not in metrics]
        if missing_metrics:
            raise CampaignError(
                "failed_missing_metric_policy",
                (
                    f"row_result[{row_id}] missing required metrics under policy "
                    f"{missing_metric_policy_id}: {', '.join(sorted(missing_metrics))}"
                ),
            )

        for numeric_metric in ("p2r_tail_over_init", "slope_tail_div_over_J"):
            value = metrics.get(numeric_metric)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                raise CampaignError(
                    "failed_nan_policy_violation",
                    (
                        f"row_result[{row_id}] metric {numeric_metric} must be finite numeric "
                        f"under policy {nan_policy_id}; observed={value}"
                    ),
                )
        t_cross_value = metrics.get("t_cross_p2r")
        if t_cross_value is not None:
            if (
                isinstance(t_cross_value, bool)
                or not isinstance(t_cross_value, (int, float))
                or not math.isfinite(float(t_cross_value))
            ):
                raise CampaignError(
                    "failed_nan_policy_violation",
                    (
                        f"row_result[{row_id}] metric t_cross_p2r must be null or finite numeric "
                        f"under policy {nan_policy_id}; observed={t_cross_value}"
                    ),
                )
        for bool_metric in ("readback_guard_pass", "operator_shift_flag"):
            value = metrics.get(bool_metric)
            if not isinstance(value, bool):
                raise CampaignError(
                    "failed_missing_metric_policy",
                    (
                        f"row_result[{row_id}] metric {bool_metric} must be boolean "
                        f"under policy {missing_metric_policy_id}; observed={value}"
                    ),
                )

        row_records.append(
            {
                "row_id": row_id,
                "row_kind": row_kind,
                "seed": int(row_result.get("seed")),
                "pack_id": str(
                    row_result.get("pack_id")
                    or row_spec.get("pack_id")
                    or lock_payload.get("campaign_id")
                    or ""
                ),
                "envelope_hash": str(row_result.get("envelope_hash") or prereq_1a["envelope_hash"]),
                "analysis_bundle_lineage_id": row_lineage,
                "horizon_steps": int(row_result.get("horizon_steps") or 0),
                "metrics": metrics,
                "row_result_path": str(row_result_path.resolve()),
                "row_result_hash": _normalized_row_result_hash(row_result),
                "row_result_hash_raw": _file_sha256(row_result_path),
                "row_result_hash_policy_id": ROW_RESULT_HASH_POLICY_ID,
                "t_cross_source": str(
                    (
                        (row_result.get("runtime_provenance") or {}).get("t_cross_source")
                        if isinstance(row_result.get("runtime_provenance"), dict)
                        else ""
                    )
                    or "row_result_metric"
                ),
            }
        )

    baseline_by_key: dict[tuple[str, int, str, str], dict[str, Any]] = {}
    for record in row_records:
        if record["row_kind"] != "baseline":
            continue
        key = (
            record["pack_id"],
            int(record["seed"]),
            record["envelope_hash"],
            record["analysis_bundle_lineage_id"],
        )
        incumbent = baseline_by_key.get(key)
        if incumbent is None or str(record["row_id"]) < str(incumbent["row_id"]):
            baseline_by_key[key] = record

    rows_payload: list[dict[str, Any]] = []
    csv_rows: list[dict[str, Any]] = []
    for record in sorted(
        row_records,
        key=lambda item: (int(item["seed"]), str(item["row_kind"]), str(item["row_id"])),
    ):
        horizon_steps = int(record["horizon_steps"])
        if horizon_steps < 1:
            raise CampaignError(
                "failed_missing_metric_policy",
                f"row_result[{record['row_id']}] has invalid horizon_steps={horizon_steps}",
            )
        window_starts = _window_start_steps_equal10(horizon_steps)
        key = (
            record["pack_id"],
            int(record["seed"]),
            record["envelope_hash"],
            record["analysis_bundle_lineage_id"],
        )
        baseline = baseline_by_key.get(key)
        baseline_metrics: dict[str, Any] = {}
        baseline_row_id: str | None = None
        if baseline_join_enabled:
            if baseline is None:
                raise CampaignError(
                    "failed_missing_metric_policy",
                    (
                        f"No baseline row found for row={record['row_id']} key="
                        f"(pack_id={key[0]}, seed={key[1]}, envelope_hash={key[2]}, lineage={key[3]})"
                    ),
                )
            baseline_metrics = baseline["metrics"]
            baseline_row_id = str(baseline["row_id"])
        metrics = record["metrics"]

        p2r_tail = float(metrics["p2r_tail_over_init"])
        baseline_p2r_tail = (
            float(baseline_metrics["p2r_tail_over_init"])
            if baseline_join_enabled
            else 1.0
        )
        delta_p2r_tail = p2r_tail - baseline_p2r_tail
        slope_reported = float(metrics["slope_tail_div_over_J"])
        t_cross_reported = metrics.get("t_cross_p2r")

        delta_p2r_window_means = _build_delta_p2r_window_means(
            delta_tail=delta_p2r_tail,
            window_count=len(window_starts),
            persistent_windows=persistent_windows,
            t_cross_reported=t_cross_reported,
            window_start_steps=window_starts,
        )
        delta_div_over_j_window_means = _build_delta_div_over_j_window_means(
            slope=slope_reported,
            window_count=len(window_starts),
        )
        p2r_series_key = "Delta(p2r)_window_means" if baseline_join_enabled else "p2r_over_init_window_means"
        div_series_key = "Delta(div_over_J)_window_means" if baseline_join_enabled else "div_over_J_window_means"
        for series_name, series_values in (
            (p2r_series_key, delta_p2r_window_means),
            (div_series_key, delta_div_over_j_window_means),
        ):
            bad_values = [value for value in series_values if not math.isfinite(float(value))]
            if bad_values:
                raise CampaignError(
                    "failed_nan_policy_violation",
                    (
                        f"row={record['row_id']} {series_name} contains non-finite values "
                        f"under policy {nan_policy_id}: {bad_values}"
                    ),
                )

        tail_start = max(0, len(delta_div_over_j_window_means) - tail_windows)
        tail_values = delta_div_over_j_window_means[tail_start:]
        slope_from_series = _compute_ols_slope(tail_values)
        t_cross_from_series = _first_persistent_positive_window_start(
            values=delta_p2r_window_means,
            window_start_steps=window_starts,
            persistent_windows=persistent_windows,
        )
        t_cross_source = str(record.get("t_cross_source") or "row_result_metric")
        if t_cross_source == "deferred_to_2C":
            if t_cross_reported is not None:
                raise CampaignError(
                    "failed_scalar_inconsistency",
                    (
                        f"row={record['row_id']} has deferred t_cross_source but non-null reported value: "
                        f"{t_cross_reported}"
                    ),
                )
            t_cross_matches_reported = True
            t_cross_authoritative = t_cross_from_series
            t_cross_authoritative_source = "series"
        else:
            t_cross_matches_reported = (t_cross_reported == t_cross_from_series)
            if not t_cross_matches_reported:
                raise CampaignError(
                    "failed_scalar_inconsistency",
                    (
                        f"row={record['row_id']} t_cross mismatch under mode={T_CROSS_REPORTING_MODE}: "
                        f"reported={t_cross_reported} derived={t_cross_from_series}"
                    ),
                )
            t_cross_authoritative = t_cross_reported
            t_cross_authoritative_source = "reported_metric"

        if baseline_join_enabled:
            derived_scalars_payload = {
                "t_cross_reporting_mode": T_CROSS_REPORTING_MODE,
                "t_cross_p2r_reported": t_cross_reported,
                "t_cross_p2r_from_series": t_cross_from_series,
                "t_cross_p2r_authoritative": t_cross_authoritative,
                "t_cross_p2r_authoritative_source": t_cross_authoritative_source,
                "slope_tail_div_over_J_reported": slope_reported,
                "slope_tail_div_over_J_from_series": slope_from_series,
                "matches_reported_t_cross": t_cross_matches_reported,
                "matches_reported_slope": math.isclose(
                    slope_reported,
                    slope_from_series,
                    rel_tol=1e-9,
                    abs_tol=1e-12,
                ),
            }
            ranking_vector_payload = {
                "t_cross_p2r": t_cross_authoritative,
                "slope_tail_div_over_J": metrics.get("slope_tail_div_over_J"),
                "readback_guard_pass": metrics.get("readback_guard_pass"),
                "operator_shift_flag": metrics.get("operator_shift_flag"),
            }
        else:
            derived_scalars_payload = {
                "t_cross_reporting_mode": T_CROSS_REPORTING_MODE,
                "t_cross_p2r_row_intrinsic_reported": t_cross_reported,
                "t_cross_p2r_row_intrinsic_from_series": t_cross_from_series,
                "t_cross_p2r_row_intrinsic": t_cross_authoritative,
                "t_cross_p2r_row_intrinsic_source": t_cross_authoritative_source,
                "slope_tail_div_over_J_row_intrinsic_reported": slope_reported,
                "slope_tail_div_over_J_row_intrinsic_from_series": slope_from_series,
                "matches_reported_t_cross": t_cross_matches_reported,
                "matches_reported_slope": math.isclose(
                    slope_reported,
                    slope_from_series,
                    rel_tol=1e-9,
                    abs_tol=1e-12,
                ),
            }
            ranking_vector_payload = {
                "t_cross_p2r": None,
                "slope_tail_div_over_J": metrics.get("slope_tail_div_over_J"),
                "readback_guard_pass": metrics.get("readback_guard_pass"),
                "operator_shift_flag": metrics.get("operator_shift_flag"),
            }

        row_payload = {
            "row_id": record["row_id"],
            "row_kind": record["row_kind"],
            "seed": record["seed"],
            "pack_id": record["pack_id"],
            "baseline_row_id": baseline_row_id,
            "row_result_hash": record["row_result_hash"],
            "row_result_hash_raw": record["row_result_hash_raw"],
            "row_result_hash_policy_id": record["row_result_hash_policy_id"],
            "row_result_path": record["row_result_path"],
            "horizon_steps": horizon_steps,
            "analysis_bundle_lineage_id": record["analysis_bundle_lineage_id"],
            "analysis_bundle": lock_analysis_bundle,
            "window_series": {
                "window_policy_id": lock_analysis_bundle["window_policy_id"],
                "window_start_steps": window_starts,
                p2r_series_key: delta_p2r_window_means,
                div_series_key: delta_div_over_j_window_means,
                "tail_window_slice": {
                    "tail_windows": tail_windows,
                    "start_index": tail_start,
                    "values": tail_values,
                },
            },
            "derived_scalars": derived_scalars_payload,
            "ranking_vector": ranking_vector_payload,
            "delta_convention": delta_convention_default,
            "nan_policy_id": nan_policy_id,
            "missing_metric_policy_id": missing_metric_policy_id,
        }
        rows_payload.append(row_payload)
        csv_rows.append(
            {
                "row_id": row_payload["row_id"],
                "row_kind": row_payload["row_kind"],
                "seed": row_payload["seed"],
                "baseline_row_id": row_payload["baseline_row_id"],
                "window_count": len(window_starts),
                "t_cross_p2r_reported": t_cross_reported,
                "t_cross_p2r_from_series": t_cross_from_series,
                "slope_tail_div_over_J_reported": slope_reported,
                "slope_tail_div_over_J_from_series": slope_from_series,
                "delta_p2r_tail": delta_p2r_tail,
                "row_result_hash": row_payload["row_result_hash"],
                "row_result_path": row_payload["row_result_path"],
            }
        )

    scalar_series_payload = {
        "schema_id": "p18_scalar_series_v1",
        "subiter_id": subiter_id,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": prereq_1a["envelope_hash"],
        "row_plan_hash": row_plan_hash or digest_row_plan_hash,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": _bundle_hashes_view(bundle_hashes),
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "source_mode": ("baseline_fallback" if one_c_baseline_fail_fallback else "stage1_rows"),
        "fallback_reason": ("failed_baseline_health" if one_c_baseline_fail_fallback else None),
        "row_scope": ("baseline_only" if one_c_baseline_fail_fallback else "runnable_rows"),
        "analysis_bundle": lock_analysis_bundle,
        "delta_convention": (
            delta_convention_default
            if not baseline_join_enabled
            else str(scalar_policy_payload.get("delta_convention") or delta_convention_default)
        ),
        "window_policy": {
            "window_policy_id": lock_analysis_bundle["window_policy_id"],
            "window_count": EQUAL10_WINDOW_COUNT,
            "window_rule": "equal10_over_total_steps",
        },
        "scalar_policy": {
            "scalar_policy_id": scalar_policy_id,
            "slope_method_id": lock_analysis_bundle["slope_method_id"],
            "crossover_persistence_id": lock_analysis_bundle["crossover_persistence_id"],
            "t_cross_persistence_windows": persistent_windows,
            "tail_windows": tail_windows,
            "t_cross_reporting_mode": T_CROSS_REPORTING_MODE,
        },
        "rows": rows_payload,
    }
    scalar_series_payload["row_count"] = len(rows_payload)
    scalar_series_payload["scalar_series_hash"] = sha256_json(
        {
            "analysis_bundle_lineage_id": lineage,
            "rows": rows_payload,
        }
    )
    write_json(scalar_series_path, scalar_series_payload)
    derived_scalars_path: Path | None = None
    if subiter_id == "2C2":
        derived_scalars_path = reports_dir / "2C2.derived_scalars.json"
        write_json(
            derived_scalars_path,
            {
                "schema_id": "p18_derived_scalars_v1",
                "subiter_id": subiter_id,
                "campaign_id": lock_payload.get("campaign_id"),
                "manifest_hash": prereq_1a["manifest_hash"],
                "analysis_bundle_lineage_id": lineage,
                "row_plan_hash": row_plan_hash or digest_row_plan_hash,
                "promotion_report_hash": promotion_report_hash,
                "bundle_hashes": _bundle_hashes_view(bundle_hashes),
                "execution_mode": EXECUTION_MODE,
                "simulator_executed": SIMULATOR_EXECUTED,
                "rows": [
                    {
                        "row_id": row["row_id"],
                        "row_kind": row["row_kind"],
                        "seed": row["seed"],
                        "baseline_row_id": row["baseline_row_id"],
                        "derived_scalars": row["derived_scalars"],
                    }
                    for row in rows_payload
                ],
            },
        )
    promotion_sort_key_policy_id = str(promotion_report_payload.get("sort_key_policy_id") or "")
    promotion_sort_key_fields = list(promotion_report_payload.get("sort_key_fields") or [])
    promotion_t_cross_sort_sentinel = promotion_report_payload.get("t_cross_sort_sentinel")
    promotion_t_cross_stage_run_usage = str(
        promotion_report_payload.get("t_cross_stage_run_usage") or ""
    )

    analysis_bundle_resolved_payload = {
        "schema_id": "p18_analysis_bundle_resolved_v1",
        "subiter_id": subiter_id,
        "status": "pass",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": prereq_1a["envelope_hash"],
        "row_plan_hash": row_plan_hash or digest_row_plan_hash,
        "promotion_report_hash": promotion_report_hash,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "source_mode": ("baseline_fallback" if one_c_baseline_fail_fallback else "stage1_rows"),
        "fallback_reason": ("failed_baseline_health" if one_c_baseline_fail_fallback else None),
        "row_scope": ("baseline_only" if one_c_baseline_fail_fallback else "runnable_rows"),
        "analysis_bundle": lock_analysis_bundle,
        "analysis_bundle_hash": sha256_json(lock_analysis_bundle),
        "bundle_hashes": _bundle_hashes_view(bundle_hashes),
        "scalar_policy_manifest": {
            "path": str(scalar_policy_path.resolve()),
            "schema_id": scalar_policy_id,
            "hash": sha256_json(scalar_policy_payload),
        },
        "policy_ids": {
            "nan_policy_id": nan_policy_id,
            "missing_metric_policy_id": missing_metric_policy_id,
            "analysis_lineage_policy_id": analysis_lineage_policy_id,
        },
        "null_sentinel_policy": {
            "t_cross_null_means": T_CROSS_NULL_MEANS,
            "t_cross_sort_sentinel": promotion_t_cross_sort_sentinel,
            "sort_key_policy_id": promotion_sort_key_policy_id,
            "sort_key_fields": promotion_sort_key_fields,
            "t_cross_stage_run_usage": promotion_t_cross_stage_run_usage,
            "t_cross_reporting_mode": T_CROSS_REPORTING_MODE,
        },
        "scalar_consistency_policy": {
            "policy_id": "p18_scalar_consistency_v1",
            "t_cross_must_match_series": True,
            "failure_code": "failed_scalar_inconsistency",
            "t_cross_reporting_mode": T_CROSS_REPORTING_MODE,
        },
        "lineage_gate": {
            "allow_cross_lineage_aggregation": allow_cross_lineage_aggregation,
            "observed_lineage_ids": sorted(observed_lineages),
            "status": "pass",
        },
        "scalar_series_path": scalar_series_relpath,
    }
    write_json(analysis_bundle_resolved_path, analysis_bundle_resolved_payload)
    if baseline_join_enabled:
        write_json(reports_dir / "analysis_bundle.json", analysis_bundle_resolved_payload)

    equal10_csv_path.parent.mkdir(parents=True, exist_ok=True)
    with equal10_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "row_id",
                "row_kind",
                "seed",
                "baseline_row_id",
                "window_count",
                "t_cross_p2r_reported",
                "t_cross_p2r_from_series",
                "slope_tail_div_over_J_reported",
                "slope_tail_div_over_J_from_series",
                "delta_p2r_tail",
                "row_result_hash",
                "row_result_path",
            ],
        )
        writer.writeheader()
        for row in csv_rows:
            writer.writerow(row)
    if subiter_id == "2C1":
        equal10_csv_mirror_path = reports_dir / "equal10_metrics.csv"
        if equal10_csv_mirror_path != equal10_csv_path:
            with equal10_csv_mirror_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "row_id",
                        "row_kind",
                        "seed",
                        "baseline_row_id",
                        "window_count",
                        "t_cross_p2r_reported",
                        "t_cross_p2r_from_series",
                        "slope_tail_div_over_J_reported",
                        "slope_tail_div_over_J_from_series",
                        "delta_p2r_tail",
                        "row_result_hash",
                        "row_result_path",
                    ],
                )
                writer.writeheader()
                for row in csv_rows:
                    writer.writerow(row)

    event_window_payload = {
        "schema_id": "p18_event_window_report_v1",
        "subiter_id": subiter_id,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "ranking_eligible": False,
        "derived_from": ("t_cross_p2r" if baseline_join_enabled else "t_cross_p2r_row_intrinsic"),
        "t_cross_reporting_mode": T_CROSS_REPORTING_MODE,
        "rows": [
            {
                "row_id": row["row_id"],
                "t_cross_p2r_reported": row["derived_scalars"].get("t_cross_p2r_reported"),
                "t_cross_p2r_from_series": row["derived_scalars"].get("t_cross_p2r_from_series"),
                "t_cross_p2r_row_intrinsic_reported": row["derived_scalars"].get("t_cross_p2r_row_intrinsic_reported"),
                "t_cross_p2r_row_intrinsic_from_series": row["derived_scalars"].get("t_cross_p2r_row_intrinsic_from_series"),
                "matches_reported_t_cross": row["derived_scalars"]["matches_reported_t_cross"],
                "window_start_steps": row["window_series"]["window_start_steps"],
            }
            for row in rows_payload
        ],
    }
    write_json(event_window_report_path, event_window_payload)
    if subiter_id == "2C1":
        event_window_mirror_path = reports_dir / "event_window_report.json"
        if event_window_mirror_path != event_window_report_path:
            write_json(event_window_mirror_path, event_window_payload)

    evidence_payload = {
        "schema_id": "p18_iter2c_evidence_v1",
        "subiter_id": subiter_id,
        "status": "pass",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "row_plan_hash": row_plan_hash or digest_row_plan_hash,
        "promotion_report_hash": promotion_report_hash,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "source_mode": ("baseline_fallback" if one_c_baseline_fail_fallback else "stage1_rows"),
        "fallback_reason": ("failed_baseline_health" if one_c_baseline_fail_fallback else None),
        "row_scope": ("baseline_only" if one_c_baseline_fail_fallback else "runnable_rows"),
        "artifacts": {
            "analysis_bundle_resolved": str(analysis_bundle_resolved_path),
            "scalar_series": str(scalar_series_path),
            "equal10_metrics_csv": str(equal10_csv_path),
            "event_window_report": str(event_window_report_path),
            "derived_scalars": (str(derived_scalars_path) if derived_scalars_path else None),
            "done_marker_checks": str(reports_dir / f"{subiter_id}.done_marker_checks.json"),
        },
        "row_count": len(rows_payload),
        "scalar_series_hash": scalar_series_payload["scalar_series_hash"],
        "policy_ids": analysis_bundle_resolved_payload["policy_ids"],
    }
    write_json(evidence_path, evidence_payload)

    done_payload = {
        "subiter_id": subiter_id,
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "scalar_series_hash": scalar_series_payload["scalar_series_hash"],
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
    }
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id=subiter_id)
    done_marker_checks_path = reports_dir / f"{subiter_id}.done_marker_checks.json"
    write_json(
        done_marker_checks_path,
        {
            "schema_id": "p18_iter2c_done_marker_checks_v1",
            "subiter_id": subiter_id,
            "checks": [
                {
                    "subiter_id": subiter_id,
                    "has_done": done_path.exists(),
                    "has_failure": (reports_dir / f"{subiter_id}.failure.json").exists(),
                    "done_path": done_relpath,
                    "failure_path": _path_to_relpath_str(
                        reports_dir / f"{subiter_id}.failure.json",
                        root=out_dir,
                    ),
                }
            ],
        },
    )

    return {
        "command": "run_p18_campaign",
        "phase": phase_label,
        "campaign_id": str(lock_payload.get("campaign_id")),
        "analysis_bundle_resolved_path": str(analysis_bundle_resolved_path),
        "scalar_series_path": str(scalar_series_path),
        "equal10_metrics_csv_path": str(equal10_csv_path),
        "event_window_report_path": str(event_window_report_path),
        "evidence_path": str(evidence_path),
        "done_path": str(done_path),
        "done_path_rel": done_relpath,
        "analysis_bundle_resolved_relpath": analysis_bundle_resolved_relpath,
        "scalar_series_relpath": scalar_series_relpath,
        "equal10_metrics_csv_relpath": equal10_csv_relpath,
        "event_window_report_relpath": event_window_report_relpath,
        "evidence_relpath": evidence_relpath,
        "done_marker_checks_path": str(done_marker_checks_path),
        "manifest_hash": prereq_1a["manifest_hash"],
    }


def _phase_operator_diagnostics_exploration(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    prereq_1a = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    _assert_subiter_done_prereq(
        out_dir=out_dir,
        subiter_id="1B",
        manifest_hash=prereq_1a["manifest_hash"],
        analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
        failure_code="failed_prerequisite_mismatch_2D1",
    )
    two_c1_done = _assert_subiter_done_prereq(
        out_dir=out_dir,
        subiter_id="2C1",
        manifest_hash=prereq_1a["manifest_hash"],
        analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
        failure_code="failed_prerequisite_mismatch_2D1",
    )
    expected_bundle_hashes = _assert_lock_bundle_integrity(lock_payload)

    required_artifacts = {
        "scalar_series": reports_dir / "2C1.scalar_series.json",
        "analysis_bundle_resolved": reports_dir / "2C1.analysis_bundle_resolved.json",
    }
    for label, path in required_artifacts.items():
        if not path.exists():
            raise CampaignError(
                "failed_prerequisite_mismatch_2D1",
                f"Missing required 2D1 artifact '{label}': {path}",
            )

    scalar_series_payload = _load_required_json(
        required_artifacts["scalar_series"],
        "failed_prerequisite_mismatch_2D1",
        "2C1 scalar series payload",
    )
    analysis_bundle_resolved_payload = _load_required_json(
        required_artifacts["analysis_bundle_resolved"],
        "failed_prerequisite_mismatch_2D1",
        "2C1 analysis bundle resolved payload",
    )

    for name, payload in (
        ("2C1.scalar_series.json", scalar_series_payload),
        ("2C1.analysis_bundle_resolved.json", analysis_bundle_resolved_payload),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash and payload_manifest_hash != prereq_1a["manifest_hash"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D1",
                (
                    f"{name} manifest_hash mismatch: expected={prereq_1a['manifest_hash']} "
                    f"observed={payload_manifest_hash}"
                ),
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage and payload_lineage != prereq_1a["analysis_bundle_lineage_id"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D1",
                (
                    f"{name} analysis_bundle_lineage_id mismatch: "
                    f"expected={prereq_1a['analysis_bundle_lineage_id']} observed={payload_lineage}"
                ),
            )
        observed_bundle_hashes = _bundle_hashes_view(payload.get("bundle_hashes"))
        if all(observed_bundle_hashes.values()) and observed_bundle_hashes != _bundle_hashes_view(expected_bundle_hashes):
            raise CampaignError(
                "failed_prerequisite_mismatch_2D1",
                (
                    f"{name} bundle_hashes mismatch: expected={_bundle_hashes_view(expected_bundle_hashes)} "
                    f"observed={observed_bundle_hashes}"
                ),
            )

    runtime_policy_ids = _runtime_policy_ids_from_lock(
        lock_payload=lock_payload,
        failure_code="failed_prerequisite_mismatch_2D1",
    )
    sim_family = str(lock_payload.get("sim_family") or "").strip().lower()
    operator_policy_id = str(
        (
            runtime_policy_ids.get("v19_operator_regime_policy_id")
            if sim_family == "v19"
            else runtime_policy_ids.get("operator_regime_policy_id")
        )
        or runtime_policy_ids.get("operator_regime_policy_id")
        or OPERATOR_REGIME_POLICY_ID_DEFAULT
    )
    policy_path, operator_policy = _resolve_manifest_by_schema_id(
        schema_id=operator_policy_id,
        search_roots=[
            Path("experiments/scripts/manifests"),
            args.manifest.resolve().parent,
        ],
    )

    required_metric_names = operator_policy.get("required_metrics")
    if not isinstance(required_metric_names, list) or not required_metric_names:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D1",
            f"{policy_path}: required_metrics must be a non-empty list",
        )
    required_metric_names = [str(item) for item in required_metric_names if str(item)]
    metric_tolerances_cfg = operator_policy.get("metric_tolerances")
    if not isinstance(metric_tolerances_cfg, dict):
        metric_tolerances_cfg = {}
    status_labels_cfg = operator_policy.get("status_labels")
    if not isinstance(status_labels_cfg, dict):
        status_labels_cfg = {}
    stable_label = str(status_labels_cfg.get("stable") or "stable")
    shifted_label = str(status_labels_cfg.get("shifted") or "shifted")
    missing_label = str(status_labels_cfg.get("missing_metrics") or "missing_metrics")
    missing_baseline_label = str(status_labels_cfg.get("missing_baseline") or "missing_baseline")

    threshold_bundle_path_raw = str((lock_payload.get("threshold_bundle") or {}).get("bundle_path") or "")
    if not threshold_bundle_path_raw:
        raise CampaignError(
            "failed_lock_bundle_integrity",
            "threshold_bundle.bundle_path missing in lock manifest",
        )
    threshold_payload = _load_required_json(
        Path(threshold_bundle_path_raw),
        "failed_lock_bundle_integrity",
        "threshold bundle payload",
    )
    operator_shift_band = threshold_payload.get("operator_regime_shift_max") or {}
    default_abs_tol = _to_float_or_default(operator_shift_band.get("abs"), 0.0)
    default_rel_tol = _to_float_or_default(operator_shift_band.get("rel"), 0.0)
    missing_metric_policy_id = str(runtime_policy_ids.get("missing_metric_policy_id") or "")

    scalar_window = scalar_series_payload.get("window_policy") or {}
    window_count = int(scalar_window.get("window_count") or EQUAL10_WINDOW_COUNT)
    if window_count < 1:
        window_count = EQUAL10_WINDOW_COUNT

    scalar_rows = scalar_series_payload.get("rows")
    if not isinstance(scalar_rows, list) or not scalar_rows:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D1",
            "2C1 scalar series rows must be a non-empty list",
        )

    pack_id_default = str(lock_payload.get("pack_id") or lock_payload.get("campaign_id") or "")
    envelope_hash = prereq_1a["envelope_hash"]
    lineage = prereq_1a["analysis_bundle_lineage_id"]
    sim_identity = _sim_identity_from_lock_payload(lock_payload=lock_payload)
    baseline_by_key: dict[tuple[str, int, str, str], dict[str, Any]] = {}
    for row in scalar_rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("row_kind") or "") != "baseline":
            continue
        key = _operator_baseline_key_from_seed_row(
            row=row,
            envelope_hash=envelope_hash,
            analysis_bundle_lineage_id=lineage,
            pack_id_default=pack_id_default,
        )
        incumbent = baseline_by_key.get(key)
        if incumbent is None or str(row.get("row_id") or "") < str(incumbent.get("row_id") or ""):
            baseline_by_key[key] = row

    baseline_metrics_cache: dict[str, dict[str, Any]] = {}
    operator_series_rows: list[dict[str, Any]] = []
    verdict_rows: list[dict[str, Any]] = []
    operator_histogram: Counter[str] = Counter()

    for scalar_row in sorted(
        [row for row in scalar_rows if isinstance(row, dict)],
        key=lambda item: (int(item.get("seed") or 0), str(item.get("row_kind") or ""), str(item.get("row_id") or "")),
    ):
        row_id = str(scalar_row.get("row_id") or "")
        if not row_id:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D1",
                "2C1 scalar row missing row_id",
            )
        row_result_path_raw = scalar_row.get("row_result_path")
        if not isinstance(row_result_path_raw, str) or not row_result_path_raw:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D1",
                f"row_id={row_id} missing row_result_path in 2C1 scalar rows",
            )
        row_result_path = Path(row_result_path_raw)
        row_result_payload = _load_required_json(
            row_result_path,
            "failed_prerequisite_mismatch_2D1",
            f"row_result payload {row_id}",
        )
        metrics = row_result_payload.get("metrics")
        if not isinstance(metrics, dict):
            raise CampaignError(
                "failed_missing_operator_metric",
                f"row_id={row_id} row_result.metrics must be object",
            )

        row_kind = str(scalar_row.get("row_kind") or row_result_payload.get("row_kind") or "")
        seed_value = int(
            scalar_row.get("seed")
            if scalar_row.get("seed") is not None
            else (row_result_payload.get("seed") or 0)
        )
        baseline_key = _operator_baseline_key_from_seed_row(
            row=scalar_row,
            envelope_hash=envelope_hash,
            analysis_bundle_lineage_id=lineage,
            pack_id_default=pack_id_default,
        )
        baseline_scalar_row = baseline_by_key.get(baseline_key)
        baseline_row_id = str(baseline_scalar_row.get("row_id") or "") if baseline_scalar_row else ""
        baseline_metrics: dict[str, Any] = {}
        if baseline_scalar_row is not None:
            if baseline_row_id in baseline_metrics_cache:
                baseline_metrics = baseline_metrics_cache[baseline_row_id]
            else:
                baseline_row_result_path_raw = baseline_scalar_row.get("row_result_path")
                if not isinstance(baseline_row_result_path_raw, str) or not baseline_row_result_path_raw:
                    raise CampaignError(
                        "failed_missing_seed_baseline",
                        f"baseline row missing row_result_path for baseline_row_id={baseline_row_id}",
                    )
                baseline_payload = _load_required_json(
                    Path(baseline_row_result_path_raw),
                    "failed_missing_seed_baseline",
                    f"baseline row_result payload {baseline_row_id}",
                )
                baseline_metrics_obj = baseline_payload.get("metrics") or {}
                if not isinstance(baseline_metrics_obj, dict):
                    raise CampaignError(
                        "failed_missing_seed_baseline",
                        f"baseline row_result.metrics must be object for baseline_row_id={baseline_row_id}",
                    )
                baseline_metrics_cache[baseline_row_id] = baseline_metrics_obj
                baseline_metrics = baseline_metrics_obj

        per_metric_series: dict[str, Any] = {}
        blocking_constraints: list[dict[str, Any]] = []
        missing_metrics: list[str] = []
        shifted_metrics: list[str] = []
        for metric_name in required_metric_names:
            observed_raw = metrics.get(metric_name)
            expected_raw = baseline_metrics.get(metric_name) if baseline_metrics else None
            metric_tol_cfg = metric_tolerances_cfg.get(metric_name)
            if not isinstance(metric_tol_cfg, dict):
                metric_tol_cfg = {}
            abs_tol = _to_float_or_default(metric_tol_cfg.get("abs"), default_abs_tol)
            rel_tol = _to_float_or_default(metric_tol_cfg.get("rel"), default_rel_tol)

            metric_status = stable_label
            observed_value = None
            expected_value = None
            delta = None
            allowed_delta = None

            if baseline_scalar_row is None and row_kind != "baseline":
                metric_status = missing_baseline_label
            elif observed_raw is None or expected_raw is None:
                metric_status = missing_label
                missing_metrics.append(metric_name)
            elif isinstance(observed_raw, bool) or isinstance(expected_raw, bool):
                metric_status = missing_label
                missing_metrics.append(metric_name)
            elif not isinstance(observed_raw, (int, float)) or not isinstance(expected_raw, (int, float)):
                metric_status = missing_label
                missing_metrics.append(metric_name)
            elif not math.isfinite(float(observed_raw)) or not math.isfinite(float(expected_raw)):
                metric_status = missing_label
                missing_metrics.append(metric_name)
            else:
                observed_value = float(observed_raw)
                expected_value = float(expected_raw)
                delta = abs(observed_value - expected_value)
                allowed_delta = abs_tol + rel_tol * abs(expected_value)
                if delta > allowed_delta:
                    metric_status = shifted_label
                    shifted_metrics.append(metric_name)
                    blocking_constraints.append(
                        {
                            "rule_id": "p18_operator_regime_shift_threshold_v1",
                            "metric": metric_name,
                            "expected": expected_value,
                            "observed": observed_value,
                            "delta": delta,
                            "allowed_delta": allowed_delta,
                            "abs_tol": abs_tol,
                            "rel_tol": rel_tol,
                        }
                    )

            per_metric_series[metric_name] = {
                "status": metric_status,
                "tail_mean": observed_value,
                "baseline_tail_mean": expected_value,
                "delta": delta,
                "allowed_delta": allowed_delta,
                "abs_tol": abs_tol,
                "rel_tol": rel_tol,
                "per_window": (
                    _build_constant_window_series(value=observed_value, window_count=window_count)
                    if observed_value is not None
                    else []
                ),
                "baseline_per_window": (
                    _build_constant_window_series(value=expected_value, window_count=window_count)
                    if expected_value is not None
                    else []
                ),
            }

        regime_status = stable_label
        if baseline_scalar_row is None and row_kind != "baseline":
            regime_status = missing_baseline_label
        elif missing_metrics:
            regime_status = missing_label
        elif shifted_metrics:
            regime_status = shifted_label
        regime_shift_flag = regime_status == shifted_label
        operator_histogram[regime_status] += 1

        row_result_hash_record = _row_result_hash_record_from_path(
            path=row_result_path,
            failure_code="failed_prerequisite_mismatch_2D1",
            label=f"row_result hash payload {row_id}",
        )
        operator_series_rows.append(
            {
                "row_id": row_id,
                "row_kind": row_kind,
                "seed": seed_value,
                "baseline_row_id": (baseline_row_id or None),
                "status": regime_status,
                "operator_metrics": per_metric_series,
                "row_result_path": str(row_result_path.resolve()),
                "row_result_hash": row_result_hash_record["row_result_hash"],
                "row_result_hash_raw": row_result_hash_record["row_result_hash_raw"],
                "row_result_hash_policy_id": row_result_hash_record["row_result_hash_policy_id"],
                "operator_mode": "exploration_non_claim",
                "claim_eligible": False,
            }
        )
        verdict_rows.append(
            {
                "row_id": row_id,
                "row_kind": row_kind,
                "seed": seed_value,
                "baseline_row_id": (baseline_row_id or None),
                "operator_regime_status": regime_status,
                "operator_regime_shift_flag": regime_shift_flag,
                "missing_metrics": missing_metrics,
                "shifted_metrics": shifted_metrics,
                "blocking_constraints": blocking_constraints,
                "operator_mode": "exploration_non_claim",
                "claim_eligible": False,
            }
        )

    row_plan_hash = str(two_c1_done.get("row_plan_hash") or scalar_series_payload.get("row_plan_hash") or "")
    bundle_hashes = _bundle_hashes_view(expected_bundle_hashes)

    operator_series_path = reports_dir / "2D1.operator_series.json"
    operator_verdict_path = reports_dir / "2D1.operator_regime_verdict.json"
    operator_metrics_csv_path = reports_dir / "2D1.operator_metrics.csv"
    evidence_path = reports_dir / "2D1.evidence.json"
    done_path = reports_dir / "2D1.done.json"
    done_marker_checks_path = reports_dir / "2D1.done_marker_checks.json"

    operator_series_payload = {
        "schema_id": "p18_operator_series_v1",
        "subiter_id": "2D1",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "row_plan_hash": row_plan_hash,
        "bundle_hashes": bundle_hashes,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "operator_regime_policy_id": str(operator_policy.get("operator_regime_policy_id") or operator_policy_id),
        "operator_mode": "exploration_non_claim",
        "claim_eligible": False,
        "rows": operator_series_rows,
        "operator_regime_histogram": dict(sorted(operator_histogram.items())),
    }
    write_json(operator_series_path, operator_series_payload)

    operator_verdict_payload = {
        "schema_id": "p18_operator_regime_verdict_v1",
        "subiter_id": "2D1",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "row_plan_hash": row_plan_hash,
        "bundle_hashes": bundle_hashes,
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "operator_regime_policy_id": str(operator_policy.get("operator_regime_policy_id") or operator_policy_id),
        "operator_mode": "exploration_non_claim",
        "claim_eligible": False,
        "rows": verdict_rows,
        "operator_regime_histogram": dict(sorted(operator_histogram.items())),
    }
    write_json(operator_verdict_path, operator_verdict_payload)

    with operator_metrics_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "row_id",
                "row_kind",
                "seed",
                "baseline_row_id",
                "operator_regime_status",
                "operator_regime_shift_flag",
                "J_clamp_hit_fraction",
                "dt_adv_fallback_fraction",
                "operator_mode",
            ],
        )
        writer.writeheader()
        for row in verdict_rows:
            metrics_row = next(
                (item for item in operator_series_rows if str(item.get("row_id") or "") == str(row["row_id"])),
                None,
            )
            operator_metrics = (metrics_row or {}).get("operator_metrics") or {}
            writer.writerow(
                {
                    "row_id": row["row_id"],
                    "row_kind": row["row_kind"],
                    "seed": row["seed"],
                    "baseline_row_id": row["baseline_row_id"] or "",
                    "operator_regime_status": row["operator_regime_status"],
                    "operator_regime_shift_flag": row["operator_regime_shift_flag"],
                    "J_clamp_hit_fraction": ((operator_metrics.get("J_clamp_hit_fraction") or {}).get("tail_mean")),
                    "dt_adv_fallback_fraction": ((operator_metrics.get("dt_adv_fallback_fraction") or {}).get("tail_mean")),
                    "operator_mode": "exploration_non_claim",
                }
            )

    evidence_payload = {
        "schema_id": "p18_iter2d_exploration_evidence_v1",
        "subiter_id": "2D1",
        "status": "pass",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "row_plan_hash": row_plan_hash,
        "bundle_hashes": bundle_hashes,
        "operator_mode": "exploration_non_claim",
        "claim_eligible": False,
        "artifacts": {
            "operator_series": str(operator_series_path),
            "operator_regime_verdict": str(operator_verdict_path),
            "operator_metrics_csv": str(operator_metrics_csv_path),
            "source_scalar_series": str(required_artifacts["scalar_series"]),
            "source_analysis_bundle_resolved": str(required_artifacts["analysis_bundle_resolved"]),
            "operator_policy_path": str(policy_path.resolve()),
        },
        "operator_regime_histogram": dict(sorted(operator_histogram.items())),
    }
    write_json(evidence_path, evidence_payload)

    done_payload = {
        "subiter_id": "2D1",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "sim_identity": _sim_identity_from_lock_payload(lock_payload=lock_payload),
        "row_plan_hash": row_plan_hash,
        "operator_mode": "exploration_non_claim",
        "claim_eligible": False,
    }
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id="2D1")

    write_json(
        done_marker_checks_path,
        {
            "schema_id": "p18_iter2d_done_marker_checks_v1",
            "subiter_id": "2D1",
            "checks": [
                {
                    "subiter_id": "2D1",
                    "has_done": done_path.exists(),
                    "has_failure": (reports_dir / "2D1.failure.json").exists(),
                    "done_path": _path_to_relpath_str(done_path, root=out_dir),
                    "failure_path": _path_to_relpath_str(reports_dir / "2D1.failure.json", root=out_dir),
                }
            ],
        },
    )

    return {
        "command": "run_p18_campaign",
        "phase": "operator-diagnostics-exploration",
        "campaign_id": str(lock_payload.get("campaign_id")),
        "operator_series_path": str(operator_series_path),
        "operator_verdict_path": str(operator_verdict_path),
        "operator_metrics_csv_path": str(operator_metrics_csv_path),
        "evidence_path": str(evidence_path),
        "done_path": str(done_path),
        "manifest_hash": prereq_1a["manifest_hash"],
    }


def _phase_operator_diagnostics(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"
    stage1_rows_path = out_dir / "stage1_fast" / "rows.json"

    lock_payload = _load_required_json(
        args.manifest.resolve(),
        "failed_manifest_validation",
        "lock manifest",
    )
    prereq_1a = _assert_1a_prereq(lock_payload=lock_payload, out_dir=out_dir)
    _assert_claim_path_enabled(
        reports_dir=reports_dir,
        lock_payload=lock_payload,
        prereq_failure_code="failed_prerequisite_mismatch_1C",
        phase_label="operator-diagnostics",
    )
    prereq_done_payloads: dict[str, dict[str, Any]] = {}
    for subiter in ("1B", "1C", "1D", "2A", "2B", "2C"):
        prereq_done_payloads[subiter] = _assert_subiter_done_prereq(
            out_dir=out_dir,
            subiter_id=subiter,
            manifest_hash=prereq_1a["manifest_hash"],
            analysis_bundle_lineage_id=prereq_1a["analysis_bundle_lineage_id"],
            failure_code="failed_prerequisite_mismatch_2D",
        )
    expected_bundle_hashes = _assert_lock_bundle_integrity(lock_payload)

    required_artifacts = {
        "stage1_rows": stage1_rows_path,
        "seed_matrix": reports_dir / "2A.seed_matrix.json",
        "robustness_verdict": reports_dir / "2A.robustness_verdict.json",
        "taxonomy": reports_dir / "2B.taxonomy.json",
        "taxonomy_summary": reports_dir / "taxonomy_summary.json",
        "taxonomy_determinism": reports_dir / "2B.determinism.json",
        "taxonomy_evidence": reports_dir / "2B.evidence.json",
        "taxonomy_done": reports_dir / "2B.done.json",
        "scalar_series": reports_dir / "2C.scalar_series.json",
        "analysis_bundle_resolved": reports_dir / "2C.analysis_bundle_resolved.json",
        "promotion_report": reports_dir / "promotion_report.json",
        "campaign_verdict": reports_dir / "campaign_verdict.json",
        "campaign_digest": reports_dir / "campaign_digest.json",
    }
    for label, path in required_artifacts.items():
        if not path.exists():
            raise CampaignError(
                "failed_prerequisite_mismatch_2D",
                f"Missing required 2D artifact '{label}': {path}",
            )

    stage1_rows_payload = _load_required_json(
        required_artifacts["stage1_rows"],
        "failed_prerequisite_mismatch_2D",
        "stage1 rows payload",
    )
    seed_matrix_payload = _load_required_json(
        required_artifacts["seed_matrix"],
        "failed_prerequisite_mismatch_2D",
        "2A seed matrix payload",
    )
    robustness_verdict_payload = _load_required_json(
        required_artifacts["robustness_verdict"],
        "failed_prerequisite_mismatch_2D",
        "2A robustness verdict payload",
    )
    taxonomy_payload = _load_required_json(
        required_artifacts["taxonomy"],
        "failed_prerequisite_mismatch_2D",
        "2B taxonomy payload",
    )
    taxonomy_summary_payload = _load_required_json(
        required_artifacts["taxonomy_summary"],
        "failed_prerequisite_mismatch_2D",
        "2B taxonomy summary payload",
    )
    taxonomy_determinism_payload = _load_required_json(
        required_artifacts["taxonomy_determinism"],
        "failed_prerequisite_mismatch_2D",
        "2B taxonomy determinism payload",
    )
    taxonomy_evidence_payload = _load_required_json(
        required_artifacts["taxonomy_evidence"],
        "failed_prerequisite_mismatch_2D",
        "2B taxonomy evidence payload",
    )
    scalar_series_payload = _load_required_json(
        required_artifacts["scalar_series"],
        "failed_prerequisite_mismatch_2D",
        "2C scalar series payload",
    )
    analysis_bundle_resolved_payload = _load_required_json(
        required_artifacts["analysis_bundle_resolved"],
        "failed_prerequisite_mismatch_2D",
        "2C analysis bundle resolved payload",
    )
    promotion_report_payload = _load_required_json(
        required_artifacts["promotion_report"],
        "failed_prerequisite_mismatch_2D",
        "promotion report payload",
    )
    campaign_verdict_payload = _load_required_json(
        required_artifacts["campaign_verdict"],
        "failed_prerequisite_mismatch_2D",
        "campaign verdict payload",
    )
    campaign_digest_payload = _load_required_json(
        required_artifacts["campaign_digest"],
        "failed_prerequisite_mismatch_2D",
        "campaign digest payload",
    )

    for name, payload in (
        ("stage1_fast/rows.json", stage1_rows_payload),
        ("2A.seed_matrix.json", seed_matrix_payload),
        ("2A.robustness_verdict.json", robustness_verdict_payload),
        ("2B.taxonomy.json", taxonomy_payload),
        ("2C.scalar_series.json", scalar_series_payload),
        ("2C.analysis_bundle_resolved.json", analysis_bundle_resolved_payload),
        ("promotion_report.json", promotion_report_payload),
        ("campaign_verdict.json", campaign_verdict_payload),
        ("campaign_digest.json", campaign_digest_payload),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash and payload_manifest_hash != prereq_1a["manifest_hash"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D",
                f"{name} manifest_hash mismatch: expected={prereq_1a['manifest_hash']} observed={payload_manifest_hash}",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage and payload_lineage != prereq_1a["analysis_bundle_lineage_id"]:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D",
                f"{name} analysis_bundle_lineage_id mismatch: expected={prereq_1a['analysis_bundle_lineage_id']} observed={payload_lineage}",
            )

    one_c_done = prereq_done_payloads["1C"]
    row_plan_hash_1c = str(one_c_done.get("row_plan_hash") or "")
    row_plan_hash_digest = str(campaign_digest_payload.get("row_plan_hash") or "")
    row_plan_hash_verdict = str(campaign_verdict_payload.get("row_plan_hash") or "")
    if row_plan_hash_1c and row_plan_hash_digest and row_plan_hash_1c != row_plan_hash_digest:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            (
                "1C/campaign_digest row_plan_hash mismatch: "
                f"1C={row_plan_hash_1c} digest={row_plan_hash_digest}"
            ),
        )
    if row_plan_hash_1c and row_plan_hash_verdict and row_plan_hash_1c != row_plan_hash_verdict:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            (
                "1C/campaign_verdict row_plan_hash mismatch: "
                f"1C={row_plan_hash_1c} verdict={row_plan_hash_verdict}"
            ),
        )
    row_plan_hash_effective = row_plan_hash_1c or row_plan_hash_digest or row_plan_hash_verdict

    expected_promotion_hash = _normalized_json_hash(promotion_report_payload)
    digest_promotion_hash = str(campaign_digest_payload.get("promotion_report_hash") or "")
    if digest_promotion_hash and digest_promotion_hash != expected_promotion_hash:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            (
                "campaign_digest promotion_report_hash mismatch against normalized promotion report hash: "
                f"digest={digest_promotion_hash} normalized={expected_promotion_hash}"
            ),
        )

    operator_cfg = lock_payload.get("operator_regime") or {}
    if not isinstance(operator_cfg, dict):
        operator_cfg = {}
    sim_family = str(lock_payload.get("sim_family") or "").strip().lower()
    runtime_policy_ids = _runtime_policy_ids_from_lock(
        lock_payload=lock_payload,
        failure_code="failed_prerequisite_mismatch_2D",
    )
    policy_id = str(
        operator_cfg.get("policy_id")
        or (
            runtime_policy_ids.get("v19_operator_regime_policy_id")
            if sim_family == "v19"
            else runtime_policy_ids.get("operator_regime_policy_id")
        )
        or runtime_policy_ids.get("operator_regime_policy_id")
        or OPERATOR_REGIME_POLICY_ID_DEFAULT
    )
    policy_path, operator_policy = _resolve_manifest_by_schema_id(
        schema_id=policy_id,
        search_roots=[
            Path("experiments/scripts/manifests"),
            args.manifest.resolve().parent,
        ],
    )
    required_metrics = operator_policy.get("required_metrics")
    if not isinstance(required_metrics, list) or not required_metrics:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            f"{policy_path}: required_metrics must be a non-empty list",
        )
    required_metric_names = [str(item) for item in required_metrics if str(item)]
    if not required_metric_names:
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            f"{policy_path}: required_metrics resolved to empty set",
        )
    missing_metrics_action = str(operator_policy.get("missing_metrics_action") or "fail")
    require_stability = bool(operator_policy.get("require_stability_for_sweep_rows", True))
    status_labels = operator_policy.get("status_labels") or {}
    stable_label = str(status_labels.get("stable") or "stable")
    shifted_label = str(status_labels.get("shifted") or "shifted")
    missing_label = str(status_labels.get("missing_metrics") or "missing_metrics")
    missing_baseline_label = str(status_labels.get("missing_baseline") or "missing_baseline")
    metric_tolerances_cfg = operator_policy.get("metric_tolerances")
    if not isinstance(metric_tolerances_cfg, dict):
        metric_tolerances_cfg = {}

    threshold_bundle_path_raw = str((lock_payload.get("threshold_bundle") or {}).get("bundle_path") or "")
    if not threshold_bundle_path_raw:
        raise CampaignError(
            "failed_lock_bundle_integrity",
            "threshold_bundle.bundle_path missing in lock manifest",
        )
    threshold_payload = _load_required_json(
        Path(threshold_bundle_path_raw),
        "failed_lock_bundle_integrity",
        "threshold bundle payload",
    )
    operator_shift_band = threshold_payload.get("operator_regime_shift_max") or {}
    default_abs_tol = _to_float_or_default(operator_shift_band.get("abs"), 0.0)
    default_rel_tol = _to_float_or_default(operator_shift_band.get("rel"), 0.0)

    runtime_policy_ids = _runtime_policy_ids_from_lock(
        lock_payload=lock_payload,
        failure_code="failed_prerequisite_mismatch_2D",
    )
    missing_metric_policy_id = str(runtime_policy_ids.get("missing_metric_policy_id") or "")
    scalar_window = scalar_series_payload.get("window_policy") or {}
    window_count = int(scalar_window.get("window_count") or EQUAL10_WINDOW_COUNT)
    if window_count < 1:
        window_count = EQUAL10_WINDOW_COUNT
    metric_statistic_id_raw = operator_policy.get("metric_statistic_id")
    if not isinstance(metric_statistic_id_raw, str) or not metric_statistic_id_raw.strip():
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            f"{policy_path}: metric_statistic_id must be a non-empty string",
        )
    metric_statistic_id = metric_statistic_id_raw.strip()

    stage1_rows = stage1_rows_payload.get("rows")
    seed_matrix_rows = seed_matrix_payload.get("rows")
    scalar_rows = scalar_series_payload.get("rows")
    taxonomy_rows = taxonomy_payload.get("rows")
    if (
        not isinstance(stage1_rows, list)
        or not isinstance(seed_matrix_rows, list)
        or not isinstance(scalar_rows, list)
        or not isinstance(taxonomy_rows, list)
    ):
        raise CampaignError(
            "failed_prerequisite_mismatch_2D",
            "2D inputs must expose list rows in stage1, seed matrix, scalar series, and taxonomy payloads",
        )

    stage1_by_row_id = {str(row.get("row_id")): row for row in stage1_rows if isinstance(row, dict)}
    scalar_by_row_id = {str(row.get("row_id")): row for row in scalar_rows if isinstance(row, dict)}
    taxonomy_by_row_id = {str(row.get("row_id")): row for row in taxonomy_rows if isinstance(row, dict)}

    pack_id_default = str(lock_payload.get("pack_id") or lock_payload.get("campaign_id") or "")
    envelope_hash = prereq_1a["envelope_hash"]
    lineage = prereq_1a["analysis_bundle_lineage_id"]
    sim_identity = _sim_identity_from_lock_payload(lock_payload=lock_payload)
    baseline_by_key: dict[tuple[str, int, str, str], dict[str, Any]] = {}
    for row in seed_matrix_rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("row_kind") or "") != "baseline":
            continue
        key = _operator_baseline_key_from_seed_row(
            row=row,
            envelope_hash=envelope_hash,
            analysis_bundle_lineage_id=lineage,
            pack_id_default=pack_id_default,
        )
        incumbent = baseline_by_key.get(key)
        if incumbent is None or str(row.get("row_id") or "") < str(incumbent.get("row_id") or ""):
            baseline_by_key[key] = row

    row_result_cache: dict[str, dict[str, Any]] = {}
    baseline_metrics_cache: dict[str, dict[str, Any]] = {}
    row_result_hash_records_by_row_id: dict[str, dict[str, str]] = {}
    row_regime_by_row_id: dict[str, dict[str, Any]] = {}
    operator_series_rows: list[dict[str, Any]] = []
    verdict_rows: list[dict[str, Any]] = []
    operator_histogram: Counter[str] = Counter()
    missing_metric_rows: list[dict[str, Any]] = []
    shifted_sweep_rows: list[dict[str, Any]] = []
    missing_baseline_rows: list[dict[str, Any]] = []
    invalid_bucket_rows: list[dict[str, Any]] = []
    warning_bucket_rows: list[dict[str, Any]] = []

    for seed_row in sorted(
        [row for row in seed_matrix_rows if isinstance(row, dict)],
        key=lambda item: (int(item.get("seed") or 0), str(item.get("row_kind") or ""), str(item.get("row_id") or "")),
    ):
        row_id = str(seed_row.get("row_id") or "")
        if not row_id:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D",
                "2A seed matrix row missing row_id",
            )
        stage1_row = stage1_by_row_id.get(row_id)
        if stage1_row is None:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D",
                f"2D missing stage1 row for row_id={row_id}",
            )
        row_result_path_raw = stage1_row.get("row_result_path") or seed_row.get("row_result_path")
        if not isinstance(row_result_path_raw, str) or not row_result_path_raw:
            raise CampaignError(
                "failed_prerequisite_mismatch_2D",
                f"row_id={row_id} missing row_result_path",
            )
        row_result_path = Path(row_result_path_raw)
        row_result_payload = _load_required_json(
            row_result_path,
            "failed_prerequisite_mismatch_2D",
            f"row_result payload {row_id}",
        )
        row_result_cache[row_id] = row_result_payload
        metrics = row_result_payload.get("metrics")
        if not isinstance(metrics, dict):
            raise CampaignError(
                "failed_missing_operator_metric",
                f"row_id={row_id} row_result.metrics must be object",
            )
        row_kind = str(seed_row.get("row_kind") or row_result_payload.get("row_kind") or "")
        seed_value = int(seed_row.get("seed") if seed_row.get("seed") is not None else row_result_payload.get("seed"))
        baseline_key = _operator_baseline_key_from_seed_row(
            row=seed_row,
            envelope_hash=envelope_hash,
            analysis_bundle_lineage_id=lineage,
            pack_id_default=pack_id_default,
        )
        baseline_seed_row = baseline_by_key.get(baseline_key)
        baseline_row_id = str(baseline_seed_row.get("row_id") or "") if baseline_seed_row else ""
        baseline_metrics: dict[str, Any] = {}
        if baseline_seed_row is not None:
            baseline_row_id = str(baseline_seed_row.get("row_id") or "")
            if baseline_row_id in baseline_metrics_cache:
                baseline_metrics = baseline_metrics_cache[baseline_row_id]
            else:
                baseline_stage = stage1_by_row_id.get(baseline_row_id)
                if baseline_stage is None:
                    raise CampaignError(
                        "failed_missing_seed_baseline",
                        f"baseline row not found in stage1 rows for row_id={row_id} baseline_row_id={baseline_row_id}",
                    )
                baseline_result_path_raw = baseline_stage.get("row_result_path")
                if not isinstance(baseline_result_path_raw, str) or not baseline_result_path_raw:
                    raise CampaignError(
                        "failed_missing_seed_baseline",
                        f"baseline row missing row_result_path for baseline_row_id={baseline_row_id}",
                    )
                baseline_result_payload = _load_required_json(
                    Path(baseline_result_path_raw),
                    "failed_missing_seed_baseline",
                    f"baseline row_result payload {baseline_row_id}",
                )
                baseline_metrics = baseline_result_payload.get("metrics") or {}
                if not isinstance(baseline_metrics, dict):
                    raise CampaignError(
                        "failed_missing_seed_baseline",
                        f"baseline row_result.metrics must be object for baseline_row_id={baseline_row_id}",
                    )
                baseline_metrics_cache[baseline_row_id] = baseline_metrics
        else:
            if row_kind != "baseline":
                missing_baseline_rows.append(
                    {
                        "row_id": row_id,
                        "seed": seed_value,
                        "pack_id": str(seed_row.get("pack_id") or pack_id_default),
                    }
                )

        v19_bucket_valve = _evaluate_v19_row_validity(
            metrics=metrics,
            runtime_provenance=(
                row_result_payload.get("runtime_provenance")
                if isinstance(row_result_payload.get("runtime_provenance"), dict)
                else {}
            ),
            threshold_payload=threshold_payload,
            sim_script_fallback=str((lock_payload.get("envelope") or {}).get("sim_script") or ""),
            runtime_policy_ids=runtime_policy_ids,
        )
        if bool(v19_bucket_valve.get("active")) and list(v19_bucket_valve.get("allowlist_errors") or []):
            raise CampaignError(
                "failed_claim_gate_allowlist",
                (
                    f"row_id={row_id} has disallowed claim-fail inputs: "
                    + "; ".join(str(item) for item in (v19_bucket_valve.get("allowlist_errors") or []))
                ),
            )

        per_metric_series: dict[str, Any] = {}
        blocking_constraints: list[dict[str, Any]] = []
        missing_metrics: list[str] = []
        shifted_metrics: list[str] = []
        for metric_name in required_metric_names:
            observed_raw = metrics.get(metric_name)
            expected_raw = baseline_metrics.get(metric_name) if baseline_metrics else None
            metric_tol_cfg = metric_tolerances_cfg.get(metric_name)
            if not isinstance(metric_tol_cfg, dict):
                metric_tol_cfg = {}
            abs_tol = _to_float_or_default(metric_tol_cfg.get("abs"), default_abs_tol)
            rel_tol = _to_float_or_default(metric_tol_cfg.get("rel"), default_rel_tol)
            metric_status = "stable"
            observed_value = None
            expected_value = None
            delta = None
            allowed_delta = None
            if baseline_seed_row is None:
                metric_status = missing_baseline_label
            elif observed_raw is None or expected_raw is None:
                metric_status = missing_label
                missing_metrics.append(metric_name)
            elif isinstance(observed_raw, bool) or isinstance(expected_raw, bool):
                metric_status = missing_label
                missing_metrics.append(metric_name)
            elif not isinstance(observed_raw, (int, float)) or not isinstance(expected_raw, (int, float)):
                metric_status = missing_label
                missing_metrics.append(metric_name)
            elif not math.isfinite(float(observed_raw)) or not math.isfinite(float(expected_raw)):
                metric_status = missing_label
                missing_metrics.append(metric_name)
            else:
                observed_value = float(observed_raw)
                expected_value = float(expected_raw)
                delta = abs(observed_value - expected_value)
                allowed_delta = abs_tol + rel_tol * abs(expected_value)
                if delta > allowed_delta:
                    metric_status = shifted_label
                    shifted_metrics.append(metric_name)
                    blocking_constraints.append(
                        {
                            "rule_id": "p18_operator_regime_shift_threshold_v1",
                            "metric": metric_name,
                            "expected": expected_value,
                            "observed": observed_value,
                            "delta": delta,
                            "allowed_delta": allowed_delta,
                            "abs_tol": abs_tol,
                            "rel_tol": rel_tol,
                        }
                    )

            observed_tail = observed_value if observed_value is not None else float("nan")
            expected_tail = expected_value if expected_value is not None else float("nan")
            per_metric_series[metric_name] = {
                "status": metric_status,
                "tail_mean": observed_value,
                "baseline_tail_mean": expected_value,
                "delta": delta,
                "allowed_delta": allowed_delta,
                "abs_tol": abs_tol,
                "rel_tol": rel_tol,
                "per_window": (
                    _build_constant_window_series(value=observed_tail, window_count=window_count)
                    if observed_value is not None
                    else []
                ),
                "baseline_per_window": (
                    _build_constant_window_series(value=expected_tail, window_count=window_count)
                    if expected_value is not None
                    else []
                ),
            }

        regime_status = stable_label
        if baseline_seed_row is None and row_kind != "baseline":
            regime_status = missing_baseline_label
        elif missing_metrics:
            regime_status = missing_label
        elif shifted_metrics:
            regime_status = shifted_label
        regime_shift_flag = regime_status == shifted_label
        if row_kind != "baseline" and str(v19_bucket_valve.get("validity_level") or "") == "invalid":
            regime_status = shifted_label
            regime_shift_flag = True
            blocking_constraints.append(
                {
                    "rule_id": "p19_bucket_a_invalid_v1",
                    "reason_code": str(v19_bucket_valve.get("reason_code") or "v19_bucket_a_invalid"),
                    "bucket_a_codes": list(v19_bucket_valve.get("bucket_a_codes") or []),
                }
            )
        operator_histogram[regime_status] += 1
        if regime_status == missing_label and row_kind != "baseline":
            missing_metric_rows.append(
                {
                    "row_id": row_id,
                    "seed": seed_value,
                    "missing_metrics": missing_metrics,
                }
            )
        if regime_shift_flag and row_kind != "baseline":
            shifted_sweep_rows.append(
                {
                    "row_id": row_id,
                    "seed": seed_value,
                    "shifted_metrics": shifted_metrics,
                }
            )
        if row_kind != "baseline" and str(v19_bucket_valve.get("validity_level") or "") == "invalid":
            invalid_bucket_rows.append(
                {
                    "row_id": row_id,
                    "seed": seed_value,
                    "validity_reason_code": str(v19_bucket_valve.get("reason_code") or "v19_bucket_a_invalid"),
                }
            )
        if row_kind != "baseline" and str(v19_bucket_valve.get("validity_level") or "") == "warning":
            warning_bucket_rows.append(
                {
                    "row_id": row_id,
                    "seed": seed_value,
                    "validity_reason_code": str(v19_bucket_valve.get("reason_code") or "warning"),
                }
            )

        regime_detail = {
            "policy_id": str(operator_policy.get("operator_regime_policy_id") or policy_id),
            "required_metrics": required_metric_names,
            "missing_metrics": missing_metrics,
            "shifted_metrics": shifted_metrics,
            "blocking_constraints": blocking_constraints,
            "validity_level": str(v19_bucket_valve.get("validity_level") or "valid"),
            "validity_reason_code": str(v19_bucket_valve.get("reason_code") or "pass"),
            "fallback_triggered": bool(v19_bucket_valve.get("fallback_triggered", False)),
            "v19_bucket_valve": v19_bucket_valve if bool(v19_bucket_valve.get("active")) else None,
            "window_count": window_count,
            "metric_statistic_id": metric_statistic_id,
            "tolerance_source": str(operator_policy.get("tolerance_source") or "threshold_bundle.operator_regime_shift_max"),
            "missing_metric_policy_id": missing_metric_policy_id,
        }
        row_regime_by_row_id[row_id] = {
            "operator_regime_status": regime_status,
            "operator_regime_shift_flag": regime_shift_flag,
            "operator_regime_detail": regime_detail,
        }

        metrics["operator_shift_flag"] = regime_shift_flag
        row_result_payload["metrics"] = metrics
        row_result_payload["operator_regime_status"] = regime_status
        row_result_payload["operator_regime_shift_flag"] = regime_shift_flag
        row_result_payload["operator_regime_detail"] = regime_detail
        write_json(row_result_path, row_result_payload)
        row_result_hash_records_by_row_id[row_id] = _row_result_hash_record_from_path(
            path=row_result_path,
            failure_code="failed_prerequisite_mismatch_2D",
            label=f"row_result hash payload {row_id}",
        )

        stage1_metrics = stage1_row.get("metrics")
        if isinstance(stage1_metrics, dict):
            stage1_metrics["operator_shift_flag"] = regime_shift_flag
            stage1_row["metrics"] = stage1_metrics
        stage1_row["operator_regime_status"] = regime_status
        stage1_row["operator_regime_shift_flag"] = regime_shift_flag
        stage1_row["operator_regime_detail"] = regime_detail

        operator_series_rows.append(
            {
                "row_id": row_id,
                "row_kind": row_kind,
                "seed": seed_value,
                "baseline_row_id": baseline_row_id or None,
                "status": regime_status,
                "operator_metrics": per_metric_series,
                "row_result_path": str(row_result_path.resolve()),
                "row_result_hash": row_result_hash_records_by_row_id[row_id]["row_result_hash"],
                "row_result_hash_raw": row_result_hash_records_by_row_id[row_id]["row_result_hash_raw"],
                "row_result_hash_policy_id": row_result_hash_records_by_row_id[row_id]["row_result_hash_policy_id"],
            }
        )
        verdict_rows.append(
            {
                "row_id": row_id,
                "row_kind": row_kind,
                "seed": seed_value,
                "baseline_row_id": baseline_row_id or None,
                "operator_regime_status": regime_status,
                "operator_regime_shift_flag": regime_shift_flag,
                "missing_metrics": missing_metrics,
                "shifted_metrics": shifted_metrics,
                "blocking_constraints": blocking_constraints,
                "validity_level": str(v19_bucket_valve.get("validity_level") or "valid"),
                "validity_reason_code": str(v19_bucket_valve.get("reason_code") or "pass"),
                "claim_eligible": bool(
                    (str(v19_bucket_valve.get("validity_level") or "valid") == "valid")
                    and (not regime_shift_flag)
                ),
                "fallback_triggered": bool(v19_bucket_valve.get("fallback_triggered", False)),
            }
        )

    write_json(stage1_rows_path, stage1_rows_payload)

    for row in seed_matrix_rows:
        if not isinstance(row, dict):
            continue
        row_id = str(row.get("row_id") or "")
        regime = row_regime_by_row_id.get(row_id)
        if regime is None:
            continue
        row["operator_regime_status"] = regime["operator_regime_status"]
        row["operator_regime_shift_flag"] = regime["operator_regime_shift_flag"]
        row["operator_regime_detail"] = regime["operator_regime_detail"]
        row["operator_shift_flag"] = regime["operator_regime_shift_flag"]
        readback_guard_pass = bool(row.get("readback_guard_pass", False))
        core_gate_pass = readback_guard_pass and (not regime["operator_regime_shift_flag"])
        if str(row.get("row_kind") or "") == "baseline":
            core_gate_pass = True
        row["core_gate_pass"] = core_gate_pass
        validity_level = str(row.get("validity_level") or "valid")
        row["claim_eligible"] = bool(core_gate_pass and validity_level == "valid")
        if str(row.get("row_kind") or "") != "baseline":
            if str(row.get("status") or "") == "missing_baseline":
                pass
            elif validity_level == "invalid":
                row["status"] = "fail"
                row["status_reason_code"] = str(row.get("validity_reason_code") or "v19_bucket_a_invalid")
            elif str(row.get("identity_invariance_status") or "") == "fail":
                row["status"] = "fail"
                row["status_reason_code"] = "identity_invariance_fail"
            elif not core_gate_pass:
                row["status"] = "fail"
                row["status_reason_code"] = "robustness_core_gate_fail"
            else:
                row["status"] = "pass"
                row["status_reason_code"] = None
    write_json(required_artifacts["seed_matrix"], seed_matrix_payload)

    sweep_rows = [row for row in seed_matrix_rows if isinstance(row, dict) and str(row.get("row_kind") or "") != "baseline"]
    n_total = len(sweep_rows)
    n_pass = sum(1 for row in sweep_rows if str(row.get("status") or "") == "pass")
    n_fail = sum(1 for row in sweep_rows if str(row.get("status") or "") == "fail")
    n_missing_baseline = sum(1 for row in sweep_rows if str(row.get("status") or "") == "missing_baseline")
    n_warning = sum(1 for row in sweep_rows if str(row.get("validity_level") or "") == "warning")
    seed_policy = robustness_verdict_payload.get("seed_robustness_policy") or {}
    if not isinstance(seed_policy, dict):
        seed_policy = {}
    n_required = int(seed_policy.get("n_required") or n_total)
    k_required = int(seed_policy.get("k_required") or n_required)
    pass_rate_ok = n_pass >= k_required
    robustness_failure_code = None
    if n_missing_baseline > 0:
        robustness_failure_code = "failed_missing_seed_baseline"
    elif not pass_rate_ok:
        robustness_failure_code = "failed_robustness_pass_rate"
    robustness_verdict_payload["counts"] = {
        "n_total": n_total,
        "n_pass": n_pass,
        "n_fail": n_fail,
        "n_missing_baseline": n_missing_baseline,
        "n_warning": n_warning,
    }
    robustness_verdict_payload["claim_eligible"] = bool(robustness_failure_code is None and n_warning == 0)
    robustness_verdict_payload["status"] = "pass" if robustness_failure_code is None else "fail"
    robustness_verdict_payload["failure_code"] = robustness_failure_code
    robustness_verdict_payload["failing_row_seed_pairs"] = [
        {
            "matrix_row_id": row.get("matrix_row_id"),
            "row_id": row.get("row_id"),
            "seed": row.get("seed"),
            "status": row.get("status"),
            "status_reason_code": row.get("status_reason_code"),
            "validity_level": row.get("validity_level"),
            "validity_reason_code": row.get("validity_reason_code"),
            "identity_invariance_status": row.get("identity_invariance_status"),
            "operator_regime_status": row.get("operator_regime_status"),
        }
        for row in sweep_rows
        if str(row.get("status") or "") != "pass"
    ]
    robustness_verdict_payload["row_summaries"] = [
        {
            "matrix_row_id": row.get("matrix_row_id"),
            "row_id": row.get("row_id"),
            "seed": row.get("seed"),
            "baseline_row_id": row.get("baseline_row_id"),
            "status": row.get("status"),
            "Delta_p2r_tail": row.get("Delta_p2r_tail"),
            "t_cross_p2r": row.get("t_cross_p2r"),
            "slope_tail_div_over_J": row.get("slope_tail_div_over_J"),
            "identity_invariance_status": row.get("identity_invariance_status"),
            "operator_regime_status": row.get("operator_regime_status"),
            "validity_level": row.get("validity_level"),
            "validity_reason_code": row.get("validity_reason_code"),
            "claim_eligible": row.get("claim_eligible"),
            "fallback_triggered": row.get("fallback_triggered"),
        }
        for row in sweep_rows
    ]
    robustness_verdict_payload["row_plan_hash"] = row_plan_hash_effective
    robustness_verdict_payload["promotion_report_hash"] = expected_promotion_hash
    robustness_verdict_payload["bundle_hashes"] = _bundle_hashes_view(expected_bundle_hashes)
    robustness_verdict_payload["operator_regime_histogram"] = dict(
        sorted(Counter(str(row.get("operator_regime_status") or "") for row in sweep_rows).items())
    )

    for scalar_row in scalar_rows:
        if not isinstance(scalar_row, dict):
            continue
        row_id = str(scalar_row.get("row_id") or "")
        regime = row_regime_by_row_id.get(row_id)
        if regime is None:
            continue
        ranking_vector = scalar_row.get("ranking_vector")
        if isinstance(ranking_vector, dict):
            ranking_vector["operator_shift_flag"] = regime["operator_regime_shift_flag"]
            scalar_row["ranking_vector"] = ranking_vector
        scalar_row["operator_regime_status"] = regime["operator_regime_status"]
        scalar_row["operator_regime_shift_flag"] = regime["operator_regime_shift_flag"]
        scalar_row["operator_regime_detail"] = regime["operator_regime_detail"]

    ranked_rows = promotion_report_payload.get("ranked_rows")
    if isinstance(ranked_rows, list):
        for ranked in ranked_rows:
            if not isinstance(ranked, dict):
                continue
            row_id = str(ranked.get("row_id") or "")
            regime = row_regime_by_row_id.get(row_id)
            if regime is None:
                continue
            vector = ranked.get("ranking_vector")
            if isinstance(vector, dict):
                vector["operator_shift_flag"] = regime["operator_regime_shift_flag"]
                ranked["ranking_vector"] = vector
    sort_key_policy_id = str(promotion_report_payload.get("sort_key_policy_id") or "")
    promotion_report_payload["tie_break_trace"] = [
        {
            "rank": item.get("rank"),
            "row_id": item.get("row_id"),
            "sort_key": _ranking_sort_key_for_policy(
                {
                    "row_id": item.get("row_id"),
                    "ranking_vector": item.get("ranking_vector") or {},
                },
                sort_key_policy_id=sort_key_policy_id,
            ),
        }
        for item in (ranked_rows or [])
        if isinstance(item, dict)
    ]

    refreshed_hashes = _refresh_stage1_hash_bindings(
        promotion_report_payload=promotion_report_payload,
        campaign_verdict_payload=campaign_verdict_payload,
        campaign_digest_payload=campaign_digest_payload,
        scalar_series_payload=scalar_series_payload,
        row_result_hash_records_by_row_id=row_result_hash_records_by_row_id,
    )
    promotion_report_hash = refreshed_hashes["promotion_report_hash"]
    robustness_verdict_payload["promotion_report_hash"] = promotion_report_hash

    for row in taxonomy_rows:
        if not isinstance(row, dict):
            continue
        row_id = str(row.get("row_id") or "")
        regime = row_regime_by_row_id.get(row_id)
        if regime is None:
            continue
        stage_context = row.get("stage_context")
        if not isinstance(stage_context, dict):
            stage_context = {}
        stage_context["operator_regime_status"] = regime["operator_regime_status"]
        stage_context["operator_regime_shift_flag"] = regime["operator_regime_shift_flag"]
        row["stage_context"] = stage_context
        row["operator_regime_status"] = regime["operator_regime_status"]
        row["operator_regime_shift_flag"] = regime["operator_regime_shift_flag"]
        row["operator_regime_detail"] = regime["operator_regime_detail"]

    shifted_claim_candidates = [
        {
            "row_id": str(row.get("row_id") or ""),
            "seed": row.get("seed"),
            "taxonomy_label": row.get("taxonomy_label"),
        }
        for row in taxonomy_rows
        if isinstance(row, dict)
        and bool(row.get("operator_regime_shift_flag"))
        and str(row.get("taxonomy_label") or "") == "claim_candidate"
    ]
    taxonomy_payload["operator_regime_policy_id"] = str(
        operator_policy.get("operator_regime_policy_id") or policy_id
    )
    taxonomy_payload["promotion_report_hash"] = promotion_report_hash
    taxonomy_payload["row_plan_hash"] = row_plan_hash_effective
    taxonomy_payload["bundle_hashes"] = _bundle_hashes_view(expected_bundle_hashes)
    taxonomy_payload["operator_regime_histogram"] = dict(
        sorted(Counter(str(row.get("operator_regime_status") or "") for row in taxonomy_rows if isinstance(row, dict)).items())
    )
    taxonomy_payload["taxonomy_hash"] = sha256_json(taxonomy_payload)
    taxonomy_hash = str(taxonomy_payload["taxonomy_hash"])

    taxonomy_summary_payload["taxonomy_hash"] = taxonomy_hash
    taxonomy_summary_payload["taxonomy_histogram"] = taxonomy_payload.get("taxonomy_histogram") or {}
    taxonomy_summary_payload["taxonomy_summary_hash"] = sha256_json(
        {
            key: value
            for key, value in taxonomy_summary_payload.items()
            if key != "taxonomy_summary_hash"
        }
    )
    taxonomy_summary_hash = str(taxonomy_summary_payload["taxonomy_summary_hash"])
    taxonomy_determinism_payload["taxonomy_hash"] = taxonomy_hash
    taxonomy_determinism_payload["taxonomy_summary_hash"] = taxonomy_summary_hash
    taxonomy_evidence_payload["taxonomy_hash"] = taxonomy_hash
    taxonomy_evidence_payload["taxonomy_summary_hash"] = taxonomy_summary_hash
    taxonomy_evidence_payload["promotion_report_hash"] = promotion_report_hash
    taxonomy_evidence_payload["row_plan_hash"] = row_plan_hash_effective
    taxonomy_evidence_payload["bundle_hashes"] = _bundle_hashes_view(expected_bundle_hashes)
    taxonomy_done_payload = _load_required_json(
        required_artifacts["taxonomy_done"],
        "failed_prerequisite_mismatch_2D",
        "2B done payload",
    )
    taxonomy_done_payload["taxonomy_hash"] = taxonomy_hash
    taxonomy_done_payload["taxonomy_summary_hash"] = taxonomy_summary_hash
    taxonomy_done_payload["promotion_report_hash"] = promotion_report_hash
    taxonomy_done_payload["row_plan_hash"] = row_plan_hash_effective
    taxonomy_done_payload["bundle_hashes"] = _bundle_hashes_view(expected_bundle_hashes)

    analysis_bundle_resolved_payload["operator_regime_policy_id"] = str(
        operator_policy.get("operator_regime_policy_id") or policy_id
    )
    analysis_bundle_resolved_payload["operator_regime_metric_statistic_id"] = metric_statistic_id
    analysis_bundle_resolved_payload["promotion_report_hash"] = promotion_report_hash
    analysis_bundle_resolved_payload["row_plan_hash"] = row_plan_hash_effective
    analysis_bundle_resolved_payload["bundle_hashes"] = _bundle_hashes_view(expected_bundle_hashes)
    scalar_series_payload["promotion_report_hash"] = promotion_report_hash
    scalar_series_payload["row_plan_hash"] = row_plan_hash_effective
    scalar_series_payload["bundle_hashes"] = _bundle_hashes_view(expected_bundle_hashes)
    scalar_series_payload["operator_regime_policy_id"] = str(
        operator_policy.get("operator_regime_policy_id") or policy_id
    )
    scalar_series_payload["operator_regime_metric_statistic_id"] = metric_statistic_id

    operator_series_payload = {
        "schema_id": "p18_operator_series_v1",
        "subiter_id": "2D",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "sim_identity": sim_identity,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": _bundle_hashes_view(expected_bundle_hashes),
        "execution_mode": EXECUTION_MODE,
        "simulator_executed": SIMULATOR_EXECUTED,
        "operator_regime_policy_id": str(operator_policy.get("operator_regime_policy_id") or policy_id),
        "metric_statistic_id": metric_statistic_id,
        "required_metrics": required_metric_names,
        "window_count": window_count,
        "rows": operator_series_rows,
    }
    operator_series_payload["operator_series_hash"] = sha256_json(
        {
            "analysis_bundle_lineage_id": lineage,
            "rows": operator_series_rows,
        }
    )

    operator_regime_histogram = dict(sorted(operator_histogram.items()))
    operator_verdict_payload = {
        "schema_id": "p18_operator_regime_verdict_v1",
        "subiter_id": "2D",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "sim_identity": sim_identity,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": _bundle_hashes_view(expected_bundle_hashes),
        "operator_regime_policy_id": str(operator_policy.get("operator_regime_policy_id") or policy_id),
        "metric_statistic_id": metric_statistic_id,
        "missing_metric_policy_id": missing_metric_policy_id,
        "required_metrics": required_metric_names,
        "missing_metrics_action": missing_metrics_action,
        "require_stability_for_sweep_rows": require_stability,
        "status": "pass",
        "failure_code": None,
        "counts": {
            "rows_total": len(operator_series_rows),
            "rows_shifted": sum(1 for row in verdict_rows if str(row.get("operator_regime_status")) == shifted_label),
            "rows_missing_metrics": sum(1 for row in verdict_rows if str(row.get("operator_regime_status")) == missing_label),
            "rows_missing_baseline": len(missing_baseline_rows),
            "rows_invalid_bucket_a": len(invalid_bucket_rows),
            "rows_warning_bucket_b": len(warning_bucket_rows),
        },
        "operator_regime_histogram": operator_regime_histogram,
        "shifted_sweep_rows": shifted_sweep_rows,
        "missing_metric_rows": missing_metric_rows,
        "missing_baseline_rows": missing_baseline_rows,
        "invalid_bucket_rows": invalid_bucket_rows,
        "warning_bucket_rows": warning_bucket_rows,
        "shifted_claim_candidates": shifted_claim_candidates,
        "rows": verdict_rows,
        "operator_series_path": "reports/2D.operator_series.json",
    }

    failure_code = None
    if invalid_bucket_rows:
        failure_code = "failed_v19_invalid_bucket_a"
    elif missing_baseline_rows:
        failure_code = "failed_missing_seed_baseline"
    elif missing_metric_rows and missing_metrics_action == "fail":
        failure_code = "failed_missing_operator_metric"
    elif (shifted_sweep_rows or shifted_claim_candidates) and require_stability:
        failure_code = "failed_operator_regime_shift"
    if failure_code is not None:
        operator_verdict_payload["status"] = "fail"
        operator_verdict_payload["failure_code"] = failure_code

    v19_run_validity_level = "valid"
    v19_run_validity_reason = "pass"
    if invalid_bucket_rows:
        v19_run_validity_level = "invalid"
        v19_run_validity_reason = str(invalid_bucket_rows[0].get("validity_reason_code") or "v19_bucket_a_invalid")
    elif warning_bucket_rows:
        v19_run_validity_level = "warning"
        v19_run_validity_reason = str(warning_bucket_rows[0].get("validity_reason_code") or "warning")
    operator_verdict_payload["validity_level"] = v19_run_validity_level
    operator_verdict_payload["validity_reason_code"] = v19_run_validity_reason
    operator_verdict_payload["claim_eligible"] = bool(
        operator_verdict_payload.get("status") == "pass" and v19_run_validity_level == "valid"
    )

    prior_claim_eligible = bool(campaign_verdict_payload.get("claim_eligible", False))
    campaign_verdict_payload["validity_level"] = v19_run_validity_level
    campaign_verdict_payload["validity_reason_code"] = v19_run_validity_reason
    campaign_verdict_payload["claim_eligible"] = bool(prior_claim_eligible and v19_run_validity_level == "valid")
    campaign_verdict_payload["sim_identity"] = sim_identity
    campaign_digest_payload["validity_level"] = v19_run_validity_level
    campaign_digest_payload["validity_reason_code"] = v19_run_validity_reason
    campaign_digest_payload["claim_eligible"] = bool(
        bool(campaign_digest_payload.get("claim_eligible", False)) and v19_run_validity_level == "valid"
    )
    campaign_digest_payload["sim_identity"] = sim_identity
    campaign_digest_payload["operator_regime_histogram"] = operator_regime_histogram

    consistency_payload = _assert_cross_artifact_consistency(
        artifacts={
            "campaign_digest": campaign_digest_payload,
            "promotion_report": promotion_report_payload,
            "robustness_verdict": robustness_verdict_payload,
            "analysis_bundle_resolved": analysis_bundle_resolved_payload,
            "taxonomy": taxonomy_payload,
        },
        manifest_hash=prereq_1a["manifest_hash"],
        envelope_hash=envelope_hash,
        analysis_bundle_lineage_id=lineage,
        expected_bundle_hashes=_bundle_hashes_view(expected_bundle_hashes),
        expected_row_plan_hash=row_plan_hash_effective,
        expected_promotion_report_hash=promotion_report_hash,
        failure_code="failed_digest_consistency",
    )
    write_json(
        reports_dir / "2B.digest_consistency.json",
        {
            "schema_id": "p18_iter2b_digest_consistency_v1",
            "subiter_id": "2B",
            "status": "pass",
            "consistency_fields": [
                "campaign_id",
                "manifest_hash",
                "envelope_hash",
                "analysis_bundle_lineage_id",
                "row_plan_hash",
                "bundle_hashes",
                "promotion_report_hash",
            ],
            "checks": consistency_payload,
        },
    )

    operator_series_path = reports_dir / "2D.operator_series.json"
    operator_metrics_csv_path = reports_dir / "operator_metrics.csv"
    operator_verdict_path = reports_dir / "2D.operator_regime_verdict.json"
    write_json(operator_series_path, operator_series_payload)
    with operator_metrics_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "row_id",
                "row_kind",
                "seed",
                "baseline_row_id",
                "operator_regime_status",
                "operator_regime_shift_flag",
                "J_clamp_hit_fraction_tail_mean",
                "dt_adv_fallback_fraction_tail_mean",
            ],
        )
        writer.writeheader()
        for row in operator_series_rows:
            op = row.get("operator_metrics") or {}
            j_tail = ((op.get("J_clamp_hit_fraction") or {}).get("tail_mean"))
            dt_tail = ((op.get("dt_adv_fallback_fraction") or {}).get("tail_mean"))
            writer.writerow(
                {
                    "row_id": row.get("row_id"),
                    "row_kind": row.get("row_kind"),
                    "seed": row.get("seed"),
                    "baseline_row_id": row.get("baseline_row_id"),
                    "operator_regime_status": row.get("status"),
                    "operator_regime_shift_flag": row.get("status") == shifted_label,
                    "J_clamp_hit_fraction_tail_mean": j_tail,
                    "dt_adv_fallback_fraction_tail_mean": dt_tail,
                }
            )
    write_json(operator_verdict_path, operator_verdict_payload)

    write_json(required_artifacts["promotion_report"], promotion_report_payload)
    write_json(required_artifacts["campaign_verdict"], campaign_verdict_payload)
    write_json(required_artifacts["campaign_digest"], campaign_digest_payload)
    write_json(required_artifacts["scalar_series"], scalar_series_payload)
    write_json(required_artifacts["analysis_bundle_resolved"], analysis_bundle_resolved_payload)
    write_json(reports_dir / "analysis_bundle.json", analysis_bundle_resolved_payload)
    write_json(required_artifacts["robustness_verdict"], robustness_verdict_payload)
    write_json(reports_dir / "robustness_report.json", robustness_verdict_payload)
    write_json(required_artifacts["taxonomy"], taxonomy_payload)
    write_json(required_artifacts["taxonomy_summary"], taxonomy_summary_payload)
    write_json(required_artifacts["taxonomy_determinism"], taxonomy_determinism_payload)
    write_json(required_artifacts["taxonomy_evidence"], taxonomy_evidence_payload)
    write_json(required_artifacts["taxonomy_done"], taxonomy_done_payload)

    evidence_payload = {
        "schema_id": "p18_iter2d_evidence_v1",
        "subiter_id": "2D",
        "status": operator_verdict_payload["status"],
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": _bundle_hashes_view(expected_bundle_hashes),
        "operator_regime_policy_id": str(operator_policy.get("operator_regime_policy_id") or policy_id),
        "metric_statistic_id": metric_statistic_id,
        "operator_regime_histogram": operator_regime_histogram,
        "failure_code": operator_verdict_payload["failure_code"],
        "cross_artifact_consistency": consistency_payload,
        "artifacts": {
            "operator_series_json": str(operator_series_path),
            "operator_metrics_csv": str(operator_metrics_csv_path),
            "operator_regime_verdict_json": str(operator_verdict_path),
            "updated_seed_matrix_json": str(required_artifacts["seed_matrix"]),
            "updated_taxonomy_json": str(required_artifacts["taxonomy"]),
            "updated_scalar_series_json": str(required_artifacts["scalar_series"]),
        },
    }
    write_json(reports_dir / "2D.evidence.json", evidence_payload)

    if failure_code is not None:
        raise CampaignError(
            failure_code,
            (
                "2D operator diagnostics gate failed: "
                f"failure_code={failure_code} shifted_sweep_rows={len(shifted_sweep_rows)} "
                f"missing_metric_rows={len(missing_metric_rows)} missing_baseline_rows={len(missing_baseline_rows)} "
                f"shifted_claim_candidates={len(shifted_claim_candidates)}"
            ),
        )

    done_payload = {
        "subiter_id": "2D",
        "manifest_hash": prereq_1a["manifest_hash"],
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "sim_identity": sim_identity,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "bundle_hashes": _bundle_hashes_view(expected_bundle_hashes),
        "operator_regime_policy_id": str(operator_policy.get("operator_regime_policy_id") or policy_id),
        "metric_statistic_id": metric_statistic_id,
        "operator_regime_histogram": operator_regime_histogram,
    }
    done_path = reports_dir / "2D.done.json"
    write_json(done_path, done_payload)
    _clear_phase_failure_artifacts(reports_dir=reports_dir, subiter_id="2D")

    known_negative_roots = [
        out_dir.parent / "p18-iter2d-neg-missing-operator-metric" / "reports",
        out_dir.parent / "p18-iter2d-neg-regime-shift" / "reports",
        out_dir.parent / "p18-iter2d-neg-missing-baseline" / "reports",
    ]
    done_marker_checks = [
        {
            "root": str(out_dir),
            "has_done": done_path.exists(),
            "has_failure": (reports_dir / "2D.failure.json").exists(),
            "failure_code": None,
        }
    ]
    for neg_reports in known_negative_roots:
        if not neg_reports.exists():
            continue
        failure_payload = None
        failure_path = neg_reports / "2D.failure.json"
        if failure_path.exists():
            failure_payload = _load_required_json(
                failure_path,
                "failed_done_marker_contract",
                f"2D failure payload {failure_path}",
            )
        done_marker_checks.append(
            {
                "root": str(neg_reports.parent),
                "has_done": (neg_reports / "2D.done.json").exists(),
                "has_failure": failure_path.exists(),
                "failure_code": (failure_payload or {}).get("failure_code"),
            }
        )
    write_json(
        reports_dir / "2D.done_marker_checks.json",
        {
            "schema_id": "p18_iter2d_done_marker_checks_v1",
            "subiter_id": "2D",
            "checks": done_marker_checks,
        },
    )

    return {
        "command": "run_p18_campaign",
        "phase": "operator-diagnostics",
        "campaign_id": str(lock_payload.get("campaign_id")),
        "operator_series_path": str(operator_series_path),
        "operator_verdict_path": str(operator_verdict_path),
        "done_path": str(done_path),
        "manifest_hash": prereq_1a["manifest_hash"],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Path to campaign_manifest.lock.json")
    parser.add_argument(
        "--phase",
        required=True,
        choices=[
            "dependency-check",
            "stage-run",
            "determinism-audit",
            "robustness",
            "taxonomy",
            "analysis-stage",
            "analysis-join",
            "analysis",
            "operator-diagnostics-exploration",
            "operator-diagnostics",
        ],
    )
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument(
        "--row-plan",
        type=Path,
        default=None,
        help="Stage-run row plan path (default: <out-dir>/reports/1B.row_plan.json)",
    )
    parser.add_argument(
        "--stage2-row-ids",
        type=str,
        default=None,
        help="Optional comma-separated stage2 row-id override (must remain subset of promoted rows).",
    )
    parser.add_argument(
        "--allow-manual-stage2-selection",
        action="store_true",
        help="Require explicit opt-in when using --stage2-row-ids.",
    )
    parser.add_argument(
        "--dependencies-manifest",
        type=Path,
        default=Path("experiments/scripts/manifests/p18_parameter_dependencies_v1.json"),
    )
    parser.add_argument(
        "--families-manifest",
        type=Path,
        default=Path("experiments/scripts/manifests/p18_knob_families_v1.json"),
    )
    parser.add_argument(
        "--rerun-root",
        type=Path,
        default=None,
        help="Determinism-audit rerun root (must be fresh and differ from --out-dir).",
    )
    parser.add_argument(
        "--execution-backend",
        choices=("synthetic", "simulator"),
        default="synthetic",
        help="Row execution backend. Default preserves synthetic contract-only behavior.",
    )
    parser.add_argument(
        "--mode",
        choices=("claim", "explore"),
        default="claim",
        help="Taxonomy mode selector for --phase taxonomy (claim|explore).",
    )
    parser.add_argument(
        "--sim-python-bin",
        type=str,
        default=sys.executable,
        help="Python interpreter used for simulator backend row execution.",
    )
    parser.add_argument(
        "--simulator-storage-mode",
        choices=("memory", "disk"),
        default="memory",
        help="Simulator storage mode for backend=simulator.",
    )
    parser.add_argument(
        "--simulator-snapshot-interval",
        type=int,
        default=100,
        help="Simulator snapshot interval for backend=simulator.",
    )
    parser.add_argument(
        "--simulator-timeout-seconds",
        type=int,
        default=0,
        help="Optional simulator row timeout in seconds (0 disables timeout).",
    )
    parser.add_argument(
        "--simulator-require-knob-application",
        action="store_true",
        help="Fail simulator backend if effective knobs contain unsupported parameters.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    global EXECUTION_MODE, SIMULATOR_EXECUTED
    if str(args.execution_backend) == "simulator":
        EXECUTION_MODE = "simulator"
        SIMULATOR_EXECUTED = True
    else:
        EXECUTION_MODE = "synthetic_contract_only"
        SIMULATOR_EXECUTED = False

    try:
        if args.phase == "dependency-check":
            result = _phase_dependency_check(args)
        elif args.phase == "stage-run":
            result = _phase_stage_run(args)
        elif args.phase == "determinism-audit":
            result = _phase_determinism_audit(args)
        elif args.phase == "robustness":
            result = _phase_robustness(args)
        elif args.phase == "taxonomy":
            result = _phase_taxonomy(args)
        elif args.phase in {"analysis", "analysis-stage", "analysis-join"}:
            result = _phase_analysis(args)
        elif args.phase == "operator-diagnostics-exploration":
            result = _phase_operator_diagnostics_exploration(args)
        elif args.phase == "operator-diagnostics":
            result = _phase_operator_diagnostics(args)
        else:
            raise CampaignError(
                "failed_phase_not_implemented",
                f"Phase '{args.phase}' is not implemented yet.",
            )
    except CampaignError as exc:
        _write_phase_failure_artifact(args, exc)
        return _emit_error(exc)
    except Exception as exc:  # pragma: no cover - defensive normalization
        normalized = CampaignError("failed_dependency_validation", str(exc))
        _write_phase_failure_artifact(args, normalized)
        return _emit_error(normalized)

    return _emit_ok(result)


if __name__ == "__main__":
    raise SystemExit(main())
