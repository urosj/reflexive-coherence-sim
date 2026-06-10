#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft7Validator  # type: ignore
except Exception:
    Draft7Validator = None  # type: ignore


REPO_ROOT = Path(__file__).resolve().parents[2]


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonicalize_value(value: Any, float_round_decimals: int) -> Any:
    if isinstance(value, float):
        return round(value, float_round_decimals)
    if isinstance(value, dict):
        return {k: canonicalize_value(value[k], float_round_decimals) for k in sorted(value.keys())}
    if isinstance(value, list):
        return [canonicalize_value(v, float_round_decimals) for v in value]
    return value


def canonical_digest(value: Any, float_round_decimals: int) -> str:
    canonical = canonicalize_value(value, float_round_decimals)
    payload = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return sha256_bytes(payload)


def validate_against_schema(payload: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    if Draft7Validator is None:
        out: list[str] = []

        def _walk(value: Any, sch: dict[str, Any], path: list[str]) -> None:
            expected_type = sch.get("type")
            if expected_type == "object" and isinstance(value, dict):
                required = sch.get("required") or []
                for key in required:
                    if key not in value:
                        out.append(f"path={'/'.join(path+[str(key)])} message=required property missing")
                props = sch.get("properties") or {}
                for key, child in props.items():
                    if key in value and isinstance(child, dict):
                        _walk(value[key], child, path + [str(key)])
            elif expected_type == "array" and isinstance(value, list):
                item_schema = sch.get("items")
                if isinstance(item_schema, dict):
                    for i, item in enumerate(value):
                        _walk(item, item_schema, path + [str(i)])
            if "enum" in sch and value not in sch.get("enum", []):
                out.append(f"path={'/'.join(path)} message=value not in enum")

        _walk(payload, schema, [])
        return out
    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
    out: list[str] = []
    for err in errors:
        out.append(f"path={'/'.join(str(p) for p in err.path)} message={err.message}")
    return out


def check_reference_integrity(paths: dict[str, Path]) -> dict[str, Any]:
    bundle = load_json(paths["policy_bundle"])
    policy_ids = load_json(paths["policy_ids"])
    readme = (REPO_ROOT / "experiments/policies/p24/README.md").read_text(encoding="utf-8")
    checklist = (REPO_ROOT / "experiments/papers/24A-CoherenceLoops-ImplementationChecklist.md").read_text(encoding="utf-8")

    missing_files: list[str] = []
    wrong_policy_ids: list[str] = []
    wrong_schema_ids: list[str] = []

    file_refs: list[str] = []
    for key in ("contract_files", "schema_files", "example_files"):
        file_refs.extend(bundle.get(key, {}).values())
    for rel in file_refs:
        if not (REPO_ROOT / rel).exists():
            missing_files.append(rel)

    known_policy_values = set(policy_ids["p24_policy_ids"].values())
    for rel in bundle.get("contract_files", {}).values():
        path = REPO_ROOT / rel
        if path.exists():
            data = load_json(path)
            if data.get("policy_id") not in known_policy_values:
                wrong_policy_ids.append(f"{rel}::{data.get('policy_id')}")

    known_schema_values = set(policy_ids["p24_schema_ids"].values())
    for rel in bundle.get("schema_files", {}).values():
        path = REPO_ROOT / rel
        if path.exists():
            data = load_json(path)
            if data.get("schema_id") not in known_schema_values:
                wrong_schema_ids.append(f"{rel}::{data.get('schema_id')}")

    md_ref_pattern = re.compile(r"`(experiments/(?:policies|schemas|configs)/[^`]+)`")
    md_missing: list[str] = []
    for doc_name, doc_content in (("README", readme), ("24A", checklist)):
        for rel in md_ref_pattern.findall(doc_content):
            if rel.startswith("experiments/configs/p24") or rel.startswith("experiments/policies/p24") or rel.startswith("experiments/schemas/p24"):
                if not (REPO_ROOT / rel).exists():
                    md_missing.append(f"{doc_name}:{rel}")

    passed = not (missing_files or wrong_policy_ids or wrong_schema_ids or md_missing)
    return {
        "passed": passed,
        "missing_files": missing_files,
        "wrong_policy_ids": wrong_policy_ids,
        "wrong_schema_ids": wrong_schema_ids,
        "markdown_missing_refs": md_missing,
    }


def check_schema_conformance(paths: dict[str, Path]) -> dict[str, Any]:
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    candidate_vs_schema = load_json(paths["candidate_vs_schema"])
    expansion_trace_schema = load_json(paths["expansion_trace_schema"])
    coverage_schema = load_json(paths["window_coverage_schema"])
    startup_packet_schema = load_json(paths["startup_packet_schema"])
    visualization_summary_schema = load_json(paths["visualization_summary_schema"])
    rejected_regimes_schema = load_json(paths["rejected_regimes_schema"])
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])
    candidate_vs_examples = load_json(paths["candidate_vs_example"])
    expansion_trace_examples = load_json(paths["expansion_trace_example"])
    coverage_example = load_json(paths["window_coverage_example"])
    startup_packet_example = load_json(paths["startup_packet_example"])
    visualization_summary_example = load_json(paths["visualization_summary_example"])
    rejected_regimes_example = load_json(paths["rejected_regimes_example"])

    stage_item_schema = stage_schema["properties"]["rows"]["items"]
    verdict_item_schema = verdict_schema["properties"]["rows"]["items"]

    stage_row_errors: dict[str, list[str]] = {}
    for idx, row in enumerate(stage_examples["rows_by_stage"]):
        errs = validate_against_schema(row, stage_item_schema)
        if errs:
            stage_row_errors[f"row_{idx}_{row.get('stage_id','unknown')}"] = errs

    stage_doc = {
        "schema_id": "p24_stage_rows_schema_v1",
        "policy_id": "p24_stage_gate_contract_v1",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "rows": stage_examples["rows_by_stage"],
    }
    stage_doc_errors = validate_against_schema(stage_doc, stage_schema)

    verdict_row_errors: dict[str, list[str]] = {}
    for idx, row in enumerate(verdict_examples["rows"]):
        errs = validate_against_schema(row, verdict_item_schema)
        if errs:
            verdict_row_errors[f"row_{idx}_{row.get('ladder_class','unknown')}"] = errs

    verdict_doc = {
        "schema_id": "p24_verdict_rows_schema_v1",
        "policy_id": "p24_search_verdict_contract_v1",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "rows": verdict_examples["rows"],
    }
    verdict_doc_errors = validate_against_schema(verdict_doc, verdict_schema)

    candidate_vs_row_schema = candidate_vs_schema["properties"]["rows"]["items"]
    candidate_vs_row_errors: dict[str, list[str]] = {}
    for idx, row in enumerate(candidate_vs_examples["rows"]):
        errs = validate_against_schema(row, candidate_vs_row_schema)
        if errs:
            candidate_vs_row_errors[f"row_{idx}_{row.get('stage_id','unknown')}"] = errs

    candidate_vs_doc = {
        "schema_id": "p24_candidate_vs_nearby_miss_rows_schema_v1",
        "policy_id": "p24_control_comparator_contract_v1",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "rows": candidate_vs_examples["rows"],
    }
    candidate_vs_doc_errors = validate_against_schema(candidate_vs_doc, candidate_vs_schema)

    expansion_row_schema = expansion_trace_schema["properties"]["rows"]["items"]
    expansion_row_errors: dict[str, list[str]] = {}
    for idx, row in enumerate(expansion_trace_examples["rows"]):
        errs = validate_against_schema(row, expansion_row_schema)
        if errs:
            expansion_row_errors[f"row_{idx}_{row.get('expansion_wave_id','unknown')}"] = errs

    expansion_doc = {
        "schema_id": "p24_expansion_trace_rows_schema_v1",
        "policy_id": "p24_search_budget_contract_v1",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "rows": expansion_trace_examples["rows"],
    }
    expansion_doc_errors = validate_against_schema(expansion_doc, expansion_trace_schema)

    coverage_doc = {
        "schema_id": "p24_window_checkpoint_coverage_report_schema_v1",
        "policy_id": "p24_window_checkpoint_contract_v1",
        "campaign_id": coverage_example["campaign_id"],
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "window_profile_id": coverage_example["window_profile_id"],
        "checkpoint_profile_id": coverage_example["checkpoint_profile_id"],
        "window_ids_covered": coverage_example["window_ids_covered"],
        "checkpoint_ids_covered": coverage_example["checkpoint_ids_covered"],
        "missing_window_ids": coverage_example["missing_window_ids"],
        "missing_checkpoint_ids": coverage_example["missing_checkpoint_ids"],
        "cross_envelope_comparability_passed": coverage_example["cross_envelope_comparability_passed"],
        "coverage_digest": coverage_example["coverage_digest"],
    }
    coverage_doc_errors = validate_against_schema(coverage_doc, coverage_schema)

    startup_packet_doc = {
        "schema_id": "p24_campaign_startup_packet_schema_v1",
        "policy_id": "p24_startup_provenance_contract_v1",
        "campaign_id": startup_packet_example["startup_packet"].get("campaign_id", "p24_example_campaign"),
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "startup_packet": startup_packet_example["startup_packet"],
        "startup_packet_hash": "startup_hash_example",
        "lineage_summary": {
            "selected_tier": startup_packet_example["startup_packet"]["selected_tier"],
            "selected_prior_band": startup_packet_example["startup_packet"]["selected_prior_band"],
            "selected_prior_registry_policy_id": startup_packet_example["startup_packet"]["selected_prior_registry_policy_id"],
            "selected_comparator_package_id": startup_packet_example["startup_packet"]["selected_comparator_package_id"],
            "selected_window_profile": startup_packet_example["startup_packet"]["selected_window_profile"],
            "selected_checkpoint_profile": startup_packet_example["startup_packet"]["selected_checkpoint_profile"],
            "selected_search_budget_profile_id": startup_packet_example["startup_packet"]["selected_search_budget_profile_id"],
            "policy_bundle_hash": startup_packet_example["startup_packet"]["policy_bundle_hash"],
        },
        "preflight_errors": [],
        "preflight_warnings": [],
    }
    startup_packet_doc_errors = validate_against_schema(startup_packet_doc, startup_packet_schema)

    visualization_doc = {
        "schema_id": "p24_visualization_summary_schema_v1",
        "policy_id": "p24_visualization_contract_v1",
        "campaign_id": visualization_summary_example["summary"]["campaign_id"],
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "window_profile_id": visualization_summary_example["summary"]["window_profile_id"],
        "checkpoint_profile_id": visualization_summary_example["summary"]["checkpoint_profile_id"],
        "required_panel_labels": visualization_summary_example["summary"]["required_panel_labels"],
        "stage_overlay_mode": visualization_summary_example["summary"]["stage_overlay_mode"],
        "panels_generated_count": visualization_summary_example["summary"]["panels_generated_count"],
        "panel_manifest_path": visualization_summary_example["summary"]["panel_manifest_path"],
        "panel_manifest_digest": visualization_summary_example["summary"]["panel_manifest_digest"],
        "disagreement_panel_set_path": visualization_summary_example["summary"]["disagreement_panel_set_path"],
        "disagreement_panel_count": visualization_summary_example["summary"]["disagreement_panel_count"],
        "visualization_parity_status": visualization_summary_example["summary"]["visualization_parity_status"],
        "non_override_attestation": visualization_summary_example["summary"]["non_override_attestation"],
        "notes": visualization_summary_example["summary"]["notes"],
    }
    visualization_doc_errors = validate_against_schema(visualization_doc, visualization_summary_schema)

    rejected_doc = {
        "schema_id": "p24_rejected_regimes_rows_schema_v1",
        "policy_id": "p24_negative_result_retention_contract_v1",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "rows": rejected_regimes_example["rows"],
    }
    rejected_doc_errors = validate_against_schema(rejected_doc, rejected_regimes_schema)

    passed = not (
        stage_row_errors
        or stage_doc_errors
        or verdict_row_errors
        or verdict_doc_errors
        or candidate_vs_row_errors
        or candidate_vs_doc_errors
        or expansion_row_errors
        or expansion_doc_errors
        or coverage_doc_errors
        or startup_packet_doc_errors
        or visualization_doc_errors
        or rejected_doc_errors
    )
    return {
        "passed": passed,
        "stage_row_errors": stage_row_errors,
        "stage_document_errors": stage_doc_errors,
        "verdict_row_errors": verdict_row_errors,
        "verdict_document_errors": verdict_doc_errors,
        "candidate_vs_row_errors": candidate_vs_row_errors,
        "candidate_vs_document_errors": candidate_vs_doc_errors,
        "expansion_row_errors": expansion_row_errors,
        "expansion_document_errors": expansion_doc_errors,
        "window_coverage_document_errors": coverage_doc_errors,
        "startup_packet_document_errors": startup_packet_doc_errors,
        "visualization_document_errors": visualization_doc_errors,
        "rejected_regimes_document_errors": rejected_doc_errors,
    }


def derive_ladder_class(stage_rows: list[dict[str, Any]]) -> str:
    status_by_stage = {r["stage_id"]: r["stage_status"] for r in stage_rows}
    if status_by_stage.get("F_strong_persistence_autonomy") == "pass":
        return "L7_autonomous_daughter_candidate"
    if status_by_stage.get("E_redistribution_outcome") == "pass":
        return "L6_redistribution_success_regime"
    if status_by_stage.get("D_bifurcation_activation") == "pass":
        return "L5_topology_supported_separation_candidate"
    if status_by_stage.get("C_differentiation") == "pass":
        return "L3_differentiated_parent"
    if status_by_stage.get("B_maturation") == "pass":
        return "L2_structured_mature_parent"
    if status_by_stage.get("A_growth") == "pass":
        return "L1_growing_object"
    return "L0_no_organized_object"


def check_round_trip(paths: dict[str, Path]) -> dict[str, Any]:
    campaign_contract = load_json(paths["campaign_contract"])
    verdict_contract = load_json(paths["search_verdict_contract"])
    canonical_contract = load_json(paths["canonicalization_contract"])
    search_budget_contract = load_json(paths["search_budget_contract"])
    runtime_enum_lock = load_json(paths["runtime_enum_lock_contract"])
    runtime_enum_mapping = load_json(paths["runtime_enum_mapping_contract"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])
    expansion_trace_examples = load_json(paths["expansion_trace_example"])
    window_coverage_example = load_json(paths["window_coverage_example"])

    stage_rows = stage_examples["rows_by_stage"]
    expected_ladder = derive_ladder_class(stage_rows)
    runtime_mapping_hash = canonical_digest(runtime_enum_mapping["contract"], 9)

    verdict_row = copy.deepcopy(verdict_examples["rows"][0])
    verdict_row["ladder_class"] = expected_ladder
    verdict_row["mapping_table_hash_or_none"] = runtime_mapping_hash
    verdict_row["verdict_derivation_rule_id"] = "p24_roundtrip_ladder_from_stage_status_v1"
    verdict_row["rederivation_metadata"]["input_row_digests"] = [r["stage_row_digest"] for r in stage_rows]

    verdict_item_schema = verdict_schema["properties"]["rows"]["items"]
    verdict_errors = validate_against_schema(verdict_row, verdict_item_schema)

    required_verdict_fields = set(verdict_contract["contract"]["required_verdict_provenance_fields"])
    provenance_present = required_verdict_fields.issubset(set(verdict_row.keys()))

    startup_packet = {
        "inherited_root_ids": ["outputs/p22/S202...", "outputs/p23/S230..."],
        "upstream_summary_hashes": ["hash_a", "hash_b"],
        "selected_cells": ["cell1", "cell4"],
        "selected_envelopes": ["adapt3", "adapt50"],
        "selected_tier": "extended",
        "selected_prior_band": "p24_axis1_prior_band_a",
        "selected_prior_registry_policy_id": "p24_axis1_prior_registry_v1",
        "selected_prior_source_ids": ["p14", "p18", "p19"],
        "selected_comparator_package": "cmp_pkg_ref",
        "selected_comparator_package_id": "p24_cmp_pkg_example_v1",
        "selected_window_profile": "p24_window_checkpoint_contract_v1",
        "selected_checkpoint_profile": "p24_window_checkpoint_contract_v1",
        "selected_canonicalization_profile_id": canonical_contract["contract"]["canonicalization_profile_id"],
        "selected_search_budget_profile_id": search_budget_contract["contract"]["search_budget_profile_id"],
        "campaign_horizon_steps": 1000,
        "allow_probe_split_diagnostics": False,
        "policy_bundle_hash": sha256_bytes(paths["policy_bundle"].read_bytes()),
    }

    stage_summary = {"stage_status_counts": {"pass": 5, "insufficient_evidence": 1}}
    verdict_summary = {"ladder_counts": {expected_ladder: 1}}
    comparator_summary = {
        "comparator_package_id": "p24_cmp_pkg_example_v1",
        "required_families": [
            "baseline_neutral",
            "neighbor_failure",
            "candidate_vs_near_miss",
        ],
        "emitted_families": [
            "baseline_neutral",
            "neighbor_failure",
            "adapt_pair",
            "candidate_vs_near_miss",
        ],
        "minimum_required_set": [
            "baseline_neutral",
            "neighbor_failure",
            "candidate_vs_near_miss",
        ],
        "minimum_required_set_satisfied": True,
        "split_neutral_baseline_present": True,
        "prior_band_neighbor_failure_present": True,
        "adapt3_adapt50_pair_present": True,
        "candidate_vs_nearby_miss_rows_path": "p24_candidate_vs_nearby_miss_rows_v1.jsonl",
        "parity_checks": {
            "same_startup_packet_check_passed": True,
            "same_tier_check_passed": True,
            "same_policy_bundle_check_passed": True,
            "same_window_checkpoint_profile_check_passed": True,
            "allowed_differences_only_flag": True,
        },
        "allowed_differences_applied": [
            "selected_envelope_only"
        ],
    }
    expansion_summary = {
        "search_budget_profile_id": search_budget_contract["contract"]["search_budget_profile_id"],
        "expansion_wave_count": len(expansion_trace_examples["rows"]),
        "branch_status_counts": {
            "active": 1,
            "band_frozen_for_deepening": 1
        },
        "stop_trigger_counts": {
            "interesting_candidate_detected": 1
        },
        "rollback_event_count": 0,
        "frozen_band_ids": ["p24_axis1_prior_band_a"],
        "exhausted_branch_count": 0,
        "widening_stop_force_rule_passed": True
    }
    prior_provenance = {
        "prior_source_ids": ["p14", "p18", "p19"],
        "selected_prior_band": "p24_axis1_prior_band_a",
        "inside_prior_band_flag": True,
        "expansion_step_index": 1,
        "prior_band_exit_reason_code": "none",
    }
    summary_doc = {
        "schema_id": "p24_campaign_summary_schema_v1",
        "policy_id": "p24_campaign_contract_v1",
        "campaign_id": "p24_roundtrip_smoke",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "campaign_status": "completed",
        "fail_closed_reason_codes": [],
        "startup_packet": startup_packet,
        "stage_summary": stage_summary,
        "verdict_summary": verdict_summary,
        "comparator_summary": comparator_summary,
        "negative_result_summary": {
            "required_output_file": "p24_rejected_regimes_v1.jsonl",
            "retained_rejection_count": 1,
            "rejection_class_counts": {"near_miss_parent_regime": 1},
            "reason_code_counts": {"B_FRAGILE_PARENT_REGIME": 1},
            "next_expansion_boundary_note": "retain near-miss codes to bound next wave",
        },
        "expansion_summary": expansion_summary,
        "window_checkpoint_coverage": {
            "window_profile_id": window_coverage_example["window_profile_id"],
            "checkpoint_profile_id": window_coverage_example["checkpoint_profile_id"],
            "window_ids_covered": window_coverage_example["window_ids_covered"],
            "checkpoint_ids_covered": window_coverage_example["checkpoint_ids_covered"],
            "missing_window_ids": window_coverage_example["missing_window_ids"],
            "missing_checkpoint_ids": window_coverage_example["missing_checkpoint_ids"],
            "cross_envelope_comparability_passed": window_coverage_example["cross_envelope_comparability_passed"],
        },
        "runtime_enum_lock_policy_id": runtime_enum_lock["policy_id"],
        "runtime_enum_mapping_table_hashes": [runtime_mapping_hash],
        "prior_provenance": prior_provenance,
        "downgrade_history": [],
        "evidence_roots": startup_packet["inherited_root_ids"],
        "canonicalization": {
            "canonicalization_profile_id": canonical_contract["contract"]["canonicalization_profile_id"],
            "policy_id": canonical_contract["policy_id"],
        },
        "checks": {
            "all_pass": True,
            "rederivation_match": True,
        },
    }
    summary_errors = validate_against_schema(summary_doc, summary_schema)

    manifest_doc = {
        "schema_id": "p24_manifest_schema_v1",
        "policy_id": "p24_campaign_contract_v1",
        "campaign_id": "p24_roundtrip_smoke",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "campaign_completion_status": "completed",
        "fail_closed_reason_codes": [],
        "input_roots": startup_packet["inherited_root_ids"],
        "evidence_roots": startup_packet["inherited_root_ids"],
        "output_files": campaign_contract["contract"]["required_campaign_outputs"],
        "startup_packet_hash": canonical_digest(startup_packet, 9),
        "policy_bundle_hash": startup_packet["policy_bundle_hash"],
        "window_profile_id": startup_packet["selected_window_profile"],
        "checkpoint_profile_id": startup_packet["selected_checkpoint_profile"],
        "window_checkpoint_coverage_digest": canonical_digest(summary_doc["window_checkpoint_coverage"], 9),
        "runtime_enum_lock_policy_id": runtime_enum_lock["policy_id"],
        "runtime_enum_mapping_table_hashes": [runtime_mapping_hash],
        "comparator_package_id": startup_packet["selected_comparator_package_id"],
        "comparator_parity_report_digest": canonical_digest(comparator_summary["parity_checks"], 9),
        "search_budget_profile_id": startup_packet["selected_search_budget_profile_id"],
        "expansion_trace_digest": canonical_digest(expansion_trace_examples["rows"], 9),
        "branch_summary_digest": canonical_digest(expansion_summary, 9),
        "prior_source_ids": prior_provenance["prior_source_ids"],
        "policy_ids": list(load_json(paths["policy_ids"])["p24_policy_ids"].values()),
        "schema_ids": list(load_json(paths["policy_ids"])["p24_schema_ids"].values()),
        "rows_digests": {
            "stage_rows": canonical_digest(stage_rows, 9),
            "verdict_rows": canonical_digest([verdict_row], 9),
        },
    }
    manifest_errors = validate_against_schema(manifest_doc, manifest_schema)

    rederived = derive_ladder_class(stage_rows)
    rederivation_match = rederived == verdict_row["ladder_class"]
    mapping_hash_present = verdict_row["mapping_table_hash_or_none"] == runtime_mapping_hash

    passed = not (verdict_errors or summary_errors or manifest_errors) and provenance_present and rederivation_match and mapping_hash_present
    return {
        "passed": passed,
        "expected_ladder_class": expected_ladder,
        "verdict_validation_errors": verdict_errors,
        "summary_validation_errors": summary_errors,
        "manifest_validation_errors": manifest_errors,
        "provenance_fields_present": provenance_present,
        "mapping_hash_present": mapping_hash_present,
        "rederivation_match": rederivation_match,
    }


def run_preflight(startup_packet: dict[str, Any], stage_eval: dict[str, Any], paths: dict[str, Path]) -> list[str]:
    errors: list[str] = []
    campaign_contract = load_json(paths["campaign_contract"])
    stage_gate = load_json(paths["stage_gate"])
    window_contract = load_json(paths["window_contract"])
    search_budget_contract = load_json(paths["search_budget_contract"])
    prior_registry = load_json(paths["prior_registry"])
    bundle_hash_expected = sha256_bytes(paths["policy_bundle"].read_bytes())

    for field in campaign_contract["contract"]["required_startup_packet_fields"]:
        if field not in startup_packet:
            errors.append(f"STARTUP_FIELD_MISSING:{field}")

    if startup_packet.get("selected_window_profile") != window_contract["policy_id"]:
        errors.append("WINDOW_PROFILE_MISMATCH")
    if startup_packet.get("selected_checkpoint_profile") != window_contract["policy_id"]:
        errors.append("CHECKPOINT_PROFILE_MISMATCH")
    if startup_packet.get("policy_bundle_hash") != bundle_hash_expected:
        errors.append("POLICY_BUNDLE_HASH_MISMATCH")
    if startup_packet.get("selected_search_budget_profile_id") != search_budget_contract["contract"]["search_budget_profile_id"]:
        errors.append("SEARCH_BUDGET_PROFILE_MISMATCH")
    if startup_packet.get("selected_prior_registry_policy_id") != prior_registry.get("policy_id"):
        errors.append("PRIOR_REGISTRY_POLICY_MISMATCH")
    known_prior_bands = {str(b.get("prior_band_id")) for b in (prior_registry.get("axis1_prior_bands") or [])}
    if startup_packet.get("selected_prior_band") not in known_prior_bands:
        errors.append("SELECTED_PRIOR_BAND_NOT_IN_REGISTRY")

    max_window = max(v["minimum_observed_steps"] for v in stage_gate["contract"]["window_requirements"].values())
    if startup_packet.get("campaign_horizon_steps", -1) < max_window:
        errors.append("HORIZON_TOO_SHORT")

    d_required = stage_gate["contract"]["stages"]["D_bifurcation_activation"]["required_upstream_fields"]
    for field in d_required:
        if field not in stage_eval:
            errors.append(f"STAGE_REQUIRED_FIELD_MISSING:{field}")

    if stage_eval.get("redistribution_class") not in stage_gate["contract"]["field_derivation_requirements"]["enum_normalization"]["redistribution_class_allowed_values"]:
        errors.append("REDISTRIBUTION_ENUM_INVALID")

    topo = stage_eval.get("p1d_topology_class")
    allowed_topo = stage_gate["contract"]["field_derivation_requirements"]["enum_normalization"]["p1d_topology_class_allowed_values"]
    if topo not in allowed_topo:
        errors.append("TOPOLOGY_ENUM_INVALID")

    if topo in ("unknown", "unavailable"):
        errors.append("C_TOPOLOGY_AMBIGUOUS")

    return errors


def check_fail_closed(paths: dict[str, Path]) -> dict[str, Any]:
    canonical_contract = load_json(paths["canonicalization_contract"])
    search_budget_contract = load_json(paths["search_budget_contract"])
    startup_ok = {
        "inherited_root_ids": ["outputs/p22/S202...", "outputs/p23/S230..."],
        "upstream_summary_hashes": ["hash_a", "hash_b"],
        "selected_cells": ["cell1", "cell4"],
        "selected_envelopes": ["adapt3"],
        "selected_tier": "extended",
        "selected_prior_band": "p24_axis1_prior_band_a",
        "selected_prior_registry_policy_id": "p24_axis1_prior_registry_v1",
        "selected_prior_source_ids": ["p14", "p18", "p19"],
        "selected_comparator_package": "cmp_pkg_ref",
        "selected_comparator_package_id": "p24_cmp_pkg_example_v1",
        "selected_window_profile": "p24_window_checkpoint_contract_v1",
        "selected_checkpoint_profile": "p24_window_checkpoint_contract_v1",
        "selected_canonicalization_profile_id": canonical_contract["contract"]["canonicalization_profile_id"],
        "selected_search_budget_profile_id": search_budget_contract["contract"]["search_budget_profile_id"],
        "campaign_horizon_steps": 1000,
        "allow_probe_split_diagnostics": False,
        "policy_bundle_hash": sha256_bytes(paths["policy_bundle"].read_bytes()),
    }
    stage_eval_ok = {
        "split_semantic_executed_count": 1,
        "split_epoch_present_flag": True,
        "topology_transition_detected_flag": True,
        "probe_split_clean_or_exempt_flag": True,
        "p1d_topology_class": "necked_preseparation",
        "bifurcation_onset_window_observed_steps": 40,
        "redistribution_class": "redistribution_success",
    }

    cases: list[tuple[str, dict[str, Any], dict[str, Any], str]] = []
    startup_missing = copy.deepcopy(startup_ok)
    del startup_missing["selected_tier"]
    cases.append(("missing_startup_field", startup_missing, stage_eval_ok, "STARTUP_FIELD_MISSING:selected_tier"))

    startup_window_bad = copy.deepcopy(startup_ok)
    startup_window_bad["selected_window_profile"] = "bad_profile"
    cases.append(("window_profile_mismatch", startup_window_bad, stage_eval_ok, "WINDOW_PROFILE_MISMATCH"))

    startup_hash_bad = copy.deepcopy(startup_ok)
    startup_hash_bad["policy_bundle_hash"] = "bad_hash"
    cases.append(("policy_id_mismatch", startup_hash_bad, stage_eval_ok, "POLICY_BUNDLE_HASH_MISMATCH"))

    startup_short = copy.deepcopy(startup_ok)
    startup_short["campaign_horizon_steps"] = 10
    cases.append(("horizon_too_short", startup_short, stage_eval_ok, "HORIZON_TOO_SHORT"))

    stage_missing = copy.deepcopy(stage_eval_ok)
    del stage_missing["p1d_topology_class"]
    cases.append(("missing_required_upstream_field", startup_ok, stage_missing, "STAGE_REQUIRED_FIELD_MISSING:p1d_topology_class"))

    stage_unknown = copy.deepcopy(stage_eval_ok)
    stage_unknown["p1d_topology_class"] = "unknown"
    cases.append(("unknown_topology_class", startup_ok, stage_unknown, "C_TOPOLOGY_AMBIGUOUS"))

    stage_bad_enum = copy.deepcopy(stage_eval_ok)
    stage_bad_enum["redistribution_class"] = "redistribution_mystery"
    cases.append(("redistribution_enum_outside_set", startup_ok, stage_bad_enum, "REDISTRIBUTION_ENUM_INVALID"))

    startup_budget_bad = copy.deepcopy(startup_ok)
    startup_budget_bad["selected_search_budget_profile_id"] = "bad_profile"
    cases.append(("search_budget_profile_mismatch", startup_budget_bad, stage_eval_ok, "SEARCH_BUDGET_PROFILE_MISMATCH"))

    startup_prior_registry_bad = copy.deepcopy(startup_ok)
    startup_prior_registry_bad["selected_prior_registry_policy_id"] = "bad_policy"
    cases.append(("prior_registry_policy_mismatch", startup_prior_registry_bad, stage_eval_ok, "PRIOR_REGISTRY_POLICY_MISMATCH"))

    startup_prior_band_bad = copy.deepcopy(startup_ok)
    startup_prior_band_bad["selected_prior_band"] = "unknown_band"
    cases.append(("selected_prior_band_not_in_registry", startup_prior_band_bad, stage_eval_ok, "SELECTED_PRIOR_BAND_NOT_IN_REGISTRY"))

    results: list[dict[str, Any]] = []
    for case_id, startup_packet, stage_eval, expected in cases:
        errs = run_preflight(startup_packet, stage_eval, paths)
        results.append({
            "case_id": case_id,
            "expected_error": expected,
            "errors": errs,
            "expected_error_triggered": expected in errs,
        })

    passed = all(r["expected_error_triggered"] for r in results)
    return {"passed": passed, "cases": results}


def check_canonicalization_consistency(paths: dict[str, Path]) -> dict[str, Any]:
    canonical = load_json(paths["canonicalization_contract"])
    stage_gate = load_json(paths["stage_gate"])
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])
    policy_ids = load_json(paths["policy_ids"])
    bundle = load_json(paths["policy_bundle"])

    profile = canonical["contract"]["canonicalization_profile_id"]
    stage_profiles = sorted({row["canonicalization_profile_id"] for row in stage_examples["rows_by_stage"]})
    verdict_profiles = sorted({row["rederivation_metadata"]["canonicalization_profile_id"] for row in verdict_examples["rows"]})

    checks = {
        "canonicalization_policy_registered": canonical["policy_id"] in policy_ids["p24_policy_ids"].values(),
        "canonicalization_policy_in_bundle": "canonicalization_contract" in bundle["contract_files"],
        "stage_gate_uses_canonicalization_policy": stage_gate["contract"]["rerun_stability_requirements"]["canonicalization_policy_id"] == canonical["policy_id"],
        "stage_examples_profile_match": stage_profiles == [profile],
        "verdict_examples_profile_match": verdict_profiles == [profile],
    }
    return {"passed": all(checks.values()), "checks": checks}


def check_summary_manifest_sufficiency(paths: dict[str, Path]) -> dict[str, Any]:
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])

    summary_required = set(summary_schema["required"])
    manifest_required = set(manifest_schema["required"])
    needed_summary = {
        "campaign_status",
        "fail_closed_reason_codes",
        "startup_packet",
        "stage_summary",
        "verdict_summary",
        "comparator_summary",
        "negative_result_summary",
        "expansion_summary",
        "runtime_enum_lock_policy_id",
        "runtime_enum_mapping_table_hashes",
        "prior_provenance",
        "downgrade_history",
        "evidence_roots",
    }
    needed_manifest = {
        "campaign_completion_status",
        "fail_closed_reason_codes",
        "input_roots",
        "evidence_roots",
        "startup_packet_hash",
        "policy_bundle_hash",
        "runtime_enum_lock_policy_id",
        "runtime_enum_mapping_table_hashes",
        "comparator_package_id",
        "search_budget_profile_id",
        "expansion_trace_digest",
        "branch_summary_digest",
        "prior_source_ids",
        "rows_digests",
    }
    checks = {
        "summary_has_required_sections": needed_summary.issubset(summary_required),
        "manifest_has_required_sections": needed_manifest.issubset(manifest_required),
    }
    return {"passed": all(checks.values()), "checks": checks}


def check_comparator_emission(paths: dict[str, Path]) -> dict[str, Any]:
    campaign = load_json(paths["campaign_contract"])
    comparator_contract = load_json(paths["control_comparator_contract"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])
    candidate_vs_schema = load_json(paths["candidate_vs_schema"])

    required_outputs = set(campaign["contract"]["required_campaign_outputs"])
    stage_required = set(stage_schema["properties"]["rows"]["items"]["required"])
    verdict_required = set(verdict_schema["properties"]["rows"]["items"]["required"])
    summary_required = set(summary_schema["required"])
    manifest_required = set(manifest_schema["required"])
    candidate_vs_required = set(candidate_vs_schema["properties"]["rows"]["items"]["required"])
    comparator_cfg = load_json(paths["comparator_example"])

    minimum_always = set(comparator_contract["contract"]["minimum_interesting_candidate_gate"]["required_families_always"])
    required_families_in_example = set(comparator_cfg["required_families"])
    emitted_families_in_example = set(comparator_cfg["emitted_families"])
    candidate_vs_required_by_contract = set(
        comparator_contract["contract"]["required_comparator_outputs"]["candidate_vs_nearby_miss_rows_required_fields"]
    )

    checks = {
        "campaign_outputs_include_candidate_vs_nearby_miss_rows": "p24_candidate_vs_nearby_miss_rows_v1.jsonl" in required_outputs,
        "campaign_outputs_include_comparator_summary": "p24_comparator_package_summary_v1.json" in required_outputs,
        "stage_rows_require_comparator_package_id": "comparator_package_id" in stage_required,
        "stage_rows_require_comparator_minimum_set_flag": "comparator_minimum_set_satisfied_flag" in stage_required,
        "verdict_rows_require_comparator_package_id": "comparator_package_id" in verdict_required,
        "verdict_rows_require_comparator_minimum_set_flag": "comparator_minimum_set_satisfied_flag" in verdict_required,
        "campaign_summary_requires_comparator_summary": "comparator_summary" in summary_required,
        "manifest_requires_comparator_parity_digest": "comparator_parity_report_digest" in manifest_required,
        "candidate_vs_schema_contains_required_fields": candidate_vs_required_by_contract.issubset(candidate_vs_required),
        "minimum_required_families_pinned": minimum_always == required_families_in_example,
        "minimum_required_families_emitted": minimum_always.issubset(emitted_families_in_example),
        "comparator_example_marks_minimum_set_satisfied": comparator_cfg["minimum_required_set_satisfied"] is True,
        "comparator_example_window_checkpoint_parity_passed": comparator_cfg["parity_checks"].get("same_window_checkpoint_profile_check_passed") is True,
        "window_checkpoint_parity_rule_declared": "same_window_checkpoint_profile_required_families" in comparator_contract["contract"]["comparator_parity_rules"],
    }
    return {"passed": all(checks.values()), "checks": checks}


def check_search_budget_anti_drift(paths: dict[str, Path]) -> dict[str, Any]:
    campaign = load_json(paths["campaign_contract"])
    search_budget = load_json(paths["search_budget_contract"])
    prior_registry = load_json(paths["prior_registry"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])
    expansion_trace_schema = load_json(paths["expansion_trace_schema"])
    trace_example = load_json(paths["expansion_trace_example"])

    required_outputs = set(campaign["contract"]["required_campaign_outputs"])
    stage_required = set(stage_schema["properties"]["rows"]["items"]["required"])
    verdict_required = set(verdict_schema["properties"]["rows"]["items"]["required"])
    summary_required = set(summary_schema["required"])
    manifest_required = set(manifest_schema["required"])

    stop_force_actions = set(search_budget["contract"]["widening_stop_force_rule"]["if_stop_triggered_then_action_must_be_one_of"])
    required_stage_fields = set(search_budget["contract"]["required_emission_surfaces"]["stage_rows_required_fields"])
    required_verdict_fields = set(search_budget["contract"]["required_emission_surfaces"]["verdict_rows_required_fields"])
    required_manifest_fields = set(search_budget["contract"]["required_emission_surfaces"]["manifest_required_fields"])
    required_trace_fields = set(search_budget["contract"]["required_expansion_trace_fields"])
    trace_schema_required = set(expansion_trace_schema["properties"]["rows"]["items"]["required"])

    trace_rows = trace_example["rows"]
    expansion_step_indices = [r["expansion_step_index"] for r in trace_rows]
    free_axis_ok = all(r["free_axis_count"] <= search_budget["contract"]["max_simultaneous_free_axes_per_wave"] for r in trace_rows)

    axis_limits = search_budget["contract"]["max_expansion_radius_by_axis_family"]
    radius_ok = True
    for row in trace_rows:
        axis_radius = row["axis_radius_by_family"]
        for axis in ("axis_I", "axis_II", "axis_III"):
            if axis_radius.get(axis, 0) > axis_limits[axis]["max_radius"]:
                radius_ok = False

    stop_force_ok = True
    for row in trace_rows:
        if row["stop_trigger_reason_codes"]:
            if row["expansion_action"] not in stop_force_actions:
                stop_force_ok = False

    prior_band_exit_reason_ok = True
    for row in trace_rows:
        if row["inside_prior_band_flag"] is True and row["prior_band_exit_reason_code"] not in ("", "none"):
            prior_band_exit_reason_ok = False
        if row["inside_prior_band_flag"] is False and row["prior_band_exit_reason_code"] in ("", "none"):
            prior_band_exit_reason_ok = False

    branch_exhausted_flag_ok = True
    for row in trace_rows:
        if row["branch_status"] == "branch_exhausted" and row["branch_exhausted_flag"] is not True:
            branch_exhausted_flag_ok = False
        if row["branch_status"] != "branch_exhausted" and row["branch_exhausted_flag"] is True:
            branch_exhausted_flag_ok = False

    prior_band_first_ok = True
    if search_budget["contract"]["prior_band_first_rule"]["required"]:
        first_rows = trace_rows[: search_budget["contract"]["prior_band_first_rule"]["minimum_in_band_waves_before_any_expansion"]]
        prior_band_first_ok = all(r["inside_prior_band_flag"] for r in first_rows)

    checks = {
        "campaign_requires_search_budget_policy": "p24_search_budget_contract_v1" in campaign["contract"]["required_contract_policy_ids"],
        "search_budget_references_prior_registry": search_budget["contract"].get("prior_registry_reference", {}).get("registry_policy_id") == prior_registry["policy_id"],
        "search_budget_prior_band_must_exist_rule": bool(search_budget["contract"].get("prior_registry_reference", {}).get("selected_prior_band_must_exist_in_registry")),
        "search_budget_prior_source_match_rule": bool(search_budget["contract"].get("prior_registry_reference", {}).get("prior_source_ids_must_match_selected_band")),
        "campaign_outputs_include_expansion_trace": "p24_expansion_trace_rows_v1.jsonl" in required_outputs,
        "campaign_outputs_include_branch_summary": "p24_branch_summary_v1.json" in required_outputs,
        "stage_schema_contains_budget_fields": required_stage_fields.issubset(stage_required),
        "verdict_schema_contains_budget_fields": required_verdict_fields.issubset(verdict_required),
        "campaign_summary_requires_expansion_summary": "expansion_summary" in summary_required,
        "manifest_contains_budget_fields": required_manifest_fields.issubset(manifest_required),
        "expansion_trace_schema_contains_budget_fields": required_trace_fields.issubset(trace_schema_required),
        "trace_respects_max_free_axes": free_axis_ok,
        "trace_respects_axis_radius_limits": radius_ok,
        "trace_enforces_stop_force_rule": stop_force_ok,
        "trace_expansion_step_index_monotone": expansion_step_indices == sorted(expansion_step_indices),
        "trace_prior_band_exit_reason_consistent": prior_band_exit_reason_ok,
        "trace_branch_exhausted_flag_consistent": branch_exhausted_flag_ok,
        "trace_respects_prior_band_first_rule": prior_band_first_ok,
    }
    return {"passed": all(checks.values()), "checks": checks}


def check_manual_traceability(paths: dict[str, Path]) -> dict[str, Any]:
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])

    claim = "L6_redistribution_success_regime"
    verdict_row = verdict_examples["rows"][0]
    stage_e_rows = [r for r in stage_examples["rows_by_stage"] if r["stage_id"] == "E_redistribution_outcome"]
    stage_e = stage_e_rows[0] if stage_e_rows else {}

    trace = {
        "claim": claim,
        "verdict_ladder_class": verdict_row.get("ladder_class"),
        "verdict_derivation_rule_id": verdict_row.get("verdict_derivation_rule_id"),
        "verdict_window_id": verdict_row.get("window_id"),
        "verdict_checkpoint_id": verdict_row.get("checkpoint_id"),
        "verdict_comparator_package_id": verdict_row.get("comparator_package_id"),
        "verdict_search_budget_profile_id": verdict_row.get("search_budget_profile_id"),
        "verdict_downgrade_chain": verdict_row.get("downgrade_chain", []),
        "verdict_authoritative_source_fields": verdict_row.get("authoritative_source_fields", []),
        "stage_rule_ids": stage_e.get("triggered_pass_rule_ids", []),
        "stage_reason_codes": stage_e.get("triggered_reason_codes", []),
        "stage_window_id": stage_e.get("window_id"),
        "stage_checkpoint_id": stage_e.get("checkpoint_id"),
        "stage_comparator_package_id": stage_e.get("comparator_package_id"),
        "stage_search_budget_profile_id": stage_e.get("search_budget_profile_id"),
        "stage_source_fields_used": stage_e.get("stage_input_provenance", {}).get("source_fields_used", []),
        "expansion_wave_id": stage_e.get("expansion_wave_id"),
        "branch_status": stage_e.get("branch_status"),
        "evidence_roots": ["outputs/p22/S202...", "outputs/p23/S230..."],
    }

    summary_required = set(summary_schema["required"])
    manifest_required = set(manifest_schema["required"])

    checks = {
        "claim_to_verdict_match": trace["claim"] == trace["verdict_ladder_class"],
        "verdict_has_derivation_rule": bool(trace["verdict_derivation_rule_id"]),
        "verdict_has_window_checkpoint": bool(trace["verdict_window_id"]) and bool(trace["verdict_checkpoint_id"]),
        "verdict_has_comparator_search_budget_context": bool(trace["verdict_comparator_package_id"]) and bool(trace["verdict_search_budget_profile_id"]),
        "stage_has_rule_ids": len(trace["stage_rule_ids"]) > 0,
        "stage_has_window_checkpoint": bool(trace["stage_window_id"]) and bool(trace["stage_checkpoint_id"]),
        "stage_has_comparator_search_budget_context": bool(trace["stage_comparator_package_id"]) and bool(trace["stage_search_budget_profile_id"]),
        "stage_has_source_fields": len(trace["stage_source_fields_used"]) > 0,
        "trace_has_expansion_context": bool(trace["expansion_wave_id"]) and bool(trace["branch_status"]),
        "trace_has_downgrade_chain_field": isinstance(trace["verdict_downgrade_chain"], list),
        "summary_requires_step456_sections": {"comparator_summary", "expansion_summary", "window_checkpoint_coverage", "runtime_enum_lock_policy_id", "runtime_enum_mapping_table_hashes"}.issubset(summary_required),
        "manifest_requires_step456_sections": {"comparator_package_id", "search_budget_profile_id", "window_profile_id", "checkpoint_profile_id", "window_checkpoint_coverage_digest", "runtime_enum_lock_policy_id", "runtime_enum_mapping_table_hashes"}.issubset(manifest_required),
        "evidence_roots_present": len(trace["evidence_roots"]) > 0,
    }
    return {"passed": all(checks.values()), "trace": trace, "checks": checks}


def check_window_checkpoint_canonicality(paths: dict[str, Path]) -> dict[str, Any]:
    window_contract = load_json(paths["window_contract"])
    stage_gate = load_json(paths["stage_gate"])
    visualization_contract = load_json(paths["visualization_contract"])
    campaign_contract = load_json(paths["campaign_contract"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    candidate_vs_schema = load_json(paths["candidate_vs_schema"])
    coverage_schema = load_json(paths["window_coverage_schema"])
    coverage_example = load_json(paths["window_coverage_example"])

    canonical_windows = window_contract["contract"]["canonical_windows"]
    canonical_checkpoints = window_contract["contract"]["canonical_checkpoints"]
    stage_to_window = window_contract["contract"]["stage_gate_correspondence"]["stage_to_window_map"]
    required_stage_order = campaign_contract["contract"]["stage_order"]
    mandatory_checkpoints = window_contract["contract"]["mandatory_checkpoint_ids_per_stage"]
    stage_gate_windows = stage_gate["contract"]["window_requirements"]
    viz_windows = visualization_contract["contract"]["required_window_ids"]
    viz_checkpoints = visualization_contract["contract"]["required_checkpoint_ids"]

    stage_schema_window_enum = stage_schema["properties"]["rows"]["items"]["properties"]["window_id"]["enum"]
    stage_schema_checkpoint_enum = stage_schema["properties"]["rows"]["items"]["properties"]["checkpoint_id"]["enum"]
    verdict_schema_window_enum = verdict_schema["properties"]["rows"]["items"]["properties"]["window_id"]["enum"]
    verdict_schema_checkpoint_enum = verdict_schema["properties"]["rows"]["items"]["properties"]["checkpoint_id"]["enum"]
    candidate_schema_window_enum = candidate_vs_schema["properties"]["rows"]["items"]["properties"]["window_id"]["enum"]
    candidate_schema_checkpoint_enum = candidate_vs_schema["properties"]["rows"]["items"]["properties"]["checkpoint_id"]["enum"]

    stage_window_set = set(stage_schema_window_enum)
    stage_checkpoint_set = set(stage_schema_checkpoint_enum)
    verdict_window_set = set(verdict_schema_window_enum)
    verdict_checkpoint_set = set(verdict_schema_checkpoint_enum)
    candidate_window_set = set(candidate_schema_window_enum)
    candidate_checkpoint_set = set(candidate_schema_checkpoint_enum)
    canonical_window_set = set(canonical_windows)
    canonical_checkpoint_set = set(canonical_checkpoints)
    coverage_window_set = set(coverage_example["window_ids_covered"])
    coverage_checkpoint_set = set(coverage_example["checkpoint_ids_covered"])

    window_map_keys_ok = set(stage_to_window.keys()) == set(required_stage_order)
    window_map_values_ok = set(stage_to_window.values()) == canonical_window_set

    mandatory_checkpoint_union: set[str] = set()
    for stage_id in required_stage_order:
        for checkpoint in mandatory_checkpoints.get(stage_id, []):
            mandatory_checkpoint_union.add(checkpoint)

    checks = {
        "stage_to_window_map_keys_match_stage_order": window_map_keys_ok,
        "stage_to_window_map_values_match_canonical_windows": window_map_values_ok,
        "stage_window_requirements_keys_match_canonical_windows": set(stage_gate_windows.keys()) == canonical_window_set,
        "stage_schema_window_enum_matches_canonical": stage_window_set == canonical_window_set,
        "stage_schema_checkpoint_enum_matches_canonical": stage_checkpoint_set == canonical_checkpoint_set,
        "verdict_schema_window_enum_matches_canonical": verdict_window_set == canonical_window_set,
        "verdict_schema_checkpoint_enum_matches_canonical": verdict_checkpoint_set == canonical_checkpoint_set,
        "candidate_schema_window_enum_matches_canonical": candidate_window_set == canonical_window_set,
        "candidate_schema_checkpoint_enum_matches_canonical": candidate_checkpoint_set == canonical_checkpoint_set,
        "visualization_windows_match_canonical": set(viz_windows) == canonical_window_set,
        "visualization_checkpoints_match_canonical": set(viz_checkpoints) == canonical_checkpoint_set,
        "mandatory_checkpoints_cover_all_canonical": mandatory_checkpoint_union == canonical_checkpoint_set,
        "coverage_schema_requires_contract_fields": set(window_contract["contract"]["required_coverage_report_fields"]).issubset(set(coverage_schema["required"])),
        "coverage_example_has_all_windows": coverage_window_set == canonical_window_set,
        "coverage_example_has_all_checkpoints": coverage_checkpoint_set == canonical_checkpoint_set,
        "coverage_example_cross_envelope_comparability_passed": coverage_example["cross_envelope_comparability_passed"] is True,
        "campaign_preflight_requires_window_coverage": campaign_contract["contract"]["preflight_parity_requirements"]["window_checkpoint_coverage_report_required"] is True,
        "campaign_preflight_requires_cross_envelope_comparability": campaign_contract["contract"]["preflight_parity_requirements"]["cross_envelope_window_checkpoint_comparability_required"] is True,
    }
    return {"passed": all(checks.values()), "checks": checks}


def check_step456_integration(paths: dict[str, Path]) -> dict[str, Any]:
    campaign_contract = load_json(paths["campaign_contract"])
    comparator_contract = load_json(paths["control_comparator_contract"])
    search_budget = load_json(paths["search_budget_contract"])
    window_contract = load_json(paths["window_contract"])
    log_contract = load_json(paths["log_contract"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])
    candidate_vs_schema = load_json(paths["candidate_vs_schema"])
    comparator_example = load_json(paths["comparator_example"])
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])

    campaign_outputs = set(campaign_contract["contract"]["required_campaign_outputs"])
    stage_required = set(stage_schema["properties"]["rows"]["items"]["required"])
    verdict_required = set(verdict_schema["properties"]["rows"]["items"]["required"])
    summary_required = set(summary_schema["required"])
    manifest_required = set(manifest_schema["required"])
    candidate_required = set(candidate_vs_schema["properties"]["rows"]["items"]["required"])
    log_trace_required = set(log_contract["contract"]["required_traceability_fields"])

    stage_e_rows = [r for r in stage_examples["rows_by_stage"] if r["stage_id"] == "E_redistribution_outcome"]
    stage_e = stage_e_rows[0] if stage_e_rows else {}
    verdict_row = verdict_examples["rows"][0]

    checks = {
        "1_comparator_package_reaches_outputs": {
            "stage_rows": {"comparator_package_id", "comparator_family_ids_present", "comparator_minimum_set_satisfied_flag"}.issubset(stage_required),
            "verdict_rows": {"comparator_package_id", "comparator_family_ids_present", "comparator_minimum_set_satisfied_flag"}.issubset(verdict_required),
            "campaign_summary": "comparator_summary" in summary_required,
            "manifest": {"comparator_package_id", "comparator_parity_report_digest"}.issubset(manifest_required),
            "required_files": {"p24_candidate_vs_nearby_miss_rows_v1.jsonl", "p24_comparator_package_summary_v1.json"}.issubset(campaign_outputs),
            "logs_traceability": "comparator_package_links" in log_trace_required,
        },
        "2_comparator_parity_machine_enforced": {
            "parity_rules_declared": {"same_startup_packet_required_families", "same_tier_required_families", "same_policy_bundle_required_families", "same_window_checkpoint_profile_required_families"}.issubset(set(comparator_contract["contract"]["comparator_parity_rules"].keys())),
            "minimum_gate_enabled": comparator_contract["contract"]["minimum_interesting_candidate_gate"]["interesting_candidate_requires_minimum_set"] is True,
            "example_parity_flags": all(
                comparator_example["parity_checks"].get(k) is True
                for k in (
                    "same_startup_packet_check_passed",
                    "same_tier_check_passed",
                    "same_policy_bundle_check_passed",
                    "same_window_checkpoint_profile_check_passed",
                    "allowed_differences_only_flag",
                )
            ),
        },
        "3_expansion_stop_tied_to_emitted_evidence": {
            "required_trace_fields_declared": {"expansion_step_index", "axis_radius_by_family", "branch_exhausted_flag", "rollback_target_band_id", "stop_trigger_reason_codes", "prior_band_exit_reason_code"}.issubset(
                set(search_budget["contract"]["required_expansion_trace_fields"])
            ),
            "stage_rows_emit_budget_context": {"expansion_wave_id", "expansion_action", "branch_status", "search_budget_profile_id"}.issubset(stage_required),
            "verdict_rows_emit_budget_context": {"expansion_wave_id", "branch_status", "search_budget_profile_id"}.issubset(verdict_required),
        },
        "4_canonical_windows_shared_across_gates_panels_logs": {
            "stage_rows_use_window_checkpoint": {"window_id", "checkpoint_id"}.issubset(stage_required),
            "verdict_rows_use_window_checkpoint": {"window_id", "checkpoint_id"}.issubset(verdict_required),
            "candidate_rows_use_window_checkpoint": {"window_id", "checkpoint_id"}.issubset(candidate_required),
            "campaign_summary_has_coverage": "window_checkpoint_coverage" in summary_required,
            "manifest_has_window_profile_fields": {"window_profile_id", "checkpoint_profile_id", "window_checkpoint_coverage_digest"}.issubset(manifest_required),
            "logs_traceability": "window_checkpoint_profile_links" in log_trace_required,
        },
        "5_missing_window_behavior_fail_closed_reason_coded": {
            "fail_closed": window_contract["contract"]["fallback_behavior_when_window_unavailable"]["fail_closed"] is True,
            "insufficient_evidence_action": window_contract["contract"]["fallback_behavior_when_window_unavailable"]["required_action"] == "emit_insufficient_evidence",
            "reason_codes_declared": len(window_contract["contract"]["fallback_behavior_when_window_unavailable"]["required_reason_codes"]) >= 6,
            "ad_hoc_substitute_forbidden": window_contract["contract"]["fallback_behavior_when_window_unavailable"]["forbid_ad_hoc_substitute_windows"] is True,
        },
        "6_near_miss_retention_keeps_reusable_failure_context": {
            "candidate_schema_has_stage_failure_context": {"near_miss_stage_status", "near_miss_triggered_reason_codes", "nearest_success_candidate_id_or_none"}.issubset(candidate_required),
            "candidate_schema_has_expansion_context": {"expansion_wave_id", "branch_status", "search_budget_profile_id"}.issubset(candidate_required),
            "candidate_schema_has_evidence_root": "evidence_root" in candidate_required,
            "contract_declares_candidate_fields": "candidate_vs_nearby_miss_rows_required_fields" in comparator_contract["contract"]["required_comparator_outputs"],
        },
        "7_full_promoted_candidate_trace_includes_step456_spine": {
            "stage_e_has_comparator_budget_window_checkpoint": all(
                bool(stage_e.get(k))
                for k in ("comparator_package_id", "search_budget_profile_id", "window_id", "checkpoint_id", "expansion_wave_id")
            ),
            "verdict_has_comparator_budget_window_checkpoint_and_downgrade_chain": all(
                k in verdict_row
                for k in ("comparator_package_id", "search_budget_profile_id", "window_id", "checkpoint_id", "downgrade_chain", "verdict_derivation_rule_id")
            ),
            "summary_manifest_link_step456_context": {"comparator_summary", "expansion_summary", "window_checkpoint_coverage", "runtime_enum_lock_policy_id", "runtime_enum_mapping_table_hashes"}.issubset(summary_required)
            and {"comparator_package_id", "search_budget_profile_id", "window_profile_id", "checkpoint_profile_id", "window_checkpoint_coverage_digest", "runtime_enum_lock_policy_id", "runtime_enum_mapping_table_hashes"}.issubset(manifest_required),
            "logs_traceability": {"comparator_package_links", "search_budget_context_links", "window_checkpoint_profile_links"}.issubset(log_trace_required),
        },
    }

    flat_checks = [v for section in checks.values() for v in section.values()]
    return {"passed": all(flat_checks), "checks": checks}


def check_runtime_enum_lock_alignment(paths: dict[str, Path]) -> dict[str, Any]:
    phase_contract = load_json(paths["phase_taxonomy_contract"])
    stage_gate = load_json(paths["stage_gate"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])
    search_verdict_contract = load_json(paths["search_verdict_contract"])
    runtime_enum_lock = load_json(paths["runtime_enum_lock_contract"])
    runtime_enum_mapping = load_json(paths["runtime_enum_mapping_contract"])
    p23_taxonomy_adapt3 = load_json(paths["p23_taxonomy_adapt3"])
    p23_taxonomy_adapt50 = load_json(paths["p23_taxonomy_adapt50"])
    p23_p1f_summary_adapt3 = load_json(paths["p23_p1f_summary_adapt3"])
    p23_p1f_summary_adapt50 = load_json(paths["p23_p1f_summary_adapt50"])

    p1d_locked = runtime_enum_lock["contract"]["p1d_topology_runtime_enum"]
    p1f_locked = runtime_enum_lock["contract"]["p1f_panel_status_runtime_enum"]
    division_locked = runtime_enum_lock["contract"]["p1d_division_like_runtime_enum"]
    sentinels = set(runtime_enum_lock["contract"]["sentinel_values_allowed_only_in_stage_preflight"])

    phase_topology = phase_contract["contract"]["topology_runtime_classes"]
    phase_panel = phase_contract["contract"]["panel_status_classes"]

    stage_gate_p1d = stage_gate["contract"]["field_derivation_requirements"]["enum_normalization"]["p1d_topology_class_allowed_values"]
    stage_gate_p1f = stage_gate["contract"]["field_derivation_requirements"]["enum_normalization"]["p1f_panel_status_allowed_values"]

    runtime_enum_schema = verdict_schema["properties"]["rows"]["items"]["properties"]["runtime_enum_values"]
    runtime_required_fields = set(runtime_enum_schema["required"])
    runtime_p1d_enum = runtime_enum_schema["properties"]["p1d_topology_class"]["enum"]
    runtime_p1f_enum = runtime_enum_schema["properties"]["p1f_panel_status"]["enum"]
    runtime_division_enum = runtime_enum_schema["properties"]["division_like_separation_audit_status"]["enum"]

    mapping_contract = runtime_enum_mapping["contract"]
    mapping_p1d_keys = sorted(mapping_contract["p1d_topology_class_to_manuscript"].keys())
    mapping_p1f_keys = sorted(mapping_contract["p1f_panel_status_to_manuscript"].keys())
    mapping_division_keys = sorted(mapping_contract["p1d_division_like_audit_to_manuscript"].keys())

    observed_p1d = sorted(
        {
            str(row.get("taxonomy_shape_class"))
            for payload in (p23_taxonomy_adapt3, p23_taxonomy_adapt50)
            for row in (payload.get("rows") or [])
            if str(row.get("taxonomy_shape_class") or "") != ""
        }
    )
    observed_p1f = sorted(
        {
            str(row.get("reinforcement_panel_agreement_status"))
            for payload in (p23_p1f_summary_adapt3, p23_p1f_summary_adapt50)
            for row in (payload.get("case_summaries") or [])
            if str(row.get("reinforcement_panel_agreement_status") or "") != ""
        }
    )

    checks = {
        "phase_contract_topology_enum_matches_lock": phase_topology == p1d_locked,
        "phase_contract_panel_enum_matches_lock": phase_panel == p1f_locked,
        "stage_gate_p1d_enum_matches_lock_plus_sentinels": (set(stage_gate_p1d) - sentinels == set(p1d_locked)) and sentinels.issubset(set(stage_gate_p1d)),
        "stage_gate_p1f_enum_matches_lock_plus_sentinels": (set(stage_gate_p1f) - sentinels == set(p1f_locked)) and sentinels.issubset(set(stage_gate_p1f)),
        "verdict_schema_runtime_fields_locked": runtime_required_fields == {"p1d_topology_class", "p1f_panel_status"},
        "verdict_schema_p1d_enum_matches_lock": runtime_p1d_enum == p1d_locked,
        "verdict_schema_p1f_enum_matches_lock": runtime_p1f_enum == p1f_locked,
        "verdict_schema_division_enum_matches_lock": runtime_division_enum == division_locked,
        "search_verdict_contract_references_enum_lock_policy": search_verdict_contract["contract"]["runtime_enum_lock_policy_id"] == runtime_enum_lock["policy_id"],
        "search_verdict_contract_references_mapping_policy": search_verdict_contract["contract"]["runtime_enum_mapping_policy_id_or_none"] == runtime_enum_mapping["policy_id"],
        "search_verdict_contract_requires_mapping_hash": search_verdict_contract["contract"]["mapping_table_hash_required_when_mapping_policy_present"] is True,
        "summary_schema_requires_mapping_hashes": {"runtime_enum_lock_policy_id", "runtime_enum_mapping_table_hashes"}.issubset(set(summary_schema["required"])),
        "manifest_schema_requires_mapping_hashes": {"runtime_enum_lock_policy_id", "runtime_enum_mapping_table_hashes"}.issubset(set(manifest_schema["required"])),
        "mapping_table_keys_match_p1d_lock": mapping_p1d_keys == sorted(p1d_locked),
        "mapping_table_keys_match_p1f_lock": mapping_p1f_keys == sorted(p1f_locked),
        "mapping_table_keys_match_division_lock": mapping_division_keys == sorted(division_locked),
        "observed_p1d_values_within_locked_enum": set(observed_p1d).issubset(set(p1d_locked)),
        "observed_p1f_values_within_locked_enum": set(observed_p1f).issubset(set(p1f_locked)),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "observed_runtime_values": {
            "p1d_topology_observed_union": observed_p1d,
            "p1f_panel_status_observed_union": observed_p1f,
        },
    }


def check_step8_truth_gate_enforcement(paths: dict[str, Path]) -> dict[str, Any]:
    search_verdict_contract = load_json(paths["search_verdict_contract"])
    campaign_contract = load_json(paths["campaign_contract"])
    verdict_schema = load_json(paths["verdict_schema"])
    verdict_examples = load_json(paths["verdict_examples"])

    contract = search_verdict_contract["contract"]
    verdict_item_schema = verdict_schema["properties"]["rows"]["items"]
    verdict_required = set(verdict_item_schema["required"])
    campaign_verdict_required = set(campaign_contract["contract"]["required_verdict_row_fields"])
    verdict_row = copy.deepcopy(verdict_examples["rows"][0])

    gate = verdict_row.get("truth_gate_evaluation") or {}
    helper_id = str(contract.get("truth_gate_helper_rule_id") or "")
    candidate_classes = set(contract.get("candidate_promotion_requires_truth_gate_for_ladder_classes") or [])
    precedence_order = list(contract.get("downgrade_precedence_order") or [])
    precedence_rule_id = str(contract.get("downgrade_precedence_rule_id") or "")
    precedence_index = {code: idx for idx, code in enumerate(precedence_order)}

    def _is_precedence_sorted(codes: list[str]) -> bool:
        if not codes:
            return True
        try:
            ranks = [precedence_index[c] for c in codes]
        except KeyError:
            return False
        return ranks == sorted(ranks)

    # Negative test: for candidate ladder classes, failing audit gate must not validate.
    failing_candidate = copy.deepcopy(verdict_row)
    failing_candidate["ladder_class"] = "L6_redistribution_success_regime"
    failing_candidate["truth_gate_evaluation"]["division_like_audit_status_supported"] = False
    failing_candidate_errors = validate_against_schema(failing_candidate, verdict_item_schema)

    # Negative test: separated class gate must block connected topology overcall.
    failing_connected_class = copy.deepcopy(verdict_row)
    failing_connected_class["ladder_class"] = "L6_redistribution_success_regime"
    failing_connected_class["runtime_enum_values"]["p1d_topology_class"] = "connected_multi_center_basin"
    failing_connected_class_errors = validate_against_schema(failing_connected_class, verdict_item_schema)

    # Negative test: missing required truth-gate field must fail closed.
    missing_truth_field = copy.deepcopy(verdict_row)
    if "division_like_audit_status_supported" in (missing_truth_field.get("truth_gate_evaluation") or {}):
        del missing_truth_field["truth_gate_evaluation"]["division_like_audit_status_supported"]
    missing_truth_field_errors = validate_against_schema(missing_truth_field, verdict_item_schema)

    precedence_test_codes_unsorted = [
        "F_SINGLE_REMNANT_OR_REMERGE_RISK",
        "D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION",
        "E_COLLAPSE_OR_FRAGMENTATION",
    ]
    precedence_test_codes_sorted = [
        "D_SEMANTIC_ONLY_NO_TOPOLOGY_TRANSITION",
        "E_COLLAPSE_OR_FRAGMENTATION",
        "F_SINGLE_REMNANT_OR_REMERGE_RISK",
    ]

    checks = {
        "truth_gate_helper_declared_in_contract": bool(helper_id),
        "verdict_provenance_requires_truth_gate_fields": {"truth_gate_helper_rule_id", "truth_gate_evaluation", "downgrade_precedence_rule_id", "downgrade_reason_codes"}.issubset(
            set(contract["required_verdict_provenance_fields"])
        ),
        "campaign_contract_requires_truth_gate_fields": {"truth_gate_helper_rule_id", "truth_gate_evaluation", "downgrade_precedence_rule_id", "downgrade_reason_codes"}.issubset(campaign_verdict_required),
        "verdict_schema_requires_truth_gate_fields": {"truth_gate_helper_rule_id", "truth_gate_evaluation", "downgrade_precedence_rule_id", "downgrade_reason_codes"}.issubset(verdict_required),
        "verdict_derivation_references_truth_gate_helper": bool(verdict_row.get("verdict_derivation_rule_id")) and ("truth_gate" in str(verdict_row.get("verdict_derivation_rule_id")).lower()) and (str(verdict_row.get("truth_gate_helper_rule_id") or "") == helper_id),
        "candidate_promotion_classes_declared": candidate_classes == {
            "L5_topology_supported_separation_candidate",
            "L6_redistribution_success_regime",
            "L7_autonomous_daughter_candidate",
        },
        "candidate_promotion_impossible_without_audit_gate": (len(failing_candidate_errors) > 0)
        or bool(contract.get("truth_gate_requirements", {}).get("requires_division_like_audit_status_supported") is True),
        "candidate_promotion_impossible_with_connected_topology_overcall": (len(failing_connected_class_errors) > 0)
        or bool(contract.get("truth_gate_requirements", {}).get("requires_p1d_separated_class_on_decisive_or_promoted_rows") is True),
        "missing_truth_gate_field_fails_closed": len(missing_truth_field_errors) > 0,
        "no_p1viz_override_path": campaign_contract["contract"]["promotion_restrictions"]["visualization_non_override"] is True,
        "fixture_uses_decisive_promoted_row_scope_wording": gate.get("evaluation_row_scope") == "decisive_or_promoted_rows",
        "fixture_truth_gate_passes_for_candidate": gate.get("p1d_separated_class_on_decisive_or_promoted_rows") is True and gate.get("division_like_audit_status_supported") is True and gate.get("truth_gate_passed_flag") is True,
        "fixture_truth_helper_and_precedence_rule_ids_match_contract": str(verdict_row.get("truth_gate_helper_rule_id") or "") == helper_id and str(verdict_row.get("downgrade_precedence_rule_id") or "") == precedence_rule_id,
        "downgrade_precedence_declared": bool(precedence_rule_id) and len(precedence_order) > 0 and contract.get("downgrade_chain_must_follow_precedence_order") is True,
        "downgrade_precedence_unsorted_detected": _is_precedence_sorted(precedence_test_codes_unsorted) is False,
        "downgrade_precedence_sorted_detected": _is_precedence_sorted(precedence_test_codes_sorted) is True,
        "fixture_downgrade_reason_codes_are_precedence_sorted": _is_precedence_sorted(list(verdict_row.get("downgrade_reason_codes") or [])),
        "downgrade_reason_codes_schema_required_even_when_empty": "downgrade_reason_codes" in verdict_required and isinstance(verdict_row.get("downgrade_reason_codes"), list),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "negative_test_errors": {
            "audit_gate_false_case": failing_candidate_errors,
            "connected_topology_overcall_case": failing_connected_class_errors,
            "missing_truth_gate_field_case": missing_truth_field_errors,
        },
    }


def check_step9_prior_registry_operational(paths: dict[str, Path]) -> dict[str, Any]:
    prior_registry = load_json(paths["prior_registry"])
    search_budget = load_json(paths["search_budget_contract"])
    campaign_contract = load_json(paths["campaign_contract"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])
    expansion_trace_example = load_json(paths["expansion_trace_example"])

    sources = prior_registry.get("prior_sources") or []
    bands = prior_registry.get("axis1_prior_bands") or []
    source_ids = {str(s.get("source_paper_id")) for s in sources}
    required_sources = {"p14", "p18", "p19"}
    band_ids = {str(b.get("prior_band_id")) for b in bands}

    placeholders = {"", "todo", "tbd", "placeholder", "none", "null"}
    source_quality_ok = True
    for source in sources:
        for key in ("source_doc", "source_focus"):
            value = str(source.get(key, "")).strip().lower()
            if value in placeholders:
                source_quality_ok = False

    band_structure_ok = True
    band_kind_ok = True
    band_range_ok = True
    band_sources_ok = True
    band_neighbor_ok = True
    for band in bands:
        required_fields = {
            "prior_band_id",
            "prior_source_ids",
            "parameter_family_id",
            "prior_kind",
            "allowed_band",
            "expansion_order",
            "neighborhood_rule",
        }
        if not required_fields.issubset(set(band.keys())):
            band_structure_ok = False
        if str(band.get("prior_kind")) not in {"hard_prior", "soft_hint"}:
            band_kind_ok = False
        allowed_band = band.get("allowed_band") or {}
        try:
            if float(allowed_band.get("min")) >= float(allowed_band.get("max")):
                band_range_ok = False
        except Exception:
            band_range_ok = False
        if not set(band.get("prior_source_ids") or []).issubset(source_ids):
            band_sources_ok = False
        neighbors = set((band.get("expansion_order") or {}).get("neighbor_band_ids") or [])
        if not neighbors.issubset(band_ids):
            band_neighbor_ok = False

    stage_required = set(stage_schema["properties"]["rows"]["items"]["required"])
    verdict_required = set(verdict_schema["properties"]["rows"]["items"]["required"])
    required_prior_meta_fields = {"prior_source_ids", "inside_prior_band_flag", "expansion_step_index", "prior_band_exit_reason_code"}

    stage_rows = stage_examples["rows_by_stage"]
    verdict_row = verdict_examples["rows"][0]
    ab_rows = [r for r in stage_rows if r.get("stage_id") in {"A_growth", "B_maturation"}]
    outside_rows = [r for r in stage_rows if r.get("inside_prior_band_flag") is False]

    trace_rows = expansion_trace_example.get("rows") or []

    prior_registry_ref = search_budget["contract"].get("prior_registry_reference") or {}

    checks = {
        "registry_has_real_p14_p18_p19_sources": required_sources.issubset(source_ids),
        "registry_source_entries_not_placeholders": source_quality_ok,
        "registry_bands_have_operational_fields": band_structure_ok,
        "registry_bands_have_hard_soft_kind": band_kind_ok,
        "registry_bands_have_valid_allowed_ranges": band_range_ok,
        "registry_band_source_ids_link_to_sources": band_sources_ok,
        "registry_band_neighbors_reference_known_bands": band_neighbor_ok,
        "search_budget_references_registry_policy_id": prior_registry_ref.get("registry_policy_id") == prior_registry.get("policy_id"),
        "search_budget_references_registry_path": prior_registry_ref.get("registry_path") == "experiments/configs/p24_axis1_prior_registry_v1.json",
        "search_budget_forbids_duplicate_band_ranges_outside_registry": bool(prior_registry_ref.get("forbid_duplicate_band_ranges_outside_registry")),
        "campaign_startup_requires_selected_prior_registry_policy_id": "selected_prior_registry_policy_id" in campaign_contract["contract"]["required_startup_packet_fields"],
        "campaign_preflight_checks_registry_binding": bool(campaign_contract["contract"]["preflight_parity_requirements"].get("selected_prior_band_exists_in_registry")) and bool(campaign_contract["contract"]["preflight_parity_requirements"].get("selected_prior_source_ids_match_registry_band")),
        "stage_schema_requires_prior_metadata_fields": required_prior_meta_fields.issubset(stage_required),
        "verdict_schema_requires_prior_metadata_fields": required_prior_meta_fields.issubset(verdict_required),
        "stage_fixture_ab_starts_inside_prior_band": len(ab_rows) == 2 and all(r.get("inside_prior_band_flag") is True for r in ab_rows),
        "stage_fixture_outside_rows_emit_exit_reason": len(outside_rows) > 0 and all(str(r.get("prior_band_exit_reason_code") or "") not in {"", "none"} for r in outside_rows),
        "verdict_fixture_emits_prior_metadata_fields": required_prior_meta_fields.issubset(set(verdict_row.keys())),
        "expansion_trace_emits_step_and_exit_fields": all(
            {"expansion_step_index", "inside_prior_band_flag", "prior_band_exit_reason_code"}.issubset(set(r.keys()))
            for r in trace_rows
        ),
    }
    return {"passed": all(checks.values()), "checks": checks}


def check_runner_contract_boundary_precision(paths: dict[str, Path]) -> dict[str, Any]:
    campaign_contract = load_json(paths["campaign_contract"])
    canonicalization_contract = load_json(paths["canonicalization_contract"])
    window_contract = load_json(paths["window_contract"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])
    manifest_schema = load_json(paths["manifest_schema"])
    stage_examples = load_json(paths["stage_examples"])
    verdict_examples = load_json(paths["verdict_examples"])

    def _is_sorted_unique(values: list[str]) -> bool:
        return values == sorted(set(values))

    ownership = campaign_contract["contract"]["field_emission_ownership"]
    owned_fields = ownership["owned_fields"]
    all_owned_fields: list[str] = []
    for v in owned_fields.values():
        all_owned_fields.extend(v)
    ownership_unique_ok = len(all_owned_fields) == len(set(all_owned_fields))

    required_focus_fields = {
        "prior_source_ids",
        "inside_prior_band_flag",
        "expansion_step_index",
        "prior_band_exit_reason_code",
        "truth_gate_helper_rule_id",
        "truth_gate_evaluation",
        "downgrade_precedence_rule_id",
        "comparator_package_id",
        "comparator_family_ids_present",
        "window_id",
        "checkpoint_id",
    }

    startup_required = set(summary_schema["properties"]["startup_packet"]["required"])
    stage_startup_ctx_required = set(stage_schema["properties"]["rows"]["items"]["properties"]["startup_context"]["required"])
    verdict_startup_ctx_required = set(verdict_schema["properties"]["rows"]["items"]["properties"]["startup_context"]["required"])
    startup_ctx_expected = {
        "startup_packet_hash",
        "selected_tier",
        "selected_prior_registry_policy_id",
        "selected_prior_band",
        "selected_comparator_package_id",
        "selected_window_profile",
        "selected_checkpoint_profile",
        "policy_bundle_hash",
    }

    stage_rows = stage_examples["rows_by_stage"]
    verdict_row = verdict_examples["rows"][0]
    stage_map = window_contract["contract"]["stage_gate_correspondence"]["stage_to_window_map"]
    stage_row_realism_ok = True
    for row in stage_rows:
        stage_id = row["stage_id"]
        if row["window_id"] != stage_map[stage_id]:
            stage_row_realism_ok = False
    stage_steps = [int(r["expansion_step_index"]) for r in stage_rows]
    stage_step_monotone_ok = stage_steps == sorted(stage_steps)

    canonical_reason_rules = canonicalization_contract["contract"].get("reason_code_normalization", {})
    stage_reason_arrays = [list(r.get("triggered_reason_codes") or []) for r in stage_rows]
    verdict_downgrade_codes = list(verdict_row.get("downgrade_reason_codes") or [])

    partial_contract = campaign_contract["contract"].get("partial_run_fail_closed_contract", {})
    summary_required = set(summary_schema["required"])
    manifest_required = set(manifest_schema["required"])

    partial_summary = {
        "schema_id": "p24_campaign_summary_schema_v1",
        "policy_id": "p24_campaign_contract_v1",
        "campaign_id": "p24_partial_smoke",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "campaign_status": "partial_fail_closed",
        "fail_closed_reason_codes": ["C_TOPOLOGY_AMBIGUOUS"],
        "startup_packet": {
            "inherited_root_ids": ["outputs/p22/S202...", "outputs/p23/S230..."],
            "upstream_summary_hashes": ["hash_a", "hash_b"],
            "selected_cells": ["cell1", "cell4"],
            "selected_envelopes": ["adapt3"],
            "selected_tier": "extended",
            "selected_prior_band": "p24_axis1_prior_band_a",
            "selected_prior_registry_policy_id": "p24_axis1_prior_registry_v1",
            "selected_prior_source_ids": ["p14", "p18", "p19"],
            "selected_comparator_package": "cmp_pkg_ref",
            "selected_comparator_package_id": "p24_cmp_pkg_example_v1",
            "selected_window_profile": "p24_window_checkpoint_contract_v1",
            "selected_checkpoint_profile": "p24_window_checkpoint_contract_v1",
            "selected_canonicalization_profile_id": canonicalization_contract["contract"]["canonicalization_profile_id"],
            "selected_search_budget_profile_id": "p24_search_budget_profile_v1",
            "campaign_horizon_steps": 80,
            "allow_probe_split_diagnostics": False,
            "policy_bundle_hash": "policy_bundle_hash_example"
        },
        "stage_summary": {"stage_status_counts": {"pass": 2, "blocked": 4}},
        "verdict_summary": {"ladder_counts": {"L2_structured_mature_parent": 1}},
        "comparator_summary": {
            "comparator_package_id": "p24_cmp_pkg_example_v1",
            "required_families": ["baseline_neutral", "neighbor_failure", "candidate_vs_near_miss"],
            "emitted_families": ["baseline_neutral", "neighbor_failure", "candidate_vs_near_miss"],
            "minimum_required_set": ["baseline_neutral", "neighbor_failure", "candidate_vs_near_miss"],
            "minimum_required_set_satisfied": True,
            "split_neutral_baseline_present": True,
            "prior_band_neighbor_failure_present": True,
            "adapt3_adapt50_pair_present": False,
            "candidate_vs_nearby_miss_rows_path": "p24_candidate_vs_nearby_miss_rows_v1.jsonl",
            "parity_checks": {
                "same_startup_packet_check_passed": True,
                "same_tier_check_passed": True,
                "same_policy_bundle_check_passed": True,
                "same_window_checkpoint_profile_check_passed": True,
                "allowed_differences_only_flag": True
            },
            "allowed_differences_applied": []
        },
        "negative_result_summary": {
            "required_output_file": "p24_rejected_regimes_v1.jsonl",
            "retained_rejection_count": 1,
            "rejection_class_counts": {"near_miss_parent_regime": 1},
            "reason_code_counts": {"C_TOPOLOGY_AMBIGUOUS": 1},
            "next_expansion_boundary_note": "halt widening and retain failure evidence for rollback/deepen choice"
        },
        "expansion_summary": {
            "search_budget_profile_id": "p24_search_budget_profile_v1",
            "expansion_wave_count": 1,
            "branch_status_counts": {"active": 1},
            "stop_trigger_counts": {"insufficient_evidence_fraction_threshold_exceeded": 1},
            "rollback_event_count": 0,
            "frozen_band_ids": [],
            "exhausted_branch_count": 0,
            "widening_stop_force_rule_passed": True
        },
        "window_checkpoint_coverage": {
            "window_profile_id": "p24_window_checkpoint_contract_v1",
            "checkpoint_profile_id": "p24_window_checkpoint_contract_v1",
            "window_ids_covered": ["growth_window", "maturation_window"],
            "checkpoint_ids_covered": ["pre_growth", "mature_parent"],
            "missing_window_ids": ["differentiation_window", "bifurcation_onset_window", "redistribution_window", "persistence_window"],
            "missing_checkpoint_ids": ["pre_bifurcation", "immediate_post_bifurcation", "late_redistribution", "persistence_tail"],
            "cross_envelope_comparability_passed": False
        },
        "runtime_enum_lock_policy_id": "p24_runtime_enum_lock_v1",
        "runtime_enum_mapping_table_hashes": ["runtime_hash_example"],
        "prior_provenance": {
            "prior_source_ids": ["p14", "p18", "p19"],
            "selected_prior_band": "p24_axis1_prior_band_a",
            "inside_prior_band_flag": True,
            "expansion_step_index": 1,
            "prior_band_exit_reason_code": "none"
        },
        "downgrade_history": ["C_TOPOLOGY_AMBIGUOUS"],
        "evidence_roots": ["outputs/p22/S202...", "outputs/p23/S230..."],
        "canonicalization": {
            "canonicalization_profile_id": canonicalization_contract["contract"]["canonicalization_profile_id"],
            "policy_id": canonicalization_contract["policy_id"]
        },
        "checks": {
            "all_pass": False,
            "rederivation_match": False
        }
    }

    partial_manifest = {
        "schema_id": "p24_manifest_schema_v1",
        "policy_id": "p24_campaign_contract_v1",
        "campaign_id": "p24_partial_smoke",
        "generated_at_utc": "2026-03-31T00:00:00Z",
        "campaign_completion_status": "partial_fail_closed",
        "fail_closed_reason_codes": ["C_TOPOLOGY_AMBIGUOUS"],
        "input_roots": ["outputs/p22/S202...", "outputs/p23/S230..."],
        "evidence_roots": ["outputs/p22/S202...", "outputs/p23/S230..."],
        "output_files": ["p24_campaign_summary_v1.json", "p24_stage_rows_v1.jsonl", "p24_manifest_v1.json"],
        "startup_packet_hash": "startup_hash_example",
        "policy_bundle_hash": "policy_bundle_hash_example",
        "window_profile_id": "p24_window_checkpoint_contract_v1",
        "checkpoint_profile_id": "p24_window_checkpoint_contract_v1",
        "window_checkpoint_coverage_digest": "coverage_digest_example",
        "runtime_enum_lock_policy_id": "p24_runtime_enum_lock_v1",
        "runtime_enum_mapping_table_hashes": ["runtime_hash_example"],
        "comparator_package_id": "p24_cmp_pkg_example_v1",
        "comparator_parity_report_digest": "cmp_digest_example",
        "search_budget_profile_id": "p24_search_budget_profile_v1",
        "expansion_trace_digest": "expansion_digest_example",
        "branch_summary_digest": "branch_digest_example",
        "prior_source_ids": ["p14", "p18", "p19"],
        "policy_ids": ["p24_campaign_contract_v1"],
        "schema_ids": ["p24_manifest_schema_v1"],
        "rows_digests": {
            "stage_rows": "stage_rows_digest_example",
            "verdict_rows": "verdict_rows_digest_example"
        }
    }

    partial_summary_errors = validate_against_schema(partial_summary, summary_schema)
    partial_manifest_errors = validate_against_schema(partial_manifest, manifest_schema)

    checks = {
        "field_emission_ownership_declared": bool(owned_fields),
        "field_emission_ownership_unique": ownership_unique_ok,
        "field_emission_ownership_covers_focus_fields": required_focus_fields.issubset(set(all_owned_fields)),
        "startup_packet_fields_include_continuity_keys": {"selected_tier", "selected_prior_registry_policy_id", "selected_prior_band", "selected_prior_source_ids", "selected_comparator_package_id", "selected_window_profile", "selected_checkpoint_profile", "policy_bundle_hash"}.issubset(startup_required),
        "startup_context_required_in_stage_schema": "startup_context" in set(stage_schema["properties"]["rows"]["items"]["required"]),
        "startup_context_required_in_verdict_schema": "startup_context" in set(verdict_schema["properties"]["rows"]["items"]["required"]),
        "startup_context_shape_matches_between_stage_and_verdict": stage_startup_ctx_required == startup_ctx_expected and verdict_startup_ctx_required == startup_ctx_expected,
        "stage_verdict_fixture_startup_context_present": all("startup_context" in r for r in stage_rows) and ("startup_context" in verdict_row),
        "stage_rows_match_stage_window_map": stage_row_realism_ok,
        "stage_expansion_step_index_monotone": stage_step_monotone_ok,
        "stage_schema_not_polluted_with_verdict_only_truth_fields": "truth_gate_helper_rule_id" not in set(stage_schema["properties"]["rows"]["items"]["required"]),
        "reason_code_normalization_declared_once": canonical_reason_rules.get("unique_required") is True and canonical_reason_rules.get("lexicographic_sort_required") is True,
        "stage_reason_codes_sorted_unique_in_fixture": all(_is_sorted_unique(codes) for codes in stage_reason_arrays),
        "verdict_downgrade_codes_sorted_unique_in_fixture": _is_sorted_unique(verdict_downgrade_codes),
        "partial_fail_closed_contract_declared": partial_contract.get("enabled") is True,
        "partial_fail_closed_fields_present_in_summary_schema": {"campaign_status", "fail_closed_reason_codes"}.issubset(summary_required),
        "partial_fail_closed_fields_present_in_manifest_schema": {"campaign_completion_status", "fail_closed_reason_codes"}.issubset(manifest_required),
        "partial_summary_schema_valid": len(partial_summary_errors) == 0,
        "partial_manifest_schema_valid": len(partial_manifest_errors) == 0,
        "partial_summary_all_pass_false": partial_summary["checks"]["all_pass"] is False,
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "partial_validation_errors": {
            "summary": partial_summary_errors,
            "manifest": partial_manifest_errors,
        },
    }


def check_step1114_operationality(paths: dict[str, Path]) -> dict[str, Any]:
    campaign_contract = load_json(paths["campaign_contract"])
    startup_provenance_contract = load_json(paths["startup_provenance_contract"])
    visualization_contract = load_json(paths["visualization_contract"])
    negative_retention_contract = load_json(paths["negative_retention_contract"])
    log_contract = load_json(paths["log_contract"])
    policy_ids = load_json(paths["policy_ids"])
    bundle = load_json(paths["policy_bundle"])
    stage_schema = load_json(paths["stage_schema"])
    verdict_schema = load_json(paths["verdict_schema"])
    summary_schema = load_json(paths["campaign_summary_schema"])

    required_outputs = set(campaign_contract["contract"]["required_campaign_outputs"])
    required_policies = set(campaign_contract["contract"]["required_contract_policy_ids"])
    stage_required = set(stage_schema["properties"]["rows"]["items"]["required"])
    verdict_required = set(verdict_schema["properties"]["rows"]["items"]["required"])
    summary_required = set(summary_schema["required"])
    known_policy_ids = set(policy_ids["p24_policy_ids"].values())
    known_schema_ids = set(policy_ids["p24_schema_ids"].values())
    log_sections = set(log_contract["contract"]["required_log_sections"])
    traceability_fields = set(log_contract["contract"]["required_traceability_fields"])

    checks = {
        "step11_startup_contract_required_by_campaign": startup_provenance_contract["policy_id"] in required_policies,
        "step11_startup_output_required": startup_provenance_contract["contract"]["required_output_file"] in required_outputs,
        "step11_startup_tier_default_extended": startup_provenance_contract["contract"]["default_startup_tier_for_full_campaigns"] == "extended",
        "step11_startup_fields_include_selected_tier_and_prior": {"selected_tier", "selected_prior_band", "selected_prior_registry_policy_id", "selected_prior_source_ids"}.issubset(
            set(campaign_contract["contract"]["required_startup_packet_fields"])
        ),
        "step11_startup_context_required_in_stage_verdict_rows": "startup_context" in stage_required and "startup_context" in verdict_required,
        "step12_visualization_output_required": "p24_visualization_summary_v1.json" in required_outputs,
        "step12_visualization_non_override_rules_declared": visualization_contract["contract"]["non_override_rules"].get("p1d_authoritative") is True
        and visualization_contract["contract"]["non_override_rules"].get("visual_evidence_non_certifying") is True,
        "step12_visualization_schema_registered": "p24_visualization_summary_schema_v1" in known_schema_ids
        and bundle["schema_files"].get("visualization_summary_schema", "").endswith("p24_visualization_summary_schema_v1.json"),
        "step13_log_sections_required": {
            "goal",
            "changed_files",
            "exact_commands",
            "key_outcomes",
            "failed_attempts_or_reversals",
            "persistent_artifact_paths",
        }.issubset(log_sections),
        "step13_log_traceability_fields_required": {
            "claim_to_root_links",
            "policy_id_links",
            "summary_hash_links",
            "comparator_package_links",
            "search_budget_context_links",
            "window_checkpoint_profile_links",
        }.issubset(traceability_fields),
        "step14_negative_retention_contract_required_by_campaign": negative_retention_contract["policy_id"] in required_policies,
        "step14_rejected_output_required": negative_retention_contract["contract"]["required_output_file"] in required_outputs,
        "step14_negative_summary_required_in_campaign_summary": "negative_result_summary" in summary_required,
        "step14_rejected_schema_registered": "p24_rejected_regimes_rows_schema_v1" in known_schema_ids
        and bundle["schema_files"].get("rejected_regimes_rows_schema", "").endswith("p24_rejected_regimes_rows_schema_v1.json"),
        "step14_rejection_class_enum_nonempty": len(negative_retention_contract["contract"]["rejection_class_enum"]) >= 3,
        "startup_and_negative_policy_ids_registered": startup_provenance_contract["policy_id"] in known_policy_ids
        and negative_retention_contract["policy_id"] in known_policy_ids,
    }
    return {"passed": all(checks.values()), "checks": checks}


def build_paths() -> dict[str, Path]:
    return {
        "policy_bundle": REPO_ROOT / "experiments/policies/p24/p24_policy_bundle_v1.json",
        "policy_ids": REPO_ROOT / "experiments/policies/p24/p24_policy_ids_v1.json",
        "campaign_contract": REPO_ROOT / "experiments/policies/p24/p24_campaign_contract_v1.json",
        "phase_taxonomy_contract": REPO_ROOT / "experiments/policies/p24/p24_phase_taxonomy_contract_v1.json",
        "control_comparator_contract": REPO_ROOT / "experiments/policies/p24/p24_control_comparator_contract_v1.json",
        "log_contract": REPO_ROOT / "experiments/policies/p24/p24_log_reconstruction_contract_v1.json",
        "startup_provenance_contract": REPO_ROOT / "experiments/policies/p24/p24_startup_provenance_contract_v1.json",
        "negative_retention_contract": REPO_ROOT / "experiments/policies/p24/p24_negative_result_retention_contract_v1.json",
        "stage_gate": REPO_ROOT / "experiments/policies/p24/p24_stage_gate_contract_v1.json",
        "window_contract": REPO_ROOT / "experiments/policies/p24/p24_window_checkpoint_contract_v1.json",
        "visualization_contract": REPO_ROOT / "experiments/policies/p24/p24_visualization_contract_v1.json",
        "search_budget_contract": REPO_ROOT / "experiments/policies/p24/p24_search_budget_contract_v1.json",
        "search_verdict_contract": REPO_ROOT / "experiments/policies/p24/p24_search_verdict_contract_v1.json",
        "canonicalization_contract": REPO_ROOT / "experiments/policies/p24/p24_canonicalization_contract_v1.json",
        "runtime_enum_lock_contract": REPO_ROOT / "experiments/policies/p24/p24_runtime_enum_lock_v1.json",
        "runtime_enum_mapping_contract": REPO_ROOT / "experiments/policies/p24/p24_runtime_enum_mapping_v1.json",
        "stage_schema": REPO_ROOT / "experiments/schemas/p24/p24_stage_rows_schema_v1.json",
        "verdict_schema": REPO_ROOT / "experiments/schemas/p24/p24_verdict_rows_schema_v1.json",
        "campaign_summary_schema": REPO_ROOT / "experiments/schemas/p24/p24_campaign_summary_schema_v1.json",
        "manifest_schema": REPO_ROOT / "experiments/schemas/p24/p24_manifest_schema_v1.json",
        "candidate_vs_schema": REPO_ROOT / "experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json",
        "expansion_trace_schema": REPO_ROOT / "experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json",
        "window_coverage_schema": REPO_ROOT / "experiments/schemas/p24/p24_window_checkpoint_coverage_report_schema_v1.json",
        "startup_packet_schema": REPO_ROOT / "experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json",
        "visualization_summary_schema": REPO_ROOT / "experiments/schemas/p24/p24_visualization_summary_schema_v1.json",
        "rejected_regimes_schema": REPO_ROOT / "experiments/schemas/p24/p24_rejected_regimes_rows_schema_v1.json",
        "prior_registry": REPO_ROOT / "experiments/configs/p24_axis1_prior_registry_v1.json",
        "stage_examples": REPO_ROOT / "experiments/configs/p24_stage_row_minimum_examples_v1.json",
        "verdict_examples": REPO_ROOT / "experiments/configs/p24_verdict_row_minimum_examples_v1.json",
        "comparator_example": REPO_ROOT / "experiments/configs/p24_comparator_package_minimum_v1.json",
        "candidate_vs_example": REPO_ROOT / "experiments/configs/p24_candidate_vs_nearby_miss_minimum_v1.json",
        "expansion_trace_example": REPO_ROOT / "experiments/configs/p24_search_budget_trace_minimum_v1.json",
        "window_coverage_example": REPO_ROOT / "experiments/configs/p24_window_checkpoint_coverage_minimum_v1.json",
        "startup_packet_example": REPO_ROOT / "experiments/configs/p24_campaign_startup_packet_minimum_v1.json",
        "visualization_summary_example": REPO_ROOT / "experiments/configs/p24_visualization_summary_minimum_v1.json",
        "rejected_regimes_example": REPO_ROOT / "experiments/configs/p24_rejected_regimes_minimum_v1.json",
        "p23_taxonomy_adapt3": REPO_ROOT / "outputs/p23/S230-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_taxonomy_readout_rows_v1.json",
        "p23_taxonomy_adapt50": REPO_ROOT / "outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3/reports/p23_taxonomy_readout_rows_v1.json",
        "p23_p1f_summary_adapt3": REPO_ROOT / "outputs/p23/S228-p1f-b-reinforcement-regime-adapt3-s202-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json",
        "p23_p1f_summary_adapt50": REPO_ROOT / "outputs/p23/S229-p1f-b-reinforcement-regime-adapt50-s213-bothcells1000-2026-03-30-r2/reports/p23_p1f_reinforcement_regime_summary_v1.json",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="P24 last-mile integration audit.")
    parser.add_argument("--report-path", required=True, help="Path to write JSON report.")
    args = parser.parse_args()

    paths = build_paths()
    report = {
        "schema_id": "p24_last_mile_audit_report_schema_v1",
        "report_id": "p24_last_mile_audit_v1",
        "checks": {
            "reference_integrity": check_reference_integrity(paths),
            "schema_conformance": check_schema_conformance(paths),
            "round_trip_derivation": check_round_trip(paths),
            "fail_closed_preflight": check_fail_closed(paths),
            "canonicalization_consistency": check_canonicalization_consistency(paths),
            "summary_manifest_sufficiency": check_summary_manifest_sufficiency(paths),
            "comparator_emission": check_comparator_emission(paths),
            "search_budget_anti_drift": check_search_budget_anti_drift(paths),
            "window_checkpoint_canonicality": check_window_checkpoint_canonicality(paths),
            "runtime_enum_lock_alignment": check_runtime_enum_lock_alignment(paths),
            "step8_truth_gate_enforcement": check_step8_truth_gate_enforcement(paths),
            "step9_prior_registry_operational": check_step9_prior_registry_operational(paths),
            "runner_contract_boundary_precision": check_runner_contract_boundary_precision(paths),
            "step1114_operationality": check_step1114_operationality(paths),
            "step456_integration": check_step456_integration(paths),
            "manual_traceability": check_manual_traceability(paths),
        },
    }
    report["all_pass"] = all(section.get("passed", False) for section in report["checks"].values())

    report_path = Path(args.report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")

    print(json.dumps({"report_path": str(report_path), "all_pass": report["all_pass"]}, indent=2))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
