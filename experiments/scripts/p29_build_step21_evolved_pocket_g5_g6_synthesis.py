#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_SUMMARIES = [
    ROOT / "outputs/p29/step17-basin-pocket-micro-panel-v1/pocket_curvature_fixedS3_top10__seed2701/step10-g5-g6/p29_step10_g5_g6_summary_v1.json",
    ROOT / "outputs/p29/step18-seed-replication-v1/seed2702/pocket_curvature_fixedS3_top10/step10-g5-g6/p29_step10_g5_g6_persistence_retuning_summary_v1.json",
    ROOT / "outputs/p29/step20-evolved-pocket-support-v1/seed2703/pocket_curvature_fixedS3_top10/step10-g5-g6/p29_step10_g5_g6_summary_v1.json",
]
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step21-evolved-pocket-g5-g6-synthesis-v1"
DEFAULT_SUMMARY_JSON = DEFAULT_OUT_DIR / "p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.json"
DEFAULT_SUMMARY_MD = DEFAULT_OUT_DIR / "p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.md"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build Paper 29 Step 21 evolved-pocket G5/G6 synthesis.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step10-summaries", type=Path, nargs="+", default=DEFAULT_SUMMARIES)
    parser.add_argument("--summary-json", type=Path, default=DEFAULT_SUMMARY_JSON)
    parser.add_argument("--summary-md", type=Path, default=DEFAULT_SUMMARY_MD)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _finite_float(value: Any) -> float | None:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    if out != out or out in {float("inf"), float("-inf")}:
        return None
    return out


def _summarize_region(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def values(key: str) -> list[float]:
        return [v for row in rows if (v := _finite_float(row.get(key))) is not None]

    target_active = values("target_minus_max_active_null_C_response_delta")
    target_shifted = values("target_minus_shifted_C_response_delta")
    persistence = values("persistence_proxy_active_null_win_fraction")
    support = values("support_depth_proxy_C_response_delta")
    flux = values("flux_response_proxy_J_delta")
    operator = values("operator_retuning_proxy_rb_term_frob_delta")

    class_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for row in rows:
        for key, cls in (row.get("functional_retuning_classes") or {}).items():
            class_counts[key][str(cls)] += 1

    return {
        "target_region": rows[0].get("target_region") if rows else None,
        "seed_count": len({row.get("seed") for row in rows}),
        "row_count": len(rows),
        "G5_computed_count": sum(1 for row in rows if row.get("G5_status") == "computed"),
        "G6_computed_count": sum(1 for row in rows if row.get("G6_status") == "computed"),
        "persistence_proxy_mean": mean(persistence) if persistence else None,
        "persistence_proxy_min": min(persistence) if persistence else None,
        "target_minus_active_mean": mean(target_active) if target_active else None,
        "target_minus_active_min": min(target_active) if target_active else None,
        "target_minus_shifted_mean": mean(target_shifted) if target_shifted else None,
        "target_minus_shifted_min": min(target_shifted) if target_shifted else None,
        "support_depth_mean": mean(support) if support else None,
        "support_depth_min": min(support) if support else None,
        "flux_response_mean": mean(flux) if flux else None,
        "operator_retuning_mean": mean(operator) if operator else None,
        "functional_retuning_class_counts": {key: dict(value) for key, value in sorted(class_counts.items())},
    }


def _fmt(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    lines = [
        "# P29 Step 21 - Evolved-Pocket G5/G6 Synthesis",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{payload['verdict']}`",
        "",
        payload["interpretation"],
        "",
        "## Region Summary",
        "",
        "| region | seeds | G5 | G6 | persistence min | target-active min | target-active mean | support-depth mean | flux mean | operator mean |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["region_summaries"]:
        lines.append(
            f"| {row['target_region']} | {row['seed_count']} | "
            f"{row['G5_computed_count']}/{row['row_count']} | "
            f"{row['G6_computed_count']}/{row['row_count']} | "
            f"{_fmt(row['persistence_proxy_min'])} | "
            f"{_fmt(row['target_minus_active_min'])} | "
            f"{_fmt(row['target_minus_active_mean'])} | "
            f"{_fmt(row['support_depth_mean'])} | "
            f"{_fmt(row['flux_response_mean'])} | "
            f"{_fmt(row['operator_retuning_mean'])} |"
        )
    lines.extend([
        "",
        "## Boundary",
        "",
        "This synthesis promotes a bounded G5/G6 diagnostic state for the evolved-pocket rows only.",
        "It does not emit cognitive learning, semantic learning, memory-module, agency, spark, collapse, or mechanism-closure claims.",
        "",
        "Important limitation:",
        "",
        "```text",
        "G6 is support-depth / active-null-specific retuning.",
        "Flux-response and operator-retuning classes remain mixed_or_neutral.",
        "```",
    ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    rows: list[dict[str, Any]] = []
    refs = []
    for raw_path in args.step10_summaries:
        path = _repo_path(raw_path)
        payload = _load_json(path)
        refs.append({
            "path": _rel(path),
            "sha256": _sha256(path),
            "verdict": payload.get("verdict", {}).get("status"),
        })
        for row in payload.get("rows", []):
            rows.append(row)

    by_region: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_region[str(row.get("target_region"))].append(row)

    region_summaries = [_summarize_region(region_rows) for _, region_rows in sorted(by_region.items())]
    all_g5 = all(row.get("G5_status") == "computed" for row in rows)
    all_g6 = all(row.get("G6_status") == "computed" for row in rows)
    all_persist = all((_finite_float(row.get("persistence_proxy_active_null_win_fraction")) or 0.0) >= 1.0 for row in rows)
    all_strong_support = all(
        (row.get("functional_retuning_classes") or {}).get("support_depth") == "strong_positive_retuning"
        and (row.get("functional_retuning_classes") or {}).get("active_null_specificity") == "strong_positive_retuning"
        for row in rows
    )

    if all_g5 and all_g6 and all_persist and all_strong_support:
        verdict = "evolved_pocket_G5_G6_support_depth_retuning_replicated_non_promoting"
        interpretation = (
            "Across the three G4-positive evolved-pocket seeds, G5/G6 diagnostics are computed "
            "for both target regions. The persistence proxy is 1.0 in every row, and support-depth "
            "plus active-null-specific retuning are strong-positive. Flux-response and operator-retuning "
            "remain mixed/neutral, so this is not a broad mechanism closure."
        )
    else:
        verdict = "evolved_pocket_G5_G6_incomplete_or_mixed_non_promoting"
        interpretation = (
            "The evolved-pocket G5/G6 synthesis is incomplete or mixed under the declared gates. "
            "Do not promote persistence or functional-retuning language beyond the row-level diagnostics."
        )

    payload = {
        "schema_name": "P29Step21EvolvedPocketG5G6Synthesis",
        "schema_version": "1.0.0",
        "step": "29A_step21",
        "date": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "interpretation": interpretation,
        "source_step10_summaries": refs,
        "aggregate": {
            "row_count": len(rows),
            "seed_count": len({row.get("seed") for row in rows}),
            "target_region_count": len(region_summaries),
            "G5_computed_count": sum(1 for row in rows if row.get("G5_status") == "computed"),
            "G6_computed_count": sum(1 for row in rows if row.get("G6_status") == "computed"),
            "all_persistence_proxy_full": all_persist,
            "all_strong_support_depth_and_active_null_specificity": all_strong_support,
        },
        "region_summaries": region_summaries,
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "mechanism_closure_emitted": False,
            "cognitive_or_semantic_learning_emitted": False,
            "memory_module_claim_emitted": False,
            "G5_persistence_diagnostic_promoted_for_evolved_pocket_rows": bool(all_g5 and all_persist),
            "G6_support_depth_retuning_promoted_for_evolved_pocket_rows": bool(all_g6 and all_strong_support),
            "G6_flux_or_operator_retuning_promoted": False,
        },
        "next_valid_action": {
            "step": "29A_step22_or_20B",
            "options": [
                "run different-pocket-source support probe",
                "design stricter G5/G6 delayed-window or decay/reversal probe",
            ],
        },
    }
    _write_json(_repo_path(args.summary_json), payload)
    _write_markdown(_repo_path(args.summary_md), payload)
    print(f"[P29_STEP21] summary={_rel(_repo_path(args.summary_json))} markdown={_rel(_repo_path(args.summary_md))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
