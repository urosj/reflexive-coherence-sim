#!/usr/bin/env python3
"""P23/P8 data-schema-determinism + safety-discipline closure runner.

Closes the remaining Paper-23A checklist sections:
- Data/Schema/Determinism Contract
- Safety and Discipline Guards
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p23_data_schema_safety_closure_summary_v1"
DETAIL_SCHEMA_ID = "p23_data_schema_safety_closure_details_v1"
RUNNER_POLICY_ID = "p23_p8_data_schema_safety_closure_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S025-p8-data-schema-safety-closure-2026-03-25-r1"
DEFAULT_P0_ROOT = "outputs/p23/S001-p0-baseline-import-lock-2026-03-25-r10"
DEFAULT_P1_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r4"
DEFAULT_P2_ROOT = "outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2"
DEFAULT_P3_ROOT = "outputs/p23/S005-p3-daughter-localization-2026-03-25-r2"
DEFAULT_P4_ROOT = "outputs/p23/S006-p4-persistence-remerge-2026-03-25-r2"
DEFAULT_P5_ROOT = "outputs/p23/S007-p5-level-decision-table-2026-03-25-r4"
DEFAULT_P6_ROOT = "outputs/p23/S014-p6-reinforcement-lens-2026-03-25-r1"
DEFAULT_P7_ROOT = "outputs/p23/S024-p7-identity-basin-sidecar-2026-03-25-r1"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

EXPECTED_SCHEMA_IDS = {
    "p1_rows": "p23_basin_observer_rows_v1",
    "p2_rows": "p23_degeneracy_witness_rows_v1",
    "p3_summary": "p23_daughter_localization_summary_v1",
    "p4_summary": "p23_persistence_remerge_summary_v1",
    "p5_table": "p23_level_decision_table_v1",
}

ALLOWED_P5_ENUMS = {
    "decision": {
        "level_b_only",
        "level_ij_only",
        "level_c_not_reached",
        "level_c_supported_explore_only",
    },
    "degeneracy_status": {"none", "candidate_degeneracy", "degeneracy_supported"},
    "daughter_separator_status": {"not_applicable", "fail", "pass"},
    "barrier_depth_status": {"not_applicable", "fail", "pass"},
    "persistence_status": {"none", "transient", "persistent", "persistent_with_remerge_late"},
    "remerge_status": {"not_applicable", "no_remerge", "remerge_late"},
    "localization_bucket": {"none", "mismatch", "weakly_aligned", "aligned"},
    "soft_axis_alignment_bucket": {"none", "mismatch", "weakly_aligned", "aligned"},
    "transverse_positivity_status": {"not_applicable", "fail", "pass"},
}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p0-root", default=DEFAULT_P0_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p2-root", default=DEFAULT_P2_ROOT)
    ap.add_argument("--p3-root", default=DEFAULT_P3_ROOT)
    ap.add_argument("--p4-root", default=DEFAULT_P4_ROOT)
    ap.add_argument("--p5-root", default=DEFAULT_P5_ROOT)
    ap.add_argument("--p6-root", default=DEFAULT_P6_ROOT)
    ap.add_argument("--p7-root", default=DEFAULT_P7_ROOT)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior summary path for determinism compare.",
    )
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _is_sorted(rows: list[dict[str, Any]], key_fn: Any) -> bool:
    return rows == sorted(rows, key=key_fn)


def _read_summary(root: Path, filename: str) -> dict[str, Any]:
    return read_json(root / "reports" / filename)


def _read_rows(root: Path, filename: str) -> list[dict[str, Any]]:
    payload = read_json(root / "reports" / filename)
    rows = payload.get("rows") or []
    if not isinstance(rows, list):
        raise ValueError(f"Rows payload must be list: {root / 'reports' / filename}")
    return [r for r in rows if isinstance(r, dict)]


def _has_policy_lineage_inputs(summary_payload: dict[str, Any], require_policy_ids: bool) -> bool:
    inputs = summary_payload.get("inputs") or {}
    has_bundle = bool(inputs.get("policy_bundle_path")) and bool(inputs.get("policy_bundle_sha256"))
    if not has_bundle:
        return False
    if require_policy_ids:
        return bool(inputs.get("policy_ids_path")) and bool(inputs.get("policy_ids_sha256"))
    return True


def _manifest_ok(root: Path) -> tuple[bool, str]:
    manifest_path = root / "p23_root_manifest_v1.json"
    hash_path = root / "file_hashes.sha256"
    if not manifest_path.exists():
        return (False, f"missing manifest: {manifest_path}")
    if not hash_path.exists():
        return (False, f"missing hash sheet: {hash_path}")
    manifest = read_json(manifest_path)
    if str(manifest.get("schema_id") or "") != OUTPUT_MANIFEST_SCHEMA_ID:
        return (False, f"bad manifest schema_id: {manifest_path}")
    scope = manifest.get("scope") or {}
    if str(scope.get("lane") or "") != "explore_only":
        return (False, f"manifest lane not explore_only: {manifest_path}")
    if bool(scope.get("non_promotion")) is not True:
        return (False, f"manifest non_promotion not true: {manifest_path}")
    lines = [ln.strip() for ln in hash_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return (False, f"empty hash sheet: {hash_path}")
    return (True, "ok")


def _scripts_static_non_mutating_check() -> tuple[bool, dict[str, Any]]:
    this_file = Path(__file__).resolve()
    scripts = sorted(
        s for s in (ROOT / "experiments" / "scripts").glob("p23_*.py") if s.resolve() != this_file
    )
    banned_tokens = [
        "subprocess",
        "os.system",
        "simulation-v",
        "simulation_v",
        "torch.cuda.set_device(",
    ]
    findings: list[dict[str, str]] = []
    for script in scripts:
        text = script.read_text(encoding="utf-8")
        for token in banned_tokens:
            if token in text:
                findings.append({"script": rel(script), "token": token})
    return (len(findings) == 0, {"scripts_checked": [rel(s) for s in scripts], "findings": findings})


def main() -> None:
    args = parse_args()
    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    roots = {
        "p0": resolve_from_root(args.p0_root),
        "p1": resolve_from_root(args.p1_root),
        "p2": resolve_from_root(args.p2_root),
        "p3": resolve_from_root(args.p3_root),
        "p4": resolve_from_root(args.p4_root),
        "p5": resolve_from_root(args.p5_root),
        "p6": resolve_from_root(args.p6_root),
        "p7": resolve_from_root(args.p7_root),
    }
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    if not policy_bundle_path.exists():
        raise FileNotFoundError(f"Missing policy bundle: {policy_bundle_path}")
    policy_bundle = read_json(policy_bundle_path)

    p0_summary = _read_summary(roots["p0"], "p23_import_summary_v1.json")
    p1_summary = _read_summary(roots["p1"], "p23_basin_observer_summary_v1.json")
    p2_summary = _read_summary(roots["p2"], "p23_degeneracy_witness_summary_v1.json")
    p3_summary = _read_summary(roots["p3"], "p23_daughter_localization_summary_v1.json")
    p4_summary = _read_summary(roots["p4"], "p23_persistence_remerge_summary_v1.json")
    p5_summary = _read_summary(roots["p5"], "p23_level_decision_summary_v1.json")
    p6_summary = _read_summary(roots["p6"], "p23_reinforcement_lens_summary_v1.json")
    p7_summary = _read_summary(roots["p7"], "p23_identity_basin_sidecar_summary_v1.json")

    p1_rows_payload = read_json(roots["p1"] / "reports" / "p23_basin_observer_rows_v1.json")
    p2_rows_payload = read_json(roots["p2"] / "reports" / "p23_degeneracy_witness_rows_v1.json")
    p3_rows_payload = read_json(roots["p3"] / "reports" / "p23_daughter_localization_rows_v1.json")
    p4_rows_payload = read_json(roots["p4"] / "reports" / "p23_persistence_remerge_rows_v1.json")
    p5_table_payload = read_json(roots["p5"] / "reports" / "p23_level_decision_table_v1.json")
    p6_rows_payload = read_json(roots["p6"] / "reports" / "p23_reinforcement_lens_rows_v1.json")
    p7_rows_payload = read_json(roots["p7"] / "reports" / "p23_identity_basin_sidecar_rows_v1.json")

    p1_rows = p1_rows_payload.get("rows") or []
    p2_rows = p2_rows_payload.get("rows") or []
    p3_rows = p3_rows_payload.get("rows") or []
    p4_rows = p4_rows_payload.get("rows") or []
    p5_rows = p5_table_payload.get("rows") or []
    p6_rows = p6_rows_payload.get("rows") or []
    p7_rows = p7_rows_payload.get("rows") or []
    if not all(isinstance(x, list) for x in [p1_rows, p2_rows, p3_rows, p4_rows, p5_rows, p6_rows, p7_rows]):
        raise ValueError("At least one rows payload is not a list")

    summaries_green_pass = all(
        bool((s.get("checks") or {}).get("all_pass"))
        for s in [p0_summary, p1_summary, p2_summary, p3_summary, p4_summary, p5_summary, p6_summary, p7_summary]
    )

    schema_ids_present_required_artifacts_pass = (
        str(p1_rows_payload.get("schema_id") or "") == EXPECTED_SCHEMA_IDS["p1_rows"]
        and str(p2_rows_payload.get("schema_id") or "") == EXPECTED_SCHEMA_IDS["p2_rows"]
        and str(p3_summary.get("schema_id") or "") == EXPECTED_SCHEMA_IDS["p3_summary"]
        and str(p4_summary.get("schema_id") or "") == EXPECTED_SCHEMA_IDS["p4_summary"]
        and str(p5_table_payload.get("schema_id") or "") == EXPECTED_SCHEMA_IDS["p5_table"]
    )

    manifest_checks = {}
    output_manifest_with_hashes_present_pass = True
    for tag, root in roots.items():
        ok, note = _manifest_ok(root)
        manifest_checks[tag] = {"pass": ok, "note": note, "root": rel(root)}
        output_manifest_with_hashes_present_pass = output_manifest_with_hashes_present_pass and ok

    policy_lineage_fields_present_pass = (
        _has_policy_lineage_inputs(p1_summary, require_policy_ids=True)
        and _has_policy_lineage_inputs(p2_summary, require_policy_ids=True)
        and _has_policy_lineage_inputs(p3_summary, require_policy_ids=True)
        and _has_policy_lineage_inputs(p4_summary, require_policy_ids=True)
        and _has_policy_lineage_inputs(p5_summary, require_policy_ids=True)
        and _has_policy_lineage_inputs(p6_summary, require_policy_ids=False)
        and _has_policy_lineage_inputs(p7_summary, require_policy_ids=False)
    )

    deterministic_sort_order_pass = (
        _is_sorted(p1_rows, key_fn=lambda r: (str(r.get("row_id") or ""), int(r.get("step") or 0)))
        and _is_sorted(p2_rows, key_fn=lambda r: (str(r.get("row_id") or ""), int(r.get("step") or 0)))
        and _is_sorted(p3_rows, key_fn=lambda r: (str(r.get("row_id") or ""), int(r.get("step") or 0)))
        and _is_sorted(p4_rows, key_fn=lambda r: (str(r.get("row_id") or ""), int(r.get("step") or 0)))
        and _is_sorted(p5_rows, key_fn=lambda r: str(r.get("row_id") or ""))
        and _is_sorted(p6_rows, key_fn=lambda r: str(r.get("row_id") or ""))
        and _is_sorted(p7_rows, key_fn=lambda r: (str(r.get("row_id") or ""), int(r.get("step") or 0)))
    )

    authoritative_rows = [
        r
        for r in p5_rows
        if bool(r.get("authoritative_case")) and (not bool(r.get("non_authoritative_probe_case")))
    ]
    no_free_text_status_enums_authoritative_pass = True
    enum_violations: list[dict[str, Any]] = []
    for row in authoritative_rows:
        rid = str(row.get("row_id") or "")
        for field, allowed in ALLOWED_P5_ENUMS.items():
            val = str(row.get(field) or "")
            if val not in allowed:
                no_free_text_status_enums_authoritative_pass = False
                enum_violations.append({"row_id": rid, "field": field, "value": val})

    explore_only_non_promotion_pass = all(
        str((s.get("scope") or {}).get("lane") or "") == "explore_only"
        and bool((s.get("scope") or {}).get("non_promotion")) is True
        for s in [p0_summary, p1_summary, p2_summary, p3_summary, p4_summary, p5_summary, p6_summary, p7_summary]
    )

    probe_excluded_from_authoritative_acceptance_pass = all(
        (not bool(r.get("non_authoritative_probe_case")))
        or str(r.get("decision") or "") != "level_c_supported_explore_only"
        for r in p5_rows
    )

    preserve_p22_lineage_pins_no_bypass_pass = (
        bool((p0_summary.get("checks") or {}).get("baseline_lineage_provenance_fields_present"))
        and bool((p0_summary.get("checks") or {}).get("decisive_roots_pinned"))
        and bool((p0_summary.get("checks") or {}).get("reinterpretation_of_p22_split_as_basin_birth_forbidden"))
    )

    explicit_policy_ids_for_components_pass = all(
        [
            all(bool(str(r.get("analysis_surface_policy_id") or "")) for r in p1_rows),
            all(bool(str(r.get("basin_detector_policy_id") or "")) for r in p1_rows),
            all(bool(str(r.get("shape_taxonomy_policy_id") or "")) for r in p1_rows),
            all(bool(str(r.get("representative_point_policy_id") or "")) for r in p1_rows),
            all(bool(str(r.get("hessian_neighborhood_policy_id") or "")) for r in p2_rows),
            all(bool(str(r.get("x_s_selector_policy_id") or "")) for r in p2_rows),
            all(bool(str(r.get("soft_direction_estimator_policy_id") or "")) for r in p2_rows),
            all(bool(str(r.get("normal_form_fit_policy_id") or "")) for r in p2_rows),
            all(bool(str(r.get("daughter_prediction_policy_id") or "")) for r in p3_rows),
            all(bool(str(r.get("observed_daughter_representative_policy_id") or "")) for r in p3_rows),
            all(bool(str(r.get("localization_error_policy_id") or "")) for r in p3_rows),
            all(bool(str(r.get("bridge_persistence_remerge_policy_id") or "")) for r in p4_rows),
            all(bool(str(r.get("component_lineage_match_policy_id") or "")) for r in p4_rows),
            all(bool(str(r.get("basin_region_lineage_match_policy_id") or "")) for r in p4_rows),
            all(bool(str(r.get("decision_label_policy_id") or "")) for r in p5_rows),
            all(bool(str(r.get("component_lineage_match_policy_id") or "")) for r in p5_rows),
            all(bool(str(r.get("basin_region_lineage_match_policy_id") or "")) for r in p5_rows),
        ]
    )

    diagnostics_non_mutating_pass, static_scan = _scripts_static_non_mutating_check()

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p8_data_schema_safety_closure",
        },
        "inputs": {
            "p0_root": rel(roots["p0"]),
            "p1_root": rel(roots["p1"]),
            "p2_root": rel(roots["p2"]),
            "p3_root": rel(roots["p3"]),
            "p4_root": rel(roots["p4"]),
            "p5_root": rel(roots["p5"]),
            "p6_root": rel(roots["p6"]),
            "p7_root": rel(roots["p7"]),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
            "policy_bundle_id": str(policy_bundle.get("policy_id") or ""),
        },
        "checks": {
            "all_pass": False,
            "upstream_summaries_green_pass": summaries_green_pass,
            "schema_ids_present_required_artifacts_pass": schema_ids_present_required_artifacts_pass,
            "output_manifest_with_hashes_present_pass": output_manifest_with_hashes_present_pass,
            "policy_lineage_fields_present_pass": policy_lineage_fields_present_pass,
            "deterministic_sort_order_pass": deterministic_sort_order_pass,
            "no_free_text_status_enums_authoritative_pass": no_free_text_status_enums_authoritative_pass,
            "explore_only_non_promotion_pass": explore_only_non_promotion_pass,
            "probe_excluded_from_authoritative_acceptance_pass": probe_excluded_from_authoritative_acceptance_pass,
            "preserve_p22_lineage_pins_no_bypass_pass": preserve_p22_lineage_pins_no_bypass_pass,
            "explicit_policy_ids_for_components_pass": explicit_policy_ids_for_components_pass,
            "diagnostics_non_mutating_pass": diagnostics_non_mutating_pass,
        },
        "counts": {
            "p1_rows": len(p1_rows),
            "p2_rows": len(p2_rows),
            "p3_rows": len(p3_rows),
            "p4_rows": len(p4_rows),
            "p5_rows": len(p5_rows),
            "p6_rows": len(p6_rows),
            "p7_rows": len(p7_rows),
            "p5_authoritative_rows": len(authoritative_rows),
            "p5_probe_rows": sum(1 for r in p5_rows if bool(r.get("non_authoritative_probe_case"))),
            "enum_violations": len(enum_violations),
        },
    }
    summary["checks"]["all_pass"] = all(
        bool(v) for k, v in summary["checks"].items() if k != "all_pass"
    )

    details = {
        "schema_id": DETAIL_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "manifest_checks": manifest_checks,
        "expected_schema_ids": EXPECTED_SCHEMA_IDS,
        "enum_allowed_sets": {k: sorted(v) for k, v in ALLOWED_P5_ENUMS.items()},
        "enum_violations": enum_violations,
        "policy_inputs_presence": {
            "p1": _has_policy_lineage_inputs(p1_summary, require_policy_ids=True),
            "p2": _has_policy_lineage_inputs(p2_summary, require_policy_ids=True),
            "p3": _has_policy_lineage_inputs(p3_summary, require_policy_ids=True),
            "p4": _has_policy_lineage_inputs(p4_summary, require_policy_ids=True),
            "p5": _has_policy_lineage_inputs(p5_summary, require_policy_ids=True),
            "p6": _has_policy_lineage_inputs(p6_summary, require_policy_ids=False),
            "p7": _has_policy_lineage_inputs(p7_summary, require_policy_ids=False),
        },
        "static_non_mutation_scan": static_scan,
        "digest": "",
    }
    details["digest"] = canonical_hash(
        {
            "manifest_checks": details["manifest_checks"],
            "enum_violations": details["enum_violations"],
            "policy_inputs_presence": details["policy_inputs_presence"],
            "static_non_mutation_scan": details["static_non_mutation_scan"],
        }
    )

    if args.compare_summary_path:
        compare_path = resolve_from_root(args.compare_summary_path)
        if not compare_path.exists():
            raise FileNotFoundError(f"Missing compare summary: {compare_path}")
        compare = read_json(compare_path)
        summary["checks"]["closure_hash_matches_prior"] = (
            str(compare.get("closure_hash") or "") == canonical_hash(
                {
                    "checks": {
                        k: v for k, v in summary["checks"].items() if k != "closure_hash_matches_prior"
                    },
                    "counts": summary["counts"],
                }
            )
        )
    else:
        summary["checks"]["closure_hash_matches_prior"] = True

    summary["closure_hash"] = canonical_hash(
        {
            "checks": {
                k: v for k, v in summary["checks"].items() if k != "closure_hash_matches_prior"
            },
            "counts": summary["counts"],
        }
    )
    summary["checks"]["all_pass"] = all(
        bool(v) for k, v in summary["checks"].items() if k != "all_pass"
    )

    summary_path = reports / "p23_data_schema_safety_closure_summary_v1.json"
    details_path = reports / "p23_data_schema_safety_closure_details_v1.json"
    write_json(summary_path, summary)
    write_json(details_path, details)

    root_manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p8_data_schema_safety_closure",
        },
        "artifacts": [
            rel(summary_path),
            rel(details_path),
        ],
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, root_manifest)
    hash_paths = [summary_path, details_path, root_manifest_path]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_path))


if __name__ == "__main__":
    main()
