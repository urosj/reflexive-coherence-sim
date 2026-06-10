#!/usr/bin/env python3
"""H5 Appendix H-A authoritative closure packaging runner."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

POLICY_ID = "p22_h5_appendix_ha_closure_policy_v1"
SUMMARY_SCHEMA_ID = "p22_h5_appendix_ha_closure_summary_v1"
ACCEPTANCE_SCHEMA_ID = "p22_h5_appendix_ha_acceptance_report_v1"
DIVERGENCE_SCHEMA_ID = "p22_h5_appendix_ha_divergence_report_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_H0_ROOT = "outputs/p22/S073-e035-i15-appendixha-h0-boundary-lock-2026-03-20-r2"
DEFAULT_H1_ROOT = "outputs/p22/S075-e036-i15-appendixha-h1-instrumentation-policy-lock-2026-03-20-r1"
DEFAULT_H2_ROOT = "outputs/p22/S076-e037-i15-appendixha-h2-runtime-wiring-2026-03-20-r1"
DEFAULT_H3_ROOT = "outputs/p22/S086-e042-i15-appendixha-h3-strict-dual-track-postfix-2026-03-20-r1"
DEFAULT_H4_ROOT = "outputs/p22/S089-e045-i15-appendixha-h4-semantic-reinterpretation-closure-2026-03-20-r1"
DEFAULT_H4_CELL1_ROOT = "outputs/p22/S088-e044-i15-appendixha-h4-semantic-reinterpretation-cell1-2026-03-20-r1"
DEFAULT_H4_CELL4_ROOT = "outputs/p22/S087-e043-i15-appendixha-h4-semantic-reinterpretation-2026-03-20-r1"
DEFAULT_H4_DET_ROOT = "outputs/p22/S094-e046-i15-appendixha-h4-determinism-boundedness-2026-03-21-r2"
DEFAULT_OUT_ROOT = "outputs/p22/S095-e047-i15-appendixha-h5-closure-2026-03-21-r1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {path}")
    return payload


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


def _summary_md(summary: dict[str, Any], acceptance: dict[str, Any]) -> str:
    lines = [
        "# P22 Appendix H-A H5 Closure",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- validation_verdict: `{summary['validation_verdict']}`",
        f"- decision: `{summary['decision']}`",
        "",
        "## H5 Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Acceptance Criteria", ""])
    for row in acceptance["rows"]:
        lines.append(f"- `{row['criterion_id']}`: `{row['pass']}`")
    lines.extend(
        [
            "",
            "## Authoritative Accounting",
            "",
            f"- authoritative_rows: `{summary['accounting']['authoritative_rows']}`",
            f"- probe_rows: `{summary['accounting']['probe_rows']}`",
            f"- authoritative_cells: `{summary['accounting']['authoritative_cells']}`",
            f"- authoritative_cadence_set: `{summary['accounting']['authoritative_cadence_set']}`",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h0-root", default=DEFAULT_H0_ROOT)
    parser.add_argument("--h1-root", default=DEFAULT_H1_ROOT)
    parser.add_argument("--h2-root", default=DEFAULT_H2_ROOT)
    parser.add_argument("--h3-root", default=DEFAULT_H3_ROOT)
    parser.add_argument("--h4-root", default=DEFAULT_H4_ROOT)
    parser.add_argument("--h4-cell1-root", default=DEFAULT_H4_CELL1_ROOT)
    parser.add_argument("--h4-cell4-root", default=DEFAULT_H4_CELL4_ROOT)
    parser.add_argument("--h4-det-root", default=DEFAULT_H4_DET_ROOT)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    h0_root = (ROOT / args.h0_root).resolve()
    h1_root = (ROOT / args.h1_root).resolve()
    h2_root = (ROOT / args.h2_root).resolve()
    h3_root = (ROOT / args.h3_root).resolve()
    h4_root = (ROOT / args.h4_root).resolve()
    h4_cell1_root = (ROOT / args.h4_cell1_root).resolve()
    h4_cell4_root = (ROOT / args.h4_cell4_root).resolve()
    h4_det_root = (ROOT / args.h4_det_root).resolve()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    h0_summary_path = h0_root / "reports" / "p22_h0_split_era_instrumentation_boundary_lock_summary_v1.json"
    h1_summary_path = h1_root / "reports" / "p22_h1_instrumentation_policy_lock_summary_v1.json"
    h2_summary_path = h2_root / "reports" / "p22_h2_runtime_wiring_validation_summary_v1.json"
    h3_summary_path = h3_root / "reports" / "p22_h3_strict_dual_track_validation_summary_v1.json"
    h4_summary_path = h4_root / "reports" / "p22_h4_semantic_reinterpretation_closure_summary_v1.json"
    h4_divergence_path = h4_root / "reports" / "p22_h4_divergence_reinterpretation_report_v1.json"
    h4_cadence_path = h4_root / "reports" / "p22_h4_cadence_reinterpretation_report_v1.json"
    h4_cell1_rows_path = h4_cell1_root / "reports" / "p22_h4_cadence_stage_drop_rows_v1.json"
    h4_cell4_rows_path = h4_cell4_root / "reports" / "p22_h4_cadence_stage_drop_rows_v1.json"
    h4_det_summary_path = h4_det_root / "reports" / "p22_h4_determinism_boundedness_summary_v1.json"

    h0 = _read_json(h0_summary_path)
    h1 = _read_json(h1_summary_path)
    h2 = _read_json(h2_summary_path)
    h3 = _read_json(h3_summary_path)
    h4 = _read_json(h4_summary_path)
    h4_div = _read_json(h4_divergence_path)
    h4_cad = _read_json(h4_cadence_path)
    h4_cell1_rows = _read_json(h4_cell1_rows_path)
    h4_cell4_rows = _read_json(h4_cell4_rows_path)
    h4_det = _read_json(h4_det_summary_path)

    div_rows = list(h4_div.get("rows") or [])
    authoritative_rows = [
        r
        for r in div_rows
        if bool(r.get("authoritative_case"))
        or str(r.get("validation_path") or "") == "authoritative_acceptance"
    ]
    probe_rows = [
        r
        for r in div_rows
        if bool(r.get("non_authoritative_probe_case"))
        or str(r.get("validation_path") or "") == "comparator_probe"
    ]
    authoritative_cells = sorted(
        {str(r.get("cell") or "") for r in authoritative_rows if str(r.get("cell") or "") in {"cell1", "cell4"}}
    )
    cadence_rows = list(h4_cad.get("rows") or [])
    authoritative_cadence_set = sorted({int(r["cadence"]) for r in cadence_rows})

    cell1_stage_rows = list((h4_cell1_rows.get("rows") or []))
    cell4_stage_rows = list((h4_cell4_rows.get("rows") or []))
    stage_cov_cell1 = {int(r["cadence"]) for r in cell1_stage_rows}
    stage_cov_cell4 = {int(r["cadence"]) for r in cell4_stage_rows}

    checks: dict[str, bool] = {}
    checks["h0_boundary_lock_pass"] = bool(h0.get("checks", {}).get("all_pass"))
    checks["h1_policy_lock_pass"] = bool(h1.get("checks", {}).get("all_pass"))
    checks["h2_runtime_wiring_pass"] = bool(h2.get("checks", {}).get("all_pass"))
    checks["h3_strict_dual_track_pass"] = bool(h3.get("checks", {}).get("all_pass"))
    checks["h4_semantic_reinterpretation_pass"] = bool(h4.get("checks", {}).get("all_pass"))
    checks["h4_determinism_boundedness_pass"] = bool(h4_det.get("checks", {}).get("all_pass"))

    checks["all_authoritative_cases_emit_baseline_and_splitaware_pass"] = bool(
        h3.get("checks", {}).get("baseline_and_splitaware_stacks_present_pass")
    )
    checks["divergences_explicit_classified_deterministic_pass"] = bool(
        h4.get("checks", {}).get("explicit_divergence_reinterpretation_report_emitted_pass")
        and h4.get("checks", {}).get("fixed_enum_only_pass")
        and h4_det.get("checks", {}).get("semantic_projection_determinism_pass")
    )
    checks["authoritative_vs_probe_paths_explicitly_separated_pass"] = bool(
        h3.get("checks", {}).get("path_split_and_labels_pass")
        and h1.get("checks", {}).get("validation_paths_split_ok")
    )
    checks["legacy_only_acceptance_forbidden_pass"] = bool(
        h3.get("checks", {}).get("legacy_only_acceptance_forbidden_pass")
        and h1.get("checks", {}).get("legacy_only_acceptance_forbidden_ok")
    )
    checks["no_hardcoded_lineage_constants_pass"] = bool(
        h1.get("checks", {}).get("lineage_resolution_policy_only_ok")
        and h2.get("checks", {}).get("hardcoded_preview_lineage_constant_removed_pass")
    )
    checks["divergence_denominator_fixed_and_reported_pass"] = bool(
        h1.get("checks", {}).get("sampled_step_denominator_contract_ok")
        and h2.get("checks", {}).get("sample_denominator_emitted_pass")
    )
    checks["authoritative_cadence_set_exact_5_10_pass"] = authoritative_cadence_set == [5, 10]
    checks["cadence_1_excluded_pass"] = bool((h4.get("inputs") or {}).get("h4_cadence_1_included") is False)
    checks["route_window_topology_blocked_reinterpretation_pass"] = bool(
        h4.get("checks", {}).get("route_semantics_audited_pass")
        and h4.get("checks", {}).get("window_semantics_audited_pass")
        and h4.get("checks", {}).get("topology_semantics_audited_pass")
        and h4.get("checks", {}).get("blocked_semantics_audited_pass")
    )
    checks["reinterpretation_status_fixed_enums_only_pass"] = bool(h4.get("checks", {}).get("fixed_enum_only_pass"))
    checks["replacement_surfaces_explicit_and_versioned_pass"] = bool(
        h1.get("checks", {}).get("divergence_and_replacement_policy_pins_ok")
        and all(("replacement_needed" in r and "replacement_scope" in r) for r in div_rows)
        and str((h4.get("inputs") or {}).get("instrumentation_policy_id") or "") != ""
    )
    checks["instrumentation_additive_non_overriding_pass"] = bool(
        h2.get("checks", {}).get("instrumentation_additive_non_override_pass")
    )
    checks["probe_rows_excluded_from_authoritative_accounting_pass"] = bool(
        h3.get("checks", {}).get("acceptance_accounting_excludes_probe_pass")
        and all(str(r.get("validation_path") or "") == "comparator_probe" for r in probe_rows)
    )
    checks["cross_cell_parity_cell1_cell4_pass"] = bool(
        h3.get("checks", {}).get("cross_cell_parity_authoritative_pass")
        and authoritative_cells == ["cell1", "cell4"]
    )
    checks["no_split_runtime_semantics_introduced_pass"] = bool(
        h4_det.get("checks", {}).get("no_split_runtime_semantics_introduction_pass")
        and h0.get("checks", {}).get("h_stage_split_execution_disallowed_ok")
    )
    checks["per_cell_stage_drop_accounting_cadence_5_10_pass"] = bool(
        h4.get("checks", {}).get("cadence_per_cell_coverage_5_10_pass")
        and stage_cov_cell1 == {5, 10}
        and stage_cov_cell4 == {5, 10}
    )
    checks["h5_authoritative_divergence_report_has_authoritative_probe_separation_pass"] = bool(
        len(authoritative_rows) > 0 and len(probe_rows) > 0
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())

    acceptance_rows = [
        {
            "criterion_id": "baseline_splitaware_emitted",
            "pass": bool(checks["all_authoritative_cases_emit_baseline_and_splitaware_pass"]),
        },
        {
            "criterion_id": "divergence_explicit_classified_deterministic",
            "pass": bool(checks["divergences_explicit_classified_deterministic_pass"]),
        },
        {
            "criterion_id": "authoritative_probe_paths_separated",
            "pass": bool(checks["authoritative_vs_probe_paths_explicitly_separated_pass"]),
        },
        {
            "criterion_id": "legacy_only_forbidden",
            "pass": bool(checks["legacy_only_acceptance_forbidden_pass"]),
        },
        {
            "criterion_id": "no_hardcoded_lineage_constants",
            "pass": bool(checks["no_hardcoded_lineage_constants_pass"]),
        },
        {
            "criterion_id": "denominator_semantics_fixed_and_reported",
            "pass": bool(checks["divergence_denominator_fixed_and_reported_pass"]),
        },
        {
            "criterion_id": "authoritative_cadence_exact_5_10",
            "pass": bool(checks["authoritative_cadence_set_exact_5_10_pass"]),
        },
        {
            "criterion_id": "cadence_1_excluded",
            "pass": bool(checks["cadence_1_excluded_pass"]),
        },
        {
            "criterion_id": "route_window_topology_blocked_reinterpretation_pass",
            "pass": bool(checks["route_window_topology_blocked_reinterpretation_pass"]),
        },
        {
            "criterion_id": "reinterpretation_status_enum_lock",
            "pass": bool(checks["reinterpretation_status_fixed_enums_only_pass"]),
        },
        {
            "criterion_id": "replacement_surfaces_explicit_versioned",
            "pass": bool(checks["replacement_surfaces_explicit_and_versioned_pass"]),
        },
        {
            "criterion_id": "instrumentation_additive_non_overriding",
            "pass": bool(checks["instrumentation_additive_non_overriding_pass"]),
        },
        {
            "criterion_id": "probe_rows_excluded_from_acceptance",
            "pass": bool(checks["probe_rows_excluded_from_authoritative_accounting_pass"]),
        },
        {
            "criterion_id": "cross_cell_parity_cell1_cell4",
            "pass": bool(checks["cross_cell_parity_cell1_cell4_pass"]),
        },
        {
            "criterion_id": "no_split_runtime_semantics_introduced",
            "pass": bool(checks["no_split_runtime_semantics_introduced_pass"]),
        },
        {
            "criterion_id": "per_cell_stage_drop_accounting_5_10",
            "pass": bool(checks["per_cell_stage_drop_accounting_cadence_5_10_pass"]),
        },
    ]

    divergence_rows = []
    for r in div_rows:
        divergence_rows.append(
            {
                "case_name": str(r.get("case_name") or ""),
                "packet_id": str(r.get("packet_id") or ""),
                "cell": str(r.get("cell") or ""),
                "validation_path": str(r.get("validation_path") or ""),
                "authoritative_case": bool(r.get("authoritative_case")),
                "non_authoritative_probe_case": bool(r.get("non_authoritative_probe_case")),
                "observer_agreement_class": str(r.get("observer_agreement_class") or ""),
                "route_status": str(r.get("route_status") or ""),
                "window_status": str(r.get("window_status") or ""),
                "topology_status": str(r.get("topology_status") or ""),
                "blocked_status": str(r.get("blocked_status") or ""),
                "replacement_needed": bool(r.get("replacement_needed")),
                "replacement_scope": list(r.get("replacement_scope") or []),
            }
        )

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h5_closure_packaging",
        },
        "source_roots": {
            "h0_root": _rel(h0_root),
            "h1_root": _rel(h1_root),
            "h2_root": _rel(h2_root),
            "h3_root": _rel(h3_root),
            "h4_root": _rel(h4_root),
            "h4_cell1_root": _rel(h4_cell1_root),
            "h4_cell4_root": _rel(h4_cell4_root),
            "h4_det_root": _rel(h4_det_root),
        },
        "policy_pins": {
            "witness_policy_id": str((h4.get("inputs") or {}).get("witness_policy_id") or ""),
            "event_policy_id": str((h4.get("inputs") or {}).get("event_policy_id") or ""),
            "preview_action_policy_id": str((h4.get("inputs") or {}).get("preview_action_policy_id") or ""),
            "seedable_action_policy_id": str((h4.get("inputs") or {}).get("seedable_action_policy_id") or ""),
            "instrumentation_policy_id": str((h4.get("inputs") or {}).get("instrumentation_policy_id") or ""),
            "instrumentation_policy_sha256": str((h3.get("inputs") or {}).get("instrumentation_policy_sha256") or ""),
            "seedable_policy_sha256": str((h3.get("inputs") or {}).get("seedable_policy_sha256") or ""),
        },
        "checks": checks,
        "accounting": {
            "authoritative_rows": int(len(authoritative_rows)),
            "probe_rows": int(len(probe_rows)),
            "authoritative_cells": authoritative_cells,
            "authoritative_cadence_set": authoritative_cadence_set,
            "cadence_1_included": bool((h4.get("inputs") or {}).get("h4_cadence_1_included")),
        },
        "validation_verdict": "pass" if checks["all_pass"] else "revision_required",
        "decision": "appendix_ha_closed" if checks["all_pass"] else "appendix_ha_revision_required",
        "acceptance_boundary": {
            "appendix_h_means": "split-era instrumentation validated for bounded pre-execution regime",
            "appendix_h_does_not_mean": [
                "split execution",
                "split certification",
                "support severance",
                "lineage bifurcation transition",
                "autonomous daughter realization",
                "claim-lane promotion",
            ],
        },
    }

    acceptance_report = {
        "schema_id": ACCEPTANCE_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": acceptance_rows,
    }
    divergence_report = {
        "schema_id": DIVERGENCE_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": divergence_rows,
    }

    summary_json = reports / "p22_h5_appendix_ha_closure_summary_v1.json"
    summary_md = reports / "p22_h5_appendix_ha_closure_summary_v1.md"
    acceptance_json = reports / "p22_h5_appendix_ha_acceptance_report_v1.json"
    acceptance_csv = reports / "p22_h5_appendix_ha_acceptance_report_v1.csv"
    divergence_json = reports / "p22_h5_appendix_ha_divergence_report_v1.json"
    divergence_csv = reports / "p22_h5_appendix_ha_divergence_report_v1.csv"

    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary, acceptance_report))
    _write_json(acceptance_json, acceptance_report)
    _write_json(divergence_json, divergence_report)

    with acceptance_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["criterion_id", "pass"])
        for row in acceptance_rows:
            writer.writerow([row["criterion_id"], bool(row["pass"])])

    with divergence_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "case_name",
                "packet_id",
                "cell",
                "validation_path",
                "authoritative_case",
                "non_authoritative_probe_case",
                "observer_agreement_class",
                "route_status",
                "window_status",
                "topology_status",
                "blocked_status",
                "replacement_needed",
                "replacement_scope",
            ]
        )
        for row in divergence_rows:
            writer.writerow(
                [
                    row["case_name"],
                    row["packet_id"],
                    row["cell"],
                    row["validation_path"],
                    bool(row["authoritative_case"]),
                    bool(row["non_authoritative_probe_case"]),
                    row["observer_agreement_class"],
                    row["route_status"],
                    row["window_status"],
                    row["topology_status"],
                    row["blocked_status"],
                    bool(row["replacement_needed"]),
                    json.dumps(row["replacement_scope"], sort_keys=True),
                ]
            )

    artifacts = [
        summary_json,
        summary_md,
        acceptance_json,
        acceptance_csv,
        divergence_json,
        divergence_csv,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h5_closure_packaging",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
