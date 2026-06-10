#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from landscape_compiler_core import dump_meta_json, iso_utc_now
from p26_adequacy_certificate_contract import validate_p26_landscape_adequacy_certificate
from p26_event_artifact_package_contract import validate_p26_event_artifact_package
from p26_event_lifecycle_contract import validate_p26_event_lifecycle_summary
from p26_runtime_geometry_diagnostics_contract import validate_p26_runtime_geometry_diagnostics_package


REPO_ROOT = Path(__file__).resolve().parents[2]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-diagnostics-package", type=Path, required=True)
    parser.add_argument("--event-lifecycle-summary", type=Path, required=True)
    parser.add_argument("--certificate", type=Path, required=True)
    parser.add_argument("--compiled-field-report", type=Path, action="append", default=[])
    parser.add_argument("--aligned-diagnostic-summary", type=Path, action="append", default=[])
    parser.add_argument("--time-resolved-artifact", type=Path, action="append", default=[])
    parser.add_argument("--event-artifact", type=Path, action="append", default=[])
    parser.add_argument("--retained-negative-artifact", type=Path, action="append", default=[])
    parser.add_argument("--snapshot-sidecar", type=Path, action="append", default=[])
    parser.add_argument("--concentration-caution-artifact", type=Path, action="append", default=[])
    parser.add_argument("--artifact-review-completed", action="store_true")
    parser.add_argument("--sim-script", default="simulations/active/simulation-v22-cuda.py")
    parser.add_argument("--step-axis-kind", default="simulation_step")
    parser.add_argument("--snapshot-interval-steps", type=int, default=10)
    parser.add_argument("--field-dump-format", default="npz_sequence")
    parser.add_argument("--requires-external-replayer", action="store_true")
    parser.add_argument("--claim-boundary-note", default="P26 Step-8 package is lineage/reference evidence only; claim authority remains with the adequacy/certificate stack.")
    parser.add_argument("--out", type=Path, required=True)
    return parser.parse_args()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        return str(resolved)


def _unique(paths: list[Path]) -> list[Path]:
    seen: set[str] = set()
    out: list[Path] = []
    for path in paths:
        key = str(path.resolve())
        if key in seen:
            continue
        seen.add(key)
        out.append(path)
    return out


def _require_mapping(name: str, value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _require_non_empty_string(name: str, value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def build_event_artifact_package(
    *,
    runtime_package_path: Path,
    runtime_package: dict[str, Any],
    event_lifecycle_path: Path,
    event_lifecycle: dict[str, Any],
    certificate_path: Path,
    certificate: dict[str, Any],
    compiled_field_reports: list[Path],
    aligned_summaries: list[Path],
    time_resolved_artifacts: list[Path],
    event_artifacts: list[Path],
    retained_negative_artifacts: list[Path],
    snapshot_sidecars: list[Path],
    concentration_caution_artifacts: list[Path],
    artifact_review_completed: bool,
    step_axis_kind: str,
    snapshot_interval_steps: int,
    field_dump_format: str,
    requires_external_replayer: bool,
    claim_boundary_note: str,
    sim_script: str,
) -> dict[str, Any]:
    if snapshot_interval_steps <= 0:
        raise ValueError("snapshot_interval_steps must be > 0")
    runtime_provenance = _require_mapping("runtime_package.provenance", runtime_package.get("provenance"))
    for key in (
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "translation_mode",
        "lowering_lane",
        "semantic_authority",
    ):
        _require_non_empty_string(f"runtime_package.provenance.{key}", runtime_provenance.get(key))
    _require_non_empty_string("runtime_package.lane_id", runtime_package.get("lane_id"))
    _require_non_empty_string("runtime_package.diagnostic_pack_version", runtime_package.get("diagnostic_pack_version"))

    runtime_ref = _rel(runtime_package_path)
    lifecycle_ref = _rel(event_lifecycle_path)
    certificate_ref = _rel(certificate_path)
    compiled_refs = [_rel(path) for path in _unique(compiled_field_reports)]
    aligned_refs = [_rel(path) for path in _unique(aligned_summaries)]
    time_refs = [_rel(path) for path in _unique(time_resolved_artifacts)]
    event_refs = [_rel(path) for path in _unique(event_artifacts)]
    retained_refs = [_rel(path) for path in _unique(retained_negative_artifacts)]
    snapshot_refs = [_rel(path) for path in _unique(snapshot_sidecars)]
    caution_refs = [_rel(path) for path in _unique(concentration_caution_artifacts)]

    artifact_classes = {
        "time_resolved_field_dumps": time_refs,
        "basin_compatibility": compiled_refs,
        "aligned_diagnostic_summaries": [runtime_ref] + [ref for ref in aligned_refs if ref != runtime_ref],
        "event_lifecycle": [lifecycle_ref] + [ref for ref in event_refs if ref != lifecycle_ref],
        "retained_negative": retained_refs,
        "structured_snapshot_sidecars": snapshot_refs,
        "concentration_cautions": caution_refs,
    }

    declared_artifacts: list[str] = []
    for ref in [runtime_ref, lifecycle_ref, certificate_ref]:
        if ref not in declared_artifacts:
            declared_artifacts.append(ref)
    for class_refs in artifact_classes.values():
        for ref in class_refs:
            if ref not in declared_artifacts:
                declared_artifacts.append(ref)

    ref_to_path = {
        runtime_ref: runtime_package_path.resolve(),
        lifecycle_ref: event_lifecycle_path.resolve(),
        certificate_ref: certificate_path.resolve(),
    }
    for path in _unique(compiled_field_reports + aligned_summaries + time_resolved_artifacts + event_artifacts + retained_negative_artifacts + snapshot_sidecars + concentration_caution_artifacts):
        ref_to_path[_rel(path)] = path.resolve()

    artifact_hashes = {ref: _sha256(ref_to_path[ref]) for ref in declared_artifacts}

    artifact_proof_roles: dict[str, str] = {
        runtime_ref: "runtime geometry diagnostics package",
        lifecycle_ref: "event lifecycle summary",
        certificate_ref: "adequacy certificate lineage anchor",
    }
    for ref in artifact_classes["time_resolved_field_dumps"]:
        artifact_proof_roles.setdefault(ref, "time-resolved field dump lineage")
    for ref in artifact_classes["basin_compatibility"]:
        artifact_proof_roles.setdefault(ref, "basin/compatibility evidence root")
    for ref in artifact_classes["aligned_diagnostic_summaries"]:
        artifact_proof_roles.setdefault(ref, "aligned diagnostic summary")
    for ref in artifact_classes["event_lifecycle"]:
        artifact_proof_roles.setdefault(ref, "event lifecycle artifact")
    for ref in artifact_classes["retained_negative"]:
        artifact_proof_roles.setdefault(ref, "retained negative / counterexample artifact")
    for ref in artifact_classes["structured_snapshot_sidecars"]:
        artifact_proof_roles.setdefault(ref, "structured snapshot sidecar")
    for ref in artifact_classes["concentration_cautions"]:
        artifact_proof_roles.setdefault(ref, "concentration caution anchor")

    evidence_index = [
        {
            "artifact_path": ref,
            "artifact_hash_sha256": artifact_hashes[ref],
            "proof_role": artifact_proof_roles[ref],
        }
        for ref in declared_artifacts
    ]

    claim_blockers: list[str] = []
    event_status = str(event_lifecycle.get("event_status"))
    retained_negative = (event_lifecycle.get("retained_negative") or {})
    lifecycle_blockers = event_lifecycle.get("claim_readiness_blockers")
    if isinstance(lifecycle_blockers, list):
        for blocker in lifecycle_blockers:
            if isinstance(blocker, str) and blocker.strip() and blocker not in claim_blockers:
                claim_blockers.append(blocker)
    if event_status == "placeholder_only":
        claim_blockers.append("event lifecycle summary remains placeholder-only")
    if not artifact_classes["time_resolved_field_dumps"]:
        claim_blockers.append("time-resolved field dumps are not yet attached")
    if retained_negative.get("required") is True and retained_negative.get("status") != "attached":
        claim_blockers.append("retained negative counterexample artifact remains missing")
    if certificate.get("certificate_status") != "pass":
        claim_blockers.append("adequacy certificate status is not pass")
    claim_surface = ((certificate.get("surfaces") or {}).get("claim_control_compatibility") or {})
    if claim_surface.get("surface_status") != "pass":
        claim_blockers.append("adequacy certificate claim-control surface is not pass")
    if not artifact_review_completed:
        claim_blockers.append("artifact review pass has not yet been completed")

    if event_status == "placeholder_only" and not artifact_classes["time_resolved_field_dumps"]:
        review_status = "exploratory_only"
    elif artifact_review_completed and event_status != "placeholder_only" and (
        retained_negative.get("status") in {"attached", "not_required"}
    ) and not claim_blockers:
        review_status = "ready_for_claim_audit"
    else:
        review_status = "review_required"

    caution_annotations = [
        {
            "artifact_path": ref,
            "note": "Fixed-grid intensity and concentration should not be overread without the explicit P26 concentration caution.",
        }
        for ref in artifact_classes["concentration_cautions"]
    ]

    return {
        "schema_id": "p26_event_artifact_package_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "event_artifact_package_version": "1.0.0",
        "generated_at_utc": iso_utc_now(),
        "lane_id": str(runtime_package["lane_id"]),
        "runtime_diagnostics_package_ref": runtime_ref,
        "runtime_diagnostics_package_schema_id": "p26_runtime_geometry_diagnostics_package_v1",
        "runtime_diagnostics_package_schema_version": "1.0.0",
        "event_lifecycle_summary_ref": lifecycle_ref,
        "event_lifecycle_summary_schema_id": "p26_event_lifecycle_summary_v1",
        "event_lifecycle_summary_schema_version": "1.0.0",
        "certificate_ref": certificate_ref,
        "certificate_schema_id": "p26_landscape_adequacy_certificate_v1",
        "certificate_schema_version": "1.0.0",
        "source_bundle_id": str(runtime_provenance["source_bundle_id"]),
        "matched_comparator_bundle_id": str(runtime_provenance["matched_comparator_bundle_id"]),
        "translation_mode": str(runtime_provenance["translation_mode"]),
        "lowering_lane": str(runtime_provenance["lowering_lane"]),
        "semantic_authority": str(runtime_provenance["semantic_authority"]),
        "diagnostic_pack_version": str(runtime_package["diagnostic_pack_version"]),
        "runtime_code": {
            "sim_script": str(sim_script),
            "sim_script_name": str(Path(sim_script).name),
        },
        "artifact_review_status": review_status,
        "artifact_review_completed": bool(artifact_review_completed),
        "claim_boundary_note": claim_boundary_note,
        "declared_artifacts": declared_artifacts,
        "artifact_hashes": artifact_hashes,
        "artifact_proof_roles": artifact_proof_roles,
        "artifact_classes": artifact_classes,
        "reconstruction_metadata": {
            "step_axis_kind": str(step_axis_kind),
            "snapshot_interval_steps": int(snapshot_interval_steps),
            "field_dump_format": str(field_dump_format),
            "requires_external_replayer": bool(requires_external_replayer),
        },
        "concentration_caution_annotations": caution_annotations,
        "evidence_index": evidence_index,
        "claim_readiness_blockers": claim_blockers,
    }


def main() -> int:
    args = _parse_args()
    runtime_package = _load_json(args.runtime_diagnostics_package)
    runtime_errors = validate_p26_runtime_geometry_diagnostics_package(runtime_package)
    if runtime_errors:
        raise ValueError("Invalid runtime diagnostics package: " + "; ".join(runtime_errors))
    event_lifecycle = _load_json(args.event_lifecycle_summary)
    lifecycle_errors = validate_p26_event_lifecycle_summary(event_lifecycle)
    if lifecycle_errors:
        raise ValueError("Invalid event lifecycle summary: " + "; ".join(lifecycle_errors))
    certificate = _load_json(args.certificate)
    certificate_errors = validate_p26_landscape_adequacy_certificate(certificate)
    if certificate_errors:
        raise ValueError("Invalid adequacy certificate: " + "; ".join(certificate_errors))

    package = build_event_artifact_package(
        runtime_package_path=args.runtime_diagnostics_package,
        runtime_package=runtime_package,
        event_lifecycle_path=args.event_lifecycle_summary,
        event_lifecycle=event_lifecycle,
        certificate_path=args.certificate,
        certificate=certificate,
        compiled_field_reports=list(args.compiled_field_report),
        aligned_summaries=list(args.aligned_diagnostic_summary),
        time_resolved_artifacts=list(args.time_resolved_artifact),
        event_artifacts=list(args.event_artifact),
        retained_negative_artifacts=list(args.retained_negative_artifact),
        snapshot_sidecars=list(args.snapshot_sidecar),
        concentration_caution_artifacts=list(args.concentration_caution_artifact),
        artifact_review_completed=bool(args.artifact_review_completed),
        step_axis_kind=str(args.step_axis_kind),
        snapshot_interval_steps=int(args.snapshot_interval_steps),
        field_dump_format=str(args.field_dump_format),
        requires_external_replayer=bool(args.requires_external_replayer),
        claim_boundary_note=str(args.claim_boundary_note),
        sim_script=str(args.sim_script),
    )
    errors = validate_p26_event_artifact_package(package)
    if errors:
        raise ValueError("Invalid event artifact package: " + "; ".join(errors))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    dump_meta_json(args.out, package)
    print(f"[OK] p26 event artifact package written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
