#!/usr/bin/env python3
"""P23 full checkpoint comparison across P1 + P1b + P1c + P1d.

Builds a compact checkpoint matrix for selected execute lanes (cell1/cell4)
across adapt-interval envelopes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    rel,
    resolve_from_root,
    write_json,
    write_jsonl,
    write_text,
)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


def _index_rows(rows: list[dict[str, Any]]) -> dict[str, dict[int, dict[str, Any]]]:
    out: dict[str, dict[int, dict[str, Any]]] = {}
    for row in rows:
        row_id = str(row.get("row_id") or "")
        if not row_id:
            continue
        try:
            step = int(row.get("step"))
        except (TypeError, ValueError):
            continue
        out.setdefault(row_id, {})[step] = row
    return out


def _compute_dt_drop_window(
    p1_step_rows: dict[int, dict[str, Any]],
    drop_factor: float,
) -> tuple[int | None, int | None, float | None]:
    if not p1_step_rows:
        return None, None, None
    steps = sorted(p1_step_rows)
    dt0: float | None = None
    for step in steps:
        ref_dt = p1_step_rows.get(step, {}).get("dt")
        try:
            dt_val = float(ref_dt)
        except (TypeError, ValueError):
            continue
        if dt_val > 0.0:
            dt0 = dt_val
            break
    if dt0 is None:
        return None, None, None
    threshold = dt0 * drop_factor
    drop_steps = []
    for step in steps:
        try:
            dt_val = float(p1_step_rows[step].get("dt"))
        except (TypeError, ValueError):
            continue
        if dt_val <= 0.0:
            continue
        if dt_val <= threshold:
            drop_steps.append(step)
    if not drop_steps:
        return None, None, dt0
    return min(drop_steps), max(drop_steps), dt0


def _checkpoint_steps(
    base_steps: list[int],
    dt_start: int | None,
    dt_end: int | None,
) -> list[tuple[str, int]]:
    labels: list[tuple[str, int]] = [(f"step_{s}", s) for s in base_steps]
    if dt_start is not None:
        labels.append(("dt_drop_start", dt_start))
    if dt_end is not None:
        labels.append(("dt_drop_end", dt_end))

    seen: set[tuple[str, int]] = set()
    out: list[tuple[str, int]] = []
    for label, step in labels:
        key = (label, step)
        if key in seen:
            continue
        seen.add(key)
        out.append((label, step))
    return out


def _pick(step_rows: dict[int, dict[str, Any]], step: int) -> dict[str, Any] | None:
    return step_rows.get(step)


def _build_case_rows(
    envelope_label: str,
    domain_adapt_interval: int,
    cell: str,
    row_id: str,
    p1_index: dict[str, dict[int, dict[str, Any]]],
    p1b_index: dict[str, dict[int, dict[str, Any]]],
    p1c_index: dict[str, dict[int, dict[str, Any]]],
    p1d_index: dict[str, dict[int, dict[str, Any]]],
    base_steps: list[int],
    dt_drop_factor: float,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    p1_steps = p1_index.get(row_id, {})
    p1b_steps = p1b_index.get(row_id, {})
    p1c_steps = p1c_index.get(row_id, {})
    p1d_steps = p1d_index.get(row_id, {})

    dt_start, dt_end, dt_ref = _compute_dt_drop_window(p1_steps, dt_drop_factor)
    checkpoints = _checkpoint_steps(base_steps, dt_start, dt_end)

    rows: list[dict[str, Any]] = []
    for checkpoint_label, step in checkpoints:
        p1 = _pick(p1_steps, step)
        p1b = _pick(p1b_steps, step)
        p1c = _pick(p1c_steps, step)
        p1d = _pick(p1d_steps, step)

        rows.append(
            {
                "schema_id": "p23_p1_full_checkpoint_comparison_row_v1",
                "envelope": envelope_label,
                "domain_adapt_interval": domain_adapt_interval,
                "cell": cell,
                "row_id": row_id,
                "checkpoint_label": checkpoint_label,
                "step": step,
                "dt_drop_reference_dt": dt_ref,
                "dt_drop_start_step": dt_start,
                "dt_drop_end_step": dt_end,
                "p1_row_present": p1 is not None,
                "p1b_row_present": p1b is not None,
                "p1c_row_present": p1c is not None,
                "p1d_row_present": p1d is not None,
                "dt": (p1 or {}).get("dt"),
                "p1_shape_class": (p1 or {}).get("shape_class"),
                "p1_support_component_count": (p1 or {}).get("support_component_count"),
                "p1_basin_region_count": (p1 or {}).get("basin_region_count"),
                "p1_non_noise_extremum_count": (p1 or {}).get("non_noise_extremum_count"),
                "p1_subbasin_candidate_count": (p1 or {}).get("subbasin_candidate_count"),
                "p1_c_rms": (p1 or {}).get("c_rms"),
                "p1_c_max": (p1 or {}).get("c_max"),
                "p1_p2r_c": (p1 or {}).get("p2r_c"),
                "p1_rg_c": (p1 or {}).get("rg_c"),
                "p1b_geom_center_count": (p1b or {}).get("geom_center_count"),
                "p1b_geom_enclosure_count": (p1b or {}).get("geom_enclosure_count"),
                "p1b_geom_junction_count": (p1b or {}).get("geom_junction_count"),
                "p1b_geom_neck_count": (p1b or {}).get("geom_neck_count"),
                "p1b_geom_separator_candidate_count": (p1b or {}).get("geom_separator_candidate_count"),
                "p1c_nested_containment_status": (p1c or {}).get("nested_containment_status"),
                "p1c_junction_connectivity_status": (p1c or {}).get("junction_connectivity_status"),
                "p1c_neck_between_lobes_status": (p1c or {}).get("neck_between_lobes_status"),
                "p1c_separator_completeness_status": (p1c or {}).get("separator_completeness_status"),
                "p1c_center_within_enclosure_status": (p1c or {}).get("center_within_enclosure_status"),
                "p1d_taxonomy_shape_class": (p1d or {}).get("taxonomy_shape_class"),
                "p1d_taxonomy_reason_codes": (p1d or {}).get("taxonomy_reason_codes"),
            }
        )

    case_summary = {
        "envelope": envelope_label,
        "domain_adapt_interval": domain_adapt_interval,
        "cell": cell,
        "row_id": row_id,
        "rows_total": len(rows),
        "dt_drop_reference_dt": dt_ref,
        "dt_drop_start_step": dt_start,
        "dt_drop_end_step": dt_end,
        "base_steps": base_steps,
    }
    return rows, case_summary


def _load_phase_indexes(root: Path, filename: str) -> dict[str, dict[int, dict[str, Any]]]:
    path = root / "reports" / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing rows file: {path}")
    return _index_rows(_read_jsonl(path))


def _to_md(rows: list[dict[str, Any]], case_summaries: list[dict[str, Any]]) -> str:
    lines = [
        "# P23 P1+P1b+P1c+P1d Checkpoint Comparison",
        "",
        "## Case Windows",
        "",
        "| Envelope | Cell | Row ID | dt_ref | dt_drop_start | dt_drop_end |",
        "|---|---|---|---:|---:|---:|",
    ]
    for c in case_summaries:
        lines.append(
            f"| {c['envelope']} | {c['cell']} | `{c['row_id']}` | {c.get('dt_drop_reference_dt')} | "
            f"{c.get('dt_drop_start_step')} | {c.get('dt_drop_end_step')} |"
        )

    lines.extend(
        [
            "",
            "## Checkpoint Rows",
            "",
            "| Envelope | Cell | Checkpoint | Step | dt | P1 shape | P1d taxonomy | centers | nested | separator |",
            "|---|---|---|---:|---:|---|---|---:|---|---|",
        ]
    )
    for r in rows:
        lines.append(
            "| "
            f"{r['envelope']} | {r['cell']} | {r['checkpoint_label']} | {r['step']} | {r.get('dt')} | "
            f"{r.get('p1_shape_class')} | {r.get('p1d_taxonomy_shape_class')} | "
            f"{r.get('p1b_geom_center_count')} | {r.get('p1c_nested_containment_status')} | "
            f"{r.get('p1c_separator_completeness_status')} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default="outputs/p23/S052-p1full-checkpoint-comparison-2026-03-25-r1")

    parser.add_argument("--adapt3-p1-root", required=True)
    parser.add_argument("--adapt3-p1b-root", required=True)
    parser.add_argument("--adapt3-p1c-root", required=True)
    parser.add_argument("--adapt3-p1d-root", required=True)
    parser.add_argument("--adapt3-row-cell1", default="s150_cell1_execute_r1")
    parser.add_argument("--adapt3-row-cell4", default="s150_cell4_execute_r1")

    parser.add_argument("--adapt50-p1-root", default="")
    parser.add_argument("--adapt50-p1b-root", default="")
    parser.add_argument("--adapt50-p1c-root", default="")
    parser.add_argument("--adapt50-p1d-root", default="")
    parser.add_argument("--adapt50-row-cell1", default="s157_cell1_execute_r1")
    parser.add_argument("--adapt50-row-cell4", default="s157_cell4_execute_r1")

    parser.add_argument("--base-steps", default="0,1,10,100,700,1000")
    parser.add_argument("--dt-drop-factor", type=float, default=0.8)
    parser.add_argument("--allow-overwrite", action="store_true")
    args = parser.parse_args()

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, args.allow_overwrite)
    reports_dir = out_root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    base_steps = [int(x.strip()) for x in args.base_steps.split(",") if x.strip()]

    a3_p1 = _load_phase_indexes(resolve_from_root(args.adapt3_p1_root), "p23_basin_observer_rows_v1.jsonl")
    a3_p1b = _load_phase_indexes(resolve_from_root(args.adapt3_p1b_root), "p23_topological_element_observer_rows_v1.jsonl")
    a3_p1c = _load_phase_indexes(resolve_from_root(args.adapt3_p1c_root), "p23_topology_relation_rows_v1.jsonl")
    a3_p1d = _load_phase_indexes(resolve_from_root(args.adapt3_p1d_root), "p23_taxonomy_readout_rows_v1.jsonl")

    all_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for cell, row_id in (("cell1", args.adapt3_row_cell1), ("cell4", args.adapt3_row_cell4)):
        rows, summary = _build_case_rows(
            envelope_label="domain_adapt_interval_3",
            domain_adapt_interval=3,
            cell=cell,
            row_id=row_id,
            p1_index=a3_p1,
            p1b_index=a3_p1b,
            p1c_index=a3_p1c,
            p1d_index=a3_p1d,
            base_steps=base_steps,
            dt_drop_factor=args.dt_drop_factor,
        )
        all_rows.extend(rows)
        case_summaries.append(summary)

    has_adapt50 = all(
        bool(x)
        for x in [args.adapt50_p1_root, args.adapt50_p1b_root, args.adapt50_p1c_root, args.adapt50_p1d_root]
    )
    if has_adapt50:
        a50_p1 = _load_phase_indexes(resolve_from_root(args.adapt50_p1_root), "p23_basin_observer_rows_v1.jsonl")
        a50_p1b = _load_phase_indexes(resolve_from_root(args.adapt50_p1b_root), "p23_topological_element_observer_rows_v1.jsonl")
        a50_p1c = _load_phase_indexes(resolve_from_root(args.adapt50_p1c_root), "p23_topology_relation_rows_v1.jsonl")
        a50_p1d = _load_phase_indexes(resolve_from_root(args.adapt50_p1d_root), "p23_taxonomy_readout_rows_v1.jsonl")

        for cell, row_id in (("cell1", args.adapt50_row_cell1), ("cell4", args.adapt50_row_cell4)):
            rows, summary = _build_case_rows(
                envelope_label="domain_adapt_interval_50",
                domain_adapt_interval=50,
                cell=cell,
                row_id=row_id,
                p1_index=a50_p1,
                p1b_index=a50_p1b,
                p1c_index=a50_p1c,
                p1d_index=a50_p1d,
                base_steps=base_steps,
                dt_drop_factor=args.dt_drop_factor,
            )
            all_rows.extend(rows)
            case_summaries.append(summary)

    rows_path = reports_dir / "p23_p1_full_checkpoint_comparison_rows_v1.jsonl"
    write_jsonl(rows_path, all_rows)

    summary_payload = {
        "schema_id": "p23_p1_full_checkpoint_comparison_summary_v1",
        "generated_at_utc": now_utc_iso(),
        "policy_id": "p23_p1_full_checkpoint_comparison_runner_v1",
        "inputs": {
            "adapt3": {
                "p1_root": rel(resolve_from_root(args.adapt3_p1_root)),
                "p1b_root": rel(resolve_from_root(args.adapt3_p1b_root)),
                "p1c_root": rel(resolve_from_root(args.adapt3_p1c_root)),
                "p1d_root": rel(resolve_from_root(args.adapt3_p1d_root)),
                "row_cell1": args.adapt3_row_cell1,
                "row_cell4": args.adapt3_row_cell4,
            },
            "adapt50_present": has_adapt50,
            "adapt50": {
                "p1_root": rel(resolve_from_root(args.adapt50_p1_root)) if args.adapt50_p1_root else None,
                "p1b_root": rel(resolve_from_root(args.adapt50_p1b_root)) if args.adapt50_p1b_root else None,
                "p1c_root": rel(resolve_from_root(args.adapt50_p1c_root)) if args.adapt50_p1c_root else None,
                "p1d_root": rel(resolve_from_root(args.adapt50_p1d_root)) if args.adapt50_p1d_root else None,
                "row_cell1": args.adapt50_row_cell1,
                "row_cell4": args.adapt50_row_cell4,
            },
            "base_steps": base_steps,
            "dt_drop_factor": args.dt_drop_factor,
        },
        "case_summaries": case_summaries,
        "rows_path": rel(rows_path),
        "rows_count": len(all_rows),
        "rows_hash": canonical_hash(all_rows),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1_full_checkpoint_comparison",
        },
    }

    summary_path = reports_dir / "p23_p1_full_checkpoint_comparison_summary_v1.json"
    write_json(summary_path, summary_payload)
    write_text(
        reports_dir / "p23_p1_full_checkpoint_comparison_summary_v1.md",
        _to_md(all_rows, case_summaries),
    )

    print(rel(summary_path))


if __name__ == "__main__":
    main()
