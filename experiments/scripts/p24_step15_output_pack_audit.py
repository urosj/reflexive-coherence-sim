#!/usr/bin/env python3
"""Step-15 closure helper: audit canonical campaign outputs and emit envelope/cell buckets.

This script is intentionally post-run and contract-facing:
- verifies canonical output pack presence for every detected campaign root,
- emits `p24_envelope_cell_summary_v1.json` per campaign root,
- reports whether required envelope/cell buckets are present (no silent omission).
"""

from __future__ import annotations

import argparse
import glob
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CAMPAIGN_SUMMARY_GLOB = "outputs/p24/S0*/**/p24_campaign_summary_v1.json"
DEFAULT_OUT_REPORT = "outputs/p24/S031-p24-step15-output-pack-closure-2026-03-31-r1/reports/p24_step15_output_pack_audit_report_v1.json"
DEFAULT_BUCKET_SCHEMA = "experiments/schemas/p24/p24_envelope_cell_summary_schema_v1.json"

REQUIRED_OUTPUT_FILES = [
    "p24_campaign_summary_v1.json",
    "p24_stage_rows_v1.jsonl",
    "p24_verdict_rows_v1.jsonl",
    "p24_manifest_v1.json",
    "file_hashes.sha256",
]

STAGE_STATUS_ENUM = ["pass", "downgrade", "insufficient_evidence", "blocked"]
LADDER_ENUM = [
    "L0_no_organized_object",
    "L1_growing_object",
    "L2_structured_mature_parent",
    "L3_differentiated_parent",
    "L4_semantic_bifurcation_activation",
    "L5_topology_supported_separation_candidate",
    "L6_redistribution_success_regime",
    "L7_autonomous_daughter_candidate",
]
ENVELOPE_BUCKETS_REQUIRED = ["adapt3", "adapt50", "mixed", "unknown"]
CELL_BUCKETS_REQUIRED = ["cell1", "cell4", "negative_control", "synthetic", "unknown"]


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


def _infer_cell(unit_id: str) -> str:
    s = str(unit_id or "")
    m = re.search(r"(cell\d+)", s)
    if m:
        return m.group(1)
    if "negative_control" in s:
        return "negative_control"
    if "synth" in s:
        return "synthetic"
    return "unknown"


def _infer_envelope(unit_id: str, startup_envs: list[str]) -> str:
    s = str(unit_id or "")
    m = re.search(r"(adapt\d+)", s)
    if m:
        return m.group(1)
    envs = [str(v) for v in startup_envs if str(v)]
    if len(envs) == 1:
        return envs[0]
    if len(envs) > 1:
        return "mixed"
    return "unknown"


def _empty_status_counter() -> dict[str, int]:
    return {k: 0 for k in STAGE_STATUS_ENUM}


def _empty_ladder_counter() -> dict[str, int]:
    return {k: 0 for k in LADDER_ENUM}


def _validate_summary_shape(summary: dict[str, Any], schema: dict[str, Any]) -> bool:
    # Lightweight fail-closed validation that does not depend on external jsonschema package.
    required = [str(v) for v in (schema.get("required") or [])]
    return all(k in summary for k in required)


def _campaign_roots_from_glob(glob_pattern: str) -> list[Path]:
    matches = sorted(glob.glob(str(_resolve(glob_pattern)), recursive=True))
    roots = sorted({str(Path(p).resolve().parent) for p in matches})
    return [Path(p) for p in roots]


def _emit_bucket_summary_for_campaign(
    campaign_root: Path,
    bucket_schema: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    summary_path = campaign_root / "p24_campaign_summary_v1.json"
    stage_rows_path = campaign_root / "p24_stage_rows_v1.jsonl"
    verdict_rows_path = campaign_root / "p24_verdict_rows_v1.jsonl"

    campaign_summary = _read_json(summary_path)
    stage_rows = _read_jsonl(stage_rows_path)
    verdict_rows = _read_jsonl(verdict_rows_path)

    startup_envs = [str(v) for v in (campaign_summary.get("startup_packet", {}).get("selected_envelopes") or [])]
    campaign_id = str(campaign_summary.get("campaign_id") or "")

    campaign_id_to_unit: dict[str, str] = {}
    for row in verdict_rows:
        cid = str(row.get("campaign_id") or "")
        uid = str(row.get("verdict_unit_id") or "")
        if cid and uid and cid not in campaign_id_to_unit:
            campaign_id_to_unit[cid] = uid

    stage_by_env = {k: _empty_status_counter() for k in ENVELOPE_BUCKETS_REQUIRED}
    stage_by_cell = {k: _empty_status_counter() for k in CELL_BUCKETS_REQUIRED}
    verdict_by_env = {k: _empty_ladder_counter() for k in ENVELOPE_BUCKETS_REQUIRED}
    verdict_by_cell = {k: _empty_ladder_counter() for k in CELL_BUCKETS_REQUIRED}

    for row in stage_rows:
        cid = str(row.get("campaign_id") or "")
        uid = campaign_id_to_unit.get(cid, "")
        env = _infer_envelope(uid, startup_envs)
        cell = _infer_cell(uid)
        status = str(row.get("stage_status") or "")
        if env not in stage_by_env:
            env = "unknown"
        if cell not in stage_by_cell:
            cell = "unknown"
        if status in stage_by_env[env]:
            stage_by_env[env][status] += 1
            stage_by_cell[cell][status] += 1

    for row in verdict_rows:
        uid = str(row.get("verdict_unit_id") or "")
        env = _infer_envelope(uid, startup_envs)
        cell = _infer_cell(uid)
        ladder = str(row.get("ladder_class") or "")
        if env not in verdict_by_env:
            env = "unknown"
        if cell not in verdict_by_cell:
            cell = "unknown"
        if ladder in verdict_by_env[env]:
            verdict_by_env[env][ladder] += 1
            verdict_by_cell[cell][ladder] += 1

    omitted_bucket_ids: list[str] = []
    for env in ENVELOPE_BUCKETS_REQUIRED:
        if env not in stage_by_env or env not in verdict_by_env:
            omitted_bucket_ids.append(f"envelope:{env}")
    for cell in CELL_BUCKETS_REQUIRED:
        if cell not in stage_by_cell or cell not in verdict_by_cell:
            omitted_bucket_ids.append(f"cell:{cell}")

    # Also require all startup envelopes to map to an emitted envelope bucket.
    for env in startup_envs:
        if env and env not in stage_by_env:
            omitted_bucket_ids.append(f"startup_envelope_missing:{env}")

    bucket_summary = {
        "schema_id": "p24_envelope_cell_summary_schema_v1",
        "policy_id": "p24_campaign_contract_v1",
        "generated_at_utc": _now_utc_iso(),
        "campaign_id": campaign_id,
        "campaign_root": str(campaign_root.relative_to(ROOT)),
        "startup_envelopes_declared": startup_envs,
        "bucket_contract": {
            "envelope_buckets_required": list(ENVELOPE_BUCKETS_REQUIRED),
            "cell_buckets_required": list(CELL_BUCKETS_REQUIRED),
            "stage_status_enum": list(STAGE_STATUS_ENUM),
            "ladder_class_enum": list(LADDER_ENUM),
        },
        "stage_status_counts_by_envelope": stage_by_env,
        "stage_status_counts_by_cell": stage_by_cell,
        "verdict_ladder_counts_by_envelope": verdict_by_env,
        "verdict_ladder_counts_by_cell": verdict_by_cell,
        "omitted_bucket_ids": sorted(set(omitted_bucket_ids)),
        "all_required_buckets_emitted": len(set(omitted_bucket_ids)) == 0,
    }

    if not _validate_summary_shape(bucket_summary, bucket_schema):
        errors.append("BUCKET_SUMMARY_SCHEMA_REQUIRED_FIELDS_MISSING")

    _write_json(campaign_root / "p24_envelope_cell_summary_v1.json", bucket_summary)
    return bucket_summary, errors


def run(
    *,
    campaign_summary_glob: str,
    out_report_path: Path,
    bucket_schema_path: Path,
) -> Path:
    bucket_schema = _read_json(bucket_schema_path)
    campaign_roots = _campaign_roots_from_glob(campaign_summary_glob)

    rows: list[dict[str, Any]] = []
    all_pass = True

    for campaign_root in campaign_roots:
        missing_outputs = [name for name in REQUIRED_OUTPUT_FILES if not (campaign_root / name).is_file()]
        canonical_outputs_present = len(missing_outputs) == 0

        bucket_summary_errors: list[str] = []
        bucket_summary = None
        if canonical_outputs_present:
            bucket_summary, bucket_summary_errors = _emit_bucket_summary_for_campaign(
                campaign_root=campaign_root,
                bucket_schema=bucket_schema,
            )
        else:
            bucket_summary_errors.append("CANONICAL_OUTPUTS_MISSING")

        bucket_summary_path = campaign_root / "p24_envelope_cell_summary_v1.json"
        bucket_summary_written = bucket_summary_path.is_file()
        bucket_required_emitted = bool(bucket_summary and bucket_summary.get("all_required_buckets_emitted"))

        row_pass = canonical_outputs_present and bucket_summary_written and bucket_required_emitted and not bucket_summary_errors
        all_pass = all_pass and row_pass
        rows.append(
            {
                "campaign_root": str(campaign_root.relative_to(ROOT)),
                "canonical_outputs_present": canonical_outputs_present,
                "missing_outputs": missing_outputs,
                "bucket_summary_path": str(bucket_summary_path.relative_to(ROOT)),
                "bucket_summary_written": bucket_summary_written,
                "bucket_required_emitted": bucket_required_emitted,
                "bucket_summary_errors": bucket_summary_errors,
                "pass": row_pass,
            }
        )

    envelope_totals = Counter()
    cell_totals = Counter()
    for row in rows:
        p = _resolve(row["bucket_summary_path"])
        if not p.is_file():
            continue
        b = _read_json(p)
        for env, counts in (b.get("verdict_ladder_counts_by_envelope") or {}).items():
            envelope_totals[env] += int(sum(int(v) for v in (counts or {}).values()))
        for cell, counts in (b.get("verdict_ladder_counts_by_cell") or {}).items():
            cell_totals[cell] += int(sum(int(v) for v in (counts or {}).values()))

    report = {
        "schema_id": "p24_step15_output_pack_audit_report_v1",
        "policy_id": "p24_campaign_contract_v1",
        "generated_at_utc": _now_utc_iso(),
        "campaign_summary_glob": campaign_summary_glob,
        "campaign_count": len(rows),
        "all_pass": all_pass,
        "required_output_files": list(REQUIRED_OUTPUT_FILES),
        "rows": rows,
        "aggregate_bucket_coverage": {
            "envelope_verdict_totals": {k: int(v) for k, v in sorted(envelope_totals.items())},
            "cell_verdict_totals": {k: int(v) for k, v in sorted(cell_totals.items())},
        },
    }
    _write_json(out_report_path, report)
    return out_report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign-summary-glob", default=DEFAULT_CAMPAIGN_SUMMARY_GLOB)
    ap.add_argument("--bucket-schema-path", default=DEFAULT_BUCKET_SCHEMA)
    ap.add_argument("--out-report-path", default=DEFAULT_OUT_REPORT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        campaign_summary_glob=str(args.campaign_summary_glob),
        bucket_schema_path=_resolve(str(args.bucket_schema_path)),
        out_report_path=_resolve(str(args.out_report_path)),
    )
    payload = _read_json(out)
    print(str(out))
    print(f"all_pass={payload.get('all_pass')}")
    raise SystemExit(0 if payload.get("all_pass") else 2)


if __name__ == "__main__":
    main()
