#!/usr/bin/env python3
"""Assemble P21E E-009 I9 candidate-regime report (report-only).

This script does not execute simulations. It assembles deterministic I9 report
surfaces from authoritative prior evidence roots.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown_table(path: Path, title: str, headers: list[str], rows: list[list[str]]) -> None:
    lines = [f"# {title}", "", "| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    _write_text(path, "\n".join(lines))


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    data = dict(payload)
    data.pop("manifest_hash_sha256", None)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _fmt(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    if isinstance(value, (int, float)):
        return f"{float(value):.12g}"
    return str(value)


def _region_sort_key(region_id: str) -> tuple[float, float]:
    fs_tok, tb_tok = region_id.replace("fs", "").split("-tb")
    return float(fs_tok.replace("p", ".")), float(tb_tok.replace("p", "."))


def main() -> int:
    ap = argparse.ArgumentParser(description="Run P21E E-009 I9 report-only candidate-regime assembly.")
    ap.add_argument("--e004-root", default="outputs/p21e/S62-e004-i4-crosscell-matrix-triage-2026-03-11-r1")
    ap.add_argument("--e005-root", default="outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1")
    ap.add_argument("--e006-root", default="outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1")
    ap.add_argument("--e008-root", default="outputs/p21e/S74-e008-i8-stagec-sweep3-2026-03-11-r1")
    ap.add_argument("--out-root", required=True)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e004_root = (repo_root / args.e004_root).resolve()
    e005_root = (repo_root / args.e005_root).resolve()
    e006_root = (repo_root / args.e006_root).resolve()
    e008_root = (repo_root / args.e008_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    e004_regions = _read_json(e004_root / "reports" / "p21e_i4_crosscell_region_matrix_v1.json")
    e005_status = _read_json(e005_root / "reports" / "p21e_i5_stageb_status_table_v1.json")
    e006_det = _read_json(e006_root / "reports" / "p21e_i6_determinism_summary_table_v1.json")
    e006_cons = _read_json(e006_root / "reports" / "p21e_i6_consumer_compatibility_summary_table_v1.json")
    e008_cross = _read_json(e008_root / "reports" / "p21e_i8_cross_region_sweep3_matrix_v1.json")
    e008_boundary = _read_json(e008_root / "reports" / "p21e_i8_boundary_resolution_summary_v1.json")

    e005_by_region = {str(r["region_id"]): r for r in (e005_status.get("rows") or []) if isinstance(r, dict)}
    e006_det_by_region = {str(r["region_id"]): r for r in (e006_det.get("rows") or []) if isinstance(r, dict)}
    e006_cons_by_region = {str(r["region_id"]): r for r in (e006_cons.get("rows") or []) if isinstance(r, dict)}

    criteria_rows: list[dict[str, Any]] = []
    for row_any in (e004_regions.get("rows") or []):
        if not isinstance(row_any, dict):
            continue
        region_id = str(row_any.get("region_id"))
        e005_row = e005_by_region.get(region_id, {})
        e006_det_row = e006_det_by_region.get(region_id, {})
        e006_cons_row = e006_cons_by_region.get(region_id, {})

        c1 = bool(row_any.get("dt_informative_region"))
        c2 = bool(row_any.get("control_shift_negative_region"))
        c3 = str(e006_cons_row.get("status") or "") == "stable" and bool(e006_cons_row.get("consumer_compatible"))
        c4 = bool(row_any.get("spark_sensitive_runtime_delta_present"))
        c5 = str(e005_row.get("region_status") or "") == "stable"
        c6 = (not bool(row_any.get("fail_closed_region"))) and bool(e006_det_row.get("determinism_pass"))
        all_six = bool(c1 and c2 and c3 and c4 and c5 and c6)

        criteria_rows.append(
            {
                "region_id": region_id,
                "force_scale": row_any.get("force_scale"),
                "spark_threshold_base": row_any.get("spark_threshold_base"),
                "criterion_1_informative_p20_dip_behavior": c1,
                "criterion_2_clean_control_shift_falsification": c2,
                "criterion_3_stable_local_window_behavior": c3,
                "criterion_4_strong_levela_spark_identity_response": c4,
                "criterion_5_multifamily_levelb_joint_support": c5,
                "criterion_6_no_fail_closed_semantic_or_config_issues": c6,
                "all_six_criteria_pass": all_six,
                "primary_decision_unit": "region",
                "region_decision": "candidate-split-inducing (explore-only)" if all_six else "non-candidate",
                "formal_split_certification": "not available",
            }
        )

    criteria_rows.sort(key=lambda r: _region_sort_key(str(r["region_id"])))
    criteria_json = reports_root / "p21e_i9_candidate_criteria_matrix_v1.json"
    criteria_csv = reports_root / "p21e_i9_candidate_criteria_matrix_v1.csv"
    criteria_md = reports_root / "p21e_i9_candidate_criteria_matrix_v1.md"
    _write_json(
        criteria_json,
        {
            "schema_id": "p21e_i9_candidate_criteria_matrix_v1",
            "policy_id": "p21e_i9_candidate_criteria_policy_v1",
            "generated_at_utc": _now_utc(),
            "row_count": len(criteria_rows),
            "rows": criteria_rows,
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_csv(criteria_csv, criteria_rows)
    _write_markdown_table(
        criteria_md,
        "P21E I9 Candidate Criteria Matrix",
        [
            "region_id",
            "c1",
            "c2",
            "c3",
            "c4",
            "c5",
            "c6",
            "all_six",
            "decision",
        ],
        [
            [
                str(r["region_id"]),
                _fmt(r["criterion_1_informative_p20_dip_behavior"]),
                _fmt(r["criterion_2_clean_control_shift_falsification"]),
                _fmt(r["criterion_3_stable_local_window_behavior"]),
                _fmt(r["criterion_4_strong_levela_spark_identity_response"]),
                _fmt(r["criterion_5_multifamily_levelb_joint_support"]),
                _fmt(r["criterion_6_no_fail_closed_semantic_or_config_issues"]),
                _fmt(r["all_six_criteria_pass"]),
                str(r["region_decision"]),
            ]
            for r in criteria_rows
        ],
    )

    candidate_regions = [r for r in criteria_rows if bool(r["all_six_criteria_pass"])]
    non_candidate_regions = [r for r in criteria_rows if not bool(r["all_six_criteria_pass"])]

    unresolved_rows = [
        row
        for row in (e008_cross.get("rows") or [])
        if isinstance(row, dict)
        and str(row.get("boundary_resolution_label") or "") == "unresolved-ambiguous"
        and float(row.get("spark_softness") or 0.0) in (0.05, 0.06)
    ]
    unresolved_rows.sort(
        key=lambda r: (str(r["region_id"]), float(r["spark_softness"]), float(r["spark_threshold_closure_slope"]))
    )

    candidate_report_payload = {
        "schema_id": "p21e_i9_candidate_regime_report_v1",
        "policy_id": "p21e_i9_candidate_report_policy_v1",
        "generated_at_utc": _now_utc(),
        "report_scope": "report_only_from_authoritative_evidence",
        "primary_decision_unit": "region",
        "secondary_exception_unit": "row",
        "candidate_split_inducing_regions_explore_only": [r["region_id"] for r in candidate_regions],
        "non_candidate_regions": [r["region_id"] for r in non_candidate_regions],
        "unresolved_replay_gated_rows": unresolved_rows,
        "partitions": {
            "spark_sensitive_phenomenology": "reported",
            "effective_split_support": "reported",
            "formal_split_certification": "not available",
        },
        "evidence_roots": {
            "e004": _rel(e004_root, repo_root),
            "e005": _rel(e005_root, repo_root),
            "e006": _rel(e006_root, repo_root),
            "e008": _rel(e008_root, repo_root),
        },
        "summary": {
            "candidate_region_count": len(candidate_regions),
            "non_candidate_region_count": len(non_candidate_regions),
            "unresolved_replay_gated_row_count": len(unresolved_rows),
            "e008_boundary_resolution_counts": e008_boundary.get("cross_region_boundary_resolution_counts"),
        },
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
    }
    candidate_report_json = reports_root / "p21e_i9_candidate_regime_report_v1.json"
    candidate_report_md = reports_root / "p21e_i9_candidate_regime_report_v1.md"
    _write_json(candidate_report_json, candidate_report_payload)
    _write_text(
        candidate_report_md,
        "\n".join(
            [
                "# P21E I9 Candidate Regime Report",
                "",
                f"- candidate_region_count: `{len(candidate_regions)}`",
                f"- non_candidate_region_count: `{len(non_candidate_regions)}`",
                f"- unresolved_replay_gated_row_count: `{len(unresolved_rows)}`",
                "- formal_split_certification: `not available`",
                "",
            ]
        ),
    )

    replay_gate_design_payload = {
        "schema_id": "p21e_i9_unresolved_replay_gate_design_v1",
        "policy_id": "p21e_i9_unresolved_replay_gate_design_policy_v1",
        "generated_at_utc": _now_utc(),
        "report_only_experiment": True,
        "fresh_execution_in_e009": False,
        "target_rows": unresolved_rows,
        "required_replay_checks": [
            "determinism_projection_r1_r2_pass",
            "routeb_window_stability_pass",
            "section6_levelb_all_pass",
            "locked_window_interpretability_recovered",
            "consumer_compatibility_pass",
        ],
        "decision_fields": [
            "region_id",
            "combo_id",
            "row_id",
            "replay_status",
            "replay_decision",
            "reason_code",
        ],
        "replay_decision_values": ["resolved-stable", "unresolved-ambiguous", "unstable"],
        "fail_closed_outcomes": [
            "incomplete_artifacts -> unstable",
            "semantic_or_config_drift -> unstable",
            "hard_consumer_failure -> unstable",
            "mixed_or_borderline_locked_window -> unresolved-ambiguous",
        ],
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
    }
    replay_gate_json = reports_root / "p21e_i9_unresolved_replay_gate_design_v1.json"
    replay_gate_md = reports_root / "p21e_i9_unresolved_replay_gate_design_v1.md"
    _write_json(replay_gate_json, replay_gate_design_payload)
    _write_text(
        replay_gate_md,
        "\n".join(
            [
                "# P21E I9 Unresolved Replay-Gate Design",
                "",
                f"- target_row_count: `{len(unresolved_rows)}`",
                "- fresh_execution_in_e009: `false`",
                "- replay_decision_values: `resolved-stable | unresolved-ambiguous | unstable`",
                "",
            ]
        ),
    )

    report_index_payload = {
        "schema_id": "p21e_i9_report_index_v1",
        "policy_id": "p21e_i9_report_index_policy_v1",
        "generated_at_utc": _now_utc(),
        "artifacts": {
            "candidate_criteria_matrix_json": _rel(criteria_json, repo_root),
            "candidate_criteria_matrix_csv": _rel(criteria_csv, repo_root),
            "candidate_criteria_matrix_md": _rel(criteria_md, repo_root),
            "candidate_regime_report_json": _rel(candidate_report_json, repo_root),
            "candidate_regime_report_md": _rel(candidate_report_md, repo_root),
            "unresolved_replay_gate_design_json": _rel(replay_gate_json, repo_root),
            "unresolved_replay_gate_design_md": _rel(replay_gate_md, repo_root),
        },
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    report_index_json = reports_root / "p21e_i9_report_index_v1.json"
    report_index_md = reports_root / "p21e_i9_report_index_v1.md"
    _write_json(report_index_json, report_index_payload)
    _write_text(
        report_index_md,
        "\n".join(
            [
                "# P21E I9 Report Index",
                "",
                f"- candidate_criteria_matrix_json: `{_rel(criteria_json, repo_root)}`",
                f"- candidate_regime_report_json: `{_rel(candidate_report_json, repo_root)}`",
                f"- unresolved_replay_gate_design_json: `{_rel(replay_gate_json, repo_root)}`",
                "",
            ]
        ),
    )

    declared_artifacts = [
        criteria_json,
        criteria_csv,
        criteria_md,
        candidate_report_json,
        candidate_report_md,
        replay_gate_json,
        replay_gate_md,
        report_index_json,
        report_index_md,
    ]
    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-009",
        "iteration_context": ["I9"],
        "generated_at_utc": _now_utc(),
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
        "output_root": _rel(out_root, repo_root),
        "declared_sources": [
            _rel(Path(__file__).resolve(), repo_root),
            _rel(e004_root, repo_root),
            _rel(e005_root, repo_root),
            _rel(e006_root, repo_root),
            _rel(e008_root, repo_root),
            "experiments/papers/21E-PehnomenonolgyExperiments.md",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared_artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in declared_artifacts},
    }
    root_manifest["manifest_hash_sha256"] = _canonical_hash(root_manifest)
    _write_json(out_root / "p21e_root_manifest_v1.json", root_manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "candidate_region_count": len(candidate_regions),
                "non_candidate_region_count": len(non_candidate_regions),
                "unresolved_replay_gated_row_count": len(unresolved_rows),
                "candidate_regions": [r["region_id"] for r in candidate_regions],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
