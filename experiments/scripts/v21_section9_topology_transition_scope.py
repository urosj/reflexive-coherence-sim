#!/usr/bin/env python3
"""Paper-21 Section-9 topology-transition diagnostics scope report (scoping only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section9_topology_transition_scope_v1"
POLICY_ID = "v21_section9_topology_transition_scope_gate_v1"
SECTION8_SEAL_SCHEMA_ID = "v21_section8_seal_v1"
SECTION9_SCOPE_SCHEMA_ID = "v21_section9_levelc_bridge_scope_v1"
BRIDGE_POLICY_SCHEMA_ID = "v21_level_c_bridge_min_evidence_v1"
TOPOLOGY_POLICY_SCHEMA_ID = "v21_level_c_bridge_topology_transition_scope_v1"
REQUIRED_BRIDGE_FAMILY = "topology_or_basin_count_transition_witness"
REQUIRED_POLICY_NON_GOALS = {
    "Does not certify Level-C by itself.",
    "Does not assert formal basin birth counts.",
    "Does not upgrade Level-B verdict semantics.",
}
VERSIONING_CONTRACT_KEYS = {
    "schema_versioning_required",
    "policy_id_bump_on_semantic_change",
    "field_rename_requires_schema_bump",
}
OUT_ROOT_RE = re.compile(r"^outputs/S\d+/v21-levelc-bridge-[a-z0-9-]+$")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _as_rel(path: Path, *, repo_root: Path) -> str:
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def build_report(
    *,
    repo_root: Path,
    section8_seal_payload: Mapping[str, Any],
    section8_seal_report_path: Path,
    section9_scope_payload: Mapping[str, Any],
    section9_scope_report_path: Path,
    bridge_policy_payload: Mapping[str, Any],
    bridge_policy_path: Path,
    topology_policy_payload: Mapping[str, Any],
    topology_policy_path: Path,
    out_dir: Path,
) -> dict[str, Any]:
    out_rel = _as_rel(out_dir, repo_root=repo_root)
    output_root_separation_ok = bool(OUT_ROOT_RE.match(out_rel))

    s8_open_count = int(((section8_seal_payload.get("checklist") or {}).get("section8_open_item_count") or 0))
    section8_precondition_ok = bool(
        str(section8_seal_payload.get("schema_id") or "") == SECTION8_SEAL_SCHEMA_ID
        and bool((section8_seal_payload.get("hard_checks") or {}).get("all_pass"))
        and s8_open_count == 0
    )
    section9_scope_ok = bool(
        str(section9_scope_payload.get("schema_id") or "") == SECTION9_SCOPE_SCHEMA_ID
        and bool((section9_scope_payload.get("hard_checks") or {}).get("all_pass"))
    )

    bridge_policy_ok = bool(
        str(bridge_policy_payload.get("schema_id") or "") == BRIDGE_POLICY_SCHEMA_ID
        and str(bridge_policy_payload.get("status") or "") == "scoping_only_not_claim_capable"
    )
    bridge_families = bridge_policy_payload.get("required_evidence_families") or []
    bridge_family_list = [str(x) for x in bridge_families if isinstance(x, str)] if isinstance(bridge_families, list) else []
    bridge_topology_family_present = REQUIRED_BRIDGE_FAMILY in set(bridge_family_list)
    bridge_non_goals = [str(x) for x in (bridge_policy_payload.get("non_goals") or []) if isinstance(x, str)]
    bridge_prerequisites_not_substitutes = any("Does not certify Level-C by itself." in row for row in bridge_non_goals)

    topology_policy_ok = bool(
        str(topology_policy_payload.get("schema_id") or "") == TOPOLOGY_POLICY_SCHEMA_ID
        and str(topology_policy_payload.get("policy_id") or "") == TOPOLOGY_POLICY_SCHEMA_ID
        and str(topology_policy_payload.get("status") or "") == "scoping_only_not_claim_capable"
    )
    topology_scope = topology_policy_payload.get("scope") or {}
    topology_scope_guard_ok = bool(
        isinstance(topology_scope, Mapping)
        and bool(topology_scope.get("bridge_scoping_only")) is True
        and bool(topology_scope.get("non_promotion")) is True
    )
    topology_family_match = str(topology_policy_payload.get("diagnostic_family_id") or "") == REQUIRED_BRIDGE_FAMILY

    allowed_proxy_surfaces_raw = topology_policy_payload.get("allowed_proxy_surfaces") or []
    allowed_proxy_surfaces = (
        [str(x) for x in allowed_proxy_surfaces_raw if isinstance(x, str)]
        if isinstance(allowed_proxy_surfaces_raw, list)
        else []
    )
    topology_proxy_surface_count_ok = len(allowed_proxy_surfaces) >= 3
    topology_proxy_surface_names_ok = all("proxy" in row.lower() for row in allowed_proxy_surfaces)

    required_report_metadata_fields_raw = topology_policy_payload.get("required_report_metadata_fields") or []
    required_report_metadata_fields = (
        [str(x) for x in required_report_metadata_fields_raw if isinstance(x, str)]
        if isinstance(required_report_metadata_fields_raw, list)
        else []
    )
    topology_required_metadata_ok = len(required_report_metadata_fields) >= 4

    versioning_contract = topology_policy_payload.get("versioning_contract") or {}
    versioning_contract_ok = bool(
        isinstance(versioning_contract, Mapping)
        and VERSIONING_CONTRACT_KEYS.issubset(set(versioning_contract.keys()))
        and all(bool(versioning_contract.get(k)) for k in VERSIONING_CONTRACT_KEYS)
    )

    non_goals = [str(x) for x in (topology_policy_payload.get("non_goals") or []) if isinstance(x, str)]
    topology_non_goals_ok = REQUIRED_POLICY_NON_GOALS.issubset(set(non_goals))

    required_output_root_pattern_ok = (
        str(topology_policy_payload.get("required_output_root_pattern") or "") == "outputs/S*/v21-levelc-bridge-*"
    )

    blockers: list[str] = []
    if not topology_policy_ok:
        blockers.append("topology_policy_schema_or_status_invalid")
    if not topology_scope_guard_ok:
        blockers.append("topology_scope_guard_missing")
    if not topology_family_match:
        blockers.append("topology_policy_family_mismatch")
    if not topology_proxy_surface_names_ok:
        blockers.append("topology_surfaces_must_remain_proxy_named")
    if not topology_non_goals_ok:
        blockers.append("topology_non_goals_incomplete")
    if not versioning_contract_ok:
        blockers.append("topology_versioning_contract_incomplete")

    topology_scoping_ready = len(blockers) == 0

    hard_checks = {
        "section8_seal_precondition_hard_check_pass": section8_precondition_ok,
        "section9_scope_precondition_hard_check_pass": section9_scope_ok,
        "bridge_policy_schema_hard_check_pass": bridge_policy_ok,
        "bridge_topology_family_present_hard_check_pass": bridge_topology_family_present,
        "bridge_prerequisites_not_substitutes_hard_check_pass": bridge_prerequisites_not_substitutes,
        "topology_policy_schema_hard_check_pass": topology_policy_ok,
        "topology_scope_guard_hard_check_pass": topology_scope_guard_ok,
        "topology_family_match_hard_check_pass": topology_family_match,
        "topology_proxy_surface_count_hard_check_pass": topology_proxy_surface_count_ok,
        "topology_proxy_surface_names_hard_check_pass": topology_proxy_surface_names_ok,
        "topology_required_metadata_hard_check_pass": topology_required_metadata_ok,
        "topology_non_goals_hard_check_pass": topology_non_goals_ok,
        "topology_versioning_contract_hard_check_pass": versioning_contract_ok,
        "topology_required_output_root_pattern_hard_check_pass": required_output_root_pattern_ok,
        "output_root_separation_hard_check_pass": output_root_separation_ok,
        "topology_scoping_ready_hard_check_pass": topology_scoping_ready,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "section9_topology_transition_scoping",
        },
        "interpretation_scope": {
            "level": "C",
            "target": 1,
            "scope": "bridge_scoping_only",
            "non_promotion": True,
        },
        "inputs": {
            "section8_seal_report_path": str(section8_seal_report_path),
            "section8_seal_report_hash_sha256": f"sha256:{_sha256_path(section8_seal_report_path)}",
            "section9_scope_report_path": str(section9_scope_report_path),
            "section9_scope_report_hash_sha256": f"sha256:{_sha256_path(section9_scope_report_path)}",
            "bridge_policy_path": str(bridge_policy_path),
            "bridge_policy_hash_sha256": f"sha256:{_sha256_path(bridge_policy_path)}",
            "topology_policy_path": str(topology_policy_path),
            "topology_policy_hash_sha256": f"sha256:{_sha256_path(topology_policy_path)}",
            "output_root": out_rel,
        },
        "summary": {
            "required_evidence_families_are_minimum_bridge_scoping_prerequisites_not_levelc_proof": True,
            "topology_proxy_surface_count": len(allowed_proxy_surfaces),
            "topology_required_report_metadata_field_count": len(required_report_metadata_fields),
            "topology_scoping_ready": topology_scoping_ready,
            "topology_scoping_policy_non_promotion": True,
            "topology_scoping_policy_bridge_only": True,
            "blockers": blockers,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 Section-9 Topology Transition Scope",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        (
            "- required_evidence_families_are_minimum_bridge_scoping_prerequisites_not_levelc_proof: "
            f"`{summary.get('required_evidence_families_are_minimum_bridge_scoping_prerequisites_not_levelc_proof')}`"
        ),
        f"- topology_proxy_surface_count: `{summary.get('topology_proxy_surface_count')}`",
        (
            "- topology_required_report_metadata_field_count: "
            f"`{summary.get('topology_required_report_metadata_field_count')}`"
        ),
        f"- topology_scoping_ready: `{summary.get('topology_scoping_ready')}`",
        f"- blockers: `{summary.get('blockers')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-9 bridge-scoping only; this report does not certify Level-C split or basin-birth claims.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-9 topology-transition scope report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument(
        "--section8-seal-report",
        type=Path,
        default=Path("outputs/S25/v21-section8-seal-2026-03-09-r1/reports/v21_section8_seal_v1.json"),
    )
    p.add_argument(
        "--section9-scope-report",
        type=Path,
        default=Path("outputs/S25/v21-section9-levelc-bridge-scope-2026-03-09-r1/reports/v21_section9_levelc_bridge_scope_v1.json"),
    )
    p.add_argument(
        "--bridge-policy",
        type=Path,
        default=Path("experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json"),
    )
    p.add_argument(
        "--topology-policy",
        type=Path,
        default=Path("experiments/policies/v21/level_c_bridge/level_c_bridge_topology_transition_scope_v1.json"),
    )
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    section8_seal_report_path = _resolve(args.section8_seal_report, repo_root=repo_root)
    section9_scope_report_path = _resolve(args.section9_scope_report, repo_root=repo_root)
    bridge_policy_path = _resolve(args.bridge_policy, repo_root=repo_root)
    topology_policy_path = _resolve(args.topology_policy, repo_root=repo_root)
    payload = build_report(
        repo_root=repo_root,
        section8_seal_payload=_load_json(section8_seal_report_path),
        section8_seal_report_path=section8_seal_report_path,
        section9_scope_payload=_load_json(section9_scope_report_path),
        section9_scope_report_path=section9_scope_report_path,
        bridge_policy_payload=_load_json(bridge_policy_path),
        bridge_policy_path=bridge_policy_path,
        topology_policy_payload=_load_json(topology_policy_path),
        topology_policy_path=topology_policy_path,
        out_dir=out_dir,
    )
    _write_json(out_dir / "reports" / "v21_section9_topology_transition_scope_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section9_topology_transition_scope_v1.md", _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "out_dir": str(out_dir),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
