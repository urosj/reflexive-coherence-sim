#!/usr/bin/env python3
"""Paper-21 Section-9 split-certification feasibility report (scoping only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section9_split_certification_feasibility_v1"
POLICY_ID = "v21_section9_split_certification_feasibility_gate_v1"
SECTION8_SEAL_SCHEMA_ID = "v21_section8_seal_v1"
SECTION9_SCOPE_SCHEMA_ID = "v21_section9_levelc_bridge_scope_v1"
BRIDGE_POLICY_SCHEMA_ID = "v21_level_c_bridge_min_evidence_v1"
REQUIRED_EVIDENCE_FAMILIES = {
    "formal_split_certification_logic_specified",
    "multi_packet_reproducibility_with_locked_thresholds",
    "topology_or_basin_count_transition_witness",
    "critical_point_or_equivalent_structural_witness",
    "independent_falsification_and_negative_controls",
}
OUT_ROOT_RE = re.compile(r"^outputs/S\d+/v21-levelc-bridge-[a-z0-9-]+$")
SPLIT_CERT_LOGIC_TOKENS = (
    "split_certification_logic",
    "formal_split_certification",
    "level_c_split_certification",
    "basin_birth_certification",
)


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
    sim_source_text: str,
    sim_source_path: Path,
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

    required_families = bridge_policy_payload.get("required_evidence_families") or []
    required_family_set = {str(x) for x in required_families} if isinstance(required_families, list) else set()
    prerequisites_complete = required_family_set == REQUIRED_EVIDENCE_FAMILIES

    non_goals = [str(x) for x in (bridge_policy_payload.get("non_goals") or []) if isinstance(x, str)]
    prerequisites_not_substitutes = any("Does not certify Level-C by itself." in row for row in non_goals)

    source_lower = str(sim_source_text or "").lower()
    split_certification_logic_present = any(tok in source_lower for tok in SPLIT_CERT_LOGIC_TOKENS)
    proxy_semantics_lock_present = (
        'SPARK_SEMANTICS = "proxy_instability"' in sim_source_text
        and 'SPLIT_SEMANTICS = "none"' in sim_source_text
    )

    blockers: list[str] = []
    if not split_certification_logic_present:
        blockers.append("explicit_split_certification_logic_not_implemented")
    if not proxy_semantics_lock_present:
        blockers.append("spark_proxy_semantics_lock_not_explicit_in_source")
    if not prerequisites_complete:
        blockers.append("bridge_prerequisite_family_set_incomplete")

    if split_certification_logic_present and prerequisites_complete:
        feasibility_verdict = "conditionally_feasible_with_new_validation_wave"
    else:
        feasibility_verdict = "not_feasible_without_new_certification_layer"

    hard_checks = {
        "section8_seal_precondition_hard_check_pass": section8_precondition_ok,
        "section9_scope_precondition_hard_check_pass": section9_scope_ok,
        "bridge_policy_schema_hard_check_pass": bridge_policy_ok,
        "bridge_prerequisites_complete_hard_check_pass": prerequisites_complete,
        "bridge_prerequisites_not_substitutes_hard_check_pass": prerequisites_not_substitutes,
        "output_root_separation_hard_check_pass": output_root_separation_ok,
        "feasibility_verdict_emitted_hard_check_pass": bool(feasibility_verdict),
        "feasibility_honesty_hard_check_pass": bool(
            (feasibility_verdict == "not_feasible_without_new_certification_layer" and len(blockers) >= 1)
            or (feasibility_verdict == "conditionally_feasible_with_new_validation_wave")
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
            "section": "section9_split_certification_feasibility_scoping",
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
            "sim_source_path": str(sim_source_path),
            "sim_source_hash_sha256": f"sha256:{_sha256_path(sim_source_path)}",
            "output_root": out_rel,
        },
        "summary": {
            "section8_open_item_count": s8_open_count,
            "required_evidence_family_count": len(required_family_set),
            "feasibility_verdict": feasibility_verdict,
            "prerequisites_are_minimum_bridge_scoping_prerequisites_not_levelc_proof": True,
            "split_certification_logic_present_in_source": split_certification_logic_present,
            "proxy_semantics_lock_present_in_source": proxy_semantics_lock_present,
            "blockers": blockers,
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 Section-9 Split-Certification Feasibility",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        f"- feasibility_verdict: `{summary.get('feasibility_verdict')}`",
        "",
        "## Summary",
        f"- section8_open_item_count: `{summary.get('section8_open_item_count')}`",
        f"- required_evidence_family_count: `{summary.get('required_evidence_family_count')}`",
        (
            "- prerequisites_are_minimum_bridge_scoping_prerequisites_not_levelc_proof: "
            f"`{summary.get('prerequisites_are_minimum_bridge_scoping_prerequisites_not_levelc_proof')}`"
        ),
        f"- split_certification_logic_present_in_source: `{summary.get('split_certification_logic_present_in_source')}`",
        f"- proxy_semantics_lock_present_in_source: `{summary.get('proxy_semantics_lock_present_in_source')}`",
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
            "- Section-9 bridge-scoping only; this report does not certify Level-C split claims.",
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
    p = sub.add_parser("build-report", help="Build Section-9 split-certification feasibility report.")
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
        "--sim-source",
        type=Path,
        default=Path("simulations/active/simulation-v21-cuda.py"),
    )
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        repo_root=repo_root,
        section8_seal_payload=_load_json(_resolve(args.section8_seal_report, repo_root=repo_root)),
        section8_seal_report_path=_resolve(args.section8_seal_report, repo_root=repo_root),
        section9_scope_payload=_load_json(_resolve(args.section9_scope_report, repo_root=repo_root)),
        section9_scope_report_path=_resolve(args.section9_scope_report, repo_root=repo_root),
        bridge_policy_payload=_load_json(_resolve(args.bridge_policy, repo_root=repo_root)),
        bridge_policy_path=_resolve(args.bridge_policy, repo_root=repo_root),
        sim_source_text=_resolve(args.sim_source, repo_root=repo_root).read_text(encoding="utf-8"),
        sim_source_path=_resolve(args.sim_source, repo_root=repo_root),
        out_dir=out_dir,
    )
    _write_json(out_dir / "reports" / "v21_section9_split_certification_feasibility_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section9_split_certification_feasibility_v1.md", _build_markdown(payload))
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
