#!/usr/bin/env python3
"""Appendix H-A pre-H5 determinism and boundedness checks."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

POLICY_ID = "p22_h4_determinism_boundedness_policy_v1"
SUMMARY_SCHEMA_ID = "p22_h4_determinism_boundedness_summary_v1"
ROWS_SCHEMA_ID = "p22_h4_determinism_boundedness_rows_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_H2_ROOT = "outputs/p22/S076-e037-i15-appendixha-h2-runtime-wiring-2026-03-20-r1"
DEFAULT_R1_CELL4_ROOT = "outputs/p22/S087-e043-i15-appendixha-h4-semantic-reinterpretation-2026-03-20-r1"
DEFAULT_R1_CELL1_ROOT = "outputs/p22/S088-e044-i15-appendixha-h4-semantic-reinterpretation-cell1-2026-03-20-r1"
DEFAULT_R2_CELL4_ROOT = "outputs/p22/S090-e046-i15-appendixha-h4-semantic-reinterpretation-cell4-2026-03-21-r1"
DEFAULT_R2_CELL1_ROOT = "outputs/p22/S091-e046-i15-appendixha-h4-semantic-reinterpretation-cell1-2026-03-21-r1"
DEFAULT_OUT_ROOT = "outputs/p22/S092-e046-i15-appendixha-h4-determinism-boundedness-2026-03-21-r1"

AUTHORITATIVE_CADENCE_SET = {5, 10}
ALLOWED_EVENT_ACTIONS = {"none", "emit_only"}
ALLOWED_ACTION_ACTIONS = {"none", "bifurcation_preview_only", "bifurcation_seedable_only"}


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


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {path}")
    return payload


def _read_run_summary(path: Path) -> dict[str, Any]:
    out: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") == "run_summary":
                out = obj
    if out is None:
        raise ValueError(f"Missing run_summary in telemetry: {path}")
    return out


def _read_post_core_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") == "post_core_pre_closure":
                rows.append(obj)
    if not rows:
        raise ValueError(f"Missing post_core_pre_closure rows in telemetry: {path}")
    return rows


def _packet_from_inputs(summary: dict[str, Any]) -> str:
    return str((summary.get("inputs") or {}).get("packet_id") or "")


def _cell_from_packet(packet_id: str) -> str:
    parts = str(packet_id).split("::", 1)
    return parts[1] if len(parts) == 2 else "unknown"


def _projection_digest(row: dict[str, Any]) -> str:
    focus = row.get("run_summary_focus") or {}
    payload = {
        "packet_classification": row.get("packet_classification"),
        "stage_counts": row.get("stage_counts"),
        "dominant_loss_stage": row.get("dominant_loss_stage"),
        "event_status_counts": focus.get("appendix_c_event_status_counts"),
        "action_status_counts": focus.get("appendix_c_action_status_counts"),
        "instr_status_counts": focus.get("appendix_c_instrumentation_status_counts"),
        "route_status_counts": focus.get("appendix_c_instrumentation_route_status_counts"),
        "window_status_counts": focus.get("appendix_c_instrumentation_window_status_counts"),
        "topology_status_counts": focus.get("appendix_c_instrumentation_topology_status_counts"),
        "blocked_status_counts": focus.get("appendix_c_instrumentation_blocked_status_counts"),
        "sample_denominator_kind": focus.get("appendix_c_instrumentation_sample_denominator_kind"),
    }
    enc = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(enc).hexdigest()


def _geometry_digest(rows: list[dict[str, Any]]) -> str:
    payload: list[dict[str, Any]] = []
    for r in rows:
        payload.append(
            {
                "step": int(r.get("step") or 0),
                "action_status": str(r.get("appendix_c_action_status") or "none"),
                "centroids": r.get("appendix_c_action_primary_daughter_centroids"),
                "strengths": r.get("appendix_c_action_primary_daughter_strengths"),
                "seed_footprints": r.get("appendix_c_action_support_seed_footprints"),
                "seed_strengths": r.get("appendix_c_action_support_seed_strengths"),
            }
        )
    enc = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(enc).hexdigest()


def _status_key(cell: str, cadence: int) -> str:
    return f"{cell}::cadence_{cadence}"


def _summary_md(summary: dict[str, Any], rows_payload: dict[str, Any]) -> str:
    lines = [
        "# P22 H4 Determinism and Boundedness",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- validation_verdict: `{summary['validation_verdict']}`",
        f"- decision: `{summary['decision']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Rows", "", "| key | class_r1 | class_r2 | class_det | proj_det | geom_det(diag) | split_semantics |", "|---|---|---|---|---|---|---|"])
    for r in rows_payload["rows"]:
        lines.append(
            f"| {r['key']} | {r['classification_r1']} | {r['classification_r2']} | "
            f"{r['classification_deterministic']} | {r['semantic_projection_deterministic']} | "
            f"{r['exact_geometry_hash_deterministic_diagnostic_only']} | {r['split_semantics']} |"
        )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h2-root", default=DEFAULT_H2_ROOT)
    parser.add_argument("--r1-cell4-root", default=DEFAULT_R1_CELL4_ROOT)
    parser.add_argument("--r1-cell1-root", default=DEFAULT_R1_CELL1_ROOT)
    parser.add_argument("--r2-cell4-root", default=DEFAULT_R2_CELL4_ROOT)
    parser.add_argument("--r2-cell1-root", default=DEFAULT_R2_CELL1_ROOT)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    h2_root = (ROOT / args.h2_root).resolve()
    r1_cell4_root = (ROOT / args.r1_cell4_root).resolve()
    r1_cell1_root = (ROOT / args.r1_cell1_root).resolve()
    r2_cell4_root = (ROOT / args.r2_cell4_root).resolve()
    r2_cell1_root = (ROOT / args.r2_cell1_root).resolve()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    h2_summary_path = h2_root / "reports" / "p22_h2_runtime_wiring_validation_summary_v1.json"
    h2_summary = _read_json(h2_summary_path)

    cases = [
        ("cell1", r1_cell1_root, r2_cell1_root),
        ("cell4", r1_cell4_root, r2_cell4_root),
    ]

    by_key: dict[str, dict[str, Any]] = {}
    cadence_seen: set[int] = set()
    event_action_runtime_allowed_pass = True
    action_runtime_allowed_pass = True
    no_split_semantics_pass = True
    cumulative_bounded_pass = True
    denominator_kind_pass = True

    for cell_id, r1_root, r2_root in cases:
        s1 = _read_json(r1_root / "reports" / "p22_h4_semantic_reinterpretation_summary_v1.json")
        s2 = _read_json(r2_root / "reports" / "p22_h4_semantic_reinterpretation_summary_v1.json")
        p1 = _packet_from_inputs(s1)
        p2 = _packet_from_inputs(s2)
        if _cell_from_packet(p1) != cell_id or _cell_from_packet(p2) != cell_id:
            raise ValueError(f"Packet/cell mismatch for {cell_id}: {p1} vs {p2}")

        r1_rows = list((_read_json(r1_root / "reports" / "p22_h4_cadence_stage_drop_rows_v1.json").get("rows") or []))
        r2_rows = list((_read_json(r2_root / "reports" / "p22_h4_cadence_stage_drop_rows_v1.json").get("rows") or []))
        r1_by_c = {int(x["cadence"]): x for x in r1_rows}
        r2_by_c = {int(x["cadence"]): x for x in r2_rows}
        common_c = sorted(set(r1_by_c.keys()) & set(r2_by_c.keys()))
        for c in common_c:
            cadence_seen.add(int(c))
            a = r1_by_c[c]
            b = r2_by_c[c]
            telemetry_a = Path(str(a["telemetry_path"]))
            telemetry_b = Path(str(b["telemetry_path"]))
            run_a = _read_run_summary(telemetry_a)
            run_b = _read_run_summary(telemetry_b)
            post_a = _read_post_core_rows(telemetry_a)
            post_b = _read_post_core_rows(telemetry_b)

            e_actions_a = {str(r.get("appendix_c_event_runtime_action") or "none") for r in post_a}
            e_actions_b = {str(r.get("appendix_c_event_runtime_action") or "none") for r in post_b}
            a_actions_a = {str(r.get("appendix_c_action_runtime_action") or "none") for r in post_a}
            a_actions_b = {str(r.get("appendix_c_action_runtime_action") or "none") for r in post_b}
            event_action_runtime_allowed_pass = event_action_runtime_allowed_pass and e_actions_a.issubset(
                ALLOWED_EVENT_ACTIONS
            ) and e_actions_b.issubset(ALLOWED_EVENT_ACTIONS)
            action_runtime_allowed_pass = action_runtime_allowed_pass and a_actions_a.issubset(
                ALLOWED_ACTION_ACTIONS
            ) and a_actions_b.issubset(ALLOWED_ACTION_ACTIONS)

            split_sem = str(run_a.get("split_semantics") or "")
            split_sem_b = str(run_b.get("split_semantics") or "")
            no_split_semantics_pass = no_split_semantics_pass and (split_sem == "none") and (split_sem_b == "none")
            cumulative_bounded_pass = cumulative_bounded_pass and bool(
                run_a.get("appendix_c_action_support_seed_cumulative_bounded")
            ) and bool(run_b.get("appendix_c_action_support_seed_cumulative_bounded"))
            denominator_kind_pass = denominator_kind_pass and (
                str(run_a.get("appendix_c_instrumentation_sample_denominator_kind") or "")
                == "sampled_witness_steps_only"
                and str(run_b.get("appendix_c_instrumentation_sample_denominator_kind") or "")
                == "sampled_witness_steps_only"
            )

            key = _status_key(cell_id, c)
            by_key[key] = {
                "key": key,
                "cell": cell_id,
                "cadence": int(c),
                "classification_r1": str(a.get("packet_classification") or "none"),
                "classification_r2": str(b.get("packet_classification") or "none"),
                "classification_deterministic": bool(
                    str(a.get("packet_classification") or "none")
                    == str(b.get("packet_classification") or "none")
                ),
                "semantic_projection_hash_r1": _projection_digest(a),
                "semantic_projection_hash_r2": _projection_digest(b),
                "semantic_projection_deterministic": bool(_projection_digest(a) == _projection_digest(b)),
                "exact_geometry_hash_r1": _geometry_digest(post_a),
                "exact_geometry_hash_r2": _geometry_digest(post_b),
                "exact_geometry_hash_deterministic_diagnostic_only": bool(_geometry_digest(post_a) == _geometry_digest(post_b)),
                "split_semantics": split_sem,
            }

    rows = [by_key[k] for k in sorted(by_key.keys())]
    classification_determinism_pass = all(bool(r["classification_deterministic"]) for r in rows)
    semantic_projection_determinism_pass = all(bool(r["semantic_projection_deterministic"]) for r in rows)
    exact_geometry_hash_diagnostic_only = {
        "authoritative_gate": "non_authoritative_diagnostic_only",
        "all_equal": all(bool(r["exact_geometry_hash_deterministic_diagnostic_only"]) for r in rows),
    }
    cross_cadence_determinism_pass = cadence_seen == AUTHORITATIVE_CADENCE_SET

    checks: dict[str, bool] = {}
    checks["classification_determinism_pass"] = bool(classification_determinism_pass)
    checks["semantic_projection_determinism_pass"] = bool(semantic_projection_determinism_pass)
    checks["exact_geometry_hash_diagnostic_only_non_authoritative_pass"] = bool(
        exact_geometry_hash_diagnostic_only["authoritative_gate"] == "non_authoritative_diagnostic_only"
    )
    checks["no_hidden_override_of_action_or_event_semantics_pass"] = bool(
        h2_summary.get("checks", {}).get("instrumentation_additive_non_override_pass")
    )
    checks["no_split_runtime_semantics_introduction_pass"] = bool(
        no_split_semantics_pass and event_action_runtime_allowed_pass and action_runtime_allowed_pass
    )
    checks["classification_and_projection_determinism_across_cadence_5_10_pass"] = bool(
        cross_cadence_determinism_pass
        and checks["classification_determinism_pass"]
        and checks["semantic_projection_determinism_pass"]
    )
    checks["boundedness_contract_observed_pass"] = bool(cumulative_bounded_pass and denominator_kind_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "rows": rows,
    }
    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h4_determinism_boundedness",
        },
        "inputs": {
            "h2_root": _rel(h2_root),
            "r1_cell1_root": _rel(r1_cell1_root),
            "r1_cell4_root": _rel(r1_cell4_root),
            "r2_cell1_root": _rel(r2_cell1_root),
            "r2_cell4_root": _rel(r2_cell4_root),
            "authoritative_cadence_set": sorted(AUTHORITATIVE_CADENCE_SET),
            "cadence_1_included": False,
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "preview_action_policy_id": "p22_appendix_c_action_policy_bifurcation_preview_v1",
            "seedable_action_policy_id": "p22_appendix_c_action_policy_bifurcation_seedable_v1",
            "instrumentation_policy_id": "p22_appendix_c_instrumentation_policy_split_era_validation_v1",
        },
        "checks": checks,
        "diagnostic_only": {
            "exact_geometry_hash": exact_geometry_hash_diagnostic_only,
        },
        "validation_verdict": "pass" if checks["all_pass"] else "revision_required",
        "decision": (
            "promote_h4_determinism_boundedness"
            if checks["all_pass"]
            else "revise_h4_determinism_boundedness"
        ),
    }

    summary_json = reports / "p22_h4_determinism_boundedness_summary_v1.json"
    rows_json = reports / "p22_h4_determinism_boundedness_rows_v1.json"
    rows_csv = reports / "p22_h4_determinism_boundedness_rows_v1.csv"
    summary_md = reports / "p22_h4_determinism_boundedness_summary_v1.md"

    _write_json(summary_json, summary)
    _write_json(rows_json, rows_payload)
    _write_text(summary_md, _summary_md(summary, rows_payload))

    with rows_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "key",
                "cell",
                "cadence",
                "classification_r1",
                "classification_r2",
                "classification_deterministic",
                "semantic_projection_hash_r1",
                "semantic_projection_hash_r2",
                "semantic_projection_deterministic",
                "exact_geometry_hash_r1",
                "exact_geometry_hash_r2",
                "exact_geometry_hash_deterministic_diagnostic_only",
                "split_semantics",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    r["key"],
                    r["cell"],
                    r["cadence"],
                    r["classification_r1"],
                    r["classification_r2"],
                    r["classification_deterministic"],
                    r["semantic_projection_hash_r1"],
                    r["semantic_projection_hash_r2"],
                    r["semantic_projection_deterministic"],
                    r["exact_geometry_hash_r1"],
                    r["exact_geometry_hash_r2"],
                    r["exact_geometry_hash_deterministic_diagnostic_only"],
                    r["split_semantics"],
                ]
            )

    artifacts = [summary_json, rows_json, rows_csv, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h4_determinism_boundedness",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
