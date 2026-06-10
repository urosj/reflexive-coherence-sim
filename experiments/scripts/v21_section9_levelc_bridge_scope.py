#!/usr/bin/env python3
"""Paper-21 Section-9 Level-C bridge scope report (scoping only)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section9_levelc_bridge_scope_v1"
POLICY_ID = "v21_section9_levelc_bridge_scope_gate_v1"
BRIDGE_POLICY_SCHEMA_ID = "v21_level_c_bridge_min_evidence_v1"
REQUIRED_EVIDENCE_FAMILIES = {
    "formal_split_certification_logic_specified",
    "multi_packet_reproducibility_with_locked_thresholds",
    "topology_or_basin_count_transition_witness",
    "critical_point_or_equivalent_structural_witness",
    "independent_falsification_and_negative_controls",
}


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_report(*, bridge_policy_payload: Mapping[str, Any], bridge_policy_path: Path) -> dict[str, Any]:
    families = bridge_policy_payload.get("required_evidence_families") or []
    families_set = {str(x) for x in families} if isinstance(families, list) else set()
    hard_checks = {
        "bridge_policy_schema_hard_check_pass": str(bridge_policy_payload.get("schema_id") or "") == BRIDGE_POLICY_SCHEMA_ID,
        "bridge_policy_scoping_status_hard_check_pass": (
            str(bridge_policy_payload.get("status") or "") == "scoping_only_not_claim_capable"
        ),
        "bridge_policy_non_promotion_hard_check_pass": bool(
            bool(((bridge_policy_payload.get("scope") or {}).get("non_promotion"))) is True
        ),
        "required_evidence_families_complete_hard_check_pass": families_set == REQUIRED_EVIDENCE_FAMILIES,
        "minimum_packet_count_positive_hard_check_pass": int(bridge_policy_payload.get("minimum_packet_count") or 0) >= 3,
        "minimum_seed_count_positive_hard_check_pass": int(bridge_policy_payload.get("minimum_seed_count") or 0) >= 3,
        "bridge_output_separation_pattern_hard_check_pass": (
            str(bridge_policy_payload.get("required_output_root_pattern") or "") == "outputs/S*/v21-levelc-bridge-*"
        ),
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
            "section": "section9_levelc_bridge_scoping",
        },
        "interpretation_scope": {
            "level": "C",
            "target": 1,
            "scope": "bridge_scoping_only",
            "non_promotion": True,
        },
        "inputs": {
            "bridge_policy_path": str(bridge_policy_path),
            "bridge_policy_hash_sha256": f"sha256:{_sha256_path(bridge_policy_path)}",
        },
        "summary": {
            "required_evidence_family_count": len(families_set),
            "required_output_root_pattern": str(bridge_policy_payload.get("required_output_root_pattern") or ""),
            "forbidden_output_root_patterns": list(bridge_policy_payload.get("forbidden_output_root_patterns") or []),
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 Section-9 Level-C Bridge Scope",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- required_evidence_family_count: `{summary.get('required_evidence_family_count')}`",
        f"- required_output_root_pattern: `{summary.get('required_output_root_pattern')}`",
        f"- forbidden_output_root_patterns: `{summary.get('forbidden_output_root_patterns')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-9 scoping only; no claim-lane activation or Level-C certification is performed.",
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
    p = sub.add_parser("build-report", help="Build Section-9 bridge scope report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument(
        "--bridge-policy",
        type=Path,
        default=Path("experiments/policies/v21/level_c_bridge/level_c_bridge_min_evidence_v1.json"),
    )
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    bridge_policy_path = _resolve(args.bridge_policy, repo_root=repo_root)
    payload = build_report(
        bridge_policy_payload=_load_json(bridge_policy_path),
        bridge_policy_path=bridge_policy_path,
    )
    _write_json(out_dir / "reports" / "v21_section9_levelc_bridge_scope_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section9_levelc_bridge_scope_v1.md", _build_markdown(payload))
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
