#!/usr/bin/env python3
"""Paper-21 Section-1 compatibility contract artifact and gate report."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import v20_dt_collapse_context as dt_context
import v21_guardrails as guardrails

ROOT = Path(__file__).resolve().parents[2]

ROUTEB_SCHEMA_ID = "v20_dt_collapse_routeb_evaluability_report_v1"
STABILITY_SCHEMA_ID = "v20_dt_collapse_routeb_window_stability_v1"
META_SCHEMA_ID = "v20_dt_collapse_meta_synthesis_v1"
CONFIDENCE_SCHEMA_ID = "v20_dt_collapse_confidence_layer_v1"
HYPOTHESIS_SCHEMA_ID = "v20_dt_collapse_hypothesis_assessment_v1"
CONTEXT_WITNESS_SCHEMA_ID = "v21_dt_collapse_context_index_witness_v1"
CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID = "v21_cross_family_compare_opt_in_v1"
OUTPUT_ROOT_FAMILY_PREFIX_RE = re.compile(r"^v(?P<num>\d+)-")
OUTPUT_SESSION_DIR_RE = re.compile(r"^S\d+$")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _require_schema(payload: Mapping[str, Any], *, expected: str, label: str) -> None:
    observed = str(payload.get("schema_id") or "")
    if observed != expected:
        raise ValueError(f"{label}: unexpected schema_id={observed!r}; expected={expected!r}")


def _infer_sim_family_from_path(path: Path) -> str | None:
    parts = list(path.as_posix().split("/"))
    for idx, token in enumerate(parts):
        if token != "outputs":
            continue
        next_idx = idx + 1
        if next_idx >= len(parts):
            return None
        root_token = parts[next_idx]
        if OUTPUT_SESSION_DIR_RE.fullmatch(root_token):
            next_idx += 1
            if next_idx >= len(parts):
                return None
            root_token = parts[next_idx]
        match = OUTPUT_ROOT_FAMILY_PREFIX_RE.match(root_token)
        if match is None:
            return None
        return f"v{int(match.group('num'))}"
    return None


def _cross_family_compare_projection(
    *,
    campaign_sim_family: str,
    reference_rows: list[dict[str, str]],
    allow_cross_family_compare: bool,
    cross_family_compare_policy_id: str | None,
) -> dict[str, Any]:
    if allow_cross_family_compare:
        if cross_family_compare_policy_id != CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID:
            raise ValueError(
                "failed_cross_family_compare_policy_invalid: "
                f"--cross-family-compare-policy-id must equal {CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID!r} "
                "when --allow-cross-family-compare is set."
            )
    elif cross_family_compare_policy_id is not None:
        raise ValueError(
            "failed_cross_family_compare_policy_invalid: --cross-family-compare-policy-id was provided without "
            "--allow-cross-family-compare."
        )

    cross_family_rows = [
        row
        for row in reference_rows
        if row.get("inferred_sim_family") is not None and row["inferred_sim_family"] != campaign_sim_family
    ]
    cross_family_detected = len(cross_family_rows) > 0
    opt_in_effective = (
        bool(allow_cross_family_compare)
        and cross_family_compare_policy_id == CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID
    )
    if cross_family_detected and not opt_in_effective:
        raise ValueError(
            "failed_cross_family_compare_blocked: cross-family compare is blocked by default; "
            f"campaign_sim_family={campaign_sim_family!r}, "
            f"reference_families={sorted({row['inferred_sim_family'] for row in cross_family_rows})!r}. "
            "Set --allow-cross-family-compare and provide "
            f"--cross-family-compare-policy-id {CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID!r} to opt in."
        )

    return {
        "campaign_sim_family": campaign_sim_family,
        "reference_rows": reference_rows,
        "reference_family_set": sorted(
            {
                str(row["inferred_sim_family"])
                for row in reference_rows
                if row.get("inferred_sim_family") is not None
            }
        ),
        "cross_family_rows": cross_family_rows,
        "cross_family_detected": cross_family_detected,
        "allow_cross_family_compare_requested": bool(allow_cross_family_compare),
        "cross_family_compare_policy_id": cross_family_compare_policy_id,
        "required_opt_in_policy_id": CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID,
        "cross_family_opt_in_effective": bool(opt_in_effective),
    }


def _contract_payload() -> dict[str, Any]:
    return {
        "schema_id": "v21_explore_compatibility_contract_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": {
            "lane": "explore_only",
            "sim_family": "v21",
            "compatibility_target": "paper20_consumer_layer",
            "claim_lane_mutation_allowed": False,
        },
        "contract_policy_id": "v21_explore_compat_contract_v1",
        "required_stage_surfaces": list(guardrails.V21_REQUIRED_STAGE_SURFACES),
        "required_run_summary_keys_types": dict(guardrails.V21_REQUIRED_RUN_SUMMARY_TYPES),
        "required_semantic_provenance": {
            key: list(values) for key, values in guardrails.V21_REQUIRED_SEMANTIC_PROVENANCE.items()
        },
        "field_name_policy": {
            "exact_name_pinned_fields": sorted(guardrails.V21_REQUIRED_RUN_SUMMARY_TYPES.keys()),
            "alias_allowed_fields": [],
            "alias_policy_note": (
                "Wave-1 is fail-closed on consumer fields: required keys are exact-name pinned unless explicitly "
                "versioned in a future contract revision."
            ),
        },
        "hook_telemetry_semantics": {
            "dt_authoritative_source_stage": "post_core_pre_closure",
            "dt_source_kind_allowed": ["hook_stream", "hook_stream_from_run_log"],
            "hook_stream_contract_note": "dt-collapse consumers must read authoritative hook stream semantics.",
        },
        "range_policy": {
            "numeric_range_contract_fields": [],
            "note": "No global numeric range gate in Section-1; ranges are only gated where explicitly contractual.",
        },
        "known_non_goals": [
            "no_level_c_promotion",
            "no_claim_lane_widening",
            "no_threshold_bundle_widening",
            "no_calibration_bundle_widening",
        ],
        "cross_family_compare_policy": {
            "default_allow_cross_family_compare": False,
            "opt_in_required": True,
            "required_opt_in_policy_id": CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID,
            "scope_note": (
                "Cross-family compare remains blocked by default; opt-in is explicit and policy-id pinned."
            ),
        },
        "contract_exceptions": [],
        "compatibility_gate_note": (
            "Section-1 gate validates stage/key/type/shape compatibility and consumer readability; "
            "it does not certify phenomenological equivalence to v19."
        ),
    }


def _build_contract_markdown(payload: Mapping[str, Any]) -> str:
    lines = [
        "# Paper-21 Section-1 Explore Compatibility Contract",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- contract_policy_id: `{payload.get('contract_policy_id')}`",
        "",
        "## Required Stage Surfaces",
    ]
    for stage in payload.get("required_stage_surfaces") or []:
        lines.append(f"- `{stage}`")
    lines.extend(["", "## Required run_summary keys/types"])
    key_types = payload.get("required_run_summary_keys_types") or {}
    if isinstance(key_types, Mapping):
        for key in sorted(key_types.keys()):
            lines.append(f"- `{key}`: `{key_types.get(key)}`")
    lines.extend(
        [
            "",
            "## Alias Policy",
            "- Wave-1 fields are exact-name pinned on consumer-required keys.",
            "- No alias exceptions are declared in this contract revision.",
            "",
            "## Cross-Family Compare Policy",
            "- blocked by default; explicit opt-in is required when reference artifacts are from another family.",
            f"- required opt-in policy id: `{CROSS_FAMILY_COMPARE_OPT_IN_POLICY_ID}`",
            "",
            "## Scope Guard",
            "- Contract validates compatibility/readability, not phenomenological equivalence to v19.",
        ]
    )
    return "\n".join(lines)


def emit_contract(*, out_dir: Path) -> dict[str, Any]:
    payload = _contract_payload()
    out_json = out_dir / "reports" / "v21_explore_compatibility_contract_v1.json"
    out_md = out_dir / "reports" / "v21_explore_compatibility_contract_v1.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    out_md.write_text(_build_contract_markdown(payload), encoding="utf-8")
    return {"json_out": str(out_json), "md_out": str(out_md)}


def _validate_routeb_shapes(routeb_payload: Mapping[str, Any]) -> dict[str, Any]:
    windows = routeb_payload.get("windows")
    if not isinstance(windows, list):
        raise ValueError("routeb report missing windows list")
    pairs = routeb_payload.get("pair_evaluations")
    if not isinstance(pairs, list):
        raise ValueError("routeb report missing pair_evaluations list")
    required_window_ids = {
        "cell1_dip_500_600",
        "cell1_control_300_400",
        "cell1_shift_600_700",
        "cell4_dip_400_500",
        "cell4_control_250_350",
        "cell4_shift_500_600",
    }
    observed_ids = {str(w.get("window_id") or "") for w in windows if isinstance(w, Mapping)}
    missing_window_ids = sorted(required_window_ids - observed_ids)
    source_kind_ok = all(
        str((w or {}).get("source_kind") or "") in {"hook_stream", "hook_stream_from_run_log"}
        for w in windows
        if isinstance(w, Mapping)
    )
    informative_pair_count = sum(
        1 for row in pairs if isinstance(row, Mapping) and bool(row.get("informative_axis"))
    )
    return {
        "window_count": len(windows),
        "pair_count": len(pairs),
        "missing_window_ids": missing_window_ids,
        "all_window_source_kind_hook_stream_compatible": source_kind_ok,
        "informative_pair_count": informative_pair_count,
    }


def _validate_stability_shapes(stability_payload: Mapping[str, Any]) -> dict[str, Any]:
    rows = stability_payload.get("rows")
    if not isinstance(rows, list):
        raise ValueError("stability report missing rows list")
    has_types = all(
        isinstance(row, Mapping)
        and isinstance(row.get("cell"), str)
        and isinstance(row.get("family"), str)
        and isinstance(row.get("offset_steps"), int)
        and isinstance(row.get("dt_ratio"), (int, float))
        and not isinstance(row.get("dt_ratio"), bool)
        for row in rows
    )
    source_kinds_ok = all(
        isinstance(row, Mapping) and str(row.get("source_kind") or "") in {"hook_stream", "hook_stream_from_run_log"}
        for row in rows
    )
    return {
        "row_count": len(rows),
        "required_row_shape_hard_check_pass": has_types,
        "all_row_source_kind_hook_stream_compatible": source_kinds_ok,
    }


def run_gate(
    *,
    hook_stream_paths: list[Path],
    routeb_report_path: Path,
    stability_report_path: Path,
    meta_report_path: Path | None,
    confidence_report_path: Path | None,
    hypothesis_report_path: Path | None,
    context_witness_report_path: Path | None,
    allow_cross_family_compare: bool = False,
    cross_family_compare_policy_id: str | None = None,
) -> dict[str, Any]:
    if not hook_stream_paths:
        raise ValueError("At least one --hook-stream path is required")

    packets: list[dict[str, Any]] = []
    for hook_path in hook_stream_paths:
        last_stage_rows = guardrails.parse_last_stage_rows_from_jsonl(hook_path)
        guardrails.assert_required_stage_surfaces(last_stage_rows)
        run_summary = last_stage_rows.get("run_summary")
        if not isinstance(run_summary, Mapping):
            raise ValueError(f"run_summary stage is missing or invalid for {hook_path}")
        guardrails.assert_required_run_summary_keys_types(run_summary)
        guardrails.assert_v21_identity_tuple(run_summary)
        guardrails.assert_v21_semantic_provenance(run_summary)
        projection = guardrails.build_contract_projection(last_stage_rows)
        guardrails.assert_schema_drift_compatible(projection=projection)
        packets.append(
            {
                "hook_stream_path": str(hook_path),
                "hook_stream_hash_sha256": f"sha256:{_sha256_path(hook_path)}",
                "sim_family": str(run_summary.get("sim_family") or ""),
                "sim_script": str(run_summary.get("sim_script") or ""),
                "spark_semantics": str(run_summary.get("spark_semantics") or ""),
                "split_semantics": str(run_summary.get("split_semantics") or ""),
                "required_stage_surfaces_present": True,
                "required_run_summary_keys_types_pass": True,
                "schema_projection": projection,
            }
        )

    campaign_family_set = sorted({str(packet.get("sim_family") or "") for packet in packets if packet.get("sim_family")})
    if campaign_family_set != ["v21"]:
        raise ValueError(
            f"failed_campaign_family_mismatch: expected only ['v21'] campaign family, observed={campaign_family_set!r}"
        )
    campaign_sim_family = "v21"

    reference_path_rows = [
        {
            "label": "routeb_evaluability_report_path",
            "path": str(routeb_report_path),
            "inferred_sim_family": _infer_sim_family_from_path(routeb_report_path),
        },
        {
            "label": "routeb_window_stability_report_path",
            "path": str(stability_report_path),
            "inferred_sim_family": _infer_sim_family_from_path(stability_report_path),
        },
    ]
    if meta_report_path is not None:
        reference_path_rows.append(
            {
                "label": "meta_synthesis_report_path",
                "path": str(meta_report_path),
                "inferred_sim_family": _infer_sim_family_from_path(meta_report_path),
            }
        )
    if confidence_report_path is not None:
        reference_path_rows.append(
            {
                "label": "confidence_report_path",
                "path": str(confidence_report_path),
                "inferred_sim_family": _infer_sim_family_from_path(confidence_report_path),
            }
        )
    if hypothesis_report_path is not None:
        reference_path_rows.append(
            {
                "label": "hypothesis_report_path",
                "path": str(hypothesis_report_path),
                "inferred_sim_family": _infer_sim_family_from_path(hypothesis_report_path),
            }
        )
    if context_witness_report_path is not None:
        reference_path_rows.append(
            {
                "label": "context_witness_report_path",
                "path": str(context_witness_report_path),
                "inferred_sim_family": _infer_sim_family_from_path(context_witness_report_path),
            }
        )
    cross_family_compare = _cross_family_compare_projection(
        campaign_sim_family=campaign_sim_family,
        reference_rows=reference_path_rows,
        allow_cross_family_compare=allow_cross_family_compare,
        cross_family_compare_policy_id=cross_family_compare_policy_id,
    )

    routeb_payload = _load_json(routeb_report_path)
    _require_schema(routeb_payload, expected=ROUTEB_SCHEMA_ID, label="routeb_evaluability")
    stability_payload = _load_json(stability_report_path)
    _require_schema(stability_payload, expected=STABILITY_SCHEMA_ID, label="routeb_window_stability")
    routeb_shape = _validate_routeb_shapes(routeb_payload)
    stability_shape = _validate_stability_shapes(stability_payload)

    meta_payload: dict[str, Any] | None = None
    if meta_report_path is not None:
        meta_payload = _load_json(meta_report_path)
        _require_schema(meta_payload, expected=META_SCHEMA_ID, label="meta_synthesis")

    confidence_payload: dict[str, Any] | None = None
    if confidence_report_path is not None:
        confidence_payload = _load_json(confidence_report_path)
        _require_schema(confidence_payload, expected=CONFIDENCE_SCHEMA_ID, label="confidence_layer")

    hypothesis_payload: dict[str, Any] | None = None
    if hypothesis_report_path is not None:
        hypothesis_payload = _load_json(hypothesis_report_path)
        _require_schema(hypothesis_payload, expected=HYPOTHESIS_SCHEMA_ID, label="hypothesis_assessment")

    context_projection: dict[str, Any] | None = None
    if meta_payload is not None and confidence_payload is not None:
        by_cell, summary, _inputs = dt_context.build_context_index(
            meta_synthesis_payload=meta_payload,
            meta_synthesis_path=meta_report_path,
            confidence_layer_payload=confidence_payload,
            confidence_layer_path=confidence_report_path,
            hypothesis_payload=hypothesis_payload,
            hypothesis_path=hypothesis_report_path,
        )
        context_projection = {
            "computed_cell_count": int(summary.get("computed_cell_count") or 0),
            "total_cell_count": int(summary.get("total_cell_count") or 0),
            "routeb_informative_cells": list(summary.get("routeb_informative_cells") or []),
            "cells_with_indeterminate_confidence": list(summary.get("cells_with_indeterminate_confidence") or []),
            "cell_keys": sorted(by_cell.keys()),
        }

    context_witness_shape: dict[str, Any] | None = None
    if context_witness_report_path is not None:
        witness = _load_json(context_witness_report_path)
        _require_schema(witness, expected=CONTEXT_WITNESS_SCHEMA_ID, label="context_witness")
        context_witness_shape = {
            "computed_rows_present_hard_check_pass": bool(
                ((witness.get("section11_checks") or {}).get("computed_rows_present_hard_check_pass"))
            ),
            "computed_cell_count": int(((witness.get("summary") or {}).get("computed_cell_count") or 0)),
            "total_cell_count": int(((witness.get("summary") or {}).get("total_cell_count") or 0)),
        }

    hard_checks = {
        "packet_count_nonzero_hard_check_pass": len(packets) > 0,
        "all_packet_stage_key_type_checks_pass_hard_check_pass": all(
            bool(packet.get("required_run_summary_keys_types_pass")) for packet in packets
        ),
        "all_packets_identity_distinct_v21_hard_check_pass": all(
            str(packet.get("sim_family") or "") == "v21" for packet in packets
        ),
        "routeb_windows_complete_hard_check_pass": routeb_shape["missing_window_ids"] == [],
        "routeb_shape_hard_check_pass": routeb_shape["window_count"] == 6 and routeb_shape["pair_count"] == 4,
        "stability_shape_hard_check_pass": bool(stability_shape["required_row_shape_hard_check_pass"]),
        "hook_stream_compatible_source_kind_hard_check_pass": bool(
            routeb_shape["all_window_source_kind_hook_stream_compatible"]
            and stability_shape["all_row_source_kind_hook_stream_compatible"]
        ),
        "consumer_context_projection_present_hard_check_pass": (
            context_projection is not None and int(context_projection["computed_cell_count"]) > 0
        ),
        "cross_family_compare_policy_hard_check_pass": bool(
            not cross_family_compare["cross_family_detected"] or cross_family_compare["cross_family_opt_in_effective"]
        ),
    }
    if context_witness_shape is not None:
        hard_checks["context_witness_computed_rows_hard_check_pass"] = bool(
            context_witness_shape["computed_rows_present_hard_check_pass"]
        )
    hard_checks["all_pass"] = all(bool(v) for v in hard_checks.values())

    payload: dict[str, Any] = {
        "schema_id": "v21_explore_compatibility_gate_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "gate_policy_id": "v21_explore_compatibility_gate_v1",
        "intent": (
            "Section-1 compatibility gate over proven v21 packet/report surfaces; "
            "validates contract compatibility and consumer readability only."
        ),
        "scope_guard": "Compatibility/control-surface correctness only; not phenomenological equivalence to v19.",
        "inputs": {
            "hook_stream_paths": [str(p) for p in hook_stream_paths],
            "routeb_evaluability_report_path": str(routeb_report_path),
            "routeb_window_stability_report_path": str(stability_report_path),
            "meta_synthesis_report_path": str(meta_report_path) if meta_report_path is not None else None,
            "confidence_report_path": str(confidence_report_path) if confidence_report_path is not None else None,
            "hypothesis_report_path": str(hypothesis_report_path) if hypothesis_report_path is not None else None,
            "context_witness_report_path": (
                str(context_witness_report_path) if context_witness_report_path is not None else None
            ),
            "allow_cross_family_compare": bool(allow_cross_family_compare),
            "cross_family_compare_policy_id": cross_family_compare_policy_id,
        },
        "packet_contract_checks": packets,
        "cross_family_compare": cross_family_compare,
        "routeb_shape_checks": routeb_shape,
        "window_stability_shape_checks": stability_shape,
        "consumer_context_projection": context_projection,
        "context_witness_shape": context_witness_shape,
        "hard_checks": hard_checks,
    }
    return payload


def _build_gate_markdown(payload: Mapping[str, Any]) -> str:
    hard = payload.get("hard_checks") or {}
    cross = payload.get("cross_family_compare") or {}
    lines = [
        "# Paper-21 Section-1 compatibility gate",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- all_pass: `{hard.get('all_pass')}`",
        "",
        "## Hard Checks",
    ]
    if isinstance(hard, Mapping):
        for key in sorted(hard.keys()):
            lines.append(f"- {key}: `{hard.get(key)}`")
    lines.extend(
        [
            "",
            "## Cross-Family Compare",
            f"- campaign_sim_family: `{cross.get('campaign_sim_family')}`",
            f"- cross_family_detected: `{cross.get('cross_family_detected')}`",
            f"- cross_family_opt_in_effective: `{cross.get('cross_family_opt_in_effective')}`",
            f"- required_opt_in_policy_id: `{cross.get('required_opt_in_policy_id')}`",
        ]
    )
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Compatibility/control-surface correctness only; not phenomenological equivalence to v19.",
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
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("emit-contract", help="Emit Section-1 compatibility contract artifact.")
    c.add_argument("--repo-root", type=Path, default=ROOT)
    c.add_argument("--out-dir", type=Path, required=True)

    g = sub.add_parser("run-gate", help="Run Section-1 compatibility gate over packet/report surfaces.")
    g.add_argument("--repo-root", type=Path, default=ROOT)
    g.add_argument("--hook-stream", type=Path, action="append", required=True)
    g.add_argument("--routeb-evaluability-report", type=Path, required=True)
    g.add_argument("--routeb-window-stability-report", type=Path, required=True)
    g.add_argument("--meta-synthesis-report", type=Path, default=None)
    g.add_argument("--confidence-report", type=Path, default=None)
    g.add_argument("--hypothesis-report", type=Path, default=None)
    g.add_argument("--context-witness-report", type=Path, default=None)
    g.add_argument("--allow-cross-family-compare", action="store_true")
    g.add_argument("--cross-family-compare-policy-id", type=str, default=None)
    g.add_argument("--out-dir", type=Path, required=True)
    return p.parse_args()


def main() -> int:
    args = _parse_args()
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    if args.cmd == "emit-contract":
        emitted = emit_contract(out_dir=out_dir)
        print(json.dumps({"status": "ok", "artifact": "v21_explore_compatibility_contract_v1", **emitted}, sort_keys=True))
        return 0

    if args.cmd == "run-gate":
        payload = run_gate(
            hook_stream_paths=[_resolve(path, repo_root=repo_root) for path in args.hook_stream],
            routeb_report_path=_resolve(args.routeb_evaluability_report, repo_root=repo_root),
            stability_report_path=_resolve(args.routeb_window_stability_report, repo_root=repo_root),
            meta_report_path=(
                _resolve(args.meta_synthesis_report, repo_root=repo_root)
                if args.meta_synthesis_report is not None
                else None
            ),
            confidence_report_path=(
                _resolve(args.confidence_report, repo_root=repo_root) if args.confidence_report is not None else None
            ),
            hypothesis_report_path=(
                _resolve(args.hypothesis_report, repo_root=repo_root) if args.hypothesis_report is not None else None
            ),
            context_witness_report_path=(
                _resolve(args.context_witness_report, repo_root=repo_root)
                if args.context_witness_report is not None
                else None
            ),
            allow_cross_family_compare=bool(args.allow_cross_family_compare),
            cross_family_compare_policy_id=(
                str(args.cross_family_compare_policy_id) if args.cross_family_compare_policy_id is not None else None
            ),
        )
        out_json = out_dir / "reports" / "v21_explore_compatibility_gate_v1.json"
        out_md = out_dir / "reports" / "v21_explore_compatibility_gate_v1.md"
        _write_json(out_json, payload)
        _write_text(out_md, _build_gate_markdown(payload))
        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifact": "v21_explore_compatibility_gate_v1",
                    "json_out": str(out_json),
                    "md_out": str(out_md),
                },
                sort_keys=True,
            )
        )
        return 0

    raise ValueError(f"Unsupported command: {args.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
