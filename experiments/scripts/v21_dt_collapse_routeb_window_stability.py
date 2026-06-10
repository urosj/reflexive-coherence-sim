#!/usr/bin/env python3
"""Build v21 Route-B local window-stability report from family/offset summary windows."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "v20_dt_collapse_summary_v1"
OUTPUT_SCHEMA_ID = "v20_dt_collapse_routeb_window_stability_v1"
ROOT_PATTERN = re.compile(r"^v21-gic-dt-collapse-r6-(cell\d+)-(dip|control|shift)-(\d+)-(\d+)-")
INTERPRETATION_SCOPE = {
    "level": "A",
    "target": 1,
    "scope": "compatibility_control_surface_carryover_check",
    "non_promotion": True,
}

BASE_WINDOWS: dict[tuple[str, str], tuple[int, int]] = {
    ("cell1", "dip"): (500, 600),
    ("cell1", "control"): (300, 400),
    ("cell1", "shift"): (600, 700),
    ("cell4", "dip"): (400, 500),
    ("cell4", "control"): (250, 350),
    ("cell4", "shift"): (500, 600),
}


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _require_schema(payload: Mapping[str, Any], *, expected: str, label: str) -> None:
    observed = str(payload.get("schema_id") or "")
    if observed != expected:
        raise ValueError(f"{label}: unexpected schema_id={observed!r}; expected={expected!r}")


def _parse_root_info(summary_path: Path) -> tuple[str, str, int, int]:
    try:
        root_name = summary_path.parents[1].name
    except IndexError as exc:
        raise ValueError(f"Cannot parse root name from summary path: {summary_path}") from exc
    match = ROOT_PATTERN.match(root_name)
    if match is None:
        raise ValueError(
            f"Summary path root does not match expected v21 family-window pattern: {summary_path}"
        )
    cell = match.group(1)
    family = match.group(2)
    s0 = int(match.group(3))
    s1 = int(match.group(4))
    return cell, family, s0, s1


def _is_dip_detected(selected_range: Mapping[str, Any]) -> bool:
    first = selected_range.get("first_dip_step")
    duration = selected_range.get("duration_below_threshold_steps")
    return isinstance(first, int) and isinstance(duration, int) and duration > 0


def build_report(
    *,
    summary_paths: list[Path],
    expected_offsets: list[int],
    window_stability_policy_id: str,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    observed_combos: set[tuple[str, str, int]] = set()

    for summary_path in sorted(summary_paths):
        payload = _load_json(summary_path)
        _require_schema(payload, expected=SUMMARY_SCHEMA_ID, label=str(summary_path))
        cell, family, s0, s1 = _parse_root_info(summary_path)
        base = BASE_WINDOWS.get((cell, family))
        if base is None:
            raise ValueError(f"Unsupported cell/family combination for window-stability report: {(cell, family)}")
        expected_s0, expected_s1 = base
        offset = int(s0 - expected_s0)
        if (s1 - expected_s1) != offset:
            raise ValueError(
                f"Window offset mismatch for {summary_path}: s0_offset={offset} s1_offset={s1 - expected_s1}"
            )
        observed_combos.add((cell, family, offset))

        selected_range = dict(payload.get("selected_range") or {})
        source_path = str(payload.get("source_path") or "")
        source_hash = f"sha256:{_sha256_path(Path(source_path))}" if source_path else None
        rows.append(
            {
                "cell": cell,
                "family": family,
                "s0": int(s0),
                "s1": int(s1),
                "offset_steps": int(offset),
                "summary_path": str(summary_path),
                "source_kind": str(payload.get("source_kind") or ""),
                "source_path": source_path,
                "source_path_hash_sha256": source_hash,
                "dt_ratio": float(selected_range.get("dt_collapse_ratio_baseline_over_min") or 0.0),
                "first_dip_step": selected_range.get("first_dip_step"),
                "duration_below_threshold_steps": int(selected_range.get("duration_below_threshold_steps") or 0),
                "dt_fraction_below_0p8_baseline": float(selected_range.get("dt_fraction_below_0p8_baseline") or 0.0),
                "candidate_class_counts": dict(selected_range.get("candidate_class_counts") or {}),
                "dt_dip_detected": _is_dip_detected(selected_range),
                "rows_nonempty_hard_check_pass": bool(
                    (payload.get("section11_checks") or {}).get("rows_nonempty_hard_check_pass")
                ),
                "dt_source_present_hard_check_pass": bool(
                    (payload.get("section11_checks") or {}).get("dt_source_present_hard_check_pass")
                ),
                "dt_policy_fail_closed_hard_check_pass": bool(
                    (payload.get("section11_checks") or {}).get("dt_policy_fail_closed_hard_check_pass")
                ),
            }
        )

    expected = {
        (cell, family, int(offset))
        for cell in ("cell1", "cell4")
        for family in ("dip", "control", "shift")
        for offset in expected_offsets
    }
    missing = sorted(expected - observed_combos)
    if missing:
        raise ValueError(f"Missing required window-stability rows for expected cell/family/offset combinations: {missing}")

    family_stability: dict[str, dict[str, Any]] = {}
    for cell in ("cell1", "cell4"):
        for family in ("dip", "control", "shift"):
            family_rows = [r for r in rows if r["cell"] == cell and r["family"] == family]
            ratios = [float(r["dt_ratio"]) for r in family_rows]
            family_stability[f"{cell}_{family}"] = {
                "count": len(family_rows),
                "dip_positive_count": sum(1 for r in family_rows if bool(r["dt_dip_detected"])),
                "dip_negative_count": sum(1 for r in family_rows if not bool(r["dt_dip_detected"])),
                "ratio_min": min(ratios) if ratios else None,
                "ratio_max": max(ratios) if ratios else None,
                "offsets": [int(r["offset_steps"]) for r in family_rows],
                "first_dip_steps": [r["first_dip_step"] for r in family_rows],
            }

    findings = {
        "cell1_dip_locally_stable_positive": family_stability["cell1_dip"]["dip_positive_count"] == len(expected_offsets),
        "cell4_dip_locally_stable_positive": family_stability["cell4_dip"]["dip_positive_count"] == len(expected_offsets),
        "cell1_control_locally_stable_negative": family_stability["cell1_control"]["dip_negative_count"] == len(expected_offsets),
        "cell4_control_locally_stable_negative": family_stability["cell4_control"]["dip_negative_count"] == len(expected_offsets),
        "cell1_shift_locally_stable_negative": family_stability["cell1_shift"]["dip_negative_count"] == len(expected_offsets),
        "cell4_shift_locally_stable_negative": family_stability["cell4_shift"]["dip_negative_count"] == len(expected_offsets),
    }
    findings["routeb_local_window_stability_pass"] = all(findings.values())

    payload: dict[str, Any] = {
        "schema_id": OUTPUT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": {
            "schema_id": "v20_explore_output_header_v1",
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "scope_contract": "v19_sealed_no_claim_surface_mutation",
            "note": "Paper-21 Route-B local window-stability robustness on v21 r6 envelope (non-promoting)",
        },
        "window_stability_policy_id": str(window_stability_policy_id),
        "neighborhood_offsets_steps": [int(v) for v in expected_offsets],
        "rows": rows,
        "family_stability": family_stability,
        "key_findings": findings,
        "interpretation_scope": dict(INTERPRETATION_SCOPE),
        "spark_semantics_lock": {
            "formal_paper_spark": "theorem-level bifurcation/attractor-structure event",
            "simulator_spark_proxy": "runtime instability proxy channel",
            "p20_phenomenology_spark_tension_language": "explore-only phenomenology labels gated by switch-edge evidence",
        },
        "section11_checks": {
            "rows_present_hard_check_pass": bool(len(rows) > 0),
            "all_rows_nonempty_hard_check_pass": all(bool(r["rows_nonempty_hard_check_pass"]) for r in rows),
            "all_dt_source_present_hard_check_pass": all(bool(r["dt_source_present_hard_check_pass"]) for r in rows),
            "all_fail_closed_hard_check_pass": all(bool(r["dt_policy_fail_closed_hard_check_pass"]) for r in rows),
            "all_hook_authoritative_source_hard_check_pass": all(str(r["source_kind"]) == "hook_stream" for r in rows),
        },
        "section12_watchlist": {
            "any_control_window_dip_positive": (
                "warn" if any(bool(r["dt_dip_detected"]) for r in rows if r["family"] == "control") else "ok"
            ),
            "any_shift_window_dip_positive": (
                "warn" if any(bool(r["dt_dip_detected"]) for r in rows if r["family"] == "shift") else "ok"
            ),
            "metric_spike_overlap_detected_any_row": (
                "warn"
                if any(
                    str((_load_json(Path(r["summary_path"])).get("section12_watchlist") or {}).get("metric_spike_overlap_detected"))
                    == "warn"
                    for r in rows
                )
                else "ok"
            ),
        },
        "non_promotion_contract": {
            "spark_claim_requires_switch_edges": True,
            "tension_claim_requires_switch_edges": True,
            "routeb_stability_robustness_non_promoting": True,
            "status": "active",
        },
    }
    return payload


def _build_markdown(payload: Mapping[str, Any]) -> str:
    findings = payload.get("key_findings") or {}
    lines = [
        "# Paper-21 Route-B local window stability on v21 packet set",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- interpretation_level: `{((payload.get('interpretation_scope') or {}).get('level'))}`",
        f"- interpretation_target: `{((payload.get('interpretation_scope') or {}).get('target'))}`",
        f"- neighborhood_offsets_steps: `{payload.get('neighborhood_offsets_steps')}`",
        f"- routeb_local_window_stability_pass: `{findings.get('routeb_local_window_stability_pass')}`",
        "",
        "## Key Findings",
    ]
    for key in sorted(findings.keys()):
        lines.append(f"- {key}: `{findings.get(key)}`")
    lines.extend(
        [
            "",
            "## Scope Guard",
            "- Compatibility/control-surface correctness only; not phenomenological equivalence to v19.",
            "- Non-promoting explore semantics are enforced.",
        ]
    )
    return "\n".join(lines)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build-report", help="Build Route-B local window-stability report from summary windows.")
    b.add_argument("--summary", type=Path, action="append", required=True)
    b.add_argument("--expected-offset", type=int, action="append", default=None)
    b.add_argument(
        "--window-stability-policy-id",
        type=str,
        default="v21_dt_collapse_routeb_window_stability_local_neighborhood_v1",
    )
    b.add_argument("--repo-root", type=Path, default=ROOT)
    b.add_argument("--out-dir", type=Path, required=True)
    return p.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    summaries = [_resolve(path, repo_root=repo_root) for path in args.summary]
    offsets_raw = list(args.expected_offset) if args.expected_offset is not None else [-20, -10, 0, 10, 20]
    # Keep CLI order but remove duplicates.
    offsets = list(dict.fromkeys(int(v) for v in offsets_raw))
    payload = build_report(
        summary_paths=summaries,
        expected_offsets=offsets,
        window_stability_policy_id=str(args.window_stability_policy_id),
    )
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    out_json = out_dir / "reports" / "dt_collapse_routeb_window_stability_v1.json"
    out_md = out_dir / "reports" / "dt_collapse_routeb_window_stability_v1.md"
    _write_json(out_json, payload)
    _write_text(out_md, _build_markdown(payload))
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_routeb_window_stability_v1",
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
