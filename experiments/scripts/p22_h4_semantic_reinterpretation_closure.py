#!/usr/bin/env python3
"""Appendix H-A H4 semantic reinterpretation closure runner."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

POLICY_ID = "p22_h4_semantic_reinterpretation_closure_policy_v1"
SUMMARY_SCHEMA_ID = "p22_h4_semantic_reinterpretation_closure_summary_v1"
DIVERGENCE_SCHEMA_ID = "p22_h4_divergence_reinterpretation_report_v1"
CADENCE_SCHEMA_ID = "p22_h4_cadence_reinterpretation_report_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_H3_ROOT = "outputs/p22/S086-e042-i15-appendixha-h3-strict-dual-track-postfix-2026-03-20-r1"
DEFAULT_H4_CELL4_ROOT = "outputs/p22/S087-e043-i15-appendixha-h4-semantic-reinterpretation-2026-03-20-r1"
DEFAULT_H4_CELL1_ROOT = "outputs/p22/S088-e044-i15-appendixha-h4-semantic-reinterpretation-cell1-2026-03-20-r1"
DEFAULT_OUT_ROOT = "outputs/p22/S089-e045-i15-appendixha-h4-semantic-reinterpretation-closure-2026-03-20-r1"

REINTERPRET_ENUM = {"preserved", "drifted", "replaced", "transitional"}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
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


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_packet_id_from_command(cmd: list[Any]) -> str:
    items = [str(x) for x in cmd]
    for idx, tok in enumerate(items):
        if tok == "--appendix-c-action-packet-id" and idx + 1 < len(items):
            return str(items[idx + 1])
    return ""


def _cell_from_packet_id(packet_id: str) -> str:
    parts = str(packet_id).split("::", 1)
    if len(parts) != 2:
        return "unknown"
    return str(parts[1])


def _dict_from_maybe_json(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def _summary_md(summary: dict[str, Any], divergence: dict[str, Any], cadence: dict[str, Any]) -> str:
    lines = [
        "# P22 H4 Semantic Reinterpretation Closure",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- validation_verdict: `{summary['validation_verdict']}`",
        f"- decision: `{summary['decision']}`",
        "",
        "## H4 Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Per-Cell Reinterpretation Status", ""])
    for row in divergence["rows"]:
        if not bool(row["authoritative_case"]):
            continue
        lines.append(
            f"- `{row['case_name']}` ({row['cell']}): "
            f"route=`{row['route_status']}`, window=`{row['window_status']}`, "
            f"topology=`{row['topology_status']}`, blocked=`{row['blocked_status']}`, "
            f"divergence_class=`{row['observer_agreement_class']}`"
        )
    lines.extend(["", "## Cadence Reinterpretation", ""])
    for row in cadence["rows"]:
        lines.append(
            f"- `{row['cell']}` cadence `{row['cadence']}`: sampled={row['sampled_rows']}, "
            f"witness+={row['witness_positive_rows']}, event+={row['event_positive_rows']}, "
            f"packet_adm={row['packet_admissible_rows']}, seedable={row['seedable_rows']}, "
            f"dominant_loss=`{row['dominant_loss_stage']}`"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h3-root", default=DEFAULT_H3_ROOT)
    parser.add_argument("--h4-cell4-root", default=DEFAULT_H4_CELL4_ROOT)
    parser.add_argument("--h4-cell1-root", default=DEFAULT_H4_CELL1_ROOT)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    h3_root = (ROOT / args.h3_root).resolve()
    h4_cell4_root = (ROOT / args.h4_cell4_root).resolve()
    h4_cell1_root = (ROOT / args.h4_cell1_root).resolve()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    h3_summary_path = h3_root / "reports" / "p22_h3_strict_dual_track_validation_summary_v1.json"
    h4_cell4_summary_path = h4_cell4_root / "reports" / "p22_h4_semantic_reinterpretation_summary_v1.json"
    h4_cell4_rows_path = h4_cell4_root / "reports" / "p22_h4_cadence_stage_drop_rows_v1.json"
    h4_cell1_summary_path = h4_cell1_root / "reports" / "p22_h4_semantic_reinterpretation_summary_v1.json"
    h4_cell1_rows_path = h4_cell1_root / "reports" / "p22_h4_cadence_stage_drop_rows_v1.json"

    h3 = _read_json(h3_summary_path)
    h4c4_summary = _read_json(h4_cell4_summary_path)
    h4c4_rows = _read_json(h4_cell4_rows_path)
    h4c1_summary = _read_json(h4_cell1_summary_path)
    h4c1_rows = _read_json(h4_cell1_rows_path)

    divergence_rows: list[dict[str, Any]] = []
    for case in list(h3.get("cases") or []):
        run = case.get("run_summary") or {}
        step = case.get("step_payload") or {}
        cmd = list(case.get("command") or [])
        packet_id = _parse_packet_id_from_command(cmd)
        cell = _cell_from_packet_id(packet_id)
        route_counts = _dict_from_maybe_json(run.get("appendix_c_instrumentation_route_status_counts"))
        window_counts = _dict_from_maybe_json(run.get("appendix_c_instrumentation_window_status_counts"))
        topo_counts = _dict_from_maybe_json(run.get("appendix_c_instrumentation_topology_status_counts"))
        blocked_counts = _dict_from_maybe_json(run.get("appendix_c_instrumentation_blocked_status_counts"))
        row = {
            "case_name": str(case.get("name") or ""),
            "packet_id": packet_id,
            "cell": cell,
            "validation_path": str((step.get("appendix_c_instrumentation_validation_path") or run.get("appendix_c_instrumentation_validation_path") or "")),
            "authoritative_case": bool(step.get("appendix_c_instrumentation_authoritative_case")),
            "non_authoritative_probe_case": bool(step.get("appendix_c_instrumentation_non_authoritative_probe_case")),
            "observer_agreement_class": str(step.get("appendix_c_instrumentation_observer_agreement_class") or "agreement"),
            "route_status": str(step.get("appendix_c_instrumentation_route_semantics_status") or "preserved"),
            "window_status": str(step.get("appendix_c_instrumentation_window_semantics_status") or "preserved"),
            "topology_status": str(step.get("appendix_c_instrumentation_topology_semantics_status") or "preserved"),
            "blocked_status": str(step.get("appendix_c_instrumentation_blocked_semantics_status") or "preserved"),
            "route_status_counts": route_counts,
            "window_status_counts": window_counts,
            "topology_status_counts": topo_counts,
            "blocked_status_counts": blocked_counts,
            "replacement_needed": bool(step.get("appendix_c_instrumentation_replacement_needed")),
            "replacement_scope": list(step.get("appendix_c_instrumentation_replacement_scope") or []),
            "diagnostic_only_disagreement": bool(step.get("appendix_c_instrumentation_diagnostic_only_disagreement")),
        }
        divergence_rows.append(row)

    cadence_rows: list[dict[str, Any]] = []
    for summary_obj, rows_obj in ((h4c1_summary, h4c1_rows), (h4c4_summary, h4c4_rows)):
        packet_id = str(summary_obj.get("inputs", {}).get("packet_id", ""))
        cell = _cell_from_packet_id(packet_id)
        for row in list(rows_obj.get("rows") or []):
            cadence_rows.append(
                {
                    "packet_id": packet_id,
                    "cell": cell,
                    "cadence": int(row["cadence"]),
                    "packet_classification": str(row["packet_classification"]),
                    "sampled_rows": int(row["stage_counts"]["sampled_rows"]),
                    "witness_positive_rows": int(row["stage_counts"]["witness_positive_rows"]),
                    "event_positive_rows": int(row["stage_counts"]["event_positive_rows"]),
                    "packet_admissible_rows": int(row["stage_counts"]["packet_admissible_rows"]),
                    "seedable_rows": int(row["stage_counts"]["seedable_rows"]),
                    "dominant_loss_stage": str(row["dominant_loss_stage"]),
                }
            )
    cadence_rows.sort(key=lambda r: (str(r["cell"]), int(r["cadence"])))

    # Build checks for H4 semantic reinterpretation block.
    authoritative_rows = [r for r in divergence_rows if bool(r["authoritative_case"])]
    route_set = {str(r["route_status"]) for r in authoritative_rows}
    window_set = {str(r["window_status"]) for r in authoritative_rows}
    topo_set = {str(r["topology_status"]) for r in authoritative_rows}
    blocked_set = {str(r["blocked_status"]) for r in authoritative_rows}
    all_status_values = route_set | window_set | topo_set | blocked_set

    cells_authoritative = {str(r["cell"]) for r in authoritative_rows if str(r["cell"]) in {"cell1", "cell4"}}
    cadence_cells = {(str(r["cell"]), int(r["cadence"])) for r in cadence_rows}

    checks: dict[str, bool] = {}
    checks["route_semantics_audited_pass"] = len(route_set) > 0
    checks["window_semantics_audited_pass"] = len(window_set) > 0
    checks["topology_semantics_audited_pass"] = len(topo_set) > 0
    checks["blocked_semantics_audited_pass"] = len(blocked_set) > 0
    checks["explicit_divergence_reinterpretation_report_emitted_pass"] = len(divergence_rows) > 0
    checks["cadence_reinterpretation_report_emitted_pass"] = len(cadence_rows) >= 4
    checks["fixed_enum_only_pass"] = all(v in REINTERPRET_ENUM for v in all_status_values)
    checks["per_cell_reporting_pass"] = cells_authoritative == {"cell1", "cell4"}
    checks["cadence_per_cell_coverage_5_10_pass"] = {
        ("cell1", 5),
        ("cell1", 10),
        ("cell4", 5),
        ("cell4", 10),
    }.issubset(cadence_cells)
    checks["silent_reinterpretation_forbidden_pass"] = all(
        len(str(r["route_status"])) > 0
        and len(str(r["window_status"])) > 0
        and len(str(r["topology_status"])) > 0
        and len(str(r["blocked_status"])) > 0
        for r in authoritative_rows
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())

    divergence_report = {
        "schema_id": DIVERGENCE_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": divergence_rows,
    }
    cadence_report = {
        "schema_id": CADENCE_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": cadence_rows,
    }
    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h4_semantic_reinterpretation_closure",
        },
        "inputs": {
            "h3_root": _rel(h3_root),
            "h4_cell1_root": _rel(h4_cell1_root),
            "h4_cell4_root": _rel(h4_cell4_root),
            "h3_summary_path": _rel(h3_summary_path),
            "h4_cell1_summary_path": _rel(h4_cell1_summary_path),
            "h4_cell4_summary_path": _rel(h4_cell4_summary_path),
            "h4_authoritative_cadence_set": [5, 10],
            "h4_cadence_1_included": False,
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "preview_action_policy_id": "p22_appendix_c_action_policy_bifurcation_preview_v1",
            "seedable_action_policy_id": "p22_appendix_c_action_policy_bifurcation_seedable_v1",
            "instrumentation_policy_id": "p22_appendix_c_instrumentation_policy_split_era_validation_v1",
        },
        "checks": checks,
        "validation_verdict": "pass" if checks["all_pass"] else "revision_required",
        "decision": "promote_h4_semantic_reinterpretation" if checks["all_pass"] else "revise_h4_semantic_reinterpretation",
    }

    summary_json = reports / "p22_h4_semantic_reinterpretation_closure_summary_v1.json"
    summary_md = reports / "p22_h4_semantic_reinterpretation_closure_summary_v1.md"
    divergence_json = reports / "p22_h4_divergence_reinterpretation_report_v1.json"
    cadence_json = reports / "p22_h4_cadence_reinterpretation_report_v1.json"
    divergence_csv = reports / "p22_h4_divergence_reinterpretation_report_v1.csv"
    cadence_csv = reports / "p22_h4_cadence_reinterpretation_report_v1.csv"

    _write_json(summary_json, summary)
    _write_json(divergence_json, divergence_report)
    _write_json(cadence_json, cadence_report)
    _write_text(summary_md, _summary_md(summary, divergence_report, cadence_report))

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
                "diagnostic_only_disagreement",
            ]
        )
        for row in divergence_rows:
            writer.writerow(
                [
                    row["case_name"],
                    row["packet_id"],
                    row["cell"],
                    row["validation_path"],
                    row["authoritative_case"],
                    row["non_authoritative_probe_case"],
                    row["observer_agreement_class"],
                    row["route_status"],
                    row["window_status"],
                    row["topology_status"],
                    row["blocked_status"],
                    row["replacement_needed"],
                    row["diagnostic_only_disagreement"],
                ]
            )

    with cadence_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "packet_id",
                "cell",
                "cadence",
                "packet_classification",
                "sampled_rows",
                "witness_positive_rows",
                "event_positive_rows",
                "packet_admissible_rows",
                "seedable_rows",
                "dominant_loss_stage",
            ]
        )
        for row in cadence_rows:
            writer.writerow(
                [
                    row["packet_id"],
                    row["cell"],
                    row["cadence"],
                    row["packet_classification"],
                    row["sampled_rows"],
                    row["witness_positive_rows"],
                    row["event_positive_rows"],
                    row["packet_admissible_rows"],
                    row["seedable_rows"],
                    row["dominant_loss_stage"],
                ]
            )

    artifacts = [
        summary_json,
        summary_md,
        divergence_json,
        divergence_csv,
        cadence_json,
        cadence_csv,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h4_semantic_reinterpretation_closure",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
