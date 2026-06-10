#!/usr/bin/env python3
"""Build E-015 interpretation packet for E-014 topology witness surfaces."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, pstdev
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
MANIFEST_SCHEMA_ID = "p21e_output_manifest_v1"
POLICY_ID = "p21e_i11_e015_topology_interpretation_policy_v1"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _find_packet_summary_paths(source_root: Path) -> list[Path]:
    paths = sorted(source_root.glob("*/cell*/reports/p21e_i11_split_topology_packet_summary_v1.json"))
    if len(paths) != 8:
        raise ValueError(f"Expected 8 packet summary paths under {source_root}, observed={len(paths)}")
    return paths


def _find_witness_rows_paths(source_root: Path) -> list[Path]:
    paths = sorted(source_root.glob("*/cell*/reports/p21e_i11_split_topology_witness_rows_v1.json"))
    if len(paths) != 8:
        raise ValueError(f"Expected 8 witness-row paths under {source_root}, observed={len(paths)}")
    return paths


def _build_packet_feature_rows(packet_summary_paths: list[Path], *, repo_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in packet_summary_paths:
        payload = _read_json(path)
        rows.append(
            {
                "combo_id": str(payload.get("combo_id")),
                "combo_label": str(payload.get("combo_label")),
                "regime": str(payload.get("regime")),
                "cell_id": str(payload.get("cell_id")),
                "routeb_window_dip_present_any": bool(payload.get("routeb_window_dip_present_any")),
                "split_block_routeb_missing_fraction": float(payload.get("split_block_routeb_missing_fraction") or 0.0),
                "split_block_window_stability_missing_fraction": float(
                    payload.get("split_block_window_stability_missing_fraction") or 0.0
                ),
                "split_block_front_instability_only_fraction": float(
                    payload.get("split_block_front_instability_only_fraction") or 0.0
                ),
                "spark_mask_interface_fraction_mean": float(payload.get("spark_mask_interface_fraction_mean") or 0.0),
                "spark_component_count_mean": float(payload.get("spark_component_count_mean") or 0.0),
                "spark_largest_component_fraction_mean": float(payload.get("spark_largest_component_fraction_mean") or 0.0),
                "spark_neck_width_px_mean": float(payload.get("spark_neck_width_px_mean") or 0.0),
                "spark_pinch_score_mean": float(payload.get("spark_pinch_score_mean") or 0.0),
                "packet_summary_path": _rel(path, repo_root),
            }
        )
    rows.sort(key=lambda r: (str(r["combo_id"]), str(r["cell_id"])))
    return rows


def _build_legacy_saturation(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_regime: dict[str, set[tuple[Any, ...]]] = defaultdict(set)
    for row in rows:
        sig = (
            bool(row["routeb_window_dip_present_any"]),
            float(row["split_block_routeb_missing_fraction"]),
            float(row["split_block_window_stability_missing_fraction"]),
        )
        by_regime[str(row["regime"])].add(sig)

    stable_sigs = sorted(by_regime.get("stable", set()))
    unstable_sigs = sorted(by_regime.get("unstable", set()))
    saturated = (len(stable_sigs) == 1) and (len(unstable_sigs) == 1) and (stable_sigs != unstable_sigs)
    return {
        "schema_id": "p21e_i11_e015_legacy_signature_saturation_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "legacy_signature_fields": [
            "routeb_window_dip_present_any",
            "split_block_routeb_missing_fraction",
            "split_block_window_stability_missing_fraction",
        ],
        "stable_signatures": stable_sigs,
        "unstable_signatures": unstable_sigs,
        "legacy_signature_saturated": bool(saturated),
        "interpretation_note": (
            "Legacy gate signatures cleanly separate stable/unstable anchor packets but are low-resolution binary surfaces."
            if saturated
            else "Legacy gate signatures are not fully saturated and retain multiple signature states."
        ),
    }


def _cell_feature_stats(rows: list[dict[str, Any]], *, feature: str, cell_id: str) -> dict[str, Any]:
    stable = [float(r[feature]) for r in rows if str(r["regime"]) == "stable" and str(r["cell_id"]) == cell_id]
    unstable = [float(r[feature]) for r in rows if str(r["regime"]) == "unstable" and str(r["cell_id"]) == cell_id]
    if not stable or not unstable:
        raise ValueError(f"Missing stable/unstable rows for feature={feature} cell={cell_id}")
    stable_mean = float(mean(stable))
    unstable_mean = float(mean(unstable))
    delta = unstable_mean - stable_mean
    denom = abs(stable_mean) if abs(stable_mean) > 1e-12 else 1.0
    return {
        "feature": feature,
        "cell_id": cell_id,
        "stable_values": stable,
        "unstable_values": unstable,
        "stable_mean": stable_mean,
        "unstable_mean": unstable_mean,
        "delta_unstable_minus_stable": delta,
        "relative_delta_vs_stable": float(delta / denom),
        "abs_delta": abs(delta),
    }


def _build_topology_effects(rows: list[dict[str, Any]]) -> dict[str, Any]:
    features = [
        "spark_component_count_mean",
        "spark_largest_component_fraction_mean",
        "spark_neck_width_px_mean",
        "spark_pinch_score_mean",
        "spark_mask_interface_fraction_mean",
    ]
    effects: list[dict[str, Any]] = []
    for cell_id in ("cell1", "cell4"):
        for feature in features:
            effects.append(_cell_feature_stats(rows, feature=feature, cell_id=cell_id))

    # Cell-specific asymmetry: feature delta sign differs across cells.
    by_feature: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in effects:
        by_feature[str(row["feature"])].append(row)
    asymmetry_rows: list[dict[str, Any]] = []
    for feature, vals in sorted(by_feature.items()):
        if len(vals) != 2:
            continue
        d1 = float(vals[0]["delta_unstable_minus_stable"])
        d2 = float(vals[1]["delta_unstable_minus_stable"])
        sign_diff = (d1 == 0.0 and d2 != 0.0) or (d2 == 0.0 and d1 != 0.0) or ((d1 > 0) != (d2 > 0))
        asymmetry_rows.append(
            {
                "feature": feature,
                "cell1_delta_unstable_minus_stable": float(
                    next(v["delta_unstable_minus_stable"] for v in vals if v["cell_id"] == "cell1")
                ),
                "cell4_delta_unstable_minus_stable": float(
                    next(v["delta_unstable_minus_stable"] for v in vals if v["cell_id"] == "cell4")
                ),
                "delta_sign_differs_by_cell": bool(sign_diff),
            }
        )
    return {
        "schema_id": "p21e_i11_e015_topology_effects_by_cell_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "rows": effects,
        "cell_specific_asymmetry_rows": asymmetry_rows,
    }


def _build_stepwise_context(witness_rows_paths: list[Path], *, repo_root: Path) -> dict[str, Any]:
    packet_rows: list[dict[str, Any]] = []
    regime_feature_stats: dict[str, dict[str, list[float]]] = {
        "stable": defaultdict(list),
        "unstable": defaultdict(list),
    }
    reason_code_counts_by_regime: dict[str, Counter[str]] = {"stable": Counter(), "unstable": Counter()}

    for path in witness_rows_paths:
        payload = _read_json(path)
        rows = list(payload.get("rows") or [])
        if not rows:
            continue
        combo_id = str(rows[0].get("combo_id"))
        cell_id = str(rows[0].get("cell_id"))
        regime = str(rows[0].get("regime"))
        comp = [float(r["spark_component_count"]) for r in rows]
        neck = [float(r["spark_neck_width_px"]) for r in rows]
        pinch = [float(r["spark_pinch_score"]) for r in rows]
        ifc = [float(r["spark_mask_interface_fraction"]) for r in rows]
        reason_codes = Counter(code for r in rows for code in list(r.get("split_block_reason_codes") or []))

        packet_rows.append(
            {
                "combo_id": combo_id,
                "cell_id": cell_id,
                "regime": regime,
                "row_count": len(rows),
                "spark_component_count_std": float(pstdev(comp)) if len(comp) > 1 else 0.0,
                "spark_neck_width_px_std": float(pstdev(neck)) if len(neck) > 1 else 0.0,
                "spark_pinch_score_std": float(pstdev(pinch)) if len(pinch) > 1 else 0.0,
                "spark_mask_interface_fraction_std": float(pstdev(ifc)) if len(ifc) > 1 else 0.0,
                "reason_code_counts": dict(reason_codes),
                "witness_rows_path": _rel(path, repo_root),
            }
        )

        regime_feature_stats[regime]["spark_component_count_std"].append(packet_rows[-1]["spark_component_count_std"])
        regime_feature_stats[regime]["spark_neck_width_px_std"].append(packet_rows[-1]["spark_neck_width_px_std"])
        regime_feature_stats[regime]["spark_pinch_score_std"].append(packet_rows[-1]["spark_pinch_score_std"])
        regime_feature_stats[regime]["spark_mask_interface_fraction_std"].append(
            packet_rows[-1]["spark_mask_interface_fraction_std"]
        )
        reason_code_counts_by_regime[regime].update(reason_codes)

    regime_summary: dict[str, Any] = {}
    for regime in ("stable", "unstable"):
        regime_summary[regime] = {
            "feature_std_means": {
                feat: float(mean(vals)) if vals else 0.0
                for feat, vals in regime_feature_stats[regime].items()
            },
            "reason_code_counts": dict(reason_code_counts_by_regime[regime]),
        }

    return {
        "schema_id": "p21e_i11_e015_stepwise_context_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "packet_rows": packet_rows,
        "regime_summary": regime_summary,
    }


def _build_explanatory_report(
    *,
    legacy: dict[str, Any],
    effects: dict[str, Any],
    stepwise: dict[str, Any],
    source_root: Path,
    out_root: Path,
) -> dict[str, Any]:
    asym_rows = list(effects.get("cell_specific_asymmetry_rows") or [])
    any_asymmetry = any(bool(row.get("delta_sign_differs_by_cell")) for row in asym_rows)
    # Continuous structure test: any regime-level std means are non-zero across topology features.
    stable_std = (stepwise.get("regime_summary") or {}).get("stable", {}).get("feature_std_means", {})
    unstable_std = (stepwise.get("regime_summary") or {}).get("unstable", {}).get("feature_std_means", {})
    continuous_dynamic_range = any(float(v) > 0.0 for v in list(stable_std.values()) + list(unstable_std.values()))
    legacy_saturated = bool(legacy.get("legacy_signature_saturated"))

    if legacy_saturated and (continuous_dynamic_range or any_asymmetry):
        verdict = "topology_adds_mechanistic_context"
    else:
        verdict = "topology_mostly_restates_legacy_split"

    if verdict == "topology_adds_mechanistic_context":
        if any_asymmetry:
            interp = (
                "Legacy gates remain the primary fail-closed discriminator, while topology witnesses add continuous and "
                "cell-specific structure that helps explain regime behavior."
            )
        else:
            interp = (
                "Legacy gates remain the primary fail-closed discriminator, while topology witnesses add continuous "
                "structure that helps explain regime behavior."
            )
    else:
        interp = "Topology witnesses do not provide clear additional explanatory structure beyond legacy gates in this packet."

    return {
        "schema_id": "p21e_i11_e015_explanatory_value_report_v1",
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "source_root": str(source_root),
        "out_root": str(out_root),
        "question": (
            "Do E-014 topology witnesses only restate the legacy Route-B/block distinction, "
            "or do they add mechanistic explanatory context?"
        ),
        "legacy_signature_saturated": legacy_saturated,
        "topology_continuous_dynamic_range_present": bool(continuous_dynamic_range),
        "topology_cell_specific_asymmetry_present": bool(any_asymmetry),
        "verdict": verdict,
        "verdict_interpretation": interp,
    }


def _build_md_summary(
    *,
    report: dict[str, Any],
    legacy: dict[str, Any],
    effects: dict[str, Any],
    stepwise: dict[str, Any],
) -> str:
    lines = [
        "# E-015 Topology Witness Interpretation Report",
        "",
        f"- policy_id: `{POLICY_ID}`",
        f"- verdict: `{report.get('verdict')}`",
        f"- legacy_signature_saturated: `{report.get('legacy_signature_saturated')}`",
        f"- topology_continuous_dynamic_range_present: `{report.get('topology_continuous_dynamic_range_present')}`",
        f"- topology_cell_specific_asymmetry_present: `{report.get('topology_cell_specific_asymmetry_present')}`",
        "",
        "## Legacy Signature State",
        f"- stable_signatures: `{legacy.get('stable_signatures')}`",
        f"- unstable_signatures: `{legacy.get('unstable_signatures')}`",
        "",
        "## Topology Effect Snapshot",
    ]
    for row in list(effects.get("rows") or []):
        lines.append(
            f"- {row.get('feature')} ({row.get('cell_id')}): "
            f"stable_mean=`{row.get('stable_mean')}` "
            f"unstable_mean=`{row.get('unstable_mean')}` "
            f"delta_unstable_minus_stable=`{row.get('delta_unstable_minus_stable')}`"
        )
    lines.extend(
        [
            "",
            "## Stepwise Context",
            f"- stable reason codes: `{((stepwise.get('regime_summary') or {}).get('stable') or {}).get('reason_code_counts')}`",
            f"- unstable reason codes: `{((stepwise.get('regime_summary') or {}).get('unstable') or {}).get('reason_code_counts')}`",
            "",
            "## Scope Guard",
            "- interpretation-only (no policy mutation, no claim-lane promotion).",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-root", required=True, help="E-014 Phase-B root (S91).")
    ap.add_argument("--out-root", required=True, help="E-015 output root (S92).")
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    source_root = (repo_root / args.source_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    packet_summary_paths = _find_packet_summary_paths(source_root)
    witness_rows_paths = _find_witness_rows_paths(source_root)

    packet_rows = _build_packet_feature_rows(packet_summary_paths, repo_root=repo_root)
    legacy = _build_legacy_saturation(packet_rows)
    effects = _build_topology_effects(packet_rows)
    stepwise = _build_stepwise_context(witness_rows_paths, repo_root=repo_root)
    report = _build_explanatory_report(
        legacy=legacy,
        effects=effects,
        stepwise=stepwise,
        source_root=source_root,
        out_root=out_root,
    )

    packet_table_json = reports / "p21e_i11_e015_packet_feature_table_v1.json"
    packet_table_csv = reports / "p21e_i11_e015_packet_feature_table_v1.csv"
    legacy_json = reports / "p21e_i11_e015_legacy_signature_saturation_v1.json"
    effects_json = reports / "p21e_i11_e015_topology_effects_by_cell_v1.json"
    stepwise_json = reports / "p21e_i11_e015_stepwise_context_v1.json"
    report_json = reports / "p21e_i11_e015_explanatory_value_report_v1.json"
    report_md = reports / "p21e_i11_e015_explanatory_value_report_v1.md"
    root_manifest = out_root / "p21e_root_manifest_v1.json"

    _write_json(
        packet_table_json,
        {
            "schema_id": "p21e_i11_e015_packet_feature_table_v1",
            "generated_at_utc": _now_utc(),
            "policy_id": POLICY_ID,
            "row_count": len(packet_rows),
            "rows": packet_rows,
        },
    )
    _write_csv(packet_table_csv, packet_rows)
    _write_json(legacy_json, legacy)
    _write_json(effects_json, effects)
    _write_json(stepwise_json, stepwise)
    _write_json(report_json, report)
    _write_text(
        report_md,
        _build_md_summary(report=report, legacy=legacy, effects=effects, stepwise=stepwise) + "\n",
    )

    artifacts = [
        packet_table_json,
        packet_table_csv,
        legacy_json,
        effects_json,
        stepwise_json,
        report_json,
        report_md,
    ]
    manifest = {
        "schema_id": MANIFEST_SCHEMA_ID,
        "generated_at_utc": _now_utc(),
        "policy_id": POLICY_ID,
        "scope": {"lane": "explore_only", "non_promotion": True},
        "source_root": _rel(source_root, repo_root),
        "output_root": _rel(out_root, repo_root),
        "artifacts": [_rel(p, repo_root) for p in artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in artifacts},
        "checks": {
            "packet_count_expected": 8,
            "packet_count_observed": len(packet_rows),
            "legacy_signature_saturated": bool(legacy["legacy_signature_saturated"]),
            "topology_continuous_dynamic_range_present": bool(report["topology_continuous_dynamic_range_present"]),
            "verdict": str(report["verdict"]),
        },
    }
    _write_json(root_manifest, manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "packet_count": len(packet_rows),
                "verdict": report["verdict"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
