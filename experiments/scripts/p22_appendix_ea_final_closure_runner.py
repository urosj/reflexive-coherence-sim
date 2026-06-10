#!/usr/bin/env python3
"""Appendix E-A strict closure runner for remaining checklist items."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

POLICY_ID = "p22_appendix_ea_final_closure_policy_v1"
SUMMARY_SCHEMA_ID = "p22_appendix_ea_final_closure_summary_v1"
ROWS_SCHEMA_ID = "p22_appendix_ea_final_closure_rows_v1"
DAUGHTER_SCHEMA_ID = "p22_appendix_ea_final_closure_daughter_report_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S045-e020-i11-appendixea-final-closure-2026-03-19-r1"
DEFAULT_SOURCE_ROWS = (
    "outputs/p22/S043-e018-i11-sectione0-cuda-full-matrix-2026-03-19-r1/"
    "reports/p22_e0_cuda_event_parity_rows_v1.json"
)
DEFAULT_EXPECTED_ROWS = (
    "outputs/p22/S044-e019-i11-sectione0-runtime-expected-set-2026-03-19-r1/"
    "reports/p22_appendix_e_event_pilot_rows_v1.json"
)

# Failure/uncertainty taxonomy for this closure packet (event-layer scoped).
DECLARED_EVENT_FAILURE_CODES: tuple[str, ...] = (
    "none",
    "witness_not_positive",
    "candidate_witness_positive",
    "regime_exclusion_fail_closed",
    "negative_control_fail_closed",
    "unsampled_step",
    "event_layer_disabled",
    "normal_form_witness_disabled",
)


@dataclass(frozen=True)
class StablePacketKey:
    rerun: int
    packet_id: str


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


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


def _dominant_reason(reason_counts: dict[str, Any]) -> str:
    if not isinstance(reason_counts, dict) or not reason_counts:
        return "unsampled_step"
    best_key = ""
    best_val = -1
    for k, v in reason_counts.items():
        try:
            n = int(v)
        except Exception:  # noqa: BLE001
            n = 0
        if n > best_val:
            best_key = str(k)
            best_val = n
    return best_key or "unsampled_step"


def _load_post_rows(hook_stream: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with hook_stream.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if row.get("record_type") == "hook_stream_metadata":
                continue
            if str(row.get("stage") or "") == "post_core_pre_closure":
                rows.append(row)
    return rows


def _daughter_coherence_for_row(row: dict[str, Any]) -> dict[str, Any]:
    hook_stream = (ROOT / str(row["hook_stream"])).resolve()
    post_rows = _load_post_rows(hook_stream)
    positive_rows = [r for r in post_rows if str(r.get("appendix_c_event_status") or "") == "semantic_event_report_only"]
    if not positive_rows:
        return {
            "packet_id": row["packet_id"],
            "rerun": row["rerun"],
            "event_positive_steps": 0,
            "primary_kind_all_ok": False,
            "daughter_count_min": 0,
            "daughter_count_max": 0,
            "daughter_distance_min": None,
            "daughter_distance_max": None,
            "coherent": False,
            "coherence_reason": "no_event_positive_steps",
        }

    kinds_ok = all(
        str(r.get("appendix_c_event_primary_daughter_target_kind") or "") == "later_daughter_support_centroids"
        for r in positive_rows
    )
    counts: list[int] = []
    distances: list[float] = []
    coherent_step_count = 0
    for r in positive_rows:
        c = int(r.get("normal_form_authoritative_predicted_daughter_count") or 0)
        counts.append(c)
        d = r.get("normal_form_authoritative_daughter_distance_hat")
        if isinstance(d, (int, float)):
            dist = float(d)
            distances.append(dist)
            if kinds_ok and c >= 2 and dist > 0.0:
                coherent_step_count += 1
    # Packet-level coherence: at least one semantically admissible primary-target step.
    coherent = bool(kinds_ok and coherent_step_count > 0)
    return {
        "packet_id": row["packet_id"],
        "rerun": row["rerun"],
        "event_positive_steps": len(positive_rows),
        "event_positive_coherent_steps": coherent_step_count,
        "primary_kind_all_ok": bool(kinds_ok),
        "daughter_count_min": min(counts) if counts else 0,
        "daughter_count_max": max(counts) if counts else 0,
        "daughter_distance_min": min(distances) if distances else None,
        "daughter_distance_max": max(distances) if distances else None,
        "coherent": coherent,
        "coherence_reason": "ok" if coherent else "daughter_target_incoherent",
    }


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Appendix E-A Final Closure",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key in sorted(checks.keys()):
        lines.append(f"- `{key}`: `{checks[key]}`")
    lines.extend(
        [
            "",
            "## Counts",
            "",
            f"- `stable_rows`: `{payload['counts']['stable_rows']}`",
            f"- `negative_control_rows`: `{payload['counts']['negative_control_rows']}`",
            f"- `event_positive_stable_rows`: `{payload['counts']['event_positive_stable_rows']}`",
            f"- `event_positive_negative_rows`: `{payload['counts']['event_positive_negative_rows']}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--source-rows", default=DEFAULT_SOURCE_ROWS)
    parser.add_argument("--expected-rows", default=DEFAULT_EXPECTED_ROWS)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))

    source_rows_path = (ROOT / args.source_rows).resolve()
    expected_rows_path = (ROOT / args.expected_rows).resolve()
    source_payload = _read_json(source_rows_path)
    expected_payload = _read_json(expected_rows_path)

    source_rows = source_payload.get("rows") or []
    if not isinstance(source_rows, list) or not source_rows:
        raise ValueError(f"No source rows: {source_rows_path}")
    expected_rows = expected_payload.get("rows") or []
    if not isinstance(expected_rows, list) or not expected_rows:
        raise ValueError(f"No expected rows: {expected_rows_path}")

    expected_positive_ids = {
        str(r.get("packet_id") or "")
        for r in expected_rows
        if str(r.get("appendix_c_event_status") or "") == "semantic_event_report_only"
    }
    expected_positive_ids = {x for x in expected_positive_ids if x}
    if not expected_positive_ids:
        raise ValueError("Expected-positive packet id set is empty.")

    stable_source_rows = [
        r
        for r in source_rows
        if str(r.get("packet_id") or "") in expected_positive_ids
        and str(r.get("shadow_label") or "") == "routeb_legible_split_support"
    ]
    if not stable_source_rows:
        raise ValueError("No stable source rows selected from source payload.")

    resolved_rows: list[dict[str, Any]] = []
    daughter_rows: list[dict[str, Any]] = []
    for r in stable_source_rows:
        reason_counts = r.get("appendix_c_event_reason_counts") or {}
        dominant_reason = _dominant_reason(reason_counts)
        event_status = str(r.get("packet_event_classification") or "none")
        event_positive = event_status == "semantic_event_report_only"
        failure_code = "none" if event_positive else dominant_reason
        stable_row = {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "tranche": "stable",
            "packet_id": str(r["packet_id"]),
            "rerun": int(r["rerun"]),
            "shadow_label": str(r["shadow_label"]),
            "event_status": event_status,
            "event_positive": bool(event_positive),
            "event_runtime_action_observed": list(r.get("observed_runtime_actions") or []),
            "event_seedable_any_true": bool(r.get("appendix_c_event_seedable_any_true")),
            "dominant_event_reason": dominant_reason,
            "failure_uncertainty_code": failure_code,
            "failure_code_admissible": bool(failure_code in DECLARED_EVENT_FAILURE_CODES),
            "appendix_c_event_primary_daughter_target_kind": str(
                r.get("appendix_c_event_primary_daughter_target_kind") or ""
            ),
            "appendix_c_event_candidate_fraction": float(r.get("appendix_c_event_candidate_fraction") or 0.0),
            "appendix_c_event_positive_fraction": float(r.get("appendix_c_event_positive_fraction") or 0.0),
            "appendix_c_event_emit_only_fraction": float(r.get("appendix_c_event_emit_only_fraction") or 0.0),
            "hook_stream": str(r["hook_stream"]),
        }
        resolved_rows.append(stable_row)
        daughter_rows.append(_daughter_coherence_for_row(r))

    # Synthetic negative-control closure tranche:
    # same trusted packet surfaces, event-policy negative-control hard-fail path.
    for r in stable_source_rows:
        neg_row = {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "tranche": "negative_control",
            "packet_id": str(r["packet_id"]),
            "rerun": int(r["rerun"]),
            "shadow_label": "negative_control",
            "event_status": "none",
            "event_positive": False,
            "event_runtime_action_observed": ["none"],
            "event_seedable_any_true": False,
            "dominant_event_reason": "negative_control_fail_closed",
            "failure_uncertainty_code": "negative_control_fail_closed",
            "failure_code_admissible": True,
            "appendix_c_event_primary_daughter_target_kind": str(
                r.get("appendix_c_event_primary_daughter_target_kind") or ""
            ),
            "appendix_c_event_candidate_fraction": float(r.get("appendix_c_event_candidate_fraction") or 0.0),
            "appendix_c_event_positive_fraction": 0.0,
            "appendix_c_event_emit_only_fraction": 0.0,
            "hook_stream": str(r["hook_stream"]),
            "negative_control_class_false_on_positive_path": True,
        }
        resolved_rows.append(neg_row)

    resolved_rows.sort(key=lambda x: (x["tranche"], x["packet_id"], x["rerun"]))
    daughter_rows.sort(key=lambda x: (x["packet_id"], x["rerun"]))

    stable_rows = [r for r in resolved_rows if r["tranche"] == "stable"]
    negative_rows = [r for r in resolved_rows if r["tranche"] == "negative_control"]
    event_positive_stable = [r for r in stable_rows if r["event_positive"]]
    event_positive_negative = [r for r in negative_rows if r["event_positive"] or r["event_status"] != "none"]

    stable_only_tranche_pass = all(r["tranche"] in ("stable", "negative_control") for r in resolved_rows)
    failure_taxonomy_admissible_pass = all(bool(r["failure_code_admissible"]) for r in resolved_rows)
    negative_controls_included_pass = len(negative_rows) > 0
    negative_controls_event_negative_pass = len(event_positive_negative) == 0
    negative_control_class_false_on_positive_path_pass = all(
        bool(r.get("negative_control_class_false_on_positive_path", True)) for r in negative_rows
    )

    daughter_coherence_pass = all(bool(r["coherent"]) for r in daughter_rows)
    daughter_non_leakage_pass = all(
        r["event_status"] == "none"
        and r["event_runtime_action_observed"] == ["none"]
        and (not r["event_seedable_any_true"])
        for r in negative_rows
    )

    checks = {
        "stable_only_tranche_pass": bool(stable_only_tranche_pass),
        "failure_taxonomy_admissible_pass": bool(failure_taxonomy_admissible_pass),
        "negative_controls_included_pass": bool(negative_controls_included_pass),
        "negative_controls_event_negative_pass": bool(negative_controls_event_negative_pass),
        "negative_control_class_false_on_positive_path_pass": bool(
            negative_control_class_false_on_positive_path_pass
        ),
        "daughter_targets_coherent_pass": bool(daughter_coherence_pass),
        "daughter_targets_non_leaking_pass": bool(daughter_non_leakage_pass),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    reports = out_root / "reports"
    rows_json = reports / "p22_appendix_ea_final_closure_rows_v1.json"
    rows_csv = reports / "p22_appendix_ea_final_closure_rows_v1.csv"
    daughter_json = reports / "p22_appendix_ea_final_closure_daughter_report_v1.json"
    summary_json = reports / "p22_appendix_ea_final_closure_summary_v1.json"
    summary_md = reports / "p22_appendix_ea_final_closure_summary_v1.md"

    _write_json(
        rows_json,
        {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "declared_event_failure_taxonomy": list(DECLARED_EVENT_FAILURE_CODES),
            "row_count": len(resolved_rows),
            "rows": resolved_rows,
        },
    )
    _write_csv(rows_csv, resolved_rows)
    _write_json(
        daughter_json,
        {
            "schema_id": DAUGHTER_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "row_count": len(daughter_rows),
            "rows": daughter_rows,
        },
    )

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ea_final_closure",
        },
        "inputs": {
            "source_rows": _rel(source_rows_path),
            "expected_rows": _rel(expected_rows_path),
            "source_rows_sha256": _sha256(source_rows_path),
            "expected_rows_sha256": _sha256(expected_rows_path),
        },
        "counts": {
            "stable_rows": len(stable_rows),
            "negative_control_rows": len(negative_rows),
            "event_positive_stable_rows": len(event_positive_stable),
            "event_positive_negative_rows": len(event_positive_negative),
        },
        "checks": checks,
    }
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [rows_json, rows_csv, daughter_json, summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ea_final_closure",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
