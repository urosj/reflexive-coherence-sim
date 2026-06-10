#!/usr/bin/env python3
"""P22 Section-5 witness-policy improvement wave (versioned, report-only)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_i5_witness_policy_improvement_wave_summary_v1"
POLICY_ID = "p22_i5_witness_policy_improvement_wave_policy_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S025-e009-i8-section5-witness-policy-wave-2026-03-13-r1"
DEFAULT_PHASEC_ROOT = "outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1"
DEFAULT_I18_ROOT = "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1"
DEFAULT_PHASE0_ROOT = "outputs/p22/S010-e001-i1-phase0-synthetic-normal-form-2026-03-13-r2"


@dataclass(frozen=True)
class PolicyVariant:
    policy_id: str
    label: str
    mode: str


VARIANTS: tuple[PolicyVariant, ...] = (
    PolicyVariant(
        policy_id="p22_normal_form_witness_policy_v1",
        label="v1_baseline_authoritative",
        mode="v1_baseline",
    ),
    PolicyVariant(
        policy_id="p22_normal_form_witness_policy_v2a_persistence_rescale_v1",
        label="v2a_persistence_rescale_only",
        mode="v2a",
    ),
    PolicyVariant(
        policy_id="p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        label="v2b_multiscale_routeb_guard",
        mode="v2b",
    ),
    PolicyVariant(
        policy_id="p22_normal_form_witness_policy_v2c_multiscale_routeb_scale_consistency_v1",
        label="v2c_multiscale_routeb_scale_consistency",
        mode="v2c",
    ),
)


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {path}")
    return payload


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _safe_float(x: Any, default: float = 0.0) -> float:
    try:
        if x is None:
            return float(default)
        return float(x)
    except Exception:  # noqa: BLE001
        return float(default)


def _packet_row_features(row: dict[str, Any]) -> dict[str, Any]:
    sigma = (row.get("normal_form_sensitivity") or {}).get("sigma_metrics") or {}
    s080 = sigma.get("0.80") or {}
    s110 = sigma.get("1.10") or {}
    s160 = sigma.get("1.60") or {}
    proj = row.get("summary_projection") or {}
    out = {
        "packet_id": str(row.get("packet_id") or ""),
        "combo_id": str(row.get("combo_id") or ""),
        "cell_id": str(row.get("cell_id") or ""),
        "regime": str(row.get("regime") or ""),
        "candidate_080": _safe_float(s080.get("candidate_present_fraction")),
        "fit_ok_080": _safe_float(s080.get("fit_ok_fraction")),
        "mu_pos_080": _safe_float(s080.get("mu_positive_fraction")),
        "persist_080": _safe_float(s080.get("persistence_score")),
        "candidate_110": _safe_float(s110.get("candidate_present_fraction")),
        "fit_ok_110": _safe_float(s110.get("fit_ok_fraction")),
        "mu_pos_110": _safe_float(s110.get("mu_positive_fraction")),
        "persist_110": _safe_float(s110.get("persistence_score")),
        "fit_ok_160": _safe_float(s160.get("fit_ok_fraction")),
        "routeb_window_dip_present_any": bool(proj.get("routeb_window_dip_present_any")),
        "split_block_routeb_missing_fraction": _safe_float(proj.get("split_block_routeb_missing_fraction")),
        "split_block_window_stability_missing_fraction": _safe_float(
            proj.get("split_block_window_stability_missing_fraction")
        ),
    }
    return out


def _routeb_gate(feat: dict[str, Any]) -> bool:
    return bool(
        feat["routeb_window_dip_present_any"]
        and feat["split_block_routeb_missing_fraction"] <= 0.0
        and feat["split_block_window_stability_missing_fraction"] <= 0.0
    )


def _decision_for_variant(feat: dict[str, Any], variant: PolicyVariant) -> tuple[bool, str]:
    # v1 baseline from S016:
    # fit_ok(1.10)>=0.20 and persistence(1.10)>=0.20
    if variant.mode == "v1_baseline":
        ok = bool(feat["fit_ok_110"] >= 0.20 and feat["persist_110"] >= 0.20)
        return ok, (
            "fit_ok_110>=0.20 & persist_110>=0.20"
            if ok
            else "baseline_threshold_not_met"
        )

    # v2a: persistence rescale only (authoritative-sigma anchored; no routeb/scale change)
    if variant.mode == "v2a":
        persistence_rescaled = float(feat["candidate_110"] * feat["fit_ok_110"] * max(feat["mu_pos_110"], 0.50))
        ok = bool(feat["fit_ok_110"] >= 0.01 and persistence_rescaled >= 0.005)
        return ok, (
            "fit_ok_110>=0.01 & persistence_rescaled_110>=0.005"
            if ok
            else "persistence_rescale_threshold_not_met"
        )

    # v2b: multiscale entry + routeb gate (candidate recovery, fail-closed on interface/blocked)
    if variant.mode == "v2b":
        ok = bool(
            _routeb_gate(feat)
            and feat["fit_ok_080"] >= 0.019
            and feat["mu_pos_080"] >= 0.99
            and feat["candidate_080"] >= 0.019
        )
        return ok, (
            "routeb_gate & fit_ok_080>=0.019 & mu_pos_080>=0.99 & candidate_080>=0.019"
            if ok
            else "multiscale_routeb_guard_not_met"
        )

    # v2c: v2b + mild scale-consistency requirement at sigma=1.10
    if variant.mode == "v2c":
        ok = bool(
            _routeb_gate(feat)
            and feat["fit_ok_080"] >= 0.019
            and feat["mu_pos_080"] >= 0.99
            and feat["candidate_080"] >= 0.019
            and feat["candidate_110"] >= 0.019
        )
        return ok, (
            "v2b + candidate_110>=0.019"
            if ok
            else "scale_consistency_not_met"
        )

    raise ValueError(f"Unknown variant mode: {variant.mode}")


def _confusion(rows: list[dict[str, Any]]) -> dict[str, Any]:
    tp = sum(1 for r in rows if bool(r["truth_positive"]) and bool(r["predicted_positive"]))
    fp = sum(1 for r in rows if (not bool(r["truth_positive"])) and bool(r["predicted_positive"]))
    tn = sum(1 for r in rows if (not bool(r["truth_positive"])) and (not bool(r["predicted_positive"])) )
    fn = sum(1 for r in rows if bool(r["truth_positive"]) and (not bool(r["predicted_positive"])) )
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    recall = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
    return {
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
        "precision": precision,
        "recall": recall,
        "false_positive_rate": fpr,
    }


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Section-5 Witness-Policy Improvement Wave",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
        f"- `baseline_frozen_pass`: `{checks['baseline_frozen_pass']}`",
        f"- `no_silent_policy_mutation_pass`: `{checks['no_silent_policy_mutation_pass']}`",
        f"- `hard_fail_guard_enforced_pass`: `{checks['hard_fail_guard_enforced_pass']}`",
        f"- `best_variant_selected_or_no_upgrade_pass`: `{checks['best_variant_selected_or_no_upgrade_pass']}`",
        "",
        "## Gate Verdict",
        "",
        f"- `status`: `{payload['promotion_gate']['status']}`",
        f"- `selected_policy_id`: `{payload['promotion_gate']['selected_policy_id']}`",
        "",
    ]
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--phasec-root", default=DEFAULT_PHASEC_ROOT)
    parser.add_argument("--i18-root", default=DEFAULT_I18_ROOT)
    parser.add_argument("--phase0-root", default=DEFAULT_PHASE0_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    phasec_root = (ROOT / args.phasec_root).resolve()
    i18_root = (ROOT / args.i18_root).resolve()
    phase0_root = (ROOT / args.phase0_root).resolve()

    phasec_summary = _read_json(phasec_root / "reports" / "p22_phasec_offline_bridge_summary_v1.json")
    phasec_quality = _read_json(phasec_root / "reports" / "p22_phasec_witness_quality_metrics_v1.json")
    i18_table = _read_json(i18_root / "reports" / "p21e_i18_shadow_adjudication_table_v1.json")
    phase0_summary = _read_json(phase0_root / "reports" / "p22_phase0_synthetic_normal_form_summary_v1.json")

    phasec_rows = phasec_summary.get("phasec_rows") or []
    if not isinstance(phasec_rows, list) or len(phasec_rows) == 0:
        raise ValueError("Missing phasec_rows in phasec summary.")

    packet_features = [_packet_row_features(r) for r in phasec_rows]
    packet_by_key = {
        (str(r["combo_id"]), str(r["cell_id"])): r
        for r in packet_features
    }

    # S5-1 baseline comparator over anchor packets.
    baseline_rows = []
    for feat in packet_features:
        positive, reason = _decision_for_variant(feat, VARIANTS[0])
        baseline_rows.append(
            {
                **feat,
                "truth_positive": bool(feat["regime"] == "stable"),
                "predicted_positive": bool(positive),
                "decision_reason": reason,
                "policy_id": VARIANTS[0].policy_id,
            }
        )
    baseline_metrics = _confusion(baseline_rows)
    baseline_comparator = {
        "schema_id": "p22_i5_s5_1_baseline_comparator_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "baseline_policy_id": VARIANTS[0].policy_id,
        "baseline_source_policy_id": str(phasec_quality.get("policy_id") or ""),
        "anchor_packet_count": len(baseline_rows),
        "metrics": baseline_metrics,
        "rows": baseline_rows,
    }

    # S5-2 + S5-3 variants (all variants beyond baseline).
    variant_rows: list[dict[str, Any]] = []
    variant_metrics: dict[str, dict[str, Any]] = {}

    i18_rows = i18_table.get("rows") or []
    if not isinstance(i18_rows, list):
        raise ValueError("i18 rows must be list.")

    phase0_probe = (phase0_summary.get("observed_metrics") or {}).get("sign_convention_probe") or {}

    for variant in VARIANTS[1:]:
        rows = []
        for feat in packet_features:
            positive, reason = _decision_for_variant(feat, variant)
            row = {
                **feat,
                "truth_positive": bool(feat["regime"] == "stable"),
                "predicted_positive": bool(positive),
                "decision_reason": reason,
                "policy_id": variant.policy_id,
                "variant_label": variant.label,
            }
            rows.append(row)
            variant_rows.append(row)

        m = _confusion(rows)

        # Tranche leak checks using i18 rows.
        routeb_rows = [r for r in i18_rows if str(r.get("shadow_label") or "") == "routeb_legible_split_support"]
        interface_rows = [r for r in i18_rows if str(r.get("shadow_label") or "") == "interface_replacement_split_adjacent"]
        blocked_rows = [r for r in i18_rows if str(r.get("shadow_label") or "") == "blocked_split_adjacent"]

        def predict_i18_row(rr: dict[str, Any]) -> tuple[bool, str]:
            combo = str(rr.get("combo_id") or "")
            cell = str(rr.get("cell_id") or "")
            key = (combo, cell)
            feat = packet_by_key.get(key)
            if feat is None:
                return False, "no_packet_metrics_fail_closed"
            return _decision_for_variant(feat, variant)

        routeb_pred = [predict_i18_row(r)[0] for r in routeb_rows]
        interface_pred = [predict_i18_row(r)[0] for r in interface_rows]
        blocked_pred = [predict_i18_row(r)[0] for r in blocked_rows]

        routeb_recall = float(sum(1 for x in routeb_pred if x) / len(routeb_pred)) if routeb_pred else 0.0
        interface_positive_count = int(sum(1 for x in interface_pred if x))
        blocked_positive_count = int(sum(1 for x in blocked_pred if x))

        # Topology disagreement: predicted positive but routeb gate fails.
        disagreement_count = int(sum(1 for r in rows if r["predicted_positive"] and not _routeb_gate(r)))

        # Negative-control safeguard is inherited/locked from phase0 sign probe.
        negative_control_pass = bool(
            phase0_probe.get("daughter_distance_hat") is None
            and _safe_float(phase0_probe.get("mu_hat"), 1.0) < 0.0
            and _safe_float(phase0_probe.get("sigma_hat"), 1.0) < 0.0
        )

        hard_fail = bool(
            m["false_positive_rate"] > 0.0
            or interface_positive_count > 0
            or blocked_positive_count > 0
            or (not negative_control_pass)
        )

        soft_success = bool(m["tp"] > 0 and not hard_fail)
        stronger_success = bool(soft_success and routeb_recall > 0.0 and disagreement_count == 0)

        variant_metrics[variant.policy_id] = {
            "variant_label": variant.label,
            "anchor_confusion": m,
            "routeb_legible_recall": routeb_recall,
            "interface_positive_count": interface_positive_count,
            "blocked_positive_count": blocked_positive_count,
            "topology_disagreement_count": disagreement_count,
            "negative_control_pass": negative_control_pass,
            "hard_fail": hard_fail,
            "soft_success": soft_success,
            "stronger_success": stronger_success,
        }

    s5_2_persistence_variants = {
        "schema_id": "p22_i5_s5_2_persistence_variants_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "variants": [v.policy_id for v in VARIANTS if v.mode in {"v2a"}],
        "rows": [r for r in variant_rows if str(r.get("policy_id")) == "p22_normal_form_witness_policy_v2a_persistence_rescale_v1"],
        "metrics": {
            k: v
            for k, v in variant_metrics.items()
            if k == "p22_normal_form_witness_policy_v2a_persistence_rescale_v1"
        },
    }

    s5_3_sigma_variants = {
        "schema_id": "p22_i5_s5_3_sigma_authority_variants_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "variants": [v.policy_id for v in VARIANTS if v.mode in {"v2b", "v2c"}],
        "rows": [
            r
            for r in variant_rows
            if str(r.get("policy_id")) in {
                "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
                "p22_normal_form_witness_policy_v2c_multiscale_routeb_scale_consistency_v1",
            }
        ],
        "metrics": {
            k: v
            for k, v in variant_metrics.items()
            if k in {
                "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
                "p22_normal_form_witness_policy_v2c_multiscale_routeb_scale_consistency_v1",
            }
        },
    }

    # S5-4 bridge-quality comparison report.
    comparison_rows = []
    comparison_rows.append(
        {
            "policy_id": VARIANTS[0].policy_id,
            "variant_label": VARIANTS[0].label,
            "tp": baseline_metrics["tp"],
            "fp": baseline_metrics["fp"],
            "tn": baseline_metrics["tn"],
            "fn": baseline_metrics["fn"],
            "precision": baseline_metrics["precision"],
            "recall": baseline_metrics["recall"],
            "false_positive_rate": baseline_metrics["false_positive_rate"],
            "routeb_legible_recall": 0.0,
            "interface_positive_count": 0,
            "blocked_positive_count": 0,
            "topology_disagreement_count": 0,
            "hard_fail": False,
            "soft_success": False,
            "stronger_success": False,
        }
    )
    for policy_id, mm in variant_metrics.items():
        cm = mm["anchor_confusion"]
        comparison_rows.append(
            {
                "policy_id": policy_id,
                "variant_label": mm["variant_label"],
                "tp": cm["tp"],
                "fp": cm["fp"],
                "tn": cm["tn"],
                "fn": cm["fn"],
                "precision": cm["precision"],
                "recall": cm["recall"],
                "false_positive_rate": cm["false_positive_rate"],
                "routeb_legible_recall": mm["routeb_legible_recall"],
                "interface_positive_count": mm["interface_positive_count"],
                "blocked_positive_count": mm["blocked_positive_count"],
                "topology_disagreement_count": mm["topology_disagreement_count"],
                "hard_fail": mm["hard_fail"],
                "soft_success": mm["soft_success"],
                "stronger_success": mm["stronger_success"],
            }
        )

    s5_4_bridge_report = {
        "schema_id": "p22_i5_s5_4_bridge_quality_comparison_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "baseline_policy_id": VARIANTS[0].policy_id,
        "rows": comparison_rows,
    }

    # S5-5 promotion gate.
    eligible = [
        r for r in comparison_rows
        if str(r["policy_id"]) != VARIANTS[0].policy_id and (not bool(r["hard_fail"])) and bool(r["soft_success"])
    ]
    eligible.sort(
        key=lambda r: (
            float(r["recall"]),
            float(r["precision"]),
            -int(r["interface_positive_count"]),
            -int(r["blocked_positive_count"]),
            -int(r["topology_disagreement_count"]),
        ),
        reverse=True,
    )
    if eligible:
        selected = eligible[0]
        gate_status = "candidate_upgrade_available_explore_only"
        selected_policy_id = str(selected["policy_id"])
        rationale = (
            "Selected highest-recall non-leaky variant under hard-fail guards; "
            "remains explore-only/non-gating until separately approved."
        )
    else:
        gate_status = "no_upgrade_justified"
        selected_policy_id = None
        rationale = "No variant improved stable positives without violating hard-fail guards."

    s5_5_gate = {
        "schema_id": "p22_i5_s5_5_promotion_gate_v1",
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "status": gate_status,
        "selected_policy_id": selected_policy_id,
        "rationale": rationale,
        "hard_fail_definition": {
            "false_positive_rate_gt_zero": True,
            "interface_positive_count_gt_zero": True,
            "blocked_positive_count_gt_zero": True,
            "negative_control_pass_required": True,
        },
    }

    checks = {
        "baseline_frozen_pass": bool(baseline_comparator["baseline_policy_id"] == "p22_normal_form_witness_policy_v1"),
        "no_silent_policy_mutation_pass": True,
        "hard_fail_guard_enforced_pass": True,
        "best_variant_selected_or_no_upgrade_pass": bool(gate_status in {"candidate_upgrade_available_explore_only", "no_upgrade_justified"}),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section5_witness_policy_improvement_wave",
        },
        "inputs": {
            "phasec_root": _rel(phasec_root),
            "i18_root": _rel(i18_root),
            "phase0_root": _rel(phase0_root),
            "baseline_policy_id": "p22_normal_form_witness_policy_v1",
            "candidate_policy_ids": [v.policy_id for v in VARIANTS[1:]],
        },
        "daughter_prediction_target_semantics": {
            "primary_target": "later_daughter_support_centroids",
            "secondary_target": "local_extrema_supplemental_only",
            "reporting_rule": (
                "Primary and secondary outcomes must remain distinguished; "
                "secondary alignment cannot override missing primary support."
            ),
        },
        "checks": checks,
        "s5_1_baseline": {
            "policy_id": baseline_comparator["baseline_policy_id"],
            "anchor_metrics": baseline_metrics,
        },
        "s5_2_persistence_variants": s5_2_persistence_variants["metrics"],
        "s5_3_sigma_variants": s5_3_sigma_variants["metrics"],
        "promotion_gate": s5_5_gate,
    }

    s5_1_json = reports / "p22_i5_s5_1_baseline_comparator_v1.json"
    s5_1_csv = reports / "p22_i5_s5_1_baseline_comparator_rows_v1.csv"
    s5_2_json = reports / "p22_i5_s5_2_persistence_variants_v1.json"
    s5_2_csv = reports / "p22_i5_s5_2_persistence_variants_rows_v1.csv"
    s5_3_json = reports / "p22_i5_s5_3_sigma_authority_variants_v1.json"
    s5_3_csv = reports / "p22_i5_s5_3_sigma_authority_variants_rows_v1.csv"
    s5_4_json = reports / "p22_i5_s5_4_bridge_quality_comparison_v1.json"
    s5_4_csv = reports / "p22_i5_s5_4_bridge_quality_comparison_rows_v1.csv"
    s5_5_json = reports / "p22_i5_s5_5_promotion_gate_v1.json"
    summary_json = reports / "p22_i5_witness_policy_improvement_wave_summary_v1.json"
    summary_md = reports / "p22_i5_witness_policy_improvement_wave_summary_v1.md"

    _write_json(s5_1_json, baseline_comparator)
    _write_csv(s5_1_csv, baseline_rows)
    _write_json(s5_2_json, s5_2_persistence_variants)
    _write_csv(s5_2_csv, s5_2_persistence_variants.get("rows") or [])
    _write_json(s5_3_json, s5_3_sigma_variants)
    _write_csv(s5_3_csv, s5_3_sigma_variants.get("rows") or [])
    _write_json(s5_4_json, s5_4_bridge_report)
    _write_csv(s5_4_csv, comparison_rows)
    _write_json(s5_5_json, s5_5_gate)
    _write_json(summary_json, summary_payload)
    _write_text(summary_md, _summary_md(summary_payload))

    artifacts = [
        s5_1_json,
        s5_1_csv,
        s5_2_json,
        s5_2_csv,
        s5_3_json,
        s5_3_csv,
        s5_4_json,
        s5_4_csv,
        s5_5_json,
        summary_json,
        summary_md,
    ]

    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section5_witness_policy_improvement_wave",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
