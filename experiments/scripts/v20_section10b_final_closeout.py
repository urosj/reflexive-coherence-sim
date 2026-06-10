#!/usr/bin/env python3
"""Paper-20 Section-10B: final closeout package (Track-B)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v5"

CLOSURE_REPORT_SCHEMA_ID = "section10b_closure_report_v1"
EVIDENCE_INDEX_SCHEMA_ID = "section10b_evidence_index_v1"
AC_MATRIX_SNAPSHOT_SCHEMA_ID = "section10b_ac_matrix_snapshot_v1"
FINAL_SUMMARY_SCHEMA_ID = "section10b_final_snapshot_summary_v1"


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


def _build_evidence_entries(
    *,
    manifest_paths: Sequence[Path],
    additional_artifacts: Sequence[Path],
    repo_root: Path,
) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()

    for manifest_path in manifest_paths:
        manifest = _load_json(manifest_path)
        artifacts = _as_list_str(manifest.get("declared_artifacts"))
        hashes_any = manifest.get("artifact_hashes")
        artifact_hashes = hashes_any if isinstance(hashes_any, Mapping) else {}
        output_root = str(manifest.get("output_root") or "")
        for artifact_rel in artifacts:
            if artifact_rel in seen:
                continue
            seen.add(artifact_rel)
            entries.append(
                {
                    "artifact_path": artifact_rel,
                    "artifact_hash_sha256": f"sha256:{str(artifact_hashes.get(artifact_rel) or '').replace('sha256:', '')}",
                    "source_manifest_path": str(manifest_path),
                    "source_manifest_hash_sha256": f"sha256:{_sha256_path(manifest_path)}",
                    "source_output_root": output_root,
                }
            )

    for extra_path in additional_artifacts:
        rel = extra_path.resolve().relative_to(repo_root.resolve()).as_posix()
        if rel in seen:
            continue
        seen.add(rel)
        entries.append(
            {
                "artifact_path": rel,
                "artifact_hash_sha256": f"sha256:{_sha256_path(extra_path)}",
                "source_manifest_path": "direct_input",
                "source_manifest_hash_sha256": "sha256:direct_input",
                "source_output_root": str(Path(rel).parts[0]) if Path(rel).parts else "",
            }
        )

    entries.sort(key=lambda item: str(item["artifact_path"]))
    return entries


def _paths_explore_only(entries: Sequence[Mapping[str, Any]]) -> bool:
    for item in entries:
        path = str(item.get("artifact_path") or "")
        if not path.startswith("outputs/v20-"):
            return False
    return True


def _parse_ac_matrix_rows(ac_matrix_path: Path) -> list[dict[str, str]]:
    text = ac_matrix_path.read_text(encoding="utf-8")
    rows: list[dict[str, str]] = []
    for line in text.splitlines():
        if not line.lstrip().startswith("| AC-"):
            continue
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) < 6:
            continue
        ac_id = parts[0]
        criterion = parts[1]
        status = parts[5].upper()
        if not re.match(r"^AC-\d+$", ac_id):
            continue
        rows.append({"ac_id": ac_id, "criterion": criterion, "status": status})
    rows.sort(key=lambda item: int(item["ac_id"].split("-")[1]))
    return rows


def _ac_status_counts(rows: Sequence[Mapping[str, str]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        status = str(row.get("status") or "").upper()
        counts[status] = counts.get(status, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: item[0]))


def _extract_policy(payload: Mapping[str, Any]) -> str:
    return str(payload.get("threshold_policy_id") or "")


def build_section10b_artifacts(
    *,
    repo_root: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    pre_coding_summary_payload: Mapping[str, Any],
    pre_coding_summary_path: Path,
    section0_inventory_path: Path,
    section7_summary_payload: Mapping[str, Any],
    section7_summary_path: Path,
    section8_summary_payload: Mapping[str, Any],
    section8_summary_path: Path,
    section9a_summary_payload: Mapping[str, Any],
    section9a_summary_path: Path,
    section9b_summary_payload: Mapping[str, Any],
    section9b_summary_path: Path,
    ac_matrix_path: Path,
    manifest_paths: Sequence[Path],
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )
    threshold_values_hash_sha256 = str(threshold_bundle_payload.get("threshold_values_hash_sha256") or "")

    section_policy_ids = {
        "section7": _extract_policy(section7_summary_payload),
        "section8": _extract_policy(section8_summary_payload),
        "section9a": _extract_policy(section9a_summary_payload),
        "section9b": _extract_policy(section9b_summary_payload),
    }
    policy_alignment = {
        key: (value == "" or value == threshold_policy_id)
        for key, value in section_policy_ids.items()
    }

    boundary_check = _verify_claim_surface_boundary(repo_root=repo_root, pre_coding_summary=pre_coding_summary_payload)

    entries = _build_evidence_entries(
        manifest_paths=manifest_paths,
        additional_artifacts=[section0_inventory_path, pre_coding_summary_path, section7_summary_path, section8_summary_path, section9a_summary_path, section9b_summary_path],
        repo_root=repo_root,
    )

    ac_rows = _parse_ac_matrix_rows(ac_matrix_path)
    ac_counts = _ac_status_counts(ac_rows)
    pass_rows = [dict(row) for row in ac_rows if str(row["status"]) == "PASS"]
    deferred_rows = [dict(row) for row in ac_rows if str(row["status"]) == "DEFERRED"]
    pending_rows = [dict(row) for row in ac_rows if str(row["status"]) in {"PENDING", "FAIL", "N/A"}]

    global_monotone_suppressed = bool(section9a_summary_payload.get("global_monotone_rb_claim_suppressed", False))
    explore_only_paths_ok = _paths_explore_only(entries)
    policy_alignment_ok = all(bool(value) for value in policy_alignment.values())

    closure_acceptance = bool(
        boundary_check.get("claim_surface_unchanged")
        and policy_alignment_ok
        and global_monotone_suppressed
        and explore_only_paths_ok
        and len(pending_rows) == 0
        and len(entries) > 0
        and len(ac_rows) > 0
    )

    closure_report_payload: dict[str, Any] = {
        "schema_id": CLOSURE_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10B final closure report"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "validated_strongly": {
            "pass_count": len(pass_rows),
            "ac_ids": [str(row["ac_id"]) for row in pass_rows],
        },
        "deferred_criteria": deferred_rows,
        "remaining_open_criteria": pending_rows,
        "out_of_scope_claims": [
            "No claim-lane mutation (claim defaults/policies/bundles remain sealed).",
            "No global monotone RB claim (conditional evidence only).",
            "No spatial-basin assertion without spatial evidence payload.",
            "No orthogonal perturb-family claim while gradient surfaces are unavailable.",
        ],
        "final_explore_boundary_verification": boundary_check,
        "policy_alignment": {
            "threshold_policy_id": threshold_policy_id,
            "section_policy_ids": section_policy_ids,
            "alignment": policy_alignment,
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
            "section9a_summary_path": str(section9a_summary_path),
            "section9a_summary_hash_sha256": f"sha256:{_sha256_path(section9a_summary_path)}",
            "section9b_summary_path": str(section9b_summary_path),
            "section9b_summary_hash_sha256": f"sha256:{_sha256_path(section9b_summary_path)}",
            "ac_matrix_path": str(ac_matrix_path),
            "ac_matrix_hash_sha256": f"sha256:{_sha256_path(ac_matrix_path)}",
            "manifest_paths": [str(path) for path in manifest_paths],
        },
    }
    closure_report_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "claim_surface_unchanged_hard_check_pass": bool(boundary_check.get("claim_surface_unchanged")),
        "evidence_index_nonempty_hard_check_pass": len(entries) > 0,
        "evidence_paths_explore_root_hard_check_pass": bool(explore_only_paths_ok),
        "ac_matrix_loaded_hard_check_pass": len(ac_rows) > 0,
        "ac_matrix_pending_count_hard_check_pass": len(pending_rows) == 0,
        "global_monotone_rb_claim_suppressed_hard_check_pass": bool(global_monotone_suppressed),
        "policy_alignment_hard_check_pass": bool(policy_alignment_ok),
        "final_acceptance_10b_hard_check_pass": bool(closure_acceptance),
        "explore_boundary_hard_check_pass": str(closure_report_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    closure_report_payload["section12_watchlist"] = {
        "deferred_acceptance_criteria": "warn" if deferred_rows else "ok",
        "pending_acceptance_criteria": "warn" if pending_rows else "ok",
        "policy_mismatch": "warn" if not policy_alignment_ok else "ok",
        "narrative_overreach": "ok" if global_monotone_suppressed else "warn",
    }
    closure_report_payload["closure_report_hash_sha256"] = f"sha256:{_canonical_hash(closure_report_payload)}"

    evidence_index_payload: dict[str, Any] = {
        "schema_id": EVIDENCE_INDEX_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10B final evidence index"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "entry_count": len(entries),
        "entries": entries,
        "inputs": {
            "manifest_paths": [str(path) for path in manifest_paths],
            "additional_artifacts": [
                str(section0_inventory_path),
                str(pre_coding_summary_path),
                str(section7_summary_path),
                str(section8_summary_path),
                str(section9a_summary_path),
                str(section9b_summary_path),
            ],
        },
    }
    evidence_index_payload["section11_checks"] = {
        "entry_count_hard_check_pass": int(evidence_index_payload["entry_count"]) == len(entries),
        "no_duplicate_entry_paths_hard_check_pass": len(entries) == len({str(item["artifact_path"]) for item in entries}),
        "explore_paths_only_hard_check_pass": bool(explore_only_paths_ok),
        "explore_boundary_hard_check_pass": str(evidence_index_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    evidence_index_payload["section12_watchlist"] = {
        "duplicate_artifact_entries": "ok"
        if evidence_index_payload["section11_checks"]["no_duplicate_entry_paths_hard_check_pass"]
        else "warn",
        "non_explore_paths_detected": "warn" if not explore_only_paths_ok else "ok",
    }
    evidence_index_payload["evidence_index_hash_sha256"] = f"sha256:{_canonical_hash(evidence_index_payload)}"

    ac_matrix_payload: dict[str, Any] = {
        "schema_id": AC_MATRIX_SNAPSHOT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10B AC matrix snapshot"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "ac_matrix_path": str(ac_matrix_path),
        "ac_matrix_hash_sha256": f"sha256:{_sha256_path(ac_matrix_path)}",
        "status_counts": ac_counts,
        "pass_ac_ids": [str(row["ac_id"]) for row in pass_rows],
        "deferred_ac_ids": [str(row["ac_id"]) for row in deferred_rows],
        "pending_ac_ids": [str(row["ac_id"]) for row in pending_rows],
        "rows": ac_rows,
    }
    ac_matrix_payload["section11_checks"] = {
        "ac_rows_present_hard_check_pass": len(ac_rows) > 0,
        "pending_count_hard_check_pass": len(pending_rows) == 0,
        "explore_boundary_hard_check_pass": str(ac_matrix_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    ac_matrix_payload["section12_watchlist"] = {
        "deferred_acceptance_criteria": "warn" if deferred_rows else "ok",
        "pending_acceptance_criteria": "warn" if pending_rows else "ok",
    }
    ac_matrix_payload["ac_matrix_snapshot_hash_sha256"] = f"sha256:{_canonical_hash(ac_matrix_payload)}"

    summary_payload: dict[str, Any] = {
        "schema_id": FINAL_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-10B final snapshot summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash_sha256,
        "final_acceptance_10b_pass": closure_acceptance,
        "ac_status_counts": ac_counts,
        "pending_acceptance_criteria_count": len(pending_rows),
        "deferred_acceptance_criteria_count": len(deferred_rows),
        "global_monotone_rb_claim_suppressed": bool(global_monotone_suppressed),
    }
    summary_payload["section11_checks"] = {
        "final_acceptance_10b_hard_check_pass": bool(closure_acceptance),
        "claim_surface_unchanged_hard_check_pass": bool(boundary_check.get("claim_surface_unchanged")),
        "ac_matrix_pending_count_hard_check_pass": len(pending_rows) == 0,
        "explore_boundary_hard_check_pass": str(summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    summary_payload["section12_watchlist"] = {
        "deferred_acceptance_criteria": "warn" if deferred_rows else "ok",
        "pending_acceptance_criteria": "warn" if pending_rows else "ok",
        "narrative_overreach": "ok" if global_monotone_suppressed else "warn",
    }
    summary_payload["final_snapshot_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"

    return closure_report_payload, evidence_index_payload, ac_matrix_payload, summary_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-final", help="Emit Section-10B final closeout artifacts.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--pre-coding-summary", type=Path, required=True)
    p.add_argument("--section0-inventory", type=Path, required=True)
    p.add_argument("--section7b-summary", type=Path, required=True)
    p.add_argument("--section8b-summary", type=Path, required=True)
    p.add_argument("--section9a-summary", type=Path, required=True)
    p.add_argument("--section9b-summary", type=Path, required=True)
    p.add_argument("--ac-matrix-path", type=Path, required=True)
    p.add_argument("--manifest", type=Path, action="append", default=[])
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-final":
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    pre_coding_summary_path = _resolve(args.pre_coding_summary, repo_root=ROOT)
    section0_inventory_path = _resolve(args.section0_inventory, repo_root=ROOT)
    section7_summary_path = _resolve(args.section7b_summary, repo_root=ROOT)
    section8_summary_path = _resolve(args.section8b_summary, repo_root=ROOT)
    section9a_summary_path = _resolve(args.section9a_summary, repo_root=ROOT)
    section9b_summary_path = _resolve(args.section9b_summary, repo_root=ROOT)
    ac_matrix_path = _resolve(args.ac_matrix_path, repo_root=ROOT)
    manifest_paths = [_resolve(path, repo_root=ROOT) for path in args.manifest]
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    pre_coding_summary_payload = _load_json(pre_coding_summary_path)
    section7_summary_payload = _load_json(section7_summary_path)
    section8_summary_payload = _load_json(section8_summary_path)
    section9a_summary_payload = _load_json(section9a_summary_path)
    section9b_summary_payload = _load_json(section9b_summary_path)

    closure_payload, evidence_payload, ac_payload, summary_payload = build_section10b_artifacts(
        repo_root=ROOT,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        pre_coding_summary_payload=pre_coding_summary_payload,
        pre_coding_summary_path=pre_coding_summary_path,
        section0_inventory_path=section0_inventory_path,
        section7_summary_payload=section7_summary_payload,
        section7_summary_path=section7_summary_path,
        section8_summary_payload=section8_summary_payload,
        section8_summary_path=section8_summary_path,
        section9a_summary_payload=section9a_summary_payload,
        section9a_summary_path=section9a_summary_path,
        section9b_summary_payload=section9b_summary_payload,
        section9b_summary_path=section9b_summary_path,
        ac_matrix_path=ac_matrix_path,
        manifest_paths=manifest_paths,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    reports = out_dir / "reports"
    closure_path = reports / "section10b_closure_report_v1.json"
    evidence_path = reports / "section10b_evidence_index_v1.json"
    ac_path = reports / "section10b_ac_matrix_snapshot_v1.json"
    summary_path = reports / "section10b_final_snapshot_summary_v1.json"
    _write_json(closure_path, closure_payload)
    _write_json(evidence_path, evidence_payload)
    _write_json(ac_path, ac_payload)
    _write_json(summary_path, summary_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "closure_report": str(closure_path),
                    "evidence_index": str(evidence_path),
                    "ac_matrix_snapshot": str(ac_path),
                    "final_summary": str(summary_path),
                },
                "final_acceptance_10b_pass": bool(summary_payload.get("final_acceptance_10b_pass")),
                "pending_acceptance_criteria_count": int(summary_payload.get("pending_acceptance_criteria_count") or 0),
                "deferred_acceptance_criteria_count": int(summary_payload.get("deferred_acceptance_criteria_count") or 0),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

