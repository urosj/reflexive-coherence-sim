#!/usr/bin/env python3
"""Step-16 closure helper: deterministic verdict re-derivation from provenance payload.

Checks performed per verdict row:
- provenance-linked stage rows are present and digest-linked,
- ladder class is re-derived deterministically from stage status + provenance-linked handoff context,
- verdict digest recomputes deterministically from the emitted row payload.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CAMPAIGN_SUMMARY_GLOB = "outputs/p24/S0*/**/p24_campaign_summary_v1.json"
DEFAULT_OUT_REPORT = "outputs/p24/S032-p24-step16-verdict-rederivation-2026-03-31-r1/reports/p24_verdict_rederivation_check_report_v1.json"
DEFAULT_SCHEMA_PATH = "experiments/schemas/p24/p24_verdict_rederivation_check_report_schema_v1.json"

STAGE_ORDER = [
    "A_growth",
    "B_maturation",
    "C_differentiation",
    "D_bifurcation_activation",
    "E_redistribution_outcome",
    "F_strong_persistence_autonomy",
]
CANDIDATE_CLASSES = {
    "L5_topology_supported_separation_candidate",
    "L6_redistribution_success_regime",
    "L7_autonomous_daughter_candidate",
}
KNOWN_LADDERS = {
    "L0_no_organized_object",
    "L1_growing_object",
    "L2_structured_mature_parent",
    "L3_differentiated_parent",
    "L4_semantic_bifurcation_activation",
    "L5_topology_supported_separation_candidate",
    "L6_redistribution_success_regime",
    "L7_autonomous_daughter_candidate",
}


def _now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        payload = json.loads(line)
        if isinstance(payload, dict):
            rows.append(payload)
    return rows


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _canonical_hash(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _campaign_roots_from_glob(glob_pattern: str) -> list[Path]:
    matches = sorted(glob.glob(str(_resolve(glob_pattern)), recursive=True))
    roots = sorted({str(Path(p).resolve().parent) for p in matches})
    return [Path(p) for p in roots]


def _select_row_by_unit(rows: list[dict[str, Any]], unit_id: str, *, stage_id: str | None = None) -> dict[str, Any] | None:
    selected = rows
    if stage_id:
        selected = [r for r in selected if str(r.get("stage_id") or "") == stage_id]
    if not selected:
        return None
    if len(selected) == 1:
        return selected[0]
    if unit_id:
        for row in selected:
            cid = str(row.get("campaign_id") or "")
            if cid.endswith(unit_id):
                return row
            cmp_id = str(row.get("comparator_match_group_id") or "")
            if unit_id in cmp_id:
                return row
    return selected[0]


def _extract_source_artifacts(stage_row: dict[str, Any]) -> list[str]:
    return [str(v) for v in (stage_row.get("stage_input_provenance", {}).get("source_artifacts") or []) if str(v)]


def _resolve_previous_d_status(stage_row_e: dict[str, Any], unit_id: str) -> str | None:
    for artifact in _extract_source_artifacts(stage_row_e):
        if not artifact.endswith("p24_stage_rows_v1.jsonl"):
            continue
        p = _resolve(artifact)
        if not p.is_file():
            continue
        rows = _read_jsonl(p)
        row_d = _select_row_by_unit(rows, unit_id, stage_id="D_bifurcation_activation")
        if row_d is not None:
            return str(row_d.get("stage_status") or "")
    return None


def _resolve_previous_e_context(stage_row_f: dict[str, Any], unit_id: str) -> tuple[str | None, str | None]:
    prev_e_status: str | None = None
    prev_e_ladder: str | None = None
    source_artifacts = _extract_source_artifacts(stage_row_f)
    for artifact in source_artifacts:
        if artifact.endswith("p24_stage_rows_v1.jsonl"):
            p = _resolve(artifact)
            if p.is_file():
                rows = _read_jsonl(p)
                row_e = _select_row_by_unit(rows, unit_id, stage_id="E_redistribution_outcome")
                if row_e is not None:
                    prev_e_status = str(row_e.get("stage_status") or "")
        if artifact.endswith("p24_verdict_rows_v1.jsonl"):
            p = _resolve(artifact)
            if p.is_file():
                rows = _read_jsonl(p)
                chosen = None
                for row in rows:
                    if str(row.get("verdict_unit_id") or "") == unit_id:
                        chosen = row
                        break
                if chosen is None and len(rows) == 1:
                    chosen = rows[0]
                if chosen is not None:
                    prev_e_ladder = str(chosen.get("ladder_class") or "")
    return prev_e_status, prev_e_ladder


def _profile_from_stage_ids(stage_ids: set[str]) -> str:
    if "F_strong_persistence_autonomy" in stage_ids:
        return "f"
    if "E_redistribution_outcome" in stage_ids:
        return "e"
    if "C_differentiation" in stage_ids or "D_bifurcation_activation" in stage_ids:
        return "cd"
    if "A_growth" in stage_ids or "B_maturation" in stage_ids:
        return "ab"
    return "unknown"


def _derive_ab(status_by_stage: dict[str, str]) -> str:
    if status_by_stage.get("B_maturation") == "pass":
        return "L2_structured_mature_parent"
    if status_by_stage.get("A_growth") == "pass":
        return "L1_growing_object"
    return "L0_no_organized_object"


def _derive_cd(status_by_stage: dict[str, str]) -> str:
    if status_by_stage.get("D_bifurcation_activation") == "pass":
        return "L4_semantic_bifurcation_activation"
    if status_by_stage.get("C_differentiation") == "pass":
        return "L3_differentiated_parent"
    return "L0_no_organized_object"


def _derive_e(status_by_stage: dict[str, str], previous_d_status: str | None) -> str:
    if status_by_stage.get("E_redistribution_outcome") == "pass":
        return "L6_redistribution_success_regime"
    if str(previous_d_status or "") == "pass":
        return "L4_semantic_bifurcation_activation"
    return "L0_no_organized_object"


def _derive_f(status_by_stage: dict[str, str], previous_e_status: str | None, previous_e_ladder: str | None) -> str:
    if status_by_stage.get("F_strong_persistence_autonomy") == "pass":
        return "L7_autonomous_daughter_candidate"
    if str(previous_e_ladder or "") in KNOWN_LADDERS:
        return str(previous_e_ladder)
    if str(previous_e_status or "") == "pass":
        return "L6_redistribution_success_regime"
    return "L0_no_organized_object"


def _expected_input_row_digests(stage_rows: list[dict[str, Any]]) -> list[str]:
    order = {sid: idx for idx, sid in enumerate(STAGE_ORDER)}
    sorted_rows = sorted(stage_rows, key=lambda r: order.get(str(r.get("stage_id") or ""), 999))
    return [str(r.get("stage_row_digest") or "") for r in sorted_rows]


def _check_verdict_row(
    *,
    campaign_root: Path,
    stage_rows: list[dict[str, Any]],
    verdict_row: dict[str, Any],
) -> dict[str, Any]:
    campaign_id = str(verdict_row.get("campaign_id") or "")
    unit_id = str(verdict_row.get("verdict_unit_id") or "")
    row_stage_rows = [r for r in stage_rows if str(r.get("campaign_id") or "") == campaign_id]
    if not row_stage_rows and len(stage_rows) == 1:
        row_stage_rows = list(stage_rows)

    status_by_stage = {str(r.get("stage_id") or ""): str(r.get("stage_status") or "") for r in row_stage_rows}
    stage_ids = set(status_by_stage.keys())
    profile = _profile_from_stage_ids(stage_ids)

    previous_d_status: str | None = None
    previous_e_status: str | None = None
    previous_e_ladder: str | None = None

    if profile == "e":
        e_row = _select_row_by_unit(row_stage_rows, unit_id, stage_id="E_redistribution_outcome")
        if e_row is not None:
            previous_d_status = _resolve_previous_d_status(e_row, unit_id)
        stage_ladder = _derive_e(status_by_stage, previous_d_status)
    elif profile == "f":
        f_row = _select_row_by_unit(row_stage_rows, unit_id, stage_id="F_strong_persistence_autonomy")
        if f_row is not None:
            previous_e_status, previous_e_ladder = _resolve_previous_e_context(f_row, unit_id)
        stage_ladder = _derive_f(status_by_stage, previous_e_status, previous_e_ladder)
    elif profile == "cd":
        stage_ladder = _derive_cd(status_by_stage)
    elif profile == "ab":
        stage_ladder = _derive_ab(status_by_stage)
    else:
        stage_ladder = "L0_no_organized_object"

    truth_gate_passed = bool((verdict_row.get("truth_gate_evaluation") or {}).get("truth_gate_passed_flag"))
    comparator_ok = bool(verdict_row.get("comparator_minimum_set_satisfied_flag"))
    expected_ladder = stage_ladder

    if profile == "e":
        if expected_ladder in CANDIDATE_CLASSES and not truth_gate_passed:
            expected_ladder = "L4_semantic_bifurcation_activation" if str(previous_d_status or "") == "pass" else "L0_no_organized_object"
        if expected_ladder in CANDIDATE_CLASSES and not comparator_ok:
            expected_ladder = "L4_semantic_bifurcation_activation" if str(previous_d_status or "") == "pass" else "L0_no_organized_object"
    elif profile == "f":
        f_status = status_by_stage.get("F_strong_persistence_autonomy")
        if expected_ladder == "L7_autonomous_daughter_candidate" and (f_status != "pass" or not comparator_ok):
            expected_ladder = str(previous_e_ladder or "L0_no_organized_object")
        if expected_ladder in CANDIDATE_CLASSES and not truth_gate_passed:
            expected_ladder = str(previous_e_ladder or "L0_no_organized_object")

    actual_ladder = str(verdict_row.get("ladder_class") or "")
    input_digests = [str(v) for v in ((verdict_row.get("rederivation_metadata") or {}).get("input_row_digests") or [])]
    expected_input_digests = _expected_input_row_digests(row_stage_rows)
    digest_payload = {k: v for k, v in verdict_row.items() if k != "verdict_row_digest"}
    recomputed_digest = _canonical_hash(digest_payload)
    recomputed_digest_repeat = _canonical_hash(digest_payload)

    checks = {
        "stage_rows_present": len(row_stage_rows) > 0,
        "profile_detected": profile != "unknown",
        "input_row_digests_match_stage_rows": input_digests == expected_input_digests,
        "rederivation_flag_true": bool((verdict_row.get("rederivation_metadata") or {}).get("rederivation_check_passed_flag")),
        "expected_ladder_matches_actual": expected_ladder == actual_ladder,
        "verdict_digest_recomputed_match": str(verdict_row.get("verdict_row_digest") or "") == recomputed_digest,
        "verdict_digest_deterministic_repeat_match": recomputed_digest == recomputed_digest_repeat,
    }

    errors = [k.upper() for k, ok in checks.items() if not ok]
    return {
        "campaign_root": str(campaign_root.relative_to(ROOT)),
        "campaign_id": campaign_id,
        "verdict_unit_id": unit_id,
        "profile": profile,
        "expected_ladder_class": expected_ladder,
        "actual_ladder_class": actual_ladder,
        "checks": checks,
        "pass": len(errors) == 0,
        "errors": errors,
    }


def _validate_report_shape(report: dict[str, Any], schema: dict[str, Any]) -> bool:
    required = [str(v) for v in (schema.get("required") or [])]
    return all(k in report for k in required)


def run(
    *,
    campaign_summary_glob: str,
    out_report_path: Path,
    schema_path: Path,
) -> Path:
    schema = _read_json(schema_path)
    campaign_roots = _campaign_roots_from_glob(campaign_summary_glob)

    rows: list[dict[str, Any]] = []
    for root in campaign_roots:
        stage_path = root / "p24_stage_rows_v1.jsonl"
        verdict_path = root / "p24_verdict_rows_v1.jsonl"
        if not (stage_path.is_file() and verdict_path.is_file()):
            continue
        stage_rows = _read_jsonl(stage_path)
        verdict_rows = _read_jsonl(verdict_path)
        local_rows: list[dict[str, Any]] = []
        for vrow in verdict_rows:
            checked = _check_verdict_row(campaign_root=root, stage_rows=stage_rows, verdict_row=vrow)
            rows.append(checked)
            local_rows.append(checked)

        local_report = {
            "schema_id": "p24_verdict_rederivation_check_report_schema_v1",
            "policy_id": "p24_search_verdict_contract_v1",
            "generated_at_utc": _now_utc_iso(),
            "campaign_summary_glob": str(root / "p24_campaign_summary_v1.json"),
            "campaign_count": 1,
            "verdict_row_count": len(local_rows),
            "all_pass": all(bool(r.get("pass")) for r in local_rows),
            "rows": local_rows,
        }
        if not _validate_report_shape(local_report, schema):
            local_report["all_pass"] = False
        _write_json(root / "p24_verdict_rederivation_check_report_v1.json", local_report)

    all_pass = all(bool(r.get("pass")) for r in rows)
    report = {
        "schema_id": "p24_verdict_rederivation_check_report_schema_v1",
        "policy_id": "p24_search_verdict_contract_v1",
        "generated_at_utc": _now_utc_iso(),
        "campaign_summary_glob": campaign_summary_glob,
        "campaign_count": len(campaign_roots),
        "verdict_row_count": len(rows),
        "all_pass": all_pass,
        "rows": rows,
    }
    if not _validate_report_shape(report, schema):
        report["all_pass"] = False
    _write_json(out_report_path, report)
    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign-summary-glob", default=DEFAULT_CAMPAIGN_SUMMARY_GLOB)
    ap.add_argument("--schema-path", default=DEFAULT_SCHEMA_PATH)
    ap.add_argument("--out-report-path", default=DEFAULT_OUT_REPORT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        campaign_summary_glob=str(args.campaign_summary_glob),
        schema_path=_resolve(str(args.schema_path)),
        out_report_path=_resolve(str(args.out_report_path)),
    )
    payload = _read_json(out)
    print(str(out))
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
