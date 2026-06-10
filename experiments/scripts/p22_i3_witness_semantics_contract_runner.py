#!/usr/bin/env python3
"""Build and validate Paper-22 Section-3 witness semantics/provenance contract artifacts."""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import p22_guardrails as guardrails


ROOT = Path(__file__).resolve().parents[2]

CONTRACT_SCHEMA_ID = "p22_i3_witness_semantics_contract_v1"
VALIDATION_SCHEMA_ID = "p22_i3_witness_semantics_validation_v1"
CLASSIFICATION_SCHEMA_ID = "p22_i3_witness_failure_classification_rows_v1"
POLICY_ID = "p22_i3_witness_semantics_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S018-e007-i6-witness-semantics-contract-2026-03-13-r1"
DEFAULT_PHASEA_ROOT = "outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1"
DEFAULT_PHASEB_RUNTIME_ROOT = "outputs/p22/S013-e004-i3-runtime-parity-readability-recheck-2026-03-13-r9"
DEFAULT_PHASEB_CLOSURE_ROOT = "outputs/p22/S015-e004-i3-phaseb-closure-checks-2026-03-13-r3"
DEFAULT_PHASEC_ROOT = "outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1"
DEFAULT_PHASED_ROOT = "outputs/p22/S017-e006-i5-phased-optional-closure-seeding-2026-03-13-r1"


DECLARED_FAILURE_TAXONOMY: tuple[str, ...] = (
    "fit_unstable",
    "surface_mismatch",
    "scale_sensitive",
    "nonpersistent_candidate",
    "no_critical_point",
    "topology_mismatch",
    "prerequisites_missing_not_attempted",
)


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _load_telemetry_rows(root: Path, cell_id: str) -> tuple[dict[str, Any], dict[str, Any], str]:
    matches = sorted(glob.glob(str(root / "telemetry" / cell_id / "*.jsonl")))
    if not matches:
        raise FileNotFoundError(f"No telemetry stream for {cell_id} under {root}")
    telemetry_path = Path(matches[0])
    run_summary = None
    first_post = None
    with telemetry_path.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("stage") == "run_summary":
                run_summary = row
            if (
                first_post is None
                and row.get("stage") == "post_core_pre_closure"
                and "normal_form_witness_enabled" in row
            ):
                first_post = row
    if not isinstance(run_summary, dict):
        raise ValueError(f"Missing run_summary in telemetry stream: {telemetry_path}")
    if not isinstance(first_post, dict):
        raise ValueError(f"Missing first post_core_pre_closure normal-form row: {telemetry_path}")
    return run_summary, first_post, str(telemetry_path)


def _dominant_status(counts_json: str) -> str:
    try:
        payload = json.loads(counts_json)
    except Exception:
        return ""
    if not isinstance(payload, dict) or not payload:
        return ""
    status, _ = max(payload.items(), key=lambda kv: int(kv[1]))
    return str(status)


def _classify_status(
    *,
    status: str,
    candidate_present_fraction: float,
    fit_ok_fraction: float,
    is_scale_sensitive: bool,
) -> tuple[str, list[str]]:
    flags: list[str] = []
    code = "topology_mismatch"
    s = str(status or "")

    if s.startswith("fit_ok"):
        code = "fit_ok"
    elif s == "not_attempted_no_candidate":
        if float(candidate_present_fraction) <= 0.0:
            code = "prerequisites_missing_not_attempted"
            flags.append("no_critical_point")
        else:
            code = "nonpersistent_candidate"
    elif s.startswith("fit_failed:Sigma must be positive"):
        code = "surface_mismatch"
    elif s.startswith("fit_failed:Fit RMSE too large"):
        code = "fit_unstable"
    elif s.startswith("fit_failed:Insufficient patch points"):
        code = "fit_unstable"
    elif s.startswith("fit_failed:"):
        code = "fit_unstable"
    elif not s:
        code = "topology_mismatch"

    if float(candidate_present_fraction) > 0.0 and float(fit_ok_fraction) <= 0.0:
        flags.append("nonpersistent_candidate")
    if is_scale_sensitive:
        flags.append("scale_sensitive")
    if code == "prerequisites_missing_not_attempted":
        flags.append("prerequisites_missing_not_attempted")
    return code, sorted(set(flags))


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Section-3 Witness Semantics Validation",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Section-2 Recheck",
            f"- section2_complete: `{payload['section2_recheck']['section2_complete']}`",
            "",
            "## Failure Taxonomy",
            f"- declared_codes: `{', '.join(payload['failure_taxonomy']['declared_codes'])}`",
            f"- observed_failure_codes: `{', '.join(payload['failure_taxonomy']['observed_failure_codes'])}`",
            f"- unexercised_declared_codes: `{', '.join(payload['failure_taxonomy']['unexercised_declared_codes'])}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--phasea-root", default=DEFAULT_PHASEA_ROOT)
    parser.add_argument("--phaseb-runtime-root", default=DEFAULT_PHASEB_RUNTIME_ROOT)
    parser.add_argument("--phaseb-closure-root", default=DEFAULT_PHASEB_CLOSURE_ROOT)
    parser.add_argument("--phasec-root", default=DEFAULT_PHASEC_ROOT)
    parser.add_argument("--phased-root", default=DEFAULT_PHASED_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    phasea_root = (ROOT / args.phasea_root).resolve()
    phaseb_runtime_root = (ROOT / args.phaseb_runtime_root).resolve()
    phaseb_closure_root = (ROOT / args.phaseb_closure_root).resolve()
    phasec_root = (ROOT / args.phasec_root).resolve()
    phased_root = (ROOT / args.phased_root).resolve()

    contract_payload = _read_json(phasea_root / "reports" / "p22_explore_compatibility_contract_v1.json")
    gate_payload = _read_json(phasea_root / "reports" / "p22_phasea_carryforward_parity_gate_v1.json")
    runtime_summary = _read_json(
        phaseb_runtime_root / "reports" / "p22_phaseb_runtime_parity_readability_summary_v1.json"
    )
    closure_payload = _read_json(phaseb_closure_root / "reports" / "p22_phaseb_closure_checks_v1.json")
    phasec_summary = _read_json(phasec_root / "reports" / "p22_phasec_offline_bridge_summary_v1.json")
    phased_summary = _read_json(phased_root / "reports" / "p22_phased_optional_closure_seeding_summary_v1.json")
    phasec_md = (phasec_root / "reports" / "p22_phasec_offline_bridge_summary_v1.md").read_text(encoding="utf-8")
    phased_md = (phased_root / "reports" / "p22_phased_optional_closure_seeding_summary_v1.md").read_text(
        encoding="utf-8"
    )

    run_cell1, post_cell1, telemetry_cell1 = _load_telemetry_rows(phaseb_runtime_root, "cell1")
    run_cell4, post_cell4, telemetry_cell4 = _load_telemetry_rows(phaseb_runtime_root, "cell4")

    required_run_fields = [
        "normal_form_witness_policy_id",
        "normal_form_witness_enabled",
        "normal_form_witness_non_promotion",
        "normal_form_authoritative_fitting_surface",
        "normal_form_comparison_surface",
        "normal_form_witness_sampling_every_n_steps",
        "normal_form_witness_sampled_steps",
        "normal_form_witness_sampled_fraction",
        "normal_form_authoritative_fitting_surface_policy_id",
        "normal_form_candidate_policy_id",
        "normal_form_quartic_fit_policy_id",
        "normal_form_persistence_policy_id",
        "normal_form_authoritative_fit_ok_fraction",
        "normal_form_comparison_fit_ok_fraction",
        "normal_form_authoritative_candidate_count_mean",
        "normal_form_comparison_candidate_count_mean",
        "normal_form_mu_sign_mismatch_fraction",
        "normal_form_best_candidate_distance_mean_px",
    ]
    required_post_fields = [
        "normal_form_witness_enabled",
        "normal_form_witness_non_promotion",
        "normal_form_witness_sampled",
        "normal_form_witness_policy_id",
        "normal_form_authoritative_fitting_surface_policy_id",
        "normal_form_candidate_policy_id",
        "normal_form_quartic_fit_policy_id",
        "normal_form_persistence_policy_id",
        "normal_form_authoritative_fitting_surface",
        "normal_form_comparison_surface",
        "normal_form_authoritative_candidate_count",
        "normal_form_authoritative_fit_ok",
        "normal_form_authoritative_fit_rmse",
        "normal_form_authoritative_mu_hat",
        "normal_form_authoritative_sigma_hat",
        "normal_form_comparison_candidate_count",
        "normal_form_comparison_fit_ok",
        "normal_form_comparison_fit_rmse",
        "normal_form_comparison_mu_hat",
        "normal_form_comparison_sigma_hat",
    ]

    run_rows = {"cell1": run_cell1, "cell4": run_cell4}
    post_rows = {"cell1": post_cell1, "cell4": post_cell4}

    check_run_fields = all(all(f in row for f in required_run_fields) for row in run_rows.values())
    check_post_fields = all(all(f in row for f in required_post_fields) for row in post_rows.values())
    check_authoritative_surface = all(
        str(row.get("normal_form_authoritative_fitting_surface") or "") == "smoothed_C" for row in run_rows.values()
    ) and all(
        str(row.get("normal_form_comparison_surface") or "") == "phi" for row in run_rows.values()
    )
    check_non_promotion = all(bool(row.get("normal_form_witness_non_promotion")) for row in run_rows.values()) and all(
        bool(row.get("normal_form_witness_non_promotion")) for row in post_rows.values()
    )

    # Failure taxonomy classification from Phase-D rows.
    phased_rows = phased_summary.get("rows") or []
    if not isinstance(phased_rows, list):
        raise ValueError("Phase-D rows must be a list")
    phase_gate_status = str((phased_summary.get("phase_d_gate") or {}).get("status") or "")
    row_statuses = sorted({str(r.get("status") or "") for r in phased_rows})
    blocked_status_semantics_distinct = bool(
        phase_gate_status == "blocked_no_authoritative_daughter_predictions"
        and all(status != phase_gate_status for status in row_statuses)
        and "no_authoritative_daughter_predictions" in row_statuses
    )

    classification_rows: list[dict[str, Any]] = []
    observed_failure_codes: Counter[str] = Counter()
    for row in phased_rows:
        auth_status = _dominant_status(str(row.get("authoritative_fit_status_counts_json") or ""))
        comp_status = _dominant_status(str(row.get("comparison_fit_status_counts_json") or ""))
        auth_scale_sensitive = float(row.get("comparison_fit_ok_fraction") or 0.0) > float(
            row.get("authoritative_fit_ok_fraction") or 0.0
        )
        comp_scale_sensitive = float(row.get("authoritative_fit_ok_fraction") or 0.0) > float(
            row.get("comparison_fit_ok_fraction") or 0.0
        )
        auth_code, auth_flags = _classify_status(
            status=auth_status,
            candidate_present_fraction=float(row.get("authoritative_candidate_present_fraction") or 0.0),
            fit_ok_fraction=float(row.get("authoritative_fit_ok_fraction") or 0.0),
            is_scale_sensitive=auth_scale_sensitive,
        )
        comp_code, comp_flags = _classify_status(
            status=comp_status,
            candidate_present_fraction=float(row.get("comparison_candidate_present_fraction") or 0.0),
            fit_ok_fraction=float(row.get("comparison_fit_ok_fraction") or 0.0),
            is_scale_sensitive=comp_scale_sensitive,
        )
        if auth_code != "fit_ok":
            observed_failure_codes[auth_code] += 1
        if comp_code != "fit_ok":
            observed_failure_codes[comp_code] += 1
        classification_rows.append(
            {
                "combo_id": str(row.get("combo_id") or ""),
                "cell_id": str(row.get("cell_id") or ""),
                "regime": str(row.get("regime") or ""),
                "status": str(row.get("status") or ""),
                "classification_primary_code_rule": "dominant_fit_status",
                "classification_secondary_flags_rule": "scale/persistence/no_critical_point side flags",
                "authoritative_dominant_fit_status": auth_status,
                "authoritative_failure_code": auth_code,
                "authoritative_failure_flags_json": json.dumps(auth_flags, sort_keys=True),
                "comparison_dominant_fit_status": comp_status,
                "comparison_failure_code": comp_code,
                "comparison_failure_flags_json": json.dumps(comp_flags, sort_keys=True),
                "authoritative_fit_ok_fraction": float(row.get("authoritative_fit_ok_fraction") or 0.0),
                "comparison_fit_ok_fraction": float(row.get("comparison_fit_ok_fraction") or 0.0),
            }
        )

    # Wording lock check on Phase-C / Phase-D summaries.
    guardrails.assert_v22_semantic_witness_lock(phasec_md)
    guardrails.assert_v22_semantic_witness_lock(phased_md)
    guardrails.assert_v22_split_claim_boundary(report_text=phasec_md, certification_artifacts_present=False)
    guardrails.assert_v22_split_claim_boundary(report_text=phased_md, certification_artifacts_present=False)
    wording_lock_pass = True

    # Section-2 completeness recheck.
    section2_complete = bool(
        (gate_payload.get("status") or "") == "pass"
        and bool((runtime_summary.get("checks") or {}).get("all_pass"))
        and bool((closure_payload.get("checks") or {}).get("all_pass"))
    )

    consumer_inherited = (closure_payload.get("details") or {}).get("inherited_consumer_readability") or {}
    inherited_readability_pass = all(
        bool(consumer_inherited.get(k))
        for k in (
            "cell1_required_run_summary_keys_types",
            "cell4_required_run_summary_keys_types",
            "routeb_readable",
            "routeb_schema_ok",
            "window_stability_readable",
            "window_stability_schema_ok",
        )
    )
    singularity = (closure_payload.get("details") or {}).get("authoritative_surface_singularity") or {}
    singularity_pass = bool(singularity.get("cell1", {}).get("pass")) and bool(singularity.get("cell4", {}).get("pass"))
    no_silent_blending = (
        len((singularity.get("cell1") or {}).get("blended_like_keys") or []) == 0
        and len((singularity.get("cell4") or {}).get("blended_like_keys") or []) == 0
    )

    non_override_rule = contract_payload.get("non_override_rule")
    if isinstance(non_override_rule, dict):
        no_shadow_override = bool(
            non_override_rule.get("appendix_c_may_override_shadow_labels_on_parity_surfaces") is False
        )
    else:
        # Section-2 compatibility contract variant (S011) encodes this via fail-closed drift policy.
        meaning_drift = contract_payload.get("meaning_drift_policy") or {}
        no_shadow_override = bool(
            meaning_drift.get("reinterpretation_requires_new_policy_id")
            and meaning_drift.get("silent_meaning_drift_fail_closed")
        )
    no_promotion_inference = bool(
        (phasec_summary.get("scope") or {}).get("non_promotion")
        and (phased_summary.get("scope") or {}).get("non_promotion")
        and bool(run_cell1.get("normal_form_witness_non_promotion"))
        and bool(run_cell4.get("normal_form_witness_non_promotion"))
    )

    # Readability partition check on one runtime row shape: inherited fields at run_summary layer,
    # authoritative/comparison witness fields at both run_summary and first packet, without inherited bleed-through.
    inherited_prefixes = ("shadow_", "split_block_", "topology_")
    run_partition_ok = True
    post_partition_ok = True
    for cell_id, row in run_rows.items():
        inherited_keys = [k for k in row if k.startswith(inherited_prefixes)]
        auth_keys = [k for k in row if k.startswith("normal_form_authoritative_")]
        comp_keys = [k for k in row if k.startswith("normal_form_comparison_")]
        witness_keys = [k for k in row if k.startswith("normal_form_witness_")]
        if not (inherited_keys and auth_keys and comp_keys and witness_keys):
            run_partition_ok = False
        prow = post_rows[cell_id]
        inherited_post = [k for k in prow if k.startswith(inherited_prefixes)]
        auth_post = [k for k in prow if k.startswith("normal_form_authoritative_")]
        comp_post = [k for k in prow if k.startswith("normal_form_comparison_")]
        if inherited_post or not (auth_post and comp_post):
            post_partition_ok = False
    readability_partition_pass = bool(run_partition_ok and post_partition_ok)

    allowed_codes = set(DECLARED_FAILURE_TAXONOMY) | {"fit_ok"}
    all_codes_allowed = all(
        str(row.get("authoritative_failure_code") or "") in allowed_codes
        and str(row.get("comparison_failure_code") or "") in allowed_codes
        for row in classification_rows
    )
    failure_classification_complete = len(classification_rows) == len(phased_rows) and all_codes_allowed
    secondary_flags_preserved = all(
        "authoritative_failure_flags_json" in row and "comparison_failure_flags_json" in row for row in classification_rows
    )
    unexercised_declared_codes = sorted(set(DECLARED_FAILURE_TAXONOMY) - set(observed_failure_codes.keys()))

    current_policy_ids = {
        "normal_form_witness_policy_id": str(run_cell1.get("normal_form_witness_policy_id") or ""),
        "authoritative_fitting_surface_policy_id": str(
            run_cell1.get("normal_form_authoritative_fitting_surface_policy_id") or ""
        ),
        "candidate_policy_id": str(run_cell1.get("normal_form_candidate_policy_id") or ""),
        "quartic_fit_policy_id": str(run_cell1.get("normal_form_quartic_fit_policy_id") or ""),
        "persistence_policy_id": str(run_cell1.get("normal_form_persistence_policy_id") or ""),
        "phasec_policy_id": str(phasec_summary.get("policy_id") or ""),
        "phased_policy_id": str(phased_summary.get("policy_id") or ""),
    }
    reserved_ids_not_active = all("_v2_reserved" not in v for v in current_policy_ids.values())

    checks = {
        "section2_complete_recheck": bool(section2_complete),
        "authoritative_run_summary_fields_present": bool(check_run_fields),
        "authoritative_first_packet_fields_present": bool(check_post_fields),
        "authoritative_fitting_surface_lock_pass": bool(check_authoritative_surface),
        "authoritative_surface_singularity_pass": bool(singularity_pass),
        "readability_partition_pass": bool(readability_partition_pass),
        "blocked_status_semantics_distinct_pass": bool(blocked_status_semantics_distinct),
        "consumer_inherited_readability_pass": bool(inherited_readability_pass),
        "failure_taxonomy_classification_complete": bool(failure_classification_complete),
        "failure_taxonomy_secondary_flags_preserved": bool(secondary_flags_preserved),
        "reserved_policy_ids_not_active_pass": bool(reserved_ids_not_active),
        "non_promotion_marker_pass": bool(check_non_promotion),
        "no_promotion_inference_pass": bool(no_promotion_inference),
        "no_shadow_override_pass": bool(no_shadow_override),
        "no_silent_blending_pass": bool(no_silent_blending),
        "wording_lock_pass": bool(wording_lock_pass),
    }
    checks["all_pass"] = all(checks.values())

    contract_out = {
        "schema_id": CONTRACT_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "section": "section3_witness_semantics_and_provenance",
        },
        "authoritative_artifact_surfaces": {
            "run_summary_required_fields": required_run_fields,
            "first_packet_required_fields": required_post_fields,
            "authoritative_fitting_surface": "smoothed_C",
            "comparison_surface": "phi",
            "disagreement_fields": [
                "normal_form_comparison_fit_ok_fraction",
                "normal_form_comparison_candidate_count_mean",
                "normal_form_mu_sign_mismatch_fraction",
                "normal_form_best_candidate_distance_mean_px",
            ],
            "confidence_and_persistence_fields": [
                "normal_form_authoritative_fit_ok_fraction",
                "normal_form_comparison_fit_ok_fraction",
                "normal_form_witness_sampled_fraction",
                "normal_form_witness_sampled_steps",
            ],
        },
        "consumer_facing_readability_partition": {
            "inherited_carry_forward_surfaces": [
                "routeb_evaluability_report",
                "routeb_window_stability_report",
                "shadow_partition_surfaces",
                "split_block_reason_taxonomy_surfaces",
            ],
            "additive_authoritative_witness_surfaces": [
                "normal_form_authoritative_*",
                "normal_form_witness_*",
            ],
            "comparison_only_surfaces": [
                "normal_form_comparison_*",
                "phaseD_comparison_sigma_rows",
            ],
            "blocked_or_non_authoritative_statuses": [
                "blocked_no_authoritative_daughter_predictions",
                "no_authoritative_daughter_predictions",
            ],
            "blocked_status_semantics": {
                "blocked_no_authoritative_daughter_predictions": "phase-level gate status summarizing authoritative outcome across rows",
                "no_authoritative_daughter_predictions": "per-row status used for individual packet rows",
            },
        },
        "provenance_and_non_override": {
            "authoritative_surface_singularity": True,
            "comparison_surface_labeled_non_authoritative": True,
            "appendix_c_may_override_shadow_labels_on_parity_surfaces": False,
            "promotion_inference_allowed": False,
            "mixed_surface_blending_without_disagreement_allowed": False,
        },
        "failure_taxonomy": {
            "declared_codes": list(DECLARED_FAILURE_TAXONOMY),
            "classification_required_per_packet": True,
            "classification_basis": "dominant_fit_status_with_scale_and_persistence_flags",
            "classification_collapse_note": "Primary code is derived from dominant status; secondary flags preserve scale/no-critical-point/nonpersistence distinctions.",
            "unexercised_declared_codes_in_this_wave": unexercised_declared_codes,
            "note": "fit_ok is allowed as non-failure classification outcome.",
        },
        "first_wave_lobe_count_status": {
            "spark_lobe_count_phase_status": "optional_non_gating",
            "method_revision_required_for_gating": True,
        },
        "wording_lock": {
            "blocked_terms": list(guardrails.V22_FORMAL_SPLIT_BLOCKLIST),
            "certification_required_for_claim_terms": True,
        },
        "versioned_extension_room": {
            "upgrade_requires_new_policy_id": True,
            "current_policy_ids": current_policy_ids,
            "reserved_future_slots": {
                "normal_form_witness_policy_id": "p22_normal_form_witness_policy_v2_reserved",
                "fitting_surface_policy_id": "p22_authoritative_fitting_surface_lock_v2_reserved",
                "failure_taxonomy_policy_id": "p22_i3_witness_failure_taxonomy_policy_v2_reserved",
            },
        },
    }

    validation_out = {
        "schema_id": VALIDATION_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "inputs": {
            "phasea_root": _rel(phasea_root),
            "phaseb_runtime_root": _rel(phaseb_runtime_root),
            "phaseb_closure_root": _rel(phaseb_closure_root),
            "phasec_root": _rel(phasec_root),
            "phased_root": _rel(phased_root),
            "telemetry_cell1": _rel(Path(telemetry_cell1)),
            "telemetry_cell4": _rel(Path(telemetry_cell4)),
        },
        "checks": checks,
        "section2_recheck": {
            "section2_complete": bool(section2_complete),
            "phasea_status": str(gate_payload.get("status") or ""),
            "phaseb_runtime_all_pass": bool((runtime_summary.get("checks") or {}).get("all_pass")),
            "phaseb_closure_all_pass": bool((closure_payload.get("checks") or {}).get("all_pass")),
        },
        "failure_taxonomy": {
            "declared_codes": list(DECLARED_FAILURE_TAXONOMY),
            "observed_failure_codes": sorted(observed_failure_codes.keys()),
            "observed_failure_counts": dict(observed_failure_codes),
            "unexercised_declared_codes": unexercised_declared_codes,
            "classification_row_count": len(classification_rows),
            "secondary_flags_preserved": bool(secondary_flags_preserved),
        },
    }

    class_rows_payload = {
        "schema_id": CLASSIFICATION_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "row_count": len(classification_rows),
        "rows": classification_rows,
    }

    contract_json = reports / "p22_i3_witness_semantics_contract_v1.json"
    contract_md = reports / "p22_i3_witness_semantics_contract_v1.md"
    validation_json = reports / "p22_i3_witness_semantics_validation_v1.json"
    validation_md = reports / "p22_i3_witness_semantics_validation_v1.md"
    class_rows_json = reports / "p22_i3_witness_failure_classification_rows_v1.json"
    class_rows_csv = reports / "p22_i3_witness_failure_classification_rows_v1.csv"

    _write_json(contract_json, contract_out)
    _write_text(contract_md, "# P22 Section-3 Witness Semantics Contract\n\n" + json.dumps(contract_out, indent=2, sort_keys=True) + "\n")
    _write_json(validation_json, validation_out)
    _write_text(validation_md, _summary_md(validation_out))
    _write_json(class_rows_json, class_rows_payload)
    _write_csv(class_rows_csv, classification_rows)

    artifact_paths = [
        contract_json,
        contract_md,
        validation_json,
        validation_md,
        class_rows_json,
        class_rows_csv,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "section": "section3_witness_semantics_and_provenance",
        },
        "artifacts": [_rel(p) for p in artifact_paths],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifact_paths},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(validation_json))


if __name__ == "__main__":
    main()
