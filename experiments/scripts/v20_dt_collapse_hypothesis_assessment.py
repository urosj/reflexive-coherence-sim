#!/usr/bin/env python3
"""Paper-20 dt-collapse hypothesis assessment (H0 vs H1 candidate tags, explore-only)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

INPUT_SCHEMA_ID = "anchor_sensitivity_dt_coupling_report_v1"
OUTPUT_SCHEMA_ID = "v20_dt_collapse_hypothesis_assessment_v1"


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


def _build_markdown(payload: Mapping[str, Any]) -> str:
    rows = payload.get("pair_rows", [])
    lines: list[str] = []
    lines.append("# Paper-20 dt-Collapse Hypothesis Assessment")
    lines.append("")
    lines.append(f"- generated_at_utc: `{payload.get('generated_at_utc')}`")
    lines.append(f"- schema_id: `{payload.get('schema_id')}`")
    lines.append("")
    lines.append("## Summary")
    summary = payload.get("summary_counts", {})
    lines.append(f"- total_pairs: `{summary.get('total_pairs')}`")
    lines.append(f"- computed_pairs: `{summary.get('computed_pairs')}`")
    lines.append(f"- h1_candidate_pairs: `{summary.get('h1_candidate_pairs')}`")
    lines.append(f"- h0_or_mixed_pairs: `{summary.get('h0_or_mixed_pairs')}`")
    lines.append(f"- insufficient_pairs: `{summary.get('insufficient_pairs')}`")
    lines.append("")
    lines.append("## Pair Assessments")
    for row in rows:
        lines.append(
            f"- {row.get('label')}: status={row.get('status')}, "
            f"hypothesis_tag={row.get('hypothesis_tag')}, "
            f"spearman_diff={row.get('coupling_spearman_over_eps_diffs')}, "
            f"dt_diff_median={row.get('dt_ratio_diff_median')}, "
            f"directionality_diff_median={row.get('directionality_delta_diff_median')}"
        )
    lines.append("")
    lines.append("## Non-Promotion Ceiling")
    lines.append(f"- no_switch_events_regime: `{payload.get('no_switch_events_regime')}`")
    lines.append(f"- non_promotion_contract: `{payload.get('non_promotion_contract')}`")
    lines.append("")
    return "\n".join(lines) + "\n"


def build_assessment(
    *,
    coupling_payload: Mapping[str, Any],
    coupling_path: Path,
    min_computed_epsilon_count: int,
    min_abs_spearman_diff: float,
    min_abs_dt_ratio_diff_median: float,
    min_abs_directionality_diff_median: float,
) -> dict[str, Any]:
    if str(coupling_payload.get("schema_id") or "") != INPUT_SCHEMA_ID:
        raise ValueError(f"Unexpected coupling schema: {coupling_payload.get('schema_id')!r}")
    pair_rows_any = coupling_payload.get("anchor_pair_summaries")
    if not isinstance(pair_rows_any, list):
        raise ValueError("coupling payload missing anchor_pair_summaries")

    out_rows: list[dict[str, Any]] = []
    h1 = 0
    h0_or_mixed = 0
    insufficient = 0
    for row_any in pair_rows_any:
        if not isinstance(row_any, Mapping):
            continue
        label = str(row_any.get("label") or "")
        eps_count = int(row_any.get("computed_epsilon_count") or 0)
        spearman = _to_float(row_any.get("coupling_spearman_over_eps_diffs"))
        dt_med = _to_float((row_any.get("dt_ratio_diff_summary") or {}).get("median"))
        dir_med = _to_float((row_any.get("directionality_delta_diff_summary") or {}).get("median"))
        missing: list[str] = []
        if eps_count < int(min_computed_epsilon_count):
            missing.append("insufficient_computed_epsilon_support")
        if spearman is None:
            missing.append("missing_spearman_diff")
        if dt_med is None:
            missing.append("missing_dt_ratio_diff_median")
        if dir_med is None:
            missing.append("missing_directionality_diff_median")

        if missing:
            status = "insufficient"
            hypothesis_tag = "insufficient"
            insufficient += 1
        else:
            status = "computed"
            is_h1 = (
                abs(float(spearman)) >= float(min_abs_spearman_diff)
                and abs(float(dt_med)) >= float(min_abs_dt_ratio_diff_median)
                and abs(float(dir_med)) >= float(min_abs_directionality_diff_median)
            )
            if is_h1:
                hypothesis_tag = "H1_collapse_adjacent_coupling_candidate"
                h1 += 1
            else:
                hypothesis_tag = "H0_generic_stiffness_or_mixed_candidate"
                h0_or_mixed += 1

        out_rows.append(
            {
                "label": label,
                "packet_a": str(row_any.get("packet_a") or ""),
                "packet_b": str(row_any.get("packet_b") or ""),
                "status": status,
                "hypothesis_tag": hypothesis_tag,
                "computed_epsilon_count": eps_count,
                "coupling_spearman_over_eps_diffs": spearman,
                "dt_ratio_diff_median": dt_med,
                "directionality_delta_diff_median": dir_med,
                "missing_fields": missing,
            }
        )

    watch = coupling_payload.get("section12_watchlist")
    no_switch = "unknown"
    if isinstance(watch, Mapping):
        no_switch = str(watch.get("no_switch_events_regime") or "unknown")
    non_promotion = coupling_payload.get("non_promotion_contract")
    if not isinstance(non_promotion, Mapping):
        non_promotion = {}

    section11 = {
        "pair_rows_status_hard_check_pass": all(
            (row["status"] == "computed" and not row["missing_fields"])
            or (row["status"] == "insufficient" and bool(row["missing_fields"]))
            for row in out_rows
        ),
        "non_promotion_contract_present_hard_check_pass": bool(non_promotion),
    }
    section12 = {
        "no_switch_events_regime": no_switch,
        "insufficient_pair_rows_present": "warn" if insufficient > 0 else "ok",
    }

    payload: dict[str, Any] = {
        "schema_id": OUTPUT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 dt-collapse hypothesis assessment (H0/H1 candidates, non-promoting)"
        ),
        "inputs": {
            "coupling_report_path": str(coupling_path),
            "coupling_report_hash_sha256": f"sha256:{_sha256_path(coupling_path)}",
        },
        "assessment_policy": {
            "policy_id": "v20_dt_collapse_hypothesis_assessment_rules_v1",
            "min_computed_epsilon_count": int(min_computed_epsilon_count),
            "min_abs_spearman_diff": float(min_abs_spearman_diff),
            "min_abs_dt_ratio_diff_median": float(min_abs_dt_ratio_diff_median),
            "min_abs_directionality_diff_median": float(min_abs_directionality_diff_median),
        },
        "pair_rows": out_rows,
        "summary_counts": {
            "total_pairs": len(out_rows),
            "computed_pairs": len(out_rows) - insufficient,
            "h1_candidate_pairs": h1,
            "h0_or_mixed_pairs": h0_or_mixed,
            "insufficient_pairs": insufficient,
        },
        "no_switch_events_regime": no_switch,
        "non_promotion_contract": non_promotion,
        "section11_checks": section11,
        "section12_watchlist": section12,
    }
    return payload


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-report", help="Build H0/H1 candidate assessment from coupling report.")
    p.add_argument("--coupling-report", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--min-computed-epsilon-count", type=int, default=3)
    p.add_argument("--min-abs-spearman-diff", type=float, default=0.7)
    p.add_argument("--min-abs-dt-ratio-diff-median", type=float, default=0.5)
    p.add_argument("--min-abs-directionality-diff-median", type=float, default=0.02)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    coupling_path = _resolve(args.coupling_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    coupling_payload = json.loads(coupling_path.read_text(encoding="utf-8"))
    payload = build_assessment(
        coupling_payload=coupling_payload,
        coupling_path=coupling_path,
        min_computed_epsilon_count=args.min_computed_epsilon_count,
        min_abs_spearman_diff=args.min_abs_spearman_diff,
        min_abs_dt_ratio_diff_median=args.min_abs_dt_ratio_diff_median,
        min_abs_directionality_diff_median=args.min_abs_directionality_diff_median,
    )
    md = _build_markdown(payload)

    out_json = out_dir / "reports" / "dt_collapse_hypothesis_assessment_v1.json"
    out_md = out_dir / "reports" / "dt_collapse_hypothesis_assessment_v1.md"
    _write_json(out_json, payload)
    _write_text(out_md, md)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_hypothesis_assessment_v1",
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
