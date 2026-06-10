#!/usr/bin/env python3
"""Paper-18 Sub-Iteration 3A boundary probe generator."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SUBITER_ID = "3A"


@dataclass
class ProbeError(Exception):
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


def load_json(path: Path, *, failure_code: str, label: str) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ProbeError(failure_code, f"Missing {label}: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ProbeError(failure_code, f"Invalid JSON in {label} {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise ProbeError(failure_code, f"{label} must be a JSON object: {path}")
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


def _path_to_relpath_str(path: Path, *, root: Path) -> str:
    p = path.resolve()
    root_resolved = root.resolve()
    try:
        return str(p.relative_to(root_resolved))
    except ValueError:
        return str(p)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _assert_done_prereq(
    *,
    out_dir: Path,
    subiter_id: str,
    manifest_hash: str,
    analysis_bundle_lineage_id: str,
) -> dict[str, Any]:
    done_path = out_dir / "reports" / f"{subiter_id}.done.json"
    payload = load_json(
        done_path,
        failure_code="failed_prerequisite_mismatch_3A",
        label=f"{subiter_id} done payload",
    )
    if str(payload.get("subiter_id") or "") != subiter_id:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            f"{done_path.name} subiter_id mismatch: expected={subiter_id!r}",
        )
    if str(payload.get("manifest_hash") or "") != manifest_hash:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            f"{done_path.name} manifest_hash mismatch against 1A.done.json",
        )
    if str(payload.get("analysis_bundle_lineage_id") or "") != analysis_bundle_lineage_id:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            f"{done_path.name} analysis_bundle_lineage_id mismatch against 1A.done.json",
        )
    return payload


def _assert_lock_bundle_integrity(lock_payload: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for bundle_key in ("threshold_bundle", "policy_bundle"):
        bundle_payload = lock_payload.get(bundle_key)
        if not isinstance(bundle_payload, dict):
            raise ProbeError(
                "failed_lock_bundle_integrity",
                f"lock manifest missing object '{bundle_key}'",
            )
        bundle_path_raw = bundle_payload.get("bundle_path")
        bundle_hash_expected = str(bundle_payload.get("bundle_hash") or "")
        if not isinstance(bundle_path_raw, str) or not bundle_path_raw:
            raise ProbeError(
                "failed_lock_bundle_integrity",
                f"{bundle_key}.bundle_path missing in lock manifest",
            )
        if not bundle_hash_expected:
            raise ProbeError(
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
            raise ProbeError(
                "failed_lock_bundle_integrity",
                (
                    f"{bundle_key}.bundle_hash mismatch: "
                    f"expected={bundle_hash_expected} observed={bundle_hash_observed}"
                ),
            )
        out[bundle_key] = bundle_hash_expected
    return out


def _load_finalist_row_ids(rows_path: Path) -> list[str]:
    try:
        payload = json.loads(rows_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ProbeError("failed_boundary_probe_generation", f"Missing rows input file: {rows_path}") from exc
    except json.JSONDecodeError as exc:
        raise ProbeError("failed_boundary_probe_generation", f"Invalid rows JSON: {rows_path}: {exc}") from exc

    candidates: list[str] = []
    if isinstance(payload, list):
        source = payload
    elif isinstance(payload, dict):
        if isinstance(payload.get("row_ids"), list):
            source = payload.get("row_ids") or []
        elif isinstance(payload.get("rows"), list):
            source = payload.get("rows") or []
        elif isinstance(payload.get("stage2_selected_row_ids"), list):
            source = payload.get("stage2_selected_row_ids") or []
        else:
            source = []
    else:
        source = []

    for item in source:
        if isinstance(item, str) and item.strip():
            candidates.append(item.strip())
            continue
        if isinstance(item, dict):
            row_id = item.get("row_id")
            if isinstance(row_id, str) and row_id.strip():
                candidates.append(row_id.strip())

    out: list[str] = []
    seen: set[str] = set()
    for row_id in candidates:
        if row_id in seen:
            continue
        seen.add(row_id)
        out.append(row_id)
    if not out:
        raise ProbeError(
            "failed_boundary_probe_generation",
            f"No finalist row ids were parsed from {rows_path}",
        )
    return out


def _resolve_probe_policy(
    *,
    probe_policy_id: str,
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
            failure_code="failed_boundary_probe_generation",
            label="probe policy candidate",
        )
        schema_id = str(payload.get("schema_id") or "")
        policy_id = str(payload.get("probe_policy_id") or "")
        if schema_id == probe_policy_id or policy_id == probe_policy_id:
            return path, payload
    raise ProbeError(
        "failed_boundary_probe_generation",
        (
            f"Unable to resolve boundary probe policy '{probe_policy_id}' under "
            + ", ".join(str(root) for root in search_roots)
        ),
    )


def _validate_probe_policy(
    *,
    payload: dict[str, Any],
    probe_policy_id: str,
) -> dict[str, Any]:
    policy_id_observed = str(payload.get("probe_policy_id") or payload.get("schema_id") or "")
    if policy_id_observed != probe_policy_id:
        raise ProbeError(
            "failed_boundary_probe_generation",
            (
                "Probe policy id mismatch: "
                f"expected={probe_policy_id} observed={policy_id_observed}"
            ),
        )
    radius_steps = payload.get("radius_steps")
    if not isinstance(radius_steps, int) or isinstance(radius_steps, bool) or radius_steps < 1:
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy radius_steps must be a positive integer",
        )
    include_center = payload.get("include_center")
    if not isinstance(include_center, bool):
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy include_center must be a boolean",
        )
    pass_status_values = payload.get("pass_status_values")
    if not isinstance(pass_status_values, list) or not pass_status_values:
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy pass_status_values must be a non-empty list",
        )
    normalized_pass_statuses: list[str] = []
    for item in pass_status_values:
        if not isinstance(item, str) or not item.strip():
            raise ProbeError(
                "failed_boundary_probe_generation",
                "probe policy pass_status_values entries must be non-empty strings",
            )
        normalized_pass_statuses.append(item.strip())
    status_source = payload.get("status_source")
    if not isinstance(status_source, str) or not status_source.strip():
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy status_source must be a non-empty string",
        )
    status_source = status_source.strip()
    status_authority_id = payload.get("status_authority_id")
    if not isinstance(status_authority_id, str) or not status_authority_id.strip():
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy status_authority_id must be a non-empty string",
        )
    status_authority_id = status_authority_id.strip()
    if status_source != "reports/2A.seed_matrix.json.rows[].status":
        raise ProbeError(
            "failed_boundary_probe_generation",
            (
                "probe policy status_source is unsupported for v1 boundary probes: "
                f"{status_source}"
            ),
        )
    axis_value_sort_policy_id = payload.get("axis_value_sort_policy_id")
    if not isinstance(axis_value_sort_policy_id, str) or not axis_value_sort_policy_id.strip():
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy axis_value_sort_policy_id must be a non-empty string",
        )
    axis_value_sort_policy_id = axis_value_sort_policy_id.strip()
    value_tie_break_rule_id = payload.get("value_tie_break_rule_id")
    if not isinstance(value_tie_break_rule_id, str) or not value_tie_break_rule_id.strip():
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy value_tie_break_rule_id must be a non-empty string",
        )
    value_tie_break_rule_id = value_tie_break_rule_id.strip()

    campaign_kind_axis_families = payload.get("campaign_kind_axis_families")
    if not isinstance(campaign_kind_axis_families, dict):
        raise ProbeError(
            "failed_boundary_probe_generation",
            "probe policy campaign_kind_axis_families must be an object",
        )
    for campaign_kind, families in campaign_kind_axis_families.items():
        if not isinstance(campaign_kind, str) or not campaign_kind:
            raise ProbeError(
                "failed_boundary_probe_generation",
                "probe policy campaign_kind_axis_families contains invalid campaign kind key",
            )
        if not isinstance(families, list) or not families:
            raise ProbeError(
                "failed_boundary_probe_generation",
                f"probe policy axis families for {campaign_kind} must be a non-empty list",
            )
        for family in families:
            if not isinstance(family, str) or not family:
                raise ProbeError(
                    "failed_boundary_probe_generation",
                    f"probe policy axis family for {campaign_kind} must be a non-empty string",
                )
    return {
        "radius_steps": radius_steps,
        "include_center": include_center,
        "pass_status_values": normalized_pass_statuses,
        "status_source": status_source,
        "status_authority_id": status_authority_id,
        "axis_value_sort_policy_id": axis_value_sort_policy_id,
        "value_tie_break_rule_id": value_tie_break_rule_id,
        "campaign_kind_axis_families": campaign_kind_axis_families,
    }


def _safe_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ProbeError("failed_boundary_probe_generation", f"{label} must be numeric")
    out = float(value)
    if not math.isfinite(out):
        raise ProbeError("failed_boundary_probe_generation", f"{label} must be finite")
    return out


def _compute_contiguous_radius(
    *,
    offsets_to_pass: dict[int, bool],
    radius_steps: int,
    include_center: bool,
) -> tuple[int, int, int]:
    center_pass = offsets_to_pass.get(0, False) if include_center else True
    if not center_pass:
        return (0, 0, 0)
    left = 0
    right = 0
    for step in range(1, radius_steps + 1):
        if offsets_to_pass.get(-step, False):
            left = step
        else:
            break
    for step in range(1, radius_steps + 1):
        if offsets_to_pass.get(step, False):
            right = step
        else:
            break
    return (left, right, max(left, right))


def _run(args: argparse.Namespace) -> dict[str, Any]:
    out_dir = args.out_dir.resolve()
    reports_dir = out_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    lock_path = args.manifest.resolve()
    lock_payload = load_json(
        lock_path,
        failure_code="failed_manifest_validation",
        label="lock manifest",
    )
    manifest_hash = str(lock_payload.get("manifest_hash") or "")
    if not manifest_hash:
        manifest_hash_path = out_dir / "manifest" / "campaign_manifest_hash.txt"
        try:
            manifest_hash = manifest_hash_path.read_text(encoding="utf-8").strip()
        except FileNotFoundError as exc:
            raise ProbeError(
                "failed_prerequisite_mismatch_3A",
                f"Missing manifest hash artifact: {manifest_hash_path}",
            ) from exc
    lineage = str(lock_payload.get("analysis_bundle_lineage_id") or "")
    if not lineage:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "lock manifest missing analysis_bundle_lineage_id",
        )
    envelope_hash = str((lock_payload.get("envelope") or {}).get("envelope_hash") or "")
    if not envelope_hash:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "lock manifest missing envelope.envelope_hash",
        )

    _assert_done_prereq(
        out_dir=out_dir,
        subiter_id="1A",
        manifest_hash=manifest_hash,
        analysis_bundle_lineage_id=lineage,
    )
    for subiter_id in ("2A", "2B", "2C", "2D"):
        _assert_done_prereq(
            out_dir=out_dir,
            subiter_id=subiter_id,
            manifest_hash=manifest_hash,
            analysis_bundle_lineage_id=lineage,
        )
    bundle_hashes = _assert_lock_bundle_integrity(lock_payload)

    boundary_probe_cfg = lock_payload.get("boundary_probe")
    if not isinstance(boundary_probe_cfg, dict):
        raise ProbeError(
            "failed_boundary_probe_generation",
            "lock manifest missing boundary_probe object",
        )
    if not bool(boundary_probe_cfg.get("enabled")):
        raise ProbeError(
            "failed_boundary_probe_generation",
            "boundary_probe.enabled=false for this campaign",
        )
    probe_policy_id = str(boundary_probe_cfg.get("probe_policy_id") or "")
    if not probe_policy_id:
        raise ProbeError(
            "failed_boundary_probe_generation",
            "boundary_probe.probe_policy_id is missing",
        )

    probe_policy_path, probe_policy_payload = _resolve_probe_policy(
        probe_policy_id=probe_policy_id,
        lock_manifest_path=lock_path,
    )
    validated_policy = _validate_probe_policy(
        payload=probe_policy_payload,
        probe_policy_id=probe_policy_id,
    )
    radius_steps = int(validated_policy["radius_steps"])
    include_center = bool(validated_policy["include_center"])
    pass_status_values = set(validated_policy["pass_status_values"])
    status_source = str(validated_policy["status_source"])
    status_authority_id = str(validated_policy["status_authority_id"])
    axis_value_sort_policy_id = str(validated_policy["axis_value_sort_policy_id"])
    value_tie_break_rule_id = str(validated_policy["value_tie_break_rule_id"])
    campaign_kind_axis_families = validated_policy["campaign_kind_axis_families"]

    seed_matrix_payload = load_json(
        reports_dir / "2A.seed_matrix.json",
        failure_code="failed_prerequisite_mismatch_3A",
        label="2A seed matrix",
    )
    promotion_report_payload = load_json(
        reports_dir / "promotion_report.json",
        failure_code="failed_prerequisite_mismatch_3A",
        label="promotion report",
    )
    taxonomy_payload = load_json(
        reports_dir / "2B.taxonomy.json",
        failure_code="failed_prerequisite_mismatch_3A",
        label="2B taxonomy",
    )
    campaign_digest_payload = load_json(
        reports_dir / "campaign_digest.json",
        failure_code="failed_prerequisite_mismatch_3A",
        label="campaign digest",
    )

    for label, payload in (
        ("2A.seed_matrix.json", seed_matrix_payload),
        ("promotion_report.json", promotion_report_payload),
        ("2B.taxonomy.json", taxonomy_payload),
        ("campaign_digest.json", campaign_digest_payload),
    ):
        payload_manifest_hash = str(payload.get("manifest_hash") or "")
        if payload_manifest_hash and payload_manifest_hash != manifest_hash:
            raise ProbeError(
                "failed_prerequisite_mismatch_3A",
                f"{label} manifest_hash mismatch against lock/root",
            )
        payload_lineage = str(payload.get("analysis_bundle_lineage_id") or "")
        if payload_lineage and payload_lineage != lineage:
            raise ProbeError(
                "failed_prerequisite_mismatch_3A",
                f"{label} analysis_bundle_lineage_id mismatch against lock/root",
            )
        payload_envelope_hash = str(payload.get("envelope_hash") or "")
        if payload_envelope_hash and payload_envelope_hash != envelope_hash:
            raise ProbeError(
                "failed_prerequisite_mismatch_3A",
                f"{label} envelope_hash mismatch against lock/root",
            )

    row_plan_hash = str(seed_matrix_payload.get("row_plan_hash") or "")
    if not row_plan_hash:
        row_plan_hash = str(campaign_digest_payload.get("row_plan_hash") or "")
    if not row_plan_hash:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "Unable to resolve row_plan_hash from 2A.seed_matrix.json/campaign_digest.json",
        )

    finalists_row_ids = _load_finalist_row_ids(args.rows.resolve())
    stage2_selected_row_ids = [
        str(item) for item in (promotion_report_payload.get("stage2_selected_row_ids") or []) if str(item)
    ]
    stage2_selected_set = set(stage2_selected_row_ids)
    if not stage2_selected_set:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "promotion_report stage2_selected_row_ids is empty",
        )

    seed_rows = seed_matrix_payload.get("rows")
    if not isinstance(seed_rows, list):
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "2A.seed_matrix.json rows must be a list",
        )
    seed_rows_by_id: dict[str, dict[str, Any]] = {}
    for row in seed_rows:
        if not isinstance(row, dict):
            continue
        row_id = str(row.get("row_id") or "")
        if row_id:
            seed_rows_by_id[row_id] = row

    taxonomy_rows = taxonomy_payload.get("rows")
    if not isinstance(taxonomy_rows, list):
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "2B.taxonomy.json rows must be a list",
        )
    taxonomy_by_row_id: dict[str, dict[str, Any]] = {}
    for row in taxonomy_rows:
        if isinstance(row, dict):
            row_id = str(row.get("row_id") or "")
            if row_id:
                taxonomy_by_row_id[row_id] = row

    ranked_rows = promotion_report_payload.get("ranked_rows")
    if not isinstance(ranked_rows, list):
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "promotion_report ranked_rows must be a list",
        )
    rank_by_row_id = {
        str(item.get("row_id") or ""): int(item.get("rank"))
        for item in ranked_rows
        if isinstance(item, dict) and item.get("row_id") is not None and item.get("rank") is not None
    }

    campaign_kind = str(lock_payload.get("campaign_kind") or "")
    allowed_families = campaign_kind_axis_families.get(campaign_kind)
    if not isinstance(allowed_families, list) or not allowed_families:
        raise ProbeError(
            "failed_boundary_probe_generation",
            f"probe policy has no axis families for campaign kind {campaign_kind!r}",
        )
    allowed_family_set = {str(item) for item in allowed_families}

    sweep_knob_specs = (lock_payload.get("sweep") or {}).get("knob_specs")
    if not isinstance(sweep_knob_specs, list) or not sweep_knob_specs:
        raise ProbeError(
            "failed_boundary_probe_generation",
            "lock manifest sweep.knob_specs must be a non-empty list",
        )
    axis_specs: list[dict[str, str]] = []
    for spec in sweep_knob_specs:
        if not isinstance(spec, dict):
            continue
        knob = spec.get("knob")
        family = spec.get("family")
        if not isinstance(knob, str) or not knob:
            continue
        if not isinstance(family, str) or not family:
            continue
        if family not in allowed_family_set:
            continue
        axis_specs.append({"knob": knob, "family": family})
    if not axis_specs:
        raise ProbeError(
            "failed_boundary_probe_generation",
            (
                "no sweep axes match probe policy for this campaign kind: "
                f"campaign_kind={campaign_kind} allowed_families={sorted(allowed_family_set)}"
            ),
        )

    sweep_rows = [
        row
        for row in seed_rows
        if isinstance(row, dict) and str(row.get("row_kind") or "") == "sweep"
    ]
    if not sweep_rows:
        raise ProbeError(
            "failed_prerequisite_mismatch_3A",
            "seed matrix has no sweep rows",
        )

    probe_rows_json: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []
    finalists_summary: list[dict[str, Any]] = []

    for finalist_row_id in finalists_row_ids:
        finalist_row = seed_rows_by_id.get(finalist_row_id)
        if finalist_row is None:
            raise ProbeError(
                "failed_boundary_probe_generation",
                f"finalist row not found in seed matrix: {finalist_row_id}",
            )
        finalist_row_kind = str(finalist_row.get("row_kind") or "")
        if finalist_row_kind != "sweep":
            raise ProbeError(
                "failed_boundary_probe_generation",
                f"finalist row must be a sweep row for boundary probes: {finalist_row_id}",
            )
        if finalist_row_id not in stage2_selected_set:
            raise ProbeError(
                "failed_boundary_probe_generation",
                (
                    "finalist row is not stage2 selected in promotion report: "
                    f"{finalist_row_id}"
                ),
            )
        finalist_seed = int(finalist_row.get("seed"))
        finalist_effective_knobs = finalist_row.get("effective_knobs")
        if not isinstance(finalist_effective_knobs, dict):
            raise ProbeError(
                "failed_boundary_probe_generation",
                f"finalist row missing effective_knobs: {finalist_row_id}",
            )
        finalist_taxonomy = taxonomy_by_row_id.get(finalist_row_id) or {}
        finalist_label = str(finalist_taxonomy.get("taxonomy_label") or "")
        finalist_rank = rank_by_row_id.get(finalist_row_id)

        finalists_summary.append(
            {
                "row_id": finalist_row_id,
                "seed": finalist_seed,
                "rank": finalist_rank,
                "taxonomy_label": finalist_label,
                "status": str(finalist_row.get("status") or ""),
            }
        )

        for axis_spec in axis_specs:
            axis_knob = axis_spec["knob"]
            axis_family = axis_spec["family"]
            axis_value_center = _safe_float(
                finalist_effective_knobs.get(axis_knob),
                label=f"finalist effective_knobs[{axis_knob}] for row {finalist_row_id}",
            )
            other_sweep_knobs = [
                str(spec.get("knob"))
                for spec in sweep_knob_specs
                if isinstance(spec, dict) and str(spec.get("knob")) and str(spec.get("knob")) != axis_knob
            ]

            cohort_rows: list[dict[str, Any]] = []
            for row in sweep_rows:
                if int(row.get("seed")) != finalist_seed:
                    continue
                effective_knobs = row.get("effective_knobs")
                if not isinstance(effective_knobs, dict):
                    continue
                match = True
                for knob in other_sweep_knobs:
                    if effective_knobs.get(knob) != finalist_effective_knobs.get(knob):
                        match = False
                        break
                if match:
                    cohort_rows.append(row)
            if not cohort_rows:
                raise ProbeError(
                    "failed_boundary_probe_generation",
                    (
                        "no cohort rows found for finalist boundary probe axis: "
                        f"row_id={finalist_row_id} axis={axis_knob}"
                    ),
                )

            value_to_row: dict[float, dict[str, Any]] = {}
            value_to_candidate_row_ids: dict[float, list[str]] = {}
            for row in cohort_rows:
                effective_knobs = row.get("effective_knobs") or {}
                axis_value = _safe_float(
                    effective_knobs.get(axis_knob),
                    label=f"cohort effective_knobs[{axis_knob}] for row {row.get('row_id')}",
                )
                row_id = str(row.get("row_id") or "")
                if not row_id:
                    raise ProbeError(
                        "failed_boundary_probe_generation",
                        f"cohort row missing row_id for finalist={finalist_row_id} axis={axis_knob}",
                    )
                value_to_candidate_row_ids.setdefault(axis_value, []).append(row_id)
                incumbent = value_to_row.get(axis_value)
                if incumbent is None or str(row.get("row_id")) < str(incumbent.get("row_id")):
                    value_to_row[axis_value] = row

            value_tie_breaks: list[dict[str, Any]] = []
            for axis_value, candidates in sorted(value_to_candidate_row_ids.items(), key=lambda item: item[0]):
                if len(candidates) < 2:
                    continue
                ordered_candidates = sorted(candidates)
                value_tie_breaks.append(
                    {
                        "axis_value": axis_value,
                        "candidate_row_ids": ordered_candidates,
                        "selected_row_id": ordered_candidates[0],
                        "rule_id": value_tie_break_rule_id,
                        "rule": "lowest_row_id",
                    }
                )

            ordered_axis_values = sorted(value_to_row.keys())
            try:
                center_idx = ordered_axis_values.index(axis_value_center)
            except ValueError as exc:
                raise ProbeError(
                    "failed_boundary_probe_generation",
                    (
                        "finalist axis value not found in generated axis cohort: "
                        f"row_id={finalist_row_id} axis={axis_knob} value={axis_value_center}"
                    ),
                ) from exc

            offsets = list(range(-radius_steps, radius_steps + 1))
            if not include_center:
                offsets = [offset for offset in offsets if offset != 0]
            per_axis_probe_rows: list[dict[str, Any]] = []
            offsets_to_pass: dict[int, bool] = {}
            for offset in offsets:
                idx = center_idx + offset
                out_of_range = idx < 0 or idx >= len(ordered_axis_values)
                if out_of_range:
                    row_payload = {
                        "manifest_hash": manifest_hash,
                        "envelope_hash": envelope_hash,
                        "analysis_bundle_lineage_id": lineage,
                        "row_plan_hash": row_plan_hash,
                        "finalist_row_id": finalist_row_id,
                        "finalist_seed": finalist_seed,
                        "finalist_rank": finalist_rank,
                        "finalist_taxonomy_label": finalist_label,
                        "axis_knob": axis_knob,
                        "axis_family": axis_family,
                        "axis_value_center": axis_value_center,
                        "probe_offset_steps": offset,
                        "probe_axis_value": None,
                        "probe_row_id": None,
                        "probe_row_kind": None,
                        "probe_row_status": "out_of_range",
                        "probe_row_pass": False,
                        "probe_row_available": False,
                        "probe_value_delta": None,
                        "row_result_path": None,
                        "row_spec_lock_path": None,
                    }
                    per_axis_probe_rows.append(row_payload)
                    offsets_to_pass[offset] = False
                    continue

                axis_value = ordered_axis_values[idx]
                row = value_to_row[axis_value]
                status = str(row.get("status") or "")
                passes = status in pass_status_values
                row_payload = {
                    "manifest_hash": manifest_hash,
                    "envelope_hash": envelope_hash,
                    "analysis_bundle_lineage_id": lineage,
                    "row_plan_hash": row_plan_hash,
                    "finalist_row_id": finalist_row_id,
                    "finalist_seed": finalist_seed,
                    "finalist_rank": finalist_rank,
                    "finalist_taxonomy_label": finalist_label,
                    "axis_knob": axis_knob,
                    "axis_family": axis_family,
                    "axis_value_center": axis_value_center,
                    "probe_offset_steps": offset,
                    "probe_axis_value": axis_value,
                    "probe_row_id": str(row.get("row_id") or ""),
                    "probe_row_kind": str(row.get("row_kind") or ""),
                    "probe_row_status": status,
                    "probe_row_pass": passes,
                    "probe_row_available": True,
                    "probe_value_delta": axis_value - axis_value_center,
                    "row_result_path": row.get("row_result_path"),
                    "row_spec_lock_path": row.get("row_spec_lock_path"),
                }
                per_axis_probe_rows.append(row_payload)
                offsets_to_pass[offset] = passes

            available_rows = [row for row in per_axis_probe_rows if bool(row["probe_row_available"])]
            pass_width_count = sum(1 for row in available_rows if bool(row["probe_row_pass"]))
            pass_width_fraction = (
                float(pass_width_count) / float(len(available_rows))
                if available_rows
                else 0.0
            )
            left_radius, right_radius, max_contiguous_radius = _compute_contiguous_radius(
                offsets_to_pass=offsets_to_pass,
                radius_steps=radius_steps,
                include_center=include_center,
            )
            center_status = offsets_to_pass.get(0, False) if include_center else True

            summary_rows.append(
                {
                    "finalist_row_id": finalist_row_id,
                    "finalist_seed": finalist_seed,
                    "finalist_rank": finalist_rank,
                    "finalist_taxonomy_label": finalist_label,
                    "axis_knob": axis_knob,
                    "axis_family": axis_family,
                    "axis_value_center": axis_value_center,
                    "radius_steps": radius_steps,
                    "include_center": include_center,
                    "probe_rows_considered": len(available_rows),
                    "pass_width_count": pass_width_count,
                    "pass_width_fraction": pass_width_fraction,
                    "max_contiguous_pass_radius": max_contiguous_radius,
                    "left_contiguous_pass_radius": left_radius,
                    "right_contiguous_pass_radius": right_radius,
                    "center_pass": center_status,
                    "status_source": status_source,
                    "status_authority_id": status_authority_id,
                    "axis_value_sort_policy_id": axis_value_sort_policy_id,
                    "value_tie_break_rule_id": value_tie_break_rule_id,
                    "value_tie_breaks": value_tie_breaks,
                    "ordered_axis_values": ordered_axis_values,
                    "cohort_row_ids": [str(value_to_row[val].get("row_id") or "") for val in ordered_axis_values],
                    "pass_status_values": sorted(pass_status_values),
                }
            )
            probe_rows_json.extend(per_axis_probe_rows)

    boundary_probe_rows_json_payload = {
        "schema_id": "p18_boundary_probe_rows_v1",
        "subiter_id": SUBITER_ID,
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "probe_policy_id": probe_policy_id,
        "probe_policy_hash": sha256_json(probe_policy_payload),
        "radius_steps": radius_steps,
        "include_center": include_center,
        "pass_status_values": sorted(pass_status_values),
        "status_source": status_source,
        "status_authority_id": status_authority_id,
        "axis_value_sort_policy_id": axis_value_sort_policy_id,
        "value_tie_break_rule_id": value_tie_break_rule_id,
        "rows": probe_rows_json,
    }
    boundary_probe_rows_json_payload["rows_hash"] = sha256_json(
        {
            "manifest_hash": manifest_hash,
            "probe_policy_id": probe_policy_id,
            "rows": probe_rows_json,
        }
    )

    summary_payload = {
        "schema_id": "p18_boundary_probe_summary_v1",
        "subiter_id": SUBITER_ID,
        "status": "pass",
        "campaign_id": lock_payload.get("campaign_id"),
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "row_plan_hash": row_plan_hash,
        "promotion_report_hash": str(seed_matrix_payload.get("promotion_report_hash") or ""),
        "bundle_hashes": bundle_hashes,
        "probe_policy_id": probe_policy_id,
        "probe_policy_hash": sha256_json(probe_policy_payload),
        "probe_policy_path": str(probe_policy_path.resolve()),
        "probe_policy": probe_policy_payload,
        "status_source": status_source,
        "status_authority_id": status_authority_id,
        "axis_value_sort_policy_id": axis_value_sort_policy_id,
        "value_tie_break_rule_id": value_tie_break_rule_id,
        "rows_input_path": _path_to_relpath_str(args.rows.resolve(), root=out_dir),
        "finalists_requested": finalists_row_ids,
        "finalists": finalists_summary,
        "counts": {
            "finalists_total": len(finalists_summary),
            "axis_specs_total": len(axis_specs),
            "summary_rows_total": len(summary_rows),
            "probe_rows_total": len(probe_rows_json),
            "probe_rows_available": sum(1 for row in probe_rows_json if bool(row["probe_row_available"])),
            "probe_rows_pass": sum(1 for row in probe_rows_json if bool(row["probe_row_pass"])),
        },
        "summary_rows": summary_rows,
        "artifacts": {
            "boundary_probe_rows_json": "reports/3A.boundary_probe_rows.json",
            "boundary_probe_rows_csv": "reports/boundary_probe_rows.csv",
            "boundary_probe_summary_json": "reports/boundary_probe_summary.json",
        },
    }
    summary_payload["summary_hash"] = sha256_json(
        {
            "manifest_hash": manifest_hash,
            "probe_policy_id": probe_policy_id,
            "summary_rows": summary_rows,
            "rows_hash": boundary_probe_rows_json_payload["rows_hash"],
        }
    )

    rows_json_path = reports_dir / "3A.boundary_probe_rows.json"
    rows_csv_path = reports_dir / "boundary_probe_rows.csv"
    summary_path = reports_dir / "boundary_probe_summary.json"
    write_json(rows_json_path, boundary_probe_rows_json_payload)
    with rows_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "finalist_row_id",
                "finalist_seed",
                "finalist_rank",
                "finalist_taxonomy_label",
                "axis_knob",
                "axis_family",
                "axis_value_center",
                "probe_offset_steps",
                "probe_axis_value",
                "probe_row_id",
                "probe_row_kind",
                "probe_row_status",
                "probe_row_pass",
                "probe_row_available",
                "probe_value_delta",
            ],
        )
        writer.writeheader()
        for row in probe_rows_json:
            writer.writerow(
                {
                    "finalist_row_id": row.get("finalist_row_id"),
                    "finalist_seed": row.get("finalist_seed"),
                    "finalist_rank": row.get("finalist_rank"),
                    "finalist_taxonomy_label": row.get("finalist_taxonomy_label"),
                    "axis_knob": row.get("axis_knob"),
                    "axis_family": row.get("axis_family"),
                    "axis_value_center": row.get("axis_value_center"),
                    "probe_offset_steps": row.get("probe_offset_steps"),
                    "probe_axis_value": row.get("probe_axis_value"),
                    "probe_row_id": row.get("probe_row_id"),
                    "probe_row_kind": row.get("probe_row_kind"),
                    "probe_row_status": row.get("probe_row_status"),
                    "probe_row_pass": row.get("probe_row_pass"),
                    "probe_row_available": row.get("probe_row_available"),
                    "probe_value_delta": row.get("probe_value_delta"),
                }
            )
    write_json(summary_path, summary_payload)

    done_payload = {
        "subiter_id": SUBITER_ID,
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "timestamp": _utc_now_iso(),
        "probe_policy_id": probe_policy_id,
        "rows_hash": boundary_probe_rows_json_payload["rows_hash"],
        "summary_hash": summary_payload["summary_hash"],
    }
    done_path = reports_dir / f"{SUBITER_ID}.done.json"
    write_json(done_path, done_payload)
    _clear_failure_artifacts(reports_dir=reports_dir, subiter_id=SUBITER_ID)

    done_checks = [
        {
            "root": str(out_dir),
            "has_done": done_path.exists(),
            "has_failure": (reports_dir / f"{SUBITER_ID}.failure.json").exists(),
            "failure_code": None,
        }
    ]
    for neg_reports in (
        out_dir.parent / "p18-iter3a-neg-invalid-policy" / "reports",
    ):
        if not neg_reports.exists():
            continue
        failure_payload = None
        failure_path = neg_reports / f"{SUBITER_ID}.failure.json"
        if failure_path.exists():
            failure_payload = load_json(
                failure_path,
                failure_code="failed_done_marker_contract",
                label=f"{SUBITER_ID} failure payload",
            )
        done_checks.append(
            {
                "root": str(neg_reports.parent),
                "has_done": (neg_reports / f"{SUBITER_ID}.done.json").exists(),
                "has_failure": failure_path.exists(),
                "failure_code": (failure_payload or {}).get("failure_code"),
            }
        )
    write_json(
        reports_dir / f"{SUBITER_ID}.done_marker_checks.json",
        {
            "schema_id": "p18_iter3a_done_marker_checks_v1",
            "subiter_id": SUBITER_ID,
            "checks": done_checks,
        },
    )

    evidence_payload = {
        "schema_id": "p18_iter3a_evidence_v1",
        "subiter_id": SUBITER_ID,
        "status": "pass",
        "manifest_hash": manifest_hash,
        "analysis_bundle_lineage_id": lineage,
        "envelope_hash": envelope_hash,
        "probe_policy_id": probe_policy_id,
        "probe_policy_hash": sha256_json(probe_policy_payload),
        "bundle_hashes": bundle_hashes,
        "status_source": status_source,
        "status_authority_id": status_authority_id,
        "axis_value_sort_policy_id": axis_value_sort_policy_id,
        "value_tie_break_rule_id": value_tie_break_rule_id,
        "rows_input_path": str(args.rows.resolve()),
        "counts": summary_payload["counts"],
        "artifacts": {
            "boundary_probe_rows_json": str(rows_json_path),
            "boundary_probe_rows_csv": str(rows_csv_path),
            "boundary_probe_summary_json": str(summary_path),
            "done_path": str(done_path),
        },
    }
    write_json(reports_dir / f"{SUBITER_ID}.evidence.json", evidence_payload)

    return {
        "status": "ok",
        "subiter_id": SUBITER_ID,
        "campaign_id": str(lock_payload.get("campaign_id")),
        "manifest_hash": manifest_hash,
        "rows_path": str(args.rows.resolve()),
        "boundary_probe_rows_csv": str(rows_csv_path),
        "boundary_probe_summary_json": str(summary_path),
        "done_path": str(done_path),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Path to campaign_manifest.lock.json")
    parser.add_argument("--rows", type=Path, required=True, help="Path to finalists rows JSON")
    parser.add_argument("--out-dir", type=Path, required=True, help="Campaign output root")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    reports_dir = args.out_dir.resolve() / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    manifest_hash: str | None = None
    lineage: str | None = None
    try:
        lock_payload = load_json(
            args.manifest.resolve(),
            failure_code="failed_manifest_validation",
            label="lock manifest",
        )
        manifest_hash = str(lock_payload.get("manifest_hash") or "")
        lineage = str(lock_payload.get("analysis_bundle_lineage_id") or "")
    except ProbeError:
        # Keep best-effort context empty; final handling below writes failure artifacts.
        pass

    try:
        result = _run(args)
    except ProbeError as exc:
        _write_failure(
            reports_dir=reports_dir,
            subiter_id=SUBITER_ID,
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
