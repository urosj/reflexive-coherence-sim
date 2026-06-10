#!/usr/bin/env python3
"""Paper-18 manifest validation + lock helpers (Sub-Iteration 1A)."""

from __future__ import annotations

import copy
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCHEMA_ID = "p18_campaign_manifest_v1"
ALLOWED_CAMPAIGN_KINDS = {"core_only", "domain_only", "homeostat_only", "mixed"}
ALLOWED_CROSSPAPER_MODES = {"block", "provisional", "off"}
ALLOWED_COMPARABILITY_MODES = {"comparable", "discretization_sweep_noncomparable"}
ALLOWED_REQUIRED_PAPERS = {13, 14, 15, 16}
REQUIRED_ANALYSIS_BUNDLE_KEYS = (
    "window_policy_id",
    "scalar_policy_id",
    "slope_method_id",
    "crossover_persistence_id",
)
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
ALLOWED_BASELINE_HEALTH_POLICY_IDS = {
    "p18_baseline_health_claim_v1",
    "p18_baseline_health_valid_runtime_v1",
    "p18_baseline_health_claim_512_dx0p1_steps2000_v1",
    "p19_baseline_health_claim_calibrated_v1",
}


@dataclass
class P18Error(Exception):
    failure_code: str
    message: str

    def __str__(self) -> str:
        return f"{self.failure_code}: {self.message}"


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_finite_numbers(payload: Any, path: str, errors: list[str]) -> None:
    if isinstance(payload, dict):
        for key, value in payload.items():
            _check_finite_numbers(value, f"{path}.{key}", errors)
        return
    if isinstance(payload, list):
        for idx, value in enumerate(payload):
            _check_finite_numbers(value, f"{path}[{idx}]", errors)
        return
    if isinstance(payload, float) and not math.isfinite(payload):
        errors.append(f"{path}: non-finite float is not allowed")


def _require_dict(payload: dict[str, Any], key: str, errors: list[str]) -> dict[str, Any] | None:
    value = payload.get(key)
    if not isinstance(value, dict):
        errors.append(f"{key}: expected object")
        return None
    return value


def _require_nonempty_str(payload: dict[str, Any], key: str, errors: list[str]) -> str | None:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{key}: expected non-empty string")
        return None
    return value


def _require_int(payload: dict[str, Any], key: str, errors: list[str]) -> int | None:
    value = payload.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        errors.append(f"{key}: expected integer")
        return None
    return value


def _require_number(payload: dict[str, Any], key: str, errors: list[str]) -> float | None:
    value = payload.get(key)
    if not _is_number(value):
        errors.append(f"{key}: expected numeric value")
        return None
    return float(value)


def _validate_tolerance_block(path: str, payload: dict[str, Any], errors: list[str]) -> None:
    abs_val = payload.get("abs")
    rel_val = payload.get("rel")
    if not _is_number(abs_val) or float(abs_val) < 0.0:
        errors.append(f"{path}.abs: expected non-negative number")
    if not _is_number(rel_val) or float(rel_val) < 0.0:
        errors.append(f"{path}.rel: expected non-negative number")


def validate_manifest_payload(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _check_finite_numbers(payload, "manifest", errors)

    schema_id = payload.get("schema_id")
    if schema_id != SCHEMA_ID:
        errors.append(f"schema_id: expected '{SCHEMA_ID}'")

    _require_nonempty_str(payload, "campaign_id", errors)

    baseline_health_policy_id = payload.get("baseline_health_policy_id")
    if baseline_health_policy_id is not None:
        if (
            not isinstance(baseline_health_policy_id, str)
            or baseline_health_policy_id not in ALLOWED_BASELINE_HEALTH_POLICY_IDS
        ):
            errors.append(
                "baseline_health_policy_id: expected one of "
                + ", ".join(sorted(ALLOWED_BASELINE_HEALTH_POLICY_IDS))
            )

    campaign_kind = payload.get("campaign_kind")
    if campaign_kind not in ALLOWED_CAMPAIGN_KINDS:
        errors.append(
            "campaign_kind: expected one of "
            + ", ".join(sorted(ALLOWED_CAMPAIGN_KINDS))
        )

    analysis_bundle = _require_dict(payload, "analysis_bundle", errors)
    if analysis_bundle is not None:
        for key in REQUIRED_ANALYSIS_BUNDLE_KEYS:
            _require_nonempty_str(analysis_bundle, key, errors)

    envelope = _require_dict(payload, "envelope", errors)
    if envelope is not None:
        if "seed" in envelope or "envelope_seed" in envelope:
            errors.append(
                "envelope: seed must be row-level (baseline.seeds/sweep.seeds), not envelope-level"
            )
        for key in REQUIRED_ENVELOPE_KEYS:
            if key in {"nx", "ny", "steps_fast", "steps_long"}:
                _require_int(envelope, key, errors)
            elif key == "dx":
                _require_number(envelope, key, errors)
            else:
                _require_nonempty_str(envelope, key, errors)
        allow_mixed = envelope.get("allow_mixed_envelopes")
        if not isinstance(allow_mixed, bool):
            errors.append("envelope.allow_mixed_envelopes: expected boolean")

    baseline = _require_dict(payload, "baseline", errors)
    if baseline is not None:
        if not isinstance(baseline.get("row_spec"), dict):
            errors.append("baseline.row_spec: expected object")
        seeds = baseline.get("seeds")
        if not isinstance(seeds, list) or not seeds:
            errors.append("baseline.seeds: expected non-empty list of integers")
        elif not all(isinstance(v, int) and not isinstance(v, bool) for v in seeds):
            errors.append("baseline.seeds: expected integers")

    if not isinstance(payload.get("fixed_knobs"), dict):
        errors.append("fixed_knobs: expected object")

    sweep = _require_dict(payload, "sweep", errors)
    if sweep is not None:
        knob_specs = sweep.get("knob_specs")
        if not isinstance(knob_specs, list) or not knob_specs:
            errors.append("sweep.knob_specs: expected non-empty list")
        else:
            for idx, spec in enumerate(knob_specs):
                if not isinstance(spec, dict):
                    errors.append(f"sweep.knob_specs[{idx}]: expected object")
                    continue
                _require_nonempty_str(spec, "knob", errors)
                _require_nonempty_str(spec, "family", errors)
                values = spec.get("values")
                if not isinstance(values, list) or not values:
                    errors.append(f"sweep.knob_specs[{idx}].values: expected non-empty list")
        sweep_seeds = sweep.get("seeds")
        if not isinstance(sweep_seeds, list) or not sweep_seeds:
            errors.append("sweep.seeds: expected non-empty list of integers")
        elif not all(isinstance(v, int) and not isinstance(v, bool) for v in sweep_seeds):
            errors.append("sweep.seeds: expected integers")

    acceptance = _require_dict(payload, "acceptance", errors)
    acceptance_rule_id: str | None = None
    if acceptance is not None:
        acceptance_rule_id = _require_nonempty_str(acceptance, "rule_id", errors)

    threshold_bundle = _require_dict(payload, "threshold_bundle", errors)
    if threshold_bundle is not None:
        _require_nonempty_str(threshold_bundle, "bundle_id", errors)

    policy_bundle = _require_dict(payload, "policy_bundle", errors)
    if policy_bundle is not None:
        _require_nonempty_str(policy_bundle, "bundle_id", errors)

    promotion = _require_dict(payload, "promotion", errors)
    promotion_rule_id: str | None = None
    if promotion is not None:
        _require_int(promotion, "stage1_horizon_steps", errors)
        _require_int(promotion, "stage2_horizon_steps", errors)
        _require_int(promotion, "max_stage2_rows_per_seed", errors)
        promotion_rule_id = _require_nonempty_str(promotion, "ranking_rule_id", errors)

    if (
        isinstance(acceptance_rule_id, str)
        and isinstance(promotion_rule_id, str)
        and acceptance_rule_id != promotion_rule_id
    ):
        errors.append(
            "acceptance.rule_id must match promotion.ranking_rule_id "
            f"(got {acceptance_rule_id!r} vs {promotion_rule_id!r})"
        )

    boundary_probe = _require_dict(payload, "boundary_probe", errors)
    if boundary_probe is not None:
        _require_nonempty_str(boundary_probe, "probe_policy_id", errors)
        if not isinstance(boundary_probe.get("enabled"), bool):
            errors.append("boundary_probe.enabled: expected boolean")

    crosspaper = _require_dict(payload, "crosspaper", errors)
    if crosspaper is not None:
        mode = crosspaper.get("mode")
        if mode not in ALLOWED_CROSSPAPER_MODES:
            errors.append(
                "crosspaper.mode: expected one of "
                + ", ".join(sorted(ALLOWED_CROSSPAPER_MODES))
            )
        required_papers = crosspaper.get("required_papers")
        if not isinstance(required_papers, list):
            errors.append("crosspaper.required_papers: expected list")
        else:
            invalid = [v for v in required_papers if v not in ALLOWED_REQUIRED_PAPERS]
            if invalid:
                errors.append(
                    "crosspaper.required_papers: unsupported paper ids "
                    + ", ".join(str(v) for v in sorted(set(invalid)))
                )

    discretization = _require_dict(payload, "discretization", errors)
    if discretization is not None:
        comparability_mode = discretization.get("comparability_mode")
        if comparability_mode not in ALLOWED_COMPARABILITY_MODES:
            errors.append(
                "discretization.comparability_mode: expected one of "
                + ", ".join(sorted(ALLOWED_COMPARABILITY_MODES))
            )
        rescaling_note = discretization.get("rescaling_note")
        if rescaling_note is not None and not isinstance(rescaling_note, str):
            errors.append("discretization.rescaling_note: expected string or null")

    tolerances = _require_dict(payload, "tolerances", errors)
    if tolerances is not None:
        baseline_health = _require_dict(tolerances, "baseline_health", errors)
        if baseline_health is not None:
            for tol_key in ("R_tail_over_init", "p2r_tail_over_init", "J_clamp_hit_fraction", "dt_adv_fallback_fraction"):
                block = baseline_health.get(tol_key)
                if not isinstance(block, dict):
                    errors.append(f"tolerances.baseline_health.{tol_key}: expected object")
                    continue
                _validate_tolerance_block(f"tolerances.baseline_health.{tol_key}", block, errors)

    return errors


def load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise P18Error("failed_manifest_validation", f"Missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise P18Error("failed_manifest_validation", f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise P18Error("failed_manifest_validation", f"{path}: expected top-level object")
    return payload


def canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n", encoding="utf-8")


def _bundle_hash_for(bundle_path: Path) -> str:
    try:
        payload = load_json(bundle_path)
    except P18Error as exc:
        raise P18Error("failed_lock_generation", exc.message) from exc
    return sha256_json(payload)


def _file_sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def _resolve_bundle_path(manifest_dir: Path, bundle_id: str, explicit_path: Path | None) -> Path:
    if explicit_path is not None:
        return explicit_path.resolve()
    auto = manifest_dir / f"{bundle_id}.json"
    if auto.exists():
        return auto.resolve()
    repo_manifests = Path(__file__).resolve().parent / "manifests"
    fallback = repo_manifests / f"{bundle_id}.json"
    if fallback.exists():
        return fallback.resolve()
    raise P18Error(
        "failed_lock_generation",
        (
            f"Unable to resolve bundle '{bundle_id}' under {manifest_dir} "
            f"or {repo_manifests}; pass explicit path."
        ),
    )


def _analysis_bundle_lineage_id(analysis_bundle: dict[str, Any]) -> str:
    return sha256_json(analysis_bundle)


def _infer_simulator_lane(*, sim_script: str) -> str:
    script_name = Path(str(sim_script or "")).name.lower()
    if script_name.startswith("simulation-v19"):
        return "v19"
    if script_name.startswith("simulation-v18"):
        return "v18"
    if script_name.startswith("simulation-v"):
        digits: list[str] = []
        for char in script_name[len("simulation-v") :]:
            if char.isdigit():
                digits.append(char)
                continue
            break
        if digits:
            return "v" + "".join(digits)
    return "unknown"


def _infer_sim_version(*, sim_script: str) -> str:
    lane = _infer_simulator_lane(sim_script=sim_script)
    return lane if lane != "unknown" else "unknown"


def _resolve_sim_script_path(*, sim_script: str) -> Path:
    sim_path = Path(sim_script)
    if sim_path.is_absolute():
        return sim_path.resolve()
    return (Path(__file__).resolve().parents[2] / sim_path).resolve()


def _envelope_hash_inputs_from_manifest(payload: dict[str, Any]) -> dict[str, Any]:
    envelope = payload["envelope"]
    out = {key: envelope[key] for key in REQUIRED_ENVELOPE_KEYS}
    out["simulator_lane"] = _infer_simulator_lane(sim_script=str(envelope.get("sim_script") or ""))
    return out


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _enforce_output_root_safety(
    *,
    out_root: Path,
    manifest_hash: str,
    envelope_hash: str,
    allow_mixed_envelopes: bool,
) -> None:
    manifest_hash_path = out_root / "manifest" / "campaign_manifest_hash.txt"
    envelope_hash_path = out_root / "manifest" / "envelope_hash.txt"

    if manifest_hash_path.exists():
        existing = manifest_hash_path.read_text(encoding="utf-8").strip()
        if existing and existing != manifest_hash:
            raise P18Error(
                "failed_output_root_safety",
                (
                    "Output root already has a different manifest hash "
                    f"(existing={existing}, incoming={manifest_hash})."
                ),
            )

    if envelope_hash_path.exists() and not allow_mixed_envelopes:
        existing = envelope_hash_path.read_text(encoding="utf-8").strip()
        if existing and existing != envelope_hash:
            raise P18Error(
                "failed_output_root_safety",
                (
                    "Output root already has a different envelope hash "
                    f"(existing={existing}, incoming={envelope_hash})."
                ),
            )


def lock_manifest(
    *,
    manifest_path: Path,
    out_root: Path,
    policy_bundle_path: Path | None,
    threshold_bundle_path: Path | None,
) -> dict[str, Any]:
    user_manifest = load_json(manifest_path)
    errors = validate_manifest_payload(user_manifest)
    if errors:
        raise P18Error(
            "failed_manifest_validation",
            "Manifest validation failed: " + "; ".join(errors),
        )

    manifests_dir = (manifest_path.resolve().parent if manifest_path.parent else Path(".")).resolve()
    threshold_bundle_id = str(user_manifest["threshold_bundle"]["bundle_id"])
    policy_bundle_id = str(user_manifest["policy_bundle"]["bundle_id"])
    threshold_path = _resolve_bundle_path(manifests_dir, threshold_bundle_id, threshold_bundle_path)
    policy_path = _resolve_bundle_path(manifests_dir, policy_bundle_id, policy_bundle_path)

    threshold_hash = _bundle_hash_for(threshold_path)
    policy_hash = _bundle_hash_for(policy_path)

    lock_payload = copy.deepcopy(user_manifest)
    lock_payload["analysis_bundle_lineage_id"] = _analysis_bundle_lineage_id(lock_payload["analysis_bundle"])
    lock_payload["threshold_bundle"]["bundle_hash"] = threshold_hash
    lock_payload["policy_bundle"]["bundle_hash"] = policy_hash
    lock_payload["threshold_bundle"]["bundle_path"] = str(threshold_path)
    lock_payload["policy_bundle"]["bundle_path"] = str(policy_path)
    sim_script = str((lock_payload.get("envelope") or {}).get("sim_script") or "")
    sim_lane = _infer_simulator_lane(sim_script=sim_script)
    if "baseline_health_policy_id" not in lock_payload:
        if sim_lane == "v19":
            lock_payload["baseline_health_policy_id"] = "p19_baseline_health_claim_calibrated_v1"
        else:
            lock_payload["baseline_health_policy_id"] = "p18_baseline_health_claim_v1"
    lock_payload["sim_family"] = sim_lane
    lock_payload["sim_version"] = _infer_sim_version(sim_script=sim_script)
    lock_payload["envelope"]["sim_family"] = sim_lane
    lock_payload["envelope"]["sim_script_name"] = Path(sim_script).name
    sim_script_path = _resolve_sim_script_path(sim_script=sim_script)
    lock_payload["envelope"]["sim_script_hash"] = (
        _file_sha256(sim_script_path) if sim_script and sim_script_path.exists() else ""
    )

    envelope_hash_inputs = _envelope_hash_inputs_from_manifest(lock_payload)
    envelope_hash = sha256_json(envelope_hash_inputs)
    lock_payload["envelope"]["envelope_hash"] = envelope_hash

    # Hash identity is content-based: include bundle hashes, exclude local bundle paths.
    manifest_hash_payload = copy.deepcopy(lock_payload)
    manifest_hash_payload.get("threshold_bundle", {}).pop("bundle_path", None)
    manifest_hash_payload.get("policy_bundle", {}).pop("bundle_path", None)
    manifest_hash = sha256_json(manifest_hash_payload)
    _enforce_output_root_safety(
        out_root=out_root,
        manifest_hash=manifest_hash,
        envelope_hash=envelope_hash,
        allow_mixed_envelopes=bool(lock_payload["envelope"]["allow_mixed_envelopes"]),
    )

    manifest_dir = out_root / "manifest"
    reports_dir = out_root / "reports"
    write_json(manifest_dir / "campaign_manifest.lock.json", lock_payload)
    _write_text(manifest_dir / "campaign_manifest_hash.txt", manifest_hash + "\n")
    write_json(manifest_dir / "envelope_hash_inputs.json", envelope_hash_inputs)
    _write_text(manifest_dir / "envelope_hash.txt", envelope_hash + "\n")

    done_payload = {
        "subiter_id": "1A",
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lock_payload["analysis_bundle_lineage_id"],
        "timestamp": _utc_now_iso(),
        "envelope_hash": envelope_hash,
        "sim_identity": {
            "sim_family": lock_payload.get("sim_family"),
            "sim_version": lock_payload.get("sim_version"),
            "sim_script": lock_payload["envelope"].get("sim_script"),
            "sim_script_name": lock_payload["envelope"].get("sim_script_name"),
            "sim_script_hash": lock_payload["envelope"].get("sim_script_hash"),
        },
    }
    write_json(reports_dir / "1A.done.json", done_payload)

    return {
        "campaign_id": lock_payload["campaign_id"],
        "manifest_hash": manifest_hash,
        "envelope_hash": envelope_hash,
        "analysis_bundle_lineage_id": lock_payload["analysis_bundle_lineage_id"],
        "lock_path": str((manifest_dir / "campaign_manifest.lock.json")),
        "done_path": str((reports_dir / "1A.done.json")),
    }
