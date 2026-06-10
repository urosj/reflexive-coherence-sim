#!/usr/bin/env python3
"""Emit Stage-E adapt3/adapt50 parity-difference report from matrix outputs."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def _load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--matrix-root",
        default="outputs/p24/S011-p24-stage-e-hardening-matrix-2026-03-31-r1",
        help="Root with per-unit Stage-E runs (adapt3_* and adapt50_*).",
    )
    return ap.parse_args()


def _slot_from_unit(unit: str) -> str:
    # adapt3_s202_cell1_execute_r1 -> cell1_execute_r1
    parts = unit.split("_")
    if len(parts) >= 3:
        if parts[0] in {"adapt3", "adapt50"}:
            return "_".join(parts[2:])
    return unit


def main() -> None:
    args = parse_args()
    root = (ROOT / args.matrix_root).resolve()
    if not root.exists():
        raise SystemExit(f"Matrix root not found: {root}")

    rows: list[dict] = []
    for unit_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        dec_path = unit_dir / "p24_redistribution_decision_rows_v1.jsonl"
        stg_path = unit_dir / "p24_stage_rows_v1.jsonl"
        if not dec_path.exists() or not stg_path.exists():
            continue
        dec = _load_jsonl(dec_path)[0]
        stg = _load_jsonl(stg_path)[0]
        unit = unit_dir.name
        envelope = "adapt50" if unit.startswith("adapt50_") else "adapt3"
        rows.append(
            {
                "unit": unit,
                "envelope": envelope,
                "slot": _slot_from_unit(unit),
                "redistribution_class": str(dec.get("redistribution_class") or ""),
                "redistribution_reason_codes": list(dec.get("reason_codes") or []),
                "stage_status": str(stg.get("stage_status") or ""),
                "stage_reason_codes": list(stg.get("triggered_reason_codes") or []),
            }
        )

    by_env = {"adapt3": [], "adapt50": []}
    for row in rows:
        by_env[row["envelope"]].append(row)
    counts = {
        env: {
            "row_count": len(items),
            "class_counts": dict(Counter(r["redistribution_class"] for r in items)),
            "stage_status_counts": dict(Counter(r["stage_status"] for r in items)),
        }
        for env, items in by_env.items()
    }

    a3_by_slot = {r["slot"]: r for r in by_env["adapt3"]}
    a50_by_slot = {r["slot"]: r for r in by_env["adapt50"]}
    shared_slots = sorted(set(a3_by_slot.keys()) & set(a50_by_slot.keys()))
    slot_pairs: list[dict] = []
    for slot in shared_slots:
        r3 = a3_by_slot[slot]
        r50 = a50_by_slot[slot]
        slot_pairs.append(
            {
                "slot": slot,
                "adapt3_class": r3["redistribution_class"],
                "adapt50_class": r50["redistribution_class"],
                "class_parity": r3["redistribution_class"] == r50["redistribution_class"],
                "adapt3_stage_status": r3["stage_status"],
                "adapt50_stage_status": r50["stage_status"],
                "stage_status_parity": r3["stage_status"] == r50["stage_status"],
            }
        )

    report = {
        "schema_id": "p24_stage_e_parity_report_v1",
        "matrix_root": str(root.relative_to(ROOT)),
        "rows_total": len(rows),
        "envelope_counts": counts,
        "slot_pairs": slot_pairs,
        "summary": {
            "shared_slot_count": len(shared_slots),
            "class_parity_count": sum(1 for p in slot_pairs if p["class_parity"]),
            "class_difference_count": sum(1 for p in slot_pairs if not p["class_parity"]),
            "stage_status_parity_count": sum(1 for p in slot_pairs if p["stage_status_parity"]),
            "stage_status_difference_count": sum(1 for p in slot_pairs if not p["stage_status_parity"]),
        },
    }

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_path = reports_dir / "p24_stage_e_parity_report_v1.json"
    md_path = reports_dir / "p24_stage_e_parity_report_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# P24 Stage-E Envelope Parity Report",
        "",
        f"- Matrix root: `{report['matrix_root']}`",
        f"- Shared slots: {report['summary']['shared_slot_count']}",
        f"- Class parity/difference: {report['summary']['class_parity_count']}/{report['summary']['class_difference_count']}",
        f"- Stage-status parity/difference: {report['summary']['stage_status_parity_count']}/{report['summary']['stage_status_difference_count']}",
        "",
        "## Envelope Counts",
        f"- adapt3 class counts: {counts['adapt3']['class_counts']}",
        f"- adapt50 class counts: {counts['adapt50']['class_counts']}",
        f"- adapt3 stage-status counts: {counts['adapt3']['stage_status_counts']}",
        f"- adapt50 stage-status counts: {counts['adapt50']['stage_status_counts']}",
        "",
        "## Slot Pairs",
    ]
    for p in slot_pairs:
        lines.append(
            f"- `{p['slot']}`: class `{p['adapt3_class']}` vs `{p['adapt50_class']}` "
            f"(parity={p['class_parity']}), stage `{p['adapt3_stage_status']}` vs `{p['adapt50_stage_status']}` "
            f"(parity={p['stage_status_parity']})"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json_path)
    print(md_path)


if __name__ == "__main__":
    main()
