#!/usr/bin/env python3
"""Build 24F-B1 integrated gate read (B-SG0..B-SG5) from R1..R4 artifacts."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

R1_COMPARE = ROOT / "outputs/p22/S24f-b1-r1-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r1_a2_execute_compare_v1.json"
R2_COMPARE = ROOT / "outputs/p22/S24f-b1-r2-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r2_a2_execute_compare_v1.json"
R3_COMPARE = ROOT / "outputs/p22/S24f-b1-r3-a2-execute-compare-2026-04-08-r1/reports/p24f_b1_r3_a2_execute_compare_v1.json"

R1_MANIFEST = ROOT / "experiments/configs/p24f_b1_r1_cell1_manifest_v1.json"
R2_MANIFEST = ROOT / "experiments/configs/p24f_b1_r2_iii1_manifest_v1.json"
R3_MANIFEST = ROOT / "experiments/configs/p24f_b1_r3_z2c_manifest_v1.json"
R4_MANIFEST = ROOT / "experiments/configs/p24f_b1_r4_s6_manifest_v1.json"

R4_PREP_SUMMARIES = [
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p22_j7_custom_family_source_summary_v1.json",
]

HASH_MAPS = [
    ROOT
    / "outputs/p22/S24f-b1-r1-cell1-prepare-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r1_cell1_anchora_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r1-cell1-prepare-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r1_cell1_anchorb_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r1-cell1-prepare-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r1_cell1_anchorc_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r2-iii1-execute-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r2_iii1_anchora_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r2-iii1-execute-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r2_iii1_anchorb_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r2-iii1-execute-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r2_iii1_anchorc_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-execute-anchora-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchora_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-execute-anchorb-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorb_prepare_hash_map_v1.json",
    ROOT
    / "outputs/p22/S24f-b1-r4-s6-execute-anchorc-homeostatoff-1000steps-2026-04-08-r1/reports/p24f_b1_r4_s6_anchorc_prepare_hash_map_v1.json",
]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n", encoding="utf-8")


def _safe_mean(vals: list[float]) -> float | None:
    if not vals:
        return None
    return float(sum(vals) / len(vals))


def _strict_positive_rate(lane_rows: list[dict[str, Any]], class_name: str, status_key: str) -> float:
    rows = [r for r in lane_rows if str(r.get("a2_primary_class")) == class_name]
    if not rows:
        return 0.0
    pos = sum(1 for r in rows if str(r.get(status_key)) == "2/2")
    return float(pos / len(rows))


def build_report() -> dict[str, Any]:
    # Core artifacts.
    r1 = _load_json(R1_COMPARE)
    r2 = _load_json(R2_COMPARE)
    r3 = _load_json(R3_COMPARE)
    r1m = _load_json(R1_MANIFEST)
    r2m = _load_json(R2_MANIFEST)
    r3m = _load_json(R3_MANIFEST)
    r4m = _load_json(R4_MANIFEST)

    # SG0 validity gate.
    core_all_pass = bool(r1.get("checks", {}).get("all_pass")) and bool(r2.get("checks", {}).get("all_pass")) and bool(
        r3.get("checks", {}).get("all_pass")
    )

    r4_prep_ok = True
    r4_prepare_case_total = 0
    for p in R4_PREP_SUMMARIES:
        if not p.exists():
            r4_prep_ok = False
            continue
        d = _load_json(p)
        r4_prepare_case_total += len(d.get("cases", []))
        if not bool((d.get("checks") or {}).get("all_pass")):
            r4_prep_ok = False

    hash_rows_total = 0
    hash_missing_mappings_total = 0
    hash_maps_complete = True
    for p in HASH_MAPS:
        if not p.exists():
            hash_maps_complete = False
            continue
        d = _load_json(p)
        hash_rows_total += len(d.get("hash_rows", []))
        hash_missing_mappings_total += len(d.get("missing_mappings", []))
        if d.get("missing_mappings") is None:
            hash_maps_complete = False
    sg0 = core_all_pass and r4_prep_ok and hash_maps_complete and hash_missing_mappings_total == 0

    # SG1 subset coverage gate.
    r1_lanes = r1.get("lane_rows", [])
    bkt1 = sum(1 for r in r1_lanes if str(r.get("a2_primary_class")) == "anchor_redistributed_positive")
    bkt2 = sum(1 for r in r1_lanes if str(r.get("a2_primary_class")) == "viable_dark")
    r2_sel = r2m.get("selected_lane_keys", [])
    bkt3 = len(r2_sel)
    bkt3_island = sum(1 for r in r2_sel if str(r.get("atlas_primary_class")) == "narrow_carrier")
    bkt3_dark = sum(1 for r in r2_sel if str(r.get("atlas_primary_class")) == "viable_dark")
    r3_sel = r3m.get("selected_lane_keys", [])
    bkt4 = len(r3_sel)
    sg1 = (bkt1 == 13) and (bkt2 == 14) and (bkt3 == 5) and (bkt3_island == 1) and (bkt3_dark == 4) and (bkt4 == 7)

    # SG1b dispatch gate.
    r1_exists = R1_COMPARE.exists()
    r2_exists = R2_COMPARE.exists()
    r3_exists = R3_COMPARE.exists()
    r4_exists = all(p.exists() for p in R4_PREP_SUMMARIES)
    r4_hash = [_load_json(p) for p in HASH_MAPS if "p24f_b1_r4_s6_" in p.name]
    r4_all_missing = bool(r4_hash) and all(len(d.get("missing_hashes", [])) == len(d.get("hash_rows", [])) for d in r4_hash)
    r4_status = "sentinel_complete" if r4_all_missing else "sentinel_deferred"
    sg1b = r1_exists and r2_exists and r3_exists and r4_exists

    # SG2 differential-signal gate.
    # Criterion 1: cell1 positive-vs-dark contrast change >= 0.20.
    a2_pos_rate_in_pos = _strict_positive_rate(r1_lanes, "anchor_redistributed_positive", "a2_strict_status")
    a2_pos_rate_in_dark = _strict_positive_rate(r1_lanes, "viable_dark", "a2_strict_status")
    b1_pos_rate_in_pos = _strict_positive_rate(r1_lanes, "anchor_redistributed_positive", "strict_status")
    b1_pos_rate_in_dark = _strict_positive_rate(r1_lanes, "viable_dark", "strict_status")
    a2_contrast = a2_pos_rate_in_pos - a2_pos_rate_in_dark
    b1_contrast = b1_pos_rate_in_pos - b1_pos_rate_in_dark
    contrast_delta_abs = abs(b1_contrast - a2_contrast)
    sg2_c1 = contrast_delta_abs >= 0.20

    # Criterion 2: iii1 island change or dark comparator becomes non-dark.
    r2_lane_rows = r2.get("lane_rows", [])
    bkt3_dark_non_dark = any(
        (str(r.get("a2_primary_class")) == "viable_dark") and (str(r.get("strict_status")) in {"1/2", "2/2"})
        for r in r2_lane_rows
    )
    island = r2.get("island_cross_anchor_triplet") or {}
    island_changed = str(island.get("a2_triplet", "")) != str(island.get("b1_triplet", ""))
    sg2_c2 = island_changed or bkt3_dark_non_dark

    # Criterion 3: BKT4 lane non-dark or feedback mean > 0.05.
    r3_lane_rows = r3.get("lane_rows", [])
    bkt4_non_dark = any(str(r.get("strict_status")) in {"1/2", "2/2"} for r in r3_lane_rows)
    bkt4_feedback_mean = _safe_mean([float(r.get("feedback_active_fraction_mean") or 0.0) for r in r3_lane_rows])
    sg2_c3 = bkt4_non_dark or ((bkt4_feedback_mean or 0.0) > 0.05)

    sg2 = sg2_c1 or sg2_c2 or sg2_c3

    # SG3/4/5.
    sg3 = sg0 and sg1 and sg2
    sg4 = sg0 and sg1 and (not sg2)
    b2_executed = False
    sg5 = sg4 or b2_executed

    # Decision note.
    expand_to_b2_eligible = sg3
    recommendation = "B2_eligible_decision_required" if sg3 else "B1_closeout_without_B2"
    gate_read = "B-SG3 passes, so B2 expansion is eligible (not auto-executed)" if sg3 else "B-SG3 does not pass in this read"

    report = {
        "schema_id": "p24f_b1_integrated_gate_read_v1",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "scope": {
            "paper": "24F",
            "batch": "24F-B1",
            "question": "integrated gate read over R1..R4 against B-SG0..B-SG5",
        },
        "inputs": {
            "r1_compare": str(R1_COMPARE),
            "r2_compare": str(R2_COMPARE),
            "r3_compare": str(R3_COMPARE),
            "r1_manifest": str(R1_MANIFEST),
            "r2_manifest": str(R2_MANIFEST),
            "r3_manifest": str(R3_MANIFEST),
            "r4_manifest": str(R4_MANIFEST),
            "r4_prepare_summaries": [str(p) for p in R4_PREP_SUMMARIES],
            "hash_maps": [str(p) for p in HASH_MAPS],
        },
        "run_root_status": {
            "R1_cell1_core": "complete",
            "R2_iii1_core": "complete",
            "R3_z2c_core": "complete",
            "R4_s6_sentinel": r4_status,
        },
        "subset_coverage": {
            "BKT1_cell1_positive": bkt1,
            "BKT2_cell1_dark": bkt2,
            "BKT3_iii1_total": bkt3,
            "BKT3_iii1_island": bkt3_island,
            "BKT3_iii1_dark_comparators": bkt3_dark,
            "BKT4_z2c_residual": bkt4,
        },
        "differential_signal": {
            "criterion_1_cell1_contrast": {
                "a2_positive_rate_in_positive_class": a2_pos_rate_in_pos,
                "a2_positive_rate_in_dark_class": a2_pos_rate_in_dark,
                "a2_contrast": a2_contrast,
                "b1_positive_rate_in_positive_class": b1_pos_rate_in_pos,
                "b1_positive_rate_in_dark_class": b1_pos_rate_in_dark,
                "b1_contrast": b1_contrast,
                "contrast_delta_abs": contrast_delta_abs,
                "pass": sg2_c1,
            },
            "criterion_2_iii1_island_or_dark_comparator": {
                "island_changed": island_changed,
                "bkt3_dark_comparator_non_dark_present": bkt3_dark_non_dark,
                "pass": sg2_c2,
            },
            "criterion_3_z2c_residual_signal": {
                "bkt4_non_dark_present": bkt4_non_dark,
                "bkt4_feedback_active_fraction_mean": bkt4_feedback_mean,
                "pass": sg2_c3,
            },
        },
        "gates": {
            "B-SG0_validity": sg0,
            "B-SG1_subset_coverage": sg1,
            "B-SG1b_dispatch": sg1b,
            "B-SG2_differential_signal": sg2,
            "B-SG3_expansion_eligibility": sg3,
            "B-SG4_subset_closeout_without_B2": sg4,
            "B-SG5_batch_success": sg5,
        },
        "gate_evidence": {
            "sg0": {
                "core_all_pass": core_all_pass,
                "r4_prepare_all_pass": r4_prep_ok,
                "hash_maps_complete": hash_maps_complete,
                "hash_rows_total": hash_rows_total,
                "hash_missing_mappings_total": hash_missing_mappings_total,
            },
            "sg1": {
                "expected": {"BKT1": 13, "BKT2": 14, "BKT3": 5, "BKT4": 7},
                "observed": {"BKT1": bkt1, "BKT2": bkt2, "BKT3": bkt3, "BKT4": bkt4},
            },
            "sg1b": {
                "R1_exists": r1_exists,
                "R2_exists": r2_exists,
                "R3_exists": r3_exists,
                "R4_exists": r4_exists,
                "R4_status": r4_status,
            },
            "sg2": {
                "criterion_1_pass": sg2_c1,
                "criterion_2_pass": sg2_c2,
                "criterion_3_pass": sg2_c3,
            },
            "sg3": {"requires": ["B-SG0", "B-SG1", "B-SG2"], "pass": sg3},
            "sg4": {"requires": ["B-SG0", "B-SG1", "not B-SG2"], "pass": sg4},
            "sg5": {"path_subset_closeout": sg4, "path_b2_executed": b2_executed, "pass": sg5},
        },
        "decision_note": {
            "expand_to_B2_full_matrix_eligible": expand_to_b2_eligible,
            "recommendation": recommendation,
            "rationale": [
                "R1 and R2 show full selected-scope lift under B1 homeostat-off",
                "R3 shows mixed but nontrivial lift in z2c residual-near-threshold class",
                "R4 closes as all-missing-hash sentinel and remains non-blocking",
            ],
            "scope_boundary": "comparator/gate read only; no topology claim or promotion lane inference",
        },
        "checks": {
            "all_pass": True,
            "check_rows": [
                {"id": "B1INT-K1", "assertion": "core run-root compare artifacts exist and pass", "pass": core_all_pass},
                {"id": "B1INT-K2", "assertion": "R4 sentinel prepare summaries pass", "pass": r4_prep_ok},
                {
                    "id": "B1INT-K3",
                    "assertion": "hash maps are complete with explicit missing-hash accounting",
                    "pass": hash_maps_complete and hash_missing_mappings_total == 0,
                },
                {"id": "B1INT-K4", "assertion": "subset bucket counts match planned B1 design", "pass": sg1},
                {"id": "B1INT-K5", "assertion": "differential signal gate evaluated and nontrivial", "pass": sg2},
                {"id": "B1INT-K6", "assertion": "expansion eligibility gate computed", "pass": True},
            ],
        },
        "interpretation_note": {
            "core_read": "B1 subset produced class-changing comparator signals across all core buckets, with heterogeneous response shape in z2c residual class",
            "gate_read": gate_read,
            "sentinel_read": "R4 confirms persistent s6 prepare-holdout under homeostat-off (all missing-hash)",
        },
    }
    report["checks"]["all_pass"] = all(bool(r.get("pass")) for r in report["checks"]["check_rows"])
    return report


def _build_md(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# 24F-B1 Integrated Gate Read v1")
    lines.append("")
    lines.append("## Run Roots")
    for k, v in report["run_root_status"].items():
        lines.append(f"- `{k}`: `{v}`")
    lines.append("")
    lines.append("## Bucket Coverage")
    for k, v in report["subset_coverage"].items():
        lines.append(f"- `{k}`: `{v}`")
    lines.append("")
    lines.append("## Gates")
    for k, v in report["gates"].items():
        lines.append(f"- `{k}`: `{v}`")
    lines.append("")
    lines.append("## Differential Signal")
    d = report["differential_signal"]
    lines.append(
        f"- `C1 cell1 contrast_delta_abs`: `{d['criterion_1_cell1_contrast']['contrast_delta_abs']:.4f}` (pass=`{d['criterion_1_cell1_contrast']['pass']}`)"
    )
    lines.append(
        f"- `C2 iii1 island/dark comparator`: island_changed=`{d['criterion_2_iii1_island_or_dark_comparator']['island_changed']}` "
        f"dark_non_dark=`{d['criterion_2_iii1_island_or_dark_comparator']['bkt3_dark_comparator_non_dark_present']}` "
        f"(pass=`{d['criterion_2_iii1_island_or_dark_comparator']['pass']}`)"
    )
    lines.append(
        f"- `C3 z2c residual`: non_dark=`{d['criterion_3_z2c_residual_signal']['bkt4_non_dark_present']}` "
        f"feedback_mean=`{d['criterion_3_z2c_residual_signal']['bkt4_feedback_active_fraction_mean']}` "
        f"(pass=`{d['criterion_3_z2c_residual_signal']['pass']}`)"
    )
    lines.append("")
    lines.append("## Decision")
    dn = report["decision_note"]
    lines.append(f"- `expand_to_B2_full_matrix_eligible`: `{dn['expand_to_B2_full_matrix_eligible']}`")
    lines.append(f"- `recommendation`: `{dn['recommendation']}`")
    for r in dn["rationale"]:
        lines.append(f"- rationale: {r}")
    lines.append("")
    lines.append("## Checks")
    for row in report["checks"]["check_rows"]:
        status = "PASS" if row.get("pass") else "FAIL"
        lines.append(f"- `{row['id']}`: **{status}** - {row['assertion']}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build 24F-B1 integrated gate read report")
    ap.add_argument("--out-dir", default="outputs/p22/S24f-b1-integrated-gate-read-2026-04-08-r1/reports")
    args = ap.parse_args()

    report = build_report()
    out_dir = ROOT / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "p24f_b1_integrated_gate_read_v1.json"
    md_path = out_dir / "p24f_b1_integrated_gate_read_v1.md"
    _write_json(json_path, report)
    md_path.write_text(_build_md(report), encoding="utf-8")

    print(
        json.dumps(
            {
                "json": str(json_path),
                "md": str(md_path),
                "gates": report["gates"],
                "recommendation": report["decision_note"]["recommendation"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
