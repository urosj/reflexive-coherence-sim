#!/usr/bin/env python3
"""Paper-21 Section-7 compatibility report over Paper-20 consumer outputs."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SCHEMA_ID = "v21_section7_consumer_compatibility_v1"
POLICY_ID = "v21_section7_consumer_compatibility_gate_v1"
INTERPRETATION_SCOPE = {
    "level": "A",
    "target": 1,
    "scope": "compatibility_control_surface_carryover_check",
    "non_promotion": True,
}
CONTEXT_SCHEMA_ID_ALLOWED: tuple[str, ...] = (
    "dt_collapse_context_index_witness_v1",
    "v21_dt_collapse_context_index_witness_v1",
)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _schema_ok(payload: Mapping[str, Any], expected: str) -> bool:
    return str(payload.get("schema_id") or "") == expected


def _schema_any(payload: Mapping[str, Any], expected: tuple[str, ...]) -> bool:
    observed = str(payload.get("schema_id") or "")
    return observed in set(expected)


def _is_bool(value: Any) -> bool:
    return isinstance(value, bool)


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _read_bool_field(
    payload: Mapping[str, Any],
    *,
    container_key: str,
    field_key: str,
) -> tuple[bool | None, bool]:
    container = payload.get(container_key)
    if not isinstance(container, Mapping):
        return None, False
    value = container.get(field_key)
    if not _is_bool(value):
        return None, False
    return bool(value), True


def _read_int_field(
    payload: Mapping[str, Any],
    *,
    container_key: str,
    field_key: str,
) -> tuple[int | None, bool]:
    container = payload.get(container_key)
    if not isinstance(container, Mapping):
        return None, False
    value = container.get(field_key)
    if not _is_int(value):
        return None, False
    return int(value), True


def _build_consumed_shape_contract(
    *,
    section1_inventory_payload: Mapping[str, Any],
    section2_runner_audit_payload: Mapping[str, Any],
    routeb_evaluability_payload: Mapping[str, Any],
    routeb_window_stability_payload: Mapping[str, Any],
    meta_synthesis_payload: Mapping[str, Any],
    confidence_payload: Mapping[str, Any],
    context_payload: Mapping[str, Any],
) -> dict[str, Any]:
    section1_n_run_rows = section1_inventory_payload.get("n_run_rows")
    section1_missing = section1_inventory_payload.get("required_key_missing_by_run")
    section1_n_run_rows_ok = _is_int(section1_n_run_rows)
    section1_missing_ok = isinstance(section1_missing, list)

    section2_parametric, section2_parametric_ok = _read_bool_field(
        section2_runner_audit_payload,
        container_key="hard_checks",
        field_key="required_entrypoints_parametric_hard_check_pass",
    )

    routeb_cell1, routeb_cell1_ok = _read_bool_field(
        routeb_evaluability_payload,
        container_key="key_findings",
        field_key="cell1_routeb_informative",
    )
    routeb_cell4, routeb_cell4_ok = _read_bool_field(
        routeb_evaluability_payload,
        container_key="key_findings",
        field_key="cell4_routeb_informative",
    )

    stability_routeb, stability_routeb_ok = _read_bool_field(
        routeb_window_stability_payload,
        container_key="key_findings",
        field_key="routeb_local_window_stability_pass",
    )

    meta_transition, meta_transition_ok = _read_bool_field(
        meta_synthesis_payload,
        container_key="section11_checks",
        field_key="cross_branch_transition_hard_check_pass",
    )

    confidence_pair_count, confidence_pair_count_ok = _read_int_field(
        confidence_payload,
        container_key="summary",
        field_key="computed_pair_count",
    )

    context_cell_count, context_cell_count_ok = _read_int_field(
        context_payload,
        container_key="summary",
        field_key="computed_cell_count",
    )
    context_summary = context_payload.get("summary")
    context_status = None
    context_status_ok = False
    if isinstance(context_summary, Mapping):
        status = context_summary.get("status")
        if isinstance(status, str):
            context_status = status
            context_status_ok = True

    shape_checks = {
        "section1_n_run_rows_type_int_hard_check_pass": section1_n_run_rows_ok,
        "section1_required_key_missing_shape_list_hard_check_pass": section1_missing_ok,
        "section2_required_entrypoints_parametric_type_bool_hard_check_pass": section2_parametric_ok,
        "routeb_cell1_routeb_informative_type_bool_hard_check_pass": routeb_cell1_ok,
        "routeb_cell4_routeb_informative_type_bool_hard_check_pass": routeb_cell4_ok,
        "routeb_stability_pass_type_bool_hard_check_pass": stability_routeb_ok,
        "meta_cross_branch_transition_type_bool_hard_check_pass": meta_transition_ok,
        "confidence_computed_pair_count_type_int_hard_check_pass": confidence_pair_count_ok,
        "context_status_type_str_hard_check_pass": context_status_ok,
        "context_computed_cell_count_type_int_hard_check_pass": context_cell_count_ok,
    }
    shape_checks["all_pass"] = all(bool(v) for v in shape_checks.values())

    return {
        "schema_id": "v21_section7_consumed_shape_contract_v1",
        "policy_id": "v21_section7_consumed_shape_contract_v1",
        "shape_checks": shape_checks,
        "typed_values": {
            "section1_n_run_rows": int(section1_n_run_rows) if section1_n_run_rows_ok else None,
            "section1_required_key_missing_by_run_len": len(section1_missing) if section1_missing_ok else None,
            "section2_required_entrypoints_parametric_hard_check_pass": section2_parametric,
            "routeb_cell1_routeb_informative": routeb_cell1,
            "routeb_cell4_routeb_informative": routeb_cell4,
            "routeb_local_window_stability_pass": stability_routeb,
            "meta_cross_branch_transition_hard_check_pass": meta_transition,
            "confidence_computed_pair_count": confidence_pair_count,
            "context_status": context_status,
            "context_computed_cell_count": context_cell_count,
        },
        "shape_contract_note": (
            "Consumed-key paths are fail-closed on container and primitive types; coercion-compatible drift is not allowed."
        ),
    }


def build_report(
    *,
    section1_inventory_payload: Mapping[str, Any],
    section2_runner_audit_payload: Mapping[str, Any],
    routeb_evaluability_payload: Mapping[str, Any],
    routeb_window_stability_payload: Mapping[str, Any],
    meta_synthesis_payload: Mapping[str, Any],
    confidence_payload: Mapping[str, Any],
    context_payload: Mapping[str, Any],
) -> dict[str, Any]:
    consumed_shape_contract = _build_consumed_shape_contract(
        section1_inventory_payload=section1_inventory_payload,
        section2_runner_audit_payload=section2_runner_audit_payload,
        routeb_evaluability_payload=routeb_evaluability_payload,
        routeb_window_stability_payload=routeb_window_stability_payload,
        meta_synthesis_payload=meta_synthesis_payload,
        confidence_payload=confidence_payload,
        context_payload=context_payload,
    )
    typed = consumed_shape_contract["typed_values"]
    consumed_shape_ok = bool((consumed_shape_contract.get("shape_checks") or {}).get("all_pass"))

    section1_ok = bool(
        _schema_ok(section1_inventory_payload, "telemetry_key_inventory_v1")
        and _is_int(typed.get("section1_n_run_rows"))
        and int(typed["section1_n_run_rows"]) > 0
        and _is_int(typed.get("section1_required_key_missing_by_run_len"))
        and int(typed["section1_required_key_missing_by_run_len"]) == 0
    )
    section6_ok = bool(
        _schema_ok(section2_runner_audit_payload, "v21_section2_runner_audit_v1")
        and typed.get("section2_required_entrypoints_parametric_hard_check_pass") is True
    )
    routeb_eval_ok = bool(
        _schema_ok(routeb_evaluability_payload, "v20_dt_collapse_routeb_evaluability_report_v1")
        and typed.get("routeb_cell1_routeb_informative") is True
        and typed.get("routeb_cell4_routeb_informative") is True
    )
    routeb_stab_ok = bool(
        _schema_ok(routeb_window_stability_payload, "v20_dt_collapse_routeb_window_stability_v1")
        and typed.get("routeb_local_window_stability_pass") is True
    )
    meta_ok = bool(
        _schema_ok(meta_synthesis_payload, "v20_dt_collapse_meta_synthesis_v1")
        and typed.get("meta_cross_branch_transition_hard_check_pass") is True
    )
    confidence_ok = bool(
        _schema_ok(confidence_payload, "v20_dt_collapse_confidence_layer_v1")
        and _is_int(typed.get("confidence_computed_pair_count"))
        and int(typed["confidence_computed_pair_count"]) >= 2
    )
    context_ok = bool(
        _schema_any(context_payload, CONTEXT_SCHEMA_ID_ALLOWED)
        and typed.get("context_status") == "computed"
        and _is_int(typed.get("context_computed_cell_count"))
        and int(typed["context_computed_cell_count"]) >= 2
    )

    hard_checks = {
        "consumed_shape_contract_hard_check_pass": consumed_shape_ok,
        "section1_consumer_on_v21_packet_hard_check_pass": section1_ok,
        "section6_entrypoint_parametric_hard_check_pass": section6_ok,
        "section7_routeb_evaluability_hard_check_pass": routeb_eval_ok,
        "section7_routeb_window_stability_hard_check_pass": routeb_stab_ok,
        "section7_meta_synthesis_hard_check_pass": meta_ok,
        "section7_confidence_layer_hard_check_pass": confidence_ok,
        "section7_context_index_hard_check_pass": context_ok,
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
            "compatibility_only_not_promotion": True,
        },
        "local_allowances": {
            "context_schema_id_allowed": list(CONTEXT_SCHEMA_ID_ALLOWED),
            "allowance_scope": "section7_context_consumer_compat_only",
            "allowance_expansion_policy": "fail_closed_without_policy_bump",
        },
        "interpretation_scope": dict(INTERPRETATION_SCOPE),
        "consumed_shape_contract": consumed_shape_contract,
        "hard_checks": hard_checks,
        "summary": {
            "section1_inventory_n_run_rows": (
                int(typed["section1_n_run_rows"]) if _is_int(typed.get("section1_n_run_rows")) else None
            ),
            "section6_required_entrypoints_parametric": typed.get(
                "section2_required_entrypoints_parametric_hard_check_pass"
            ),
            "section7_computed_pair_count": (
                int(typed["confidence_computed_pair_count"])
                if _is_int(typed.get("confidence_computed_pair_count"))
                else None
            ),
            "section7_context_computed_cell_count": (
                int(typed["context_computed_cell_count"])
                if _is_int(typed.get("context_computed_cell_count"))
                else None
            ),
        },
    }


def _build_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    summary = payload.get("summary") or {}
    shape = (payload.get("consumed_shape_contract") or {}).get("shape_checks") or {}
    lines = [
        "# Paper-21 Section-7 Consumer Compatibility",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- interpretation_level: `{((payload.get('interpretation_scope') or {}).get('level'))}`",
        f"- interpretation_target: `{((payload.get('interpretation_scope') or {}).get('target'))}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Hard Checks",
    ]
    for key in sorted(hard.keys()):
        lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(["", "## Consumed Shape Contract"])
    if isinstance(shape, Mapping):
        for key in sorted(shape.keys()):
            lines.append(f"- {key}: `{shape.get(key)}`")
    lines.extend(
        [
            "",
            "## Summary",
            f"- section1_inventory_n_run_rows: `{summary.get('section1_inventory_n_run_rows')}`",
            f"- section7_computed_pair_count: `{summary.get('section7_computed_pair_count')}`",
            f"- section7_context_computed_cell_count: `{summary.get('section7_context_computed_cell_count')}`",
            "",
            "## Scope Guard",
            "- Compatibility/control-surface correctness only; no phenomenological-equivalence promotion.",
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
    p = sub.add_parser("build-report", help="Build Section-7 consumer compatibility report.")
    p.add_argument("--section1-inventory-report", type=Path, required=True)
    p.add_argument("--section2-runner-audit-report", type=Path, required=True)
    p.add_argument("--routeb-evaluability-report", type=Path, required=True)
    p.add_argument("--routeb-window-stability-report", type=Path, required=True)
    p.add_argument("--meta-synthesis-report", type=Path, required=True)
    p.add_argument("--confidence-report", type=Path, required=True)
    p.add_argument("--context-report", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    payload = build_report(
        section1_inventory_payload=_load_json(_resolve(args.section1_inventory_report, repo_root=repo_root)),
        section2_runner_audit_payload=_load_json(_resolve(args.section2_runner_audit_report, repo_root=repo_root)),
        routeb_evaluability_payload=_load_json(_resolve(args.routeb_evaluability_report, repo_root=repo_root)),
        routeb_window_stability_payload=_load_json(_resolve(args.routeb_window_stability_report, repo_root=repo_root)),
        meta_synthesis_payload=_load_json(_resolve(args.meta_synthesis_report, repo_root=repo_root)),
        confidence_payload=_load_json(_resolve(args.confidence_report, repo_root=repo_root)),
        context_payload=_load_json(_resolve(args.context_report, repo_root=repo_root)),
    )
    _write_json(out_dir / "reports" / "v21_section7_consumer_compatibility_v1.json", payload)
    _write_text(out_dir / "reports" / "v21_section7_consumer_compatibility_v1.md", _build_markdown(payload))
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
