#!/usr/bin/env python3
"""Paper-18 Sub-Iteration 3B cross-paper envelope mapping and verdict bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SUBITER_ID = "3B"
DEFAULT_CROSSPAPER_POLICY_ID = "p18_crosspaper_policy_v1"
ALLOWED_CROSSPAPER_MODES = {"block", "provisional", "off"}
ALLOWED_REQUIRED_PAPERS = {13, 14, 15, 16}
ALLOWED_RUN_MODES = {"claim", "explore"}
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


@dataclass
class CrosspaperError(Exception):
    failure_code: str
    message: str

    def __str__(self) -> str:
        return f"{self.failure_code}: {self.message}"


@dataclass(frozen=True)
class CrosspaperPhaseConfig:
    run_mode: str
    subiter_id: str


def _utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def load_json(path: Path, *, failure_code: str, label: str) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise CrosspaperError(failure_code, f"Missing {label}: {path}") from exc
    except json.JSONDecodeError as exc:
        raise CrosspaperError(failure_code, f"Invalid JSON in {label} {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise CrosspaperError(failure_code, f"{label} must be a JSON object: {path}")
    return payload


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )


def _write_failure(
    *,
    reports_dir: Path,
    subiter_id: str,
    failure_code: str,
    message: str,
    manifest_hash: str | None,
    analysis_bundle_lineage_id: str | None,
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
    }
    write_json(reports_dir / f"{subiter_id}.failure.json", payload)
    (reports_dir / "failure_code.txt").write_text(failure_code + "\n", encoding="utf-8")


def _clear_failure_artifacts(*, reports_dir: Path, subiter_id: str) -> None:
    failure_path = reports_dir / f"{subiter_id}.failure.json"
    if failure_path.exists():
        failure_path.unlink()
    failure_code_path = reports_dir / "failure_code.txt"
    if failure_code_path.exists():
        failure_code_path.unlink()


def _clear_success_artifacts(
    *,
    reports_dir: Path,
    subiter_id: str,
    run_mode: str,
) -> None:
    for path in (
        reports_dir / f"{subiter_id}.done.json",
        reports_dir / f"{subiter_id}.done_marker_checks.json",
        reports_dir / f"{subiter_id}.crosspaper_envelope_mapping.json",
        reports_dir / f"{subiter_id}.crosspaper_verdict.json",
        reports_dir / f"{subiter_id}.evidence.json",
    ):
        if path.exists():
            path.unlink()
    paper_checks_root = reports_dir / f"{subiter_id}.paper_checks"
    if paper_checks_root.exists() and paper_checks_root.is_dir():
        shutil.rmtree(paper_checks_root)
    for path in (
        reports_dir / "crosspaper_envelope_mapping.json",
        reports_dir / "crosspaper_report.json",
    ):
        if path.exists():
            path.unlink()


def _resolve_phase_config(args: argparse.Namespace) -> CrosspaperPhaseConfig:
    mode_raw = str(getattr(args, "mode", "") or "").strip().lower()
    if mode_raw and mode_raw not in ALLOWED_RUN_MODES:
        raise CrosspaperError(
            "failed_crosspaper_policy_violation",
            f"Unsupported 3B mode: {mode_raw!r}",
        )
    return CrosspaperPhaseConfig(
        run_mode=(mode_raw or "claim"),
        subiter_id=SUBITER_ID,
    )


def _path_to_relpath_str(path: Path, *, root: Path) -> str:
    p = path.resolve()
    root_resolved = root.resolve()
    try:
        return str(p.relative_to(root_resolved))
    except ValueError:
        return str(p)


def _path_to_repo_relpath_str(path: Path) -> str:
    p = path.resolve()
    cwd = Path.cwd().resolve()
    try:
        return str(p.relative_to(cwd))
    except ValueError:
        return str(p)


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


def _bundle_hashes_view(value: Any) -> dict[str, str]:
    if not isinstance(value, dict):
        value = {}
    return {
        "policy_bundle": str(value.get("policy_bundle") or ""),
        "threshold_bundle": str(value.get("threshold_bundle") or ""),
    }


def _assert_done_prereq(
    *,
    out_dir: Path,
    subiter_id: str,
    manifest_hash: str,
    analysis_bundle_lineage_id: str,
    expected_sim_identity: dict[str, str] | None = None,
) -> dict[str, Any]:
    done_path = out_dir / "reports" / f"{subiter_id}.done.json"
    payload = load_json(
        done_path,
        failure_code="failed_prerequisite_mismatch_3B",
        label=f"{subiter_id} done payload",
    )
    if str(payload.get("subiter_id") or "") != subiter_id:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            f"{done_path.name} subiter_id mismatch: expected={subiter_id!r}",
        )
    if str(payload.get("manifest_hash") or "") != manifest_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            f"{done_path.name} manifest_hash mismatch against 1A/root identity",
        )
    if str(payload.get("analysis_bundle_lineage_id") or "") != analysis_bundle_lineage_id:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            f"{done_path.name} analysis_bundle_lineage_id mismatch against 1A/root identity",
        )
    if expected_sim_identity is not None:
        observed_identity = payload.get("sim_identity")
        if not isinstance(observed_identity, dict):
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                f"{done_path.name} missing required sim_identity payload",
            )
        for key in ("sim_family", "sim_version", "sim_script", "sim_script_name", "sim_script_hash"):
            observed_value = str(observed_identity.get(key) or "")
            expected_value = str(expected_sim_identity.get(key) or "")
            if not observed_value:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"{done_path.name} sim_identity.{key} must be a non-empty string",
                )
            if expected_value and observed_value != expected_value:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    (
                        f"{done_path.name} sim_identity.{key} mismatch against lock identity: "
                        f"expected={expected_value!r} observed={observed_value!r}"
                    ),
                )
    return payload


def _load_optional_explore_taxonomy_prereq(
    *,
    out_dir: Path,
    reports_dir: Path,
    manifest_hash: str,
    analysis_bundle_lineage_id: str,
    envelope_hash: str,
    expected_bundle_hashes: dict[str, str],
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    done_path = reports_dir / "2B.explore.done.json"
    taxonomy_path = reports_dir / "2B.explore_taxonomy.json"
    done_exists = done_path.exists()
    taxonomy_exists = taxonomy_path.exists()
    if not done_exists and not taxonomy_exists:
        return None, None
    if done_exists != taxonomy_exists:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            (
                "Explore taxonomy artifacts are partial; require both "
                "reports/2B.explore.done.json and reports/2B.explore_taxonomy.json"
            ),
        )
    done_payload = load_json(
        done_path,
        failure_code="failed_prerequisite_mismatch_2B_explore",
        label="2B.explore.done payload",
    )
    taxonomy_payload = load_json(
        taxonomy_path,
        failure_code="failed_prerequisite_mismatch_2B_explore",
        label="2B.explore taxonomy payload",
    )

    if str(done_payload.get("subiter_id") or "") != "2B.explore":
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore.done.json subiter_id must be '2B.explore'",
        )
    for label, payload in (
        ("2B.explore.done.json", done_payload),
        ("2B.explore_taxonomy.json", taxonomy_payload),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash != manifest_hash:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} manifest_hash mismatch against campaign identity",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage != analysis_bundle_lineage_id:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} analysis_bundle_lineage_id mismatch against campaign identity",
            )
        payload_envelope_hash = str(payload.get("envelope_hash") or "")
        if payload_envelope_hash and payload_envelope_hash != envelope_hash:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} envelope_hash mismatch against campaign identity",
            )
        taxonomy_mode = str(payload.get("taxonomy_mode") or "")
        if taxonomy_mode != "exploration_non_claim":
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} taxonomy_mode must be exploration_non_claim",
            )
        claim_eligible = payload.get("claim_eligible")
        if claim_eligible is not False:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                f"{label} claim_eligible must be false",
            )
        observed_bundle_hashes = _bundle_hashes_view(payload.get("bundle_hashes"))
        if any(observed_bundle_hashes.values()) and observed_bundle_hashes != expected_bundle_hashes:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                (
                    f"{label} bundle_hashes mismatch against lock manifest: "
                    f"expected={expected_bundle_hashes} observed={observed_bundle_hashes}"
                ),
            )
    taxonomy_rows = taxonomy_payload.get("rows")
    if not isinstance(taxonomy_rows, list):
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore_taxonomy.json rows must be a list",
        )
    policy_id = str(taxonomy_payload.get("taxonomy_policy_id") or "")
    policy_hash = str(taxonomy_payload.get("taxonomy_policy_hash") or "")
    if not policy_id or not policy_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore_taxonomy.json must include taxonomy_policy_id and taxonomy_policy_hash",
        )
    done_taxonomy_hash = str(done_payload.get("taxonomy_hash") or "")
    observed_taxonomy_hash = str(taxonomy_payload.get("taxonomy_hash") or "")
    if done_taxonomy_hash and observed_taxonomy_hash and done_taxonomy_hash != observed_taxonomy_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            (
                "2B.explore taxonomy_hash mismatch between done payload and taxonomy payload: "
                f"done={done_taxonomy_hash} taxonomy={observed_taxonomy_hash}"
            ),
        )
    done_row_plan_hash = str(done_payload.get("row_plan_hash") or "")
    taxonomy_row_plan_hash = str(taxonomy_payload.get("row_plan_hash") or "")
    if not done_row_plan_hash or not taxonomy_row_plan_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            "2B.explore artifacts must include row_plan_hash in done and taxonomy payloads",
        )
    if done_row_plan_hash != taxonomy_row_plan_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_2B_explore",
            (
                "2B.explore row_plan_hash mismatch between done payload and taxonomy payload: "
                f"done={done_row_plan_hash} taxonomy={taxonomy_row_plan_hash}"
            ),
        )
    return done_payload, taxonomy_payload


def _assert_lock_bundle_integrity(lock_payload: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for bundle_key in ("threshold_bundle", "policy_bundle"):
        bundle_payload = lock_payload.get(bundle_key)
        if not isinstance(bundle_payload, dict):
            raise CrosspaperError(
                "failed_lock_bundle_integrity",
                f"lock manifest missing object '{bundle_key}'",
            )
        bundle_path_raw = bundle_payload.get("bundle_path")
        bundle_hash_expected = str(bundle_payload.get("bundle_hash") or "")
        if not isinstance(bundle_path_raw, str) or not bundle_path_raw:
            raise CrosspaperError(
                "failed_lock_bundle_integrity",
                f"{bundle_key}.bundle_path missing in lock manifest",
            )
        if not bundle_hash_expected:
            raise CrosspaperError(
                "failed_lock_bundle_integrity",
                f"{bundle_key}.bundle_hash missing in lock manifest",
            )
        payload = load_json(
            Path(bundle_path_raw),
            failure_code="failed_lock_bundle_integrity",
            label=f"{bundle_key} payload",
        )
        bundle_hash_observed = sha256_json(payload)
        if bundle_hash_observed != bundle_hash_expected:
            raise CrosspaperError(
                "failed_lock_bundle_integrity",
                (
                    f"{bundle_key}.bundle_hash mismatch: "
                    f"expected={bundle_hash_expected} observed={bundle_hash_observed}"
                ),
            )
        out[bundle_key] = bundle_hash_expected
    return out


def _init_field_family(init_field_path: str) -> str:
    parts = [token for token in Path(init_field_path).parts if token]
    for token in parts:
        if token.startswith("cell-"):
            return token
    return "unknown"


def _infer_sim_family(*, sim_script: str, declared_family: str) -> str:
    family = str(declared_family or "").strip().lower()
    if family:
        return family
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


def _sim_identity_from_lock_payload(lock_payload: dict[str, Any]) -> dict[str, str]:
    envelope = lock_payload.get("envelope")
    if not isinstance(envelope, dict):
        envelope = {}
    sim_script = str(envelope.get("sim_script") or "")
    sim_version = str(lock_payload.get("sim_version") or "")
    if not sim_version:
        sim_version = _infer_sim_family(sim_script=sim_script, declared_family="")
    sim_family = _infer_sim_family(
        sim_script=sim_script,
        declared_family=str(lock_payload.get("sim_family") or envelope.get("sim_family") or ""),
    )
    return {
        "sim_family": sim_family,
        "sim_version": sim_version,
        "sim_script": sim_script,
        "sim_script_name": str(envelope.get("sim_script_name") or Path(sim_script).name),
        "sim_script_hash": str(envelope.get("sim_script_hash") or ""),
    }


def _resolve_crosspaper_policy(
    *,
    policy_id: str,
    lock_manifest_path: Path,
) -> tuple[Path, dict[str, Any]]:
    search_roots = [
        Path("experiments/scripts/manifests").resolve(),
        lock_manifest_path.parent.resolve(),
    ]
    candidates: list[Path] = []
    for root in search_roots:
        if not root.exists():
            continue
        for path in sorted(root.glob("*.json")):
            candidates.append(path)

    for path in candidates:
        payload = load_json(
            path,
            failure_code="failed_crosspaper_mapping_incomplete",
            label="crosspaper policy candidate",
        )
        schema_id = str(payload.get("schema_id") or "")
        observed = str(payload.get("crosspaper_policy_id") or "")
        if schema_id == policy_id or observed == policy_id:
            return path, payload
    raise CrosspaperError(
        "failed_crosspaper_mapping_incomplete",
        (
            f"Unable to resolve crosspaper policy '{policy_id}' under "
            + ", ".join(str(root) for root in search_roots)
        ),
    )


def _validate_crosspaper_policy(
    *,
    payload: dict[str, Any],
    policy_id: str,
) -> dict[str, Any]:
    observed_policy_id = str(payload.get("crosspaper_policy_id") or payload.get("schema_id") or "")
    if observed_policy_id != policy_id:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            f"crosspaper policy id mismatch: expected={policy_id} observed={observed_policy_id}",
        )
    required_mapping_keys = payload.get("required_mapping_keys")
    if not isinstance(required_mapping_keys, list) or not required_mapping_keys:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy required_mapping_keys must be a non-empty list",
        )
    normalized_required_mapping_keys: list[str] = []
    for key in required_mapping_keys:
        if not isinstance(key, str) or not key.strip():
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                "crosspaper policy required_mapping_keys entries must be non-empty strings",
            )
        normalized_required_mapping_keys.append(key.strip())

    comparability_rules = payload.get("comparability_rules")
    if not isinstance(comparability_rules, dict):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy comparability_rules must be an object",
        )
    bool_fields = (
        "require_same_cell",
        "require_same_init_field_family",
        "require_same_resolution",
        "require_same_analysis_bundle_lineage",
    )
    for key in bool_fields:
        if not isinstance(comparability_rules.get(key), bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy comparability_rules.{key} must be boolean",
            )
    allow_rescaling_papers = comparability_rules.get("allow_rescaling_papers")
    if not isinstance(allow_rescaling_papers, list):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy comparability_rules.allow_rescaling_papers must be a list",
        )
    allow_rescaling_set: set[int] = set()
    for item in allow_rescaling_papers:
        if not isinstance(item, int) or isinstance(item, bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                "crosspaper policy allow_rescaling_papers entries must be integers",
            )
        allow_rescaling_set.add(int(item))

    require_same_modes = comparability_rules.get("require_same_modes")
    if not isinstance(require_same_modes, list):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy comparability_rules.require_same_modes must be a list",
        )
    normalized_modes: list[str] = []
    for mode_key in require_same_modes:
        if not isinstance(mode_key, str) or not mode_key.strip():
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                "crosspaper policy require_same_modes entries must be non-empty strings",
            )
        normalized_modes.append(mode_key.strip())

    require_operator_anchors_for_papers = comparability_rules.get("require_operator_anchors_for_papers")
    if not isinstance(require_operator_anchors_for_papers, list):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy comparability_rules.require_operator_anchors_for_papers must be a list",
        )
    require_operator_anchor_set: set[int] = set()
    for item in require_operator_anchors_for_papers:
        if not isinstance(item, int) or isinstance(item, bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                "crosspaper policy require_operator_anchors_for_papers entries must be integers",
            )
        require_operator_anchor_set.add(int(item))
    execution_policy = payload.get("execution_policy")
    if execution_policy is None:
        execution_policy = {}
    if not isinstance(execution_policy, dict):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy execution_policy must be an object",
        )
    provisional_allows_mapping_only = execution_policy.get("provisional_allows_mapping_only", False)
    if not isinstance(provisional_allows_mapping_only, bool):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy execution_policy.provisional_allows_mapping_only must be boolean",
        )
    require_evaluator_artifacts = execution_policy.get("require_evaluator_artifacts", True)
    if not isinstance(require_evaluator_artifacts, bool):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy execution_policy.require_evaluator_artifacts must be boolean",
        )
    execution_mode_id = str(
        execution_policy.get("execution_mode_id")
        or "p18_crosspaper_execution_contract_only_v1"
    )
    if not execution_mode_id:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy execution_policy.execution_mode_id must be non-empty string",
        )
    cross_family_rules = payload.get("cross_family_rules")
    if cross_family_rules is None:
        cross_family_rules = {}
    if not isinstance(cross_family_rules, dict):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy cross_family_rules must be an object",
        )
    reference_sim_family = str(cross_family_rules.get("reference_sim_family") or "v18").strip().lower()
    if not reference_sim_family:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy cross_family_rules.reference_sim_family must be non-empty string",
        )
    allow_cross_sim_family_default = cross_family_rules.get("allow_cross_sim_family_default", False)
    if not isinstance(allow_cross_sim_family_default, bool):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy cross_family_rules.allow_cross_sim_family_default must be boolean",
        )

    paper_rules = payload.get("paper_rules")
    if not isinstance(paper_rules, dict) or not paper_rules:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper policy paper_rules must be a non-empty object",
        )
    normalized_paper_rules: dict[int, dict[str, Any]] = {}
    for key, value in paper_rules.items():
        if not isinstance(key, str) or not key.isdigit():
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules key must be numeric string: {key!r}",
            )
        paper_id = int(key)
        if paper_id not in ALLOWED_REQUIRED_PAPERS:
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules contains unsupported paper id {paper_id}",
            )
        if not isinstance(value, dict):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules[{paper_id}] must be object",
            )
        enabled = value.get("enabled")
        if not isinstance(enabled, bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules[{paper_id}].enabled must be boolean",
            )
        allow_rescaling = value.get("allow_rescaling")
        if not isinstance(allow_rescaling, bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules[{paper_id}].allow_rescaling must be boolean",
            )
        requires_operator_anchors = value.get("requires_operator_anchors")
        if not isinstance(requires_operator_anchors, bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules[{paper_id}].requires_operator_anchors must be boolean",
            )
        evaluator_id = value.get("evaluator_id")
        if not isinstance(evaluator_id, str) or not evaluator_id.strip():
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules[{paper_id}].evaluator_id must be non-empty string",
            )
        envelope_overrides = value.get("paper_envelope_overrides")
        if envelope_overrides is None:
            envelope_overrides = {}
        if not isinstance(envelope_overrides, dict):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy paper_rules[{paper_id}].paper_envelope_overrides must be object",
            )
        normalized_paper_rules[paper_id] = {
            "enabled": enabled,
            "allow_rescaling": allow_rescaling,
            "requires_operator_anchors": requires_operator_anchors,
            "evaluator_id": evaluator_id.strip(),
            "paper_envelope_overrides": envelope_overrides,
        }

    return {
        "required_mapping_keys": normalized_required_mapping_keys,
        "comparability_rules": {
            "require_same_cell": bool(comparability_rules["require_same_cell"]),
            "require_same_init_field_family": bool(comparability_rules["require_same_init_field_family"]),
            "require_same_resolution": bool(comparability_rules["require_same_resolution"]),
            "allow_rescaling_papers": sorted(allow_rescaling_set),
            "require_same_analysis_bundle_lineage": bool(comparability_rules["require_same_analysis_bundle_lineage"]),
            "require_same_modes": normalized_modes,
            "require_operator_anchors_for_papers": sorted(require_operator_anchor_set),
        },
        "execution_policy": {
            "provisional_allows_mapping_only": provisional_allows_mapping_only,
            "require_evaluator_artifacts": require_evaluator_artifacts,
            "execution_mode_id": execution_mode_id,
        },
        "cross_family_rules": {
            "reference_sim_family": reference_sim_family,
            "allow_cross_sim_family_default": allow_cross_sim_family_default,
        },
        "paper_rules": normalized_paper_rules,
    }


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _to_float(value: Any, *, label: str) -> float:
    if not _is_number(value):
        raise CrosspaperError("failed_prerequisite_mismatch_3B", f"{label} must be numeric")
    out = float(value)
    if not math.isfinite(out):
        raise CrosspaperError("failed_prerequisite_mismatch_3B", f"{label} must be finite")
    return out


def _evaluate_paper_row(
    *,
    paper_id: int,
    finalist_row: dict[str, Any],
    boundary_summary_by_row_id: dict[str, dict[str, Any]],
) -> tuple[str, list[str], dict[str, Any]]:
    if paper_id == 13:
        summary_row = boundary_summary_by_row_id.get(str(finalist_row.get("row_id") or ""))
        if summary_row is None:
            return (
                "error",
                ["missing_boundary_probe_summary"],
                {
                    "required_artifact": "reports/boundary_probe_summary.json",
                },
            )
        pass_width_count = int(summary_row.get("pass_width_count") or 0)
        max_radius = int(summary_row.get("max_contiguous_pass_radius") or 0)
        if pass_width_count >= 1 and max_radius >= 1:
            return (
                "pass",
                [],
                {
                    "pass_width_count": pass_width_count,
                    "max_contiguous_pass_radius": max_radius,
                },
            )
        return (
            "fail",
            ["insufficient_boundary_width"],
            {
                "pass_width_count": pass_width_count,
                "max_contiguous_pass_radius": max_radius,
            },
        )
    if paper_id == 14:
        if bool(finalist_row.get("readback_guard_pass")):
            return ("pass", [], {"readback_guard_pass": True})
        return ("fail", ["readback_guard_not_pass"], {"readback_guard_pass": False})
    if paper_id == 15:
        status = str(finalist_row.get("status") or "")
        if status == "pass":
            return ("pass", [], {"robustness_status": status})
        return ("fail", ["robustness_status_not_pass"], {"robustness_status": status})
    if paper_id == 16:
        operator_status = str(finalist_row.get("operator_regime_status") or "")
        if operator_status == "stable":
            return ("pass", [], {"operator_regime_status": operator_status})
        return ("fail", ["operator_regime_not_stable"], {"operator_regime_status": operator_status})
    return ("error", ["unsupported_paper"], {})


def _run(args: argparse.Namespace, *, phase_cfg: CrosspaperPhaseConfig) -> dict[str, Any]:
    out_dir = args.campaign_root.resolve()
    reports_dir = out_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    run_mode = phase_cfg.run_mode
    subiter_id = phase_cfg.subiter_id

    lock_path = args.manifest.resolve()
    lock_payload = load_json(
        lock_path,
        failure_code="failed_manifest_validation",
        label="lock manifest",
    )

    manifest_hash_path = out_dir / "manifest" / "campaign_manifest_hash.txt"
    try:
        manifest_hash = manifest_hash_path.read_text(encoding="utf-8").strip()
    except FileNotFoundError as exc:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            f"Missing manifest hash artifact: {manifest_hash_path}",
        ) from exc
    if not manifest_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            f"Empty manifest hash artifact: {manifest_hash_path}",
        )

    lineage = str(lock_payload.get("analysis_bundle_lineage_id") or "")
    if not lineage:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            "lock manifest missing analysis_bundle_lineage_id",
        )
    envelope = lock_payload.get("envelope") or {}
    if not isinstance(envelope, dict):
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            "lock manifest envelope must be object",
        )
    envelope_hash = str(envelope.get("envelope_hash") or "")
    if not envelope_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            "lock manifest envelope.envelope_hash is missing",
        )
    sim_script = str(envelope.get("sim_script") or "")
    declared_sim_family = str(lock_payload.get("sim_family") or envelope.get("sim_family") or "")
    campaign_sim_family = _infer_sim_family(
        sim_script=sim_script,
        declared_family=declared_sim_family,
    )
    sim_identity = _sim_identity_from_lock_payload(lock_payload)
    crosspaper_cfg = lock_payload.get("crosspaper") or {}
    if not isinstance(crosspaper_cfg, dict):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "lock manifest crosspaper must be an object",
        )
    mode = str(crosspaper_cfg.get("mode") or "")
    if mode not in ALLOWED_CROSSPAPER_MODES:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            f"crosspaper.mode must be one of {sorted(ALLOWED_CROSSPAPER_MODES)}",
        )
    required_papers_raw = crosspaper_cfg.get("required_papers")
    if not isinstance(required_papers_raw, list) or not required_papers_raw:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper.required_papers must be a non-empty list",
        )
    required_papers: list[int] = []
    seen_papers: set[int] = set()
    for paper in required_papers_raw:
        if not isinstance(paper, int) or isinstance(paper, bool):
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                "crosspaper.required_papers entries must be integers",
            )
        if paper not in ALLOWED_REQUIRED_PAPERS:
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper.required_papers contains unsupported id {paper}",
            )
        if paper in seen_papers:
            continue
        seen_papers.add(paper)
        required_papers.append(paper)
    policy_id = str(crosspaper_cfg.get("policy_id") or DEFAULT_CROSSPAPER_POLICY_ID)
    policy_path, policy_payload = _resolve_crosspaper_policy(
        policy_id=policy_id,
        lock_manifest_path=lock_path,
    )
    validated_policy = _validate_crosspaper_policy(payload=policy_payload, policy_id=policy_id)
    required_mapping_keys: list[str] = validated_policy["required_mapping_keys"]
    comparability_rules: dict[str, Any] = validated_policy["comparability_rules"]
    execution_policy: dict[str, Any] = validated_policy["execution_policy"]
    cross_family_rules: dict[str, Any] = validated_policy["cross_family_rules"]
    paper_rules: dict[int, dict[str, Any]] = validated_policy["paper_rules"]
    allow_cross_sim_family_raw = crosspaper_cfg.get("allow_cross_sim_family")
    if allow_cross_sim_family_raw is not None and not isinstance(allow_cross_sim_family_raw, bool):
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "crosspaper.allow_cross_sim_family must be boolean when provided",
        )
    allow_cross_sim_family = bool(
        allow_cross_sim_family_raw
        if allow_cross_sim_family_raw is not None
        else cross_family_rules.get("allow_cross_sim_family_default", False)
    )
    reference_sim_family = str(cross_family_rules.get("reference_sim_family") or "v18")
    cross_family_opt_in = bool(
        allow_cross_sim_family
        and campaign_sim_family != reference_sim_family
    )
    if campaign_sim_family != reference_sim_family and not allow_cross_sim_family:
        raise CrosspaperError(
            "failed_cross_family_compare_blocked",
            (
                "cross-family compare is blocked by default; "
                f"campaign_sim_family={campaign_sim_family} reference_sim_family={reference_sim_family}. "
                "Set crosspaper.allow_cross_sim_family=true to opt in."
            ),
        )
    provisional_allows_mapping_only = bool(
        execution_policy["provisional_allows_mapping_only"]
    )
    require_evaluator_artifacts = bool(
        execution_policy["require_evaluator_artifacts"]
    )
    execution_mode_id = str(execution_policy["execution_mode_id"])
    if run_mode == "explore":
        if mode == "block":
            raise CrosspaperError(
                "failed_crosspaper_policy_violation",
                "3B explore mode does not allow crosspaper.mode=block",
            )
        require_evaluator_artifacts = False

    required_done_subiters = (
        ("1A", "1B", "1C", "1D", "2A", "2B", "2C", "2D", "3A")
        if run_mode == "claim"
        else ("1A", "1B", "1C", "1D", "2C1")
    )
    done_payloads: dict[str, dict[str, Any]] = {}
    for prereq_subiter_id in required_done_subiters:
        done_payloads[prereq_subiter_id] = _assert_done_prereq(
            out_dir=out_dir,
            subiter_id=prereq_subiter_id,
            manifest_hash=manifest_hash,
            analysis_bundle_lineage_id=lineage,
            expected_sim_identity=sim_identity,
        )
    bundle_hashes = _assert_lock_bundle_integrity(lock_payload)
    expected_bundle_hashes = _bundle_hashes_view(bundle_hashes)
    explore_taxonomy_done_payload: dict[str, Any] | None = None
    explore_taxonomy_payload: dict[str, Any] | None = None
    if run_mode == "explore":
        (
            explore_taxonomy_done_payload,
            explore_taxonomy_payload,
        ) = _load_optional_explore_taxonomy_prereq(
            out_dir=out_dir,
            reports_dir=reports_dir,
            manifest_hash=manifest_hash,
            analysis_bundle_lineage_id=lineage,
            envelope_hash=envelope_hash,
            expected_bundle_hashes=expected_bundle_hashes,
        )

    required_artifacts = {
        "campaign_digest": reports_dir / "campaign_digest.json",
        "campaign_verdict": reports_dir / "campaign_verdict.json",
        "promotion_report": reports_dir / "promotion_report.json",
    }
    if run_mode == "claim":
        required_artifacts.update(
            {
                "taxonomy": reports_dir / "2B.taxonomy.json",
                "robustness_verdict": reports_dir / "2A.robustness_verdict.json",
                "operator_regime_verdict": reports_dir / "2D.operator_regime_verdict.json",
                "boundary_probe_summary": reports_dir / "boundary_probe_summary.json",
                "seed_matrix": reports_dir / "2A.seed_matrix.json",
            }
        )
    else:
        required_artifacts.update(
            {
                "analysis_bundle_resolved": reports_dir / "2C1.analysis_bundle_resolved.json",
                "scalar_series": reports_dir / "2C1.scalar_series.json",
                "stage1_rows": out_dir / "stage1_fast" / "rows.json",
            }
        )
    payloads: dict[str, dict[str, Any]] = {}
    for key, path in required_artifacts.items():
        payloads[key] = load_json(
            path,
            failure_code="failed_prerequisite_mismatch_3B",
            label=key,
        )

    for label, payload in payloads.items():
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash and payload_manifest_hash != manifest_hash:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                f"{label} manifest_hash mismatch against campaign root identity",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage and payload_lineage != lineage:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                f"{label} analysis_bundle_lineage_id mismatch against campaign root identity",
            )
        payload_envelope = str(payload.get("envelope_hash") or "")
        if payload_envelope and payload_envelope != envelope_hash:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                f"{label} envelope_hash mismatch against campaign root identity",
            )
    row_plan_hash_candidates = [
        ("1C.done.json", str(done_payloads["1C"].get("row_plan_hash") or "")),
        ("campaign_digest.json", str(payloads["campaign_digest"].get("row_plan_hash") or "")),
        ("promotion_report.json", str(payloads["promotion_report"].get("row_plan_hash") or "")),
    ]
    if run_mode == "claim":
        row_plan_hash_candidates.extend(
            [
                ("2A.robustness_verdict.json", str(payloads["robustness_verdict"].get("row_plan_hash") or "")),
                ("2B.taxonomy.json", str(payloads["taxonomy"].get("row_plan_hash") or "")),
                ("2D.operator_regime_verdict.json", str(payloads["operator_regime_verdict"].get("row_plan_hash") or "")),
                ("boundary_probe_summary.json", str(payloads["boundary_probe_summary"].get("row_plan_hash") or "")),
            ]
        )
    else:
        row_plan_hash_candidates.extend(
            [
                ("2C1.scalar_series.json", str(payloads["scalar_series"].get("row_plan_hash") or "")),
                ("2C1.analysis_bundle_resolved.json", str(payloads["analysis_bundle_resolved"].get("row_plan_hash") or "")),
            ]
        )
        if explore_taxonomy_done_payload is not None:
            row_plan_hash_candidates.append(
                ("2B.explore.done.json", str(explore_taxonomy_done_payload.get("row_plan_hash") or ""))
            )
        if explore_taxonomy_payload is not None:
            row_plan_hash_candidates.append(
                ("2B.explore_taxonomy.json", str(explore_taxonomy_payload.get("row_plan_hash") or ""))
            )
    non_empty_row_plan = [item for item in row_plan_hash_candidates if item[1]]
    if not non_empty_row_plan:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            "row_plan_hash is missing across 3B prerequisite artifacts",
        )
    row_plan_hash_effective = non_empty_row_plan[0][1]
    for label, observed in non_empty_row_plan[1:]:
        if observed != row_plan_hash_effective:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                (
                    "row_plan_hash mismatch across 3B prerequisites: "
                    f"expected={row_plan_hash_effective} observed={observed} source={label}"
                ),
            )

    for label, payload in payloads.items():
        observed_bundle_hashes = _bundle_hashes_view(payload.get("bundle_hashes"))
        if any(observed_bundle_hashes.values()) and observed_bundle_hashes != expected_bundle_hashes:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                (
                    f"{label} bundle_hashes mismatch against lock manifest: "
                    f"expected={expected_bundle_hashes} observed={observed_bundle_hashes}"
                ),
            )

    promotion_report_hash = _normalized_json_hash(payloads["promotion_report"])
    digest_promotion_hash = str(payloads["campaign_digest"].get("promotion_report_hash") or "")
    if digest_promotion_hash and digest_promotion_hash != promotion_report_hash:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            (
                "campaign_digest promotion_report_hash mismatch against normalized "
                f"promotion report hash: digest={digest_promotion_hash} normalized={promotion_report_hash}"
            ),
        )
    baseline_health_policy_id = str(
        payloads["campaign_verdict"].get("baseline_health_policy_id")
        or payloads["campaign_digest"].get("baseline_health_policy_id")
        or lock_payload.get("baseline_health_policy_id")
        or ""
    )
    claim_eligible = bool(
        payloads["campaign_verdict"].get("claim_eligible")
        if payloads["campaign_verdict"].get("claim_eligible") is not None
        else payloads["campaign_digest"].get("claim_eligible")
    )
    if run_mode == "claim" and not claim_eligible:
        raise CrosspaperError(
            "failed_claim_path_disabled",
            (
                "3B claim mode requires claim_eligible=true; "
                f"observed baseline_health_policy_id={baseline_health_policy_id} claim_eligible={claim_eligible}"
            ),
        )

    promotion_stage2_ids = set(
        str(item)
        for item in (payloads["promotion_report"].get("stage2_selected_row_ids") or [])
        if str(item)
    )
    if not promotion_stage2_ids:
        raise CrosspaperError(
            "failed_prerequisite_mismatch_3B",
            "promotion_report stage2_selected_row_ids is empty",
        )

    seed_row_by_id: dict[str, dict[str, Any]] = {}
    taxonomy_row_by_id: dict[str, dict[str, Any]] = {}
    explore_taxonomy_row_by_id: dict[str, dict[str, Any]] = {}
    explore_taxonomy_summary: dict[str, Any] = {
        "present": False,
    }
    if run_mode == "explore" and explore_taxonomy_payload is not None:
        taxonomy_rows = explore_taxonomy_payload.get("rows")
        if not isinstance(taxonomy_rows, list):
            raise CrosspaperError(
                "failed_prerequisite_mismatch_2B_explore",
                "2B.explore_taxonomy.json rows must be a list",
            )
        for row in taxonomy_rows:
            if not isinstance(row, dict):
                continue
            row_id = str(row.get("row_id") or "")
            if row_id:
                explore_taxonomy_row_by_id[row_id] = row
        explore_taxonomy_summary = {
            "present": True,
            "subiter_id": "2B.explore",
            "taxonomy_mode": "exploration_non_claim",
            "claim_eligible": False,
            "taxonomy_policy_id": str(explore_taxonomy_payload.get("taxonomy_policy_id") or ""),
            "taxonomy_policy_hash": str(explore_taxonomy_payload.get("taxonomy_policy_hash") or ""),
            "taxonomy_hash": str(explore_taxonomy_payload.get("taxonomy_hash") or ""),
            "taxonomy_histogram": (
                explore_taxonomy_payload.get("taxonomy_histogram")
                if isinstance(explore_taxonomy_payload.get("taxonomy_histogram"), dict)
                else {}
            ),
            "row_count": len(explore_taxonomy_row_by_id),
            "artifacts": {
                "taxonomy_done": "reports/2B.explore.done.json",
                "taxonomy": "reports/2B.explore_taxonomy.json",
            },
        }
    finalist_rows: list[dict[str, Any]] = []
    finalist_envelope_hashes: set[str] = set()
    if run_mode == "claim":
        seed_rows = payloads["seed_matrix"].get("rows")
        if not isinstance(seed_rows, list):
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                "2A.seed_matrix.json rows must be a list",
            )
        for row in seed_rows:
            if isinstance(row, dict):
                row_id = str(row.get("row_id") or "")
                if row_id:
                    seed_row_by_id[row_id] = row
        taxonomy_rows = payloads["taxonomy"].get("rows")
        if not isinstance(taxonomy_rows, list):
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                "2B.taxonomy.json rows must be a list",
            )
        for row in taxonomy_rows:
            if isinstance(row, dict):
                row_id = str(row.get("row_id") or "")
                if row_id:
                    taxonomy_row_by_id[row_id] = row

        finalists = payloads["boundary_probe_summary"].get("finalists")
        if not isinstance(finalists, list) or not finalists:
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                "boundary_probe_summary finalists must be a non-empty list",
            )

        for item in finalists:
            if not isinstance(item, dict):
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    "boundary_probe_summary finalists entries must be objects",
                )
            row_id = str(item.get("row_id") or "")
            if not row_id:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    "boundary_probe_summary finalist entry missing row_id",
                )
            row = seed_row_by_id.get(row_id)
            if row is None:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"finalist row missing in 2A.seed_matrix.json: {row_id}",
                )
            if str(row.get("row_kind") or "") != "sweep":
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"finalist row must be sweep row: {row_id}",
                )
            if row_id not in promotion_stage2_ids:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"finalist row not stage2-selected in promotion report: {row_id}",
                )
            row_env_hash = str(row.get("envelope_hash") or envelope_hash)
            finalist_envelope_hashes.add(row_env_hash)
            finalist_rows.append(row)
    else:
        stage1_rows_payload = payloads["stage1_rows"]
        stage1_rows = stage1_rows_payload.get("rows")
        if not isinstance(stage1_rows, list):
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                "stage1_fast/rows.json rows must be a list",
            )
        stage1_by_row_id: dict[str, dict[str, Any]] = {}
        for row in stage1_rows:
            if not isinstance(row, dict):
                continue
            row_id = str(row.get("row_id") or "")
            if row_id:
                stage1_by_row_id[row_id] = row

        for row_id in sorted(promotion_stage2_ids):
            row = stage1_by_row_id.get(row_id)
            if row is None:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"stage2-selected row missing in stage1_fast/rows.json: {row_id}",
                )
            if str(row.get("row_kind") or "") != "sweep":
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"stage2-selected row must be sweep row: {row_id}",
                )
            row_env_hash = str(row.get("envelope_hash") or envelope_hash)
            finalist_envelope_hashes.add(row_env_hash)
            explore_taxonomy_row = (
                explore_taxonomy_row_by_id.get(row_id) if explore_taxonomy_row_by_id else None
            )
            if explore_taxonomy_row_by_id and explore_taxonomy_row is None:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_2B_explore",
                    f"stage2-selected row missing in 2B.explore_taxonomy.json: {row_id}",
                )
            finalist_rows.append(
                {
                    "row_id": row_id,
                    "row_kind": "sweep",
                    "seed": int(row.get("seed")),
                    "status": "exploration_not_scored",
                    "operator_regime_status": (
                        "shifted" if bool((row.get("metrics") or {}).get("operator_shift_flag")) else "stable"
                    ),
                    "taxonomy_label": (
                        str((explore_taxonomy_row or {}).get("taxonomy_label") or "")
                        if explore_taxonomy_row is not None
                        else ""
                    ),
                    "row_result_path": str(row.get("row_result_path") or ""),
                    "envelope_hash": row_env_hash,
                }
            )
    if len(finalist_envelope_hashes) != 1:
        raise CrosspaperError(
            "failed_crosspaper_mixed_envelopes",
            (
                "finalist set spans multiple envelope hashes: "
                + ", ".join(sorted(finalist_envelope_hashes))
            ),
        )
    finalist_envelope_hash = next(iter(finalist_envelope_hashes))
    if finalist_envelope_hash != envelope_hash:
        raise CrosspaperError(
            "failed_crosspaper_mixed_envelopes",
            (
                "finalist envelope hash differs from campaign envelope hash: "
                f"finalists={finalist_envelope_hash} campaign={envelope_hash}"
            ),
        )

    if run_mode == "claim":
        operator_required_metrics = payloads["operator_regime_verdict"].get("required_metrics")
        operator_anchor_available = (
            isinstance(operator_required_metrics, list) and bool(operator_required_metrics)
        )
    else:
        operator_series_payload = load_json(
            reports_dir / "2D1.operator_series.json",
            failure_code="failed_prerequisite_mismatch_3B",
            label="2D1.operator_series",
        )
        operator_series_rows = operator_series_payload.get("rows")
        operator_anchor_available = bool(
            isinstance(operator_series_rows, list)
            and any(
                isinstance(item, dict)
                and isinstance(item.get("operator_metrics"), dict)
                and "J_clamp_hit_fraction" in (item.get("operator_metrics") or {})
                and "dt_adv_fallback_fraction" in (item.get("operator_metrics") or {})
                for item in operator_series_rows
            )
        )

    init_field = str(envelope.get("init_field") or "")
    if not init_field:
        raise CrosspaperError(
            "failed_crosspaper_mapping_incomplete",
            "lock manifest envelope.init_field missing",
        )
    init_field_family = _init_field_family(init_field)
    fixed_knobs = lock_payload.get("fixed_knobs") or {}
    if not isinstance(fixed_knobs, dict):
        fixed_knobs = {}

    campaign_envelope = {
        "envelope_hash": envelope_hash,
        "cell": str(envelope.get("cell") or ""),
        "init_field": init_field,
        "init_field_family": init_field_family,
        "nx": int(envelope.get("nx")),
        "ny": int(envelope.get("ny")),
        "dx": _to_float(envelope.get("dx"), label="envelope.dx"),
        "analysis_bundle_lineage_id": lineage,
        "modes": {
            "closure_mode": str(fixed_knobs.get("closure_mode") or ""),
            "nonlocal_mode": str(fixed_knobs.get("nonlocal_mode") or ""),
            "domain_mode": str(fixed_knobs.get("domain_mode") or ""),
        },
    }

    mapping_rows: list[dict[str, Any]] = []
    for paper_id in required_papers:
        rule = paper_rules.get(paper_id)
        if rule is None:
            raise CrosspaperError(
                "failed_crosspaper_mapping_incomplete",
                f"crosspaper policy missing paper_rules entry for required paper {paper_id}",
            )

        paper_envelope = dict(campaign_envelope)
        overrides = rule.get("paper_envelope_overrides") or {}
        for key, value in overrides.items():
            paper_envelope[key] = value

        reason_codes: list[str] = []
        reason_rule_ids: list[str] = []
        comparability_status = "comparable"

        allow_rescaling = bool(rule["allow_rescaling"]) or (paper_id in set(comparability_rules["allow_rescaling_papers"]))
        evaluator_policy_hash = sha256_json(
            {
                "paper_id": paper_id,
                "evaluator_id": str(rule.get("evaluator_id") or ""),
                "rule": rule,
                "execution_mode_id": execution_mode_id,
            }
        )
        if bool(comparability_rules["require_same_cell"]):
            if str(paper_envelope.get("cell") or "") != str(campaign_envelope["cell"]):
                reason_codes.append("cell_mismatch")
                reason_rule_ids.append("p18_crosspaper_same_cell_v1")
        if bool(comparability_rules["require_same_init_field_family"]):
            if str(paper_envelope.get("init_field_family") or "") != str(campaign_envelope["init_field_family"]):
                reason_codes.append("init_field_family_mismatch")
                reason_rule_ids.append("p18_crosspaper_init_field_family_v1")
        if bool(comparability_rules["require_same_resolution"]) and (not allow_rescaling):
            if (
                int(paper_envelope.get("nx")) != int(campaign_envelope["nx"])
                or int(paper_envelope.get("ny")) != int(campaign_envelope["ny"])
                or not math.isclose(float(paper_envelope.get("dx")), float(campaign_envelope["dx"]), rel_tol=0.0, abs_tol=1e-12)
            ):
                reason_codes.append("resolution_mismatch")
                reason_rule_ids.append("p18_crosspaper_resolution_v1")
        if bool(comparability_rules["require_same_analysis_bundle_lineage"]):
            if str(paper_envelope.get("analysis_bundle_lineage_id") or "") != campaign_envelope["analysis_bundle_lineage_id"]:
                reason_codes.append("analysis_lineage_mismatch")
                reason_rule_ids.append("p18_crosspaper_analysis_lineage_v1")
        for mode_key in comparability_rules["require_same_modes"]:
            paper_mode = ""
            modes_payload = paper_envelope.get("modes")
            if isinstance(modes_payload, dict):
                paper_mode = str(modes_payload.get(mode_key) or "")
            if paper_mode != str(campaign_envelope["modes"].get(mode_key) or ""):
                reason_codes.append(f"{mode_key}_mismatch")
                reason_rule_ids.append("p18_crosspaper_mode_match_v1")
        requires_operator_anchors = bool(rule.get("requires_operator_anchors")) or (paper_id in set(comparability_rules["require_operator_anchors_for_papers"]))
        if requires_operator_anchors and (not operator_anchor_available):
            reason_codes.append("operator_anchors_unavailable")
            reason_rule_ids.append("p18_crosspaper_operator_anchor_required_v1")

        if reason_codes:
            comparability_status = "non_comparable"
        elif (
            not campaign_envelope["cell"]
            or not campaign_envelope["init_field_family"]
            or not campaign_envelope["modes"]["closure_mode"]
        ):
            comparability_status = "unknown"
            reason_codes.append("insufficient_campaign_identity")
            reason_rule_ids.append("p18_crosspaper_identity_completeness_v1")

        mapping_row = {
            "paper_id": paper_id,
            "evaluator_id": str(rule.get("evaluator_id") or ""),
            "evaluator_policy_id": str(rule.get("evaluator_id") or ""),
            "evaluator_policy_hash": evaluator_policy_hash,
            "enabled": bool(rule.get("enabled")),
            "comparability_status": comparability_status,
            "reason_codes": reason_codes,
            "reason_rule_ids": reason_rule_ids,
            "allow_rescaling": allow_rescaling,
            "operator_anchor_required": requires_operator_anchors,
            "operator_anchor_available": operator_anchor_available,
            "campaign_envelope_hash": campaign_envelope["envelope_hash"],
            "paper_envelope_hash": str(paper_envelope.get("envelope_hash") or campaign_envelope["envelope_hash"]),
            "analysis_bundle_lineage_id": campaign_envelope["analysis_bundle_lineage_id"],
            "campaign_envelope": campaign_envelope,
            "paper_envelope": paper_envelope,
            "status_source": (
                "reports/2A.seed_matrix.json.rows[].status"
                if run_mode == "claim"
                else (
                    "reports/2B.explore_taxonomy.json.rows[].taxonomy_label"
                    if explore_taxonomy_row_by_id
                    else "reports/promotion_report.json.stage2_selected_row_ids"
                )
            ),
        }
        for key in required_mapping_keys:
            if key not in mapping_row:
                raise CrosspaperError(
                    "failed_crosspaper_mapping_incomplete",
                    f"mapping row for paper {paper_id} is missing required key {key!r}",
                )
            value = mapping_row[key]
            if value is None:
                raise CrosspaperError(
                    "failed_crosspaper_mapping_incomplete",
                    f"mapping row required key {key!r} is null for paper {paper_id}",
                )
            if isinstance(value, str) and not value:
                raise CrosspaperError(
                    "failed_crosspaper_mapping_incomplete",
                    f"mapping row required key {key!r} is empty for paper {paper_id}",
                )
        mapping_rows.append(mapping_row)

    boundary_summary_by_row_id: dict[str, dict[str, Any]] = {}
    if run_mode == "claim":
        boundary_summary_rows = payloads["boundary_probe_summary"].get("summary_rows")
        if not isinstance(boundary_summary_rows, list):
            raise CrosspaperError(
                "failed_prerequisite_mismatch_3B",
                "boundary_probe_summary summary_rows must be a list",
            )
        for row in boundary_summary_rows:
            if not isinstance(row, dict):
                continue
            row_id = str(row.get("finalist_row_id") or "")
            if not row_id:
                continue
            incumbent = boundary_summary_by_row_id.get(row_id)
            if incumbent is None or str(row.get("axis_knob") or "") < str(incumbent.get("axis_knob") or ""):
                boundary_summary_by_row_id[row_id] = row

    mapping_by_paper_id = {int(item["paper_id"]): item for item in mapping_rows}
    paper_checks_root = reports_dir / f"{subiter_id}.paper_checks"
    mapping_path = reports_dir / f"{subiter_id}.crosspaper_envelope_mapping.json"
    verdict_path = reports_dir / f"{subiter_id}.crosspaper_verdict.json"
    per_row_verdicts: list[dict[str, Any]] = []
    row_statuses: list[str] = []
    evaluator_error_rows = 0
    missing_eval_artifacts: list[str] = []
    papers_executed = 0
    papers_not_run = 0
    papers_evaluator_error = 0
    for row in finalist_rows:
        row_id = str(row.get("row_id") or "")
        per_paper: list[dict[str, Any]] = []
        for paper_id in required_papers:
            mapping = mapping_by_paper_id[paper_id]
            paper_status: str
            paper_run_status: str
            reason_codes: list[str] = []
            evaluator_details: dict[str, Any] = {}
            if mode == "off":
                paper_status = "not_run"
                paper_run_status = "not_run"
                reason_codes = ["crosspaper_mode_off"]
            elif run_mode == "explore":
                paper_status = "not_run"
                paper_run_status = "not_run"
                if str(mapping["comparability_status"]) != "comparable":
                    reason_codes = [f"mapping_{code}" for code in list(mapping["reason_codes"])]
                    if not reason_codes:
                        reason_codes = ["mapping_non_comparable"]
                elif not bool(mapping.get("enabled")):
                    reason_codes = ["paper_rule_disabled"]
                else:
                    reason_codes = ["exploration_mapping_only_mode"]
            elif str(mapping["comparability_status"]) != "comparable":
                if mode == "block":
                    paper_status = "blocked"
                else:
                    paper_status = "not_run"
                paper_run_status = "not_run"
                reason_codes = [f"mapping_{code}" for code in list(mapping["reason_codes"])]
                if not reason_codes:
                    reason_codes = ["mapping_non_comparable"]
            elif not bool(mapping.get("enabled")):
                paper_status = "not_run"
                paper_run_status = "not_run"
                reason_codes = ["paper_rule_disabled"]
            elif mode == "provisional" and provisional_allows_mapping_only:
                paper_status = "not_run"
                paper_run_status = "not_run"
                reason_codes = ["provisional_mapping_only_policy"]
            else:
                paper_status, reason_codes, evaluator_details = _evaluate_paper_row(
                    paper_id=paper_id,
                    finalist_row=row,
                    boundary_summary_by_row_id=boundary_summary_by_row_id,
                )
                if paper_status == "error":
                    paper_run_status = "evaluator_error"
                    papers_evaluator_error += 1
                else:
                    paper_run_status = "executed"
                    papers_executed += 1

            if paper_run_status == "not_run":
                papers_not_run += 1

            paper_artifact_path = paper_checks_root / row_id / f"paper_{paper_id}.json"
            paper_artifact_payload = {
                "schema_id": "p18_crosspaper_paper_check_v1",
                "subiter_id": subiter_id,
                "manifest_hash": manifest_hash,
                "analysis_bundle_lineage_id": lineage,
                "envelope_hash": envelope_hash,
                "row_plan_hash": row_plan_hash_effective,
                "promotion_report_hash": promotion_report_hash,
                "crosspaper_mode": mode,
                "execution_mode_id": execution_mode_id,
                "run_mode": run_mode,
                "claim_eligible": claim_eligible,
                "simulator_executed": False,
                "row_id": row_id,
                "seed": int(row.get("seed")),
                "paper_id": paper_id,
                "paper_status": paper_status,
                "paper_run_status": paper_run_status,
                "reason_codes": reason_codes,
                "evaluator_id": str(mapping.get("evaluator_id") or ""),
                "evaluator_policy_id": str(mapping.get("evaluator_policy_id") or ""),
                "evaluator_policy_hash": str(mapping.get("evaluator_policy_hash") or ""),
                "comparability_status": str(mapping.get("comparability_status") or ""),
                "mapping_reason_codes": list(mapping.get("reason_codes") or []),
                "paper_envelope_hash": str(mapping.get("paper_envelope_hash") or ""),
                "paper_envelope_key": {
                    "paper_id": paper_id,
                    "paper_envelope_hash": str(mapping.get("paper_envelope_hash") or ""),
                    "analysis_bundle_lineage_id": lineage,
                    "evaluator_policy_id": str(mapping.get("evaluator_policy_id") or ""),
                },
                "execution_inputs": {
                    "row_result_path": str(row.get("row_result_path") or ""),
                    "seed_matrix_path": (
                        "reports/2A.seed_matrix.json" if run_mode == "claim" else None
                    ),
                    "boundary_probe_summary_path": (
                        "reports/boundary_probe_summary.json" if run_mode == "claim" else None
                    ),
                    "operator_regime_verdict_path": (
                        "reports/2D.operator_regime_verdict.json" if run_mode == "claim" else None
                    ),
                    "analysis_stage_path": (
                        "reports/2C1.scalar_series.json" if run_mode == "explore" else None
                    ),
                    "explore_taxonomy_path": (
                        "reports/2B.explore_taxonomy.json"
                        if run_mode == "explore" and explore_taxonomy_row_by_id
                        else None
                    ),
                },
                "replay_pointer": {
                    "command": "python experiments/scripts/run_p18_crosspaper_checks.py --manifest <lock.json> --campaign-root <root>",
                    "artifact_path": _path_to_relpath_str(paper_artifact_path, root=out_dir),
                },
                "evaluator_details": evaluator_details,
            }
            write_json(paper_artifact_path, paper_artifact_payload)
            if (
                require_evaluator_artifacts
                and paper_run_status in {"executed", "evaluator_error"}
                and (not paper_artifact_path.exists())
            ):
                missing_eval_artifacts.append(
                    f"{row_id}:paper_{paper_id}:{paper_artifact_path}"
                )
            per_paper.append(
                {
                    "paper_id": paper_id,
                    "status": paper_status,
                    "paper_run_status": paper_run_status,
                    "reason_codes": reason_codes,
                    "evaluator_id": str(mapping.get("evaluator_id") or ""),
                    "evaluator_policy_id": str(mapping.get("evaluator_policy_id") or ""),
                    "evaluator_policy_hash": str(mapping.get("evaluator_policy_hash") or ""),
                    "comparability_status": str(mapping.get("comparability_status") or ""),
                    "mapping_reason_codes": list(mapping.get("reason_codes") or []),
                    "paper_artifact_path": _path_to_relpath_str(paper_artifact_path, root=out_dir),
                    "evidence_paths": {
                        "paper_artifact_path": _path_to_relpath_str(paper_artifact_path, root=out_dir),
                        "mapping_path": _path_to_relpath_str(mapping_path, root=out_dir),
                    },
                }
            )

        statuses = [item["status"] for item in per_paper]
        run_statuses = [item["paper_run_status"] for item in per_paper]
        row_status = "pass"
        if "evaluator_error" in run_statuses:
            evaluator_error_rows += 1
            row_status = "blocked" if mode == "block" else "provisional"
        elif "blocked" in statuses:
            row_status = "blocked"
        elif "fail" in statuses:
            row_status = "fail" if mode == "block" else "provisional"
        elif "not_run" in statuses:
            row_status = "provisional" if mode != "off" else "provisional"

        row_statuses.append(row_status)
        if run_mode == "claim":
            taxonomy_row = taxonomy_row_by_id.get(row_id)
            if taxonomy_row is None:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"finalist row missing in 2B.taxonomy.json: {row_id}",
                )
            taxonomy_label = str(taxonomy_row.get("taxonomy_label") or "")
            if not taxonomy_label:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_3B",
                    f"finalist row has empty taxonomy_label in 2B.taxonomy.json: {row_id}",
                )
        else:
            taxonomy_label = str(row.get("taxonomy_label") or "")
            if explore_taxonomy_row_by_id and not taxonomy_label:
                raise CrosspaperError(
                    "failed_prerequisite_mismatch_2B_explore",
                    f"finalist row has empty taxonomy_label in 2B.explore_taxonomy.json: {row_id}",
                )
            if not taxonomy_label:
                taxonomy_label = "exploration_non_claim"
        per_row_verdicts.append(
            {
                "row_id": row_id,
                "seed": int(row.get("seed")),
                "taxonomy_label": taxonomy_label,
                "row_status": str(row.get("status") or ""),
                "operator_regime_status": str(row.get("operator_regime_status") or ""),
                "per_paper": per_paper,
                "rolled_up_status": row_status,
            }
        )

    if missing_eval_artifacts:
        raise CrosspaperError(
            "failed_crosspaper_evaluator_failed",
            "missing required crosspaper evaluator artifacts: " + "; ".join(missing_eval_artifacts),
        )

    campaign_status = "pass"
    if mode == "off":
        campaign_status = "provisional"
    elif any(status == "blocked" for status in row_statuses):
        campaign_status = "blocked"
    elif any(status == "fail" for status in row_statuses):
        campaign_status = "fail"
    elif any(status == "provisional" for status in row_statuses):
        campaign_status = "provisional"

    mapping_payload = {
        "schema_id": "p18_crosspaper_envelope_mapping_v1",
        "subiter_id": subiter_id,
        "run_mode": run_mode,
        "claim_eligible": claim_eligible,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "bundle_hashes": expected_bundle_hashes,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "crosspaper_mode": mode,
        "campaign_sim_family": campaign_sim_family,
        "reference_sim_family": reference_sim_family,
        "allow_cross_sim_family": allow_cross_sim_family,
        "cross_family_opt_in": cross_family_opt_in,
        "sim_identity": sim_identity,
        "execution_policy": execution_policy,
        "required_papers": required_papers,
        "crosspaper_policy_id": policy_id,
        "crosspaper_policy_hash": sha256_json(policy_payload),
        "crosspaper_policy_path": _path_to_repo_relpath_str(policy_path),
        "required_mapping_keys": required_mapping_keys,
        "rows": mapping_rows,
        "counts": {
            "papers_total": len(required_papers),
            "comparable": sum(1 for row in mapping_rows if str(row.get("comparability_status")) == "comparable"),
            "non_comparable": sum(1 for row in mapping_rows if str(row.get("comparability_status")) == "non_comparable"),
            "unknown": sum(1 for row in mapping_rows if str(row.get("comparability_status")) == "unknown"),
        },
    }
    if run_mode == "explore":
        mapping_payload["explore_taxonomy"] = explore_taxonomy_summary
    mapping_payload["mapping_hash"] = sha256_json(
        {
            "manifest_hash": manifest_hash,
            "required_papers": required_papers,
            "rows": mapping_rows,
        }
    )

    verdict_payload = {
        "schema_id": "p18_crosspaper_verdict_v1",
        "subiter_id": subiter_id,
        "run_mode": run_mode,
        "claim_eligible": claim_eligible,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "bundle_hashes": expected_bundle_hashes,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "crosspaper_mode": mode,
        "campaign_sim_family": campaign_sim_family,
        "reference_sim_family": reference_sim_family,
        "allow_cross_sim_family": allow_cross_sim_family,
        "cross_family_opt_in": cross_family_opt_in,
        "sim_identity": sim_identity,
        "execution_policy": execution_policy,
        "required_papers": required_papers,
        "crosspaper_policy_id": policy_id,
        "crosspaper_policy_hash": sha256_json(policy_payload),
        "mapping_hash": mapping_payload["mapping_hash"],
        "status": campaign_status,
        "rows": per_row_verdicts,
        "counts": {
            "finalists_total": len(per_row_verdicts),
            "finalists_pass": sum(1 for status in row_statuses if status == "pass"),
            "finalists_fail": sum(1 for status in row_statuses if status == "fail"),
            "finalists_provisional": sum(1 for status in row_statuses if status == "provisional"),
            "finalists_blocked": sum(1 for status in row_statuses if status == "blocked"),
            "finalists_evaluator_error": evaluator_error_rows,
            "papers_executed": papers_executed,
            "papers_not_run": papers_not_run,
            "papers_evaluator_error": papers_evaluator_error,
        },
        "artifacts": {
            "envelope_mapping": _path_to_relpath_str(mapping_path, root=out_dir),
            "paper_checks_root": _path_to_relpath_str(paper_checks_root, root=out_dir),
        },
    }
    if run_mode == "explore":
        verdict_payload["explore_taxonomy"] = explore_taxonomy_summary
    verdict_payload["crosspaper_verdict_hash"] = sha256_json(
        {
            "manifest_hash": manifest_hash,
            "status": campaign_status,
            "rows": per_row_verdicts,
            "mapping_hash": mapping_payload["mapping_hash"],
        }
    )

    write_json(mapping_path, mapping_payload)
    write_json(verdict_path, verdict_payload)
    write_json(reports_dir / "crosspaper_envelope_mapping.json", mapping_payload)
    write_json(reports_dir / "crosspaper_report.json", verdict_payload)

    campaign_digest = payloads["campaign_digest"]
    campaign_digest["crosspaper_verdict"] = {
        "subiter_id": subiter_id,
        "run_mode": run_mode,
        "claim_eligible": claim_eligible,
        "status": campaign_status,
        "crosspaper_mode": mode,
        "campaign_sim_family": campaign_sim_family,
        "reference_sim_family": reference_sim_family,
        "allow_cross_sim_family": allow_cross_sim_family,
        "cross_family_opt_in": cross_family_opt_in,
        "sim_identity": sim_identity,
        "execution_policy": execution_policy,
        "required_papers": required_papers,
        "counts": verdict_payload["counts"],
        "mapping_counts": mapping_payload["counts"],
        "crosspaper_policy_id": policy_id,
        "crosspaper_verdict_hash": verdict_payload["crosspaper_verdict_hash"],
        "artifacts": {
            "crosspaper_envelope_mapping": _path_to_relpath_str(mapping_path, root=out_dir),
            "crosspaper_verdict": _path_to_relpath_str(verdict_path, root=out_dir),
            "paper_checks_root": _path_to_relpath_str(paper_checks_root, root=out_dir),
        },
    }
    if run_mode == "explore":
        campaign_digest["crosspaper_verdict"]["explore_taxonomy"] = explore_taxonomy_summary
    write_json(required_artifacts["campaign_digest"], campaign_digest)

    evidence_payload = {
        "schema_id": "p18_iter3b_evidence_v1",
        "subiter_id": subiter_id,
        "run_mode": run_mode,
        "claim_eligible": claim_eligible,
        "status": campaign_status,
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "crosspaper_mode": mode,
        "campaign_sim_family": campaign_sim_family,
        "reference_sim_family": reference_sim_family,
        "allow_cross_sim_family": allow_cross_sim_family,
        "cross_family_opt_in": cross_family_opt_in,
        "sim_identity": sim_identity,
        "required_papers": required_papers,
        "crosspaper_policy_id": policy_id,
        "crosspaper_policy_hash": sha256_json(policy_payload),
        "execution_policy": execution_policy,
        "mapping_hash": mapping_payload["mapping_hash"],
        "crosspaper_verdict_hash": verdict_payload["crosspaper_verdict_hash"],
        "bundle_hashes": expected_bundle_hashes,
        "row_plan_hash": row_plan_hash_effective,
        "promotion_report_hash": promotion_report_hash,
        "counts": {
            **mapping_payload["counts"],
            **verdict_payload["counts"],
        },
        "artifacts": {
            "crosspaper_envelope_mapping": _path_to_relpath_str(mapping_path, root=out_dir),
            "crosspaper_verdict": _path_to_relpath_str(verdict_path, root=out_dir),
            "campaign_digest": _path_to_relpath_str(required_artifacts["campaign_digest"], root=out_dir),
            "paper_checks_root": _path_to_relpath_str(paper_checks_root, root=out_dir),
        },
    }
    if run_mode == "explore":
        evidence_payload["explore_taxonomy"] = explore_taxonomy_summary
    write_json(reports_dir / f"{subiter_id}.evidence.json", evidence_payload)

    if mode == "block" and campaign_status != "pass":
        if evaluator_error_rows > 0:
            raise CrosspaperError(
                "failed_crosspaper_evaluator_failed",
                (
                    "crosspaper evaluator execution failed in block mode: "
                    f"evaluator_error_rows={evaluator_error_rows} "
                    f"papers_evaluator_error={papers_evaluator_error}"
                ),
            )
        raise CrosspaperError(
            "failed_crosspaper_blocked",
            (
                "crosspaper_mode=block but crosspaper verdict is not pass: "
                f"status={campaign_status} mapping_non_comparable={mapping_payload['counts']['non_comparable']} "
                f"mapping_unknown={mapping_payload['counts']['unknown']} "
                f"finalists_fail={verdict_payload['counts']['finalists_fail']} "
                f"finalists_blocked={verdict_payload['counts']['finalists_blocked']}"
            ),
        )

    done_payload = {
        "subiter_id": subiter_id,
        "run_mode": run_mode,
        "claim_eligible": claim_eligible,
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "sim_identity": sim_identity,
        "crosspaper_verdict_hash": verdict_payload["crosspaper_verdict_hash"],
        "mapping_hash": mapping_payload["mapping_hash"],
    }
    done_path = reports_dir / f"{subiter_id}.done.json"
    write_json(done_path, done_payload)
    _clear_failure_artifacts(reports_dir=reports_dir, subiter_id=subiter_id)

    done_checks = [
        {
            "root": str(out_dir),
            "has_done": done_path.exists(),
            "has_failure": (reports_dir / f"{subiter_id}.failure.json").exists(),
            "failure_code": None,
        }
    ]
    for neg_reports in (
        out_dir.parent / "p18-iter3b-neg-blocked-noncomparable" / "reports",
        out_dir.parent / "p18-iter3b-neg-evaluator-failed" / "reports",
        out_dir.parent / "p18-iter3b-neg-mapping-incomplete" / "reports",
        out_dir.parent / "p18-iter3b-neg-mixed-envelopes" / "reports",
    ):
        if not neg_reports.exists():
            continue
        failure_payload = None
        failure_path = neg_reports / f"{subiter_id}.failure.json"
        if failure_path.exists():
            failure_payload = load_json(
                failure_path,
                failure_code="failed_done_marker_contract",
                label=f"{subiter_id} failure payload",
            )
        done_checks.append(
            {
                "root": str(neg_reports.parent),
                "has_done": (neg_reports / f"{subiter_id}.done.json").exists(),
                "has_failure": failure_path.exists(),
                "failure_code": (failure_payload or {}).get("failure_code"),
            }
        )
    write_json(
        reports_dir / f"{subiter_id}.done_marker_checks.json",
        {
            "schema_id": "p18_iter3b_done_marker_checks_v1",
            "subiter_id": subiter_id,
            "checks": done_checks,
        },
    )

    return {
        "status": "ok",
        "subiter_id": subiter_id,
        "run_mode": run_mode,
        "claim_eligible": claim_eligible,
        "campaign_id": str(lock_payload.get("campaign_id")),
        "manifest_hash": manifest_hash,
        "crosspaper_mapping_path": str(mapping_path),
        "crosspaper_verdict_path": str(verdict_path),
        "done_path": str(done_path),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Path to campaign_manifest.lock.json")
    parser.add_argument("--campaign-root", type=Path, required=True, help="Campaign output root")
    parser.add_argument(
        "--mode",
        choices=sorted(ALLOWED_RUN_MODES),
        default="claim",
        help="3B execution mode. claim=requires claim-path artifacts; explore=mapping-only/provisional path.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    reports_dir = args.campaign_root.resolve() / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    phase_cfg = _resolve_phase_config(args)
    _clear_success_artifacts(
        reports_dir=reports_dir,
        subiter_id=phase_cfg.subiter_id,
        run_mode=phase_cfg.run_mode,
    )

    manifest_hash: str | None = None
    lineage: str | None = None
    try:
        lock_payload = load_json(
            args.manifest.resolve(),
            failure_code="failed_manifest_validation",
            label="lock manifest",
        )
        manifest_hash_path = args.campaign_root.resolve() / "manifest" / "campaign_manifest_hash.txt"
        if manifest_hash_path.exists():
            manifest_hash = manifest_hash_path.read_text(encoding="utf-8").strip() or None
        lineage = str(lock_payload.get("analysis_bundle_lineage_id") or "") or None
    except CrosspaperError:
        pass

    try:
        result = _run(args, phase_cfg=phase_cfg)
    except CrosspaperError as exc:
        _write_failure(
            reports_dir=reports_dir,
            subiter_id=phase_cfg.subiter_id,
            failure_code=exc.failure_code,
            message=exc.message,
            manifest_hash=manifest_hash,
            analysis_bundle_lineage_id=lineage,
        )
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
        return 2

    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
