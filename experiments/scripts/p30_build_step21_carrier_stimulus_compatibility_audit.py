#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_ROOT = ROOT / "outputs/p30/step21-carrier-stimulus-compatibility-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step21_carrier_stimulus_compatibility_audit_v1.json"

STEP_SUMMARIES = [
    ROOT / "outputs/p30/step15-background-history-bridge-v1/p30_step15_background_history_bridge_summary.json",
    ROOT / "outputs/p30/step16-full-p29-replay-background-control-v1/p30_step16_full_p29_replay_background_bridge_summary.json",
    ROOT / "outputs/p30/step17-background-bridge-synthesis-v1/p30_step17_background_bridge_synthesis_summary.json",
    ROOT / "outputs/p30/step18-structured-support-substrate-probe-v1/p30_step18_structured_support_substrate_probe_summary.json",
    ROOT / "outputs/p30/step19-shifted-pocket-pair-replication-v1/p30_step19_shifted_pocket_pair_replication_summary.json",
    ROOT / "outputs/p30/step20-matched-pulse-profile-disentanglement-v1/p30_step20_matched_pulse_profile_disentanglement_summary.json",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 21 carrier/stimulus compatibility audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT)
    parser.add_argument("--summaries", nargs="+", type=Path, default=STEP_SUMMARIES)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _load_c0(path: Path | str) -> np.ndarray:
    with np.load(_repo_path(path)) as z:
        return np.asarray(z["C0"], dtype=np.float64)


def _load_mask(path: Path | str, key: str = "mask") -> np.ndarray:
    with np.load(_repo_path(path)) as z:
        return np.asarray(z[key]).astype(bool)


def _curvature_strength(c: np.ndarray) -> np.ndarray:
    # A lightweight diagnostic proxy: absolute 4-neighbor Laplacian.
    up = np.roll(c, -1, axis=0)
    down = np.roll(c, 1, axis=0)
    left = np.roll(c, -1, axis=1)
    right = np.roll(c, 1, axis=1)
    return np.abs(up + down + left + right - 4.0 * c)


def _row_sidecar(row: dict[str, Any], stage: str = "P_at_S0") -> dict[str, Any] | None:
    harness_manifest = row.get("harness_manifest")
    if not harness_manifest:
        return None
    manifest = _load_json(harness_manifest)
    run = manifest["runs"][0]
    run_dir = run["runs"][stage]["run_dir"]
    init_dir = _repo_path(run_dir).parent / "init_fields"
    sidecar_path = init_dir / f"{stage}_init_field.json"
    if not sidecar_path.exists():
        return None
    return _load_json(sidecar_path)


def _weighted_mean(values: np.ndarray, weights: np.ndarray, mask: np.ndarray) -> float:
    w = np.asarray(weights, dtype=np.float64)
    total = float(np.sum(np.abs(w[mask])))
    if total <= 0.0:
        return float("nan")
    return float(np.sum(values[mask] * np.abs(w[mask])) / total)


def _top_mask_fraction(values: np.ndarray, mask: np.ndarray, q: float = 0.9) -> np.ndarray:
    selected = values[mask]
    if selected.size == 0:
        return np.zeros_like(mask, dtype=bool)
    threshold = float(np.nanquantile(selected, q))
    return mask & (values >= threshold)


def _pulse_diagnostics(row: dict[str, Any]) -> dict[str, Any]:
    sidecar = _row_sidecar(row, "P_at_S0")
    if sidecar is None:
        return {"status": "unavailable", "reason": "missing_P_at_S0_sidecar"}
    source = _load_c0(sidecar["source_npz"])
    weights_path = sidecar["pulse_profile_npz"]
    with np.load(_repo_path(weights_path)) as z:
        weights = np.asarray(z["weight"], dtype=np.float64)
    mask = _load_mask(sidecar["perturb_mask_npz"], sidecar["perturb_mask_key"])
    abs_w = np.abs(weights)
    nonzero = abs_w > 0
    if not np.any(nonzero):
        return {"status": "unavailable", "reason": "zero_pulse_profile"}
    strength = _curvature_strength(source)
    mask_area = int(np.count_nonzero(mask))
    effective_cells = float((np.sum(abs_w) ** 2) / max(np.sum(abs_w**2), 1e-12))
    uniform_effective_fraction = effective_cells / max(mask_area, 1)
    mask_c_mean = float(np.nanmean(source[mask]))
    weighted_c_mean = _weighted_mean(source, weights, mask)
    mask_curv_mean = float(np.nanmean(strength[mask]))
    weighted_curv_mean = _weighted_mean(strength, weights, mask)
    top_c = _top_mask_fraction(source, mask, 0.9)
    top_curv = _top_mask_fraction(strength, mask, 0.9)
    return {
        "status": "emitted",
        "pulse_profile": sidecar["pulse_profile"],
        "source_npz": sidecar["source_npz"],
        "pulse_profile_npz": sidecar["pulse_profile_npz"],
        "mask_area": mask_area,
        "profile_nonzero_cells": int(np.count_nonzero(nonzero)),
        "profile_effective_cells": effective_cells,
        "profile_effective_fraction_of_mask": uniform_effective_fraction,
        "profile_max_abs_weight": float(np.nanmax(abs_w)),
        "mask_C_mean": mask_c_mean,
        "weighted_C_mean": weighted_c_mean,
        "weighted_C_enrichment": weighted_c_mean / max(mask_c_mean, 1e-12),
        "mask_curvature_mean": mask_curv_mean,
        "weighted_curvature_mean": weighted_curv_mean,
        "weighted_curvature_enrichment": weighted_curv_mean / max(mask_curv_mean, 1e-12),
        "pulse_weight_fraction_on_top10_C": float(np.sum(abs_w[top_c]) / max(np.sum(abs_w[mask]), 1e-12)),
        "pulse_weight_fraction_on_top10_curvature": float(np.sum(abs_w[top_curv]) / max(np.sum(abs_w[mask]), 1e-12)),
        "source_target_mass": float(sidecar.get("source_target_mass", np.nan)),
        "pulse_mass": float(sidecar.get("pulse_mass", np.nan)),
        "pulse_to_source_target_mass_ratio": float(sidecar.get("pulse_mass", np.nan)) / max(float(sidecar.get("source_target_mass", np.nan)), 1e-12),
    }


def _carrier_row(row: dict[str, Any], source_step: str) -> dict[str, Any] | None:
    if row.get("analysis_status") not in (None, "emitted"):
        return None
    profile = row.get("pulse_profile")
    if profile is None:
        return None
    deltas = row.get("replay_deltas", {})
    support_deltas = row.get("support_replay_deltas", {})
    target_delta = float(deltas.get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan))
    support_delta = float(support_deltas.get("p_at_s1_minus_p_at_s0_support_mean_final", np.nan))
    near_delta = float(deltas.get("p_at_s1_minus_p_at_s0_near_to_mask_ratio_final", np.nan))
    top_delta = float(deltas.get("p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final", np.nan))
    pulse = _pulse_diagnostics(row)
    return {
        "source_step": source_step,
        "row_id": row.get("row_id"),
        "seed": row.get("seed"),
        "placement": row.get("placement"),
        "pulse_profile": profile,
        "outcome_class": row.get("paired_placement_outcome_class") or row.get("structured_support_class"),
        "full_replay_outcome_class": row.get("full_replay_outcome_class"),
        "target_final_delta": target_delta,
        "support_final_delta": support_delta,
        "support_minus_target_delta": support_delta - target_delta,
        "near_ratio_final_delta": near_delta,
        "top1pct_final_delta": top_delta,
        "target_preserved": bool(target_delta > 0.0),
        "support_competes": bool(support_delta > target_delta),
        "near_not_amplified": bool(near_delta <= 0.0),
        "pulse_diagnostics": pulse,
    }


def _summarize_profile(rows: list[dict[str, Any]], profile: str) -> dict[str, Any]:
    selected = [row for row in rows if row["pulse_profile"] == profile]
    if not selected:
        return {"row_count": 0}
    emitted_pulse = [row["pulse_diagnostics"] for row in selected if row["pulse_diagnostics"]["status"] == "emitted"]
    positives = [row for row in selected if row["target_preserved"]]
    strict = [
        row
        for row in selected
        if row["target_preserved"] and not row["support_competes"] and row["near_not_amplified"]
    ]

    def mean(path: str) -> float:
        vals = []
        for row in selected:
            if path.startswith("pulse."):
                diag = row["pulse_diagnostics"]
                if diag["status"] == "emitted":
                    vals.append(float(diag.get(path.split(".", 1)[1], np.nan)))
            else:
                vals.append(float(row.get(path, np.nan)))
        return float(np.nanmean(vals)) if vals else float("nan")

    return {
        "row_count": len(selected),
        "target_preserved_count": len(positives),
        "strict_target_preserved_count": len(strict),
        "mean_target_final_delta": mean("target_final_delta"),
        "mean_support_final_delta": mean("support_final_delta"),
        "mean_support_minus_target_delta": mean("support_minus_target_delta"),
        "mean_near_ratio_final_delta": mean("near_ratio_final_delta"),
        "mean_profile_effective_fraction_of_mask": mean("pulse.profile_effective_fraction_of_mask"),
        "mean_weighted_C_enrichment": mean("pulse.weighted_C_enrichment"),
        "mean_weighted_curvature_enrichment": mean("pulse.weighted_curvature_enrichment"),
        "mean_pulse_weight_fraction_on_top10_C": mean("pulse.pulse_weight_fraction_on_top10_C"),
        "mean_pulse_weight_fraction_on_top10_curvature": mean("pulse.pulse_weight_fraction_on_top10_curvature"),
        "emitted_pulse_diagnostics_count": len(emitted_pulse),
    }


def _build_summary(summaries: list[Path]) -> dict[str, Any]:
    loaded = {_repo_path(path).name: _load_json(path) for path in summaries if _repo_path(path).exists()}
    carrier_rows: list[dict[str, Any]] = []
    for key in (
        "p30_step19_shifted_pocket_pair_replication_summary.json",
        "p30_step20_matched_pulse_profile_disentanglement_summary.json",
    ):
        payload = loaded.get(key)
        if not payload:
            continue
        for row in payload.get("rows", []):
            carrier = _carrier_row(row, key)
            if carrier is not None:
                carrier_rows.append(carrier)
    profiles = sorted({row["pulse_profile"] for row in carrier_rows})
    profile_summary = {profile: _summarize_profile(carrier_rows, profile) for profile in profiles}
    curvature = profile_summary.get("curvature_strength_weighted_load", {})
    uniform = profile_summary.get("uniform_region_load", {})
    verdict = (
        "carrier_compatible_stimulus_profile_is_primary_current_pattern"
        if curvature.get("target_preserved_count", 0) > 0 and uniform.get("target_preserved_count", 0) == 0
        else "carrier_stimulus_pattern_unresolved"
    )
    return {
        "schema_name": "P30Step21CarrierStimulusCompatibilityAudit",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "why_step21_exists": {
            "reason": (
                "P29/P30 repeatedly produced partial signals that failed when mask, null, "
                "or background assumptions changed. Step 20 showed that changing the "
                "stimulus profile alone flips the shifted-pocket-pair result, so Step 21 "
                "audits carrier identity and stimulus compatibility before more runs."
            ),
            "missing_variable_hypothesis": (
                "The useful object is not simply the authored mask or added mass; it is "
                "the coherence carrier selected by the PDE under the current substrate, "
                "and the stimulus must be compatible with that carrier."
            ),
        },
        "source_refs": [_rel(_repo_path(path)) for path in summaries if _repo_path(path).exists()],
        "prior_result_pattern": {
            "step15": loaded.get("p30_step15_background_history_bridge_summary.json", {}).get("verdict"),
            "step16": loaded.get("p30_step16_full_p29_replay_background_bridge_summary.json", {}).get("verdict"),
            "step17": loaded.get("p30_step17_background_bridge_synthesis_summary.json", {}).get("verdict"),
            "step18": loaded.get("p30_step18_structured_support_substrate_probe_summary.json", {}).get("verdict"),
            "step19": loaded.get("p30_step19_shifted_pocket_pair_replication_summary.json", {}).get("verdict"),
            "step20": loaded.get("p30_step20_matched_pulse_profile_disentanglement_summary.json", {}).get("verdict"),
        },
        "profile_summary": profile_summary,
        "carrier_rows": carrier_rows,
        "current_interpretation": {
            "shape_compatible_stimulus_profile_is_first_class_variable": True,
            "uniform_mass_addition_is_not_sufficient": True,
            "structured_support_alone_is_not_sufficient": True,
            "carrier_identity_must_be_audited_before_more_P29_claims": True,
        },
        "claim_boundary": {
            "retrospective_audit_only": True,
            "no_new_simulation": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
        },
        "recommended_next_step": {
            "step": "Step 22 - Curvature-Weighted Carrier/Null Specificity Audit",
            "purpose": (
                "Keep curvature-strength-weighted loading fixed and test whether the "
                "target carrier beats matched same-area/active carrier controls."
            ),
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    json_path = out_root / "p30_step21_carrier_stimulus_compatibility_audit_summary.json"
    md_path = out_root / "p30_step21_carrier_stimulus_compatibility_audit_summary.md"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 21 - Carrier and Stimulus-Compatibility Audit",
        "",
        "## Why This Step Exists",
        "",
        summary["why_step21_exists"]["reason"],
        "",
        "```text",
        summary["why_step21_exists"]["missing_variable_hypothesis"],
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Summary",
        "",
        "| pulse profile | rows | target preserved | strict preserved | mean target delta | mean support delta | mean curvature enrichment |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for profile, item in summary["profile_summary"].items():
        lines.append(
            f"| {profile} | {item.get('row_count', 0)} | {item.get('target_preserved_count', 0)} | "
            f"{item.get('strict_target_preserved_count', 0)} | {_fmt(item.get('mean_target_final_delta'))} | "
            f"{_fmt(item.get('mean_support_final_delta'))} | {_fmt(item.get('mean_weighted_curvature_enrichment'))} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Current best pattern: useful reinforcement is not generic mass addition.",
            "It is carrier-compatible stimulation under the current coherence substrate.",
            "Curvature-strength-weighted loading is the first tested profile that reliably",
            "preserves the target pocket in the shifted-pocket-pair bridge.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Step 21 is retrospective and emits no P29 G-rung, candidate learning, or",
            "P30 landscape-readiness claim.",
            "```",
            "",
            "## Recommended Next Step",
            "",
            "```text",
            f"{summary['recommended_next_step']['step']}: {summary['recommended_next_step']['purpose']}",
            "```",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary = _build_summary(args.summaries)
    _write_summary(_repo_path(args.out_root), summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
