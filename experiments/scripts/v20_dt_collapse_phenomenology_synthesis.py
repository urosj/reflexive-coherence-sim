#!/usr/bin/env python3
"""Build a compact Paper-20 dt-collapse phenomenology synthesis note for handoff."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]
SYNTHESIS_SCHEMA_ID = "v20_dt_collapse_phenomenology_synthesis_note_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _to_float(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _packet_cell(packet_id: str) -> str:
    pid = packet_id.lower()
    if "cell1" in pid or "cell-1" in pid:
        return "cell-1"
    if "cell4" in pid or "cell-4" in pid:
        return "cell-4"
    return "unknown"


def _build_markdown(payload: Mapping[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Paper-20 dt-Collapse Phenomenology Synthesis (Compact Handoff)")
    lines.append("")
    lines.append(f"- generated_at_utc: `{payload['generated_at_utc']}`")
    lines.append(f"- synthesis_schema_id: `{payload['schema_id']}`")
    lines.append("")
    lines.append("## 1) dt-collapse in P20 terms")
    lines.append(payload["dt_collapse_in_p20_terms"])
    lines.append("")
    lines.append("## 2) cell1 vs cell4 behavior")
    cell = payload["cell1_vs_cell4_summary"]
    lines.append(f"- cell-1 packet_count: `{cell['cell1']['packet_count']}`")
    lines.append(f"- cell-4 packet_count: `{cell['cell4']['packet_count']}`")
    lines.append(f"- cell-1 coupling_tags: `{cell['cell1']['coupling_tags']}`")
    lines.append(f"- cell-4 coupling_tags: `{cell['cell4']['coupling_tags']}`")
    lines.append(f"- cell-1 switch_events_total: `{cell['cell1']['switch_events_total']}`")
    lines.append(f"- cell-4 switch_events_total: `{cell['cell4']['switch_events_total']}`")
    lines.append("")
    lines.append("## 3) Anchor-phase coupling under resolved locality/boundary context")
    for pair in payload["anchor_phase_coupling_summary"]["pair_rows"]:
        lines.append(
            f"- {pair['label']}: directionality_diff_median={pair['directionality_delta_diff_median']}, "
            f"dt_ratio_diff_median={pair['dt_ratio_diff_median']}, "
            f"spearman_diffs={pair['coupling_spearman_over_eps_diffs']}"
        )
    lines.append(
        f"- locality_watchlist: `{payload['anchor_phase_coupling_summary']['locality_watchlist']}`, "
        f"boundary_watchlist: `{payload['anchor_phase_coupling_summary']['boundary_watchlist']}`"
    )
    lines.append("")
    lines.append("## 4) No-switch / non-promotion ceiling")
    ceiling = payload["no_switch_non_promotion_ceiling"]
    lines.append(f"- switch_events_total_all_packets: `{ceiling['switch_events_total_all_packets']}`")
    lines.append(f"- no_switch_events_regime: `{ceiling['no_switch_events_regime']}`")
    lines.append(f"- non_promotion_contract: `{ceiling['non_promotion_contract']}`")
    lines.append("")
    return "\n".join(lines) + "\n"


def build_synthesis(
    *,
    context_payload: Mapping[str, Any],
    context_path: Path,
    coupling_payload: Mapping[str, Any],
    coupling_path: Path,
) -> dict[str, Any]:
    packet_summaries = coupling_payload.get("packet_summaries")
    if not isinstance(packet_summaries, list):
        raise ValueError("coupling payload missing packet_summaries")
    pair_rows = coupling_payload.get("anchor_pair_summaries")
    if not isinstance(pair_rows, list):
        raise ValueError("coupling payload missing anchor_pair_summaries")

    cell_rollup: dict[str, dict[str, Any]] = {
        "cell-1": {"packet_count": 0, "switch_events_total": 0, "coupling_tags": []},
        "cell-4": {"packet_count": 0, "switch_events_total": 0, "coupling_tags": []},
    }
    switch_total = 0
    for row in packet_summaries:
        if not isinstance(row, Mapping):
            continue
        packet_id = str(row.get("packet_id") or "")
        cell = _packet_cell(packet_id)
        if cell not in cell_rollup:
            continue
        cell_rollup[cell]["packet_count"] += 1
        switch = int(row.get("switch_events_total") or 0)
        cell_rollup[cell]["switch_events_total"] += switch
        switch_total += switch
        tag = str(row.get("coupling_hypothesis_tag") or "unknown")
        cell_rollup[cell]["coupling_tags"].append(tag)

    for cell in ("cell-1", "cell-4"):
        tags = sorted(set(str(t) for t in cell_rollup[cell]["coupling_tags"]))
        cell_rollup[cell]["coupling_tags"] = tags

    pair_summary_rows: list[dict[str, Any]] = []
    for row in pair_rows:
        if not isinstance(row, Mapping):
            continue
        diff_dt = row.get("dt_ratio_diff_summary") if isinstance(row.get("dt_ratio_diff_summary"), Mapping) else {}
        diff_dir = (
            row.get("directionality_delta_diff_summary")
            if isinstance(row.get("directionality_delta_diff_summary"), Mapping)
            else {}
        )
        pair_summary_rows.append(
            {
                "label": str(row.get("label") or ""),
                "packet_a": str(row.get("packet_a") or ""),
                "packet_b": str(row.get("packet_b") or ""),
                "computed_epsilon_count": int(row.get("computed_epsilon_count") or 0),
                "dt_ratio_diff_median": _to_float(diff_dt.get("median")),
                "directionality_delta_diff_median": _to_float(diff_dir.get("median")),
                "coupling_spearman_over_eps_diffs": _to_float(row.get("coupling_spearman_over_eps_diffs")),
            }
        )

    watch = coupling_payload.get("section12_watchlist")
    no_switch_regime = str((watch or {}).get("no_switch_events_regime") or "unknown") if isinstance(watch, Mapping) else "unknown"
    locality_watch = (
        str((watch or {}).get("anchor_locality_inputs_missing") or "unknown") if isinstance(watch, Mapping) else "unknown"
    )
    boundary_watch = (
        str((watch or {}).get("boundary_magnitude_saturated") or "unknown") if isinstance(watch, Mapping) else "unknown"
    )
    non_promotion = coupling_payload.get("non_promotion_contract")

    payload: dict[str, Any] = {
        "schema_id": SYNTHESIS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 compact dt-collapse phenomenology synthesis note"
        ),
        "inputs": {
            "context_report_path": str(context_path),
            "context_report_hash_sha256": f"sha256:{_sha256_path(context_path)}",
            "coupling_report_path": str(coupling_path),
            "coupling_report_hash_sha256": f"sha256:{_sha256_path(coupling_path)}",
        },
        "dt_collapse_in_p20_terms": (
            "dt-collapse is an explore-only, hook-stream-authoritative, fail-closed sidecar diagnostic for stiffness/"
            "collapse-adjacent regimes; it is not a spark/tension promotion surface."
        ),
        "cell1_vs_cell4_summary": {
            "cell1": cell_rollup["cell-1"],
            "cell4": cell_rollup["cell-4"],
        },
        "anchor_phase_coupling_summary": {
            "pair_rows": pair_summary_rows,
            "locality_watchlist": locality_watch,
            "boundary_watchlist": boundary_watch,
        },
        "no_switch_non_promotion_ceiling": {
            "switch_events_total_all_packets": int(switch_total),
            "no_switch_events_regime": no_switch_regime,
            "non_promotion_contract": non_promotion if isinstance(non_promotion, Mapping) else {},
        },
    }
    return payload


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-note", help="Build compact dt-collapse phenomenology synthesis note.")
    p.add_argument("--context-report", type=Path, required=True)
    p.add_argument("--coupling-report", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-note":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    context_path = _resolve(args.context_report, repo_root=repo_root)
    coupling_path = _resolve(args.coupling_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    context_payload = json.loads(context_path.read_text(encoding="utf-8"))
    coupling_payload = json.loads(coupling_path.read_text(encoding="utf-8"))
    payload = build_synthesis(
        context_payload=context_payload,
        context_path=context_path,
        coupling_payload=coupling_payload,
        coupling_path=coupling_path,
    )
    md = _build_markdown(payload)

    json_path = out_dir / "reports" / "dt_collapse_phenomenology_synthesis_note_v1.json"
    md_path = out_dir / "reports" / "dt_collapse_phenomenology_synthesis_note_v1.md"
    _write_json(json_path, payload)
    _write_text(md_path, md)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_phenomenology_synthesis_note_v1",
                "json_out": str(json_path),
                "md_out": str(md_path),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
