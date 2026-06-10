#!/usr/bin/env python3
"""Run P21E E-001/I1 baseline determinism audit from explicit packet roots."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    body = deepcopy(payload)
    body.pop("manifest_hash_sha256", None)
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _git_rev(repo_root: Path) -> str | None:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root, text=True).strip()
    except Exception:
        return None


def _git_dirty(repo_root: Path) -> bool | None:
    try:
        return bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=repo_root, text=True).strip())
    except Exception:
        return None


def _pair_paths(root: Path) -> dict[str, Path]:
    return {
        "c1_dip": root / "cell1" / "dt_dip" / "reports" / "dt_collapse_summary_v1.json",
        "c1_control": root / "cell1" / "dt_control" / "reports" / "dt_collapse_summary_v1.json",
        "c1_shift": root / "cell1" / "dt_shift" / "reports" / "dt_collapse_summary_v1.json",
        "c4_dip": root / "cell4" / "dt_dip" / "reports" / "dt_collapse_summary_v1.json",
        "c4_control": root / "cell4" / "dt_control" / "reports" / "dt_collapse_summary_v1.json",
        "c4_shift": root / "cell4" / "dt_shift" / "reports" / "dt_collapse_summary_v1.json",
        "c1_run_summary": root / "cell1" / "reports" / "v21_run_summary_with_spark_provenance_v1.json",
        "c4_run_summary": root / "cell4" / "reports" / "v21_run_summary_with_spark_provenance_v1.json",
        "c1_levela": root / "cell1" / "section5_levela" / "reports" / "v21_section5_levela_diagnostics_v1.json",
        "c4_levela": root / "cell4" / "section5_levela" / "reports" / "v21_section5_levela_diagnostics_v1.json",
        "routeb": root / "routeb_evaluability" / "reports" / "dt_collapse_routeb_evaluability_report_v1.json",
        "stagea_summary": root / "reports" / "p21e_stagea_baseline_packet_summary_v1.json",
    }


def _build_md(*, summary_rows: list[dict[str, Any]], audit_payload: dict[str, Any], completeness: dict[str, Any]) -> str:
    hard = audit_payload.get("hard_checks") or {}
    summ = audit_payload.get("summary") or {}
    lines = [
        "# P21E I1 Determinism Audit Summary",
        "",
        f"- projection_id: `{summ.get('projection_id')}`",
        f"- pair_count: `{summ.get('pair_count')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        f"- completeness_all_required_pairs_present: `{completeness.get('all_required_pairs_present')}`",
        "",
        "| label | semantic_no_volatile_diff | a_exists | b_exists |",
        "| --- | --- | --- | --- |",
    ]
    for row in summary_rows:
        lines.append(
            f"| {row['label']} | {row['semantic_no_volatile_diff']} | {row['a_exists']} | {row['b_exists']} |"
        )
    lines.extend(["", "## Scope", "- Determinism-only audit; explore-only, non-promotion."])
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run E-001/I1 determinism audit over explicit r1/r2 roots.")
    ap.add_argument("--r1-root", default="outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1")
    ap.add_argument("--r2-root", default="outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r2")
    ap.add_argument(
        "--projection-contract",
        default="outputs/p21e/S51-e001-i0-contract-lock-2026-03-11-r1/reports/p21e_deterministic_projection_contract_v1.json",
    )
    ap.add_argument("--out-root", required=True)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    r1_root = (repo_root / args.r1_root).resolve()
    r2_root = (repo_root / args.r2_root).resolve()
    projection_path = (repo_root / args.projection_contract).resolve()
    out_root = (repo_root / args.out_root).resolve()

    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {out_root}")
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    projection = _read_json(projection_path)
    projection_id = str(projection.get("projection_id") or "v21_determinism_projection_v1")
    volatile_keys = [str(k) for k in (projection.get("volatile_keys") or [])]

    r1_pairs = _pair_paths(r1_root)
    r2_pairs = _pair_paths(r2_root)
    labels = list(r1_pairs.keys())

    pair_rows: list[dict[str, Any]] = []
    missing: list[str] = []
    for label in labels:
        a = r1_pairs[label]
        b = r2_pairs[label]
        if not a.exists() or not b.exists():
            missing.append(label)
        pair_rows.append(
            {
                "label": label,
                "a_path": str(a),
                "b_path": str(b),
                "a_exists": a.exists(),
                "b_exists": b.exists(),
            }
        )

    completeness_payload = {
        "schema_id": "p21e_i1_determinism_artifact_completeness_v1",
        "policy_id": "p21e_i1_determinism_artifact_completeness_policy_v1",
        "generated_at_utc": _now_utc(),
        "projection_contract_id": projection.get("schema_id"),
        "projection_id": projection_id,
        "r1_root": _rel(r1_root, repo_root),
        "r2_root": _rel(r2_root, repo_root),
        "pair_count_expected": len(labels),
        "pair_count_observed": len(pair_rows),
        "missing_pairs": sorted(missing),
        "all_required_pairs_present": len(missing) == 0,
        "rows": pair_rows,
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    completeness_json = reports / "p21e_i1_determinism_artifact_completeness_v1.json"
    _write_json(completeness_json, completeness_payload)

    audit_cmd = [
        str(repo_root / "venv/bin/python"),
        "experiments/scripts/v21_final_determinism_audit.py",
        "--repo-root",
        str(repo_root),
        "--projection-id",
        projection_id,
        "--out-dir",
        str(out_root),
    ]
    for row in pair_rows:
        audit_cmd.extend(["--pair", f"{row['label']}:{row['a_path']}:{row['b_path']}"])
    for key in volatile_keys:
        audit_cmd.extend(["--volatile-key", key])

    subprocess.run(audit_cmd, cwd=repo_root, check=True)

    audit_json = reports / "v21_final_determinism_audit_v1.json"
    audit_md = reports / "v21_final_determinism_audit_v1.md"
    audit_payload = _read_json(audit_json)

    summary_rows: list[dict[str, Any]] = []
    for row in audit_payload.get("pair_rows") or []:
        if not isinstance(row, dict):
            continue
        summary_rows.append(
            {
                "label": str(row.get("label")),
                "a_exists": bool(row.get("a_exists")),
                "b_exists": bool(row.get("b_exists")),
                "semantic_no_volatile_diff": bool(row.get("semantic_no_volatile_diff")),
                "a_schema_id": row.get("a_schema_id"),
                "b_schema_id": row.get("b_schema_id"),
            }
        )

    summary_json = reports / "p21e_i1_determinism_summary_table_v1.json"
    summary_csv = reports / "p21e_i1_determinism_summary_table_v1.csv"
    summary_md = reports / "p21e_i1_determinism_summary_table_v1.md"
    summary_payload = {
        "schema_id": "p21e_i1_determinism_summary_table_v1",
        "policy_id": "p21e_i1_determinism_summary_policy_v1",
        "generated_at_utc": _now_utc(),
        "projection_id": projection_id,
        "pair_count": len(summary_rows),
        "rows": summary_rows,
        "hard_checks": audit_payload.get("hard_checks"),
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    _write_json(summary_json, summary_payload)
    _write_csv(summary_csv, summary_rows)
    _write_text(summary_md, _build_md(summary_rows=summary_rows, audit_payload=audit_payload, completeness=completeness_payload))

    declared = [audit_json, audit_md, completeness_json, summary_json, summary_csv, summary_md]
    manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "generated_at_utc": _now_utc(),
        "experiment_id": "E-001",
        "iteration_context": ["I1"],
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _rel(projection_path, repo_root),
            "experiments/scripts/v21_final_determinism_audit.py",
            _rel(r1_root, repo_root),
            _rel(r2_root, repo_root),
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in declared},
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
        "repo_git_rev": _git_rev(repo_root),
        "repo_dirty": _git_dirty(repo_root),
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
    _write_json(out_root / "p21e_root_manifest_v1.json", manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "projection_id": projection_id,
                "all_pass": bool((audit_payload.get("hard_checks") or {}).get("all_pass")),
                "out_root": str(out_root),
                "manifest": str(out_root / "p21e_root_manifest_v1.json"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
