#!/usr/bin/env python3
"""Paper-21 Section-8 closure seal report."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section8_seal_v1"
POLICY_ID = "v21_section8_seal_gate_v1"
SECTION8_GATE_SCHEMA_ID = "v21_section8_claim_lane_boundary_v1"
CLAIM_TEMPLATE_INDEX_SCHEMA_ID = "v21_claim_lane_template_index_v1"
REQUIRED_TEMPLATE_KEYS = {
    "policy_ids",
    "threshold_bundle",
    "calibration_bundle",
    "lineage_freeze",
    "nightly_golden_mapping",
    "campaign_validation_path",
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


def _parse_section8_open_items(checklist_path: Path) -> list[str]:
    lines = checklist_path.read_text(encoding="utf-8").splitlines()
    in_section8 = False
    out: list[str] = []
    for line in lines:
        if line.strip().startswith("## **8)"):
            in_section8 = True
            continue
        if in_section8 and line.strip().startswith("## **9)"):
            break
        if not in_section8:
            continue
        if "- [ ] " in line:
            out.append(line.strip())
    return out


def _template_file_valid(payload: Mapping[str, Any]) -> bool:
    if str(payload.get("template_status") or "") != "inactive_template_only":
        return False
    scope = payload.get("scope") or {}
    if not isinstance(scope, Mapping):
        return False
    if bool(scope.get("activation_allowed", True)):
        return False
    return True


def build_report(
    *,
    repo_root: Path,
    section8_gate_report_path: Path,
    section8_gate_report_rerun_path: Path,
    claim_template_index_path: Path,
    checklist_path: Path,
) -> dict[str, Any]:
    gate_a = _load_json(section8_gate_report_path)
    gate_b = _load_json(section8_gate_report_rerun_path)
    gate_a_projection = dict(gate_a)
    gate_b_projection = dict(gate_b)
    gate_a_projection.pop("generated_at_utc", None)
    gate_b_projection.pop("generated_at_utc", None)
    gate_no_diff = gate_a_projection == gate_b_projection

    template_index = _load_json(claim_template_index_path)
    artifact_templates = template_index.get("artifact_templates") or {}
    template_rows: list[dict[str, Any]] = []
    missing_template_keys = sorted(REQUIRED_TEMPLATE_KEYS - set(artifact_templates.keys())) if isinstance(artifact_templates, Mapping) else sorted(REQUIRED_TEMPLATE_KEYS)
    if isinstance(artifact_templates, Mapping):
        for key in sorted(REQUIRED_TEMPLATE_KEYS & set(artifact_templates.keys())):
            rel = str(artifact_templates.get(key) or "")
            path = (repo_root / rel).resolve()
            exists = path.exists() and path.is_file()
            schema = ""
            valid = False
            if exists:
                payload = _load_json(path)
                schema = str(payload.get("schema_id") or "")
                valid = _template_file_valid(payload)
            template_rows.append(
                {
                    "key": key,
                    "path": rel,
                    "exists": exists,
                    "schema_id": schema,
                    "inactive_template_only_valid": valid,
                }
            )

    open_items = _parse_section8_open_items(checklist_path)

    hard_checks = {
        "section8_gate_schema_hard_check_pass": str(gate_a.get("schema_id") or "") == SECTION8_GATE_SCHEMA_ID,
        "section8_gate_all_pass_hard_check_pass": bool((gate_a.get("hard_checks") or {}).get("all_pass")),
        "section8_gate_rerun_schema_hard_check_pass": str(gate_b.get("schema_id") or "") == SECTION8_GATE_SCHEMA_ID,
        "section8_gate_rerun_all_pass_hard_check_pass": bool((gate_b.get("hard_checks") or {}).get("all_pass")),
        "section8_gate_determinism_hard_check_pass": bool(gate_no_diff),
        "claim_template_index_schema_hard_check_pass": (
            str(template_index.get("schema_id") or "") == CLAIM_TEMPLATE_INDEX_SCHEMA_ID
        ),
        "claim_template_index_inactive_hard_check_pass": bool(_template_file_valid(template_index)),
        "claim_template_required_keys_hard_check_pass": len(missing_template_keys) == 0,
        "claim_template_files_present_hard_check_pass": all(bool(row["exists"]) for row in template_rows),
        "claim_template_files_inactive_hard_check_pass": all(
            bool(row["inactive_template_only_valid"]) for row in template_rows
        ),
        "section8_checklist_fully_checked_hard_check_pass": len(open_items) == 0,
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
            "section": "section8_claim_lane_boundary_seal",
        },
        "inputs": {
            "section8_gate_report_path": str(section8_gate_report_path),
            "section8_gate_report_hash_sha256": f"sha256:{_sha256_path(section8_gate_report_path)}",
            "section8_gate_report_rerun_path": str(section8_gate_report_rerun_path),
            "section8_gate_report_rerun_hash_sha256": f"sha256:{_sha256_path(section8_gate_report_rerun_path)}",
            "claim_template_index_path": str(claim_template_index_path),
            "claim_template_index_hash_sha256": f"sha256:{_sha256_path(claim_template_index_path)}",
            "checklist_path": str(checklist_path),
            "checklist_hash_sha256": f"sha256:{_sha256_path(checklist_path)}",
        },
        "determinism": {
            "section8_gate_r1_r2_projection_no_diff_without_generated_at_utc": bool(gate_no_diff),
        },
        "template_validation": {
            "missing_required_template_keys": missing_template_keys,
            "template_rows": template_rows,
        },
        "checklist": {
            "section8_open_items": open_items,
            "section8_open_item_count": len(open_items),
        },
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    checklist = payload.get("checklist") or {}
    lines = [
        "# Paper-21 Section-8 Seal",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Checklist",
        f"- section8_open_item_count: `{checklist.get('section8_open_item_count')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-8 seal only; this does not activate any claim-capable v21 lane.",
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
    p = sub.add_parser("build-report", help="Build Section-8 seal report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--section8-gate-report", type=Path, required=True)
    p.add_argument("--section8-gate-report-rerun", type=Path, required=True)
    p.add_argument(
        "--claim-template-index",
        type=Path,
        default=Path("experiments/policies/v21/claim_lane_templates/v21_claim_lane_template_index_v1.json"),
    )
    p.add_argument(
        "--checklist",
        type=Path,
        default=Path("experiments/papers/21A-Sparks-ImplementationChecklist.md"),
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
        section8_gate_report_path=_resolve(args.section8_gate_report, repo_root=repo_root),
        section8_gate_report_rerun_path=_resolve(args.section8_gate_report_rerun, repo_root=repo_root),
        claim_template_index_path=_resolve(args.claim_template_index, repo_root=repo_root),
        checklist_path=_resolve(args.checklist, repo_root=repo_root),
    )
    _write_json(out_dir / "reports" / "v21_section8_seal_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section8_seal_v1.md", _build_markdown(payload))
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
