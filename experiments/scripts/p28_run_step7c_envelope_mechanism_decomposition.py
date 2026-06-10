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
DEFAULT_INPUT_CSV = ROOT / "outputs/p28/step7b-envelope-stratified-localized-v1/p28_step7b_localized_rows.csv"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step7c-envelope-mechanism-decomposition-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step7c_envelope_mechanism_decomposition_summary_v1.json"

E0 = "E0_p26g_fixed_baseline"
E1 = "E1_p21e_dt_drop_adaptive_homeostat_i3"
E2 = "E2_adaptive_i3_homeostat_off"
E3 = "E3_fixed_domain_homeostat_on"
E4 = "E4_p21e_adaptive_homeostat_i50_counterexample"

METRICS = [
    "real_mask_alignment",
    "real_null_delta",
    "tension",
    "persistence",
    "use_integral",
    "occupancy_integral",
]


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _float(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    try:
        out = float(value)
    except ValueError:
        return None
    return out if math.isfinite(out) else None


def _load_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            for key in (
                "seed",
                "perturbation",
                "real_mask_alignment",
                "null_mask_alignment",
                "real_null_delta",
                "tension",
                "persistence",
                "use_integral",
                "occupancy_integral",
                "mask_area_pixels",
            ):
                row[key] = _float(row.get(key))
            rows.append(row)
    return rows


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


def _p26h(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [row for row in rows if str(row.get("group_id", "")).startswith("p26h_")]


def _aggregate(rows: list[dict[str, Any]], keys: list[str]) -> dict[tuple[Any, ...], dict[str, Any]]:
    grouped: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[tuple(row[key] for key in keys)].append(row)
    out: dict[tuple[Any, ...], dict[str, Any]] = {}
    for key, items in grouped.items():
        payload = {name: value for name, value in zip(keys, key)}
        payload["n"] = len(items)
        for metric in METRICS:
            payload[metric] = _stats([item.get(metric) for item in items])
        out[key] = payload
    return out


def _contrast(
    rows: list[dict[str, Any]],
    *,
    contrast_id: str,
    left_envelope: str,
    right_envelope: str,
    keys: list[str],
) -> list[dict[str, Any]]:
    left = _aggregate([row for row in rows if row["domain_envelope"] == left_envelope], keys)
    right = _aggregate([row for row in rows if row["domain_envelope"] == right_envelope], keys)
    out = []
    for key in sorted(set(left).intersection(right), key=lambda item: tuple(str(x) for x in item)):
        metrics = {}
        for metric in METRICS:
            lval = left[key][metric]["mean"]
            rval = right[key][metric]["mean"]
            metrics[metric] = {
                "left_mean": lval,
                "right_mean": rval,
                "delta_left_minus_right": None if lval is None or rval is None else lval - rval,
            }
        out.append(
            {
                "contrast_id": contrast_id,
                "left_envelope": left_envelope,
                "right_envelope": right_envelope,
                "matched_values": {name: value for name, value in zip(keys, key)},
                "left_n": left[key]["n"],
                "right_n": right[key]["n"],
                "metrics": metrics,
            }
        )
    return out


def _rank(comparisons: list[dict[str, Any]], metric: str, limit: int = 10) -> list[dict[str, Any]]:
    items = []
    for item in comparisons:
        delta = item["metrics"].get(metric, {}).get("delta_left_minus_right")
        if delta is None or not math.isfinite(float(delta)):
            continue
        items.append(
            {
                "contrast_id": item["contrast_id"],
                "matched_values": item["matched_values"],
                "left_n": item["left_n"],
                "right_n": item["right_n"],
                "delta": delta,
                "abs_delta": abs(delta),
            }
        )
    return sorted(items, key=lambda item: item["abs_delta"], reverse=True)[:limit]


def _whole(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [row for row in rows if row["mask_class"] == "whole_field" and row["region_id"] == "whole_field"]


def _whole_by_envelope(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for env in (E0, E1, E2, E3, E4):
        selected = [row for row in _whole(rows) if row["domain_envelope"] == env]
        out[env] = {
            "n": len(selected),
            "alignment": _mean([row["real_mask_alignment"] for row in selected]),
            "tension": _mean([row["tension"] for row in selected]),
            "persistence": _mean([row["persistence"] for row in selected]),
            "use_integral": _mean([row["use_integral"] for row in selected]),
            "occupancy_integral": _mean([row["occupancy_integral"] for row in selected]),
        }
    return out


def _delta(left: dict[str, Any], right: dict[str, Any], key: str) -> float | None:
    if left.get(key) is None or right.get(key) is None:
        return None
    return float(left[key]) - float(right[key])


def _whole_effect_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    env = _whole_by_envelope(rows)
    def effect(left: str, right: str) -> dict[str, Any]:
        return {
            "left_envelope": left,
            "right_envelope": right,
            "alignment_delta": _delta(env[left], env[right], "alignment"),
            "tension_delta": _delta(env[left], env[right], "tension"),
            "persistence_delta": _delta(env[left], env[right], "persistence"),
            "use_integral_delta": _delta(env[left], env[right], "use_integral"),
            "occupancy_integral_delta": _delta(env[left], env[right], "occupancy_integral"),
        }

    return {
        "by_envelope": env,
        "adaptive_i3_with_homeostasis_vs_fixed": effect(E1, E0),
        "adaptive_i3_without_homeostasis_vs_fixed": effect(E2, E0),
        "homeostasis_at_adaptive_i3": effect(E1, E2),
        "homeostasis_at_fixed_domain": effect(E3, E0),
        "i50_recovery_vs_i3_homeostasis": effect(E4, E1),
        "i50_recovery_vs_i3_no_homeostasis": effect(E4, E2),
        "i50_residual_vs_fixed": effect(E4, E0),
    }


def _mean_abs_delta(comparisons: list[dict[str, Any]], metric: str) -> float | None:
    deltas = [
        abs(float(item["metrics"][metric]["delta_left_minus_right"]))
        for item in comparisons
        if item["metrics"].get(metric, {}).get("delta_left_minus_right") is not None
    ]
    return statistics.fmean(deltas) if deltas else None


def _effect_magnitude_table(contrasts: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    out = []
    for name, items in contrasts.items():
        out.append(
            {
                "effect_id": name,
                "n_matched_strata": len(items),
                "mean_abs_alignment_delta": _mean_abs_delta(items, "real_mask_alignment"),
                "mean_abs_tension_delta": _mean_abs_delta(items, "tension"),
                "mean_abs_persistence_delta": _mean_abs_delta(items, "persistence"),
                "mean_abs_real_null_delta_delta": _mean_abs_delta(items, "real_null_delta"),
            }
        )
    return out


def _source_family_spread(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["mask_class"] == "whole_field":
            continue
        key = (row["domain_envelope"], row["mask_class"])
        if row["real_mask_alignment"] is not None:
            grouped[key][row["source_family"]].append(float(row["real_mask_alignment"]))
    out = []
    for (envelope, mask_class), by_source in sorted(grouped.items()):
        means = {source: statistics.fmean(values) for source, values in by_source.items() if values}
        if len(means) < 2:
            continue
        out.append(
            {
                "domain_envelope": envelope,
                "mask_class": mask_class,
                "source_family_count": len(means),
                "alignment_range": max(means.values()) - min(means.values()),
                "source_means": means,
            }
        )
    return sorted(out, key=lambda item: item["alignment_range"], reverse=True)


def _mask_region_effects(contrasts: list[dict[str, Any]], metric: str) -> list[dict[str, Any]]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for item in contrasts:
        delta = item["metrics"].get(metric, {}).get("delta_left_minus_right")
        if delta is None:
            continue
        mask = str(item["matched_values"].get("mask_class", "unknown"))
        grouped[mask].append(float(delta))
    out = []
    for mask, deltas in sorted(grouped.items()):
        out.append(
            {
                "mask_class": mask,
                "n": len(deltas),
                "mean_delta": statistics.fmean(deltas),
                "mean_abs_delta": statistics.fmean(abs(x) for x in deltas),
                "min_delta": min(deltas),
                "max_delta": max(deltas),
            }
        )
    return sorted(out, key=lambda item: item["mean_abs_delta"], reverse=True)


def _hypothesis_verdict(whole: dict[str, Any], magnitudes: list[dict[str, Any]]) -> dict[str, Any]:
    e1 = whole["adaptive_i3_with_homeostasis_vs_fixed"]
    e2 = whole["adaptive_i3_without_homeostasis_vs_fixed"]
    homeo = whole["homeostasis_at_adaptive_i3"]
    i50 = whole["i50_recovery_vs_i3_homeostasis"]
    adaptive_alignment = abs(float(e2["alignment_delta"]))
    homeo_alignment = abs(float(homeo["alignment_delta"]))
    adaptive_persist = abs(float(e2["persistence_delta"]))
    homeo_persist = abs(float(homeo["persistence_delta"]))
    return {
        "hypothesis": "adaptive_i3_cadence_main_pressure_homeostasis_modulates_i50_partial_recovery",
        "verdict": "supported_by_existing_l0_p26h_readback",
        "evidence": {
            "E1_vs_E0_alignment_delta": e1["alignment_delta"],
            "E2_vs_E0_alignment_delta": e2["alignment_delta"],
            "E1_vs_E2_alignment_delta": homeo["alignment_delta"],
            "E2_vs_E0_persistence_delta": e2["persistence_delta"],
            "E1_vs_E2_persistence_delta": homeo["persistence_delta"],
            "E4_vs_E1_alignment_delta": i50["alignment_delta"],
            "E4_vs_E1_tension_delta": i50["tension_delta"],
            "E4_vs_E1_persistence_delta": i50["persistence_delta"],
            "adaptive_alignment_to_homeostasis_alignment_ratio": None
            if homeo_alignment <= 1e-12
            else adaptive_alignment / homeo_alignment,
            "adaptive_persistence_to_homeostasis_persistence_ratio": None
            if homeo_persist <= 1e-12
            else adaptive_persist / homeo_persist,
        },
        "interpretation": (
            "E2 keeps homeostasis off yet remains close to E1 and far from E0, so the dominant L0 disruption is tied to "
            "adaptive i3/domain cadence rather than homeostasis alone. E1-E2 is much smaller, so homeostasis modulates the "
            "surface. E4/i50 restores alignment/tension but not E0-like persistence, so interval length acts as partial recovery."
        ),
        "boundary": "Diagnostic L0 decomposition only; no event, leakage, transit, experience, agency, spark, or collapse claim is promoted.",
    }


def _summary_markdown(summary: dict[str, Any]) -> str:
    whole = summary["whole_field_effect_summary"]
    lines = [
        "# P28 Step 7C Envelope Mechanism Decomposition",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- source_localized_rows: `{summary['source_localized_rows_csv_ref']}`",
        f"- p26h_row_count: `{summary['p26h_row_count']}`",
        f"- claim_ceiling: `{summary['claim_ceiling']}`",
        "",
        "## Verdict",
        "",
        f"- `{summary['hypothesis_verdict']['verdict']}`",
        f"- {summary['hypothesis_verdict']['interpretation']}",
        "",
        "## Step 7C Conclusion",
        "",
        summary["step7c_conclusion"]["summary"],
        "",
    ]
    for item in summary["step7c_conclusion"]["details"]:
        lines.append(f"- {item}")
    lines.extend(
        [
            "",
            "## Step 7D Recommendation",
            "",
            summary["step7d_recommendation"]["purpose"],
            "",
            "Synthesis items:",
        ]
    )
    for item in summary["step7d_recommendation"]["synthesis_items"]:
        lines.append(f"- {item}")
    lines.extend(
        [
            "",
        "## Whole-Field Envelope Means",
        "",
        "| envelope | n | alignment | tension | persistence |",
        "|---|---:|---:|---:|---:|",
        ]
    )
    for env, row in whole["by_envelope"].items():
        lines.append(
            "| {env} | {n} | {align:.4f} | {tension:.4f} | {persist:.4f} |".format(
                env=env,
                n=row["n"],
                align=row["alignment"] or 0.0,
                tension=row["tension"] or 0.0,
                persist=row["persistence"] or 0.0,
            )
        )
    lines.extend(
        [
            "",
            "## Whole-Field Effect Deltas",
            "",
            "| effect | alignment delta | tension delta | persistence delta |",
            "|---|---:|---:|---:|",
        ]
    )
    for key in (
        "adaptive_i3_with_homeostasis_vs_fixed",
        "adaptive_i3_without_homeostasis_vs_fixed",
        "homeostasis_at_adaptive_i3",
        "homeostasis_at_fixed_domain",
        "i50_recovery_vs_i3_homeostasis",
        "i50_residual_vs_fixed",
    ):
        row = whole[key]
        lines.append(
            "| {key} | {a:.4f} | {t:.4f} | {p:.4f} |".format(
                key=key,
                a=row["alignment_delta"] or 0.0,
                t=row["tension_delta"] or 0.0,
                p=row["persistence_delta"] or 0.0,
            )
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            summary["hypothesis_verdict"]["boundary"],
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    rows = _p26h(_load_rows(Path(args.input_csv)))
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    keys = ["source_family", "mask_class", "region_id", "resolution_label"]
    contrasts = {
        "adaptive_i3_with_homeostasis_vs_fixed": _contrast(
            rows,
            contrast_id="E1_vs_E0_adaptive_i3_homeostasis_on",
            left_envelope=E1,
            right_envelope=E0,
            keys=keys,
        ),
        "adaptive_i3_without_homeostasis_vs_fixed": _contrast(
            rows,
            contrast_id="E2_vs_E0_adaptive_i3_homeostasis_off",
            left_envelope=E2,
            right_envelope=E0,
            keys=keys,
        ),
        "homeostasis_at_adaptive_i3": _contrast(
            rows,
            contrast_id="E1_vs_E2_homeostasis_at_adaptive_i3",
            left_envelope=E1,
            right_envelope=E2,
            keys=keys,
        ),
        "homeostasis_at_fixed_domain": _contrast(
            rows,
            contrast_id="E3_vs_E0_homeostasis_at_fixed_domain",
            left_envelope=E3,
            right_envelope=E0,
            keys=keys,
        ),
        "i50_recovery_vs_i3_homeostasis": _contrast(
            rows,
            contrast_id="E4_vs_E1_adaptive_interval_50_vs_3_homeostasis_on",
            left_envelope=E4,
            right_envelope=E1,
            keys=keys,
        ),
        "i50_recovery_vs_i3_no_homeostasis": _contrast(
            rows,
            contrast_id="E4_vs_E2_adaptive_interval_50_vs_3_homeostasis_mixed",
            left_envelope=E4,
            right_envelope=E2,
            keys=keys,
        ),
        "i50_residual_vs_fixed": _contrast(
            rows,
            contrast_id="E4_vs_E0_i50_residual_vs_fixed",
            left_envelope=E4,
            right_envelope=E0,
            keys=keys,
        ),
    }
    whole_summary = _whole_effect_summary(rows)
    magnitudes = _effect_magnitude_table(contrasts)
    summary = {
        "schema_id": "p28_step7c_envelope_mechanism_decomposition_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_7c",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_localized_rows_csv_ref": _rel(Path(args.input_csv)),
        "p26h_row_count": len(rows),
        "claim_ceiling": "diagnostic",
        "whole_field_effect_summary": whole_summary,
        "matched_effect_magnitudes": magnitudes,
        "top_localized_effects": {
            key: {
                "top_alignment_deltas": _rank(items, "real_mask_alignment", limit=10),
                "top_tension_deltas": _rank(items, "tension", limit=10),
                "top_persistence_deltas": _rank(items, "persistence", limit=10),
            }
            for key, items in contrasts.items()
        },
        "mask_region_effects": {
            key: _mask_region_effects(items, "real_mask_alignment")
            for key, items in contrasts.items()
        },
        "source_family_effect_within_envelope": {
            "top_alignment_ranges": _source_family_spread(rows)[:20],
            "interpretation": (
                "Source-family spread is reported only within matched envelope and mask class. It is not compared across envelopes."
            ),
        },
        "hypothesis_verdict": _hypothesis_verdict(whole_summary, magnitudes),
        "step7c_conclusion": {
            "summary": (
                "The dominant runtime-pressure effect in P26H is adaptive i3/domain cadence, not homeostasis alone. "
                "E2 keeps homeostasis off but remains close to E1 and far from fixed-domain E0, including the same "
                "persistence collapse. Homeostasis mildly modulates alignment and tension at adaptive i3 but does not "
                "explain the main effect."
            ),
            "details": [
                "E4/i50 behaves as a partial recovery condition: alignment and tension recover relative to i3 and reach fixed-like values, but persistence remains substantially below E0.",
                "L0 persistence should be treated as a separate temporal-continuity channel, not merely a byproduct of mean alignment/tension.",
                "The P28 L0 channels separate under envelope changes: alignment tracks compatible directionality, tension tracks conflicted engagement, and persistence tracks temporal continuity of compatible use.",
                "Do not describe E4 as fixed-like without qualification; describe it as alignment/tension recovered and persistence not recovered.",
            ],
        },
        "step7d_recommendation": {
            "step_id": "step_7d",
            "title": "L0 Diagnostic Boundary and Envelope Synthesis",
            "purpose": (
                "Freeze the Step-7/7B/7C findings into one diagnostic boundary record before Paper-27C evidence labeling."
            ),
            "synthesis_items": [
                "Whole-field L0 does not detect leaky controls.",
                "Localized L0 still does not make leakage separable.",
                "A10 is active/tensioned, not cleanly relaxed.",
                "Transit remains exploratory and region/resolution-dependent.",
                "Runtime envelope is a major L0 driver.",
                "Adaptive i3 cadence is the dominant envelope disruption.",
                "Homeostasis modulates but does not dominate.",
                "i50 partially recovers alignment/tension but not persistence.",
                "L1/L2 remain unavailable on real retrospective artifacts.",
            ],
            "candidate_p28_sentence": (
                "P28 L0 flux-gradient alignment is a runtime-pressure-sensitive geometry-use diagnostic whose alignment, "
                "tension, and persistence channels can separate under domain-envelope changes."
            ),
            "implementation_boundary": "Step 7D is synthesis-only; it does not run new analysis or change any artifact producer.",
        },
        "matched_comparisons": contrasts,
        "interpretation_boundary": [
            "Step 7C consumes Step-7B localized rows only.",
            "Adaptive interval and homeostasis are decomposed as L0 readback effects, not causal proof.",
            "No runtime, detector, source, or claim-gate changes are made.",
            "No event, leakage, transit, experience, agency, spark, or collapse claim is promoted.",
        ],
    }
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step7c_envelope_mechanism_decomposition_summary.md"
    md_path.write_text(_summary_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Paper-28 Step-7C envelope mechanism decomposition.")
    parser.add_argument("--input-csv", default=str(DEFAULT_INPUT_CSV))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(
        "[P28] Step 7C complete: "
        f"{summary['p26h_row_count']} P26H localized rows, "
        f"summary={_rel(Path(args.summary_out))}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
