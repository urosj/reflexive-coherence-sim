#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, separators=(",", ":")) + "\n")


def _canonicalize(value: Any, decimals: int) -> Any:
    if isinstance(value, dict):
        return {k: _canonicalize(value[k], decimals) for k in sorted(value.keys())}
    if isinstance(value, list):
        return [_canonicalize(v, decimals) for v in value]
    if isinstance(value, float):
        return round(value, decimals)
    return value


def _canonical_digest(value: Any, decimals: int) -> str:
    normalized = _canonicalize(value, decimals)
    data = json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _resolve(path_str: str) -> Path:
    path = Path(path_str)
    if path.is_absolute():
        return path
    return (REPO_ROOT / path).resolve()


def _load_stage_rows(stage_root: Path) -> list[dict[str, Any]]:
    path = stage_root / "p24_stage_rows_v1.jsonl"
    if not path.exists():
        return []
    return _read_jsonl(path)


def _load_verdict_rows(stage_root: Path) -> list[dict[str, Any]]:
    path = stage_root / "p24_verdict_rows_v1.jsonl"
    if not path.exists():
        return []
    return _read_jsonl(path)


def _ladder_rank(ladder_class: str) -> int:
    order = {
        "L0_no_organized_object": 0,
        "L1_growth_candidate": 1,
        "L2_structured_mature_parent": 2,
        "L3_internal_differentiation_candidate": 3,
        "L4_semantic_bifurcation_activation": 4,
        "L5_topology_supported_separation_candidate": 5,
        "L6_redistribution_success_regime": 6,
        "L7_autonomous_daughter_candidate": 7,
    }
    return order.get(str(ladder_class), 0)


def _status_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        status = str(row.get("stage_status") or "unknown")
        out[status] = out.get(status, 0) + 1
    return out


def _count_reason_codes(rows: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        for code in row.get("triggered_reason_codes") or []:
            c = str(code)
            if not c:
                continue
            out[c] = out.get(c, 0) + 1
    return out


def _best_verdict(verdict_rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not verdict_rows:
        return None
    return max(verdict_rows, key=lambda r: _ladder_rank(str(r.get("ladder_class") or "")))


def _load_history(history_path: Path) -> dict[str, Any]:
    if history_path.exists():
        payload = _read_json(history_path)
        if isinstance(payload, dict):
            return payload
    return {"no_candidate_wave_streak": 0, "rollback_events_used": 0}


def _main() -> int:
    ap = argparse.ArgumentParser(description="P24 search-budget branch governor (stop/rollback/freeze/close automation).")
    ap.add_argument("--startup-packet-path", required=True)
    ap.add_argument("--search-budget-path", default="experiments/policies/p24/p24_search_budget_contract_v1.json")
    ap.add_argument("--canonicalization-path", default="experiments/policies/p24/p24_canonicalization_contract_v1.json")
    ap.add_argument("--stage-ab-root", required=True)
    ap.add_argument("--stage-cd-root", required=True)
    ap.add_argument("--stage-e-root", required=True)
    ap.add_argument("--stage-f-root", required=True)
    ap.add_argument("--out-report-path", required=True)
    ap.add_argument("--out-expansion-trace-path", required=True)
    ap.add_argument("--out-branch-summary-path", required=True)
    ap.add_argument("--out-next-expansion-context-path", required=True)
    ap.add_argument("--history-path", required=True)
    args = ap.parse_args()

    startup_packet_path = _resolve(args.startup_packet_path)
    search_budget_path = _resolve(args.search_budget_path)
    canonicalization_path = _resolve(args.canonicalization_path)
    stage_ab_root = _resolve(args.stage_ab_root)
    stage_cd_root = _resolve(args.stage_cd_root)
    stage_e_root = _resolve(args.stage_e_root)
    stage_f_root = _resolve(args.stage_f_root)
    out_report_path = _resolve(args.out_report_path)
    out_expansion_trace_path = _resolve(args.out_expansion_trace_path)
    out_branch_summary_path = _resolve(args.out_branch_summary_path)
    out_next_expansion_context_path = _resolve(args.out_next_expansion_context_path)
    history_path = _resolve(args.history_path)

    startup_packet = _read_json(startup_packet_path)
    search_budget = _read_json(search_budget_path)
    canonicalization = _read_json(canonicalization_path)
    decimals = int((canonicalization.get("contract") or {}).get("numeric_canonicalization", {}).get("float_round_decimals", 9))

    stage_roots = [stage_ab_root, stage_cd_root, stage_e_root, stage_f_root]
    all_stage_rows: list[dict[str, Any]] = []
    all_verdict_rows: list[dict[str, Any]] = []
    existing_stage_roots: list[str] = []
    for root in stage_roots:
        rows = _load_stage_rows(root)
        if rows:
            all_stage_rows.extend(rows)
            existing_stage_roots.append(str(root))
        verdict_rows = _load_verdict_rows(root)
        if verdict_rows:
            all_verdict_rows.extend(verdict_rows)

    if not all_stage_rows:
        raise SystemExit("No stage rows found in provided stage roots.")

    stage_status_counts = _status_counts(all_stage_rows)
    reason_code_counts = _count_reason_codes(all_stage_rows)
    total_stage_rows = max(1, len(all_stage_rows))
    downgrade_fraction = float(stage_status_counts.get("downgrade", 0)) / float(total_stage_rows)
    insufficient_fraction = float(stage_status_counts.get("insufficient_evidence", 0)) / float(total_stage_rows)

    best_verdict = _best_verdict(all_verdict_rows) or {}
    best_ladder_class = str(best_verdict.get("ladder_class") or "L0_no_organized_object")
    best_ladder_rank = _ladder_rank(best_ladder_class)
    interesting_candidate_detected = best_ladder_rank >= 2

    comparator_path_raw = str(startup_packet.get("selected_comparator_package") or "")
    comparator_package_path = _resolve(comparator_path_raw) if comparator_path_raw else None
    comparator_minimum_set_satisfied = True
    if comparator_package_path and comparator_package_path.exists():
        comparator_package = _read_json(comparator_package_path)
        comparator_minimum_set_satisfied = bool(comparator_package.get("minimum_required_set_satisfied"))

    rerun_stability_passed = all(bool(r.get("rerun_stability_check_passed_flag", False)) for r in all_stage_rows)

    history = _load_history(history_path)
    previous_no_candidate_streak = int(history.get("no_candidate_wave_streak", 0))
    previous_rollback_events = int(history.get("rollback_events_used", 0))
    no_candidate_wave_streak = previous_no_candidate_streak + (0 if interesting_candidate_detected else 1)

    contract = search_budget.get("contract") or {}
    stop_cfg = contract.get("stop_conditions") or {}
    rollback_cfg = contract.get("rollback_conditions") or {}
    exhaustion_cfg = contract.get("branch_exhaustion_conditions") or {}
    freeze_cfg = contract.get("freeze_promising_band_conditions") or {}
    stop_force_actions = set((contract.get("widening_stop_force_rule") or {}).get("if_stop_triggered_then_action_must_be_one_of") or [])

    expansion_ctx = startup_packet.get("expansion_context") if isinstance(startup_packet.get("expansion_context"), dict) else {}
    axis_radius = dict(expansion_ctx.get("axis_radius_by_family") or {"axis_I": 0, "axis_II": 0, "axis_III": 0})
    free_axis_count = int(expansion_ctx.get("free_axis_count", 0))
    inside_prior_band = bool(
        int(axis_radius.get("axis_I", 0)) == 0
        and int(axis_radius.get("axis_II", 0)) == 0
        and int(axis_radius.get("axis_III", 0)) == 0
    )

    expansion_step_index = int(max((int(r.get("expansion_step_index", 0)) for r in all_stage_rows), default=0))
    if expansion_step_index <= 0:
        expansion_step_index = 1

    expansion_wave_id = str(next((r.get("expansion_wave_id") for r in all_stage_rows if r.get("expansion_wave_id")), f"wave_{expansion_step_index:03d}"))

    axis_limits = contract.get("max_expansion_radius_by_axis_family") or {}
    axis_families = [str(v) for v in (contract.get("axis_families") or [])]
    if not axis_families:
        axis_families = [str(k) for k in axis_limits.keys()]
    if not axis_families:
        axis_families = ["axis_I", "axis_II", "axis_III"]

    headroom_axes: list[str] = []
    max_single_increment_by_axis: dict[str, int] = {}
    for axis in axis_families:
        cfg = axis_limits.get(axis) if isinstance(axis_limits, dict) else {}
        try:
            current_radius = int(axis_radius.get(axis, 0))
        except (TypeError, ValueError):
            current_radius = 0
        max_radius = int((cfg or {}).get("max_radius", 0))
        max_single_increment = int((cfg or {}).get("max_single_wave_increment", 1))
        max_single_increment_by_axis[axis] = max(0, max_single_increment)
        if current_radius < max_radius and max_single_increment > 0:
            headroom_axes.append(axis)
    axis_ceiling_reached = len(headroom_axes) == 0

    stop_trigger_reason_codes: list[str] = []
    no_candidate_cfg = stop_cfg.get("consecutive_wave_no_candidate_count_exceeded") or {}
    if bool(no_candidate_cfg.get("enabled")) and no_candidate_wave_streak > int(no_candidate_cfg.get("threshold", 0)):
        stop_trigger_reason_codes.append("consecutive_wave_no_candidate_count_exceeded")

    downgrade_cfg = stop_cfg.get("downgrade_dominance_threshold_exceeded") or {}
    if bool(downgrade_cfg.get("enabled")) and downgrade_fraction > float(downgrade_cfg.get("threshold", 1.0)):
        stop_trigger_reason_codes.append("downgrade_dominance_threshold_exceeded")

    insufficient_cfg = stop_cfg.get("insufficient_evidence_fraction_threshold_exceeded") or {}
    if bool(insufficient_cfg.get("enabled")) and insufficient_fraction > float(insufficient_cfg.get("threshold", 1.0)):
        stop_trigger_reason_codes.append("insufficient_evidence_fraction_threshold_exceeded")

    cmp_cfg = stop_cfg.get("comparator_minimum_set_failure") or {}
    if bool(cmp_cfg.get("enabled")) and (not comparator_minimum_set_satisfied):
        stop_trigger_reason_codes.append("comparator_minimum_set_failure")

    local_expansion_cfg = contract.get("local_expansion_conditions") or {}
    allowed_prev_statuses = set(str(v) for v in (local_expansion_cfg.get("expansion_requires_previous_wave_status_any_of") or []))
    forbidden_branch_statuses = set(str(v) for v in (local_expansion_cfg.get("forbid_expansion_when_branch_status_any_of") or []))
    requires_cmp_for_widen = bool(local_expansion_cfg.get("minimum_comparator_set_must_be_satisfied", True))
    requires_rerun_for_widen = bool(local_expansion_cfg.get("requires_stage_gate_rerun_stability_pass", True))
    promotion_required_before_widening = bool(contract.get("promotion_required_before_widening", False))

    prior_band_first_cfg = contract.get("prior_band_first_rule") or {}
    minimum_in_band_waves_before_any_expansion = int(prior_band_first_cfg.get("minimum_in_band_waves_before_any_expansion", 0))
    in_band_wave_requirement_passed = (not inside_prior_band) or (
        expansion_step_index >= max(0, minimum_in_band_waves_before_any_expansion)
    )

    max_free_axes_per_wave = int(contract.get("max_simultaneous_free_axes_per_wave", 0))
    free_axis_budget_passed = max_free_axes_per_wave <= 0 or int(free_axis_count) < max_free_axes_per_wave

    previous_branch_status = str(history.get("last_decision_branch_status") or "active")
    previous_wave_status = str(history.get("last_wave_status") or "")
    if not previous_wave_status:
        if interesting_candidate_detected and comparator_minimum_set_satisfied and rerun_stability_passed:
            previous_wave_status = "deepen_success_candidate"
        elif comparator_minimum_set_satisfied and rerun_stability_passed and best_ladder_rank >= 1:
            previous_wave_status = "deepen_success_near_miss_informative"
        else:
            previous_wave_status = "deepen_nonpromoted"

    expansion_prev_status_passed = (not allowed_prev_statuses) or (previous_wave_status in allowed_prev_statuses)
    promotion_gate_passed = (not promotion_required_before_widening) or (previous_wave_status in allowed_prev_statuses)
    forbidden_branch_status_passed = previous_branch_status not in forbidden_branch_statuses
    comparator_gate_passed = (not requires_cmp_for_widen) or comparator_minimum_set_satisfied
    rerun_gate_passed = (not requires_rerun_for_widen) or rerun_stability_passed

    freeze_allowed = (
        interesting_candidate_detected
        and comparator_minimum_set_satisfied
        and rerun_stability_passed
        and bool(freeze_cfg.get("freeze_instead_of_widening_if_all_true"))
    )

    rollback_required_on_stop = bool(rollback_cfg.get("rollback_required_on_stop"))
    max_rollbacks = int(rollback_cfg.get("max_rollbacks_per_branch", 0))
    rollback_budget_exhausted = previous_rollback_events >= max_rollbacks
    repeated_uninformative_threshold = int(exhaustion_cfg.get("repeated_uninformative_cycles_threshold", 2))
    repeated_uninformative_exceeded = no_candidate_wave_streak >= repeated_uninformative_threshold

    selected_widen_axis = next((axis for axis in axis_families if axis in headroom_axes), "")
    widen_allowed = (
        (not stop_trigger_reason_codes)
        and (not freeze_allowed)
        and bool(selected_widen_axis)
        and comparator_gate_passed
        and rerun_gate_passed
        and expansion_prev_status_passed
        and promotion_gate_passed
        and forbidden_branch_status_passed
        and in_band_wave_requirement_passed
        and free_axis_budget_passed
    )

    action = "deepen_current_band"
    branch_status = "active"
    rollback_target_band_id = ""
    frozen_band_id = ""
    branch_exhausted_flag = False

    if freeze_allowed:
        action = str(freeze_cfg.get("freeze_action_label") or "freeze_band_for_deep_study")
        branch_status = "band_frozen_for_deepening"
        frozen_band_id = str(startup_packet.get("selected_prior_band") or "")
    elif stop_trigger_reason_codes:
        if rollback_required_on_stop and not rollback_budget_exhausted:
            action = "rollback_prior_band"
            branch_status = "rollback_pending"
            rollback_target_band_id = str(startup_packet.get("selected_prior_band") or "")
        elif axis_ceiling_reached or rollback_budget_exhausted or repeated_uninformative_exceeded:
            action = "close_branch_exhausted"
            branch_status = "branch_exhausted"
            branch_exhausted_flag = True
        else:
            action = "deepen_current_band"
            branch_status = "active"
    elif widen_allowed:
        action = "widen_local"
        branch_status = "active"
    else:
        action = "deepen_current_band"
        branch_status = "active"

    if stop_trigger_reason_codes and action not in stop_force_actions:
        action = "deepen_current_band"
        branch_status = "active"
        stop_trigger_reason_codes.append("widening_stop_force_rule_fallback")

    # Next-wave context recommendation.
    next_axis_radius = dict(axis_radius)
    next_free_axis_count = free_axis_count
    next_inside_prior_band = inside_prior_band
    prior_band_exit_reason_code = "none" if inside_prior_band else "already_off_prior_band"

    if action == "widen_local":
        widen_axis = selected_widen_axis or "axis_I"
        increment = max(1, int(max_single_increment_by_axis.get(widen_axis, 1)))
        next_axis_radius[widen_axis] = int(next_axis_radius.get(widen_axis, 0)) + min(1, increment)
        next_free_axis_count = sum(1 for axis in axis_families if int(next_axis_radius.get(axis, 0)) > 0)
        next_inside_prior_band = False
        prior_band_exit_reason_code = f"{widen_axis}_radius_increase"
    elif action == "rollback_prior_band":
        next_axis_radius = {"axis_I": 0, "axis_II": 0, "axis_III": 0}
        next_free_axis_count = 0
        next_inside_prior_band = True
        prior_band_exit_reason_code = "rollback_to_last_stable_prior_band"
    elif action == "freeze_band_for_deep_study":
        next_inside_prior_band = inside_prior_band
        prior_band_exit_reason_code = "none" if next_inside_prior_band else "frozen_off_band"

    expansion_trace_row = {
        "campaign_id": str(startup_packet.get("campaign_id") or all_stage_rows[0].get("campaign_id") or "p24_search_governed_campaign"),
        "expansion_wave_id": expansion_wave_id,
        "expansion_step_index": expansion_step_index,
        "search_budget_profile_id": str(startup_packet.get("selected_search_budget_profile_id") or ""),
        "axis_radius_by_family": {
            "axis_I": int(next_axis_radius.get("axis_I", 0)),
            "axis_II": int(next_axis_radius.get("axis_II", 0)),
            "axis_III": int(next_axis_radius.get("axis_III", 0)),
        },
        "free_axis_count": int(next_free_axis_count),
        "inside_prior_band_flag": bool(next_inside_prior_band),
        "prior_band_exit_reason_code": str(prior_band_exit_reason_code),
        "expansion_action": str(action),
        "stop_trigger_reason_codes": sorted(set(str(v) for v in stop_trigger_reason_codes if str(v))),
        "rollback_target_band_id": str(rollback_target_band_id),
        "frozen_band_id": str(frozen_band_id),
        "branch_status": str(branch_status),
        "branch_exhausted_flag": bool(branch_exhausted_flag),
    }
    expansion_trace_row["row_digest"] = _canonical_digest(dict(expansion_trace_row), decimals)

    branch_summary = {
        "schema_id": "p24_branch_summary_schema_v1",
        "policy_id": str(search_budget.get("policy_id") or ""),
        "campaign_id": str(expansion_trace_row["campaign_id"]),
        "generated_at_utc": _now_utc_iso(),
        "search_budget_profile_id": str(expansion_trace_row["search_budget_profile_id"]),
        "branch_status_counts": {str(branch_status): 1},
        "stop_trigger_counts": {k: expansion_trace_row["stop_trigger_reason_codes"].count(k) for k in expansion_trace_row["stop_trigger_reason_codes"]},
        "rollback_event_count": int(1 if action == "rollback_prior_band" else 0),
        "frozen_band_ids": [str(frozen_band_id)] if str(frozen_band_id) else [],
        "exhausted_branch_count": int(1 if branch_exhausted_flag else 0),
    }
    branch_summary["summary_digest"] = _canonical_digest({k: v for k, v in branch_summary.items() if k != "summary_digest"}, decimals)

    report = {
        "schema_id": "p24_search_budget_governance_report_v1",
        "policy_id": str(search_budget.get("policy_id") or ""),
        "generated_at_utc": _now_utc_iso(),
        "educational_note": "Search governance is enforced from emitted stage/verdict evidence and contract thresholds; decisions are explicit and reconstructable.",
        "input_stage_roots": existing_stage_roots,
        "evaluation": {
            "total_stage_rows": total_stage_rows,
            "stage_status_counts": stage_status_counts,
            "triggered_reason_code_counts": reason_code_counts,
            "best_ladder_class_observed": best_ladder_class,
            "interesting_candidate_detected": bool(interesting_candidate_detected),
            "rerun_stability_passed_all_rows": bool(rerun_stability_passed),
            "comparator_minimum_set_satisfied": bool(comparator_minimum_set_satisfied),
            "downgrade_fraction": round(downgrade_fraction, 9),
            "insufficient_evidence_fraction": round(insufficient_fraction, 9),
            "axis_ceiling_reached": bool(axis_ceiling_reached),
            "headroom_axes_available": list(headroom_axes),
            "local_expansion_gate_passed": bool(widen_allowed),
            "local_expansion_gate_inputs": {
                "selected_widen_axis": str(selected_widen_axis),
                "previous_wave_status": str(previous_wave_status),
                "previous_branch_status": str(previous_branch_status),
                "comparator_gate_passed": bool(comparator_gate_passed),
                "rerun_gate_passed": bool(rerun_gate_passed),
                "promotion_gate_passed": bool(promotion_gate_passed),
                "expansion_prev_status_passed": bool(expansion_prev_status_passed),
                "forbidden_branch_status_passed": bool(forbidden_branch_status_passed),
                "in_band_wave_requirement_passed": bool(in_band_wave_requirement_passed),
                "free_axis_budget_passed": bool(free_axis_budget_passed),
            },
            "no_candidate_wave_streak": int(no_candidate_wave_streak),
            "rollback_events_used_before_this_wave": int(previous_rollback_events),
            "stop_trigger_reason_codes": expansion_trace_row["stop_trigger_reason_codes"],
        },
        "decision": {
            "expansion_action": str(action),
            "branch_status": str(branch_status),
            "branch_exhausted_flag": bool(branch_exhausted_flag),
            "rollback_target_band_id": str(rollback_target_band_id),
            "frozen_band_id": str(frozen_band_id),
            "widening_stop_force_rule_passed": bool(
                (not expansion_trace_row["stop_trigger_reason_codes"]) or (str(action) in stop_force_actions)
            ),
        },
        "next_expansion_context": {
            "axis_radius_by_family": expansion_trace_row["axis_radius_by_family"],
            "free_axis_count": int(expansion_trace_row["free_axis_count"]),
            "stop_trigger_reason_codes": list(expansion_trace_row["stop_trigger_reason_codes"]),
            "rollback_target_band_id": str(expansion_trace_row["rollback_target_band_id"]),
            "frozen_band_id": str(expansion_trace_row["frozen_band_id"]),
            "inside_prior_band_flag": bool(expansion_trace_row["inside_prior_band_flag"]),
            "prior_band_exit_reason_code": str(expansion_trace_row["prior_band_exit_reason_code"]),
            "recommended_expansion_action": str(action),
            "recommended_branch_status": str(branch_status),
        },
        "report_digest": "",
    }
    report["report_digest"] = _canonical_digest({k: v for k, v in report.items() if k != "report_digest"}, decimals)

    # Persist updated history counters.
    rollback_events_used_next = previous_rollback_events + (1 if action == "rollback_prior_band" else 0)
    history_payload = {
        "schema_id": "p24_search_budget_governor_history_v1",
        "generated_at_utc": _now_utc_iso(),
        "no_candidate_wave_streak": int(no_candidate_wave_streak),
        "rollback_events_used": int(rollback_events_used_next),
        "last_wave_status": str(previous_wave_status),
        "last_decision_action": str(action),
        "last_decision_branch_status": str(branch_status),
    }

    _write_json(out_report_path, report)
    _write_jsonl(out_expansion_trace_path, [expansion_trace_row])
    _write_json(out_branch_summary_path, branch_summary)
    _write_json(out_next_expansion_context_path, report["next_expansion_context"])
    _write_json(history_path, history_payload)

    print(json.dumps(
        {
            "report_path": str(out_report_path),
            "expansion_trace_path": str(out_expansion_trace_path),
            "branch_summary_path": str(out_branch_summary_path),
            "next_context_path": str(out_next_expansion_context_path),
            "action": action,
            "branch_status": branch_status,
        },
        indent=2,
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
