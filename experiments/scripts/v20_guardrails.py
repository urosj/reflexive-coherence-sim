#!/usr/bin/env python3
"""Paper-20 pre-coding guardrail helpers."""

from __future__ import annotations

import hashlib
import json
import platform
import socket
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

DEFAULT_CLAIM_SURFACE_GLOBS: tuple[str, ...] = (
    "experiments/scripts/p19_guardrails.py",
    "experiments/scripts/run_p18_campaign.py",
    "experiments/scripts/run_p18_crosspaper_checks.py",
    "experiments/scripts/run_p18_nightly_smoke.py",
    "experiments/scripts/manifests/p18_policy_ids_v1.json",
    "experiments/scripts/manifests/p18_thresholds_v1.json",
    "experiments/scripts/manifests/p18_crosspaper_policy_v1.json",
    "experiments/scripts/manifests/p18_nightly_policy_v1.json",
    "experiments/policies/calibration/v19/golden/*.json",
)

DEFAULT_REQUIRED_NATIVE_KEYS: tuple[str, ...] = (
    "rb_term_metric_update_norm_early200_mean",
    "rb_term_metric_update_norm_tail200_mean",
    "sim_device",
    "guard_schema_version",
)

EXPLORE_ROOT_PREFIXES: tuple[str, ...] = (
    "outputs/v20-gic-",
    "outputs/v20-perturb-",
    "outputs/v20-basin-cards-",
)

CLAIM_OUTPUT_DENY_PREFIXES: tuple[str, ...] = (
    "outputs/p18-",
    "outputs/v19-",
    "outputs/readback-",
    "outputs/v18-",
)

REQUIRED_DERIVATION_KEY_ALTERNATIVES: tuple[tuple[str, ...], ...] = (
    ("rb_vs_grad_tail_delta_on_minus_off", "rb_vs_grad_tail_delta_on_minus_off_formula"),
    ("detg_tail200_log10", "detg_tail200_log10_derivation"),
    ("detg_tail200_log10_delta_on_minus_off", "basin_geom_accum_derivation"),
)

ALLOWED_NATIVE_PROVENANCE: frozenset[str] = frozenset(
    {
        "telemetry_jsonl:run_summary",
        "telemetry_jsonl:post_K_raw",
        "telemetry_jsonl:post_g_postblend",
        "run_summary_native",
    }
)

PROMOTING_VERDICT_LITERALS: frozenset[str] = frozenset({"true", "1", "yes", "confirmed", "promoting"})
NON_PROMOTING_VERDICT_LITERALS: frozenset[str] = frozenset({"false", "0", "no", "insufficient", "pending", ""})

BASIN_CARD_REQUIRED_KEYS: tuple[str, ...] = (
    "directionality_confirmed",
    "directionality_basis",
    "directionality_threshold_policy_id",
    "directionality_effect_size",
    "basin_type",
    "spatial_basin_evidence",
    "budget_proxy_name",
    "rb_off_noise_band",
    "redistribution_above_noise",
    "leakage_classification",
    "spark_cooccurs",
    "geometry_destabilization_cooccurs",
    "frozen_regime_cooccurs",
)

REQUIRED_GUARD_SUMMARY_KEYS: tuple[str, ...] = (
    "schema_id",
    "section",
    "guard_suite",
    "status",
    "tests_passed",
    "explore_only_header",
    "guards",
    "negative_tests",
    "claim_surface_snapshot",
    "claim_surface_snapshot_path",
    "claim_surface_unchanged_self_check",
    "repro",
)

NOISE_FLOOR_THRESHOLD_FAMILY_CANDIDATES: tuple[str, ...] = (
    "noise_floor_classification",
    "noise_floor_policy",
    "noise_floor",
)
NOISE_FLOOR_THRESHOLD_FAMILY_CANONICAL_KEY = NOISE_FLOOR_THRESHOLD_FAMILY_CANDIDATES[0]


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _as_mapping(value: Any, *, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _as_non_empty_str(value: Any, *, label: str) -> str:
    out = str(value or "").strip()
    if not out:
        raise ValueError(f"{label} must be a non-empty string")
    return out


def build_explore_only_header() -> dict[str, Any]:
    return {
        "schema_id": "v20_explore_output_header_v1",
        "paper_id": "paper20",
        "paper_title": "Phenomenology of Basins, Identities, Persistence and Readback",
        "lane": "explore_only",
        "claim_surface_change_allowed": False,
        "scope_contract": "v19_sealed_no_claim_surface_mutation",
    }


def build_claim_surface_snapshot(
    *,
    repo_root: Path,
    relative_globs: Sequence[str] = DEFAULT_CLAIM_SURFACE_GLOBS,
) -> dict[str, str]:
    snapshot: dict[str, str] = {}
    for rel_glob in relative_globs:
        for path in sorted(repo_root.glob(rel_glob)):
            if not path.is_file():
                continue
            rel = path.relative_to(repo_root).as_posix()
            snapshot[rel] = _sha256_path(path)
    return snapshot


def canonical_hash_for_snapshot(snapshot: Mapping[str, str]) -> str:
    return _canonical_hash(dict(sorted(snapshot.items())))


def group_claim_surface_snapshot(snapshot: Mapping[str, str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {
        "calibration_bundles": [],
        "calibration_policy_manifests": [],
        "p18_manifests": [],
        "p18_runners": [],
        "guardrails": [],
        "other": [],
    }
    for key in sorted(snapshot.keys()):
        if key.startswith("experiments/policies/calibration/v19/golden/"):
            groups["calibration_bundles"].append(key)
        elif key in {
            "experiments/scripts/manifests/p18_thresholds_v1.json",
            "experiments/scripts/manifests/p18_policy_ids_v1.json",
        }:
            groups["calibration_policy_manifests"].append(key)
        elif key.startswith("experiments/scripts/manifests/"):
            groups["p18_manifests"].append(key)
        elif key in {
            "experiments/scripts/run_p18_campaign.py",
            "experiments/scripts/run_p18_crosspaper_checks.py",
            "experiments/scripts/run_p18_nightly_smoke.py",
        }:
            groups["p18_runners"].append(key)
        elif key == "experiments/scripts/p19_guardrails.py":
            groups["guardrails"].append(key)
        else:
            groups["other"].append(key)
    return groups


def detect_git_revision(*, repo_root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
    except Exception:
        return "unknown"
    if proc.returncode != 0:
        return "unknown"
    return str(proc.stdout.strip() or "unknown")


def build_pre_coding_guardrails_summary(
    *,
    repo_root: Path,
    snapshot: Mapping[str, str],
    snapshot_path: Path,
    tests_passed: int,
    guard_statuses: Sequence[Mapping[str, Any]],
    negative_tests: Sequence[Mapping[str, Any]],
    status: str = "ok",
) -> dict[str, Any]:
    snapshot_keys = sorted(snapshot.keys())
    snapshot_hash = canonical_hash_for_snapshot(snapshot)
    groups = group_claim_surface_snapshot(snapshot)
    payload: dict[str, Any] = {
        "schema_id": "v20_pre_coding_guardrails_smoke_summary_v2",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "section": "Pre-Coding Guardrails",
        "guard_suite": "v20_pre_coding_guardrails_smoke",
        "status": str(status),
        "tests_passed": int(tests_passed),
        "explore_only_header": build_explore_only_header(),
        "guards": [dict(item) for item in guard_statuses],
        "negative_tests": [dict(item) for item in negative_tests],
        "claim_surface_snapshot": {
            "schema_version": "v20_claim_surface_snapshot_v1",
            "entry_count": len(snapshot_keys),
            "keys": snapshot_keys,
            "canonical_hash_sha256": f"sha256:{snapshot_hash}",
            "groups": groups,
            "calibration_policy_coverage": {
                "source_files": [
                    "experiments/scripts/manifests/p18_thresholds_v1.json",
                    "experiments/scripts/manifests/p18_policy_ids_v1.json",
                ],
                "note": "No standalone p19 calibration policy file exists; policy ids and mapping are manifest-defined.",
            },
        },
        "claim_surface_snapshot_path": str(snapshot_path),
        "claim_surface_unchanged_self_check": True,
        "repro": {
            "git_rev": detect_git_revision(repo_root=repo_root),
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "host": socket.gethostname(),
        },
    }
    return payload


def assert_claim_surface_unchanged(before: Mapping[str, str], after: Mapping[str, str]) -> None:
    before_keys = set(before.keys())
    after_keys = set(after.keys())
    missing = sorted(before_keys - after_keys)
    added = sorted(after_keys - before_keys)
    changed = sorted(key for key in before_keys & after_keys if before[key] != after[key])
    if missing or added or changed:
        raise ValueError(
            "Claim surface drift detected: "
            f"missing={missing} added={added} changed={changed}"
        )


def assert_native_telemetry_guard(
    run_summary: Mapping[str, Any],
    *,
    required_keys: Sequence[str] = DEFAULT_REQUIRED_NATIVE_KEYS,
    native_key_provenance: Mapping[str, str] | None = None,
    require_provenance: bool = True,
) -> None:
    missing = [key for key in required_keys if key not in run_summary]
    if missing:
        raise ValueError(f"Missing required native telemetry keys: {missing}")
    forbidden_derived = [
        key
        for key in required_keys
        if key.startswith("derived_") or key.startswith("computed_") or key.endswith("_derived")
    ]
    if forbidden_derived:
        raise ValueError(f"Derived keys cannot be treated as native telemetry requirements: {forbidden_derived}")
    if require_provenance:
        if not isinstance(native_key_provenance, Mapping):
            raise ValueError("native_key_provenance mapping is required for native telemetry guard")
        missing_provenance = [key for key in required_keys if key not in native_key_provenance]
        if missing_provenance:
            raise ValueError(f"Missing native-key provenance entries: {missing_provenance}")
        invalid_source = [
            key
            for key in required_keys
            if str(native_key_provenance.get(key) or "") not in ALLOWED_NATIVE_PROVENANCE
        ]
        if invalid_source:
            raise ValueError(
                "Invalid native-key provenance entries: "
                + ", ".join(f"{key}={native_key_provenance.get(key)!r}" for key in invalid_source)
            )


def assert_gic_terminology_guard(output_text: str, *, spatial_evidence: Mapping[str, Any] | None = None) -> None:
    if "spatial basin" not in output_text.lower():
        return
    evidence = spatial_evidence or {}
    basin_type = str(evidence.get("basin_type") or "").strip()
    strength = str(evidence.get("spatial_basin_evidence") or "").strip().lower()
    if basin_type != "spatial_basin" or strength not in {"partial", "strong"}:
        raise ValueError("Spatial-basin wording requires explicit spatial evidence payload.")


def assert_output_root_segregation(*, repo_root: Path, output_path: Path) -> None:
    try:
        rel = output_path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError as exc:
        raise ValueError(f"Output path must remain inside repository root: {output_path}") from exc
    if not rel.startswith("outputs/"):
        raise ValueError(f"Output path must stay under outputs/: {rel}")
    if any(rel.startswith(prefix) for prefix in CLAIM_OUTPUT_DENY_PREFIXES):
        raise ValueError(f"Output path is in a denied claim-family root: {rel}")
    if not any(rel.startswith(prefix) for prefix in EXPLORE_ROOT_PREFIXES):
        raise ValueError(f"Output path is outside canonical Paper-20 explore roots: {rel}")


def assert_noise_floor_guard(payload: Mapping[str, Any]) -> None:
    if "redistribution_above_noise" not in payload:
        return
    if "budget_proxy_name" not in payload:
        raise ValueError("redistribution_above_noise requires budget_proxy_name")
    if "rb_off_noise_band" not in payload:
        raise ValueError("redistribution_above_noise requires rb_off_noise_band")
    band = payload.get("rb_off_noise_band")
    if not isinstance(band, Mapping):
        raise ValueError("rb_off_noise_band must be an object")
    if "lower" not in band or "upper" not in band:
        raise ValueError("rb_off_noise_band must carry lower/upper bounds")


def assert_data_contract_guard(row_payload: Mapping[str, Any]) -> None:
    telemetry = str(row_payload.get("telemetry_jsonl") or "").strip()
    if not telemetry:
        raise ValueError("telemetry_jsonl is required")
    if not bool(row_payload.get("run_summary_present")):
        raise ValueError("run_summary_present must be true")
    has_persistence = bool(str(row_payload.get("persistence_score_json") or "").strip())
    has_organism = bool(str(row_payload.get("organism_scores_json") or "").strip())
    if not (has_persistence or has_organism):
        raise ValueError("Require persistence_score_json and/or organism_scores_json")


def assert_derivation_contract_guard(manifest_payload: Mapping[str, Any]) -> None:
    deriv = _as_mapping(manifest_payload.get("derivation_contract"), label="derivation_contract")
    for alternatives in REQUIRED_DERIVATION_KEY_ALTERNATIVES:
        if not any(key in deriv for key in alternatives):
            raise ValueError(f"Missing derivation contract key (any of): {alternatives}")
    window_policy = _as_mapping(manifest_payload.get("window_policy"), label="window_policy")
    if int(window_policy.get("tail_window_steps") or 0) <= 0:
        raise ValueError("tail_window_steps must be positive")
    if int(window_policy.get("early_window_steps") or 0) <= 0:
        raise ValueError("early_window_steps must be positive")
    quant = _as_mapping(manifest_payload.get("quantile_policy"), label="quantile_policy")
    if str(quant.get("method") or "") != "nearest_rank":
        raise ValueError("quantile_policy.method must be nearest_rank")


def assert_model_guard(payload: Mapping[str, Any]) -> None:
    has_predictive = bool(payload.get("predictive_model")) or ("model_metrics" in payload)
    if not has_predictive:
        return
    loo_metrics = payload.get("loo_metrics")
    if not isinstance(loo_metrics, Mapping):
        raise ValueError("Predictive outputs require loo_metrics")
    if "model_generalization_ok" not in payload:
        raise ValueError("Predictive outputs require model_generalization_ok")


def assert_history_integral_guard(card_payload: Mapping[str, Any]) -> None:
    if "basin_geom_accum_tail200" not in card_payload:
        raise ValueError("Missing basin_geom_accum_tail200")
    if "basin_geom_accum_policy_id" not in card_payload:
        raise ValueError("Missing basin_geom_accum_policy_id")


def assert_switch_hysteresis_contract(payload: Mapping[str, Any], *, key_name: str = "switch_hysteresis_H") -> None:
    events = payload.get("switch_events")
    if not isinstance(events, list) or not events:
        return
    has_top_level = key_name in payload
    has_per_event = all(isinstance(item, Mapping) and key_name in item for item in events)
    if not (has_top_level or has_per_event):
        raise ValueError(f"switch_events payload must include {key_name} at top-level or per-event")


def threshold_values_hash(bundle_payload: Mapping[str, Any]) -> str:
    threshold_families = _as_mapping(bundle_payload.get("threshold_families"), label="threshold_families")
    return _canonical_hash(dict(sorted((str(k), v) for k, v in threshold_families.items())))


def assert_threshold_policy_present(payload: Mapping[str, Any], *, key_name: str = "threshold_policy_id") -> None:
    _ = _as_non_empty_str(payload.get(key_name), label=key_name)


def resolve_threshold_family(
    bundle_payload: Mapping[str, Any],
    *,
    candidate_keys: Sequence[str],
) -> tuple[str | None, Mapping[str, Any] | None]:
    families_any = bundle_payload.get("threshold_families")
    if not isinstance(families_any, Mapping):
        return None, None
    for key in candidate_keys:
        family = families_any.get(key)
        if isinstance(family, Mapping):
            return str(key), family
    return None, None


def missing_threshold_family_token(*, canonical_key: str) -> str:
    return f"missing_threshold_family:{canonical_key}"


def assert_threshold_bundle_mutation_requires_bump(
    previous_bundle: Mapping[str, Any],
    candidate_bundle: Mapping[str, Any],
) -> None:
    prev_policy = _as_non_empty_str(previous_bundle.get("threshold_policy_id"), label="previous.threshold_policy_id")
    cand_policy = _as_non_empty_str(candidate_bundle.get("threshold_policy_id"), label="candidate.threshold_policy_id")

    prev_hash = str(previous_bundle.get("threshold_values_hash_sha256") or "").strip()
    cand_hash = str(candidate_bundle.get("threshold_values_hash_sha256") or "").strip()
    if not prev_hash.startswith("sha256:"):
        prev_hash = f"sha256:{threshold_values_hash(previous_bundle)}"
    if not cand_hash.startswith("sha256:"):
        cand_hash = f"sha256:{threshold_values_hash(candidate_bundle)}"

    expected_prev = f"sha256:{threshold_values_hash(previous_bundle)}"
    expected_cand = f"sha256:{threshold_values_hash(candidate_bundle)}"
    if prev_hash != expected_prev:
        raise ValueError("previous_bundle threshold_values_hash_sha256 mismatch with threshold_families payload")
    if cand_hash != expected_cand:
        raise ValueError("candidate_bundle threshold_values_hash_sha256 mismatch with threshold_families payload")

    if prev_policy == cand_policy and prev_hash != cand_hash:
        raise ValueError(
            "Threshold values changed without threshold_policy_id bump: "
            f"policy_id={cand_policy} previous_hash={prev_hash} candidate_hash={cand_hash}"
        )


def assert_threshold_family_fail_closed_verdict(
    threshold_bundle: Mapping[str, Any],
    *,
    family_key: str,
    verdict_key: str,
    verdict_value: Any,
) -> None:
    families = _as_mapping(threshold_bundle.get("threshold_families"), label="threshold_families")
    family = _as_mapping(families.get(family_key), label=f"threshold_families.{family_key}")
    calibration_status = str(family.get("calibration_status") or "").strip()
    if calibration_status == "calibrated":
        return

    expected = (
        str(family.get("verdict_before_calibration") or "").strip()
        or str(family.get(f"{verdict_key}_before_calibration") or "").strip()
        or str(threshold_bundle.get("pre_calibration_safe_defaults", {}).get(verdict_key) or "").strip()
        or "insufficient"
    )
    observed = str(verdict_value or "").strip()
    if observed != expected:
        raise ValueError(
            "Fail-closed threshold verdict violation: "
            f"family={family_key} verdict_key={verdict_key} calibration_status={calibration_status!r} "
            f"expected={expected!r} observed={observed!r}"
        )


def verdict_is_promoting(
    verdict_value: Any,
    *,
    calibration_status: str | None = None,
    require_calibrated: bool = False,
) -> bool:
    if require_calibrated and str(calibration_status or "").strip() != "calibrated":
        return False
    if isinstance(verdict_value, bool):
        return bool(verdict_value)
    if verdict_value is None:
        return False
    text = str(verdict_value).strip().lower()
    if text in PROMOTING_VERDICT_LITERALS:
        return True
    if text in NON_PROMOTING_VERDICT_LITERALS:
        return False
    return False


def assert_basin_card_guardrail_fields(card_payload: Mapping[str, Any]) -> None:
    missing = [key for key in BASIN_CARD_REQUIRED_KEYS if key not in card_payload]
    if missing:
        raise ValueError(f"Basin card missing required guardrail fields: {missing}")
    basin_type = str(card_payload.get("basin_type") or "").strip()
    if basin_type != "geometric_identity_cluster" and str(card_payload.get("spatial_basin_evidence") or "").strip() == "none":
        raise ValueError("Non-default basin_type requires spatial_basin_evidence != none")
    leakage = str(card_payload.get("leakage_classification") or "").strip()
    if leakage not in {"drift", "structural_leakage", "insufficient"}:
        raise ValueError("leakage_classification must be drift|structural_leakage|insufficient")
    for key in ("spark_cooccurs", "geometry_destabilization_cooccurs", "frozen_regime_cooccurs"):
        if not isinstance(card_payload.get(key), bool):
            raise ValueError(f"{key} must be boolean")
    band = card_payload.get("rb_off_noise_band")
    if not isinstance(band, Mapping) or "lower" not in band or "upper" not in band:
        raise ValueError("rb_off_noise_band must include lower/upper")


def assert_guard_summary_schema(payload: Mapping[str, Any]) -> None:
    missing = [key for key in REQUIRED_GUARD_SUMMARY_KEYS if key not in payload]
    if missing:
        raise ValueError(f"Guard summary missing required keys: {missing}")
    if str(payload.get("schema_id") or "") not in {
        "v20_pre_coding_guardrails_smoke_summary_v1",
        "v20_pre_coding_guardrails_smoke_summary_v2",
    }:
        raise ValueError("Guard summary schema_id must be v20_pre_coding_guardrails_smoke_summary_v1|v2")
    if str(payload.get("section") or "") != "Pre-Coding Guardrails":
        raise ValueError("Guard summary section must be 'Pre-Coding Guardrails'")
    if not isinstance(payload.get("tests_passed"), int):
        raise ValueError("Guard summary tests_passed must be an integer")
    if not isinstance(payload.get("claim_surface_unchanged_self_check"), bool):
        raise ValueError("Guard summary claim_surface_unchanged_self_check must be bool")
    header = _as_mapping(payload.get("explore_only_header"), label="explore_only_header")
    if str(header.get("schema_id") or "") != "v20_explore_output_header_v1":
        raise ValueError("explore_only_header.schema_id must be v20_explore_output_header_v1")
    if bool(header.get("claim_surface_change_allowed", True)):
        raise ValueError("explore_only_header.claim_surface_change_allowed must be false")
    guards = payload.get("guards")
    if not isinstance(guards, list) or not guards:
        raise ValueError("Guard summary guards must be a non-empty list")
    if any(not isinstance(item, Mapping) for item in guards):
        raise ValueError("Guard summary guards entries must be objects")
    negatives = payload.get("negative_tests")
    if not isinstance(negatives, list):
        raise ValueError("Guard summary negative_tests must be a list")
    snapshot_meta = _as_mapping(payload.get("claim_surface_snapshot"), label="claim_surface_snapshot")
    entry_count = int(snapshot_meta.get("entry_count") or 0)
    keys = snapshot_meta.get("keys")
    if not isinstance(keys, list):
        raise ValueError("claim_surface_snapshot.keys must be a list")
    if len(keys) != entry_count:
        raise ValueError("claim_surface_snapshot.entry_count must equal len(keys)")
    hash_str = str(snapshot_meta.get("canonical_hash_sha256") or "")
    if not hash_str.startswith("sha256:"):
        raise ValueError("claim_surface_snapshot.canonical_hash_sha256 must use sha256: prefix")
    snapshot_path = Path(str(payload.get("claim_surface_snapshot_path") or ""))
    if snapshot_path.exists():
        snapshot_payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
        snap = snapshot_payload.get("snapshot")
        if not isinstance(snap, Mapping):
            raise ValueError("claim_surface_snapshot_path does not contain a snapshot object")
        snap_dict = {str(k): str(v) for k, v in snap.items()}
        if len(snap_dict) != entry_count:
            raise ValueError("snapshot file entry count mismatch with summary entry_count")
        if sorted(snap_dict.keys()) != sorted(str(k) for k in keys):
            raise ValueError("snapshot file keys mismatch with summary keys")
        expected_hash = f"sha256:{canonical_hash_for_snapshot(snap_dict)}"
        if expected_hash != hash_str:
            raise ValueError("snapshot canonical hash mismatch between summary and snapshot file")
    repro = _as_mapping(payload.get("repro"), label="repro")
    for key in ("git_rev", "python", "platform", "host"):
        if key not in repro:
            raise ValueError(f"repro missing required key: {key}")


def write_pre_coding_guardrails_summary(*, out_path: Path, payload: Mapping[str, Any]) -> None:
    assert_guard_summary_schema(payload)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_claim_surface_snapshot(*, repo_root: Path, out_path: Path) -> None:
    snapshot = build_claim_surface_snapshot(repo_root=repo_root)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_id": "v20_claim_surface_snapshot_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": build_explore_only_header(),
        "snapshot": snapshot,
    }
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
