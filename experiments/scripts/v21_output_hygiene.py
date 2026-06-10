#!/usr/bin/env python3
"""Paper-21 output hygiene utilities."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_output_hygiene as v20_hygiene

ROOT = Path(__file__).resolve().parents[2]
SESSION_DIR_PATTERN = re.compile(r"^S\d+$")

CANONICAL_OUTPUT_GLOBS: tuple[str, ...] = (
    "outputs/v21-*",
    "outputs/S*/v21-*",
)
CANONICAL_OUTPUT_ROOT_FAMILIES: dict[str, str] = {
    "v21_root": "outputs/v21-*",
    "session_prefixed_v21_root": "outputs/S*/v21-*",
}

OUTPUT_MANIFEST_SCHEMA_ID = "v21_output_manifest_v1"
OUTPUT_FAMILY_AUDIT_SCHEMA_ID = "v21_output_family_audit_v1"


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _as_rel(path: Path, *, repo_root: Path) -> str:
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def _ensure_file_readable(path: Path, *, label: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{label} missing: {path}")
    if not path.is_file():
        raise ValueError(f"{label} is not a file: {path}")
    if not os.access(path, os.R_OK):
        raise PermissionError(f"{label} is not readable: {path}")


def _is_rel_under_v21_root(rel: str) -> bool:
    parts = rel.split("/")
    if len(parts) < 2 or parts[0] != "outputs":
        return False
    if parts[1].startswith("v21-"):
        return True
    if len(parts) >= 3 and SESSION_DIR_PATTERN.match(parts[1]) and parts[2].startswith("v21-"):
        return True
    return False


def _assert_artifact_path_allowed(*, rel: str) -> None:
    if not _is_rel_under_v21_root(rel):
        raise ValueError(f"Artifact path is outside allowed outputs/v21-* roots: {rel}")


def list_v21_output_dirs(*, repo_root: Path) -> list[str]:
    outputs_root = repo_root / "outputs"
    if not outputs_root.exists():
        return []
    out: list[str] = []

    for path in sorted(outputs_root.iterdir()):
        if not path.is_dir():
            continue
        if path.name.startswith("v21-"):
            out.append(f"outputs/{path.name}")
            continue
        if SESSION_DIR_PATTERN.match(path.name):
            for child in sorted(path.iterdir()):
                if child.is_dir() and child.name.startswith("v21-"):
                    out.append(f"outputs/{path.name}/{child.name}")
    return out


def detect_output_family(path: Path, *, repo_root: Path) -> str:
    rel = _as_rel(path, repo_root=repo_root)
    parts = rel.split("/")
    if len(parts) >= 2 and parts[0] == "outputs" and parts[1].startswith("v21-"):
        return "outputs/v21-*"
    if (
        len(parts) >= 3
        and parts[0] == "outputs"
        and SESSION_DIR_PATTERN.match(parts[1])
        and parts[2].startswith("v21-")
    ):
        return "outputs/S*/v21-*"
    raise ValueError(f"Output directory does not match canonical Paper-21 roots: {path}")


def _build_path_hashes_once(*, repo_root: Path, paths: Sequence[Path], artifact_rel_set: set[str]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in paths:
        rel = _as_rel(path, repo_root=repo_root)
        label = "artifact path" if rel in artifact_rel_set else "source path"
        _ensure_file_readable(path, label=label)
        if rel in artifact_rel_set:
            _assert_artifact_path_allowed(rel=rel)
        hashes[rel] = _sha256_path(path)
    return dict(sorted(hashes.items()))


def build_output_manifest(
    *,
    repo_root: Path,
    output_dir: Path,
    source_paths: Sequence[Path],
    artifact_paths: Sequence[Path],
    manifest_version_id: str = OUTPUT_MANIFEST_SCHEMA_ID,
) -> dict[str, Any]:
    if not source_paths:
        raise ValueError("At least one --source path is required.")
    if not artifact_paths:
        raise ValueError("At least one --artifact path is required.")

    output_rel = _as_rel(output_dir, repo_root=repo_root)
    if not _is_rel_under_v21_root(output_rel):
        raise ValueError(f"Output root must be under outputs/v21-* or outputs/S*/v21-*: {output_rel}")
    output_family = detect_output_family(output_dir, repo_root=repo_root)

    source_rel = sorted({_as_rel(path, repo_root=repo_root) for path in source_paths})
    artifact_rel = sorted({_as_rel(path, repo_root=repo_root) for path in artifact_paths})
    artifact_rel_set = set(artifact_rel)
    all_paths = sorted(set(source_paths) | set(artifact_paths), key=lambda p: str(p.resolve()))
    all_hashes = _build_path_hashes_once(repo_root=repo_root, paths=all_paths, artifact_rel_set=artifact_rel_set)

    upstream_hashes = {rel: all_hashes[rel] for rel in source_rel}
    artifact_hashes = {rel: all_hashes[rel] for rel in artifact_rel}

    payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "manifest_version_id": str(manifest_version_id),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": v20_hygiene.build_explore_only_header(note="Paper-21 output hygiene manifest"),
        "canonical_output_roots": list(CANONICAL_OUTPUT_GLOBS),
        "canonical_output_root_families": dict(CANONICAL_OUTPUT_ROOT_FAMILIES),
        "output_root": output_rel,
        "output_root_family": output_family,
        "declared_sources": source_rel,
        "declared_artifacts": artifact_rel,
        "upstream_source_hashes": upstream_hashes,
        "artifact_hashes": artifact_hashes,
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
        "repo_git_rev": v20_hygiene.detect_git_revision(repo_root=repo_root),
        "repo_dirty": v20_hygiene.detect_git_dirty(repo_root=repo_root),
    }
    payload_no_hash = dict(payload)
    payload["manifest_hash_sha256"] = f"sha256:{_canonical_hash(payload_no_hash)}"
    return payload


def write_output_manifest(*, out_path: Path, payload: Mapping[str, Any]) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _extract_values_by_key(value: Any, key: str) -> list[str]:
    out: list[str] = []
    if isinstance(value, Mapping):
        for k, v in value.items():
            if str(k) == key and isinstance(v, str):
                out.append(v)
            out.extend(_extract_values_by_key(v, key))
    elif isinstance(value, list):
        for item in value:
            out.extend(_extract_values_by_key(item, key))
    return out


def build_output_family_audit(*, repo_root: Path, output_dir: Path) -> dict[str, Any]:
    output_rel = _as_rel(output_dir, repo_root=repo_root)
    if not _is_rel_under_v21_root(output_rel):
        raise ValueError(f"Output root must be under outputs/v21-* or outputs/S*/v21-*: {output_rel}")

    json_files = sorted(
        p
        for p in output_dir.rglob("*.json")
        if p.is_file() and p.name not in {"v21_root_manifest_v1.json"}
    )
    parse_errors: list[str] = []
    sim_family_witness_rows: list[dict[str, str]] = []
    sim_script_name_witness_rows: list[dict[str, str]] = []

    for path in json_files:
        rel = _as_rel(path, repo_root=repo_root)
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            parse_errors.append(rel)
            continue
        if not isinstance(payload, (dict, list)):
            continue
        for val in _extract_values_by_key(payload, "sim_family"):
            sim_family_witness_rows.append({"path": rel, "value": str(val)})
        for val in _extract_values_by_key(payload, "sim_script_name"):
            sim_script_name_witness_rows.append({"path": rel, "value": str(val)})

    non_v21_families = sorted(
        {
            row["value"]
            for row in sim_family_witness_rows
            if str(row["value"]).strip() and str(row["value"]).strip() != "v21"
        }
    )
    non_v21_scripts = sorted(
        {
            row["value"]
            for row in sim_script_name_witness_rows
            if str(row["value"]).strip() and str(row["value"]).strip() != "simulation-v21-cuda.py"
        }
    )
    hard_checks = {
        "sim_family_witness_present_hard_check_pass": len(sim_family_witness_rows) > 0,
        "all_sim_family_witnesses_v21_hard_check_pass": len(non_v21_families) == 0,
        "all_sim_script_name_witnesses_v21_hard_check_pass": len(non_v21_scripts) == 0,
        "json_parse_errors_absent_hard_check_pass": len(parse_errors) == 0,
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    return {
        "schema_id": OUTPUT_FAMILY_AUDIT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": v20_hygiene.build_explore_only_header(
            note="Paper-21 output family/provenance audit"
        ),
        "output_root": output_rel,
        "output_root_family": detect_output_family(output_dir, repo_root=repo_root),
        "scan_summary": {
            "json_file_count": len(json_files),
            "sim_family_witness_count": len(sim_family_witness_rows),
            "sim_script_name_witness_count": len(sim_script_name_witness_rows),
        },
        "sim_family_non_v21_values": non_v21_families,
        "sim_script_name_non_v21_values": non_v21_scripts,
        "sim_family_witness_rows": sim_family_witness_rows,
        "sim_script_name_witness_rows": sim_script_name_witness_rows,
        "json_parse_errors": parse_errors,
        "hard_checks": hard_checks,
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="cmd", required=True)

    p_list = subparsers.add_parser("list", help="List canonical Paper-21 output roots.")
    p_list.add_argument("--repo-root", type=Path, default=ROOT)
    p_list.add_argument("--out-json", type=Path, default=None)

    p_manifest = subparsers.add_parser("write-manifest", help="Write v21 output manifest for one output root.")
    p_manifest.add_argument("--repo-root", type=Path, default=ROOT)
    p_manifest.add_argument("--output-dir", type=Path, required=True)
    p_manifest.add_argument("--source", type=Path, action="append", default=[])
    p_manifest.add_argument("--artifact", type=Path, action="append", default=[])
    p_manifest.add_argument("--out", type=Path, required=True)
    p_manifest.add_argument("--manifest-version-id", type=str, default=OUTPUT_MANIFEST_SCHEMA_ID)

    p_family = subparsers.add_parser(
        "family-audit",
        help="Audit v21 family/provenance witnesses within one output root.",
    )
    p_family.add_argument("--repo-root", type=Path, default=ROOT)
    p_family.add_argument("--output-dir", type=Path, required=True)
    p_family.add_argument("--out", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)

    if args.cmd == "list":
        dirs = list_v21_output_dirs(repo_root=repo_root)
        payload = {
            "schema_id": "v21_output_roots_inventory_v1",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "explore_only_header": v20_hygiene.build_explore_only_header(note="Paper-21 output root inventory"),
            "canonical_output_roots": list(CANONICAL_OUTPUT_GLOBS),
            "canonical_output_root_families": dict(CANONICAL_OUTPUT_ROOT_FAMILIES),
            "output_roots": dirs,
            "output_root_count": len(dirs),
        }
        if args.out_json:
            out_json = _resolve(args.out_json, repo_root=repo_root)
            out_json.parent.mkdir(parents=True, exist_ok=True)
            out_json.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(payload, sort_keys=True))
        return 0

    if args.cmd == "write-manifest":
        output_dir = _resolve(args.output_dir, repo_root=repo_root)
        sources = [_resolve(path, repo_root=repo_root) for path in args.source]
        artifacts = [_resolve(path, repo_root=repo_root) for path in args.artifact]
        manifest = build_output_manifest(
            repo_root=repo_root,
            output_dir=output_dir,
            source_paths=sources,
            artifact_paths=artifacts,
            manifest_version_id=str(args.manifest_version_id),
        )
        out = _resolve(args.out, repo_root=repo_root)
        write_output_manifest(out_path=out, payload=manifest)
        print(
            json.dumps(
                {"status": "ok", "out": str(out), "output_root": _as_rel(output_dir, repo_root=repo_root)},
                sort_keys=True,
            )
        )
        return 0

    if args.cmd == "family-audit":
        output_dir = _resolve(args.output_dir, repo_root=repo_root)
        payload = build_output_family_audit(repo_root=repo_root, output_dir=output_dir)
        out = _resolve(args.out, repo_root=repo_root)
        write_output_manifest(out_path=out, payload=payload)
        print(
            json.dumps(
                {
                    "status": "ok",
                    "schema_id": OUTPUT_FAMILY_AUDIT_SCHEMA_ID,
                    "all_pass": bool((payload.get("hard_checks") or {}).get("all_pass")),
                    "out": str(out),
                    "output_root": _as_rel(output_dir, repo_root=repo_root),
                },
                sort_keys=True,
            )
        )
        return 0

    raise ValueError(f"Unsupported command: {args.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
