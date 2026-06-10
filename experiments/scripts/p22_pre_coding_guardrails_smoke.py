#!/usr/bin/env python3
"""Run Paper-22 pre-coding guardrail smoke suite on carry-forward baseline artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import p22_guardrails as guardrails


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_ROOT = "outputs/p22/S006-e000-i0-pre-coding-guardrails-2026-03-13-r1"
DEFAULT_CONTRACT_ROOT = "outputs/p22/S002-e000-i0-carryforward-baseline-lock-2026-03-13-r1"
DEFAULT_S001_CONTRACT_ROOT = "outputs/p22/S001-e000-i0-carryforward-baseline-lock-2026-03-13-r1"
DEFAULT_I16_ROOT = "outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1"
DEFAULT_I17_ROOT = "outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2"
DEFAULT_I18_ROOT = "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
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


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT).as_posix())


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use a new immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _record_check(
    rows: list[dict[str, Any]],
    *,
    check_id: str,
    fn: Callable[[], None],
    evidence: list[str] | None = None,
) -> None:
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        rows.append(
            {
                "check_id": check_id,
                "status": "fail",
                "message": str(exc),
                "evidence_paths": list(evidence or []),
            }
        )
        return
    rows.append(
        {
            "check_id": check_id,
            "status": "pass",
            "message": "ok",
            "evidence_paths": list(evidence or []),
        }
    )


def _record_pending(
    rows: list[dict[str, Any]],
    *,
    check_id: str,
    reason: str,
    evidence: list[str] | None = None,
) -> None:
    rows.append(
        {
            "check_id": check_id,
            "status": "pending",
            "message": reason,
            "evidence_paths": list(evidence or []),
        }
    )


def _build_effective_surface_payload(
    *,
    i16_directionality: dict[str, Any],
    i17_summary: dict[str, Any],
    i18_summary: dict[str, Any],
) -> dict[str, bool]:
    i17_checks = i17_summary.get("checks") or {}
    i18_checks = i18_summary.get("checks") or {}
    return {
        "dt_routeb_aligned": bool(i16_directionality.get("reason_code_transition_consistent")),
        "topology_bundle_aligned": bool(i16_directionality.get("directional_consistency_supported")),
        "shadow_partition_aligned": (
            bool(i17_checks.get("stable_candidate_regime_preserved"))
            and bool(i17_checks.get("unstable_regime_isolated_from_routeb_legible"))
            and not bool(i17_checks.get("boundary_blur_detected"))
            and bool(i18_checks.get("stable_anchor_preserved"))
            and not bool(i18_checks.get("broader_routeb_leakage_detected"))
            and bool(i18_checks.get("fs0p05_band_non_routeb"))
        ),
    }


def _summary_md(summary: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# P22 Pre-Coding Guardrails Smoke Summary")
    lines.append("")
    lines.append(f"- schema_id: `{summary['schema_id']}`")
    lines.append(f"- policy_id: `{summary['policy_id']}`")
    lines.append(f"- generated_at_utc: `{summary['generated_at_utc']}`")
    lines.append(f"- status: `{summary['status']}`")
    counts = summary["counts"]
    lines.append(
        f"- checks: total={counts['total']} pass={counts['pass']} pending={counts['pending']} fail={counts['fail']}"
    )
    lines.append("")
    lines.append("## Check Results")
    lines.append("")
    for row in summary["checks"]:
        lines.append(f"- `{row['check_id']}` -> `{row['status']}`")
        lines.append(f"  - message: `{row['message']}`")
        if row.get("evidence_paths"):
            lines.append(f"  - evidence: `{', '.join(row['evidence_paths'])}`")
    lines.append("")
    lines.append("## Pending Blockers")
    lines.append("")
    if summary.get("pending_blockers"):
        for blocker in summary["pending_blockers"]:
            lines.append(f"- {blocker}")
    else:
        lines.append("- none")
    lines.append("")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT, help="Deterministic output root for this smoke run.")
    parser.add_argument(
        "--contract-root",
        default=DEFAULT_CONTRACT_ROOT,
        help="Carry-forward baseline lock root (S002 expected).",
    )
    parser.add_argument(
        "--legacy-contract-root",
        default=DEFAULT_S001_CONTRACT_ROOT,
        help="Legacy carry-forward baseline root used for schema-drift parity comparison (S001 expected).",
    )
    parser.add_argument("--i16-root", default=DEFAULT_I16_ROOT)
    parser.add_argument("--i17-root", default=DEFAULT_I17_ROOT)
    parser.add_argument("--i18-root", default=DEFAULT_I18_ROOT)
    parser.add_argument(
        "--sim-v21-path",
        default="simulations/active/simulation-v21-cuda.py",
        help="Authoritative v21 simulator source path.",
    )
    parser.add_argument(
        "--sim-v22-path",
        default="simulations/active/simulation-v22-cuda.py",
        help="Expected v22 simulator source path for identity smoke.",
    )
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    contract_root = (ROOT / args.contract_root).resolve()
    legacy_contract_root = (ROOT / args.legacy_contract_root).resolve()
    contract_json_path = contract_root / "reports" / "p22_i0_carryforward_baseline_contract_v1.json"
    policy_lock_path = contract_root / "reports" / "p22_i0_carryforward_policy_lock_v1.json"
    contract = _load_json(contract_json_path)
    policy_lock = _load_json(policy_lock_path)

    i16_directionality_path = (
        (ROOT / args.i16_root).resolve() / "reports" / "p21e_i16_directionality_interpretation_report_v1.json"
    )
    i17_summary_path = (ROOT / args.i17_root).resolve() / "reports" / "p21e_i17_shadow_partition_summary_v1.json"
    i18_summary_path = (ROOT / args.i18_root).resolve() / "reports" / "p21e_i18_shadow_adjudication_summary_v1.json"
    i16_directionality = _load_json(i16_directionality_path)
    i17_summary = _load_json(i17_summary_path)
    i18_summary = _load_json(i18_summary_path)

    sim_v21_path = (ROOT / args.sim_v21_path).resolve()
    sim_v22_path = (ROOT / args.sim_v22_path).resolve()
    sim_v21_source = sim_v21_path.read_text(encoding="utf-8")

    checks: list[dict[str, Any]] = []
    pending_blockers: list[str] = []

    if sim_v22_path.exists():
        sim_v22_source = sim_v22_path.read_text(encoding="utf-8")
        _record_check(
            checks,
            check_id="v22_sim_identity_boundary_smoke",
            fn=lambda: guardrails.assert_v22_sim_source_identity_boundary(sim_v22_source),
            evidence=[_rel(sim_v22_path)],
        )
    else:
        pending_blockers.append("simulation-v22-cuda.py not present; identity boundary smoke is pending.")
        _record_pending(
            checks,
            check_id="v22_sim_identity_boundary_smoke",
            reason="pending: simulations/active/simulation-v22-cuda.py does not exist yet",
            evidence=[_rel(sim_v21_path)],
        )

    _record_check(
        checks,
        check_id="v22_explore_lane_boundary_smoke",
        fn=lambda: guardrails.assert_v22_explore_lane_boundary(contract),
        evidence=[_rel(contract_json_path)],
    )
    _record_check(
        checks,
        check_id="v22_contract_compat_smoke",
        fn=lambda: guardrails.assert_v22_contract_compat(contract),
        evidence=[_rel(contract_json_path)],
    )

    def _schema_drift_check() -> None:
        projection = guardrails.build_v22_contract_projection(contract)
        guardrails.assert_v22_schema_drift_compatible(projection=projection)
        if legacy_contract_root.exists():
            legacy_path = legacy_contract_root / "reports" / "p22_i0_carryforward_baseline_contract_v1.json"
            if legacy_path.exists():
                legacy_projection = guardrails.build_v22_contract_projection(_load_json(legacy_path))
                if legacy_projection != projection:
                    raise ValueError("Schema drift parity failed between S001 and S002 contract projections.")

    schema_evidence = [_rel(contract_json_path)]
    legacy_contract_path = legacy_contract_root / "reports" / "p22_i0_carryforward_baseline_contract_v1.json"
    if legacy_contract_path.exists():
        schema_evidence.append(_rel(legacy_contract_path))
    _record_check(
        checks,
        check_id="v22_schema_drift_smoke",
        fn=_schema_drift_check,
        evidence=schema_evidence,
    )

    preserved = contract["preserved_surfaces"]
    _record_check(
        checks,
        check_id="v22_shadow_semantic_parity_smoke",
        fn=lambda: guardrails.assert_v22_shadow_semantic_parity_labels(preserved["shadow_partition_labels"]),
        evidence=[_rel(contract_json_path)],
    )
    _record_check(
        checks,
        check_id="v22_topology_bundle_parity_smoke",
        fn=lambda: guardrails.assert_v22_topology_bundle_parity(preserved["minimal_explanatory_bundle"]),
        evidence=[_rel(contract_json_path)],
    )
    _record_check(
        checks,
        check_id="v22_block_taxonomy_parity_smoke",
        fn=lambda: guardrails.assert_v22_block_taxonomy_parity(preserved["split_block_taxonomy"]),
        evidence=[_rel(contract_json_path)],
    )

    effective_payload = _build_effective_surface_payload(
        i16_directionality=i16_directionality,
        i17_summary=i17_summary,
        i18_summary=i18_summary,
    )
    _record_check(
        checks,
        check_id="v22_effective_surface_faithfulness_smoke",
        fn=lambda: guardrails.assert_v22_effective_surface_faithfulness(effective_payload),
        evidence=[_rel(i16_directionality_path), _rel(i17_summary_path), _rel(i18_summary_path)],
    )

    _record_check(
        checks,
        check_id="v22_authoritative_fitting_surface_lock",
        fn=lambda: guardrails.assert_v22_authoritative_fitting_surface_lock(
            {
                "normal_form_witness_enabled": contract["contract_scope"]["normal_form_witness_enabled"],
                "authoritative_fitting_surface": contract["contract_scope"]["authoritative_fitting_surface"],
                "comparison_surfaces": [],
                "mixed_surface_summary": False,
                "disagreement_field_present": False,
            }
        ),
        evidence=[_rel(contract_json_path)],
    )

    reason_scope = contract["carry_forward_reasoncode_parity_scope"]["phase_a_parity_must_preserve"]
    _record_check(
        checks,
        check_id="v22_reasoncode_behavior_parity_smoke",
        fn=lambda: guardrails.assert_v22_reasoncode_parity_scope(reason_scope),
        evidence=[_rel(contract_json_path), _rel(i16_directionality_path)],
    )

    safe_text = (
        "Explore-only witness summary. Appendix-C witness remains non-gating. "
        "No formal split claim or certification language is present."
    )
    _record_check(
        checks,
        check_id="v22_semantic_witness_lock_smoke",
        fn=lambda: guardrails.assert_v22_semantic_witness_lock(safe_text),
    )
    _record_check(
        checks,
        check_id="v22_split_claim_boundary_smoke",
        fn=lambda: guardrails.assert_v22_split_claim_boundary(
            report_text=safe_text, certification_artifacts_present=False
        ),
    )
    _record_check(
        checks,
        check_id="v22_no_v21_retrofit_smoke",
        fn=lambda: guardrails.assert_v22_no_v21_retrofit(sim_v21_source),
        evidence=[_rel(sim_v21_path)],
    )
    _record_check(
        checks,
        check_id="v22_synthetic_normal_form_gate_smoke",
        fn=lambda: guardrails.assert_v22_synthetic_normal_form_gate(
            {
                "synthetic_harness_present": False,
                "synthetic_harness_passed": False,
                "real_packet_witness_attempted": False,
            }
        ),
    )
    _record_check(
        checks,
        check_id="v22_negative_control_specificity_smoke",
        fn=lambda: guardrails.assert_v22_negative_control_specificity({"false_positive_rate": 0.0}),
    )

    _record_check(
        checks,
        check_id="v22_small_compatibility_smoke_suite",
        fn=lambda: guardrails.run_v22_small_compatibility_smoke_suite(
            contract_payload=contract,
            report_text=safe_text,
            sim_v21_source_text=sim_v21_source,
            certification_artifacts_present=False,
        ),
        evidence=[_rel(contract_json_path), _rel(sim_v21_path)],
    )

    pass_count = sum(1 for row in checks if row["status"] == "pass")
    pending_count = sum(1 for row in checks if row["status"] == "pending")
    fail_count = sum(1 for row in checks if row["status"] == "fail")
    status = "pass"
    if fail_count:
        status = "fail"
    elif pending_count:
        status = "pending"

    generated_at_utc = _now_utc()
    summary = {
        "schema_id": "p22_pre_coding_guardrails_smoke_summary_v1",
        "policy_id": "p22_pre_coding_guardrails_smoke_policy_v1",
        "generated_at_utc": generated_at_utc,
        "status": status,
        "counts": {
            "total": len(checks),
            "pass": pass_count,
            "pending": pending_count,
            "fail": fail_count,
        },
        "checks": checks,
        "pending_blockers": pending_blockers,
        "inputs": {
            "contract_root": _rel(contract_root),
            "legacy_contract_root": _rel(legacy_contract_root),
            "i16_root": _rel((ROOT / args.i16_root).resolve()),
            "i17_root": _rel((ROOT / args.i17_root).resolve()),
            "i18_root": _rel((ROOT / args.i18_root).resolve()),
            "sim_v21_path": _rel(sim_v21_path),
            "sim_v22_path": _rel(sim_v22_path),
        },
        "effective_surface_faithfulness_payload": effective_payload,
        "lobe_count_first_wave_status": policy_lock.get("lobe_count_first_wave", {}),
    }

    summary_json_path = reports / "p22_pre_coding_guardrails_smoke_summary_v1.json"
    summary_md_path = reports / "p22_pre_coding_guardrails_smoke_summary_v1.md"
    _write_json(summary_json_path, summary)
    _write_text(summary_md_path, _summary_md(summary))

    artifact_paths = [summary_json_path, summary_md_path]
    manifest = {
        "schema_id": "p22_output_manifest_v1",
        "policy_id": "p22_pre_coding_guardrails_smoke_policy_v1",
        "generated_at_utc": generated_at_utc,
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "phase": "pre_coding_guardrails",
            "non_promotion": True,
        },
        "artifacts": [_rel(path) for path in artifact_paths],
        "artifact_hashes": {_rel(path): _sha256(path) for path in artifact_paths},
        "checks": {
            "guardrails_total": len(checks),
            "guardrails_pass": pass_count,
            "guardrails_pending": pending_count,
            "guardrails_fail": fail_count,
            "suite_status": status,
        },
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)


if __name__ == "__main__":
    main()
