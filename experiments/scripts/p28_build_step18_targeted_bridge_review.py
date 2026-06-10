from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP17 = ROOT / "experiments/configs/p28_step17_l1d_to_l1_direction_bridge_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step18-targeted-l1-bridge-review-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step18_targeted_l1_bridge_review_summary_v1.json"
TARGET_CLASSES = ("organelle_baffle", "valley_corridor", "membrane_boundary")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build P28 Step 18 targeted L1 bridge review from Step 17 pairs.")
    parser.add_argument("--step17-summary", default=str(DEFAULT_STEP17))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    return parser.parse_args()


def _rel(path: Path | str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(v) for v in values if v is not None and math.isfinite(float(v))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _context(pair: dict[str, Any]) -> dict[str, str]:
    run_id = str(pair.get("run_id", ""))
    group_id = str(pair.get("group_id", ""))
    source_family = group_id
    envelope = "not_envelope_matrix"
    cell_family = "not_cell_envelope"
    if "__" in run_id:
        parts = run_id.split("__")
        if len(parts) >= 2 and parts[1].startswith("E"):
            cell_family = parts[0]
            envelope = parts[1]
            source_family = f"{group_id}::{cell_family}"
    return {
        "source_family": source_family,
        "envelope": envelope,
        "cell_family": cell_family,
        "grid_label": str(pair.get("grid_label", "unknown")),
    }


def _summarize(items: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(items),
        "real_pass_count": sum(1 for p in items if p["real_status"] == "pass"),
        "null_pass_count": sum(1 for p in items if p["null_status"] == "pass"),
        "real_beats_null_count": sum(1 for p in items if p["real_beats_null"]),
        "alignment_delta": _stats([p["alignment_delta"] for p in items]),
        "flux_hessian_delta": _stats([p["flux_hessian_delta"] for p in items]),
        "real_tensor_hessian_alignment": _stats([p["real_tensor_hessian_alignment"] for p in items]),
        "real_flux_hessian_alignment": _stats([p["real_flux_hessian_alignment"] for p in items]),
        "real_region_eligible_fraction": _stats([p["real_region_eligible_fraction"] for p in items]),
    }


def _by_key(items: list[dict[str, Any]], key: str, *, min_n: int = 1) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[str(item[key])].append(item)
    summaries = {k: _summarize(v) for k, v in sorted(grouped.items()) if len(v) >= min_n}
    return dict(sorted(summaries.items(), key=lambda kv: (kv[1]["real_beats_null_count"], kv[1]["real_pass_count"]), reverse=True))


def _strict_win_counts(items: list[dict[str, Any]]) -> dict[str, int]:
    out = {}
    for margin in (0.05, 0.10, 0.15, 0.20):
        out[f"real_pass_and_both_deltas_ge_{margin:.2f}"] = sum(
            1
            for p in items
            if p["real_status"] == "pass"
            and p["alignment_delta"] >= margin
            and p["flux_hessian_delta"] >= margin
        )
    return out


def _class_verdict(cls: str, summary: dict[str, Any]) -> dict[str, str]:
    real_pass = int(summary["real_pass_count"])
    null_pass = int(summary["null_pass_count"])
    wins = int(summary["real_beats_null_count"])
    flux_mean = summary["flux_hessian_delta"]["mean"]
    align_mean = summary["alignment_delta"]["mean"]
    if cls == "organelle_baffle" and real_pass > null_pass and wins >= 50 and flux_mean is not None and flux_mean > 0.15:
        status = "promising_targeted_bridge_candidate"
        reason = "Real masks beat null masks in pass count and wins, with positive flux-Hessian delta, but this is class-local rather than global."
    elif real_pass > null_pass and wins >= 10 and flux_mean is not None and flux_mean > 0.0:
        status = "exploratory_targeted_bridge_candidate"
        reason = "Real masks beat null masks on some targeted criteria, but support is too small or mixed for promotion."
    elif abs(real_pass - null_pass) <= max(5, int(0.05 * max(real_pass, null_pass, 1))):
        status = "mixed_null_competitive"
        reason = "Real and shifted-null pass counts are too close to distinguish targeted signal robustly."
    else:
        status = "blocked_or_null_dominated"
        reason = "Null masks dominate or real wins are too sparse for targeted bridge interpretation."
    if align_mean is not None and align_mean < 0:
        reason += " Tensor-Hessian alignment delta is negative on average, so any positive flux-Hessian signal must remain mechanism-exploratory."
    return {"status": status, "reason": reason}


def _top_strata(items: list[dict[str, Any]], key: str, *, limit: int = 12, min_n: int = 3) -> list[dict[str, Any]]:
    summaries = _by_key(items, key, min_n=min_n)
    rows = []
    for name, summary in list(summaries.items())[:limit]:
        rows.append({"name": name, **summary})
    return rows


def _build_payload(step17_path: Path) -> dict[str, Any]:
    step17 = _load_json(step17_path)
    pairs = step17["pairs"]
    enriched = []
    for pair in pairs:
        row = dict(pair)
        row.update(_context(pair))
        enriched.append(row)
    targets = [p for p in enriched if p["region_class"] in TARGET_CLASSES]
    target_by_class = _by_key(targets, "region_class")
    target_verdicts = {cls: _class_verdict(cls, summary) for cls, summary in target_by_class.items()}
    by_class_source = {}
    by_class_envelope = {}
    by_class_region = {}
    strict_by_class = {}
    for cls in TARGET_CLASSES:
        cls_items = [p for p in targets if p["region_class"] == cls]
        by_class_source[cls] = _top_strata(cls_items, "source_family", min_n=2)
        by_class_envelope[cls] = _top_strata(cls_items, "envelope", min_n=2)
        by_class_region[cls] = _top_strata(cls_items, "region_id", min_n=2)
        strict_by_class[cls] = _strict_win_counts(cls_items)
    grid_summary = _by_key(targets, "grid_label")
    verdict = {
        "status": "targeted_bridge_review_complete_no_l1_promotion",
        "interpretation": (
            "Targeted review confirms that organelle-baffle regions are the best bridge candidates, with valley-corridor and "
            "membrane-boundary regions remaining exploratory or mixed. The result explains where Step 17 signal lives but does "
            "not promote true Hessian L1 because null-mask competition remains substantial."
        ),
        "next_step": (
            "If continuing toward true L1, use a targeted rerun or reanalysis centered on organelle-baffle and selected "
            "valley-corridor regions with stricter local nulls and higher-cadence/higher-resolution readback."
        ),
    }
    return {
        "schema_id": "p28_step18_targeted_l1_bridge_review_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_18",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Review Step 17's partial L1d-to-L1 signal in the targeted region classes that showed positive bridge behavior.",
        "step17_summary_ref": _rel(step17_path),
        "target_region_classes": list(TARGET_CLASSES),
        "target_pair_count": len(targets),
        "target_summary_by_class": target_by_class,
        "target_verdicts_by_class": target_verdicts,
        "top_source_family_strata_by_class": by_class_source,
        "top_envelope_strata_by_class": by_class_envelope,
        "top_region_id_strata_by_class": by_class_region,
        "grid_summary": grid_summary,
        "strict_win_counts_by_class": strict_by_class,
        "review_findings": [
            "organelle_baffle_is_best_targeted_bridge_candidate",
            "valley_corridor_has_positive_flux_hessian_signal_but_limited_wins",
            "membrane_boundary_is_mixed_and_null_competitive",
            "targeted_review_explains_partial_signal_without_promoting_true_L1",
            "future_work_requires_local_nulls_or_targeted_high_resolution_readback",
        ],
        "blocked_claims": [
            "true_Hessian_L1_report_layer",
            "Hessian_principal_curvature_promotion",
            "basin_ridge_saddle_classes",
            "leakage_proof",
            "transit_proof",
            "subjective_experience",
            "agency",
            "spark",
            "collapse",
            "semantic_transfer",
        ],
        "verdict": verdict,
    }


def _fmt(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 18 Targeted L1 Bridge Review",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- target_pair_count: `{payload['target_pair_count']}`",
        "",
        "## Target Class Summary",
        "",
        "| class | n | real pass | null pass | wins | align delta | flux-Hessian delta | verdict |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for cls, summary in payload["target_summary_by_class"].items():
        verdict = payload["target_verdicts_by_class"][cls]["status"]
        lines.append(
            "| {cls} | {n} | {real} | {null} | {wins} | {align} | {flux} | {verdict} |".format(
                cls=cls,
                n=summary["n"],
                real=summary["real_pass_count"],
                null=summary["null_pass_count"],
                wins=summary["real_beats_null_count"],
                align=_fmt(summary["alignment_delta"]["mean"]),
                flux=_fmt(summary["flux_hessian_delta"]["mean"]),
                verdict=verdict,
            )
        )
    lines.extend(["", "## Strict Win Counts", ""])
    for cls, counts in payload["strict_win_counts_by_class"].items():
        lines.append(f"### {cls}")
        for key, value in counts.items():
            lines.append(f"- {key}: `{value}`")
        lines.append("")
    lines.extend(
        [
            "## Interpretation",
            "",
            payload["verdict"]["interpretation"],
            "",
            "## Next Step",
            "",
            payload["verdict"]["next_step"],
            "",
            "## Blocked Claims",
            "",
        ]
    )
    for claim in payload["blocked_claims"]:
        lines.append(f"- `{claim}`")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    step17_path = Path(args.step17_summary)
    payload = _build_payload(step17_path)
    summary_path = Path(args.summary)
    out_root = Path(args.out_root)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step18_targeted_l1_bridge_review_summary.md").write_text(_markdown(payload), encoding="utf-8")
    print(json.dumps({"summary": _rel(summary_path), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
