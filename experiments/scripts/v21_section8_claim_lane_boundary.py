#!/usr/bin/env python3
"""Paper-21 Section-8 claim-lane boundary gate (deliberately deferred lane hard lock)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section8_claim_lane_boundary_v1"
POLICY_ID = "v21_section8_claim_lane_boundary_gate_v1"
SECTION8_SCOPE = {
    "paper": "paper21",
    "lane": "explore_only",
    "claim_surface_change_allowed": False,
    "section": "section8_claim_lane_boundary_deferred",
}
DEFAULT_SIM_SOURCE = "simulations/active/simulation-v21-cuda.py"
DEFAULT_POLICY_IDS_MANIFEST = "experiments/scripts/manifests/p18_policy_ids_v1.json"
DEFAULT_CLAIM_SURFACE_LOCK = "experiments/policies/lineage/v19/locks/v19_claim_surface_lock_v1.json"
DEFAULT_CLAIM_MANIFEST_PATHS: tuple[str, ...] = (
    "experiments/scripts/manifests/p18_policy_ids_v1.json",
    "experiments/scripts/manifests/p18_thresholds_v1.json",
    "experiments/scripts/manifests/p18_crosspaper_policy_v1.json",
    "experiments/scripts/manifests/p18_nightly_policy_v1.json",
)
DEFAULT_CLAIM_LINEAGE_GLOBS: tuple[str, ...] = (
    "experiments/policies/lineage/v19/*.json",
    "experiments/policies/calibration/v19/golden/*.json",
)
CLAIM_RELATED_POLICY_KEY_HINTS: tuple[str, ...] = (
    "claim",
    "calibration",
    "allowlist",
    "bucket_valve",
)
DISALLOWED_CLAIM_POLICY_PREFIXES: tuple[str, ...] = ("v19_", "p19_")
FORBIDDEN_CLAIM_POLICY_ID_RE = re.compile(r"^(?:v19_|p19_)[a-z0-9_]+$")
FORBIDDEN_CLAIM_SURFACE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"simulation-v21-cuda\.py"),
    re.compile(r"outputs/(?:S\d+/)?v21-"),
    re.compile(r"(?<![a-zA-Z0-9])v21_claim(?![a-zA-Z0-9])"),
    re.compile(r"experiments/policies/(?:calibration|lineage)/v21/"),
)
CLAIM_POLICY_ASSIGN_RE = re.compile(
    r'^\s*([A-Z][A-Z0-9_]*CLAIM[A-Z0-9_]*POLICY_ID)\s*=\s*["\']([^"\']+)["\']',
    re.MULTILINE,
)
CLAIM_LANE_KEY_PATTERN = re.compile(r"claim_lane_id|claim_lane", re.IGNORECASE)
EXPECTED_V21_CLAIM_GATE_POLICY_KEY = "V_GUARD_CLAIM_GATE_POLICY_ID"
EXPECTED_V21_CLAIM_GATE_POLICY_ID = "v21_v_guard_claim_gate_disabled_explore_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, str]) -> str:
    encoded = json.dumps(dict(sorted(payload.items())), sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _iter_strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
        return
    if isinstance(value, Mapping):
        for item in value.values():
            yield from _iter_strings(item)
        return
    if isinstance(value, list):
        for item in value:
            yield from _iter_strings(item)


def _load_json_if_possible(path: Path) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _discover_claim_surface_files(
    *,
    repo_root: Path,
    claim_manifest_paths: list[str],
    claim_lineage_globs: list[str],
) -> list[Path]:
    out: set[Path] = set()
    for rel in claim_manifest_paths:
        path = (repo_root / rel).resolve()
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"Claim-surface manifest file missing: {path}")
        out.add(path)
    for rel_glob in claim_lineage_globs:
        matches = sorted((repo_root / ".").glob(rel_glob))
        if not matches:
            raise FileNotFoundError(f"Claim-surface glob produced no files: {rel_glob}")
        for path in matches:
            if path.is_file():
                out.add(path.resolve())
    return sorted(out)


def _read_claim_surface_snapshot(*, repo_root: Path, files: list[Path]) -> dict[str, str]:
    snapshot: dict[str, str] = {}
    for path in files:
        rel = path.relative_to(repo_root).as_posix()
        snapshot[rel] = _sha256_path(path)
    return dict(sorted(snapshot.items()))


def _load_disallowed_claim_policy_ids(policy_ids_payload: Mapping[str, Any]) -> set[str]:
    runtime = policy_ids_payload.get("runtime_policy_ids") or {}
    if not isinstance(runtime, Mapping):
        raise ValueError("p18_policy_ids_v1.runtime_policy_ids must be an object")
    out: set[str] = set()
    for key, value in runtime.items():
        if not isinstance(value, str):
            continue
        lower_key = str(key).lower()
        if not any(hint in lower_key for hint in CLAIM_RELATED_POLICY_KEY_HINTS):
            continue
        if value.startswith(DISALLOWED_CLAIM_POLICY_PREFIXES):
            out.add(value)
    return set(sorted(out))


def _collect_disallowed_claim_policy_ids_from_files(files: list[Path]) -> set[str]:
    out: set[str] = set()
    for path in files:
        payload = _load_json_if_possible(path)
        if payload is None:
            continue
        for text in _iter_strings(payload):
            if not FORBIDDEN_CLAIM_POLICY_ID_RE.match(text):
                continue
            lowered = text.lower()
            if any(hint in lowered for hint in CLAIM_RELATED_POLICY_KEY_HINTS):
                out.add(text)
    return set(sorted(out))


def _scan_claim_surface_forbidden_tokens(*, repo_root: Path, files: list[Path]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for path in files:
        rel = path.relative_to(repo_root).as_posix()
        text = path.read_text(encoding="utf-8")
        for pattern in FORBIDDEN_CLAIM_SURFACE_PATTERNS:
            if pattern.search(text):
                rows.append({"path": rel, "pattern": pattern.pattern})
    return rows


def _scan_v21_source_claim_policy_ids(sim_source_text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for match in CLAIM_POLICY_ASSIGN_RE.finditer(sim_source_text):
        key = str(match.group(1))
        value = str(match.group(2))
        rows.append({"key": key, "value": value})
    return rows


def _expected_v21_claim_gate_policy_scope_ok(rows: list[dict[str, str]]) -> bool:
    values = [row["value"] for row in rows if str(row.get("key") or "") == EXPECTED_V21_CLAIM_GATE_POLICY_KEY]
    if len(values) != 1:
        return False
    value = str(values[0])
    if value != EXPECTED_V21_CLAIM_GATE_POLICY_ID:
        return False
    return "explore" in value and "disabled" in value


def _extract_claim_lane_keypaths(value: Any, *, prefix: str = "") -> list[str]:
    rows: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            key_str = str(key)
            child_prefix = f"{prefix}.{key_str}" if prefix else key_str
            if CLAIM_LANE_KEY_PATTERN.search(key_str):
                rows.append(child_prefix)
            rows.extend(_extract_claim_lane_keypaths(child, prefix=child_prefix))
    elif isinstance(value, list):
        for idx, child in enumerate(value):
            child_prefix = f"{prefix}[{idx}]"
            rows.extend(_extract_claim_lane_keypaths(child, prefix=child_prefix))
    return rows


def _scan_explore_outputs(
    *,
    repo_root: Path,
    explore_output_roots: list[Path],
    disallowed_claim_policy_ids: set[str],
) -> dict[str, Any]:
    claim_lane_key_rows: list[dict[str, str]] = []
    disallowed_policy_rows: list[dict[str, str]] = []
    disallowed_policy_text_rows: list[dict[str, str]] = []
    scanned_file_count = 0

    for root in explore_output_roots:
        files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".json", ".jsonl", ".md", ".txt"})
        for path in files:
            rel = path.relative_to(repo_root).as_posix()
            if path.suffix == ".json":
                scanned_file_count += 1
                try:
                    payload = json.loads(path.read_text(encoding="utf-8"))
                except Exception:
                    continue
                if not isinstance(payload, (dict, list)):
                    continue
                for keypath in _extract_claim_lane_keypaths(payload):
                    claim_lane_key_rows.append({"path": rel, "keypath": keypath})
                for text in _iter_strings(payload):
                    if text in disallowed_claim_policy_ids:
                        disallowed_policy_rows.append({"path": rel, "value": text})
            elif path.suffix == ".jsonl":
                with path.open("r", encoding="utf-8") as handle:
                    for line_no, line in enumerate(handle, start=1):
                        text = line.strip()
                        if not text:
                            continue
                        scanned_file_count += 1
                        try:
                            row = json.loads(text)
                        except Exception:
                            continue
                        if not isinstance(row, Mapping):
                            continue
                        for keypath in _extract_claim_lane_keypaths(row):
                            claim_lane_key_rows.append({"path": f"{rel}:{line_no}", "keypath": keypath})
                        for s in _iter_strings(row):
                            if s in disallowed_claim_policy_ids:
                                disallowed_policy_rows.append({"path": f"{rel}:{line_no}", "value": s})
            else:
                scanned_file_count += 1
                text = path.read_text(encoding="utf-8")
                for token in sorted(disallowed_claim_policy_ids):
                    if token in text:
                        disallowed_policy_text_rows.append({"path": rel, "value": token})
                if CLAIM_LANE_KEY_PATTERN.search(text):
                    claim_lane_key_rows.append({"path": rel, "keypath": "raw_text"})

    return {
        "scanned_file_count": int(scanned_file_count),
        "claim_lane_key_rows": claim_lane_key_rows,
        "disallowed_policy_rows": disallowed_policy_rows,
        "disallowed_policy_text_rows": disallowed_policy_text_rows,
    }


def build_report(
    *,
    repo_root: Path,
    sim_source_path: Path,
    policy_ids_manifest_path: Path,
    claim_surface_lock_path: Path,
    claim_manifest_paths: list[str],
    claim_lineage_globs: list[str],
    explore_output_roots: list[Path],
) -> dict[str, Any]:
    files = _discover_claim_surface_files(
        repo_root=repo_root,
        claim_manifest_paths=claim_manifest_paths,
        claim_lineage_globs=claim_lineage_globs,
    )
    snapshot_now = _read_claim_surface_snapshot(repo_root=repo_root, files=files)
    lock_payload = _load_json(claim_surface_lock_path)
    if str(lock_payload.get("schema_id") or "") != "v21_claim_surface_lock_v1":
        raise ValueError("Claim-surface lock schema_id must be v21_claim_surface_lock_v1")
    lock_snapshot = lock_payload.get("snapshot") or {}
    if not isinstance(lock_snapshot, Mapping):
        raise ValueError("Claim-surface lock snapshot must be an object")
    lock_snapshot_str = {str(k): str(v) for k, v in lock_snapshot.items()}
    lock_hash = str(lock_payload.get("snapshot_hash_sha256") or "")
    if lock_hash != f"sha256:{_canonical_hash(lock_snapshot_str)}":
        raise ValueError("Claim-surface lock snapshot_hash_sha256 does not match lock snapshot contents")

    forbidden_surface_rows = _scan_claim_surface_forbidden_tokens(repo_root=repo_root, files=files)
    sim_source = sim_source_path.read_text(encoding="utf-8")
    claim_policy_assign_rows = _scan_v21_source_claim_policy_ids(sim_source)
    disallowed_source_claim_policy_rows = [
        row for row in claim_policy_assign_rows if str(row["value"]).startswith(DISALLOWED_CLAIM_POLICY_PREFIXES)
    ]
    claim_lane_token_present_in_source = "claim_lane_id" in sim_source
    claim_gate_policy_scope_ok = _expected_v21_claim_gate_policy_scope_ok(claim_policy_assign_rows)

    policy_ids_payload = _load_json(policy_ids_manifest_path)
    disallowed_claim_policy_ids = _load_disallowed_claim_policy_ids(policy_ids_payload)
    disallowed_claim_policy_ids.update(_collect_disallowed_claim_policy_ids_from_files(files))
    disallowed_claim_policy_ids.update(row["value"] for row in disallowed_source_claim_policy_rows)

    explore_scan = _scan_explore_outputs(
        repo_root=repo_root,
        explore_output_roots=explore_output_roots,
        disallowed_claim_policy_ids=disallowed_claim_policy_ids,
    )

    snapshot_keys_now = set(snapshot_now.keys())
    snapshot_keys_lock = set(lock_snapshot_str.keys())
    snapshot_missing = sorted(snapshot_keys_lock - snapshot_keys_now)
    snapshot_added = sorted(snapshot_keys_now - snapshot_keys_lock)
    snapshot_changed = sorted(
        key for key in snapshot_keys_now & snapshot_keys_lock if snapshot_now[key] != lock_snapshot_str[key]
    )

    hard_checks = {
        "claim_surface_lock_present_hard_check_pass": bool(claim_surface_lock_path.exists()),
        "claim_surface_lock_schema_hard_check_pass": str(lock_payload.get("schema_id") or "") == "v21_claim_surface_lock_v1",
        "claim_surface_snapshot_matches_lock_hard_check_pass": (
            len(snapshot_missing) == 0 and len(snapshot_added) == 0 and len(snapshot_changed) == 0
        ),
        "claim_surface_no_v21_artifact_reference_hard_check_pass": len(forbidden_surface_rows) == 0,
        "v21_source_no_v19_claim_policy_id_hard_check_pass": len(disallowed_source_claim_policy_rows) == 0,
        "v21_claim_gate_policy_scope_hard_check_pass": bool(claim_gate_policy_scope_ok),
        "v21_source_no_claim_lane_id_token_hard_check_pass": not claim_lane_token_present_in_source,
        "explore_output_roots_non_empty_hard_check_pass": len(explore_output_roots) > 0,
        "explore_outputs_no_claim_lane_id_contamination_hard_check_pass": (
            len(explore_scan["claim_lane_key_rows"]) == 0
        ),
        "explore_outputs_no_v19_claim_policy_id_contamination_hard_check_pass": (
            len(explore_scan["disallowed_policy_rows"]) == 0 and len(explore_scan["disallowed_policy_text_rows"]) == 0
        ),
    }
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    fail_closed_reasons: list[str] = []
    if not hard_checks["claim_surface_snapshot_matches_lock_hard_check_pass"]:
        fail_closed_reasons.append("claim-lane surface drift detected (lock mismatch)")
    if not hard_checks["claim_surface_no_v21_artifact_reference_hard_check_pass"]:
        fail_closed_reasons.append("claim-surface contamination detected (v21 token in v19 claim surfaces)")
    if not hard_checks["v21_source_no_v19_claim_policy_id_hard_check_pass"]:
        fail_closed_reasons.append("v21 source contains disallowed v19/p19 claim policy id")
    if not hard_checks["v21_claim_gate_policy_scope_hard_check_pass"]:
        fail_closed_reasons.append("v21 claim-gate policy id scope drifted from explore-only boundary id")
    if not hard_checks["v21_source_no_claim_lane_id_token_hard_check_pass"]:
        fail_closed_reasons.append("v21 source contains claim_lane_id token")
    if not hard_checks["explore_output_roots_non_empty_hard_check_pass"]:
        fail_closed_reasons.append("no explore output roots provided for contamination scan")
    if not hard_checks["explore_outputs_no_claim_lane_id_contamination_hard_check_pass"]:
        fail_closed_reasons.append("explore outputs contaminated with claim-lane key")
    if not hard_checks["explore_outputs_no_v19_claim_policy_id_contamination_hard_check_pass"]:
        fail_closed_reasons.append("explore outputs contaminated with disallowed claim policy id")

    return {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "policy_id": POLICY_ID,
        "scope": dict(SECTION8_SCOPE),
        "interpretation_scope": {
            "level": "A",
            "target": 1,
            "scope": "claim_lane_boundary_enforcement",
            "non_promotion": True,
        },
        "inputs": {
            "sim_source_path": str(sim_source_path),
            "sim_source_hash_sha256": f"sha256:{_sha256_path(sim_source_path)}",
            "policy_ids_manifest_path": str(policy_ids_manifest_path),
            "policy_ids_manifest_hash_sha256": f"sha256:{_sha256_path(policy_ids_manifest_path)}",
            "claim_surface_lock_path": str(claim_surface_lock_path),
            "claim_surface_lock_hash_sha256": f"sha256:{_sha256_path(claim_surface_lock_path)}",
            "explore_output_roots": [str(p) for p in explore_output_roots],
            "claim_surface_file_count": len(files),
        },
        "claim_surface_lock_compare": {
            "snapshot_hash_sha256_current": f"sha256:{_canonical_hash(snapshot_now)}",
            "snapshot_hash_sha256_lock": str(lock_hash),
            "snapshot_missing_keys": snapshot_missing,
            "snapshot_added_keys": snapshot_added,
            "snapshot_changed_keys": snapshot_changed,
        },
        "disallowed_claim_policy_ids": sorted(disallowed_claim_policy_ids),
        "source_claim_policy_assignments": claim_policy_assign_rows,
        "violations": {
            "claim_surface_forbidden_token_rows": forbidden_surface_rows,
            "source_disallowed_claim_policy_rows": disallowed_source_claim_policy_rows,
            "source_claim_lane_id_token_present": claim_lane_token_present_in_source,
            "explore_claim_lane_key_rows": explore_scan["claim_lane_key_rows"],
            "explore_disallowed_policy_rows": explore_scan["disallowed_policy_rows"],
            "explore_disallowed_policy_text_rows": explore_scan["disallowed_policy_text_rows"],
        },
        "scan_summary": {
            "claim_surface_files_scanned": len(files),
            "explore_surface_units_scanned": int(explore_scan["scanned_file_count"]),
        },
        "fail_closed_reasons": fail_closed_reasons,
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    compare = payload.get("claim_surface_lock_compare") or {}
    scan = payload.get("scan_summary") or {}
    fail_reasons = payload.get("fail_closed_reasons") or []
    lines = [
        "# Paper-21 Section-8 Claim-Lane Boundary Gate",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Claim Surface Lock",
        f"- snapshot_hash_sha256_current: `{compare.get('snapshot_hash_sha256_current')}`",
        f"- snapshot_hash_sha256_lock: `{compare.get('snapshot_hash_sha256_lock')}`",
        f"- snapshot_missing_keys: `{compare.get('snapshot_missing_keys')}`",
        f"- snapshot_added_keys: `{compare.get('snapshot_added_keys')}`",
        f"- snapshot_changed_keys: `{compare.get('snapshot_changed_keys')}`",
        "",
        "## Scan Summary",
        f"- claim_surface_files_scanned: `{scan.get('claim_surface_files_scanned')}`",
        f"- explore_surface_units_scanned: `{scan.get('explore_surface_units_scanned')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    if fail_reasons:
        lines.extend(["", "## Fail-Closed Reasons"])
        for reason in fail_reasons:
            lines.append(f"- {reason}")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Section-8 boundary only: enforce v19 claim-lane seal and keep v21 explore outputs uncontaminated.",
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
    p = sub.add_parser("build-report", help="Build Section-8 claim-lane boundary report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--sim-source", type=Path, default=Path(DEFAULT_SIM_SOURCE))
    p.add_argument("--policy-ids-manifest", type=Path, default=Path(DEFAULT_POLICY_IDS_MANIFEST))
    p.add_argument("--claim-surface-lock", type=Path, default=Path(DEFAULT_CLAIM_SURFACE_LOCK))
    p.add_argument("--claim-manifest-path", type=str, action="append", default=list(DEFAULT_CLAIM_MANIFEST_PATHS))
    p.add_argument("--claim-lineage-glob", type=str, action="append", default=list(DEFAULT_CLAIM_LINEAGE_GLOBS))
    p.add_argument("--explore-output-root", type=Path, action="append", default=[])
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    sim_source = _resolve(args.sim_source, repo_root=repo_root)
    policy_manifest = _resolve(args.policy_ids_manifest, repo_root=repo_root)
    claim_surface_lock = _resolve(args.claim_surface_lock, repo_root=repo_root)
    explore_roots = [_resolve(path, repo_root=repo_root) for path in args.explore_output_root]
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        repo_root=repo_root,
        sim_source_path=sim_source,
        policy_ids_manifest_path=policy_manifest,
        claim_surface_lock_path=claim_surface_lock,
        claim_manifest_paths=list(args.claim_manifest_path),
        claim_lineage_globs=list(args.claim_lineage_glob),
        explore_output_roots=explore_roots,
    )
    _write_json(out_dir / "reports" / "v21_section8_claim_lane_boundary_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section8_claim_lane_boundary_v1.md", _build_markdown(payload))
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
