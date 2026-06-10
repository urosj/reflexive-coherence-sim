#!/usr/bin/env python3
"""Paper-20 Section-0 output hygiene utilities."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[2]

CANONICAL_OUTPUT_PREFIXES: tuple[str, ...] = (
    "v20-gic-",
    "v20-perturb-",
    "v20-basin-cards-",
)

CANONICAL_OUTPUT_GLOBS: tuple[str, ...] = (
    "outputs/v20-gic-*",
    "outputs/v20-perturb-*",
    "outputs/v20-basin-cards-*",
)
CANONICAL_OUTPUT_ROOT_FAMILIES: dict[str, str] = {
    "gic": "outputs/v20-gic-*",
    "perturb": "outputs/v20-perturb-*",
    "basin_cards": "outputs/v20-basin-cards-*",
}

EXPLORE_ONLY_HEADER_SCHEMA_ID = "v20_explore_output_header_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "v20_output_manifest_v1"


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _as_rel(path: Path, *, repo_root: Path) -> str:
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def _ensure_file_readable(path: Path, *, label: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{label} missing: {path}")
    if not path.is_file():
        raise ValueError(f"{label} is not a file: {path}")
    if not os.access(path, os.R_OK):
        raise PermissionError(f"{label} is not readable: {path}")


def _is_rel_under_v20_root(rel: str) -> bool:
    return any(rel.startswith(prefix) for prefix in ("outputs/v20-gic-", "outputs/v20-perturb-", "outputs/v20-basin-cards-"))


def _assert_artifact_path_allowed(*, rel: str) -> None:
    if not _is_rel_under_v20_root(rel):
        raise ValueError(f"Artifact path is outside allowed outputs/v20-* roots: {rel}")


def detect_git_revision(*, repo_root: Path) -> str:
    proc = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return "unknown"
    return str(proc.stdout.strip() or "unknown")


def detect_git_dirty(*, repo_root: Path) -> bool:
    proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repo_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return True
    return bool(proc.stdout.strip())


def build_explore_only_header(*, note: str | None = None) -> dict[str, Any]:
    payload = {
        "schema_id": EXPLORE_ONLY_HEADER_SCHEMA_ID,
        "paper_id": "paper20",
        "paper_title": "Phenomenology of Basins, Identities, Persistence and Readback",
        "lane": "explore_only",
        "claim_surface_change_allowed": False,
        "scope_contract": "v19_sealed_no_claim_surface_mutation",
    }
    if note:
        payload["note"] = str(note)
    return payload


def list_v20_output_dirs(*, repo_root: Path) -> list[str]:
    outputs_root = repo_root / "outputs"
    if not outputs_root.exists():
        return []
    dirs = []
    for path in sorted(outputs_root.iterdir()):
        if not path.is_dir():
            continue
        name = path.name
        if any(name.startswith(prefix) for prefix in CANONICAL_OUTPUT_PREFIXES):
            dirs.append(f"outputs/{name}")
    return dirs


def detect_output_family(path: Path) -> str:
    name = path.name
    if name.startswith("v20-gic-"):
        return "v20-gic-*"
    if name.startswith("v20-perturb-"):
        return "v20-perturb-*"
    if name.startswith("v20-basin-cards-"):
        return "v20-basin-cards-*"
    raise ValueError(f"Output directory does not match canonical Paper-20 roots: {path}")


def build_upstream_hashes(*, repo_root: Path, source_paths: Sequence[Path]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in source_paths:
        _ensure_file_readable(path, label="source path")
        hashes[_as_rel(path, repo_root=repo_root)] = _sha256_path(path)
    return dict(sorted(hashes.items()))


def build_artifact_hashes(*, repo_root: Path, artifact_paths: Sequence[Path]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in artifact_paths:
        _ensure_file_readable(path, label="artifact path")
        rel = _as_rel(path, repo_root=repo_root)
        _assert_artifact_path_allowed(rel=rel)
        hashes[rel] = _sha256_path(path)
    return dict(sorted(hashes.items()))


def _build_path_hashes_once(*, repo_root: Path, paths: Sequence[Path], artifact_rel_set: set[str]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in paths:
        label = "artifact path" if _as_rel(path, repo_root=repo_root) in artifact_rel_set else "source path"
        _ensure_file_readable(path, label=label)
        rel = _as_rel(path, repo_root=repo_root)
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
    if not _is_rel_under_v20_root(output_rel):
        raise ValueError(f"Output root must be under outputs/v20-* family: {output_rel}")
    output_family = detect_output_family(output_dir)
    source_rel = sorted({_as_rel(path, repo_root=repo_root) for path in source_paths})
    artifact_rel = sorted({_as_rel(path, repo_root=repo_root) for path in artifact_paths})
    artifact_rel_set = set(artifact_rel)
    all_paths = sorted(set(source_paths) | set(artifact_paths), key=lambda p: str(p.resolve()))
    all_hashes = _build_path_hashes_once(repo_root=repo_root, paths=all_paths, artifact_rel_set=artifact_rel_set)
    upstream_hashes = {rel: all_hashes[rel] for rel in source_rel}
    artifact_hashes = {rel: all_hashes[rel] for rel in artifact_rel}
    missing_sources = sorted(rel for rel in source_rel if rel not in upstream_hashes)
    missing_artifacts = sorted(rel for rel in artifact_rel if rel not in artifact_hashes)
    if missing_sources or missing_artifacts:
        raise ValueError(
            f"Manifest closure failure: missing_sources={missing_sources} missing_artifacts={missing_artifacts}"
        )
    overlap = sorted(set(source_rel) & set(artifact_rel))
    mismatch = sorted(rel for rel in overlap if upstream_hashes[rel] != artifact_hashes[rel])
    if mismatch:
        raise ValueError(f"Shared source/artifact path hash mismatch detected: {mismatch}")
    payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "manifest_version_id": str(manifest_version_id),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": build_explore_only_header(note="Section-0 hygiene manifest"),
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
        "repo_git_rev": detect_git_revision(repo_root=repo_root),
        "repo_dirty": detect_git_dirty(repo_root=repo_root),
    }
    payload_no_hash = dict(payload)
    payload["manifest_hash_sha256"] = f"sha256:{_canonical_hash(payload_no_hash)}"
    return payload


def write_output_manifest(*, out_path: Path, payload: Mapping[str, Any]) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="cmd", required=True)

    p_list = subparsers.add_parser("list", help="List canonical Paper-20 output roots.")
    p_list.add_argument("--repo-root", type=Path, default=ROOT)
    p_list.add_argument("--out-json", type=Path, default=None)

    p_manifest = subparsers.add_parser("write-manifest", help="Write v20 output manifest for one output root.")
    p_manifest.add_argument("--repo-root", type=Path, default=ROOT)
    p_manifest.add_argument("--output-dir", type=Path, required=True)
    p_manifest.add_argument("--source", type=Path, action="append", default=[])
    p_manifest.add_argument("--artifact", type=Path, action="append", default=[])
    p_manifest.add_argument("--out", type=Path, required=True)
    p_manifest.add_argument("--manifest-version-id", type=str, default=OUTPUT_MANIFEST_SCHEMA_ID)

    return parser.parse_args()


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)

    if args.cmd == "list":
        dirs = list_v20_output_dirs(repo_root=repo_root)
        payload = {
            "schema_id": "v20_output_roots_inventory_v1",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "explore_only_header": build_explore_only_header(note="Section-0 output root inventory"),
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
        print(json.dumps({"status": "ok", "out": str(out), "output_root": _as_rel(output_dir, repo_root=repo_root)}, sort_keys=True))
        return 0

    raise ValueError(f"Unsupported command: {args.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
