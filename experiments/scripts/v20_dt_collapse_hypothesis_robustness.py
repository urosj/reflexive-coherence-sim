#!/usr/bin/env python3
"""Paper-20 dt-collapse hypothesis threshold-robustness sweep (explore-only)."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

import v20_dt_collapse_hypothesis_assessment as assess
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_SCHEMA_ID = "v20_dt_collapse_hypothesis_threshold_robustness_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse_float_list(raw: str) -> list[float]:
    values = []
    for chunk in str(raw).split(","):
        text = chunk.strip()
        if not text:
            continue
        values.append(float(text))
    if not values:
        raise ValueError("Expected non-empty float list.")
    return values


def _parse_int_list(raw: str) -> list[int]:
    values = []
    for chunk in str(raw).split(","):
        text = chunk.strip()
        if not text:
            continue
        values.append(int(text))
    if not values:
        raise ValueError("Expected non-empty int list.")
    return values


def _row_tag(rows: Iterable[Mapping[str, Any]], label: str) -> str:
    for row in rows:
        if str(row.get("label") or "") == label:
            return str(row.get("hypothesis_tag") or "missing")
    return "missing"


def _build_markdown(payload: Mapping[str, Any]) -> str:
    counts = payload.get("sweep_counts", {})
    robust = payload.get("robustness_summary", {})
    pair_summary = payload.get("pair_label_summary", [])
    lines = [
        "# Paper-20 dt-Collapse Hypothesis Threshold Robustness",
        "",
        f"- generated_at_utc: `{payload.get('generated_at_utc')}`",
        f"- schema_id: `{payload.get('schema_id')}`",
        "",
        "## Sweep Counts",
        f"- total_combinations: `{counts.get('total_combinations')}`",
        f"- cell-1 H1 count: `{counts.get('cell1_h1_count')}`",
        f"- cell-1 H0/mixed count: `{counts.get('cell1_h0_or_mixed_count')}`",
        f"- cell-4 H1 count: `{counts.get('cell4_h1_count')}`",
        f"- cell-4 H0/mixed count: `{counts.get('cell4_h0_or_mixed_count')}`",
        "",
        "## Robustness Summary",
        f"- cell1_label_stable_as_h0_or_mixed: `{robust.get('cell1_label_stable_as_h0_or_mixed')}`",
        f"- cell4_label_stable_as_h1: `{robust.get('cell4_label_stable_as_h1')}`",
        f"- interpretation: {robust.get('interpretation')}",
        "",
        "## Pair Label Stability",
    ]
    for row in pair_summary:
        if not isinstance(row, Mapping):
            continue
        lines.append(
            f"- {row.get('label')}: h1_count={row.get('h1_candidate_count')}, "
            f"h0_or_mixed_count={row.get('h0_or_mixed_count')}, "
            f"insufficient_or_other_count={row.get('insufficient_or_other_count')}, "
            f"label_flip_detected={row.get('label_flip_detected')}"
        )
    lines.extend(
        [
            "",
        "## Non-Promotion Ceiling",
        f"- no_switch_events_regime: `{payload.get('no_switch_events_regime')}`",
        f"- non_promotion_contract: `{payload.get('non_promotion_contract')}`",
        "",
        ]
    )
    return "\n".join(lines) + "\n"


def build_robustness_report(
    *,
    coupling_payload: Mapping[str, Any],
    coupling_path: Path,
    min_computed_epsilon_count_values: list[int],
    min_abs_spearman_diff_values: list[float],
    min_abs_dt_ratio_diff_median_values: list[float],
    min_abs_directionality_diff_median_values: list[float],
) -> dict[str, Any]:
    labels_from_payload = []
    for row in coupling_payload.get("anchor_pair_summaries", []):
        if isinstance(row, Mapping):
            label = str(row.get("label") or "")
            if label:
                labels_from_payload.append(label)
    pair_labels = sorted(set(labels_from_payload))

    all_rows: list[dict[str, Any]] = []
    for mce, sp, dt, dd in itertools.product(
        min_computed_epsilon_count_values,
        min_abs_spearman_diff_values,
        min_abs_dt_ratio_diff_median_values,
        min_abs_directionality_diff_median_values,
    ):
        out = assess.build_assessment(
            coupling_payload=coupling_payload,
            coupling_path=coupling_path,
            min_computed_epsilon_count=int(mce),
            min_abs_spearman_diff=float(sp),
            min_abs_dt_ratio_diff_median=float(dt),
            min_abs_directionality_diff_median=float(dd),
        )
        row = {
            "min_computed_epsilon_count": int(mce),
            "min_abs_spearman_diff": float(sp),
            "min_abs_dt_ratio_diff_median": float(dt),
            "min_abs_directionality_diff_median": float(dd),
            "pair_tags": {},
        }
        pair_rows = out.get("pair_rows", [])
        for label in pair_labels:
            row["pair_tags"][label] = _row_tag(pair_rows, label)
        # Backward-compat convenience fields for the two canonical anchor-shift labels.
        row["cell1_tag"] = row["pair_tags"].get("cell-1 anchor shift 500->600", "missing")
        row["cell4_tag"] = row["pair_tags"].get("cell-4 anchor shift 400->500", "missing")
        all_rows.append(row)

    cell1_h1 = [row for row in all_rows if row["cell1_tag"] == "H1_collapse_adjacent_coupling_candidate"]
    cell4_h1 = [row for row in all_rows if row["cell4_tag"] == "H1_collapse_adjacent_coupling_candidate"]
    total = len(all_rows)

    pair_label_summary: list[dict[str, Any]] = []
    for label in pair_labels:
        h1_count = 0
        h0_count = 0
        insufficient_count = 0
        for row in all_rows:
            tag = str((row.get("pair_tags") or {}).get(label) or "missing")
            if tag == "H1_collapse_adjacent_coupling_candidate":
                h1_count += 1
            elif tag == "H0_generic_stiffness_or_mixed_candidate":
                h0_count += 1
            else:
                insufficient_count += 1
        stable_h1 = h1_count == total and total > 0
        stable_h0 = h0_count == total and total > 0
        pair_label_summary.append(
            {
                "label": label,
                "total_combinations": total,
                "h1_candidate_count": h1_count,
                "h0_or_mixed_count": h0_count,
                "insufficient_or_other_count": insufficient_count,
                "stable_as_h1": stable_h1,
                "stable_as_h0_or_mixed": stable_h0,
                "label_flip_detected": not (stable_h1 or stable_h0),
            }
        )
    any_label_flip = any(bool(row["label_flip_detected"]) for row in pair_label_summary)

    watch = coupling_payload.get("section12_watchlist")
    no_switch = str((watch or {}).get("no_switch_events_regime") or "unknown") if isinstance(watch, Mapping) else "unknown"
    non_promotion = coupling_payload.get("non_promotion_contract")
    if not isinstance(non_promotion, Mapping):
        non_promotion = {}

    summary = {
        "total_combinations": total,
        "cell1_h1_count": len(cell1_h1),
        "cell1_h0_or_mixed_count": total - len(cell1_h1),
        "cell4_h1_count": len(cell4_h1),
        "cell4_h0_or_mixed_count": total - len(cell4_h1),
    }
    robust = {
        "cell1_label_stable_as_h0_or_mixed": len(cell1_h1) == 0,
        "cell4_label_stable_as_h1": len(cell4_h1) == total,
        "all_pair_labels_stable": not any_label_flip,
        "interpretation": (
            "Under tested threshold perturbations, cell-1 remains H0/mixed and cell-4 remains H1 candidate."
            if (len(cell1_h1) == 0 and len(cell4_h1) == total)
            else "At least one pair label flips in the tested threshold neighborhood."
        ),
    }

    section11 = {
        "non_promotion_contract_present_hard_check_pass": bool(non_promotion),
        "sweep_rows_nonempty_hard_check_pass": total > 0,
    }
    section12 = {
        "no_switch_events_regime": no_switch,
        "label_flip_detected": "warn" if any_label_flip else "ok",
    }

    return {
        "schema_id": OUTPUT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 dt-collapse hypothesis threshold robustness sweep (explore-only)"
        ),
        "inputs": {
            "coupling_report_path": str(coupling_path),
            "coupling_report_hash_sha256": f"sha256:{_sha256_path(coupling_path)}",
        },
        "sweep_grid": {
            "min_computed_epsilon_count_values": list(min_computed_epsilon_count_values),
            "min_abs_spearman_diff_values": list(min_abs_spearman_diff_values),
            "min_abs_dt_ratio_diff_median_values": list(min_abs_dt_ratio_diff_median_values),
            "min_abs_directionality_diff_median_values": list(min_abs_directionality_diff_median_values),
        },
        "sweep_counts": summary,
        "robustness_summary": robust,
        "pair_label_summary": pair_label_summary,
        "all_rows": all_rows,
        "no_switch_events_regime": no_switch,
        "non_promotion_contract": non_promotion,
        "section11_checks": section11,
        "section12_watchlist": section12,
    }


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-report", help="Build threshold-robustness sweep report from coupling artifact.")
    p.add_argument("--coupling-report", type=Path, required=True)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--min-computed-epsilon-count-values", type=str, default="2,3")
    p.add_argument("--min-abs-spearman-diff-values", type=str, default="0.6,0.7,0.8")
    p.add_argument("--min-abs-dt-ratio-diff-median-values", type=str, default="0.4,0.5,0.6")
    p.add_argument("--min-abs-directionality-diff-median-values", type=str, default="0.01,0.02,0.03")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    coupling_path = _resolve(args.coupling_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    coupling_payload = json.loads(coupling_path.read_text(encoding="utf-8"))
    payload = build_robustness_report(
        coupling_payload=coupling_payload,
        coupling_path=coupling_path,
        min_computed_epsilon_count_values=_parse_int_list(args.min_computed_epsilon_count_values),
        min_abs_spearman_diff_values=_parse_float_list(args.min_abs_spearman_diff_values),
        min_abs_dt_ratio_diff_median_values=_parse_float_list(args.min_abs_dt_ratio_diff_median_values),
        min_abs_directionality_diff_median_values=_parse_float_list(args.min_abs_directionality_diff_median_values),
    )
    md = _build_markdown(payload)

    out_json = out_dir / "reports" / "dt_collapse_hypothesis_threshold_robustness_v1.json"
    out_md = out_dir / "reports" / "dt_collapse_hypothesis_threshold_robustness_v1.md"
    _write_json(out_json, payload)
    _write_text(out_md, md)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_hypothesis_threshold_robustness_v1",
                "json_out": str(out_json),
                "md_out": str(out_md),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
