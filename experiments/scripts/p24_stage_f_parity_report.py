#!/usr/bin/env python3
"""Emit Stage-F adapt3/adapt50 parity-difference report from matrix outputs."""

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
        required=True,
        help="Root with per-unit Stage-F runs under units/*.",
    )
    return ap.parse_args()


def _slot_from_unit(unit: str) -> str:
    # adapt3_s202_cell1_execute_r1 -> cell1_execute_r1
    parts = unit.split("_")
    if len(parts) >= 3 and parts[0] in {"adapt3", "adapt50"}:
        return "_".join(parts[2:])
    return unit


def main() -> None:
    args = parse_args()
    root = (ROOT / args.matrix_root).resolve()
    units_root = root / "units"
    if not units_root.exists():
        raise SystemExit(f"Units root not found: {units_root}")

    rows: list[dict] = []
    for unit_dir in sorted(p for p in units_root.iterdir() if p.is_dir()):
        stg_path = unit_dir / "p24_stage_rows_v1.jsonl"
        ver_path = unit_dir / "p24_verdict_rows_v1.jsonl"
        if not stg_path.exists() or not ver_path.exists():
            continue
        stg = _load_jsonl(stg_path)[0]
        ver = _load_jsonl(ver_path)[0]
        unit = unit_dir.name
        envelope = "adapt50" if unit.startswith("adapt50_") else "adapt3"
        rows.append(
            {
                "unit": unit,
                "envelope": envelope,
                "slot": _slot_from_unit(unit),
                "stage_status": str(stg.get("stage_status") or ""),
                "ladder_class": str(ver.get("ladder_class") or ""),
                "triggered_reason_codes": list(stg.get("triggered_reason_codes") or []),
                "autonomy_like": str(ver.get("ladder_class") or "") == "L7_autonomous_daughter_candidate",
            }
        )

    by_env = {"adapt3": [], "adapt50": []}
    for row in rows:
        by_env[row["envelope"]].append(row)

    counts = {
        env: {
            "row_count": len(items),
            "stage_status_counts": dict(Counter(r["stage_status"] for r in items)),
            "ladder_class_counts": dict(Counter(r["ladder_class"] for r in items)),
            "autonomy_like_count": sum(1 for r in items if r["autonomy_like"]),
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
                "adapt3_stage_status": r3["stage_status"],
                "adapt50_stage_status": r50["stage_status"],
                "stage_status_parity": r3["stage_status"] == r50["stage_status"],
                "adapt3_ladder_class": r3["ladder_class"],
                "adapt50_ladder_class": r50["ladder_class"],
                "ladder_class_parity": r3["ladder_class"] == r50["ladder_class"],
                "autonomy_like_pair": bool(r3["autonomy_like"] or r50["autonomy_like"]),
            }
        )

    report = {
        "schema_id": "p24_stage_f_parity_report_v1",
        "matrix_root": str(root.relative_to(ROOT)),
        "rows_total": len(rows),
        "envelope_counts": counts,
        "slot_pairs": slot_pairs,
        "summary": {
            "shared_slot_count": len(shared_slots),
            "stage_status_parity_count": sum(1 for p in slot_pairs if p["stage_status_parity"]),
            "stage_status_difference_count": sum(1 for p in slot_pairs if not p["stage_status_parity"]),
            "ladder_class_parity_count": sum(1 for p in slot_pairs if p["ladder_class_parity"]),
            "ladder_class_difference_count": sum(1 for p in slot_pairs if not p["ladder_class_parity"]),
            "autonomy_like_without_f_pass_count": sum(
                1
                for r in rows
                if r["autonomy_like"] and r["stage_status"] != "pass"
            ),
        },
    }

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_path = reports_dir / "p24_stage_f_parity_report_v1.json"
    md_path = reports_dir / "p24_stage_f_parity_report_v1.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# P24 Stage-F Envelope Parity Report",
        "",
        f"- Matrix root: `{report['matrix_root']}`",
        f"- Shared slots: {report['summary']['shared_slot_count']}",
        f"- Stage-status parity/difference: {report['summary']['stage_status_parity_count']}/{report['summary']['stage_status_difference_count']}",
        f"- Ladder parity/difference: {report['summary']['ladder_class_parity_count']}/{report['summary']['ladder_class_difference_count']}",
        f"- Autonomy-like without F-pass count: {report['summary']['autonomy_like_without_f_pass_count']}",
        "",
        "## Envelope Counts",
        f"- adapt3 stage-status counts: {counts['adapt3']['stage_status_counts']}",
        f"- adapt50 stage-status counts: {counts['adapt50']['stage_status_counts']}",
        f"- adapt3 ladder counts: {counts['adapt3']['ladder_class_counts']}",
        f"- adapt50 ladder counts: {counts['adapt50']['ladder_class_counts']}",
        "",
        "## Slot Pairs",
    ]
    for p in slot_pairs:
        lines.append(
            f"- `{p['slot']}`: stage `{p['adapt3_stage_status']}` vs `{p['adapt50_stage_status']}` "
            f"(parity={p['stage_status_parity']}), ladder `{p['adapt3_ladder_class']}` vs `{p['adapt50_ladder_class']}` "
            f"(parity={p['ladder_class_parity']})"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json_path)
    print(md_path)


if __name__ == "__main__":
    main()
