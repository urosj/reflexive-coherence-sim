#!/usr/bin/env python3
"""Paper-20 Section-10A: interim closeout snapshot (Track-A)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"

INTERIM_REPORT_SCHEMA_ID = "section10a_interim_progress_report_v0"
EVIDENCE_INDEX_SCHEMA_ID = "section10a_evidence_index_v0"
INTERIM_SUMMARY_SCHEMA_ID = "section10a_interim_snapshot_summary_v0"

EXPECTED_SECTION_COVERAGE: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Pre-Coding Guardrails", ("v20_pre_coding_guardrails_smoke_summary.json",)),
    ("Section-0 Repo/Artifact Hygiene", ("v20_output_roots_inventory.json",)),
    ("Section-1 Feature Contract", ("gic_feature_manifest.json",)),
    ("Section-2 GIC Clustering", ("gic_assignments.json",)),
    ("Section-2B Threshold Freeze", ("v20_threshold_policy_bundle_v1.json",)),
    ("Section-3A Guardrail A", ("v20_guardrailA_directionality_compliance_v1.json",)),
    ("Section-3B Guardrail B", ("v20_guardrailB_terminology_compliance_v1.json",)),
    ("Section-3C Guardrail C", ("v20_guardrailC_noisefloor_leakage_compliance_v1.json",)),
    ("Section-4A Noise-Floor Skeleton", ("budget_noise_floor_status_v1.json", "redistribution_ledger_v0.json")),
    ("Section-5A Basin Cards", ("basin_cards_v0.json", "basin_cards_summary_v0.json")),
    ("Section-6A Perturb Scaffold", ("perturb_plan_v1.json",)),
    ("Section-6B Replay Evidence", ("replay_runner_evidence_v1.json",)),
    ("Section-7A Skeleton", ("section7a_skeleton_summary_v0.json",)),
    ("Section-8A SCI Skeleton", ("sci_cross_landscape_summary_v0.json",)),
    ("Section-9A Synthesis Skeleton", ("section9a_synthesis_summary_v0.json",)),
)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _as_list_str(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return sorted({str(item) for item in value if str(item).strip()})


def _proof_role_for_artifact(artifact_path: str) -> str:
    name = Path(artifact_path).name
    if name == "v20_pre_coding_guardrails_smoke_summary.json":
        return "Pre-coding guardrail gate evidence"
    if name == "v20_output_roots_inventory.json":
        return "Section-0 output-root hygiene inventory"
    if name == "gic_feature_manifest.json":
        return "Section-1 feature/derivation contract evidence"
    if name == "gic_assignments.json":
        return "Section-2 deterministic GIC assignment evidence"
    if name == "v20_threshold_policy_bundle_v1.json":
        return "Section-2B threshold freeze authority"
    if name == "v20_guardrailA_directionality_compliance_v1.json":
        return "Section-3A fail-closed directionality compliance"
    if name == "v20_guardrailB_terminology_compliance_v1.json":
        return "Section-3B terminology discipline compliance"
    if name == "v20_guardrailC_noisefloor_leakage_compliance_v1.json":
        return "Section-3C noise-floor/leakage discipline compliance"
    if name == "budget_noise_floor_status_v1.json":
        return "Section-4A noise-floor status skeleton"
    if name == "redistribution_ledger_v0.json":
        return "Section-4A redistribution ledger skeleton"
    if name == "basin_cards_v0.json":
        return "Section-5A basin card schema-complete outputs"
    if name == "basin_cards_summary_v0.json":
        return "Section-5A basin card summary status"
    if name == "perturb_plan_v1.json":
        return "Section-6A perturb plan and launch-gate skeleton"
    if name == "replay_runner_evidence_v1.json":
        return "Section-6B replay determinism evidence"
    if name == "section7a_skeleton_summary_v0.json":
        return "Section-7A directionality/spark/tension skeleton status"
    if name == "sci_cross_landscape_summary_v0.json":
        return "Section-8A SCI skeleton cross-landscape status"
    if name == "section9a_synthesis_summary_v0.json":
        return "Section-9A synthesis status and blocker authority"
    if name == "section9a_conditional_rb_effect_table_v0.json":
        return "Section-9A conditional RB table (fail-closed)"
    return "Paper-20 explore artifact evidence"


def _coverage_section_hint(artifact_path: str) -> str:
    name = Path(artifact_path).name
    for section, patterns in EXPECTED_SECTION_COVERAGE:
        if any(name == pattern for pattern in patterns):
            return section
    return "Unmapped"


def _build_evidence_entries(
    *,
    manifest_paths: Sequence[Path],
    additional_artifacts: Sequence[Path],
    repo_root: Path,
) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    seen_artifacts: set[str] = set()
    for manifest_path in manifest_paths:
        manifest = _load_json(manifest_path)
        artifacts = _as_list_str(manifest.get("declared_artifacts"))
        artifact_hashes = manifest.get("artifact_hashes")
        artifact_hashes = artifact_hashes if isinstance(artifact_hashes, Mapping) else {}
        output_root = str(manifest.get("output_root") or "")
        for artifact_rel in artifacts:
            if artifact_rel in seen_artifacts:
                continue
            seen_artifacts.add(artifact_rel)
            entry = {
                "artifact_path": artifact_rel,
                "artifact_hash_sha256": f"sha256:{str(artifact_hashes.get(artifact_rel) or '').replace('sha256:', '')}",
                "source_manifest_path": str(manifest_path),
                "source_manifest_hash_sha256": f"sha256:{_sha256_path(manifest_path)}",
                "source_output_root": output_root,
                "proof_role": _proof_role_for_artifact(artifact_rel),
                "section_hint": _coverage_section_hint(artifact_rel),
            }
            entries.append(entry)

    for extra_path in additional_artifacts:
        rel = extra_path.resolve().relative_to(repo_root.resolve()).as_posix()
        if rel in seen_artifacts:
            continue
        seen_artifacts.add(rel)
        entries.append(
            {
                "artifact_path": rel,
                "artifact_hash_sha256": f"sha256:{_sha256_path(extra_path)}",
                "source_manifest_path": "direct_input",
                "source_manifest_hash_sha256": "sha256:direct_input",
                "source_output_root": str(Path(rel).parts[0]) if Path(rel).parts else "",
                "proof_role": _proof_role_for_artifact(rel),
                "section_hint": _coverage_section_hint(rel),
            }
        )

    entries.sort(key=lambda item: str(item["artifact_path"]))
    return entries


def _verify_claim_surface_boundary(*, repo_root: Path, pre_coding_summary: Mapping[str, Any]) -> dict[str, Any]:
    snapshot_path = Path(str(pre_coding_summary.get("claim_surface_snapshot_path") or ""))
    if not snapshot_path.is_absolute():
        snapshot_path = (repo_root / snapshot_path).resolve()
    snapshot_payload = _load_json(snapshot_path)
    snapshot_before_any = snapshot_payload.get("snapshot")
    if not isinstance(snapshot_before_any, Mapping):
        raise ValueError("pre-coding snapshot payload missing snapshot object")
    snapshot_before = {str(key): str(value) for key, value in snapshot_before_any.items()}
    snapshot_now = guardrails.build_claim_surface_snapshot(repo_root=repo_root)
    guardrails.assert_claim_surface_unchanged(snapshot_before, snapshot_now)
    return {
        "claim_surface_snapshot_path": str(snapshot_path),
        "claim_surface_entry_count": len(snapshot_before),
        "claim_surface_unchanged": True,
    }


def _section_coverage(entries: Sequence[Mapping[str, Any]]) -> tuple[list[str], list[str], dict[str, int]]:
    artifact_paths = [str(item.get("artifact_path") or "") for item in entries]
    completed: list[str] = []
    pending: list[str] = []
    coverage_counts: dict[str, int] = {}
    for section, patterns in EXPECTED_SECTION_COVERAGE:
        count = sum(1 for artifact in artifact_paths if any(Path(artifact).name == pattern for pattern in patterns))
        coverage_counts[section] = count
        if count > 0:
            completed.append(section)
        else:
            pending.append(section)
    return completed, pending, coverage_counts


def _non_promoting_defaults_status(
    *,
    threshold_bundle: Mapping[str, Any],
    section7_summary: Mapping[str, Any],
    section8_summary: Mapping[str, Any],
    section9_summary: Mapping[str, Any],
) -> dict[str, Any]:
    defaults = threshold_bundle.get("pre_calibration_safe_defaults")
    defaults = defaults if isinstance(defaults, Mapping) else {}
    defaults_ok = all(
        str(defaults.get(key) or "") == "insufficient"
        for key in ("directionality_confirmed", "boundary_sensitive", "model_generalization_ok")
    )

    section7_status = section7_summary.get("artifact_status")
    section7_status = section7_status if isinstance(section7_status, Mapping) else {}
    section7_ok = (
        str(section7_status.get("directionality_verdict") or "insufficient") == "insufficient"
        and str(section7_status.get("spark_flow_verdict") or "insufficient") == "insufficient"
        and str(section7_status.get("pre_switch_tension_verdict") or "insufficient") == "insufficient"
    )

    sci_counts = section8_summary.get("global_sci_status_counts")
    sci_counts = sci_counts if isinstance(sci_counts, Mapping) else {}
    section8_ok = int(sci_counts.get("insufficient") or 0) > 0 and int(sci_counts.get("complete") or 0) == 0

    section9_artifact_status = section9_summary.get("artifact_status")
    section9_artifact_status = section9_artifact_status if isinstance(section9_artifact_status, Mapping) else {}
    section9_ok = (
        str(section9_artifact_status.get("conditional_rb_effect_table_status") or "insufficient") == "insufficient"
        and str(section9_artifact_status.get("model_diagnostics_status") or "insufficient") == "insufficient"
        and bool(section9_summary.get("global_monotone_rb_claim_suppressed", False))
    )

    active = bool(defaults_ok and section7_ok and section8_ok and section9_ok)
    return {
        "active": active,
        "threshold_defaults_status": dict(defaults),
        "section7_status": dict(section7_status),
        "section8_global_sci_status_counts": dict(sci_counts),
        "section9_artifact_status": dict(section9_artifact_status),
    }


def _pending_calibrated_dependencies(
    *,
    threshold_bundle: Mapping[str, Any],
    section7_summary: Mapping[str, Any],
    section8_summary: Mapping[str, Any],
    section9_summary: Mapping[str, Any],
) -> list[str]:
    blockers: set[str] = set()
    families_any = threshold_bundle.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    for key, family_any in families.items():
        if not isinstance(family_any, Mapping):
            continue
        status = str(family_any.get("calibration_status") or "")
        if status and status != "calibrated":
            blockers.add(f"threshold_family_uncalibrated:{key}:{status}")
    blockers.update(_as_list_str(section7_summary.get("track_b_blockers")))
    blockers.update(_as_list_str(section8_summary.get("track_b_blockers")))
    blockers.update(_as_list_str(section9_summary.get("track_b_blockers")))
    return sorted(blockers)


def build_section10a_artifacts(
    *,
    repo_root: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    pre_coding_summary_payload: Mapping[str, Any],
    pre_coding_summary_path: Path,
    section0_inventory_payload: Mapping[str, Any],
    section0_inventory_path: Path,
    section7_summary_payload: Mapping[str, Any],
    section7_summary_path: Path,
    section8_summary_payload: Mapping[str, Any],
    section8_summary_path: Path,
    section9_summary_payload: Mapping[str, Any],
    section9_summary_path: Path,
    manifest_paths: Sequence[Path],
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )
    threshold_values_hash_sha256 = str(threshold_bundle_payload.get("threshold_values_hash_sha256") or "")

    boundary_check = _verify_claim_surface_boundary(repo_root=repo_root, pre_coding_summary=pre_coding_summary_payload)

    additional_artifacts = [section0_inventory_path, pre_coding_summary_path]
    entries = _build_evidence_entries(
        manifest_paths=manifest_paths,
        additional_artifacts=additional_artifacts,
        repo_root=repo_root,
    )
    completed_sections, pending_sections, coverage_counts = _section_coverage(entries)
    pending_dependencies = _pending_calibrated_dependencies(
        threshold_bundle=threshold_bundle_payload,
        section7_summary=section7_summary_payload,
        section8_summary=section8_summary_payload,
        section9_summary=section9_summary_payload,
    )
    non_promoting = _non_promoting_defaults_status(
        threshold_bundle=threshold_bundle_payload,
        section7_summary=section7_summary_payload,
        section8_summary=section8_summary_payload,
        section9_summary=section9_summary_payload,
    )

    evidence_index_payload: dict[str, Any] = {
        "schema_id": EVIDENCE_INDEX_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10A interim evidence index"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "entry_count": len(entries),
        "entries": entries,
        "section_coverage_counts": coverage_counts,
        "completed_sections": completed_sections,
        "pending_sections": pending_sections,
        "inputs": {
            "manifest_paths": [str(path) for path in manifest_paths],
            "section0_inventory_path": str(section0_inventory_path),
            "pre_coding_summary_path": str(pre_coding_summary_path),
        },
    }
    evidence_index_payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(evidence_index_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "entry_count_hard_check_pass": int(evidence_index_payload["entry_count"]) == len(entries),
        "section0_hygiene_evidence_present_hard_check_pass": any(
            Path(str(item.get("artifact_path") or "")).name == "v20_output_roots_inventory.json" for item in entries
        ),
    }
    evidence_index_payload["section12_watchlist"] = {
        "pending_section_coverage": "warn" if pending_sections else "ok",
        "duplicate_artifact_entries": "ok" if len(entries) == len({str(item["artifact_path"]) for item in entries}) else "warn",
    }
    evidence_index_payload["evidence_index_hash_sha256"] = f"sha256:{_canonical_hash(evidence_index_payload)}"

    progress_report_payload: dict[str, Any] = {
        "schema_id": INTERIM_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10A interim progress report"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "completed_sections": completed_sections,
        "pending_sections": pending_sections,
        "pending_calibrated_dependencies": pending_dependencies,
        "non_promoting_defaults": non_promoting,
        "explore_boundary_verification": boundary_check,
        "global_narrative_constraints": {
            "global_monotone_rb_claim_suppressed": bool(section9_summary_payload.get("global_monotone_rb_claim_suppressed", False)),
            "policy": str(section9_summary_payload.get("global_narrative_policy") or "conditional_only_no_monotone_rb_claim"),
        },
        "inputs": {
            "threshold_bundle_path": str(threshold_bundle_path),
            "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
            "pre_coding_summary_path": str(pre_coding_summary_path),
            "pre_coding_summary_hash_sha256": f"sha256:{_sha256_path(pre_coding_summary_path)}",
            "section0_inventory_path": str(section0_inventory_path),
            "section0_inventory_hash_sha256": f"sha256:{_sha256_path(section0_inventory_path)}",
            "section7_summary_path": str(section7_summary_path),
            "section7_summary_hash_sha256": f"sha256:{_sha256_path(section7_summary_path)}",
            "section8_summary_path": str(section8_summary_path),
            "section8_summary_hash_sha256": f"sha256:{_sha256_path(section8_summary_path)}",
            "section9_summary_path": str(section9_summary_path),
            "section9_summary_hash_sha256": f"sha256:{_sha256_path(section9_summary_path)}",
        },
    }
    progress_report_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "claim_surface_unchanged_hard_check_pass": bool(boundary_check.get("claim_surface_unchanged")),
        "non_promoting_defaults_active_hard_check_pass": bool(non_promoting.get("active")),
        "global_monotone_rb_claim_suppressed_hard_check_pass": bool(
            progress_report_payload["global_narrative_constraints"]["global_monotone_rb_claim_suppressed"]
        ),
        "explore_boundary_hard_check_pass": str(progress_report_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    progress_report_payload["section12_watchlist"] = {
        "pending_calibrated_dependencies": "warn" if pending_dependencies else "ok",
        "pending_section_coverage": "warn" if pending_sections else "ok",
        "narrative_overreach": "ok"
        if bool(progress_report_payload["global_narrative_constraints"]["global_monotone_rb_claim_suppressed"])
        else "warn",
        "model_overfit_risk": str((section9_summary_payload.get("section12_watchlist") or {}).get("model_overfit_risk") or "warn"),
        "missing_noise_floor_calibration": str(
            (section9_summary_payload.get("section12_watchlist") or {}).get("missing_noise_floor_calibration") or "warn"
        ),
    }
    progress_report_payload["interim_progress_hash_sha256"] = f"sha256:{_canonical_hash(progress_report_payload)}"

    acceptance_pass = bool(
        progress_report_payload["section11_checks"]["claim_surface_unchanged_hard_check_pass"]
        and progress_report_payload["section11_checks"]["non_promoting_defaults_active_hard_check_pass"]
        and progress_report_payload["section11_checks"]["global_monotone_rb_claim_suppressed_hard_check_pass"]
        and progress_report_payload["section11_checks"]["threshold_policy_expected_id_hard_check_pass"]
    )
    interim_summary_payload: dict[str, Any] = {
        "schema_id": INTERIM_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10A interim snapshot summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "completed_section_count": len(completed_sections),
        "pending_section_count": len(pending_sections),
        "pending_calibrated_dependency_count": len(pending_dependencies),
        "interim_acceptance_10a_pass": acceptance_pass,
        "completed_sections": completed_sections,
        "pending_sections": pending_sections,
        "pending_calibrated_dependencies": pending_dependencies,
        "global_monotone_rb_claim_suppressed": bool(
            progress_report_payload["global_narrative_constraints"]["global_monotone_rb_claim_suppressed"]
        ),
        "non_promoting_defaults_active": bool(non_promoting.get("active")),
    }
    interim_summary_payload["section11_checks"] = {
        "acceptance_10a_hard_check_pass": acceptance_pass,
        "explore_boundary_hard_check_pass": str(interim_summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    interim_summary_payload["section12_watchlist"] = {
        "pending_calibrated_dependencies": "warn" if pending_dependencies else "ok",
        "pending_section_coverage": "warn" if pending_sections else "ok",
        "narrative_overreach": "ok" if interim_summary_payload["global_monotone_rb_claim_suppressed"] else "warn",
    }
    interim_summary_payload["interim_snapshot_summary_hash_sha256"] = f"sha256:{_canonical_hash(interim_summary_payload)}"

    return progress_report_payload, evidence_index_payload, interim_summary_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-interim", help="Emit Section-10A interim closeout artifacts.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--pre-coding-summary", type=Path, required=True)
    p.add_argument("--section0-inventory", type=Path, required=True)
    p.add_argument("--section7a-summary", type=Path, required=True)
    p.add_argument("--section8a-summary", type=Path, required=True)
    p.add_argument("--section9a-summary", type=Path, required=True)
    p.add_argument("--manifest", type=Path, action="append", default=[])
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-interim":
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    pre_coding_summary_path = _resolve(args.pre_coding_summary, repo_root=ROOT)
    section0_inventory_path = _resolve(args.section0_inventory, repo_root=ROOT)
    section7_summary_path = _resolve(args.section7a_summary, repo_root=ROOT)
    section8_summary_path = _resolve(args.section8a_summary, repo_root=ROOT)
    section9_summary_path = _resolve(args.section9a_summary, repo_root=ROOT)
    manifest_paths = [_resolve(path, repo_root=ROOT) for path in args.manifest]
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    pre_coding_summary_payload = _load_json(pre_coding_summary_path)
    section0_inventory_payload = _load_json(section0_inventory_path)
    section7_summary_payload = _load_json(section7_summary_path)
    section8_summary_payload = _load_json(section8_summary_path)
    section9_summary_payload = _load_json(section9_summary_path)

    progress_payload, evidence_payload, summary_payload = build_section10a_artifacts(
        repo_root=ROOT,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        pre_coding_summary_payload=pre_coding_summary_payload,
        pre_coding_summary_path=pre_coding_summary_path,
        section0_inventory_payload=section0_inventory_payload,
        section0_inventory_path=section0_inventory_path,
        section7_summary_payload=section7_summary_payload,
        section7_summary_path=section7_summary_path,
        section8_summary_payload=section8_summary_payload,
        section8_summary_path=section8_summary_path,
        section9_summary_payload=section9_summary_payload,
        section9_summary_path=section9_summary_path,
        manifest_paths=manifest_paths,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    reports = out_dir / "reports"
    progress_path = reports / "section10a_interim_progress_report_v0.json"
    evidence_path = reports / "section10a_evidence_index_v0.json"
    summary_path = reports / "section10a_interim_snapshot_summary_v0.json"
    _write_json(progress_path, progress_payload)
    _write_json(evidence_path, evidence_payload)
    _write_json(summary_path, summary_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "interim_progress_report": str(progress_path),
                    "evidence_index": str(evidence_path),
                    "interim_snapshot_summary": str(summary_path),
                },
                "completed_section_count": int(summary_payload.get("completed_section_count") or 0),
                "pending_calibrated_dependency_count": int(summary_payload.get("pending_calibrated_dependency_count") or 0),
                "interim_acceptance_10a_pass": bool(summary_payload.get("interim_acceptance_10a_pass")),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
