#!/usr/bin/env python3
"""Build E-013 routeb-vs-interface addendum from explicit E-010/E-012 sources."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    body = deepcopy(payload)
    body.pop("manifest_hash_sha256", None)
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _git_rev(repo_root: Path) -> str | None:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root, text=True).strip()
    except Exception:
        return None


def _git_dirty(repo_root: Path) -> bool | None:
    try:
        return bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=repo_root, text=True).strip())
    except Exception:
        return None


def _md(payload: dict[str, Any]) -> str:
    rp = payload.get("regime_partition") or {}
    stable = ((rp.get("routeb_legible_split_support_regime") or {}).get("metrics")) or {}
    unstable = ((rp.get("interface_replacement_boundary_regime") or {}).get("metrics")) or {}
    repl = payload.get("replacement_test") or {}
    va = payload.get("video_alignment_summary") or {}

    lines = [
        "# P21E I10 Addendum: Route-B-Legible vs Interface-Replacement Regimes",
        "",
        f"- date: {payload.get('generated_at_utc')}",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- schema_id: `{payload.get('schema_id')}`",
        "- scope: explore-only, non-promotion",
        "",
        "## Regime Distinction (Locked Windows)",
        "",
        "| Regime | Operational reading | Cell1 evidence | Cell4 evidence |",
        "| --- | --- | --- | --- |",
        "| Route-B-legible split support regime | dt-collapse legible, interface concentration low/moderate, no sustained high-interface occupancy, consumer-admissible "
        f"| dt_collapse_fraction_mean={stable.get('stable_cell1', {}).get('dt_collapse_fraction_mean')}; "
        f"interface_concentration_mean={stable.get('stable_cell1', {}).get('interface_concentration_mean')}; "
        f"interface_high_fraction_mean={stable.get('stable_cell1', {}).get('interface_high_fraction_mean')} "
        f"| dt_collapse_fraction_mean={stable.get('stable_cell4', {}).get('dt_collapse_fraction_mean')}; "
        f"interface_concentration_mean={stable.get('stable_cell4', {}).get('interface_concentration_mean')}; "
        f"interface_high_fraction_mean={stable.get('stable_cell4', {}).get('interface_high_fraction_mean')} |",
        "| Interface-replacement boundary regime | dt-collapse absent in locked windows, persistently high interface occupancy/concentration, consumer-inadmissible under current Route-B/local-window predicates "
        f"| dt_collapse_fraction_mean={unstable.get('unstable_cell1', {}).get('dt_collapse_fraction_mean')}; "
        f"interface_concentration_mean={unstable.get('unstable_cell1', {}).get('interface_concentration_mean')}; "
        f"interface_high_fraction_mean={unstable.get('unstable_cell1', {}).get('interface_high_fraction_mean')} "
        f"| dt_collapse_fraction_mean={unstable.get('unstable_cell4', {}).get('dt_collapse_fraction_mean')}; "
        f"interface_concentration_mean={unstable.get('unstable_cell4', {}).get('interface_concentration_mean')}; "
        f"interface_high_fraction_mean={unstable.get('unstable_cell4', {}).get('interface_high_fraction_mean')} |",
        "",
        "## Replacement Test",
        f"- question: `{repl.get('question')}`",
        f"- verdict: `{repl.get('verdict')}`",
        "- by cell:",
        f"  - cell1: replacement_pattern_detected={(repl.get('verdict_by_cell') or {}).get('cell1', {}).get('replacement_pattern_detected')}",
        f"  - cell4: replacement_pattern_detected={(repl.get('verdict_by_cell') or {}).get('cell4', {}).get('replacement_pattern_detected')}",
        "",
        "## Video-Aligned Reading",
        f"- snapshot interval: {va.get('snapshot_interval')} (frame `k` -> step `10*k`)",
        "- stable dip anchors (nearest frames):",
        f"  - cell1: {(va.get('stable_first_dip_frames') or {}).get('cell1_nearest')}",
        f"  - cell4: {(va.get('stable_first_dip_frames') or {}).get('cell4_nearest')}",
        f"- unstable locked-window missing-dip rows: {va.get('unstable_missing_in_locked_window_rows')} / 4",
        "",
        "## Policy-Semantics Lock",
        "- current split semantics remain locked to runtime `split_semantics=none` plus analysis-layer Route-B/Level-B predicates.",
        "- this addendum introduces no policy change and no claim-lane promotion.",
        "- formal split certification remains unavailable.",
        "",
        "## Interpretation (Explore-only)",
        str(payload.get("interpretation_note") or ""),
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build E-013 addendum from E-012 interface sheet reports.")
    ap.add_argument("--e010-root", default="outputs/p21e/S79-e010-i9f-unresolved-replay-gate-2026-03-11-r2")
    ap.add_argument("--e012-root", default="outputs/p21e/S86-e012-i10-interface-sheet-2026-03-11-r1")
    ap.add_argument("--video-root", default="outputs/p21e/S84-i10-video-examples-2026-03-11-r1")
    ap.add_argument("--out-root", required=True)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e010_root = (repo_root / args.e010_root).resolve()
    e012_root = (repo_root / args.e012_root).resolve()
    video_root = (repo_root / args.video_root).resolve()
    out_root = (repo_root / args.out_root).resolve()

    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {out_root}")

    replacement_path = e012_root / "reports" / "p21e_i10_interface_replacement_test_v1.json"
    align_path = e012_root / "reports" / "p21e_i10_frame_alignment_table_v1.json"
    if not replacement_path.exists():
        raise FileNotFoundError(f"Missing replacement test report: {replacement_path}")
    if not align_path.exists():
        raise FileNotFoundError(f"Missing frame alignment report: {align_path}")

    replacement = _read_json(replacement_path)
    align = _read_json(align_path)

    group_summary = replacement.get("group_summary") or {}
    verdict = replacement.get("replacement_test") or {}
    align_rows = [r for r in (align.get("rows") or []) if isinstance(r, dict)]

    stable_c1_frames = sorted(
        {
            int(r.get("frame_index_nearest_at_first_dip"))
            for r in align_rows
            if r.get("regime") == "stable"
            and r.get("cell_id") == "cell1"
            and isinstance(r.get("frame_index_nearest_at_first_dip"), int)
        }
    )
    stable_c4_frames = sorted(
        {
            int(r.get("frame_index_nearest_at_first_dip"))
            for r in align_rows
            if r.get("regime") == "stable"
            and r.get("cell_id") == "cell4"
            and isinstance(r.get("frame_index_nearest_at_first_dip"), int)
        }
    )
    unstable_missing = sum(
        1
        for r in align_rows
        if r.get("regime") == "unstable" and bool(r.get("missing_in_locked_window"))
    )

    addendum_payload = {
        "schema_id": "p21e_i10_routeb_vs_interface_regime_addendum_v1",
        "policy_id": "p21e_i10_routeb_vs_interface_addendum_policy_v1",
        "generated_at_utc": _now_utc(),
        "scope": {"lane": "explore_only", "non_promotion": True},
        "source_evidence": {
            "e010_root": str(e010_root),
            "interface_sheet_root": str(e012_root),
            "video_examples_root": str(video_root),
            "split_predicate_refs": {
                "levelb_split_report_policy_id": "v21_section6_levelb_split_report_gate_v2",
                "routeb_policy_id": "v21_dt_collapse_routeb_evaluability_packets_v1",
                "routeb_window_stability_policy_id": "v21_dt_collapse_routeb_window_stability_local_neighborhood_v1",
                "split_semantics_lock": "none",
            },
        },
        "regime_partition": {
            "formal_split_certification": "not_available",
            "routeb_legible_split_support_regime": {
                "definition": "locked-window dt-collapse legible with Route-B/local-window support intact and consumer admissibility preserved",
                "evidence_anchor": "stable packet family",
                "metrics": {
                    "stable_cell1": group_summary.get("stable_cell1") or {},
                    "stable_cell4": group_summary.get("stable_cell4") or {},
                },
            },
            "interface_replacement_boundary_regime": {
                "definition": "locked-window dt-collapse absent while interface concentration/high-interface occupancy remain persistently high; consumer-inadmissible under current Route-B/local-window predicates",
                "evidence_anchor": "unstable low-softness packet family",
                "metrics": {
                    "unstable_cell1": group_summary.get("unstable_cell1") or {},
                    "unstable_cell4": group_summary.get("unstable_cell4") or {},
                },
            },
        },
        "replacement_test": verdict,
        "video_alignment_summary": {
            "snapshot_interval": int(align.get("snapshot_interval") or 10),
            "stable_first_dip_frames": {
                "cell1_nearest": stable_c1_frames,
                "cell4_nearest": stable_c4_frames,
            },
            "unstable_missing_in_locked_window_rows": unstable_missing,
        },
        "interpretation_note": (
            "Unstable low-softness rows are replay-stable but express an interiorized high-interface regime that replaces "
            "locked-window dt-collapse visibility; this is split-adjacent phenomenology under explore-only semantics, "
            "not Route-B-legible split support under current policy."
        ),
    }

    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    out_json = reports / "p21e_i10_routeb_vs_interface_regime_addendum_v1.json"
    out_md = reports / "p21e_i10_routeb_vs_interface_regime_addendum_v1.md"
    _write_json(out_json, addendum_payload)
    _write_text(out_md, _md(addendum_payload))

    stable_packets = int((group_summary.get("stable_cell1") or {}).get("packet_count") or 0) + int(
        (group_summary.get("stable_cell4") or {}).get("packet_count") or 0
    )
    unstable_packets = int((group_summary.get("unstable_cell1") or {}).get("packet_count") or 0) + int(
        (group_summary.get("unstable_cell4") or {}).get("packet_count") or 0
    )

    manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_i10_routeb_vs_interface_addendum_policy_v1",
        "generated_at_utc": _now_utc(),
        "out_root": str(out_root),
        "source_roots": [str(e010_root), str(e012_root), str(video_root)],
        "artifacts": [str(out_json), str(out_md)],
        "artifact_hashes_sha256": {str(out_json): _sha256(out_json), str(out_md): _sha256(out_md)},
        "checks": {
            "replacement_verdict": (verdict.get("verdict") if isinstance(verdict, dict) else None),
            "formal_split_certification": "not_available",
            "stable_packet_count": stable_packets,
            "unstable_packet_count": unstable_packets,
        },
        "scope": {"lane": "explore_only", "non_promotion": True},
        "repo_git_rev": _git_rev(repo_root),
        "repo_dirty": _git_dirty(repo_root),
    }
    _write_json(out_root / "p21e_root_manifest_v1.json", manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "verdict": verdict.get("verdict") if isinstance(verdict, dict) else None,
                "out_root": str(out_root),
                "manifest": str(out_root / "p21e_root_manifest_v1.json"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
