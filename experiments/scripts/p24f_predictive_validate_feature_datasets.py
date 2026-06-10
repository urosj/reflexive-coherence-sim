#!/usr/bin/env python3
"""Validate 24G Phase-1 feature dataset products.

Focus: dataset correctness, mode separation, join integrity, and audit completeness.
"""

from __future__ import annotations

import argparse
import json
import re
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DATASET_FILES = {
    "prepare": "p24g_prepare_feature_dataset_v1.json",
    "prepare_delta": "p24g_prepare_delta_feature_dataset_v1.json",
    "prepare_execute_assessment": "p24g_prepare_execute_assessment_dataset_v1.json",
}

EXPECTED_SCHEMAS = {
    "prepare": "p24g_prepare_feature_dataset_v1",
    "prepare_delta": "p24g_prepare_delta_feature_dataset_v1",
    "prepare_execute_assessment": "p24g_prepare_execute_assessment_dataset_v1",
}

PRE_EXEC_FORBIDDEN_FIELDS = {
    "atlas_primary_class",
    "atlas_tags",
    "strict_status",
    "lane_regime_class",
    "label_context_status",
    "p1_training_eligible_v1",
    "p1_training_exclusion_reason",
    "p2_source_score_band",
    "p2_source_score_value",
}


def _now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object json: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path.resolve())


def _check_pre_execute_leakage(rows: list[dict[str, Any]]) -> tuple[int, list[dict[str, Any]]]:
    violating: list[dict[str, Any]] = []
    for row in rows:
        for key in PRE_EXEC_FORBIDDEN_FIELDS:
            if key in row and row.get(key) is not None:
                violating.append(
                    {
                        "lane_run_key": str(row.get("lane_run_key") or ""),
                        "field": key,
                    }
                )
                if len(violating) >= 50:
                    return len(violating), violating
    return len(violating), violating


def _check_manifest_required_keys(feature_manifest: list[dict[str, Any]]) -> list[str]:
    required = {"feature_name", "source_phase", "requires_baseline_match", "portable", "allowed_modes"}
    errors: list[str] = []
    for i, row in enumerate(feature_manifest):
        missing = sorted(required - set(row.keys()))
        if missing:
            errors.append(f"manifest_row[{i}] missing keys: {missing}")
    return errors


def _check_allowed_modes(dataset_mode: str, feature_manifest: list[dict[str, Any]]) -> list[str]:
    errs: list[str] = []
    for i, row in enumerate(feature_manifest):
        modes = row.get("allowed_modes")
        if not isinstance(modes, list):
            errs.append(f"manifest_row[{i}] allowed_modes not list")
            continue
        if dataset_mode not in [str(m) for m in modes]:
            errs.append(
                f"manifest_row[{i}] feature={row.get('feature_name')} does not allow dataset_mode={dataset_mode}"
            )
    return errs


def _check_lane_normalization(rows: list[dict[str, Any]]) -> dict[str, Any]:
    lane_run_keys = [str(r.get("lane_run_key") or "") for r in rows]
    duplicates = len(lane_run_keys) - len(set(lane_run_keys))

    xi_bad = [str(r.get("lane_run_key") or "") for r in rows if not re.fullmatch(r"\d{3}", str(r.get("xi") or ""))]
    z_bad = [str(r.get("lane_run_key") or "") for r in rows if not re.fullmatch(r"\d{3}", str(r.get("z") or ""))]

    return {
        "run_rows": len(rows),
        "unique_lane_run_keys": len(set(lane_run_keys)),
        "duplicate_lane_run_key_count": duplicates,
        "xi_width3_numeric_violation_count": len(xi_bad),
        "z_width3_numeric_violation_count": len(z_bad),
        "xi_violation_rows": xi_bad[:20],
        "z_violation_rows": z_bad[:20],
    }


def _sample_row(rows: list[dict[str, Any]], predicate) -> dict[str, Any] | None:
    for row in rows:
        if predicate(row):
            return row
    return None


def _walkthrough_rows(assessment_rows: list[dict[str, Any]], delta_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    picks: list[tuple[str, dict[str, Any] | None]] = [
        (
            "a2_cell1_anchor_redistributed_positive",
            _sample_row(
                assessment_rows,
                lambda r: str(r.get("family")) == "cell1" and str(r.get("atlas_primary_class")) == "anchor_redistributed_positive",
            ),
        ),
        (
            "a2_cell1_viable_dark",
            _sample_row(
                assessment_rows,
                lambda r: str(r.get("family")) == "cell1" and str(r.get("atlas_primary_class")) == "viable_dark",
            ),
        ),
        (
            "a2_z2c_residual_dark_near_threshold",
            _sample_row(
                assessment_rows,
                lambda r: str(r.get("family")) == "z2c" and str(r.get("atlas_primary_class")) == "residual_dark_near_threshold",
            ),
        ),
        (
            "a2_s6_prepare_holdout",
            _sample_row(
                assessment_rows,
                lambda r: str(r.get("family")) == "s6" and str(r.get("atlas_primary_class")) == "prepare_holdout",
            ),
        ),
        (
            "b1_cell1_anchorb",
            _sample_row(
                delta_rows,
                lambda r: str(r.get("family")) == "cell1" and str(r.get("anchor")) == "anchorb",
            ),
        ),
    ]

    out: list[dict[str, Any]] = []
    for tag, row in picks:
        if row is None:
            out.append({"tag": tag, "found": False})
            continue
        out.append(
            {
                "tag": tag,
                "found": True,
                "lane_run_key": row.get("lane_run_key"),
                "family": row.get("family"),
                "anchor": row.get("anchor"),
                "xi": row.get("xi"),
                "z": row.get("z"),
                "rerun": row.get("rerun"),
                "p1_training_eligible_v1": row.get("p1_training_eligible_v1"),
                "p1_training_exclusion_reason": row.get("p1_training_exclusion_reason"),
                "atlas_primary_class": row.get("atlas_primary_class"),
                "has_delta_match": row.get("has_delta_match"),
                "distribution_shift_warning": row.get("distribution_shift_warning"),
                "advisory_only": row.get("advisory_only"),
                "support_status": row.get("support_status"),
                "warning_reason_codes": row.get("warning_reason_codes"),
            }
        )
    return out


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dataset-root", required=True, help="Root output directory that contains reports/*.json")
    ap.add_argument("--expected-a2-run-rows", type=int, default=None)
    ap.add_argument("--expected-p1-eligible", type=int, default=None)
    ap.add_argument("--expected-p1-excluded", type=int, default=None)
    ap.add_argument("--expected-execute-lane-2of2", type=int, default=None)
    ap.add_argument("--expected-execute-lane-0of2", type=int, default=None)
    ap.add_argument("--simulate-forbidden-injection", action="store_true")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    return ap.parse_args()


def main() -> None:
    args = parse_args()

    dataset_root = (ROOT / args.dataset_root).resolve()
    reports = dataset_root / "reports"
    if not reports.exists():
        raise FileNotFoundError(f"Missing reports dir: {reports}")

    datasets: dict[str, dict[str, Any]] = {}
    checks: list[dict[str, Any]] = []

    for key, fname in DATASET_FILES.items():
        path = reports / fname
        if not path.exists():
            checks.append({"check": f"dataset_exists::{key}", "status": "fail", "detail": str(path)})
            continue
        payload = _read_json(path)
        datasets[key] = payload
        checks.append({"check": f"dataset_exists::{key}", "status": "pass", "detail": str(path)})

    # Stop early if required datasets missing.
    if set(datasets.keys()) != set(DATASET_FILES.keys()):
        out_json = Path(args.out_json) if args.out_json else reports / "p24g_phase1_dataset_validation_v1.json"
        _write_json(
            out_json,
            {
                "schema_id": "p24g_phase1_dataset_validation_v1",
                "generated_at_utc": _now(),
                "dataset_root": _rel(dataset_root),
                "status": "fail",
                "checks": checks,
            },
        )
        raise SystemExit("Missing required dataset artifacts.")

    # 1) Product separation and schema ids.
    for key, payload in datasets.items():
        schema = str(payload.get("schema_id") or "")
        expected_schema = EXPECTED_SCHEMAS[key]
        checks.append(
            {
                "check": f"schema_id::{key}",
                "status": "pass" if schema == expected_schema else "fail",
                "detail": {"actual": schema, "expected": expected_schema},
            }
        )

    prepare_rows = list(datasets["prepare"].get("run_rows") or [])
    delta_rows = list(datasets["prepare_delta"].get("run_rows") or [])
    assessment_rows = list(datasets["prepare_execute_assessment"].get("run_rows") or [])

    # 2) leakage checks for pre-execute datasets.
    n_v_prep, v_prep = _check_pre_execute_leakage(prepare_rows)
    n_v_delta, v_delta = _check_pre_execute_leakage(delta_rows)
    checks.append({"check": "leakage::prepare", "status": "pass" if n_v_prep == 0 else "fail", "detail": v_prep[:10]})
    checks.append({"check": "leakage::prepare_delta", "status": "pass" if n_v_delta == 0 else "fail", "detail": v_delta[:10]})

    if args.simulate_forbidden_injection and prepare_rows:
        tmp = deepcopy(prepare_rows)
        tmp[0]["atlas_primary_class"] = "__injected__"
        inj_n, _ = _check_pre_execute_leakage(tmp)
        checks.append(
            {
                "check": "leakage_injection_detection",
                "status": "pass" if inj_n > 0 else "fail",
                "detail": {"detected_violations": inj_n},
            }
        )

    # 3) join normalization and duplicate keys.
    for key, rows in (("prepare", prepare_rows), ("prepare_delta", delta_rows), ("assessment", assessment_rows)):
        j = _check_lane_normalization(rows)
        checks.append(
            {
                "check": f"join_integrity::{key}",
                "status": "pass"
                if j["duplicate_lane_run_key_count"] == 0
                and j["xi_width3_numeric_violation_count"] == 0
                and j["z_width3_numeric_violation_count"] == 0
                else "fail",
                "detail": j,
            }
        )

    # 4) feature manifest provenance completeness.
    for key, payload in datasets.items():
        fm = list(payload.get("feature_manifest") or [])
        m_err = _check_manifest_required_keys(fm)
        mode = str(payload.get("mode") or "")
        a_err = _check_allowed_modes(mode, fm)
        checks.append(
            {
                "check": f"feature_manifest::{key}",
                "status": "pass" if not m_err and not a_err else "fail",
                "detail": {"required_key_errors": m_err[:10], "allowed_mode_errors": a_err[:10], "rows": len(fm)},
            }
        )

    # 5) portable/enrichment split checks.
    prep_feature_names = {str(m.get("feature_name")) for m in datasets["prepare"].get("feature_manifest") or []}
    delta_feature_names = {str(m.get("feature_name")) for m in datasets["prepare_delta"].get("feature_manifest") or []}
    assess_feature_names = {
        str(m.get("feature_name")) for m in datasets["prepare_execute_assessment"].get("feature_manifest") or []
    }

    checks.append(
        {
            "check": "portable_vs_enrichment::delta_features_not_in_prepare",
            "status": "pass" if not any(k.startswith("delta_") for k in prep_feature_names) else "fail",
            "detail": "delta_ features present in prepare" if any(k.startswith("delta_") for k in prep_feature_names) else "ok",
        }
    )
    checks.append(
        {
            "check": "portable_vs_enrichment::delta_features_in_delta",
            "status": "pass" if any(k.startswith("delta_") for k in delta_feature_names) else "fail",
            "detail": "ok" if any(k.startswith("delta_") for k in delta_feature_names) else "no delta features found",
        }
    )
    checks.append(
        {
            "check": "portable_vs_enrichment::assessment_has_atlas_fields",
            "status": "pass"
            if {"atlas_primary_class", "lane_regime_class", "strict_status"}.issubset(assess_feature_names)
            else "fail",
            "detail": "ok"
            if {"atlas_primary_class", "lane_regime_class", "strict_status"}.issubset(assess_feature_names)
            else "missing atlas fields",
        }
    )

    # 6) inclusion/exclusion expectations.
    assessment_audit = (datasets["prepare_execute_assessment"].get("audits") or {}).get("assessment_enrichment_audit") or {}
    rows_total = int(assessment_audit.get("rows_total") or -1)
    p1_eligible = int(assessment_audit.get("rows_p1_eligible") or -1)
    p1_excluded = int(assessment_audit.get("rows_p1_excluded") or -1)

    checks.append(
        {
            "check": "assessment_inclusion_counts_present",
            "status": "pass" if rows_total >= 0 and p1_eligible >= 0 and p1_excluded >= 0 else "fail",
            "detail": {
                "rows_total": rows_total,
                "rows_p1_eligible": p1_eligible,
                "rows_p1_excluded": p1_excluded,
                "p1_exclusion_counts": assessment_audit.get("p1_exclusion_counts"),
            },
        }
    )

    if args.expected_a2_run_rows is not None:
        checks.append(
            {
                "check": "assessment_inclusion_expected::rows_total",
                "status": "pass" if rows_total == args.expected_a2_run_rows else "fail",
                "detail": {"actual": rows_total, "expected": args.expected_a2_run_rows},
            }
        )
    if args.expected_p1_eligible is not None:
        checks.append(
            {
                "check": "assessment_inclusion_expected::rows_p1_eligible",
                "status": "pass" if p1_eligible == args.expected_p1_eligible else "fail",
                "detail": {"actual": p1_eligible, "expected": args.expected_p1_eligible},
            }
        )
    if args.expected_p1_excluded is not None:
        checks.append(
            {
                "check": "assessment_inclusion_expected::rows_p1_excluded",
                "status": "pass" if p1_excluded == args.expected_p1_excluded else "fail",
                "detail": {"actual": p1_excluded, "expected": args.expected_p1_excluded},
            }
        )

    # 7) delta contract/matching.
    delta_audits = datasets["prepare_delta"].get("audits") or {}
    delta_enrich = delta_audits.get("delta_enrichment_audit") or {}
    delta_contract = delta_audits.get("delta_contract") or {}
    checks.append(
        {
            "check": "delta_contract_present",
            "status": "pass" if delta_contract.get("sign_convention") == "target_minus_baseline" else "fail",
            "detail": delta_contract,
        }
    )
    checks.append(
        {
            "check": "delta_matching_audit_present",
            "status": "pass" if isinstance(delta_enrich.get("rows_without_delta_match"), int) else "fail",
            "detail": delta_enrich,
        }
    )

    # 8) assessment known strict counts (optional).
    label_summary = (datasets["prepare_execute_assessment"].get("audits") or {}).get("assessment_label_summary") or {}
    strict_counts = label_summary.get("strict_status_counts_execute_lane") or {}
    if args.expected_execute_lane_2of2 is not None:
        checks.append(
            {
                "check": "assessment_strict_counts_expected::2/2",
                "status": "pass" if int(strict_counts.get("2/2", 0)) == args.expected_execute_lane_2of2 else "fail",
                "detail": {"actual": int(strict_counts.get("2/2", 0)), "expected": args.expected_execute_lane_2of2},
            }
        )
    if args.expected_execute_lane_0of2 is not None:
        checks.append(
            {
                "check": "assessment_strict_counts_expected::0/2",
                "status": "pass" if int(strict_counts.get("0/2", 0)) == args.expected_execute_lane_0of2 else "fail",
                "detail": {"actual": int(strict_counts.get("0/2", 0)), "expected": args.expected_execute_lane_0of2},
            }
        )

    # 9) support-distance metadata persistence.
    for key in ("prepare", "prepare_delta", "prepare_execute_assessment"):
        sd = datasets[key].get("support_distance_diagnostics") or {}
        ok = (
            sd.get("training_p95_nn_distance") is not None
            and isinstance(sd.get("feature_support_ranges_q01_q99"), dict)
            and isinstance(sd.get("support_counts_family"), dict)
            and isinstance(sd.get("support_counts_anchor"), dict)
            and isinstance(sd.get("support_counts_family_anchor"), dict)
        )
        checks.append(
            {
                "check": f"support_metadata::{key}",
                "status": "pass" if ok else "fail",
                "detail": {
                    "training_p95_nn_distance": sd.get("training_p95_nn_distance"),
                    "feature_support_ranges_keys": len(sd.get("feature_support_ranges_q01_q99") or {}),
                },
            }
        )

    # 10) audit metadata completeness.
    for key, payload in datasets.items():
        policies = payload.get("policies") or {}
        complete = True
        missing = []
        for pkey, pobj in policies.items():
            for req in ("policy_id", "schema_id", "version", "content_hash_sha256"):
                if not pobj.get(req):
                    complete = False
                    missing.append(f"{pkey}:{req}")
        checks.append(
            {
                "check": f"policy_refs_complete::{key}",
                "status": "pass" if complete else "fail",
                "detail": {"missing": missing[:20]},
            }
        )

    walkthrough = _walkthrough_rows(assessment_rows=assessment_rows, delta_rows=delta_rows)

    n_fail = sum(1 for c in checks if c.get("status") == "fail")
    status = "pass" if n_fail == 0 else "fail"

    out_payload = {
        "schema_id": "p24g_phase1_dataset_validation_v1",
        "generated_at_utc": _now(),
        "dataset_root": _rel(dataset_root),
        "status": status,
        "check_counts": {
            "total": len(checks),
            "pass": sum(1 for c in checks if c.get("status") == "pass"),
            "fail": n_fail,
        },
        "checks": checks,
        "walkthrough_rows": walkthrough,
    }

    out_json = Path(args.out_json) if args.out_json else reports / "p24g_phase1_dataset_validation_v1.json"
    if not out_json.is_absolute():
        out_json = (ROOT / out_json).resolve()
    _write_json(out_json, out_payload)

    lines: list[str] = []
    lines.append("# p24g_phase1_dataset_validation_v1")
    lines.append("")
    lines.append(f"- generated_at_utc: {_now()}")
    lines.append(f"- dataset_root: `{_rel(dataset_root)}`")
    lines.append(f"- status: `{status}`")
    lines.append(f"- checks: {out_payload['check_counts']['pass']}/{out_payload['check_counts']['total']} passed")
    lines.append("")
    lines.append("## Findings")
    for c in checks:
        lines.append(f"- [{c['status']}] {c['check']}")
    lines.append("")
    lines.append("## Walkthrough")
    for w in walkthrough:
        lines.append(f"- {w}")
    lines.append("")

    out_md = Path(args.out_md) if args.out_md else reports / "p24g_phase1_dataset_validation_v1.md"
    if not out_md.is_absolute():
        out_md = (ROOT / out_md).resolve()
    _write_text(out_md, "\n".join(lines))

    print(f"status={status}")
    print(f"checks_total={out_payload['check_counts']['total']}")
    print(f"checks_fail={out_payload['check_counts']['fail']}")
    print(f"out_json={out_json}")
    print(f"out_md={out_md}")


if __name__ == "__main__":
    main()
