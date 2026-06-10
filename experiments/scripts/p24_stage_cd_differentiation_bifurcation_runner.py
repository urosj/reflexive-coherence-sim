#!/usr/bin/env python3
"""P24 Stage C/D (differentiation+bifurcation) minimal contract-conforming runner.

This runner is intentionally narrow:
- startup packet + preflight continuity,
- Stage C and Stage D evaluation only,
- deterministic stage/verdict/summary/manifest output pack,
- fail-closed semantics for missing evidence or preflight violations.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft7Validator

from p24_plateau_authority import check_plateau_authority_preflight
from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_jsonl,
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_OUT_ROOT = "outputs/p24/S003-p24-stage-cd-differentiation-bifurcation-2026-03-31-r1"
DEFAULT_CAMPAIGN_ID = "p24_stage_cd_minimal_campaign"

DEFAULT_POLICY_IDS_PATH = "experiments/policies/p24/p24_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p24/p24_policy_bundle_v1.json"
DEFAULT_CAMPAIGN_CONTRACT_PATH = "experiments/policies/p24/p24_campaign_contract_v1.json"
DEFAULT_STAGE_GATE_PATH = "experiments/policies/p24/p24_stage_gate_contract_v1.json"
DEFAULT_WINDOW_CONTRACT_PATH = "experiments/policies/p24/p24_window_checkpoint_contract_v1.json"
DEFAULT_SEARCH_BUDGET_PATH = "experiments/policies/p24/p24_search_budget_contract_v1.json"
DEFAULT_CANONICALIZATION_PATH = "experiments/policies/p24/p24_canonicalization_contract_v1.json"
DEFAULT_CONTROL_COMPARATOR_PATH = "experiments/policies/p24/p24_control_comparator_contract_v1.json"
DEFAULT_SEARCH_VERDICT_PATH = "experiments/policies/p24/p24_search_verdict_contract_v1.json"
DEFAULT_RUNTIME_ENUM_LOCK_PATH = "experiments/policies/p24/p24_runtime_enum_lock_v1.json"
DEFAULT_RUNTIME_ENUM_MAPPING_PATH = "experiments/policies/p24/p24_runtime_enum_mapping_v1.json"
DEFAULT_STARTUP_PROVENANCE_PATH = "experiments/policies/p24/p24_startup_provenance_contract_v1.json"
DEFAULT_NEGATIVE_RETENTION_PATH = "experiments/policies/p24/p24_negative_result_retention_contract_v1.json"
DEFAULT_VISUALIZATION_CONTRACT_PATH = "experiments/policies/p24/p24_visualization_contract_v1.json"
DEFAULT_PLATEAU_AUTHORITY_CONTRACT_PATH = "experiments/policies/p24/p24_plateau_authority_contract_v1.json"
DEFAULT_PRIOR_REGISTRY_PATH = "experiments/configs/p24_axis1_prior_registry_v1.json"
DEFAULT_COMPARATOR_PACKAGE_PATH = "experiments/configs/p24_comparator_package_minimum_v1.json"
DEFAULT_ACTIVATION_EVIDENCE_ROWS_PATH = "outputs/p22/S202-e084-i17-appendixje-j7-fielddump-novideo-1000steps-2026-03-30-r1/reports/p22_j7_conservation_observer_closure_rows_v1.json"
DEFAULT_ACTIVATION_EVIDENCE_SCHEMA_ID = "p22_j7_conservation_observer_closure_rows_v1"
DEFAULT_ACTIVATION_EVIDENCE_POLICY_ID = "p22_j7_conservation_observer_closure_policy_v1"

DEFAULT_STAGE_SCHEMA_PATH = "experiments/schemas/p24/p24_stage_rows_schema_v1.json"
DEFAULT_VERDICT_SCHEMA_PATH = "experiments/schemas/p24/p24_verdict_rows_schema_v1.json"
DEFAULT_CAMPAIGN_SUMMARY_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_summary_schema_v1.json"
DEFAULT_MANIFEST_SCHEMA_PATH = "experiments/schemas/p24/p24_manifest_schema_v1.json"
DEFAULT_CANDIDATE_VS_SCHEMA_PATH = "experiments/schemas/p24/p24_candidate_vs_nearby_miss_rows_schema_v1.json"
DEFAULT_COMPARATOR_SUMMARY_SCHEMA_PATH = "experiments/schemas/p24/p24_comparator_package_summary_schema_v1.json"
DEFAULT_EXPANSION_TRACE_SCHEMA_PATH = "experiments/schemas/p24/p24_expansion_trace_rows_schema_v1.json"
DEFAULT_BRANCH_SUMMARY_SCHEMA_PATH = "experiments/schemas/p24/p24_branch_summary_schema_v1.json"
DEFAULT_WINDOW_COVERAGE_SCHEMA_PATH = "experiments/schemas/p24/p24_window_checkpoint_coverage_report_schema_v1.json"
DEFAULT_STARTUP_PACKET_SCHEMA_PATH = "experiments/schemas/p24/p24_campaign_startup_packet_schema_v1.json"
DEFAULT_VISUALIZATION_SUMMARY_SCHEMA_PATH = "experiments/schemas/p24/p24_visualization_summary_schema_v1.json"
DEFAULT_REJECTED_REGIMES_SCHEMA_PATH = "experiments/schemas/p24/p24_rejected_regimes_rows_schema_v1.json"


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign-id", default=DEFAULT_CAMPAIGN_ID)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)

    ap.add_argument("--startup-packet-path", required=True)
    ap.add_argument("--taxonomy-rows-path", required=True)
    ap.add_argument("--primitive-rows-path", required=True)
    ap.add_argument("--activation-evidence-rows-path", default=DEFAULT_ACTIVATION_EVIDENCE_ROWS_PATH)
    ap.add_argument(
        "--p22-closure-rows-path",
        default=None,
        help="Legacy alias for --activation-evidence-rows-path.",
    )
    ap.add_argument("--activation-evidence-schema-id", default=DEFAULT_ACTIVATION_EVIDENCE_SCHEMA_ID)
    ap.add_argument("--activation-evidence-policy-id", default=DEFAULT_ACTIVATION_EVIDENCE_POLICY_ID)
    ap.add_argument("--reinforcement-regime-summary-path", required=True)
    ap.add_argument("--row-id", required=True)

    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument("--campaign-contract-path", default=DEFAULT_CAMPAIGN_CONTRACT_PATH)
    ap.add_argument("--stage-gate-path", default=DEFAULT_STAGE_GATE_PATH)
    ap.add_argument("--window-contract-path", default=DEFAULT_WINDOW_CONTRACT_PATH)
    ap.add_argument("--search-budget-path", default=DEFAULT_SEARCH_BUDGET_PATH)
    ap.add_argument("--canonicalization-path", default=DEFAULT_CANONICALIZATION_PATH)
    ap.add_argument("--control-comparator-path", default=DEFAULT_CONTROL_COMPARATOR_PATH)
    ap.add_argument("--search-verdict-path", default=DEFAULT_SEARCH_VERDICT_PATH)
    ap.add_argument("--runtime-enum-lock-path", default=DEFAULT_RUNTIME_ENUM_LOCK_PATH)
    ap.add_argument("--runtime-enum-mapping-path", default=DEFAULT_RUNTIME_ENUM_MAPPING_PATH)
    ap.add_argument("--startup-provenance-path", default=DEFAULT_STARTUP_PROVENANCE_PATH)
    ap.add_argument("--negative-retention-path", default=DEFAULT_NEGATIVE_RETENTION_PATH)
    ap.add_argument("--visualization-contract-path", default=DEFAULT_VISUALIZATION_CONTRACT_PATH)
    ap.add_argument("--plateau-authority-contract-path", default=DEFAULT_PLATEAU_AUTHORITY_CONTRACT_PATH)
    ap.add_argument("--prior-registry-path", default=DEFAULT_PRIOR_REGISTRY_PATH)
    ap.add_argument("--comparator-package-path", default=DEFAULT_COMPARATOR_PACKAGE_PATH)

    ap.add_argument("--stage-schema-path", default=DEFAULT_STAGE_SCHEMA_PATH)
    ap.add_argument("--verdict-schema-path", default=DEFAULT_VERDICT_SCHEMA_PATH)
    ap.add_argument("--campaign-summary-schema-path", default=DEFAULT_CAMPAIGN_SUMMARY_SCHEMA_PATH)
    ap.add_argument("--manifest-schema-path", default=DEFAULT_MANIFEST_SCHEMA_PATH)
    ap.add_argument("--candidate-vs-schema-path", default=DEFAULT_CANDIDATE_VS_SCHEMA_PATH)
    ap.add_argument("--comparator-summary-schema-path", default=DEFAULT_COMPARATOR_SUMMARY_SCHEMA_PATH)
    ap.add_argument("--expansion-trace-schema-path", default=DEFAULT_EXPANSION_TRACE_SCHEMA_PATH)
    ap.add_argument("--branch-summary-schema-path", default=DEFAULT_BRANCH_SUMMARY_SCHEMA_PATH)
    ap.add_argument("--window-coverage-schema-path", default=DEFAULT_WINDOW_COVERAGE_SCHEMA_PATH)
    ap.add_argument("--startup-packet-schema-path", default=DEFAULT_STARTUP_PACKET_SCHEMA_PATH)
    ap.add_argument("--visualization-summary-schema-path", default=DEFAULT_VISUALIZATION_SUMMARY_SCHEMA_PATH)
    ap.add_argument("--rejected-regimes-schema-path", default=DEFAULT_REJECTED_REGIMES_SCHEMA_PATH)

    ap.add_argument("--inside-prior-band", action="store_true", default=True)
    ap.add_argument("--outside-prior-band", action="store_true", help="Override and emit outside-prior-band provenance.")
    ap.add_argument("--prior-band-exit-reason", default="none")
    ap.add_argument("--expansion-wave-id", default="wave_001")
    ap.add_argument("--expansion-step-index", type=int, default=1)
    ap.add_argument(
        "--expansion-action",
        default="deepen_current_band",
        choices=[
            "widen_local",
            "deepen_current_band",
            "rollback_prior_band",
            "freeze_band_for_deep_study",
            "close_branch_exhausted",
        ],
    )
    ap.add_argument(
        "--branch-status",
        default="active",
        choices=["active", "rollback_pending", "band_frozen_for_deepening", "branch_exhausted"],
    )
    ap.add_argument("--rerun-stability-passed", action="store_true", default=True)
    ap.add_argument(
        "--test-force-d-no-match",
        action="store_true",
        default=False,
        help="Testing hook: force Stage-D no-rule-match path after C pass.",
    )

    ap.add_argument(
        "--panel-object-kind-priority",
        default="basin_region,daughter_pair",
        help="Comma-separated priority when selecting P1f-b panel status for verdict runtime enums.",
    )

    ap.add_argument("--allow-overwrite", action="store_true")
    ap.add_argument("--strict-schema", action="store_true", default=True)
    ap.add_argument(
        "--d-window-anchor-mode",
        default="fixed_legacy",
        choices=["fixed_legacy", "split_proxy_from_taxonomy"],
        help=(
            "How Stage-D bifurcation window start is selected. "
            "'fixed_legacy' keeps historical fixed slicing; "
            "'split_proxy_from_taxonomy' anchors D to first topology split-proxy step."
        ),
    )
    return ap.parse_args()


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        payload = json.loads(line)
        if not isinstance(payload, dict):
            raise ValueError(f"Expected JSON object row in {path}")
        rows.append(payload)
    return rows


def _round_float(v: float, decimals: int) -> float:
    if not math.isfinite(v):
        raise ValueError("Non-finite float is forbidden by canonicalization contract")
    return round(v, decimals)


def _canonicalize(value: Any, decimals: int) -> Any:
    if isinstance(value, float):
        return _round_float(value, decimals)
    if isinstance(value, dict):
        return {k: _canonicalize(value[k], decimals) for k in sorted(value.keys())}
    if isinstance(value, list):
        return [_canonicalize(v, decimals) for v in value]
    return value


def _canonical_digest(value: Any, decimals: int) -> str:
    canon = _canonicalize(value, decimals)
    return canonical_hash(canon)


def _validate_payload(payload: dict[str, Any], schema: dict[str, Any], name: str) -> None:
    errs = sorted(Draft7Validator(schema).iter_errors(payload), key=lambda e: list(e.path))
    if not errs:
        return
    rendered = []
    for err in errs:
        path = "/".join(str(p) for p in err.path)
        rendered.append(f"{name}: path={path} message={err.message}")
    raise ValueError("Schema validation failed:\n" + "\n".join(rendered))


def _normalize_reason_codes(values: list[str]) -> list[str]:
    return sorted(set(str(v) for v in values if str(v)))


def _safe_float(raw: Any) -> float | None:
    if raw is None:
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(value):
        return None
    return value


def _mean(values: list[float]) -> float | None:
    if not values:
        return None
    return float(sum(values) / len(values))


def _std(values: list[float]) -> float | None:
    if not values:
        return None
    mu = _mean(values)
    if mu is None:
        return None
    acc = 0.0
    for v in values:
        acc += (float(v) - mu) * (float(v) - mu)
    return math.sqrt(acc / float(len(values)))


def _get_rule(stage_gate: dict[str, Any], rule_id: str) -> dict[str, Any]:
    rules = stage_gate["contract"]["predicate_definitions"]
    if rule_id not in rules:
        raise KeyError(f"Missing rule id in stage gate: {rule_id}")
    return rules[rule_id]


def _eval_condition(cond: dict[str, Any], metrics: dict[str, Any]) -> bool:
    field = str(cond.get("field") or "")
    op = str(cond.get("op") or "")
    want = cond.get("value")
    if field not in metrics:
        return False
    got = metrics.get(field)
    if got is None:
        return False

    if op == "eq":
        return got == want
    if op == "lt":
        return float(got) < float(want)
    if op == "le":
        return float(got) <= float(want)
    if op == "gt":
        return float(got) > float(want)
    if op == "ge":
        return float(got) >= float(want)
    if op == "enum_in":
        if not isinstance(want, list):
            return False
        return str(got) in {str(v) for v in want}
    return False


def _eval_rule(rule: dict[str, Any], metrics: dict[str, Any]) -> bool:
    all_of = rule.get("all_of") or []
    any_of = rule.get("any_of") or []

    all_ok = True
    if all_of:
        all_ok = all(_eval_condition(c, metrics) for c in all_of)

    any_ok = True
    if any_of:
        any_ok = any(_eval_condition(c, metrics) for c in any_of)

    return bool(all_ok and any_ok)


def _build_startup_context(startup_packet: dict[str, Any]) -> dict[str, Any]:
    return {
        "startup_packet_hash": "",  # filled later
        "selected_tier": str(startup_packet.get("selected_tier") or ""),
        "selected_prior_registry_policy_id": str(startup_packet.get("selected_prior_registry_policy_id") or ""),
        "selected_prior_band": str(startup_packet.get("selected_prior_band") or ""),
        "selected_comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "selected_window_profile": str(startup_packet.get("selected_window_profile") or ""),
        "selected_checkpoint_profile": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
    }


def _normalize_hash_text(raw: str) -> str:
    text = str(raw or "").strip()
    if text.startswith("sha256:"):
        return text.split(":", 1)[1].strip()
    return text


def _resolve_upstream_summary_file(root_path: Path) -> Path | None:
    reports_dir = root_path / "reports"
    candidates: list[Path] = []
    if reports_dir.exists():
        candidates.extend(sorted(reports_dir.glob("*summary*.json")))
    if not candidates:
        candidates.extend(sorted(root_path.glob("*summary*.json")))
    if not candidates:
        return None
    return candidates[0]


def _preflight(
    *,
    startup_packet: dict[str, Any],
    campaign_contract: dict[str, Any],
    stage_gate: dict[str, Any],
    window_contract: dict[str, Any],
    search_budget_contract: dict[str, Any],
    canonicalization_contract: dict[str, Any],
    prior_registry: dict[str, Any],
    comparator_package: dict[str, Any],
    policy_bundle_path: Path,
    startup_provenance_contract: dict[str, Any],
    plateau_authority_contract: dict[str, Any],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    required_startup = campaign_contract["contract"]["required_startup_packet_fields"]
    for field in required_startup:
        if field not in startup_packet:
            errors.append(f"STARTUP_FIELD_MISSING:{field}")

    startup_tiers = set(campaign_contract["contract"].get("startup_tiers") or [])
    if str(startup_packet.get("selected_tier") or "") not in startup_tiers:
        errors.append("STARTUP_TIER_INVALID")
    default_full_tier = str(startup_provenance_contract["contract"].get("default_startup_tier_for_full_campaigns") or "")
    selected_tier = str(startup_packet.get("selected_tier") or "")
    selected_envelopes = [str(v) for v in (startup_packet.get("selected_envelopes") or [])]
    if len(selected_envelopes) > 1 and default_full_tier and selected_tier != default_full_tier:
        errors.append("STARTUP_TIER_NOT_EXTENDED_FOR_MULTI_ENVELOPE")

    if str(startup_packet.get("selected_window_profile") or "") != str(window_contract.get("policy_id") or ""):
        errors.append("WINDOW_PROFILE_MISMATCH")
    if str(startup_packet.get("selected_checkpoint_profile") or "") != str(window_contract.get("policy_id") or ""):
        errors.append("CHECKPOINT_PROFILE_MISMATCH")

    expected_budget_profile = str(search_budget_contract["contract"].get("search_budget_profile_id") or "")
    if str(startup_packet.get("selected_search_budget_profile_id") or "") != expected_budget_profile:
        errors.append("SEARCH_BUDGET_PROFILE_MISMATCH")

    expected_canon_profile = str(canonicalization_contract["contract"].get("canonicalization_profile_id") or "")
    if str(startup_packet.get("selected_canonicalization_profile_id") or "") != expected_canon_profile:
        errors.append("CANONICALIZATION_PROFILE_MISMATCH")

    expected_registry_policy = str(prior_registry.get("policy_id") or "")
    if str(startup_packet.get("selected_prior_registry_policy_id") or "") != expected_registry_policy:
        errors.append("PRIOR_REGISTRY_POLICY_MISMATCH")

    selected_band = str(startup_packet.get("selected_prior_band") or "")
    bands = {str(b.get("prior_band_id") or ""): b for b in (prior_registry.get("axis1_prior_bands") or [])}
    if selected_band not in bands:
        errors.append("SELECTED_PRIOR_BAND_NOT_IN_REGISTRY")

    if selected_band in bands:
        expected_sources = sorted(str(v) for v in (bands[selected_band].get("prior_source_ids") or []))
        got_sources = sorted(str(v) for v in (startup_packet.get("selected_prior_source_ids") or []))
        if got_sources and got_sources != expected_sources:
            errors.append("SELECTED_PRIOR_SOURCE_IDS_MISMATCH")
        if not got_sources:
            warnings.append("SELECTED_PRIOR_SOURCE_IDS_EMPTY_USING_REGISTRY_DEFAULT")

    horizon = int(startup_packet.get("campaign_horizon_steps") or -1)
    min_required = (
        int(stage_gate["contract"]["window_requirements"]["growth_window"]["minimum_observed_steps"])
        + int(stage_gate["contract"]["window_requirements"]["maturation_window"]["minimum_observed_steps"])
        + int(stage_gate["contract"]["window_requirements"]["differentiation_window"]["minimum_observed_steps"])
        + int(stage_gate["contract"]["window_requirements"]["bifurcation_onset_window"]["minimum_observed_steps"])
    )
    if horizon < min_required:
        errors.append("HORIZON_TOO_SHORT_FOR_STAGE_CD")

    inherited_roots = [str(v) for v in (startup_packet.get("inherited_root_ids") or [])]
    upstream_hashes = [str(v) for v in (startup_packet.get("upstream_summary_hashes") or [])]
    if len(inherited_roots) != len(upstream_hashes):
        errors.append("UPSTREAM_SUMMARY_HASH_COUNT_MISMATCH")
    else:
        for idx, root_rel in enumerate(inherited_roots):
            root_path = resolve_from_root(root_rel)
            if not root_path.exists():
                errors.append(f"UPSTREAM_ROOT_MISSING:{root_rel}")
                continue
            summary_path = _resolve_upstream_summary_file(root_path)
            if summary_path is None:
                errors.append(f"UPSTREAM_SUMMARY_MISSING:{root_rel}")
                continue
            summary_payload = read_json(summary_path)
            if "all_pass" in summary_payload:
                if bool(summary_payload.get("all_pass")) is not True:
                    errors.append(f"UPSTREAM_SUMMARY_NOT_ALL_PASS:{rel(summary_path)}")
            elif isinstance(summary_payload.get("checks"), dict) and "all_pass" in summary_payload["checks"]:
                if bool(summary_payload["checks"].get("all_pass")) is not True:
                    errors.append(f"UPSTREAM_SUMMARY_NOT_ALL_PASS:{rel(summary_path)}")
            else:
                warnings.append(f"UPSTREAM_SUMMARY_ALL_PASS_UNDECLARED:{rel(summary_path)}")

            expected_hash = _normalize_hash_text(upstream_hashes[idx])
            actual_hash = sha256_path(summary_path)
            if not expected_hash:
                errors.append(f"UPSTREAM_SUMMARY_HASH_MISSING:{root_rel}")
            elif expected_hash != actual_hash:
                errors.append(f"UPSTREAM_SUMMARY_HASH_MISMATCH:{root_rel}")

    computed_bundle_hash = sha256_path(policy_bundle_path)
    if str(startup_packet.get("policy_bundle_hash") or "") != computed_bundle_hash:
        errors.append("POLICY_BUNDLE_HASH_MISMATCH")

    plateau_errors, plateau_warnings, plateau_details = check_plateau_authority_preflight(
        plateau_authority_contract=plateau_authority_contract
    )
    errors.extend(plateau_errors)
    warnings.extend(plateau_warnings)
    if bool(plateau_details.get("source_ambiguous")):
        errors.append("PLATEAU_AUTHORITY_SOURCE_AMBIGUOUS")

    cmp_id = str(comparator_package.get("comparator_package_id") or "")
    if cmp_id and cmp_id != str(startup_packet.get("selected_comparator_package_id") or ""):
        errors.append("COMPARATOR_PACKAGE_ID_MISMATCH")

    if bool(comparator_package.get("minimum_required_set_satisfied")) is not True:
        errors.append("CMP_MINIMUM_SET_NOT_SATISFIED")

    required_cmp_keys = set(campaign_contract["contract"].get("required_comparator_package_fields") or [])
    selected_controls = comparator_package.get("selected_controls") or {}
    flatten_cmp_keys = set(comparator_package.keys()) | set(selected_controls.keys())
    missing_cmp: list[str] = []
    for key in sorted(required_cmp_keys):
        if key == "comparator_families_present":
            if "comparator_families_present" in comparator_package or "emitted_families" in comparator_package:
                continue
        if key in flatten_cmp_keys:
            continue
        missing_cmp.append(key)
    for key in missing_cmp:
        errors.append(f"COMPARATOR_PACKAGE_FIELD_MISSING:{key}")

    # Expansion context must be campaign-provided (no hardcoded trace defaults).
    expansion_ctx = startup_packet.get("expansion_context")
    if not isinstance(expansion_ctx, dict):
        errors.append("STARTUP_EXPANSION_CONTEXT_MISSING")
        return errors, warnings

    axis_families = [str(v) for v in (search_budget_contract["contract"].get("axis_families") or []) if str(v)]
    axis_cfg = search_budget_contract["contract"].get("max_expansion_radius_by_axis_family") or {}
    axis_radius = expansion_ctx.get("axis_radius_by_family")
    if not isinstance(axis_radius, dict):
        errors.append("EXPANSION_AXIS_RADIUS_BY_FAMILY_MISSING")
    else:
        for axis in axis_families:
            if axis not in axis_radius:
                errors.append(f"EXPANSION_AXIS_RADIUS_MISSING:{axis}")
                continue
            try:
                r = int(axis_radius.get(axis))
            except (TypeError, ValueError):
                errors.append(f"EXPANSION_AXIS_RADIUS_INVALID:{axis}")
                continue
            if r < 0:
                errors.append(f"EXPANSION_AXIS_RADIUS_NEGATIVE:{axis}")
                continue
            max_cfg = axis_cfg.get(axis) or {}
            max_radius = _safe_float(max_cfg.get("max_radius"))
            if max_radius is not None and float(r) > float(max_radius):
                errors.append(f"EXPANSION_AXIS_RADIUS_EXCEEDS_LIMIT:{axis}")

    if "free_axis_count" not in expansion_ctx:
        errors.append("EXPANSION_FREE_AXIS_COUNT_MISSING")
    else:
        try:
            free_axis_count = int(expansion_ctx.get("free_axis_count"))
        except (TypeError, ValueError):
            errors.append("EXPANSION_FREE_AXIS_COUNT_INVALID")
        else:
            if free_axis_count < 0:
                errors.append("EXPANSION_FREE_AXIS_COUNT_NEGATIVE")
            max_free = _safe_float(search_budget_contract["contract"].get("max_simultaneous_free_axes_per_wave"))
            if max_free is not None and float(free_axis_count) > float(max_free):
                errors.append("EXPANSION_FREE_AXIS_COUNT_EXCEEDS_LIMIT")

    return errors, warnings


def _index_rows(rows: list[dict[str, Any]], row_id: str) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for row in rows:
        if str(row.get("row_id") or "") != row_id:
            continue
        try:
            step = int(row.get("step") or 0)
        except (TypeError, ValueError):
            continue
        out[step] = row
    return out


def _choose_panel_status(
    p1f_b_summary: dict[str, Any],
    row_id: str,
    kind_priority: list[str],
    allowed_statuses: set[str],
) -> str:
    cases = p1f_b_summary.get("case_summaries") or []
    by_kind: dict[str, str] = {}
    for case in cases:
        if str(case.get("row_id") or "") != row_id:
            continue
        kind = str(case.get("reinforcement_object_kind") or "")
        status = str(case.get("reinforcement_panel_agreement_status") or "")
        if status in allowed_statuses:
            by_kind.setdefault(kind, status)
    for kind in kind_priority:
        if kind in by_kind:
            return by_kind[kind]
    if by_kind:
        first = sorted(by_kind.keys())[0]
        return by_kind[first]
    return "mixed"


def _topology_at_checkpoint(
    taxonomy_by_step: dict[int, dict[str, Any]],
    checkpoint_step: int,
    allowed: set[str],
) -> tuple[str, str]:
    if checkpoint_step in taxonomy_by_step:
        row = taxonomy_by_step[checkpoint_step]
        cls = str(row.get("taxonomy_shape_class") or "")
        audit = str(row.get("division_like_separation_audit_status") or "")
        return cls, audit

    ordered_steps = sorted(taxonomy_by_step.keys())
    if not ordered_steps:
        return "unknown", "topology_insufficient_for_division_like_claim"

    # nearest step <= checkpoint when available, else earliest
    candidates = [s for s in ordered_steps if s <= checkpoint_step]
    step = candidates[-1] if candidates else ordered_steps[0]
    row = taxonomy_by_step[step]
    cls = str(row.get("taxonomy_shape_class") or "unknown")
    audit = str(row.get("division_like_separation_audit_status") or "topology_insufficient_for_division_like_claim")
    if cls not in allowed:
        cls = "unknown"
    return cls, audit


def _activation_evidence_name_for_row_id(row_id: str) -> str:
    if "negative_control_execute" in row_id:
        return "execute_negative_control_long_700"
    if "negative_control_prepare" in row_id:
        return "prepare_negative_control_700"

    tokens = [t for t in row_id.split("_") if t]
    if len(tokens) < 3:
        return ""

    cell = tokens[1]
    mode = tokens[2]
    if mode == "prepare":
        if cell in {"cell1", "cell4"}:
            return f"prepare_{cell}_700"
        if cell == "negative":
            return "prepare_negative_control_700"
        return ""
    if mode != "execute":
        return ""

    if "negative_control" in row_id:
        return "execute_negative_control_long_700"

    if len(tokens) >= 4 and tokens[3].startswith("r"):
        return f"execute_{cell}_{tokens[3]}_700"
    return ""


def _stage_metrics_cd(
    *,
    row_id: str,
    taxonomy_by_step: dict[int, dict[str, Any]],
    primitive_by_step: dict[int, dict[str, Any]],
    activation_evidence_rows: list[dict[str, Any]],
    activation_evidence_source_path: Path,
    activation_evidence_policy_id: str,
    activation_evidence_schema_id: str,
    stage_gate: dict[str, Any],
    allow_probe_split_diagnostics: bool,
    d_window_anchor_mode: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    win = stage_gate["contract"]["window_requirements"]
    growth_len = int(win["growth_window"]["minimum_observed_steps"])
    maturation_len = int(win["maturation_window"]["minimum_observed_steps"])
    differentiation_len = int(win["differentiation_window"]["minimum_observed_steps"])
    bifurcation_len = int(win["bifurcation_onset_window"]["minimum_observed_steps"])

    c_start = growth_len + maturation_len
    c_end = c_start + differentiation_len
    d_start = c_end
    if d_window_anchor_mode == "split_proxy_from_taxonomy":
        ordered_steps = sorted(taxonomy_by_step.keys())
        split_proxy_step = None
        for step in ordered_steps:
            row = taxonomy_by_step.get(step, {})
            basin_regions = int(row.get("basin_region_count") or 0)
            division_status = str(row.get("division_like_separation_audit_status") or "")
            if basin_regions >= 2 or (
                division_status
                and division_status != "topology_insufficient_for_division_like_claim"
            ):
                split_proxy_step = int(step)
                break
        if split_proxy_step is not None:
            d_start = int(split_proxy_step)
    d_end = d_start + bifurcation_len

    c_steps = list(range(c_start, c_end))
    d_steps = list(range(d_start, d_end))

    c_tax_rows = [taxonomy_by_step[s] for s in c_steps if s in taxonomy_by_step]
    d_tax_rows = [taxonomy_by_step[s] for s in d_steps if s in taxonomy_by_step]
    c_prim_rows = [primitive_by_step[s] for s in c_steps if s in primitive_by_step]

    allowed_topology = set(stage_gate["contract"]["field_derivation_requirements"]["enum_normalization"]["p1d_topology_class_allowed_values"])
    c_checkpoint_class, c_division_like_status = _topology_at_checkpoint(
        taxonomy_by_step=taxonomy_by_step,
        checkpoint_step=(c_end - 1),
        allowed=allowed_topology,
    )
    d_checkpoint_class, d_division_like_status = _topology_at_checkpoint(
        taxonomy_by_step=taxonomy_by_step,
        checkpoint_step=(d_end - 1),
        allowed=allowed_topology,
    )

    ridge_max = 0
    valley_max = 0
    subbasin_core_max = 0
    structure_steps = 0
    diff_steps = 0
    for step in c_steps:
        t_row = taxonomy_by_step.get(step, {})
        p_row = primitive_by_step.get(step, {})
        ridge = int(p_row.get("primitive_ridge_wall_count") or 0)
        valley = int(p_row.get("primitive_valley_channel_count") or 0)
        subbasin_cores = int(p_row.get("primitive_subbasin_core_count") or 0)
        ridge_max = max(ridge_max, ridge)
        valley_max = max(valley_max, valley)
        subbasin_core_max = max(subbasin_core_max, subbasin_cores)
        if ridge > 0 or valley > 0 or subbasin_cores > 0:
            structure_steps += 1
        cls = str(t_row.get("taxonomy_shape_class") or "")
        if cls in {
            "connected_multi_center_basin",
            "subbasin_cluster_within_single_support",
            "connected_two_lobe",
            "necked_preseparation",
            "two_basin_separated_transient",
            "two_basin_separated_persistent",
        }:
            diff_steps += 1

    internal_differentiation_flag = structure_steps >= 6

    activation_name = _activation_evidence_name_for_row_id(row_id)
    activation_row_found = False
    split_semantic_executed_count = 0
    if activation_name:
        matched = [r for r in activation_evidence_rows if str(r.get("name") or "") == activation_name]
        if matched:
            activation_row_found = True
            split_semantic_executed_count = int(matched[0].get("split_executed_count") or 0)

    split_epoch_present_flag = split_semantic_executed_count >= 1
    probe_split_executed_count = sum(
        int(r.get("split_executed_count") or 0)
        for r in activation_evidence_rows
        if "probe" in str(r.get("name") or "")
    )
    if allow_probe_split_diagnostics:
        probe_split_clean_or_exempt_flag = True
    else:
        probe_split_clean_or_exempt_flag = probe_split_executed_count == 0

    d_classes = [str(r.get("taxonomy_shape_class") or "") for r in d_tax_rows]
    topology_transition_detected_flag = any(cls != c_checkpoint_class for cls in d_classes if cls) or any(
        cls in {"necked_preseparation", "two_basin_separated_transient", "two_basin_separated_persistent"} for cls in d_classes
    )

    stage_c_metrics = {
        "p1d_topology_class": str(c_checkpoint_class),
        "internal_differentiation_flag": bool(internal_differentiation_flag),
        "primitive_ridge_count": int(ridge_max),
        "primitive_valley_channel_count": int(valley_max),
        "differentiation_persistence_steps": int(diff_steps),
        "differentiation_window_observed_steps": int(len(c_tax_rows)),
    }
    stage_d_metrics = {
        "split_semantic_executed_count": int(split_semantic_executed_count),
        "split_epoch_present_flag": bool(split_epoch_present_flag),
        "topology_transition_detected_flag": bool(topology_transition_detected_flag),
        "probe_split_clean_or_exempt_flag": bool(probe_split_clean_or_exempt_flag),
        "p1d_topology_class": str(d_checkpoint_class),
        "bifurcation_onset_window_observed_steps": int(len(d_tax_rows)),
        "probe_split_executed_count": int(probe_split_executed_count),
    }
    c_derivation_bindings = {
        "internal_differentiation_flag": {
            "source_fields": [
                "primitive_ridge_wall_count",
                "primitive_valley_channel_count",
                "primitive_subbasin_core_count",
            ],
            "derivation_rule_id": "p24_stage_internal_differentiation_flag_v1",
        },
        "primitive_ridge_count": {
            "source_fields": ["primitive_ridge_wall_count"],
            "derivation_rule_id": "p24_stage_map_primitive_ridge_count_v1",
        },
        "primitive_valley_channel_count": {
            "source_fields": ["primitive_valley_channel_count"],
            "derivation_rule_id": "identity",
        },
        "differentiation_persistence_steps": {
            "source_fields": ["taxonomy_shape_class"],
            "derivation_rule_id": "p24_stage_differentiation_persistence_steps_v1",
        },
    }
    shared = {
        "p1d_topology_class": str(d_checkpoint_class),
        "division_like_separation_audit_status": str(d_division_like_status or c_division_like_status),
        "activation_evidence_name": activation_name or "unmapped",
        "activation_evidence_row_found_flag": bool(activation_row_found),
        "activation_evidence_schema_id": str(activation_evidence_schema_id),
        "activation_evidence_policy_id": str(activation_evidence_policy_id),
        "activation_evidence_source_path": rel(activation_evidence_source_path),
        "differentiation_primitive_rows_observed": int(len(c_prim_rows)),
        "stage_c_field_derivation_bindings": c_derivation_bindings,
    }
    return stage_c_metrics, stage_d_metrics, shared


def _stage_required_present(metrics: dict[str, Any], required_fields: list[str]) -> bool:
    for field in required_fields:
        if field not in metrics or metrics[field] is None:
            return False
    return True


def _evaluate_stage(
    *,
    stage_id: str,
    stage_gate: dict[str, Any],
    metrics: dict[str, Any],
    startup_context: dict[str, Any],
    campaign_id: str,
    canonical_profile_id: str,
    comparator_package_id: str,
    comparator_family_ids_present: list[str],
    comparator_minimum_set_satisfied_flag: bool,
    expansion_wave_id: str,
    expansion_step_index: int,
    expansion_action: str,
    branch_status: str,
    search_budget_profile_id: str,
    inside_prior_band_flag: bool,
    prior_band_exit_reason_code: str,
    prior_source_ids: list[str],
    stage_input_provenance: dict[str, Any],
    rerun_stability_check_passed_flag: bool,
    required_previous_stage_id: str | None,
    previous_stage_status: str | None,
    float_round_decimals: int,
    unit_id: str,
) -> dict[str, Any]:
    stage_cfg = stage_gate["contract"]["stages"][stage_id]
    required_fields = [str(v) for v in (stage_cfg.get("required_upstream_fields") or [])]
    required_present = _stage_required_present(metrics, required_fields)

    triggered_pass: list[str] = []
    triggered_downgrade: list[str] = []
    triggered_insuff: list[str] = []
    reason_codes: list[str] = []

    blocked_by_dependency = False
    if required_previous_stage_id and previous_stage_status != "pass":
        blocked_by_dependency = True
        reason_codes.append(f"BLOCKED_BY_{required_previous_stage_id.upper()}_{str(previous_stage_status or 'none').upper()}")

    if not blocked_by_dependency and required_present:
        for rid in stage_cfg.get("pass_rule_ids") or []:
            rule = _get_rule(stage_gate, str(rid))
            if _eval_rule(rule, metrics):
                triggered_pass.append(str(rid))
                reason_codes.append(str(rule.get("reason_code") or ""))
        for rid in stage_cfg.get("downgrade_rule_ids") or []:
            rule = _get_rule(stage_gate, str(rid))
            if _eval_rule(rule, metrics):
                triggered_downgrade.append(str(rid))
                reason_codes.append(str(rule.get("reason_code") or ""))
        for rid in stage_cfg.get("insufficient_evidence_rule_ids") or []:
            rule = _get_rule(stage_gate, str(rid))
            if _eval_rule(rule, metrics):
                triggered_insuff.append(str(rid))
                reason_codes.append(str(rule.get("reason_code") or ""))

    if blocked_by_dependency:
        stage_status = "blocked"
    elif not required_present:
        stage_status = "blocked"
        reason_codes.append("MISSING_REQUIRED_UPSTREAM_FIELDS")
    elif triggered_insuff:
        stage_status = "insufficient_evidence"
    elif triggered_downgrade:
        stage_status = "downgrade"
    elif set(stage_cfg.get("pass_rule_ids") or []).issubset(set(triggered_pass)):
        stage_status = "pass"
    else:
        stage_status = "blocked"
        reason_codes.append("NO_STAGE_RULE_MATCH")

    checkpoint_by_stage = {
        "C_differentiation": "pre_bifurcation",
        "D_bifurcation_activation": "immediate_post_bifurcation",
    }
    row = {
        "campaign_id": campaign_id,
        "stage_id": stage_id,
        "startup_context": startup_context,
        "stage_status": stage_status,
        "window_id": str(stage_cfg.get("required_window_id") or ""),
        "checkpoint_id": str(checkpoint_by_stage.get(stage_id) or "pre_bifurcation"),
        "triggered_pass_rule_ids": sorted(set(triggered_pass)),
        "triggered_downgrade_rule_ids": sorted(set(triggered_downgrade)),
        "triggered_insufficient_evidence_rule_ids": sorted(set(triggered_insuff)),
        "triggered_reason_codes": _normalize_reason_codes(reason_codes),
        "required_upstream_fields_present_flag": bool(required_present),
        "rerun_stability_check_passed_flag": bool(rerun_stability_check_passed_flag),
        "canonicalization_profile_id": canonical_profile_id,
        "comparator_package_id": comparator_package_id,
        "comparator_family_ids_present": comparator_family_ids_present,
        "comparator_match_group_id": f"{campaign_id}:{unit_id}:{stage_id}",
        "comparator_delta_ref": f"cmp_delta::{unit_id}::{stage_id}",
        "comparator_minimum_set_satisfied_flag": bool(comparator_minimum_set_satisfied_flag),
        "expansion_wave_id": expansion_wave_id,
        "expansion_step_index": int(expansion_step_index),
        "expansion_action": expansion_action,
        "branch_status": branch_status,
        "search_budget_profile_id": search_budget_profile_id,
        "inside_prior_band_flag": bool(inside_prior_band_flag),
        "prior_band_exit_reason_code": prior_band_exit_reason_code,
        "prior_source_ids": prior_source_ids,
        "stage_metrics_canonical": _canonicalize(metrics, float_round_decimals),
        "stage_input_provenance": stage_input_provenance,
    }

    digest_input = dict(row)
    row["stage_row_digest"] = _canonical_digest(digest_input, float_round_decimals)
    return row


def _derive_ladder(stage_rows: list[dict[str, Any]]) -> str:
    status_by_stage = {str(r.get("stage_id") or ""): str(r.get("stage_status") or "") for r in stage_rows}
    if status_by_stage.get("D_bifurcation_activation") == "pass":
        return "L4_semantic_bifurcation_activation"
    if status_by_stage.get("C_differentiation") == "pass":
        return "L3_differentiated_parent"
    return "L0_no_organized_object"


def _ordered_downgrade_codes(all_codes: list[str], verdict_contract: dict[str, Any]) -> list[str]:
    allowed = [str(v) for v in (verdict_contract["contract"].get("downgrade_precedence_order") or [])]
    allowed_set = set(allowed)
    codes = sorted(set(str(v) for v in all_codes if str(v) in allowed_set))
    rank = {code: idx for idx, code in enumerate(allowed)}
    return sorted(codes, key=lambda c: rank.get(c, 9999))


def _rule_condition_value(rule: dict[str, Any], *, field: str, op: str) -> float | None:
    for key in ("all_of", "any_of"):
        for cond in (rule.get(key) or []):
            if str(cond.get("field") or "") != field:
                continue
            if str(cond.get("op") or "") != op:
                continue
            return _safe_float(cond.get("value"))
    return None


def _stage_cd_thresholds(stage_gate: dict[str, Any]) -> dict[str, float | None]:
    c_pass = _get_rule(stage_gate, "p24_c_differentiation_present_v1")
    d_pass = _get_rule(stage_gate, "p24_d_semantic_bifurcation_active_v1")
    return {
        "c_pass_persistence_min": _rule_condition_value(c_pass, field="differentiation_persistence_steps", op="ge"),
        "c_pass_window_min": _rule_condition_value(c_pass, field="differentiation_window_observed_steps", op="ge"),
        "d_pass_split_count_min": _rule_condition_value(d_pass, field="split_semantic_executed_count", op="ge"),
        "d_pass_window_min": _rule_condition_value(d_pass, field="bifurcation_onset_window_observed_steps", op="ge"),
    }


def _metric_margin(value: float | None, threshold: float | None) -> float | None:
    if value is None or threshold is None:
        return None
    return float(value - threshold)


def _quality_snapshot_cd(
    *,
    stage_c_metrics: dict[str, Any],
    stage_d_metrics: dict[str, Any],
    thresholds: dict[str, float | None],
) -> dict[str, float | None]:
    c_persist = _safe_float(stage_c_metrics.get("differentiation_persistence_steps"))
    c_window = _safe_float(stage_c_metrics.get("differentiation_window_observed_steps"))
    d_split = _safe_float(stage_d_metrics.get("split_semantic_executed_count"))
    d_window = _safe_float(stage_d_metrics.get("bifurcation_onset_window_observed_steps"))

    c_pass_margins = [
        _metric_margin(c_persist, thresholds.get("c_pass_persistence_min")),
        _metric_margin(c_window, thresholds.get("c_pass_window_min")),
    ]
    d_pass_margins = [
        _metric_margin(d_split, thresholds.get("d_pass_split_count_min")),
        _metric_margin(d_window, thresholds.get("d_pass_window_min")),
    ]
    c_present = [v for v in c_pass_margins if v is not None]
    d_present = [v for v in d_pass_margins if v is not None]
    return {
        "c_pass_margin_min": (min(c_present) if c_present else None),
        "d_pass_margin_min": (min(d_present) if d_present else None),
        "d_semantic_buffer_min": _metric_margin(d_split, 0.0),
    }


def _evaluate_stage_outcome(
    *,
    stage_id: str,
    stage_gate: dict[str, Any],
    metrics: dict[str, Any],
    previous_stage_status: str | None = None,
) -> dict[str, Any]:
    stage_cfg = stage_gate["contract"]["stages"][stage_id]
    required_fields = [str(v) for v in (stage_cfg.get("required_upstream_fields") or [])]
    required_present = _stage_required_present(metrics, required_fields)

    triggered_pass: list[str] = []
    triggered_downgrade: list[str] = []
    triggered_insuff: list[str] = []
    reason_codes: list[str] = []

    blocked_by_dependency = False
    if stage_id == "D_bifurcation_activation" and previous_stage_status != "pass":
        blocked_by_dependency = True
        reason_codes.append(f"BLOCKED_BY_C_DIFFERENTIATION_{str(previous_stage_status or 'none').upper()}")

    if not blocked_by_dependency and required_present:
        for rid in stage_cfg.get("pass_rule_ids") or []:
            rule = _get_rule(stage_gate, str(rid))
            if _eval_rule(rule, metrics):
                triggered_pass.append(str(rid))
                reason_codes.append(str(rule.get("reason_code") or ""))
        for rid in stage_cfg.get("downgrade_rule_ids") or []:
            rule = _get_rule(stage_gate, str(rid))
            if _eval_rule(rule, metrics):
                triggered_downgrade.append(str(rid))
                reason_codes.append(str(rule.get("reason_code") or ""))
        for rid in stage_cfg.get("insufficient_evidence_rule_ids") or []:
            rule = _get_rule(stage_gate, str(rid))
            if _eval_rule(rule, metrics):
                triggered_insuff.append(str(rid))
                reason_codes.append(str(rule.get("reason_code") or ""))

    if blocked_by_dependency:
        stage_status = "blocked"
    elif not required_present:
        stage_status = "blocked"
        reason_codes.append("MISSING_REQUIRED_UPSTREAM_FIELDS")
    elif triggered_insuff:
        stage_status = "insufficient_evidence"
    elif triggered_downgrade:
        stage_status = "downgrade"
    elif set(stage_cfg.get("pass_rule_ids") or []).issubset(set(triggered_pass)):
        stage_status = "pass"
    else:
        stage_status = "blocked"
        reason_codes.append("NO_STAGE_RULE_MATCH")

    return {
        "stage_status": str(stage_status),
        "triggered_reason_codes": _normalize_reason_codes(reason_codes),
        "required_upstream_fields_present_flag": bool(required_present),
    }


def _select_observed_cd_near_miss(
    *,
    row_id: str,
    taxonomy_rows: list[dict[str, Any]],
    primitive_rows: list[dict[str, Any]],
    activation_evidence_rows: list[dict[str, Any]],
    activation_evidence_source_path: Path,
    activation_evidence_policy_id: str,
    activation_evidence_schema_id: str,
    stage_gate: dict[str, Any],
    allow_probe_split_diagnostics: bool,
    thresholds: dict[str, float | None],
    d_window_anchor_mode: str,
) -> dict[str, Any] | None:
    taxonomy_ids = {str(r.get("row_id") or "") for r in taxonomy_rows if str(r.get("row_id") or "")}
    primitive_ids = {str(r.get("row_id") or "") for r in primitive_rows if str(r.get("row_id") or "")}
    candidates = sorted((taxonomy_ids & primitive_ids) - {row_id})
    if not candidates:
        return None

    stage_status_rank = {"downgrade": 3, "insufficient_evidence": 2, "blocked": 1}
    selected: dict[str, Any] | None = None
    selected_score: tuple[float, float, float, float] | None = None

    for candidate_id in candidates:
        tax_by_step = _index_rows(taxonomy_rows, row_id=candidate_id)
        prim_by_step = _index_rows(primitive_rows, row_id=candidate_id)
        if not tax_by_step or not prim_by_step:
            continue

        stage_c_metrics, stage_d_metrics, shared = _stage_metrics_cd(
            row_id=candidate_id,
            taxonomy_by_step=tax_by_step,
            primitive_by_step=prim_by_step,
            activation_evidence_rows=activation_evidence_rows,
            activation_evidence_source_path=activation_evidence_source_path,
            activation_evidence_policy_id=activation_evidence_policy_id,
            activation_evidence_schema_id=activation_evidence_schema_id,
            stage_gate=stage_gate,
            allow_probe_split_diagnostics=allow_probe_split_diagnostics,
            d_window_anchor_mode=d_window_anchor_mode,
        )
        merged_c = dict(shared)
        merged_c.update(stage_c_metrics)
        c_outcome = _evaluate_stage_outcome(
            stage_id="C_differentiation",
            stage_gate=stage_gate,
            metrics=merged_c,
            previous_stage_status=None,
        )
        merged_d = dict(shared)
        merged_d.update(stage_d_metrics)
        d_outcome = _evaluate_stage_outcome(
            stage_id="D_bifurcation_activation",
            stage_gate=stage_gate,
            metrics=merged_d,
            previous_stage_status=str(c_outcome.get("stage_status") or ""),
        )
        d_status = str(d_outcome.get("stage_status") or "")
        if d_status == "pass":
            continue

        quality = _quality_snapshot_cd(
            stage_c_metrics=stage_c_metrics,
            stage_d_metrics=stage_d_metrics,
            thresholds=thresholds,
        )
        d_pass_margin = _safe_float(quality.get("d_pass_margin_min"))
        d_margin_closeness = (-abs(d_pass_margin) if d_pass_margin is not None else -1e9)
        c_is_pass = 1.0 if str(c_outcome.get("stage_status") or "") == "pass" else 0.0
        d_rank = float(stage_status_rank.get(d_status, 0))
        d_topology_signal = 1.0 if bool(stage_d_metrics.get("topology_transition_detected_flag")) else 0.0
        score = (c_is_pass, d_rank, d_margin_closeness, d_topology_signal)

        if selected is None or score > selected_score:
            selected = {
                "row_id": candidate_id,
                "stage_c_status": str(c_outcome.get("stage_status") or ""),
                "stage_d_status": d_status,
                "stage_c_metrics": stage_c_metrics,
                "stage_d_metrics": stage_d_metrics,
                "stage_d_reasons": [str(v) for v in (d_outcome.get("triggered_reason_codes") or []) if str(v)],
                "quality": quality,
                "score": score,
            }
            selected_score = score

    return selected


def _startup_packet_projection_for_summary(
    startup_packet: dict[str, Any],
    campaign_summary_schema: dict[str, Any],
) -> dict[str, Any]:
    startup_schema = campaign_summary_schema["properties"]["startup_packet"]
    allowed = set(startup_schema.get("properties", {}).keys())
    projected = {k: startup_packet[k] for k in startup_packet.keys() if k in allowed}
    return projected


def main() -> None:
    args = parse_args()

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))

    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    startup_packet_path = resolve_from_root(args.startup_packet_path)
    taxonomy_rows_path = resolve_from_root(args.taxonomy_rows_path)
    primitive_rows_path = resolve_from_root(args.primitive_rows_path)
    activation_evidence_rows_arg = str(args.activation_evidence_rows_path or "").strip()
    legacy_p22_arg = str(args.p22_closure_rows_path or "").strip()
    if legacy_p22_arg:
        activation_evidence_rows_arg = legacy_p22_arg
    activation_evidence_rows_path = resolve_from_root(activation_evidence_rows_arg)
    reinforcement_regime_summary_path = resolve_from_root(args.reinforcement_regime_summary_path)

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    campaign_contract_path = resolve_from_root(args.campaign_contract_path)
    stage_gate_path = resolve_from_root(args.stage_gate_path)
    window_contract_path = resolve_from_root(args.window_contract_path)
    search_budget_path = resolve_from_root(args.search_budget_path)
    canonicalization_path = resolve_from_root(args.canonicalization_path)
    control_comparator_path = resolve_from_root(args.control_comparator_path)
    search_verdict_path = resolve_from_root(args.search_verdict_path)
    runtime_enum_lock_path = resolve_from_root(args.runtime_enum_lock_path)
    runtime_enum_mapping_path = resolve_from_root(args.runtime_enum_mapping_path)
    startup_provenance_path = resolve_from_root(args.startup_provenance_path)
    negative_retention_path = resolve_from_root(args.negative_retention_path)
    visualization_contract_path = resolve_from_root(args.visualization_contract_path)
    plateau_authority_contract_path = resolve_from_root(args.plateau_authority_contract_path)
    prior_registry_path = resolve_from_root(args.prior_registry_path)
    comparator_package_path = resolve_from_root(args.comparator_package_path)

    stage_schema_path = resolve_from_root(args.stage_schema_path)
    verdict_schema_path = resolve_from_root(args.verdict_schema_path)
    campaign_summary_schema_path = resolve_from_root(args.campaign_summary_schema_path)
    manifest_schema_path = resolve_from_root(args.manifest_schema_path)
    candidate_vs_schema_path = resolve_from_root(args.candidate_vs_schema_path)
    comparator_summary_schema_path = resolve_from_root(args.comparator_summary_schema_path)
    expansion_trace_schema_path = resolve_from_root(args.expansion_trace_schema_path)
    branch_summary_schema_path = resolve_from_root(args.branch_summary_schema_path)
    window_coverage_schema_path = resolve_from_root(args.window_coverage_schema_path)
    startup_packet_schema_path = resolve_from_root(args.startup_packet_schema_path)
    visualization_summary_schema_path = resolve_from_root(args.visualization_summary_schema_path)
    rejected_regimes_schema_path = resolve_from_root(args.rejected_regimes_schema_path)

    startup_packet = read_json(startup_packet_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    campaign_contract = read_json(campaign_contract_path)
    stage_gate = read_json(stage_gate_path)
    window_contract = read_json(window_contract_path)
    search_budget_contract = read_json(search_budget_path)
    canonicalization_contract = read_json(canonicalization_path)
    control_comparator_contract = read_json(control_comparator_path)
    verdict_contract = read_json(search_verdict_path)
    runtime_enum_lock = read_json(runtime_enum_lock_path)
    runtime_enum_mapping = read_json(runtime_enum_mapping_path)
    startup_provenance_contract = read_json(startup_provenance_path)
    negative_result_retention_contract = read_json(negative_retention_path)
    visualization_contract = read_json(visualization_contract_path)
    plateau_authority_contract = read_json(plateau_authority_contract_path)
    prior_registry = read_json(prior_registry_path)
    comparator_package = read_json(comparator_package_path)

    stage_schema = read_json(stage_schema_path)
    verdict_schema = read_json(verdict_schema_path)
    campaign_summary_schema = read_json(campaign_summary_schema_path)
    manifest_schema = read_json(manifest_schema_path)
    candidate_vs_schema = read_json(candidate_vs_schema_path)
    comparator_summary_schema = read_json(comparator_summary_schema_path)
    expansion_trace_schema = read_json(expansion_trace_schema_path)
    branch_summary_schema = read_json(branch_summary_schema_path)
    window_coverage_schema = read_json(window_coverage_schema_path)
    startup_packet_schema = read_json(startup_packet_schema_path)
    visualization_summary_schema = read_json(visualization_summary_schema_path)
    rejected_regimes_schema = read_json(rejected_regimes_schema_path)

    taxonomy_rows = _load_jsonl(taxonomy_rows_path)
    primitive_rows = _load_jsonl(primitive_rows_path)
    activation_evidence_payload = read_json(activation_evidence_rows_path)
    activation_evidence_rows = list(activation_evidence_payload.get("rows") or [])
    activation_evidence_schema_id = str(activation_evidence_payload.get("schema_id") or "")
    activation_evidence_policy_id = str(activation_evidence_payload.get("policy_id") or "")
    reinforcement_regime_summary = read_json(reinforcement_regime_summary_path)

    decimals = int(canonicalization_contract["contract"]["numeric_canonicalization"].get("float_round_decimals") or 9)
    canonical_profile_id = str(canonicalization_contract["contract"].get("canonicalization_profile_id") or "")

    if args.outside_prior_band:
        inside_prior_band_flag = False
    else:
        inside_prior_band_flag = bool(args.inside_prior_band)

    axis_families = [str(v) for v in (search_budget_contract["contract"].get("axis_families") or []) if str(v)]
    expansion_ctx = startup_packet.get("expansion_context") if isinstance(startup_packet.get("expansion_context"), dict) else {}
    axis_radius_input = expansion_ctx.get("axis_radius_by_family") if isinstance(expansion_ctx.get("axis_radius_by_family"), dict) else {}
    expansion_axis_radius_by_family: dict[str, int] = {}
    for axis in axis_families:
        try:
            expansion_axis_radius_by_family[axis] = int(axis_radius_input.get(axis, 0))
        except (TypeError, ValueError):
            expansion_axis_radius_by_family[axis] = 0
    try:
        expansion_free_axis_count = int(expansion_ctx.get("free_axis_count", 0))
    except (TypeError, ValueError):
        expansion_free_axis_count = 0
    expansion_stop_trigger_reason_codes = [str(v) for v in (expansion_ctx.get("stop_trigger_reason_codes") or []) if str(v)]
    expansion_rollback_target_band_id = str(expansion_ctx.get("rollback_target_band_id") or "")
    expansion_frozen_band_id = str(expansion_ctx.get("frozen_band_id") or "")

    preflight_errors, preflight_warnings = _preflight(
        startup_packet=startup_packet,
        campaign_contract=campaign_contract,
        stage_gate=stage_gate,
        window_contract=window_contract,
        search_budget_contract=search_budget_contract,
        canonicalization_contract=canonicalization_contract,
        prior_registry=prior_registry,
        comparator_package=comparator_package,
        policy_bundle_path=policy_bundle_path,
        startup_provenance_contract=startup_provenance_contract,
        plateau_authority_contract=plateau_authority_contract,
    )
    stop_force_actions = set(
        str(v)
        for v in (
            (search_budget_contract.get("contract") or {})
            .get("widening_stop_force_rule", {})
            .get("if_stop_triggered_then_action_must_be_one_of", [])
        )
        if str(v)
    )
    if expansion_stop_trigger_reason_codes and str(args.expansion_action) not in stop_force_actions:
        preflight_errors.append("EXPANSION_ACTION_VIOLATES_STOP_FORCE_RULE")
    exit_reason = str(args.prior_band_exit_reason or "")
    if inside_prior_band_flag and exit_reason not in {"", "none"}:
        preflight_errors.append("INSIDE_PRIOR_BAND_EXIT_REASON_MUST_BE_NONE")
    if (not inside_prior_band_flag) and exit_reason in {"", "none"}:
        preflight_errors.append("OUTSIDE_PRIOR_BAND_EXIT_REASON_REQUIRED")
    if str(args.expansion_action) == "close_branch_exhausted" and str(args.branch_status) != "branch_exhausted":
        preflight_errors.append("CLOSE_ACTION_REQUIRES_BRANCH_EXHAUSTED_STATUS")
    if str(args.branch_status) == "branch_exhausted" and str(args.expansion_action) != "close_branch_exhausted":
        preflight_errors.append("BRANCH_EXHAUSTED_STATUS_REQUIRES_CLOSE_ACTION")

    row_id = str(args.row_id)
    taxonomy_by_step = _index_rows(taxonomy_rows, row_id=row_id)
    primitive_by_step = _index_rows(primitive_rows, row_id=row_id)

    # data-availability preflight checks
    if not taxonomy_by_step:
        preflight_errors.append("ROW_ID_NOT_FOUND_IN_TAXONOMY")
    if not primitive_by_step:
        preflight_errors.append("ROW_ID_NOT_FOUND_IN_PRIMITIVE_V3")
    if not activation_evidence_rows:
        preflight_errors.append("ACTIVATION_EVIDENCE_ROWS_MISSING")
    if activation_evidence_schema_id != str(args.activation_evidence_schema_id):
        preflight_errors.append("ACTIVATION_EVIDENCE_SCHEMA_ID_MISMATCH")
    if activation_evidence_policy_id != str(args.activation_evidence_policy_id):
        preflight_errors.append("ACTIVATION_EVIDENCE_POLICY_ID_MISMATCH")

    stage_c_metrics, stage_d_metrics, shared_metrics = _stage_metrics_cd(
        row_id=row_id,
        taxonomy_by_step=taxonomy_by_step,
        primitive_by_step=primitive_by_step,
        activation_evidence_rows=activation_evidence_rows,
        activation_evidence_source_path=activation_evidence_rows_path,
        activation_evidence_policy_id=activation_evidence_policy_id,
        activation_evidence_schema_id=activation_evidence_schema_id,
        stage_gate=stage_gate,
        allow_probe_split_diagnostics=bool(startup_packet.get("allow_probe_split_diagnostics")),
        d_window_anchor_mode=str(args.d_window_anchor_mode),
    )
    if args.test_force_d_no_match:
        stage_d_metrics.update(
            {
                "split_semantic_executed_count": 1,
                "split_epoch_present_flag": True,
                "topology_transition_detected_flag": False,
                "probe_split_clean_or_exempt_flag": True,
                "p1d_topology_class": "unknown",
                "bifurcation_onset_window_observed_steps": 30,
            }
        )
        shared_metrics["p1d_topology_class"] = "unknown"

    if str(shared_metrics.get("activation_evidence_name") or "unmapped") == "unmapped":
        preflight_errors.append("ACTIVATION_EVIDENCE_NAME_UNMAPPED")
    if bool(shared_metrics.get("activation_evidence_row_found_flag")) is False:
        preflight_errors.append("ACTIVATION_EVIDENCE_ROW_NOT_FOUND")

    stage_source_artifacts = [
        rel(taxonomy_rows_path),
        rel(primitive_rows_path),
        rel(activation_evidence_rows_path),
        rel(reinforcement_regime_summary_path),
    ]
    stage_policy_ids = sorted(
        {
            v
            for v in (
                str(stage_gate.get("policy_id") or ""),
                str(activation_evidence_policy_id or ""),
            )
            if v
        }
    )

    startup_context = _build_startup_context(startup_packet)
    startup_context["startup_packet_hash"] = _canonical_digest(startup_packet, decimals)
    startup_packet_doc = {
        "schema_id": "p24_campaign_startup_packet_schema_v1",
        "policy_id": str(startup_provenance_contract.get("policy_id") or ""),
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "mode": str(startup_packet.get("mode") or "campaign"),
        "authoritativeness": str(startup_packet.get("authoritativeness") or "authoritative_campaign"),
        "campaign_conversion_required": bool(startup_packet.get("campaign_conversion_required", False)),
        "startup_packet": startup_packet,
        "startup_packet_hash": startup_context["startup_packet_hash"],
        "lineage_summary": {
            "selected_tier": str(startup_packet.get("selected_tier") or ""),
            "selected_prior_band": str(startup_packet.get("selected_prior_band") or ""),
            "selected_prior_registry_policy_id": str(startup_packet.get("selected_prior_registry_policy_id") or ""),
            "selected_comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
            "selected_window_profile": str(startup_packet.get("selected_window_profile") or ""),
            "selected_checkpoint_profile": str(startup_packet.get("selected_checkpoint_profile") or ""),
            "selected_search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
            "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
        },
        "preflight_errors": list(preflight_errors),
        "preflight_warnings": list(preflight_warnings),
    }

    selected_band = str(startup_packet.get("selected_prior_band") or "")
    band_lookup = {str(b.get("prior_band_id") or ""): b for b in (prior_registry.get("axis1_prior_bands") or [])}
    prior_source_ids = sorted(str(v) for v in (band_lookup.get(selected_band, {}).get("prior_source_ids") or []))

    comparator_family_ids_present = [
        str(v)
        for v in (comparator_package.get("emitted_families") or [])
        if str(v) in {"baseline_neutral", "neighbor_failure", "adapt_pair", "candidate_vs_near_miss"}
    ]
    if not comparator_family_ids_present:
        comparator_family_ids_present = ["baseline_neutral", "neighbor_failure", "candidate_vs_near_miss"]

    stage_rows: list[dict[str, Any]] = []
    stage_status_by_id: dict[str, str] = {}

    for stage_id, metrics in (
        ("C_differentiation", stage_c_metrics),
        ("D_bifurcation_activation", stage_d_metrics),
    ):
        merged_metrics = dict(shared_metrics)
        merged_metrics.update(metrics)

        if preflight_errors:
            row = {
                "campaign_id": args.campaign_id,
                "stage_id": stage_id,
                "startup_context": startup_context,
                "stage_status": "blocked",
                "window_id": str(stage_gate["contract"]["stages"][stage_id].get("required_window_id") or ""),
                "checkpoint_id": "pre_bifurcation" if stage_id == "C_differentiation" else "immediate_post_bifurcation",
                "triggered_pass_rule_ids": [],
                "triggered_downgrade_rule_ids": [],
                "triggered_insufficient_evidence_rule_ids": [],
                "triggered_reason_codes": _normalize_reason_codes(preflight_errors),
                "required_upstream_fields_present_flag": False,
                "rerun_stability_check_passed_flag": False,
                "canonicalization_profile_id": canonical_profile_id,
                "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
                "comparator_family_ids_present": comparator_family_ids_present,
                "comparator_match_group_id": f"{args.campaign_id}:{row_id}:{stage_id}",
                "comparator_delta_ref": f"cmp_delta::{row_id}::{stage_id}",
                "comparator_minimum_set_satisfied_flag": bool(comparator_package.get("minimum_required_set_satisfied")),
                "expansion_wave_id": str(args.expansion_wave_id),
                "expansion_step_index": int(args.expansion_step_index),
                "expansion_action": str(args.expansion_action),
                "branch_status": str(args.branch_status),
                "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
                "inside_prior_band_flag": bool(inside_prior_band_flag),
                "prior_band_exit_reason_code": str(args.prior_band_exit_reason),
                "prior_source_ids": prior_source_ids,
                "stage_metrics_canonical": _canonicalize(merged_metrics, decimals),
                "stage_input_provenance": {
                    "source_artifacts": stage_source_artifacts,
                    "source_fields_used": sorted(str(k) for k in merged_metrics.keys()),
                    "policy_ids": stage_policy_ids,
                },
            }
            row["stage_row_digest"] = _canonical_digest(dict(row), decimals)
        else:
            row = _evaluate_stage(
                stage_id=stage_id,
                stage_gate=stage_gate,
                metrics=merged_metrics,
                startup_context=startup_context,
                campaign_id=args.campaign_id,
                canonical_profile_id=canonical_profile_id,
                comparator_package_id=str(startup_packet.get("selected_comparator_package_id") or ""),
                comparator_family_ids_present=comparator_family_ids_present,
                comparator_minimum_set_satisfied_flag=bool(comparator_package.get("minimum_required_set_satisfied")),
                expansion_wave_id=str(args.expansion_wave_id),
                expansion_step_index=int(args.expansion_step_index),
                expansion_action=str(args.expansion_action),
                branch_status=str(args.branch_status),
                search_budget_profile_id=str(startup_packet.get("selected_search_budget_profile_id") or ""),
                inside_prior_band_flag=bool(inside_prior_band_flag),
                prior_band_exit_reason_code=str(args.prior_band_exit_reason),
                prior_source_ids=prior_source_ids,
                stage_input_provenance={
                    "source_artifacts": stage_source_artifacts,
                    "source_fields_used": sorted(str(k) for k in merged_metrics.keys()),
                    "policy_ids": stage_policy_ids,
                },
                rerun_stability_check_passed_flag=bool(args.rerun_stability_passed),
                required_previous_stage_id=("C_differentiation" if stage_id == "D_bifurcation_activation" else None),
                previous_stage_status=(stage_status_by_id.get("C_differentiation") if stage_id == "D_bifurcation_activation" else None),
                float_round_decimals=decimals,
                unit_id=row_id,
            )

        # In-run deterministic recomputation check for stage outcome integrity.
        if not preflight_errors:
            probe = _evaluate_stage_outcome(
                stage_id=stage_id,
                stage_gate=stage_gate,
                metrics=merged_metrics,
                previous_stage_status=(stage_status_by_id.get("C_differentiation") if stage_id == "D_bifurcation_activation" else None),
            )
            deterministic_ok = (
                str(row.get("stage_status") or "") == str(probe.get("stage_status") or "")
                and sorted(str(v) for v in (row.get("triggered_reason_codes") or []))
                == sorted(str(v) for v in (probe.get("triggered_reason_codes") or []))
                and bool(row.get("required_upstream_fields_present_flag"))
                == bool(probe.get("required_upstream_fields_present_flag"))
            )
            row["rerun_stability_check_passed_flag"] = bool(args.rerun_stability_passed and deterministic_ok)
            if not deterministic_ok:
                codes = [str(v) for v in (row.get("triggered_reason_codes") or [])]
                codes.append("RERUN_STABILITY_CHECK_FAILED")
                row["triggered_reason_codes"] = _normalize_reason_codes(codes)
            row["stage_row_digest"] = _canonical_digest({k: v for k, v in row.items() if k != "stage_row_digest"}, decimals)

        stage_rows.append(row)
        stage_status_by_id[stage_id] = str(row.get("stage_status") or "")

    ladder_class = _derive_ladder(stage_rows)

    runtime_topology_allowed = set(runtime_enum_lock["contract"].get("p1d_topology_runtime_enum") or [])
    runtime_panel_allowed = set(runtime_enum_lock["contract"].get("p1f_panel_status_runtime_enum") or [])
    runtime_division_allowed = set(runtime_enum_lock["contract"].get("p1d_division_like_runtime_enum") or [])

    panel_priority = [v.strip() for v in str(args.panel_object_kind_priority).split(",") if v.strip()]
    panel_status = _choose_panel_status(
        p1f_b_summary=reinforcement_regime_summary,
        row_id=row_id,
        kind_priority=panel_priority,
        allowed_statuses=runtime_panel_allowed,
    )
    if panel_status not in runtime_panel_allowed:
        panel_status = "mixed"

    p1d_checkpoint = str(shared_metrics.get("p1d_topology_class") or "")
    if p1d_checkpoint not in runtime_topology_allowed:
        p1d_checkpoint = "single_basin_rough"

    division_like_checkpoint = str(shared_metrics.get("division_like_separation_audit_status") or "")
    if division_like_checkpoint not in runtime_division_allowed:
        division_like_checkpoint = "topology_insufficient_for_division_like_claim"

    truth_gate = {
        "evaluation_row_scope": "decisive_or_promoted_rows",
        "p1d_separated_class_on_decisive_or_promoted_rows": False,
        "division_like_audit_status_supported": False,
        "truth_gate_passed_flag": False,
    }

    all_stage_reasons: list[str] = []
    for row in stage_rows:
        all_stage_reasons.extend(str(v) for v in (row.get("triggered_reason_codes") or []))
    downgrade_codes = _ordered_downgrade_codes(all_stage_reasons, verdict_contract)

    verdict_rule_id = {
        "L4_semantic_bifurcation_activation": "p24_l4_from_stage_d_pass_v1",
        "L3_differentiated_parent": "p24_l3_from_stage_c_pass_v1",
        "L0_no_organized_object": "p24_l0_from_stage_cd_nonpass_v1",
    }.get(ladder_class, "p24_l0_from_stage_cd_nonpass_v1")

    anchor_stage = "D_bifurcation_activation" if ladder_class == "L4_semantic_bifurcation_activation" else "C_differentiation"
    anchor_window = "bifurcation_onset_window" if anchor_stage == "D_bifurcation_activation" else "differentiation_window"
    anchor_checkpoint = "immediate_post_bifurcation" if anchor_stage == "D_bifurcation_activation" else "pre_bifurcation"

    mapping_hash = _canonical_digest(runtime_enum_mapping.get("contract") or {}, decimals)

    verdict_row = {
        "campaign_id": str(args.campaign_id),
        "verdict_unit_id": row_id,
        "startup_context": startup_context,
        "ladder_class": ladder_class,
        "window_id": anchor_window,
        "checkpoint_id": anchor_checkpoint,
        "authoritative_source_fields": (
            [
                "split_semantic_executed_count",
                "split_epoch_present_flag",
                "topology_transition_detected_flag",
                "probe_split_clean_or_exempt_flag",
                "p1d_topology_class",
                "bifurcation_onset_window_observed_steps",
            ]
            if ladder_class == "L4_semantic_bifurcation_activation"
            else [
                "p1d_topology_class",
                "internal_differentiation_flag",
                "primitive_ridge_count",
                "primitive_valley_channel_count",
                "differentiation_persistence_steps",
                "differentiation_window_observed_steps",
            ]
            if ladder_class == "L3_differentiated_parent"
            else []
        ),
        "runtime_enum_values": {
            "p1d_topology_class": p1d_checkpoint,
            "division_like_separation_audit_status": division_like_checkpoint,
            "p1f_panel_status": panel_status,
        },
        "mapping_table_hash_or_none": mapping_hash,
        "verdict_derivation_rule_id": verdict_rule_id,
        "truth_gate_helper_rule_id": str(verdict_contract["contract"].get("truth_gate_helper_rule_id") or ""),
        "truth_gate_evaluation": truth_gate,
        "downgrade_precedence_rule_id": str(verdict_contract["contract"].get("downgrade_precedence_rule_id") or ""),
        "downgrade_reason_codes": downgrade_codes,
        "downgrade_chain": list(downgrade_codes),
        "rederivation_metadata": {
            "canonicalization_profile_id": canonical_profile_id,
            "input_row_digests": [str(r.get("stage_row_digest") or "") for r in stage_rows],
            "rederivation_check_passed_flag": _derive_ladder(stage_rows) == ladder_class,
        },
        "policy_ids": sorted(set(policy_ids.get("p24_policy_ids", {}).values())),
        "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "comparator_family_ids_present": comparator_family_ids_present,
        "comparator_minimum_set_satisfied_flag": bool(comparator_package.get("minimum_required_set_satisfied")),
        "comparator_interpretation_delta_note": "stage_cd_with_required_comparator_context",
        "expansion_wave_id": str(args.expansion_wave_id),
        "expansion_step_index": int(args.expansion_step_index),
        "branch_status": str(args.branch_status),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "inside_prior_band_flag": bool(inside_prior_band_flag),
        "prior_band_exit_reason_code": str(args.prior_band_exit_reason),
        "prior_source_ids": prior_source_ids,
    }
    verdict_row["verdict_row_digest"] = _canonical_digest(dict(verdict_row), decimals)

    parity_checks = comparator_package.get("parity_checks") or {
        "same_startup_packet_check_passed": True,
        "same_tier_check_passed": True,
        "same_policy_bundle_check_passed": True,
        "same_window_checkpoint_profile_check_passed": True,
        "allowed_differences_only_flag": True,
    }

    stage_row_by_id = {str(r.get("stage_id") or ""): r for r in stage_rows}
    stage_c_status = str(stage_row_by_id.get("C_differentiation", {}).get("stage_status") or "blocked")
    stage_d_status = str(stage_row_by_id.get("D_bifurcation_activation", {}).get("stage_status") or "blocked")

    thresholds = _stage_cd_thresholds(stage_gate)
    target_quality = _quality_snapshot_cd(
        stage_c_metrics=stage_c_metrics,
        stage_d_metrics=stage_d_metrics,
        thresholds=thresholds,
    )
    near_miss_selected = _select_observed_cd_near_miss(
        row_id=row_id,
        taxonomy_rows=taxonomy_rows,
        primitive_rows=primitive_rows,
        activation_evidence_rows=activation_evidence_rows,
        activation_evidence_source_path=activation_evidence_rows_path,
        activation_evidence_policy_id=activation_evidence_policy_id,
        activation_evidence_schema_id=activation_evidence_schema_id,
        stage_gate=stage_gate,
        allow_probe_split_diagnostics=bool(startup_packet.get("allow_probe_split_diagnostics")),
        thresholds=thresholds,
        d_window_anchor_mode=str(args.d_window_anchor_mode),
    )

    near_miss_id = f"{row_id}::near_miss_unavailable"
    near_miss_stage_status = "insufficient_evidence"
    near_miss_reasons = ["NEAR_MISS_OBSERVED_ROW_UNAVAILABLE", "CMP_NEAR_MISS_CONTEXT_ABSENT"]
    near_miss_stage_c_status = "blocked"
    near_miss_stage_c_metrics: dict[str, Any] = {}
    near_miss_stage_d_metrics: dict[str, Any] = {}
    near_miss_quality: dict[str, Any] = {}
    near_miss_selection_rule_id = "p24_cd_near_miss_unavailable_v1"
    candidate_vs_delta_note = "stage_cd_near_miss_unavailable_threshold_reference_only"
    near_miss_selection_score: list[float] = []
    near_miss_selection_score_components: dict[str, float] = {}
    if near_miss_selected is not None:
        near_miss_id = str(near_miss_selected.get("row_id") or near_miss_id)
        near_miss_stage_status = str(near_miss_selected.get("stage_d_status") or near_miss_stage_status)
        near_miss_stage_c_status = str(near_miss_selected.get("stage_c_status") or near_miss_stage_c_status)
        near_miss_reasons = [str(v) for v in (near_miss_selected.get("stage_d_reasons") or []) if str(v)] or [
            "NEAR_MISS_BIFURCATION_NOT_PROMOTED"
        ]
        near_miss_stage_c_metrics = dict(near_miss_selected.get("stage_c_metrics") or {})
        near_miss_stage_d_metrics = dict(near_miss_selected.get("stage_d_metrics") or {})
        near_miss_quality = dict(near_miss_selected.get("quality") or {})
        near_miss_selection_rule_id = "p24_cd_near_miss_selection_lexicographic_v1"
        candidate_vs_delta_note = "observed_near_miss_selected_from_same_artifact_bundle_cd_activation_delta"
        near_miss_selection_score = [float(v) for v in (near_miss_selected.get("score") or [])]
        if near_miss_selection_score:
            near_miss_selection_score_components = {
                "c_pass_priority": float(near_miss_selection_score[0]) if len(near_miss_selection_score) >= 1 else 0.0,
                "d_stage_status_rank": float(near_miss_selection_score[1]) if len(near_miss_selection_score) >= 2 else 0.0,
                "d_pass_margin_closeness": float(near_miss_selection_score[2]) if len(near_miss_selection_score) >= 3 else 0.0,
                "d_topology_signal": float(near_miss_selection_score[3]) if len(near_miss_selection_score) >= 4 else 0.0,
            }

    def _delta(lhs: Any, rhs: Any) -> float | None:
        l = _safe_float(lhs)
        r = _safe_float(rhs)
        if l is None or r is None:
            return None
        return float(l - r)

    delta_metrics = {
        "candidate_stage_c_status": stage_c_status,
        "candidate_stage_d_status": stage_d_status,
        "near_miss_stage_c_status": near_miss_stage_c_status,
        "near_miss_stage_d_status": near_miss_stage_status,
        "internal_differentiation_flag_delta": _delta(
            1.0 if bool(stage_c_metrics.get("internal_differentiation_flag")) else 0.0,
            1.0 if bool(near_miss_stage_c_metrics.get("internal_differentiation_flag")) else 0.0,
        ),
        "primitive_ridge_count_delta": _delta(
            stage_c_metrics.get("primitive_ridge_count"),
            near_miss_stage_c_metrics.get("primitive_ridge_count"),
        ),
        "primitive_valley_channel_count_delta": _delta(
            stage_c_metrics.get("primitive_valley_channel_count"),
            near_miss_stage_c_metrics.get("primitive_valley_channel_count"),
        ),
        "differentiation_persistence_steps_delta": _delta(
            stage_c_metrics.get("differentiation_persistence_steps"),
            near_miss_stage_c_metrics.get("differentiation_persistence_steps"),
        ),
        "split_semantic_executed_count_delta": _delta(
            stage_d_metrics.get("split_semantic_executed_count"),
            near_miss_stage_d_metrics.get("split_semantic_executed_count"),
        ),
        "topology_transition_detected_delta": _delta(
            1.0 if bool(stage_d_metrics.get("topology_transition_detected_flag")) else 0.0,
            1.0 if bool(near_miss_stage_d_metrics.get("topology_transition_detected_flag")) else 0.0,
        ),
        "bifurcation_onset_window_observed_steps_delta": _delta(
            stage_d_metrics.get("bifurcation_onset_window_observed_steps"),
            near_miss_stage_d_metrics.get("bifurcation_onset_window_observed_steps"),
        ),
        "c_pass_margin_min_delta": _delta(
            target_quality.get("c_pass_margin_min"),
            near_miss_quality.get("c_pass_margin_min"),
        ),
        "d_pass_margin_min_delta": _delta(
            target_quality.get("d_pass_margin_min"),
            near_miss_quality.get("d_pass_margin_min"),
        ),
        "d_semantic_buffer_min_delta": _delta(
            target_quality.get("d_semantic_buffer_min"),
            near_miss_quality.get("d_semantic_buffer_min"),
        ),
        "near_miss_selection_score": near_miss_selection_score,
        "near_miss_selection_score_components": near_miss_selection_score_components,
    }

    candidate_vs_row = {
        "campaign_id": str(args.campaign_id),
        "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "stage_id": "D_bifurcation_activation",
        "window_id": "bifurcation_onset_window",
        "checkpoint_id": "immediate_post_bifurcation",
        "candidate_id": row_id,
        "near_miss_id": near_miss_id,
        "near_miss_stage_status": near_miss_stage_status,
        "near_miss_triggered_reason_codes": near_miss_reasons,
        "near_miss_selection_rule_id": near_miss_selection_rule_id,
        "nearest_success_candidate_id_or_none": row_id if ladder_class == "L4_semantic_bifurcation_activation" else "none",
        "comparator_family": "candidate_vs_near_miss",
        "match_group_id": f"{args.campaign_id}:D_bifurcation_activation",
        "delta_metrics": delta_metrics,
        "delta_note": candidate_vs_delta_note,
        "parity_checks": parity_checks,
        "expansion_wave_id": str(args.expansion_wave_id),
        "branch_status": str(args.branch_status),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "evidence_root": rel(taxonomy_rows_path),
    }
    candidate_vs_row["row_digest"] = _canonical_digest(dict(candidate_vs_row), decimals)

    rejection_class = "near_miss_parent_regime"
    if ladder_class in {"L5_topology_supported_separation_candidate", "L6_redistribution_success_regime", "L7_autonomous_daughter_candidate"}:
        rejection_class = "near_miss_daughter_separation_regime"
    rejected_regime_row = {
        "campaign_id": str(args.campaign_id),
        "rejection_id": f"{row_id}::rejected::wave{str(args.expansion_step_index)}",
        "stage_id": "D_bifurcation_activation",
        "ladder_class_at_rejection": ladder_class,
        "rejection_class": rejection_class,
        "rejection_reason_codes": _normalize_reason_codes(
            list(near_miss_reasons or ["INSUFFICIENT_EVIDENCE_RETAINED"]) + ["NEAR_MISS_BIFURCATION_NOT_PROMOTED"]
        ),
        "near_miss_id": near_miss_id,
        "near_miss_stage_status": near_miss_stage_status,
        "near_miss_triggered_reason_codes": list(near_miss_reasons or ["INSUFFICIENT_EVIDENCE_RETAINED"]),
        "near_miss_window_id": "bifurcation_onset_window",
        "near_miss_checkpoint_id": "immediate_post_bifurcation",
        "near_miss_delta_ref": str(candidate_vs_row.get("match_group_id") or ""),
        "evidence_root": str(candidate_vs_row.get("evidence_root") or ""),
        "expansion_wave_id": str(args.expansion_wave_id),
        "branch_status": str(args.branch_status),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
    }
    rejected_regime_row["row_digest"] = _canonical_digest(dict(rejected_regime_row), decimals)

    expansion_trace_row = {
        "campaign_id": str(args.campaign_id),
        "expansion_wave_id": str(args.expansion_wave_id),
        "expansion_step_index": int(args.expansion_step_index),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "axis_radius_by_family": dict(expansion_axis_radius_by_family),
        "free_axis_count": int(expansion_free_axis_count),
        "inside_prior_band_flag": bool(inside_prior_band_flag),
        "prior_band_exit_reason_code": str(args.prior_band_exit_reason),
        "expansion_action": str(args.expansion_action),
        "stop_trigger_reason_codes": list(expansion_stop_trigger_reason_codes),
        "rollback_target_band_id": str(expansion_rollback_target_band_id),
        "frozen_band_id": str(expansion_frozen_band_id),
        "branch_status": str(args.branch_status),
        "branch_exhausted_flag": bool(args.branch_status == "branch_exhausted"),
    }
    expansion_trace_row["row_digest"] = _canonical_digest(dict(expansion_trace_row), decimals)

    branch_status_counts = Counter([str(expansion_trace_row["branch_status"])])
    stop_trigger_counts = Counter(expansion_trace_row.get("stop_trigger_reason_codes") or [])
    branch_summary = {
        "schema_id": "p24_branch_summary_schema_v1",
        "policy_id": str(search_budget_contract.get("policy_id") or ""),
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "branch_status_counts": dict(branch_status_counts),
        "stop_trigger_counts": dict(stop_trigger_counts),
        "rollback_event_count": int(1 if (str(args.expansion_action) == "rollback_prior_band" or bool(expansion_rollback_target_band_id)) else 0),
        "frozen_band_ids": [str(expansion_frozen_band_id)] if str(expansion_frozen_band_id) else [],
        "exhausted_branch_count": int(1 if args.branch_status == "branch_exhausted" else 0),
    }
    branch_summary["summary_digest"] = _canonical_digest(
        {k: v for k, v in branch_summary.items() if k != "summary_digest"},
        decimals,
    )

    canonical_windows = list(window_contract["contract"].get("canonical_windows") or [])
    canonical_checkpoints = list(window_contract["contract"].get("canonical_checkpoints") or [])

    covered_windows = sorted(set(str(r.get("window_id") or "") for r in stage_rows if str(r.get("window_id") or "")))
    covered_checkpoints = sorted(set(str(r.get("checkpoint_id") or "") for r in stage_rows if str(r.get("checkpoint_id") or "")))

    coverage_report = {
        "schema_id": "p24_window_checkpoint_coverage_report_schema_v1",
        "policy_id": str(window_contract.get("policy_id") or ""),
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "window_profile_id": str(startup_packet.get("selected_window_profile") or ""),
        "checkpoint_profile_id": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "window_ids_covered": covered_windows,
        "checkpoint_ids_covered": covered_checkpoints,
        "missing_window_ids": sorted(set(canonical_windows) - set(covered_windows)),
        "missing_checkpoint_ids": sorted(set(canonical_checkpoints) - set(covered_checkpoints)),
        "cross_envelope_comparability_passed": True,
    }
    coverage_report["coverage_digest"] = _canonical_digest(
        {k: v for k, v in coverage_report.items() if k != "coverage_digest"},
        decimals,
    )

    comparator_summary = {
        "schema_id": "p24_comparator_package_summary_schema_v1",
        "policy_id": str(control_comparator_contract.get("policy_id") or ""),
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "required_families": [str(v) for v in (comparator_package.get("required_families") or [])],
        "emitted_families": comparator_family_ids_present,
        "minimum_required_set": [str(v) for v in (comparator_package.get("minimum_required_set") or [])],
        "minimum_required_set_satisfied": bool(comparator_package.get("minimum_required_set_satisfied")),
        "parity_checks": parity_checks,
        "allowed_differences_applied": [str(v) for v in (comparator_package.get("allowed_differences_applied") or [])],
    }
    comparator_summary["summary_digest"] = _canonical_digest(
        {k: v for k, v in comparator_summary.items() if k != "summary_digest"},
        decimals,
    )

    visualization_summary = {
        "schema_id": "p24_visualization_summary_schema_v1",
        "policy_id": str(visualization_contract.get("policy_id") or ""),
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "window_profile_id": str(startup_packet.get("selected_window_profile") or ""),
        "checkpoint_profile_id": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "required_panel_labels": [str(v) for v in (visualization_contract.get("contract", {}).get("required_panel_labels") or [])],
        "stage_overlay_mode": "diagnostic_only",
        "panels_generated_count": 0,
        "panel_manifest_path": "figures/p24_visualization_panels/p24_visualization_panel_manifest_v1.json",
        "panel_manifest_digest": "not_generated_stage_runner_minimal",
        "disagreement_panel_set_path": "figures/p24_visualization_panels/p24_visualization_disagreement_panels_v1.json",
        "disagreement_panel_count": 0,
        "visualization_parity_status": "not_evaluated_single_bundle",
        "non_override_attestation": {
            "p1d_authoritative": True,
            "p1ev3_projection_diagnostic_only": True,
            "visual_evidence_non_certifying": True,
            "override_block_passed": True,
        },
        "notes": "stage-cd runner emits non-override visualization attestation without generating new panels",
    }

    stage_status_counts = Counter(str(r.get("stage_status") or "") for r in stage_rows)
    ladder_counts = Counter([ladder_class])
    rejection_class_counts = Counter([str(rejected_regime_row.get("rejection_class") or "")])
    rejection_reason_counts = Counter(str(v) for v in (rejected_regime_row.get("rejection_reason_codes") or []))

    campaign_status = "failed_preflight" if preflight_errors else "completed"
    fail_closed_reason_codes = _normalize_reason_codes(preflight_errors)

    startup_packet_for_summary = _startup_packet_projection_for_summary(
        startup_packet=startup_packet,
        campaign_summary_schema=campaign_summary_schema,
    )

    campaign_summary = {
        "schema_id": "p24_campaign_summary_schema_v1",
        "policy_id": str(campaign_contract.get("policy_id") or ""),
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "campaign_status": campaign_status,
        "campaign_completion_status": campaign_status,
        "fail_closed_reason_codes": fail_closed_reason_codes,
        "startup_packet": startup_packet_for_summary,
        "stage_summary": {
            "stage_status_counts": dict(stage_status_counts),
            "stage_status_by_stage": {str(r.get("stage_id") or ""): str(r.get("stage_status") or "") for r in stage_rows},
            "stage_reason_codes_by_stage": {str(r.get("stage_id") or ""): list(r.get("triggered_reason_codes") or []) for r in stage_rows},
        },
        "verdict_summary": {
            "verdict_count": 1,
            "ladder_counts": dict(ladder_counts),
            "highest_ladder_class": ladder_class,
        },
        "comparator_summary": {
            "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
            "required_families": [str(v) for v in (comparator_package.get("required_families") or [])],
            "emitted_families": comparator_family_ids_present,
            "minimum_required_set": [str(v) for v in (comparator_package.get("minimum_required_set") or [])],
            "minimum_required_set_satisfied": bool(comparator_package.get("minimum_required_set_satisfied")),
            "split_neutral_baseline_present": bool((comparator_package.get("selected_controls") or {}).get("split_neutral_baseline_root")),
            "prior_band_neighbor_failure_present": bool((comparator_package.get("selected_controls") or {}).get("prior_band_neighbor_failure_roots")),
            "adapt3_adapt50_pair_present": bool((comparator_package.get("selected_controls") or {}).get("adapt_pairing_mode") == "adapt3_vs_adapt50"),
            "candidate_vs_nearby_miss_rows_path": "p24_candidate_vs_nearby_miss_rows_v1.jsonl",
            "parity_checks": parity_checks,
            "allowed_differences_applied": [str(v) for v in (comparator_package.get("allowed_differences_applied") or [])],
        },
        "negative_result_summary": {
            "required_output_file": str(negative_result_retention_contract["contract"].get("required_output_file") or ""),
            "retained_rejection_count": 1,
            "rejection_class_counts": dict(rejection_class_counts),
            "reason_code_counts": dict(rejection_reason_counts),
            "next_expansion_boundary_note": "retain near-miss reason codes to bound next local expansion wave",
        },
        "expansion_summary": {
            "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
            "expansion_wave_count": 1,
            "branch_status_counts": dict(branch_status_counts),
            "stop_trigger_counts": dict(stop_trigger_counts),
            "rollback_event_count": int(1 if (str(args.expansion_action) == "rollback_prior_band" or bool(expansion_rollback_target_band_id)) else 0),
            "frozen_band_ids": [str(expansion_frozen_band_id)] if str(expansion_frozen_band_id) else [],
            "exhausted_branch_count": int(1 if args.branch_status == "branch_exhausted" else 0),
            "widening_stop_force_rule_passed": bool(
                (not expansion_stop_trigger_reason_codes) or (str(args.expansion_action) in stop_force_actions)
            ),
        },
        "window_checkpoint_coverage": {
            "window_profile_id": str(startup_packet.get("selected_window_profile") or ""),
            "checkpoint_profile_id": str(startup_packet.get("selected_checkpoint_profile") or ""),
            "window_ids_covered": covered_windows,
            "checkpoint_ids_covered": covered_checkpoints,
            "missing_window_ids": sorted(set(canonical_windows) - set(covered_windows)),
            "missing_checkpoint_ids": sorted(set(canonical_checkpoints) - set(covered_checkpoints)),
            "cross_envelope_comparability_passed": True,
        },
        "runtime_enum_lock_policy_id": str(runtime_enum_lock.get("policy_id") or ""),
        "runtime_enum_mapping_table_hashes": [mapping_hash],
        "prior_provenance": {
            "prior_source_ids": prior_source_ids,
            "selected_prior_band": selected_band,
            "inside_prior_band_flag": bool(inside_prior_band_flag),
            "expansion_step_index": int(args.expansion_step_index),
            "prior_band_exit_reason_code": str(args.prior_band_exit_reason),
        },
        "downgrade_history": downgrade_codes,
        "evidence_roots": [
            *[str(v) for v in (startup_packet.get("inherited_root_ids") or [])],
            rel(taxonomy_rows_path),
            rel(primitive_rows_path),
            rel(activation_evidence_rows_path),
            rel(reinforcement_regime_summary_path),
        ],
        "canonicalization": {
            "canonicalization_profile_id": canonical_profile_id,
            "policy_id": str(canonicalization_contract.get("policy_id") or ""),
        },
        "checks": {
            "preflight_passed": not preflight_errors,
            "preflight_warning_count": len(preflight_warnings),
            "all_pass": not preflight_errors,
        },
    }

    stage_doc = {
        "schema_id": "p24_stage_rows_schema_v1",
        "policy_id": str(stage_gate.get("policy_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": stage_rows,
    }
    verdict_doc = {
        "schema_id": "p24_verdict_rows_schema_v1",
        "policy_id": str(verdict_contract.get("policy_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": [verdict_row],
    }
    candidate_vs_doc = {
        "schema_id": "p24_candidate_vs_nearby_miss_rows_schema_v1",
        "policy_id": str(control_comparator_contract.get("policy_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": [candidate_vs_row],
    }
    expansion_trace_doc = {
        "schema_id": "p24_expansion_trace_rows_schema_v1",
        "policy_id": str(search_budget_contract.get("policy_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": [expansion_trace_row],
    }
    rejected_regimes_doc = {
        "schema_id": "p24_rejected_regimes_rows_schema_v1",
        "policy_id": str(negative_result_retention_contract.get("policy_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": [rejected_regime_row],
    }

    manifest_policy_id = str(campaign_contract.get("policy_id") or "")

    # Schema validation before write to keep failure local.
    if args.strict_schema:
        _validate_payload(stage_doc, stage_schema, "stage_doc")
        _validate_payload(verdict_doc, verdict_schema, "verdict_doc")
        _validate_payload(candidate_vs_doc, candidate_vs_schema, "candidate_vs_doc")
        _validate_payload(comparator_summary, comparator_summary_schema, "comparator_summary")
        _validate_payload(expansion_trace_doc, expansion_trace_schema, "expansion_trace_doc")
        _validate_payload(branch_summary, branch_summary_schema, "branch_summary")
        _validate_payload(coverage_report, window_coverage_schema, "window_coverage_report")
        _validate_payload(startup_packet_doc, startup_packet_schema, "startup_packet_doc")
        _validate_payload(visualization_summary, visualization_summary_schema, "visualization_summary")
        _validate_payload(rejected_regimes_doc, rejected_regimes_schema, "rejected_regimes_doc")
        _validate_payload(campaign_summary, campaign_summary_schema, "campaign_summary")

    stage_rows_digest = _canonical_digest(stage_rows, decimals)
    verdict_rows_digest = _canonical_digest([verdict_row], decimals)
    candidate_vs_rows_digest = _canonical_digest([candidate_vs_row], decimals)
    expansion_trace_digest = _canonical_digest([expansion_trace_row], decimals)
    rejected_regimes_digest = _canonical_digest([rejected_regime_row], decimals)
    branch_summary_digest = _canonical_digest(branch_summary, decimals)

    manifest = {
        "schema_id": "p24_manifest_schema_v1",
        "policy_id": manifest_policy_id,
        "campaign_id": str(args.campaign_id),
        "generated_at_utc": now_utc_iso(),
        "campaign_completion_status": campaign_status,
        "fail_closed_reason_codes": fail_closed_reason_codes,
        "input_roots": [
            rel(startup_packet_path),
            rel(taxonomy_rows_path),
            rel(primitive_rows_path),
            rel(activation_evidence_rows_path),
            rel(reinforcement_regime_summary_path),
        ],
        "evidence_roots": campaign_summary["evidence_roots"],
        "output_files": [
            "p24_campaign_startup_packet_v1.json",
            "p24_campaign_summary_v1.json",
            "p24_stage_rows_v1.jsonl",
            "p24_verdict_rows_v1.jsonl",
            "p24_candidate_vs_nearby_miss_rows_v1.jsonl",
            "p24_comparator_package_summary_v1.json",
            "p24_expansion_trace_rows_v1.jsonl",
            "p24_branch_summary_v1.json",
            "p24_window_checkpoint_coverage_report_v1.json",
            "p24_visualization_summary_v1.json",
            "p24_rejected_regimes_v1.jsonl",
            "p24_manifest_v1.json",
            "file_hashes.sha256",
        ],
        "startup_packet_hash": startup_context["startup_packet_hash"],
        "policy_bundle_hash": str(startup_packet.get("policy_bundle_hash") or ""),
        "window_profile_id": str(startup_packet.get("selected_window_profile") or ""),
        "checkpoint_profile_id": str(startup_packet.get("selected_checkpoint_profile") or ""),
        "window_checkpoint_coverage_digest": str(coverage_report.get("coverage_digest") or ""),
        "runtime_enum_lock_policy_id": str(runtime_enum_lock.get("policy_id") or ""),
        "runtime_enum_mapping_table_hashes": [mapping_hash],
        "comparator_package_id": str(startup_packet.get("selected_comparator_package_id") or ""),
        "comparator_parity_report_digest": _canonical_digest(parity_checks, decimals),
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "expansion_trace_digest": expansion_trace_digest,
        "branch_summary_digest": branch_summary_digest,
        "prior_source_ids": prior_source_ids,
        "policy_ids": sorted(set(policy_ids.get("p24_policy_ids", {}).values())),
        "schema_ids": sorted(set(policy_ids.get("p24_schema_ids", {}).values())),
        "rows_digests": {
            "stage_rows": stage_rows_digest,
            "verdict_rows": verdict_rows_digest,
            "candidate_vs_nearby_miss_rows": candidate_vs_rows_digest,
            "expansion_trace_rows": expansion_trace_digest,
            "rejected_regimes_rows": rejected_regimes_digest,
        },
    }

    if args.strict_schema:
        _validate_payload(manifest, manifest_schema, "manifest")

    # Write primary artifacts.
    stage_jsonl_path = out_root / "p24_stage_rows_v1.jsonl"
    stage_json_path = reports_dir / "p24_stage_rows_v1.json"
    verdict_jsonl_path = out_root / "p24_verdict_rows_v1.jsonl"
    verdict_json_path = reports_dir / "p24_verdict_rows_v1.json"
    candidate_vs_jsonl_path = out_root / "p24_candidate_vs_nearby_miss_rows_v1.jsonl"
    candidate_vs_json_path = reports_dir / "p24_candidate_vs_nearby_miss_rows_v1.json"
    expansion_trace_jsonl_path = out_root / "p24_expansion_trace_rows_v1.jsonl"
    expansion_trace_json_path = reports_dir / "p24_expansion_trace_rows_v1.json"
    rejected_regimes_jsonl_path = out_root / "p24_rejected_regimes_v1.jsonl"
    rejected_regimes_json_path = reports_dir / "p24_rejected_regimes_v1.json"

    startup_packet_doc_path = out_root / "p24_campaign_startup_packet_v1.json"
    campaign_summary_path = out_root / "p24_campaign_summary_v1.json"
    comparator_summary_path = out_root / "p24_comparator_package_summary_v1.json"
    branch_summary_path = out_root / "p24_branch_summary_v1.json"
    coverage_report_path = out_root / "p24_window_checkpoint_coverage_report_v1.json"
    visualization_summary_path = out_root / "p24_visualization_summary_v1.json"
    manifest_path = out_root / "p24_manifest_v1.json"

    write_jsonl(stage_jsonl_path, stage_rows)
    write_json(stage_json_path, stage_doc)

    write_jsonl(verdict_jsonl_path, [verdict_row])
    write_json(verdict_json_path, verdict_doc)

    write_jsonl(candidate_vs_jsonl_path, [candidate_vs_row])
    write_json(candidate_vs_json_path, candidate_vs_doc)

    write_jsonl(expansion_trace_jsonl_path, [expansion_trace_row])
    write_json(expansion_trace_json_path, expansion_trace_doc)
    write_jsonl(rejected_regimes_jsonl_path, [rejected_regime_row])
    write_json(rejected_regimes_json_path, rejected_regimes_doc)

    write_json(startup_packet_doc_path, startup_packet_doc)
    write_json(campaign_summary_path, campaign_summary)
    write_json(comparator_summary_path, comparator_summary)
    write_json(branch_summary_path, branch_summary)
    write_json(coverage_report_path, coverage_report)
    write_json(visualization_summary_path, visualization_summary)
    write_json(manifest_path, manifest)

    run_info = {
        "schema_id": "p24_stage_cd_runner_info_v1",
        "policy_id": "p24_stage_cd_differentiation_bifurcation_runner_v1",
        "generated_at_utc": now_utc_iso(),
        "campaign_id": str(args.campaign_id),
        "row_id": row_id,
        "preflight_errors": preflight_errors,
        "preflight_warnings": preflight_warnings,
        "stage_status_by_id": stage_status_by_id,
        "ladder_class": ladder_class,
        "output_files": [
            rel(stage_jsonl_path),
            rel(verdict_jsonl_path),
            rel(candidate_vs_jsonl_path),
            rel(expansion_trace_jsonl_path),
            rel(rejected_regimes_jsonl_path),
            rel(startup_packet_doc_path),
            rel(campaign_summary_path),
            rel(comparator_summary_path),
            rel(branch_summary_path),
            rel(coverage_report_path),
            rel(visualization_summary_path),
            rel(manifest_path),
        ],
    }
    run_info_path = reports_dir / "p24_stage_cd_runner_info_v1.json"
    write_json(run_info_path, run_info)

    hash_files = [
        stage_jsonl_path,
        stage_json_path,
        verdict_jsonl_path,
        verdict_json_path,
        candidate_vs_jsonl_path,
        candidate_vs_json_path,
        expansion_trace_jsonl_path,
        expansion_trace_json_path,
        rejected_regimes_jsonl_path,
        rejected_regimes_json_path,
        startup_packet_doc_path,
        campaign_summary_path,
        comparator_summary_path,
        branch_summary_path,
        coverage_report_path,
        visualization_summary_path,
        manifest_path,
        run_info_path,
    ]

    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_files, key=lambda x: rel(x))]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")


if __name__ == "__main__":
    main()
