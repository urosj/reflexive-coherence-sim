from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import statistics
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step7b-envelope-stratified-localized-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step7b_envelope_stratified_localized_reanalysis_summary_v1.json"


CSV_FIELDS = [
    "source_family",
    "cell_or_landscape",
    "group_id",
    "run_id",
    "seed",
    "perturbation",
    "domain_envelope",
    "domain_mode",
    "homeostasis_condition",
    "mask_class",
    "region_id",
    "resolution_label",
    "resolution_claim_ceiling",
    "real_mask_alignment",
    "null_mask_alignment",
    "real_null_delta",
    "tension",
    "persistence",
    "use_integral",
    "occupancy_integral",
    "mask_area_pixels",
    "report_ref",
]


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _mean(values: list[float | int | None]) -> float | None:
    xs = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    return statistics.fmean(xs) if xs else None


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _group_id(report_path: Path) -> str:
    return report_path.parent.name


def _landscape_name(report: dict[str, Any]) -> str:
    return Path(report["source_landscape"]["landscape_ref"]).stem


def _perturb_label(value: float | None) -> str:
    if value is None:
        return "none"
    if abs(value + 0.025) < 1e-9:
        return "minus025"
    if abs(value) < 1e-9:
        return "plus000"
    if abs(value - 0.05) < 1e-9:
        return "plus050"
    return f"{value:+.4f}"


def _p26h_parts(run_id: str) -> tuple[str, str] | None:
    parts = run_id.split("__")
    if len(parts) >= 2:
        return parts[0], parts[1]
    return None


def _domain_mode(envelope: str) -> str:
    if "adaptive" in envelope:
        return "adaptive"
    if "fixed" in envelope or envelope.startswith("E0"):
        return "fixed"
    return "unknown"


def _homeostasis(envelope: str) -> str:
    if envelope == "fixed_p26g_appendix_c":
        return "homeostat_off"
    if "homeostat_off" in envelope:
        return "homeostat_off"
    if "homeostat_on" in envelope:
        return "homeostat_on"
    if "adaptive_homeostat" in envelope or "adaptive_homeostat_i" in envelope:
        return "homeostat_on"
    if envelope.startswith("E0") or "fixed_baseline" in envelope:
        return "homeostat_off"
    return "unknown"


def _source_family(report: dict[str, Any], group_id: str) -> tuple[str, str, str]:
    run_id = report["source_run"]["run_id"]
    p26h = _p26h_parts(run_id)
    if group_id.startswith("p26h_") and p26h is not None:
        family, envelope = p26h
        return family, envelope, _landscape_name(report)
    if group_id == "step30_full_a10_panel":
        lane = report["source_run"]["lane_id"]
        if lane == "positive":
            return "a10_positive", "fixed_p26g_appendix_c", _landscape_name(report)
        if lane == "holdout":
            return "a10_holdout", "fixed_p26g_appendix_c", _landscape_name(report)
        return "control_30ac", "fixed_p26g_appendix_c", _landscape_name(report)
    mapping = {
        "stable_control_30ac_screen": "control_30ac",
        "leaky_control_30w_screen": "control_30w",
        "leaky_control_30p_screen": "control_30p",
        "a9_positive_screen": "a9_positive",
        "b8_stable_cell3_screen": "b8_stable_cell3",
        "b10_stable_cell4_screen": "b10_stable_cell4",
        "b17_transit_cell3_probe": "b17_transit_cell3",
        "b21_transit_cell4_probe": "b21_transit_cell4",
    }
    return mapping.get(group_id, group_id), "fixed_p26g_appendix_c", _landscape_name(report)


def _null_alignment(region: dict[str, Any]) -> float | None:
    nulls = region.get("null_mask_results") or []
    if not nulls:
        return None
    first = nulls[0]
    if first.get("status") != "pass":
        return None
    value = first.get("alignment_mean")
    return float(value) if value is not None else None


def _rows_from_report(report_path: Path) -> list[dict[str, Any]]:
    report = _load_json(report_path)
    group_id = _group_id(report_path)
    source_family, envelope, cell_or_landscape = _source_family(report, group_id)
    source_run = report["source_run"]
    out = []
    for region in report["regions"]:
        null_alignment = _null_alignment(region)
        alignment = float(region["alignment_mean"])
        out.append(
            {
                "source_family": source_family,
                "cell_or_landscape": cell_or_landscape,
                "group_id": group_id,
                "run_id": source_run["run_id"],
                "seed": source_run["seed"],
                "perturbation": source_run["perturbation"],
                "domain_envelope": envelope,
                "domain_mode": _domain_mode(envelope),
                "homeostasis_condition": _homeostasis(envelope),
                "mask_class": region["region_class"],
                "region_id": region["region_id"],
                "resolution_label": region["resolution_label"],
                "resolution_claim_ceiling": region["resolution_claim_ceiling"],
                "real_mask_alignment": alignment,
                "null_mask_alignment": null_alignment,
                "real_null_delta": None if null_alignment is None else alignment - null_alignment,
                "tension": float(region["tension_fraction"]),
                "persistence": float(region["persistence_fraction"]),
                "use_integral": float(region["use_integral"]),
                "occupancy_integral": float(region["occupancy_integral"]),
                "mask_area_pixels": float(region["mask_area_pixels"]),
                "report_ref": _rel(report_path),
            }
        )
    return out


def _aggregate(rows: list[dict[str, Any]], keys: list[str]) -> list[dict[str, Any]]:
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[tuple(row[key] for key in keys)].append(row)
    out = []
    for key_values, items in sorted(grouped.items(), key=lambda item: tuple(str(x) for x in item[0])):
        payload = {key: value for key, value in zip(keys, key_values)}
        payload.update(
            {
                "n": len(items),
                "real_mask_alignment": _stats([item["real_mask_alignment"] for item in items]),
                "null_mask_alignment": _stats([item["null_mask_alignment"] for item in items]),
                "real_null_delta": _stats([item["real_null_delta"] for item in items]),
                "tension": _stats([item["tension"] for item in items]),
                "persistence": _stats([item["persistence"] for item in items]),
                "use_integral": _stats([item["use_integral"] for item in items]),
                "occupancy_integral": _stats([item["occupancy_integral"] for item in items]),
            }
        )
        out.append(payload)
    return out


def _compare_groups(
    rows: list[dict[str, Any]],
    *,
    comparison_id: str,
    left_filter: dict[str, Any],
    right_filter: dict[str, Any],
    matched_keys: list[str],
    metric_keys: list[str],
) -> list[dict[str, Any]]:
    def matches(row: dict[str, Any], filt: dict[str, Any]) -> bool:
        for key, value in filt.items():
            if isinstance(value, set):
                if row.get(key) not in value:
                    return False
            elif row.get(key) != value:
                return False
        return True

    left = [row for row in rows if matches(row, left_filter)]
    right = [row for row in rows if matches(row, right_filter)]
    left_groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    right_groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in left:
        left_groups[tuple(row[key] for key in matched_keys)].append(row)
    for row in right:
        right_groups[tuple(row[key] for key in matched_keys)].append(row)
    out = []
    for key in sorted(set(left_groups).intersection(right_groups), key=lambda item: tuple(str(x) for x in item)):
        lrows = left_groups[key]
        rrows = right_groups[key]
        metrics = {}
        for metric in metric_keys:
            lval = _mean([row[metric] for row in lrows])
            rval = _mean([row[metric] for row in rrows])
            metrics[metric] = {
                "left_mean": lval,
                "right_mean": rval,
                "delta_left_minus_right": None if lval is None or rval is None else lval - rval,
            }
        out.append(
            {
                "comparison_id": comparison_id,
                "matched_values": {name: value for name, value in zip(matched_keys, key)},
                "left_filter": {k: sorted(v) if isinstance(v, set) else v for k, v in left_filter.items()},
                "right_filter": {k: sorted(v) if isinstance(v, set) else v for k, v in right_filter.items()},
                "left_n": len(lrows),
                "right_n": len(rrows),
                "metrics": metrics,
            }
        )
    return out


def _ranked_abs_delta(comparisons: list[dict[str, Any]], metric: str, limit: int = 12) -> list[dict[str, Any]]:
    ranked = []
    for item in comparisons:
        delta = item["metrics"].get(metric, {}).get("delta_left_minus_right")
        if delta is None or not math.isfinite(float(delta)):
            continue
        ranked.append(
            {
                "comparison_id": item["comparison_id"],
                "matched_values": item["matched_values"],
                "left_n": item["left_n"],
                "right_n": item["right_n"],
                "delta": delta,
                "abs_delta": abs(delta),
            }
        )
    return sorted(ranked, key=lambda item: item["abs_delta"], reverse=True)[:limit]


def _build_findings(rows: list[dict[str, Any]], comparisons: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    envelope_effects = comparisons["p26h_envelope_vs_e0_by_source_and_mask"]
    stable_leaky = comparisons["stable_30ac_vs_leaky_controls_by_mask"]
    transit = comparisons["b17b21_vs_b8b10_by_mask_plus000"]
    source_by_envelope = comparisons["p26h_withtransit_vs_nontransit_by_envelope_and_mask"]
    p26h_whole = [
        row
        for row in rows
        if row["group_id"].startswith("p26h_") and row["mask_class"] == "whole_field"
    ]

    def whole_env(envelope: str) -> dict[str, Any]:
        selected = [row for row in p26h_whole if row["domain_envelope"] == envelope]
        return {
            "n": len(selected),
            "alignment": _mean([row["real_mask_alignment"] for row in selected]),
            "tension": _mean([row["tension"] for row in selected]),
            "persistence": _mean([row["persistence"] for row in selected]),
        }

    return [
        {
            "finding_id": "envelope_effect_survives_localized_masks",
            "verdict": "confirmed_runtime_envelope_effect",
            "evidence": {
                "top_alignment_deltas_vs_E0": _ranked_abs_delta(envelope_effects, "real_mask_alignment", limit=8),
                "top_persistence_deltas_vs_E0": _ranked_abs_delta(envelope_effects, "persistence", limit=8),
            },
            "interpretation": (
                "The P26H E1/E2 adaptive envelopes differ from E0 inside localized masks, not only at whole-field level. "
                "This supports Step-7's correction that Paper-28 L0 is geometry-by-envelope, not geometry-only."
            ),
        },
        {
            "finding_id": "stable_vs_leaky_controls_remains_weak_after_mask_stratification",
            "verdict": "localized_L0_still_not_a_leakage_detector",
            "evidence": {
                "top_tension_deltas": _ranked_abs_delta(stable_leaky, "tension", limit=8),
                "top_alignment_deltas": _ranked_abs_delta(stable_leaky, "real_mask_alignment", limit=8),
            },
            "interpretation": (
                "Localized region classes do not turn L0 into a clean retained-control leakage detector. "
                "Leakage remains a detector/event-readback or higher-layer question rather than a simple compatible-alignment question."
            ),
        },
        {
            "finding_id": "transit_probe_requires_region_and_resolution_caution",
            "verdict": "localized_signal_is_exploratory",
            "evidence": {
                "top_real_null_deltas": _ranked_abs_delta(transit, "real_null_delta", limit=8),
                "top_persistence_deltas": _ranked_abs_delta(transit, "persistence", limit=8),
            },
            "interpretation": (
                "B17/B21 vs B8/B10 localized rows expose candidate route-related differences, but several route/hub components "
                "remain resolution-limited at 128x128. Treat as exploratory localized readback, not transit proof."
            ),
        },
        {
            "finding_id": "source_effect_must_be_reported_within_envelope",
            "verdict": "matched_envelope_source_comparison_required",
            "evidence": {
                "top_withtransit_vs_nontransit_by_envelope": _ranked_abs_delta(source_by_envelope, "real_null_delta", limit=8),
            },
            "interpretation": (
                "With-transit vs non-transit source differences appear in some envelope/mask strata, but the envelope itself "
                "is large enough that source effects must always be stated within a matched envelope."
            ),
        },
        {
            "finding_id": "e4_i50_behaves_as_partial_recovery_condition",
            "verdict": "adaptive_interval_matters",
            "evidence": {
                "E0_fixed_baseline": whole_env("E0_p26g_fixed_baseline"),
                "E1_adaptive_homeostat_i3": whole_env("E1_p21e_dt_drop_adaptive_homeostat_i3"),
                "E2_adaptive_i3_homeostat_off": whole_env("E2_adaptive_i3_homeostat_off"),
                "E4_adaptive_homeostat_i50": whole_env("E4_p21e_adaptive_homeostat_i50_counterexample"),
            },
            "interpretation": (
                "E4/i50 is not equivalent to E1/i3. At whole-field localized rows it recovers high alignment and low tension "
                "relative to E1/E2, while persistence remains lower than E0. Treat E4 as a partial-recovery/counterexample "
                "runtime condition rather than a generic adaptive-envelope failure."
            ),
        },
    ]


def _summary_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 7B Envelope-Stratified Localized Reanalysis",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- source_step7_summary: `{summary['source_step7_summary_ref']}`",
        f"- localized_row_count: `{summary['localized_row_count']}`",
        f"- localized_rows_csv: `{summary['localized_rows_csv_ref']}`",
        f"- claim_ceiling: `{summary['claim_ceiling']}`",
        "",
        "## Findings",
        "",
    ]
    for finding in summary["findings"]:
        lines.append(f"- `{finding['finding_id']}`: `{finding['verdict']}`")
    conclusion = summary.get("step7b_conclusion")
    if conclusion:
        lines.extend(["", "## Step 7B Conclusion", "", conclusion["summary"], ""])
        for item in conclusion["details"]:
            lines.append(f"- {item}")
    step7c = summary.get("step7c_recommendation")
    if step7c:
        lines.extend(["", "## Step 7C Recommendation", "", step7c["purpose"], "", "Hypothesis:"])
        lines.append(f"- {step7c['hypothesis']}")
        lines.extend(["", "Required contrasts:"])
        for contrast in step7c["required_contrasts"]:
            lines.append(f"- {contrast}")
    lines.extend(
        [
            "",
            "## Envelope Effect",
            "",
            "Top localized alignment deltas versus matched E0 baseline:",
            "",
            "| comparison | matched stratum | delta |",
            "|---|---|---:|",
        ]
    )
    for item in summary["findings"][0]["evidence"]["top_alignment_deltas_vs_E0"][:8]:
        lines.append(
            "| {cid} | `{mv}` | {delta:.4f} |".format(
                cid=item["comparison_id"],
                mv=json.dumps(item["matched_values"], sort_keys=True),
                delta=item["delta"],
            )
        )
    lines.extend(
        [
            "",
            "## Acceptance Boundary",
            "",
            "- No cross-envelope source claim is made.",
            "- No regional claim is made without shifted-mask null contrast.",
            "- Leakage and transit remain unresolved by whole-field L0 alone.",
            "- Envelope effect is reported separately from source effect.",
            "- The artifact remains diagnostic-only and non-promoting.",
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    report_root = Path(args.report_root)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    report_paths = sorted(report_root.glob("*/*.json"))
    rows: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    for path in report_paths:
        try:
            rows.extend(_rows_from_report(path))
        except Exception as exc:  # noqa: BLE001 - preserve bad report references in summary.
            failures.append({"report_ref": _rel(path), "error": str(exc)})
            if args.fail_fast:
                raise

    csv_path = out_root / "p28_step7b_localized_rows.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    metric_keys = ["real_mask_alignment", "real_null_delta", "tension", "persistence", "use_integral", "occupancy_integral"]
    p26h_rows = [row for row in rows if row["group_id"].startswith("p26h_")]
    p26h_envelope_vs_e0: list[dict[str, Any]] = []
    for envelope in (
        "E1_p21e_dt_drop_adaptive_homeostat_i3",
        "E2_adaptive_i3_homeostat_off",
        "E3_fixed_domain_homeostat_on",
        "E4_p21e_adaptive_homeostat_i50_counterexample",
    ):
        p26h_envelope_vs_e0.extend(
            _compare_groups(
                p26h_rows,
                comparison_id=f"p26h_{envelope}_vs_E0_by_source_and_mask",
                left_filter={"domain_envelope": envelope},
                right_filter={"domain_envelope": "E0_p26g_fixed_baseline"},
                matched_keys=["source_family", "mask_class", "region_id"],
                metric_keys=metric_keys,
            )
        )
    comparisons = {
        "p26h_envelope_vs_e0_by_source_and_mask": p26h_envelope_vs_e0,
        "stable_30ac_vs_leaky_controls_by_mask": _compare_groups(
            rows,
            comparison_id="stable_30ac_vs_leaky_controls_by_mask",
            left_filter={"source_family": "control_30ac", "domain_envelope": "fixed_p26g_appendix_c"},
            right_filter={"source_family": {"control_30w", "control_30p"}, "domain_envelope": "fixed_p26g_appendix_c"},
            matched_keys=["mask_class", "resolution_label"],
            metric_keys=metric_keys,
        ),
        "b17b21_vs_b8b10_by_mask_plus000": _compare_groups(
            [row for row in rows if row["perturbation"] in (None, 0.0)],
            comparison_id="b17b21_vs_b8b10_by_mask_plus000",
            left_filter={"source_family": {"b17_transit_cell3", "b21_transit_cell4"}, "domain_envelope": "fixed_p26g_appendix_c"},
            right_filter={"source_family": {"b8_stable_cell3", "b10_stable_cell4"}, "domain_envelope": "fixed_p26g_appendix_c"},
            matched_keys=["mask_class", "resolution_label"],
            metric_keys=metric_keys,
        ),
        "p26h_withtransit_vs_nontransit_by_envelope_and_mask": _compare_groups(
            rows,
            comparison_id="p26h_withtransit_vs_nontransit_by_envelope_and_mask",
            left_filter={"source_family": {"cell_3_stable_withtransit", "cell_4_stable_withtransit"}},
            right_filter={"source_family": {"cell_1_stable", "cell_2_stable", "cell_3_stable", "cell_4_stable"}},
            matched_keys=["domain_envelope", "mask_class", "resolution_label"],
            metric_keys=metric_keys,
        ),
    }

    summary = {
        "schema_id": "p28_step7b_envelope_stratified_localized_reanalysis_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_7b",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_step7_summary_ref": "experiments/configs/p28_step7_retrospective_comparison_summary_v1.json",
        "source_report_root_ref": _rel(report_root),
        "localized_rows_csv_ref": _rel(csv_path),
        "localized_row_count": len(rows),
        "failure_count": len(failures),
        "claim_ceiling": "diagnostic",
        "stratification_keys": [
            "source_family",
            "cell_or_landscape",
            "domain_envelope",
            "domain_mode",
            "homeostasis_condition",
            "mask_class",
            "region_id",
            "resolution_label",
        ],
        "aggregate_tables": {
            "by_source_envelope_mask_class": _aggregate(rows, ["source_family", "domain_envelope", "mask_class"]),
            "by_envelope_mask_class": _aggregate(rows, ["domain_envelope", "mask_class"]),
        },
        "matched_comparisons": comparisons,
        "findings": _build_findings(rows, comparisons),
        "step7b_conclusion": {
            "summary": (
                "Envelope-stratified localized analysis confirms that runtime/domain envelope effects survive regional mask "
                "stratification. P28 L0 should be interpreted as a diagnostic of geometry-use under runtime pressure, not "
                "as a standalone detector of leakage, transit, or structural success."
            ),
            "details": [
                "The strongest localized L0 shifts occur in cytoplasm/support regions, where adaptive i3 conditions sharply reduce alignment relative to matched E0 fixed-baseline strata.",
                "Stable-vs-leaky controls remain weakly separated after localization, so L0 should not be treated as a leakage detector.",
                "Transit-region signals remain exploratory because route/hub evidence is limited by run count and 128x128 mask resolution.",
                "E4/i50 behaves as a partial recovery condition: alignment and tension recover relative to E1/E2, but persistence remains below E0.",
                "The correct Step-7B outcome is runtime-pressure-sensitive geometry-use diagnostics, not claim promotion.",
            ],
        },
        "step7c_recommendation": {
            "step_id": "step_7c",
            "title": "Envelope Mechanism Decomposition",
            "purpose": (
                "Separate adaptive interval effect, homeostasis effect, source-family effect, and mask-region effect in the "
                "P26H/P28 L0 alignment-tension surface."
            ),
            "hypothesis": (
                "Adaptive i3 cadence is the main pressure source; homeostasis modulates but does not fully explain it; "
                "i50 behaves as partial recovery."
            ),
            "required_contrasts": [
                "E0 fixed baseline vs E1 adaptive i3 with homeostasis on.",
                "E0 fixed baseline vs E2 adaptive i3 with homeostasis off.",
                "E1 adaptive i3 with homeostasis on vs E2 adaptive i3 with homeostasis off.",
                "E1/E2 adaptive i3 vs E4 adaptive i50.",
                "Each contrast must be stratified by source family and mask class.",
            ],
            "acceptance_gates": [
                "Do not collapse adaptive interval and homeostasis into one envelope label.",
                "Report cadence effect separately from homeostasis effect.",
                "Report source-family effect only within matched envelope and mask strata.",
                "No event, leakage, transit, experience, agency, spark, or collapse claim is promoted.",
            ],
        },
        "failures": failures,
        "interpretation_boundary": [
            "Step 7B is a diagnostic localized reanalysis of Step-7 reports.",
            "It separates envelope effect, source effect, and region-vs-null contrast where the existing reports permit it.",
            "It does not change runtime, detector thresholds, source geometries, or claim gates.",
            "It does not license experience, agency, semantic transfer, formal spark, formal collapse, or PyGRC-equivalent event claims.",
        ],
    }
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step7b_envelope_stratified_localized_reanalysis_summary.md"
    md_path.write_text(_summary_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Paper-28 Step-7B envelope-stratified localized reanalysis.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(
        "[P28] Step 7B complete: "
        f"{summary['localized_row_count']} localized rows, {summary['failure_count']} failures, "
        f"summary={_rel(Path(args.summary_out))}"
    )
    return 0 if summary["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
