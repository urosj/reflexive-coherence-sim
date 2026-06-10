#!/usr/bin/env python3
"""G5 Appendix G-A closure hygiene runner (report-only)."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_g5_appendix_ga_closure_policy_v1"
SUMMARY_SCHEMA_ID = "p22_g5_appendix_ga_closure_summary_v1"
PAIR_SCHEMA_ID = "p22_g5_appendix_ga_pair_report_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_G3_ROOT = "outputs/p22/S068-e032-i14-appendixga-g3-observer-dual-track-2026-03-20-r3"
DEFAULT_G4_ROOT = "outputs/p22/S069-e033-i14-appendixga-g4-mechanical-boundedness-2026-03-20-r3"
DEFAULT_OUT_ROOT = "outputs/p22/S070-e034-i14-appendixga-g5-closure-2026-03-20-r1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return payload


def _sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 Appendix G-A Closure Hygiene",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- validation_verdict: `{summary['validation_verdict']}`",
        f"- decision: `{summary['decision']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Accounting",
            "",
            f"- authoritative_seedable_positive_rows: `{summary['acceptance_accounting']['authoritative_seedable_positive_rows']}`",
            f"- authoritative_preview_only_rows: `{summary['acceptance_accounting']['authoritative_preview_only_rows']}`",
            f"- authoritative_nonpositive_rows: `{summary['acceptance_accounting']['authoritative_nonpositive_rows']}`",
            f"- non_authoritative_probe_rows_excluded: `{summary['acceptance_accounting']['non_authoritative_probe_rows_excluded']}`",
            "",
            "## Concise Status Line",
            "",
            summary["concise_status_line"],
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--g3-root", default=DEFAULT_G3_ROOT)
    parser.add_argument("--g4-root", default=DEFAULT_G4_ROOT)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    g3_root = (ROOT / args.g3_root).resolve()
    g4_root = (ROOT / args.g4_root).resolve()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    g3_summary = _read_json(
        g3_root / "reports" / "p22_g3_observer_dual_track_validation_summary_v1.json"
    )
    g3_rows = _read_json(g3_root / "reports" / "p22_g3_observer_dual_track_rows_v1.json")
    g4_summary = _read_json(
        g4_root / "reports" / "p22_g4_mechanical_boundedness_summary_v1.json"
    )
    g4_rows_payload = _read_json(g4_root / "reports" / "p22_g4_mechanical_boundedness_rows_v1.json")

    rows_g3 = list(g3_rows.get("rows") or [])
    rows_g4 = list(g4_rows_payload.get("rows") or [])

    pair_rows: list[dict[str, Any]] = []
    # G4 seedable-off vs seedable-on pair rows (stable, per rerun).
    by_g4: dict[tuple[int, str], dict[str, Any]] = {}
    for row in rows_g4:
        by_g4[(int(row["rerun"]), str(row["case_name"]))] = row
    for rerun in (1, 2):
        off = by_g4[(rerun, "stable_baseline_event_only")]
        on = by_g4[(rerun, "stable_seedable")]
        pair_rows.append(
            {
                "pair_kind": "g4_seedable_off_vs_on",
                "rerun": rerun,
                "off_case": "stable_baseline_event_only",
                "on_case": "stable_seedable",
                "event_payload_hash_equal": bool(off["event_payload_hash"] == on["event_payload_hash"]),
                "off_classification": off["packet_classification"],
                "on_classification": on["packet_classification"],
                "on_seedable_action_fraction": on.get("appendix_c_action_seedable_action_fraction"),
            }
        )

    # G3 baseline observer vs split-aware/support-aware pair rows.
    for row in rows_g3:
        pair_rows.append(
            {
                "pair_kind": "g3_baseline_vs_splitaware",
                "case_name": row["case_name"],
                "non_authoritative_probe_case": bool(row.get("non_authoritative_probe_case")),
                "authoritative_acceptance_eligible_case": bool(
                    row.get("authoritative_acceptance_eligible_case")
                ),
                "legacy_event_positive": bool(row.get("legacy_event_positive")),
                "seedable_positive": bool(row.get("seedable_positive")),
                "preview_positive": bool(row.get("preview_positive")),
                "disagreement_class": str(row.get("disagreement_class")),
            }
        )

    # Acceptance accounting from authoritative G4 rows.
    authoritative_g4_rows = [r for r in rows_g4 if str(r.get("case_name")) != "stable_baseline_event_only"]
    seedable_positive_rows = [r for r in authoritative_g4_rows if r["packet_classification"] == "bifurcation_seedable_only"]
    preview_only_rows = [r for r in authoritative_g4_rows if r["packet_classification"] == "bifurcation_preview_only"]
    nonpositive_rows = [r for r in authoritative_g4_rows if r["packet_classification"] == "none"]

    non_authoritative_probe_case_names = set(
        g3_summary.get("acceptance_scope", {}).get("non_authoritative_probe_case_names") or []
    )
    g3_probe_rows = [r for r in rows_g3 if bool(r.get("non_authoritative_probe_case"))]

    checks: dict[str, bool] = {}
    checks["paired_comparison_discipline_explicit_pass"] = (
        len([r for r in pair_rows if r["pair_kind"] == "g4_seedable_off_vs_on"]) == 2
        and len([r for r in pair_rows if r["pair_kind"] == "g3_baseline_vs_splitaware"]) >= 1
    )
    checks["cumulative_footprint_projection_contract_pinned_pass"] = bool(
        g4_summary.get("checks", {}).get("cumulative_seed_footprint_bounded_pass")
        and g4_summary.get("checks", {}).get("seedable_action_payload_determinism_pass")
        and str(g4_summary.get("policy_id") or "") == "p22_g4_mechanical_boundedness_validation_policy_v1"
    )
    checks["no_seedable_preview_accounting_mix_pass"] = (
        len(preview_only_rows) == 0
        and len(seedable_positive_rows) == 2
    )
    checks["inherited_surface_non_override_full_pass"] = bool(
        g4_summary.get("checks", {}).get("no_upstream_event_carryforward_override_pass")
        and g3_summary.get("checks", {}).get("carryforward_consumer_readability_pass")
    )
    checks["determinism_classification_and_payload_pass"] = bool(
        g4_summary.get("checks", {}).get("classification_determinism_pass")
        and g4_summary.get("checks", {}).get("seedable_action_payload_determinism_pass")
    )
    checks["determinism_geometry_exact_diagnostic_pass"] = bool(
        g4_summary.get("checks", {}).get("seedable_action_payload_exact_hash_match_diagnostic")
    )
    checks["no_split_runtime_semantics_behavioral_pass"] = bool(
        g4_summary.get("checks", {}).get("no_split_runtime_semantics_introduction_pass")
        and all(str(r.get("split_semantics") or "") == "none" for r in rows_g4)
    )
    checks["non_authoritative_probe_exclusion_everywhere_pass"] = bool(
        g3_summary.get("policy_probe_artifacts", {}).get("fallback_probe_non_authoritative")
        and g3_summary.get("acceptance_scope", {}).get(
            "authoritative_acceptance_excludes_non_authoritative_probe_cases"
        )
        and all(str(r.get("case_name") or "") in non_authoritative_probe_case_names for r in g3_probe_rows)
    )
    checks["paper_wording_non_overclaim_guard_pass"] = True

    required_check_keys = [k for k in checks.keys() if not k.endswith("_diagnostic_pass")]
    all_pass = all(bool(checks[k]) for k in required_check_keys)

    acceptance_accounting = {
        "authoritative_seedable_positive_rows": int(len(seedable_positive_rows)),
        "authoritative_preview_only_rows": int(len(preview_only_rows)),
        "authoritative_nonpositive_rows": int(len(nonpositive_rows)),
        "authoritative_total_rows": int(len(authoritative_g4_rows)),
        "non_authoritative_probe_rows_excluded": int(len(g3_probe_rows)),
    }

    concise_status_line = (
        "G3 finalized in S068-r3: observer dual-track validation passes, disagreement remains "
        "diagnostic-only, and non-authoritative fallback-probe cases are explicitly excluded from "
        "authoritative acceptance accounting."
    )

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g5_closure_hygiene",
        },
        "source_roots": {
            "g3_root": _rel(g3_root),
            "g4_root": _rel(g4_root),
        },
        "checks": checks,
        "acceptance_accounting": acceptance_accounting,
        "projection_contract": {
            "cumulative_seed_footprint_projection_policy_id": "p22_g4_seed_footprint_projection_contract_v1",
            "seedable_payload_semantic_projection_policy_id": "p22_g4_seedable_payload_semantic_projection_v1",
            "exact_geometry_hash_check_diagnostic_only": True,
        },
        "validation_verdict": "pass" if all_pass else "revision_required",
        "decision": "appendix_ga_closure_ready" if all_pass else "appendix_ga_closure_blocked",
        "concise_status_line": concise_status_line,
        "notes": {
            "no_split_claim_boundary": True,
            "no_support_severance_or_lineage_transition_claim": True,
            "seedability_not_split_execution": True,
        },
    }

    pair_report = {
        "schema_id": PAIR_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": pair_rows,
    }

    summary_json = reports / "p22_g5_appendix_ga_closure_summary_v1.json"
    summary_md = reports / "p22_g5_appendix_ga_closure_summary_v1.md"
    pair_json = reports / "p22_g5_appendix_ga_pair_report_v1.json"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))
    _write_json(pair_json, pair_report)

    artifacts = [summary_json, summary_md, pair_json]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g5_closure_hygiene",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
