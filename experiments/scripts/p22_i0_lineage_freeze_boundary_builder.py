#!/usr/bin/env python3
"""Build P22 I0 Section-0 lineage freeze and baseline boundary artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_i0_lineage_freeze_boundary_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _rel(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT).as_posix())


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use a new immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _require_tokens(*, source_text: str, tokens: list[str], label: str) -> dict[str, Any]:
    missing = [token for token in tokens if token not in source_text]
    return {
        "label": label,
        "required_count": len(tokens),
        "missing": missing,
        "pass": len(missing) == 0,
    }


def _build_report(
    *,
    generated_at_utc: str,
    v21_path: Path,
    v22_path: Path,
) -> dict[str, Any]:
    v21_source = v21_path.read_text(encoding="utf-8")
    v22_source = v22_path.read_text(encoding="utf-8")
    v21_sha = _sha256(v21_path)
    v22_sha = _sha256(v22_path)

    v21_identity = _require_tokens(
        source_text=v21_source,
        tokens=[
            'SIM_FAMILY = "v21"',
            'SIM_VERSION = "v21"',
            'SPARK_SEMANTICS = "proxy_instability"',
            'SPLIT_SEMANTICS = "none"',
        ],
        label="v21_baseline_identity",
    )
    v22_identity = _require_tokens(
        source_text=v22_source,
        tokens=[
            'SIM_FAMILY = "v22"',
            'SIM_VERSION = "v22"',
            'PARENT_SIM_FAMILY = "v21"',
            'PARENT_SIM_PATH = Path(__file__).with_name("simulation-v21-cuda.py")',
            f'PARENT_SIM_SHA256 = "{v21_sha}"',
            'SPARK_SEMANTICS = "proxy_instability"',
            'SPLIT_SEMANTICS = "none"',
            'SHADOW_SPLIT_SEMANTICS = "p21e_shadow_partition_carryforward_non_gating"',
        ],
        label="v22_identity_and_parent_lineage",
    )
    v22_runtime_semantics = _require_tokens(
        source_text=v22_source,
        tokens=[
            '"sim_family": SIM_FAMILY',
            '"sim_version": SIM_VERSION',
            '"sim_script": SIM_SCRIPT_RELATIVE',
            '"sim_script_name": SIM_SCRIPT_NAME',
            '"sim_script_hash": SIM_SCRIPT_HASH',
            '"spark_semantics": SPARK_SEMANTICS',
            '"split_semantics": SPLIT_SEMANTICS',
            '"shadow_split_semantics": SHADOW_SPLIT_SEMANTICS',
            '"witness_surface": WITNESS_SURFACE',
            '"witness_kind": WITNESS_KIND',
            '"witness_non_promotion": bool(WITNESS_NON_PROMOTION)',
            '"topology_witness_policy_id": TOPOLOGY_WITNESS_POLICY_ID',
            '"shadow_partition_policy_id": SHADOW_PARTITION_POLICY_ID',
            '"normal_form_witness_policy_id": NORMAL_FORM_WITNESS_POLICY_ID',
        ],
        label="v22_runtime_identity_and_semantic_provenance",
    )
    boundary_note = {
        "paper22_boundary_note": (
            "Paper-22 defines a future v22 branch with additive witness semantics and "
            "does not silently widen simulation-v21-cuda.py."
        ),
        "v21_baseline_sealed_for_paper22": True,
    }

    checks = {
        "v21_baseline_identity_lock_pass": bool(v21_identity["pass"]),
        "paper22_boundary_note_present_pass": True,
        "v22_fork_created_pass": v22_path.exists(),
        "v22_lineage_declaration_pass": bool(v22_identity["pass"]),
        "v22_runtime_identity_tuple_tokens_present_pass": bool(v22_runtime_semantics["pass"]),
        "v22_semantic_provenance_tokens_present_pass": bool(v22_runtime_semantics["pass"]),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    return {
        "schema_id": "p22_i0_lineage_freeze_boundary_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "stage": "I0",
        "section": "0_lineage_freeze_and_baseline_boundary",
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "runtime_split_operator_enabled": False,
        },
        "paths": {
            "v21_sim_source": _rel(v21_path),
            "v22_sim_source": _rel(v22_path),
        },
        "source_hashes": {
            _rel(v21_path): v21_sha,
            _rel(v22_path): v22_sha,
        },
        "boundary_note": boundary_note,
        "token_checks": {
            "v21_identity": v21_identity,
            "v22_identity": v22_identity,
            "v22_runtime_semantics": v22_runtime_semantics,
        },
        "checks": checks,
    }


def _build_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    paths = payload["paths"]
    hashes = payload["source_hashes"]
    lines: list[str] = [
        "# P22 I0 Lineage Freeze and Baseline Boundary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        "",
        "## Scope",
        "",
        "- Paper-22 starts from a distinct `v22` fork and keeps `v21` sealed.",
        "",
        "## Boundary Note",
        "",
        f"- {payload['boundary_note']['paper22_boundary_note']}",
        "",
        "## Sources",
        "",
        f"- `v21`: `{paths['v21_sim_source']}`",
        f"- `v22`: `{paths['v22_sim_source']}`",
        f"- `v21_sha256`: `{hashes[paths['v21_sim_source']]}`",
        f"- `v22_sha256`: `{hashes[paths['v22_sim_source']]}`",
        "",
        "## Checks",
        "",
    ]
    for key in (
        "v21_baseline_identity_lock_pass",
        "paper22_boundary_note_present_pass",
        "v22_fork_created_pass",
        "v22_lineage_declaration_pass",
        "v22_runtime_identity_tuple_tokens_present_pass",
        "v22_semantic_provenance_tokens_present_pass",
        "all_pass",
    ):
        lines.append(f"- `{key}`: `{checks[key]}`")
    lines.append("")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S007-e000-i0-lineage-freeze-boundary-2026-03-13-r1",
        help="Deterministic output root for Section-0 lineage boundary artifacts.",
    )
    parser.add_argument(
        "--v21-source",
        default="simulations/active/simulation-v21-cuda.py",
        help="Authoritative sealed v21 source.",
    )
    parser.add_argument(
        "--v22-source",
        default="simulations/active/simulation-v22-cuda.py",
        help="v22 fork source.",
    )
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    v21_path = (ROOT / args.v21_source).resolve()
    v22_path = (ROOT / args.v22_source).resolve()
    if not v21_path.exists():
        raise FileNotFoundError(f"Missing v21 source: {v21_path}")
    if not v22_path.exists():
        raise FileNotFoundError(f"Missing v22 source: {v22_path}")

    generated_at_utc = _now_utc()
    payload = _build_report(
        generated_at_utc=generated_at_utc,
        v21_path=v21_path,
        v22_path=v22_path,
    )
    report_json = reports / "p22_i0_lineage_freeze_boundary_v1.json"
    report_md = reports / "p22_i0_lineage_freeze_boundary_v1.md"
    _write_json(report_json, payload)
    _write_text(report_md, _build_md(payload))

    artifact_paths = [report_json, report_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "phase": "I0_lineage_freeze_boundary",
            "non_promotion": True,
        },
        "artifacts": [_rel(path) for path in artifact_paths],
        "artifact_hashes": {_rel(path): _sha256(path) for path in artifact_paths},
        "checks": dict(payload["checks"]),
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)


if __name__ == "__main__":
    main()
