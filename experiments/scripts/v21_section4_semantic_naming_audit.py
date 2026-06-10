#!/usr/bin/env python3
"""Paper-21 Section-4 semantic naming audit (spark/split language discipline)."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section4_semantic_naming_audit_v1"
POLICY_ID = "v21_section4_semantic_naming_audit_v1"
REQUIRED_THREE_WAY_TOKENS: tuple[str, ...] = (
    "formal_paper_spark",
    "simulator_spark_proxy",
    "p20_phenomenology_spark_tension_language",
)
REQUIRED_THREE_WAY_TOKEN_FILES: tuple[str, ...] = (
    "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
    "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
)
INTENTIONAL_THREE_WAY_TOKEN_OPTIONAL_FILES: tuple[str, ...] = (
    "experiments/scripts/v21_section7_consumer_compat.py",
)

BANNED_IDENTIFIERS: frozenset[str] = frozenset(
    {
        "spark_detected",
        "spark_event",
        "formal_split",
        "basin_birth",
        "basinbirth",
        "attractor_count",
        "attractorcount",
    }
)
BANNED_SUBSTRINGS: tuple[str, ...] = (
    "basin_birth",
    "basinbirth",
    "attractor_count",
    "certified_split",
    "formal_spark",
)

KNOWN_BARE_SPARK_KEYS: frozenset[str] = frozenset(
    {
        "spark_birth_sparks_min",
        "spark_rel_det_thresh",
        "spark_rel_grad_thresh",
        "spark_softness",
        "spark_soft",
        "spark_pixels_t",
        "spark_score_mean",
        "spark_score_max",
        "spark_score_mean_t",
        "spark_score_max_t",
        "spark_threshold_affine_formula",
        "spark_threshold_formula",
        "spark_threshold_policy_id",
        "spark_threshold_policy_hash",
        "spark_threshold_policy_hash_canonicalization",
        "spark_threshold_base",
        "spark_threshold_closure_slope",
        "closure_sparks_factor",
        "sparks_factor_t",
    }
)

DEFAULT_SCAN_FILES: tuple[str, ...] = (
    "simulations/active/simulation-v21-cuda.py",
    "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
    "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
    "experiments/scripts/v21_section1_compat_contract.py",
    "experiments/scripts/v21_section2_runner_audit.py",
    "experiments/scripts/v21_section3_spark_path_inventory.py",
    "experiments/scripts/v21_section7_consumer_compat.py",
    "experiments/scripts/v21_guardrails.py",
)
REQUIRED_INTERPRETATION_SCOPE_FILES: tuple[str, ...] = (
    "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
    "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
    "experiments/scripts/v21_section7_consumer_compat.py",
)
REQUIRED_INTERPRETATION_SCOPE_TOKENS: frozenset[str] = frozenset(
    {"interpretation_scope", "level", "target"}
)

STRING_LITERAL_RE = re.compile(r'["\']([A-Za-z_][A-Za-z0-9_]*)["\']')


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _find_literal_identifiers(text: str) -> set[str]:
    return {str(m.group(1)) for m in STRING_LITERAL_RE.finditer(text)}


def _is_bare_spark_identifier(identifier: str) -> bool:
    ident = str(identifier)
    low = ident.lower()
    if not re.match(r"^[a-z][a-z0-9_]*$", ident):
        return False
    if not (
        low.startswith("spark")
        or low.startswith("sparks_")
        or low.startswith("closure_sparks")
    ):
        return False
    if ident == "spark":
        return False
    if "spark_proxy" in low:
        return False
    if ident in {"spark_semantics"}:
        return False
    if ident in {
        "formal_paper_spark",
        "simulator_spark_proxy",
        "p20_phenomenology_spark_tension_language",
        "spark_semantics_lock",
        "spark_claim_requires_switch_edges",
    }:
        return False
    return True


def _decision_for_identifier(identifier: str) -> dict[str, str]:
    if identifier in KNOWN_BARE_SPARK_KEYS:
        return {
            "decision": "preserve_with_explicit_metadata_qualification",
            "rationale": (
                "Historical/diagnostic spark key retained; interpretation is constrained by "
                "spark_semantics='proxy_instability' and split_semantics lock."
            ),
        }
    return {
        "decision": "unresolved",
        "rationale": "Bare spark identifier not in reviewed allowlist.",
    }


def build_audit(*, repo_root: Path, scan_files: list[Path]) -> dict[str, Any]:
    scan_rows: list[dict[str, Any]] = []
    all_literal_ids: set[str] = set()
    three_way_token_files: list[str] = []
    interpretation_scope_present_files: list[str] = []
    interpretation_scope_missing_files: list[dict[str, Any]] = []
    required_scope_files = set(REQUIRED_INTERPRETATION_SCOPE_FILES)
    required_three_way_files = set(REQUIRED_THREE_WAY_TOKEN_FILES)
    required_three_way_files_scanned: list[str] = []
    required_three_way_missing_files: list[str] = []

    for path in scan_files:
        rel = path.resolve().relative_to(repo_root.resolve()).as_posix()
        text = path.read_text(encoding="utf-8")
        literal_ids = _find_literal_identifiers(text)
        all_literal_ids.update(literal_ids)
        token_hits = [tok for tok in REQUIRED_THREE_WAY_TOKENS if tok in text]
        if len(token_hits) == len(REQUIRED_THREE_WAY_TOKENS):
            three_way_token_files.append(rel)
        if rel in required_three_way_files:
            required_three_way_files_scanned.append(rel)
            if len(token_hits) != len(REQUIRED_THREE_WAY_TOKENS):
                required_three_way_missing_files.append(rel)
        interpretation_scope_tokens_present = REQUIRED_INTERPRETATION_SCOPE_TOKENS.issubset(literal_ids)
        if rel in required_scope_files:
            if interpretation_scope_tokens_present:
                interpretation_scope_present_files.append(rel)
            else:
                interpretation_scope_missing_files.append(
                    {
                        "path": rel,
                        "missing_tokens": sorted(REQUIRED_INTERPRETATION_SCOPE_TOKENS - set(literal_ids)),
                    }
                )
        scan_rows.append(
            {
                "path": rel,
                "literal_identifier_count": len(literal_ids),
                "three_way_token_hits": token_hits,
                "interpretation_scope_tokens_present": interpretation_scope_tokens_present,
            }
        )

    # Section-4 naming discipline is about runtime/report field names; use string-literal identifiers only.
    all_ids = sorted(all_literal_ids)
    banned_hits = sorted(
        {
            ident
            for ident in all_ids
            if ident in BANNED_IDENTIFIERS or any(token in ident.lower() for token in BANNED_SUBSTRINGS)
        }
    )
    bare_spark_ids = sorted({ident for ident in all_ids if _is_bare_spark_identifier(ident)})
    decisions: list[dict[str, str]] = []
    unresolved: list[str] = []
    for ident in bare_spark_ids:
        decision = _decision_for_identifier(ident)
        row = {"identifier": ident, **decision}
        decisions.append(row)
        if decision["decision"] == "unresolved":
            unresolved.append(ident)

    hard_checks = {
        "no_banned_claim_like_identifiers_hard_check_pass": len(banned_hits) == 0,
        "bare_spark_identifier_decisions_complete_hard_check_pass": len(unresolved) == 0,
        "three_way_semantics_tokens_present_hard_check_pass": len(required_three_way_missing_files) == 0,
        "interpretation_scope_level_target_present_hard_check_pass": len(interpretation_scope_missing_files) == 0,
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
            "section": "section4_naming_semantics",
        },
        "scan_files": [row["path"] for row in scan_rows],
        "scan_rows": scan_rows,
        "bare_spark_identifiers": bare_spark_ids,
        "bare_spark_identifier_decisions": decisions,
        "banned_identifier_hits": banned_hits,
        "three_way_semantics_token_files": sorted(three_way_token_files),
        "three_way_semantics_required_files": list(REQUIRED_THREE_WAY_TOKEN_FILES),
        "three_way_semantics_required_files_scanned": sorted(required_three_way_files_scanned),
        "three_way_semantics_required_files_missing": sorted(required_three_way_missing_files),
        "three_way_semantics_optional_files": list(INTENTIONAL_THREE_WAY_TOKEN_OPTIONAL_FILES),
        "three_way_semantics_asymmetry_note": (
            "Section-7 compatibility reports carry interpretation_scope metadata but are intentionally not "
            "required to duplicate the full three-way semantic vocabulary."
        ),
        "interpretation_scope_required_files": list(REQUIRED_INTERPRETATION_SCOPE_FILES),
        "interpretation_scope_present_files": sorted(interpretation_scope_present_files),
        "interpretation_scope_missing_files": interpretation_scope_missing_files,
        "hard_checks": hard_checks,
    }


def _build_markdown(payload: dict[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    lines = [
        "# Paper-21 Section-4 Semantic Naming Audit",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Three-Way Scope Policy",
            f"- required_files: `{payload.get('three_way_semantics_required_files')}`",
            f"- required_files_missing: `{payload.get('three_way_semantics_required_files_missing')}`",
            f"- optional_files: `{payload.get('three_way_semantics_optional_files')}`",
            f"- note: {payload.get('three_way_semantics_asymmetry_note')}",
        ]
    )
    lines.extend(["", "## Bare Spark Decisions"])
    for row in payload.get("bare_spark_identifier_decisions") or []:
        lines.append(
            f"- `{row.get('identifier')}` => `{row.get('decision')}` ({row.get('rationale')})"
        )
    return "\n".join(lines)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-report", help="Build Section-4 semantic naming audit report.")
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--scan-file", type=Path, action="append", default=[])
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    configured = list(args.scan_file) if args.scan_file else [Path(p) for p in DEFAULT_SCAN_FILES]
    scan_files = [_resolve(path, repo_root=repo_root) for path in configured]
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_audit(repo_root=repo_root, scan_files=scan_files)
    _write_json(out_dir / "reports" / "v21_section4_semantic_naming_audit_v1.json", payload)
    _write_text(
        out_dir / "reports" / "v21_section4_semantic_naming_audit_v1.md",
        _build_markdown(payload),
    )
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
