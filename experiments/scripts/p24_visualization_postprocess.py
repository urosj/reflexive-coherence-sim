#!/usr/bin/env python3
"""Generate concrete P24 visualization panels and enrich summary metadata."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VIS_CONTRACT = "experiments/policies/p24/p24_visualization_contract_v1.json"
DEFAULT_WIN_CONTRACT = "experiments/policies/p24/p24_window_checkpoint_contract_v1.json"


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def resolve(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return (ROOT / p).resolve()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except Exception:
        return str(path)


def digest(payload: Any) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _draw_panel(
    *,
    out_path: Path,
    title: str,
    labels: list[str],
    lines: list[str],
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1280, 720
    y = 60
    text_rows = [title, *labels, "", *lines]
    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
        '<rect x="0" y="0" width="100%" height="100%" fill="#ffffff"/>',
    ]
    for i, txt in enumerate(text_rows):
        if i == 0:
            size = 28
            weight = "700"
        elif i <= len(labels):
            size = 20
            weight = "500"
        else:
            size = 17
            weight = "400"
        safe = (
            str(txt)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        svg_parts.append(
            f'<text x="36" y="{y}" font-family="monospace" font-size="{size}" font-weight="{weight}" fill="#111">{safe}</text>'
        )
        y += 36 if i <= len(labels) else 28
    svg_parts.append("</svg>")
    out_path.write_text("\n".join(svg_parts) + "\n", encoding="utf-8")


def run(
    *,
    campaign_root: Path,
    visualization_contract_path: Path,
    window_contract_path: Path,
) -> Path:
    stage_rows_path = campaign_root / "p24_stage_rows_v1.jsonl"
    verdict_rows_path = campaign_root / "p24_verdict_rows_v1.jsonl"
    summary_path = campaign_root / "p24_visualization_summary_v1.json"
    if not (stage_rows_path.exists() and verdict_rows_path.exists() and summary_path.exists()):
        raise SystemExit("campaign root missing stage/verdict/visualization summary artifacts")

    stage_rows = read_jsonl(stage_rows_path)
    verdict_row = read_jsonl(verdict_rows_path)[0]
    summary = read_json(summary_path)
    vis_contract = read_json(visualization_contract_path)
    win_contract = read_json(window_contract_path)

    required_labels = [str(v) for v in (vis_contract.get("contract", {}).get("required_panel_labels") or [])]
    window_ids = [str(v) for v in (vis_contract.get("contract", {}).get("required_window_ids") or [])]
    checkpoint_ids = [str(v) for v in (vis_contract.get("contract", {}).get("required_checkpoint_ids") or [])]

    stage_by_id = {str(r.get("stage_id") or ""): r for r in stage_rows}
    p1d = str((verdict_row.get("runtime_enum_values") or {}).get("p1d_topology_class") or "unknown")
    p1ev3 = str((verdict_row.get("runtime_enum_values") or {}).get("p1ev3_topology_class") or "unavailable")
    cmp = "agreement" if p1ev3 == p1d else "disagree"
    if p1ev3 == "unavailable":
        cmp = "disagree"

    panel_labels = [
        f"P1d={p1d}",
        f"P1e-v3={p1ev3}",
        f"cmp={cmp}",
    ]

    stage_status_lines = [f"{sid}: {str(r.get('stage_status') or 'na')}" for sid, r in sorted(stage_by_id.items())]
    reason_lines: list[str] = []
    for sid, row in sorted(stage_by_id.items()):
        reasons = [str(v) for v in (row.get("triggered_reason_codes") or []) if str(v)]
        if reasons:
            reason_lines.append(f"{sid} reasons: {', '.join(reasons[:3])}")

    fig_dir = campaign_root / "figures" / "p24_visualization_panels"
    manifest_rows: list[dict[str, Any]] = []
    for i, (wid, cid) in enumerate(zip(window_ids, checkpoint_ids)):
        out_png = fig_dir / f"panel_{i+1:02d}_{wid}_{cid}.svg"
        lines = [
            f"campaign={summary.get('campaign_id','')}",
            f"window={wid} checkpoint={cid}",
            f"overlay_mode=diagnostic_only",
            *stage_status_lines[:6],
            *reason_lines[:4],
        ]
        _draw_panel(
            out_path=out_png,
            title=f"P24 Diagnostic Panel - {wid}",
            labels=panel_labels,
            lines=lines,
        )
        manifest_rows.append(
            {
                "panel_id": f"{wid}:{cid}",
                "window_id": wid,
                "checkpoint_id": cid,
                "stage_overlay_ids": sorted(stage_by_id.keys()),
                "image_path": rel(out_png),
            }
        )

    mismatch_rows = []
    if cmp == "disagree":
        mismatch_rows.append(
            {
                "kind": "taxonomy_projection_disagreement",
                "p1d": p1d,
                "p1e_v3": p1ev3,
            }
        )
    for sid, row in sorted(stage_by_id.items()):
        reasons = [str(v) for v in (row.get("triggered_reason_codes") or []) if "MISMATCH" in str(v)]
        if reasons:
            mismatch_rows.append(
                {
                    "kind": "stage_reason_mismatch",
                    "stage_id": sid,
                    "reason_codes": reasons,
                }
            )

    disagreement_png = fig_dir / "disagreement_panel_summary.svg"
    _draw_panel(
        out_path=disagreement_png,
        title="P24 Disagreement Diagnostics",
        labels=panel_labels,
        lines=[f"mismatch_count={len(mismatch_rows)}", *[json.dumps(r, sort_keys=True) for r in mismatch_rows[:8]]],
    )

    panel_manifest = {
        "schema_id": "p24_visualization_panel_manifest_v1",
        "policy_id": str(vis_contract.get("policy_id") or "p24_visualization_contract_v1"),
        "campaign_id": str(summary.get("campaign_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": manifest_rows,
        "panel_count": len(manifest_rows),
    }
    panel_manifest["manifest_digest"] = digest(panel_manifest["rows"])

    disagreement_doc = {
        "schema_id": "p24_visualization_disagreement_panels_v1",
        "policy_id": str(vis_contract.get("policy_id") or "p24_visualization_contract_v1"),
        "campaign_id": str(summary.get("campaign_id") or ""),
        "generated_at_utc": now_utc_iso(),
        "rows": mismatch_rows,
        "panel_image_path": rel(disagreement_png),
        "disagreement_count": len(mismatch_rows),
    }
    disagreement_doc["disagreement_digest"] = digest(disagreement_doc["rows"])

    panel_manifest_path = fig_dir / "p24_visualization_panel_manifest_v1.json"
    disagreement_path = fig_dir / "p24_visualization_disagreement_panels_v1.json"
    write_json(panel_manifest_path, panel_manifest)
    write_json(disagreement_path, disagreement_doc)

    summary["required_panel_labels"] = required_labels
    summary["panels_generated_count"] = len(manifest_rows)
    summary["panel_manifest_path"] = rel(panel_manifest_path)
    summary["panel_manifest_digest"] = str(panel_manifest.get("manifest_digest") or "")
    summary["disagreement_panel_set_path"] = rel(disagreement_path)
    summary["disagreement_panel_count"] = int(disagreement_doc.get("disagreement_count") or 0)
    summary["visualization_parity_status"] = "not_evaluated_single_bundle"
    summary["notes"] = "postprocessed panel set generated from stage/verdict outputs; non-override truth ownership preserved"
    write_json(summary_path, summary)

    report = {
        "schema_id": "p24_visualization_postprocess_report_v1",
        "campaign_root": rel(campaign_root),
        "generated_at_utc": now_utc_iso(),
        "panel_manifest_path": rel(panel_manifest_path),
        "disagreement_panel_set_path": rel(disagreement_path),
        "panels_generated_count": len(manifest_rows),
        "disagreement_count": len(mismatch_rows),
        "window_profile_id": str(summary.get("window_profile_id") or ""),
        "checkpoint_profile_id": str(summary.get("checkpoint_profile_id") or ""),
        "all_pass": len(manifest_rows) == len(window_ids) == len(checkpoint_ids),
        "window_contract_policy_id": str(win_contract.get("policy_id") or ""),
    }
    report_path = campaign_root / "reports" / "p24_visualization_postprocess_report_v1.json"
    write_json(report_path, report)
    return report_path


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--campaign-root", required=True)
    ap.add_argument("--visualization-contract-path", default=DEFAULT_VIS_CONTRACT)
    ap.add_argument("--window-contract-path", default=DEFAULT_WIN_CONTRACT)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    out = run(
        campaign_root=resolve(args.campaign_root),
        visualization_contract_path=resolve(args.visualization_contract_path),
        window_contract_path=resolve(args.window_contract_path),
    )
    print(str(out))


if __name__ == "__main__":
    main()
