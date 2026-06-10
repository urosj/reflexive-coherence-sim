#!/usr/bin/env python3
"""Paper-21 S41 Paper-20 integrity freeze check (read-only)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_paper20_integrity_freeze_check_v1"
POLICY_ID = "v21_paper20_integrity_freeze_check_policy_v1"
LOCK_SCHEMA_ID = "v21_paper20_canonical_roots_lock_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tree_projection_hash(root: Path) -> tuple[str, int]:
    rows: list[tuple[str, str]] = []
    for file_path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = file_path.relative_to(root).as_posix()
        rows.append((rel, _sha256_path(file_path)))
    encoded = json.dumps(rows, sort_keys=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest(), len(rows)


def _list_v20_output_roots(*, repo_root: Path) -> list[str]:
    outputs = repo_root / "outputs"
    if not outputs.exists() or not outputs.is_dir():
        return []
    return sorted(
        f"outputs/{p.name}"
        for p in outputs.iterdir()
        if p.is_dir() and p.name.startswith("v20-")
    )


def build_report(*, repo_root: Path, lock_payload: Mapping[str, Any], lock_path: Path) -> dict[str, Any]:
    roots = lock_payload.get("canonical_roots") or []
    if not isinstance(roots, list):
        roots = []

    root_rows: list[dict[str, Any]] = []
    for row in roots:
        if not isinstance(row, Mapping):
            continue
        rel_root = str(row.get("root") or "")
        expected_tree = str(row.get("tree_hash_sha256") or "").removeprefix("sha256:")
        expected_count = int(row.get("file_count") or 0)
        abs_root = _resolve(Path(rel_root), repo_root=repo_root)
        exists = abs_root.exists() and abs_root.is_dir()
        current_tree = None
        current_count = None
        tree_match = False
        count_match = False
        if exists:
            current_tree, current_count = _tree_projection_hash(abs_root)
            tree_match = current_tree == expected_tree
            count_match = int(current_count) == expected_count
        root_rows.append(
            {
                "root": rel_root,
                "exists": exists,
                "expected_tree_hash_sha256": f"sha256:{expected_tree}" if expected_tree else None,
                "current_tree_hash_sha256": f"sha256:{current_tree}" if current_tree else None,
                "expected_file_count": expected_count,
                "current_file_count": current_count,
                "tree_hash_match": tree_match,
                "file_count_match": count_match,
            }
        )

    hard_checks = {
        "lock_schema_hard_check_pass": str(lock_payload.get("schema_id") or "") == LOCK_SCHEMA_ID,
        "lock_policy_id_hard_check_pass": str(lock_payload.get("policy_id") or "") == "v21_paper20_canonical_roots_lock_v1",
        "canonical_roots_non_empty_hard_check_pass": len(root_rows) > 0,
        "lock_roots_v20_family_only_hard_check_pass": all(
            str(r["root"]).startswith("outputs/v20-") for r in root_rows
        ),
        "all_roots_exist_hard_check_pass": all(bool(r["exists"]) for r in root_rows),
        "all_tree_hashes_match_hard_check_pass": all(bool(r["tree_hash_match"]) for r in root_rows),
        "all_file_counts_match_hard_check_pass": all(bool(r["file_count_match"]) for r in root_rows),
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    drifted = [r["root"] for r in root_rows if r["exists"] and (not r["tree_hash_match"] or not r["file_count_match"])]
    missing = [r["root"] for r in root_rows if not r["exists"]]
    lock_root_set = {str(r["root"]) for r in root_rows}
    observed_v20_roots = _list_v20_output_roots(repo_root=repo_root)
    noncanonical_v20_out_of_scope = sorted(r for r in observed_v20_roots if r not in lock_root_set)

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "paper20_integrity_freeze_check",
        },
        "inputs": {
            "lock_path": str(lock_path),
            "lock_hash_sha256": f"sha256:{_sha256_path(lock_path)}",
        },
        "summary": {
            "canonical_root_count": len(root_rows),
            "missing_roots": missing,
            "drifted_roots": drifted,
            "observed_v20_root_count": len(observed_v20_roots),
            "noncanonical_v20_out_of_scope_count": len(noncanonical_v20_out_of_scope),
        },
        "freeze_scope_boundary": {
            "freeze_set_kind": "canonical_historical_v20_roots_only",
            "canonical_historical_v20_roots": sorted(lock_root_set),
            "observed_v20_roots": observed_v20_roots,
            "noncanonical_v20_roots_out_of_scope": noncanonical_v20_out_of_scope,
            "noncanonical_scope_note": (
                "Non-canonical exploratory v20 roots are outside this freeze set "
                "and are not used as Paper-20 canonical integrity anchors."
            ),
        },
        "root_rows": root_rows,
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 S41 Paper-20 Integrity Freeze Check",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- canonical_root_count: `{summary.get('canonical_root_count')}`",
        f"- missing_roots: `{summary.get('missing_roots')}`",
        f"- drifted_roots: `{summary.get('drifted_roots')}`",
        f"- observed_v20_root_count: `{summary.get('observed_v20_root_count')}`",
        (
            "- noncanonical_v20_out_of_scope_count: "
            f"`{summary.get('noncanonical_v20_out_of_scope_count')}`"
        ),
        "",
        "## Freeze Scope Boundary",
        (
            "- freeze_set_kind: "
            f"`{(payload.get('freeze_scope_boundary') or {}).get('freeze_set_kind')}`"
        ),
        (
            "- noncanonical_scope_note: "
            f"`{(payload.get('freeze_scope_boundary') or {}).get('noncanonical_scope_note')}`"
        ),
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Read-only integrity check over canonical Paper-20 roots; no mutation.",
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
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument(
        "--lock",
        type=Path,
        default=Path("experiments/policies/v21/paper20_integrity/v20_canonical_roots_lock_v1.json"),
    )
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    lock_path = _resolve(args.lock, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(repo_root=repo_root, lock_payload=_load_json(lock_path), lock_path=lock_path)
    out_json = out_dir / "reports" / f"{SCHEMA_ID}.json"
    out_md = out_dir / "reports" / f"{SCHEMA_ID}.md"
    _write_json(out_json, payload)
    _write_text(out_md, _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "schema_id": SCHEMA_ID,
                "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
