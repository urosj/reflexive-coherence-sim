#!/usr/bin/env python3
"""Paper-21 S43 final determinism audit over report pairs."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_final_determinism_audit_v1"
POLICY_ID = "v21_final_determinism_audit_policy_v1"
DEFAULT_PROJECTION_ID = "v21_determinism_projection_v1"
SUPPORTED_PROJECTION_IDS = {DEFAULT_PROJECTION_ID}


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _drop_volatile(value: Any, *, volatile_keys: set[str]) -> Any:
    if isinstance(value, dict):
        return {k: _drop_volatile(v, volatile_keys=volatile_keys) for k, v in value.items() if k not in volatile_keys}
    if isinstance(value, list):
        return [_drop_volatile(v, volatile_keys=volatile_keys) for v in value]
    return value


def _projection_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return f"sha256:{hashlib.sha256(encoded).hexdigest()}"


def _parse_pair(raw: str) -> tuple[str, Path, Path]:
    parts = raw.split(":", 2)
    if len(parts) != 3:
        raise ValueError(f"Invalid --pair value {raw!r}; expected label:path_a:path_b")
    label = parts[0].strip()
    if not label:
        raise ValueError(f"Invalid --pair value {raw!r}; empty label")
    return label, Path(parts[1].strip()), Path(parts[2].strip())


def build_report(
    *,
    repo_root: Path,
    pair_rows: list[tuple[str, Path, Path]],
    volatile_keys: set[str],
    projection_id: str,
) -> dict[str, Any]:
    projection_supported = projection_id in SUPPORTED_PROJECTION_IDS
    rows: list[dict[str, Any]] = []
    for label, a_raw, b_raw in pair_rows:
        a = _resolve(a_raw, repo_root=repo_root)
        b = _resolve(b_raw, repo_root=repo_root)
        a_exists = a.exists() and a.is_file()
        b_exists = b.exists() and b.is_file()
        equal = False
        a_schema = None
        b_schema = None
        a_projection_hash = None
        b_projection_hash = None
        if a_exists and b_exists:
            a_payload = _load_json(a)
            b_payload = _load_json(b)
            a_schema = str(a_payload.get("schema_id") or "")
            b_schema = str(b_payload.get("schema_id") or "")
            a_projected = _drop_volatile(a_payload, volatile_keys=volatile_keys)
            b_projected = _drop_volatile(b_payload, volatile_keys=volatile_keys)
            a_projection_hash = _projection_hash(a_projected)
            b_projection_hash = _projection_hash(b_projected)
            equal = bool(projection_supported and a_projected == b_projected)
        rows.append(
            {
                "label": label,
                "a_path": str(a),
                "b_path": str(b),
                "a_exists": a_exists,
                "b_exists": b_exists,
                "a_schema_id": a_schema,
                "b_schema_id": b_schema,
                "projection_id": projection_id,
                "a_projected_hash_sha256": a_projection_hash,
                "b_projected_hash_sha256": b_projection_hash,
                "semantic_no_volatile_diff": equal,
            }
        )

    hard_checks = {
        "pair_rows_non_empty_hard_check_pass": len(rows) > 0,
        "declared_projection_supported_hard_check_pass": projection_supported,
        "all_pair_files_exist_hard_check_pass": all(bool(r["a_exists"] and r["b_exists"]) for r in rows),
        "projection_hashes_present_hard_check_pass": all(
            bool(r["a_projected_hash_sha256"]) and bool(r["b_projected_hash_sha256"])
            for r in rows
            if bool(r["a_exists"] and r["b_exists"])
        ),
        "all_pairs_semantic_no_volatile_diff_hard_check_pass": all(bool(r["semantic_no_volatile_diff"]) for r in rows),
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    failing = [r["label"] for r in rows if not bool(r["semantic_no_volatile_diff"])]

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": {
            "paper": "paper21",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "section": "final_determinism_audit",
        },
        "summary": {
            "pair_count": len(rows),
            "projection_id": projection_id,
            "volatile_keys_dropped": sorted(volatile_keys),
            "failing_pairs": failing,
            "determinism_projection_note": (
                "Semantic no-diff is evaluated on declared projection "
                "(volatile-key drop + canonical JSON), not raw full JSON bytes."
            ),
        },
        "pair_rows": rows,
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    lines = [
        "# Paper-21 S43 Final Determinism Audit",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Summary",
        f"- pair_count: `{summary.get('pair_count')}`",
        f"- projection_id: `{summary.get('projection_id')}`",
        f"- volatile_keys_dropped: `{summary.get('volatile_keys_dropped')}`",
        f"- failing_pairs: `{summary.get('failing_pairs')}`",
        f"- determinism_projection_note: `{summary.get('determinism_projection_note')}`",
        "",
        "## Pair Rows",
    ]
    for row in payload.get("pair_rows") or []:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- {row.get('label')}: semantic_no_volatile_diff=`{row.get('semantic_no_volatile_diff')}` "
            f"a=`{row.get('a_path')}` b=`{row.get('b_path')}`"
        )
    lines.extend(["", "## Hard Checks"])
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(["", "## Scope Guard", "- Determinism audit only; no semantic promotion."])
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
    parser.add_argument("--pair", type=str, action="append", required=True)
    parser.add_argument("--projection-id", type=str, default=DEFAULT_PROJECTION_ID)
    parser.add_argument("--volatile-key", type=str, action="append", default=["generated_at_utc"])
    parser.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    pair_rows = [_parse_pair(raw) for raw in args.pair]
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        repo_root=repo_root,
        pair_rows=pair_rows,
        volatile_keys=set(args.volatile_key),
        projection_id=str(args.projection_id),
    )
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
