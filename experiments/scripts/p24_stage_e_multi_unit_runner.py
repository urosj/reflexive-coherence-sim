#!/usr/bin/env python3
"""Run P24 Stage-E runner for multiple units in one command and aggregate outputs.

Purpose:
- deterministic unit ordering in one run,
- consolidated E stage/verdict/comparator/rejection/redistribution rows,
- minimal aggregation layer without changing single-unit schema contracts.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign-id", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--row-ids", required=True, help="Comma-separated row ids.")

    ap.add_argument("--startup-packet-path", required=True)
    ap.add_argument("--taxonomy-rows-path", required=True)
    ap.add_argument("--primitive-rows-path", required=True)
    ap.add_argument("--reinforcement-rows-path", required=True)
    ap.add_argument("--reinforcement-regime-summary-path", required=True)
    ap.add_argument("--persistence-summary-path", required=True)
    ap.add_argument(
        "--stage-d-rows-path",
        help="Single Stage-D rows path used for all row ids.",
    )
    ap.add_argument(
        "--stage-d-rows-path-pattern",
        help="Stage-D rows path pattern containing {row_id}; used when per-row Stage-D files differ.",
    )

    ap.add_argument(
        "--runner-path",
        default="experiments/scripts/p24_stage_e_redistribution_runner.py",
    )
    ap.add_argument("--allow-overwrite", action="store_true", default=True)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    if not args.stage_d_rows_path and not args.stage_d_rows_path_pattern:
        raise SystemExit("Provide --stage-d-rows-path or --stage-d-rows-path-pattern")

    out_root = (ROOT / args.out_root).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    units_root = out_root / "units"
    units_root.mkdir(parents=True, exist_ok=True)
    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    row_ids = sorted({r.strip() for r in args.row_ids.split(",") if r.strip()})
    if not row_ids:
        raise SystemExit("No row ids provided.")

    runner = (ROOT / args.runner_path).resolve()
    if not runner.exists():
        raise SystemExit(f"Runner not found: {runner}")

    unit_records: list[dict] = []
    stage_rows: list[dict] = []
    verdict_rows: list[dict] = []
    comparator_rows: list[dict] = []
    rejected_rows: list[dict] = []
    redistribution_rows: list[dict] = []

    for row_id in row_ids:
        unit_campaign = f"{args.campaign_id}__{row_id}"
        unit_out = units_root / row_id
        if args.stage_d_rows_path_pattern:
            stage_d_rows_path = args.stage_d_rows_path_pattern.format(row_id=row_id)
        else:
            stage_d_rows_path = str(args.stage_d_rows_path)
        cmd = [
            "python3",
            str(runner),
            "--campaign-id",
            unit_campaign,
            "--out-root",
            str(unit_out),
            "--startup-packet-path",
            args.startup_packet_path,
            "--taxonomy-rows-path",
            args.taxonomy_rows_path,
            "--primitive-rows-path",
            args.primitive_rows_path,
            "--reinforcement-rows-path",
            args.reinforcement_rows_path,
            "--reinforcement-regime-summary-path",
            args.reinforcement_regime_summary_path,
            "--persistence-summary-path",
            args.persistence_summary_path,
            "--stage-d-rows-path",
            stage_d_rows_path,
            "--row-id",
            row_id,
        ]
        if args.allow_overwrite:
            cmd.append("--allow-overwrite")
        subprocess.run(cmd, check=True, cwd=str(ROOT))

        s_rows = _load_jsonl(unit_out / "p24_stage_rows_v1.jsonl")
        v_rows = _load_jsonl(unit_out / "p24_verdict_rows_v1.jsonl")
        c_rows = _load_jsonl(unit_out / "p24_candidate_vs_nearby_miss_rows_v1.jsonl")
        r_rows = _load_jsonl(unit_out / "p24_rejected_regimes_v1.jsonl")
        rd_rows = _load_jsonl(unit_out / "p24_redistribution_decision_rows_v1.jsonl")
        stage_rows.extend(s_rows)
        verdict_rows.extend(v_rows)
        comparator_rows.extend(c_rows)
        rejected_rows.extend(r_rows)
        redistribution_rows.extend(rd_rows)
        unit_records.append(
            {
                "row_id": row_id,
                "unit_campaign_id": unit_campaign,
                "unit_out_root": str(unit_out.relative_to(ROOT)),
                "stage_row_count": len(s_rows),
                "verdict_row_count": len(v_rows),
                "redistribution_row_count": len(rd_rows),
            }
        )

    stage_rows = sorted(stage_rows, key=lambda r: (str(r.get("comparator_match_group_id") or ""), str(r.get("stage_id") or "")))
    verdict_rows = sorted(verdict_rows, key=lambda r: str(r.get("verdict_unit_id") or ""))
    comparator_rows = sorted(comparator_rows, key=lambda r: (str(r.get("candidate_id") or ""), str(r.get("stage_id") or "")))
    rejected_rows = sorted(rejected_rows, key=lambda r: (str(r.get("rejection_id") or ""), str(r.get("stage_id") or "")))
    redistribution_rows = sorted(redistribution_rows, key=lambda r: (str(r.get("row_id") or ""), str(r.get("stage_id") or "")))

    _write_jsonl(out_root / "p24_stage_rows_v1.jsonl", stage_rows)
    _write_jsonl(out_root / "p24_verdict_rows_v1.jsonl", verdict_rows)
    _write_jsonl(out_root / "p24_candidate_vs_nearby_miss_rows_v1.jsonl", comparator_rows)
    _write_jsonl(out_root / "p24_rejected_regimes_v1.jsonl", rejected_rows)
    _write_jsonl(out_root / "p24_redistribution_decision_rows_v1.jsonl", redistribution_rows)

    summary = {
        "schema_id": "p24_stage_e_multi_unit_summary_v1",
        "generated_at_utc": _now(),
        "campaign_id": args.campaign_id,
        "row_id_order": row_ids,
        "unit_records": unit_records,
        "counts": {
            "stage_rows": len(stage_rows),
            "verdict_rows": len(verdict_rows),
            "comparator_rows": len(comparator_rows),
            "rejected_rows": len(rejected_rows),
            "redistribution_rows": len(redistribution_rows),
        },
        "ordering": {
            "stage_rows": "comparator_match_group_id,stage_id",
            "verdict_rows": "verdict_unit_id",
            "comparator_rows": "candidate_id,stage_id",
            "rejected_rows": "rejection_id,stage_id",
            "redistribution_rows": "row_id,stage_id",
        },
    }
    (reports_dir / "p24_stage_e_multi_unit_summary_v1.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
