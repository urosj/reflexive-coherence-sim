#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_coherence_ecology_report_contract import (
    BLOCKED_CLAIMS,
    D_KEYS,
    D_SECTION_BY_KEY,
    validate_p30_coherence_ecology_report,
)


ROOT = Path(__file__).resolve().parents[2]
P30_ROOT = ROOT / "outputs/p30"
OUT_DIR = P30_ROOT / "step5-baseline-c-distribution-v1"
REPORT_DIR = OUT_DIR / "reports"
SUMMARY_JSON = OUT_DIR / "p30_step5_baseline_c_distribution_summary.json"
SUMMARY_MD = OUT_DIR / "p30_step5_baseline_c_distribution_summary.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step5_baseline_c_distribution_summary_v1.json"
SCHEMA_REF = "experiments/schemas/p30_coherence_ecology_report_schema_v1.json"
ARTIFACT_INVENTORY_REF = "experiments/configs/p30_existing_artifact_inventory_v1.json"
TAXONOMY_REF = "experiments/configs/p30_support_regime_taxonomy_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _mean_bool_downsample(mask: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    mask = np.asarray(mask).astype(bool)
    if mask.shape == shape:
        return mask
    sy = mask.shape[0] // shape[0]
    sx = mask.shape[1] // shape[1]
    if sy <= 0 or sx <= 0 or mask.shape[0] % shape[0] or mask.shape[1] % shape[1]:
        raise ValueError(f"cannot block-downsample mask {mask.shape} to {shape}")
    block = mask.reshape(shape[0], sy, shape[1], sx)
    return block.mean(axis=(1, 3)) > 0.25


def _dilate(mask: np.ndarray, iterations: int) -> np.ndarray:
    out = np.asarray(mask).astype(bool)
    for _ in range(iterations):
        m = out
        out = (
            m
            | np.roll(m, 1, axis=0)
            | np.roll(m, -1, axis=0)
            | np.roll(m, 1, axis=1)
            | np.roll(m, -1, axis=1)
            | np.roll(np.roll(m, 1, axis=0), 1, axis=1)
            | np.roll(np.roll(m, 1, axis=0), -1, axis=1)
            | np.roll(np.roll(m, -1, axis=0), 1, axis=1)
            | np.roll(np.roll(m, -1, axis=0), -1, axis=1)
        )
        out[0, :] = out[-1, :] = out[:, 0] = out[:, -1] = False
    return out


def _erode(mask: np.ndarray, iterations: int) -> np.ndarray:
    return ~_dilate(~np.asarray(mask).astype(bool), iterations)


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if np.isfinite(out) else None


def _safe_mean(arr: np.ndarray, mask: np.ndarray) -> float | None:
    if not np.any(mask):
        return None
    value = float(np.nanmean(arr[mask]))
    return value if np.isfinite(value) else None


def _safe_sum(arr: np.ndarray, mask: np.ndarray) -> float | None:
    if not np.any(mask):
        return None
    value = float(np.nansum(arr[mask]))
    return value if np.isfinite(value) else None


def _safe_max(arr: np.ndarray, mask: np.ndarray) -> float | None:
    if not np.any(mask):
        return None
    value = float(np.nanmax(arr[mask]))
    return value if np.isfinite(value) else None


def _centroid(arr: np.ndarray, mask: np.ndarray) -> list[float] | None:
    if not np.any(mask):
        return None
    vals = np.where(mask, arr, 0.0).astype(np.float64)
    mass = float(np.nansum(vals))
    if not np.isfinite(mass) or mass <= 0.0:
        return None
    yy, xx = np.indices(arr.shape, dtype=np.float64)
    return [float((xx * vals).sum() / mass), float((yy * vals).sum() / mass)]


def _distance(a: list[float] | None, b: list[float] | None) -> float | None:
    if a is None or b is None:
        return None
    return float(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5)


def _entropy(arr: np.ndarray) -> float | None:
    vals = np.asarray(arr, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    vals = vals[vals > 0.0]
    total = float(vals.sum())
    if vals.size == 0 or total <= 0.0:
        return None
    p = vals / total
    entropy = float(-(p * np.log(p)).sum())
    return float(entropy / np.log(vals.size)) if vals.size > 1 else 0.0


def _gini(arr: np.ndarray) -> float | None:
    vals = np.asarray(arr, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    vals = vals[vals >= 0.0]
    if vals.size == 0:
        return None
    total = float(vals.sum())
    if total <= 0.0:
        return 0.0
    vals.sort()
    idx = np.arange(1, vals.size + 1, dtype=np.float64)
    return float((2.0 * (idx * vals).sum()) / (vals.size * total) - (vals.size + 1.0) / vals.size)


def _top_fraction(vals: np.ndarray, fraction: float) -> np.ndarray:
    finite = np.asarray(vals, dtype=np.float64)
    finite = finite[np.isfinite(finite)]
    if finite.size == 0:
        return finite
    n = max(1, int(round(finite.size * fraction)))
    return np.partition(finite, finite.size - n)[-n:]


def _top_k_fraction(vals: np.ndarray, fraction: float) -> float | None:
    finite = np.asarray(vals, dtype=np.float64)
    finite = finite[np.isfinite(finite)]
    if finite.size == 0:
        return None
    total = float(finite.sum())
    if abs(total) < 1e-12:
        return None
    return float(_top_fraction(finite, fraction).sum() / total)


def _top_pocket(final: np.ndarray, target: np.ndarray, fraction: float = 0.01) -> dict[str, Any]:
    vals = final[np.isfinite(final)]
    if vals.size == 0:
        return {
            "top_k_pocket_centroid": None,
            "top_k_pocket_area": 0,
            "top_k_pocket_overlap_with_authored_mask": None,
        }
    n = max(1, int(round(vals.size * fraction)))
    threshold = float(np.partition(vals, vals.size - n)[-n])
    pocket = np.isfinite(final) & (final >= threshold)
    area = int(pocket.sum())
    overlap = float((pocket & target).sum() / area) if area else None
    return {
        "top_k_pocket_centroid": _centroid(final, pocket),
        "top_k_pocket_area": area,
        "top_k_pocket_overlap_with_authored_mask": overlap,
    }


def _support_area(arr: np.ndarray, threshold: float) -> int:
    return int((np.isfinite(arr) & (arr >= threshold)).sum())


def _field_dump_from_manifest_run(run: dict[str, Any], run_root: Path) -> Path | None:
    field = run.get("field_dump")
    if isinstance(field, str) and field:
        path = ROOT / field
        if path.exists():
            return path
    telemetry = run_root / str(run.get("regime", "")) / "run" / "telemetry"
    matches = sorted(telemetry.glob("*.fields.npz"), key=lambda p: p.stat().st_mtime)
    return matches[-1] if matches else None


def _parse_seed(run: dict[str, Any], sidecar: dict[str, Any]) -> int:
    if isinstance(sidecar.get("seed"), int):
        return int(sidecar["seed"])
    command = run.get("command")
    if isinstance(command, list):
        for idx, token in enumerate(command):
            if token == "--seed" and idx + 1 < len(command):
                try:
                    return int(command[idx + 1])
                except ValueError:
                    break
    return 2701


def _parse_envelope(run: dict[str, Any], manifest: dict[str, Any]) -> str:
    campaign_id = str(manifest.get("campaign_id", "")).lower()
    for short, label in (
        ("e0", "E0_fixed_baseline"),
        ("e1", "E1_p21e_dt_drop_adaptive_homeostat_i3"),
        ("e2", "E2_adaptive_i3_homeostat_off"),
        ("e3", "E3_fixed_domain_homeostat"),
        ("e4", "E4_adaptive_i50"),
    ):
        if campaign_id.endswith(f"__{short}") or f"__{short}__" in campaign_id:
            return label
    command = run.get("command")
    if isinstance(command, list):
        joined = " ".join(str(item) for item in command)
        if "--domain-mode fixed" in joined and "--homeostat-mode domain" in joined:
            return "E3_fixed_domain_homeostat"
        if "--domain-mode fixed" in joined:
            return "E0_fixed_baseline"
        if "--domain-adapt-interval 50" in joined:
            return "E4_adaptive_i50"
        if "--homeostat-mode off" in joined:
            return "E2_adaptive_i3_homeostat_off"
    return "E1_p21e_dt_drop_adaptive_homeostat_i3"


def _support_regime_from_lane(lane_class: str) -> str:
    return {
        "viable_target_lane": "matched_background_support",
        "weak_positive_or_transition": "support_regime_unresolved",
        "target_depletion": "evaporated_or_depleted_scaffold",
        "basin_bottom_concentration": "basin_bottom_concentration",
        "spill_or_background_lane_competition": "migrated_support",
        "suppression_or_contrast_reversal": "background_dominated_support",
        "pocket_candidate_requires_separate_tracking": "basin_bottom_concentration",
    }.get(lane_class, "support_regime_unresolved")


def _classify_lane(metrics: dict[str, Any]) -> str:
    final_contrast = _safe_float(metrics.get("foreground_contrast_over_background_final"))
    target_retention = _safe_float(metrics.get("region_retention_ratio"))
    near_ratio = _safe_float(metrics.get("near_ring_to_target_final_ratio"))
    concentration = _safe_float(metrics.get("target_top10_over_mean_final"))
    if final_contrast is not None and final_contrast <= 0.0:
        return "suppression_or_contrast_reversal"
    if target_retention is not None and target_retention < 1.0:
        return "target_depletion"
    if concentration is not None and concentration >= 2.5:
        return "basin_bottom_concentration"
    if near_ratio is not None and near_ratio >= 0.75:
        return "spill_or_background_lane_competition"
    if (
        target_retention is not None
        and final_contrast is not None
        and target_retention >= 1.5
        and final_contrast >= 0.03
    ):
        return "viable_target_lane"
    return "weak_positive_or_transition"


def _classify_stability(lane_class: str, background_value: float | None) -> str:
    if lane_class == "viable_target_lane" and background_value is not None and 0.15 <= background_value <= 0.30:
        return "stable_candidate_core"
    if lane_class in {"weak_positive_or_transition", "target_depletion"}:
        return "transition_candidate"
    if lane_class in {"suppression_or_contrast_reversal", "spill_or_background_lane_competition"}:
        return "suppression_candidate"
    if lane_class == "basin_bottom_concentration":
        return "pocket_candidate_requires_separate_tracking"
    return "incomparable_candidate"


def _section(status: str, metrics: dict[str, Any], evidence_refs: list[str], reason_codes: list[str]) -> dict[str, Any]:
    return {
        "status": status,
        "metrics": metrics,
        "evidence_refs": evidence_refs,
        "reason_codes": reason_codes,
    }


def _ladder_status(status: str, evidence_refs: list[str], reason_codes: list[str], missing: list[str]) -> dict[str, Any]:
    return {
        "status": status,
        "evidence_refs": evidence_refs,
        "reason_codes": reason_codes,
        "missing_requirements": missing,
    }


def _build_report(manifest_path: Path, manifest: dict[str, Any], run: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    run_root = manifest_path.parent
    regime = str(run.get("regime") or "B1_matched_background")
    sidecar_ref = run.get("init_sidecar")
    sidecar_path = ROOT / sidecar_ref if isinstance(sidecar_ref, str) and sidecar_ref else run_root / regime / "init/init_field.json"
    if not sidecar_path.exists():
        return None, f"missing_sidecar:{_rel(sidecar_path)}"
    sidecar = _load_json(sidecar_path)
    field_path = _field_dump_from_manifest_run(run, run_root)
    if field_path is None or not field_path.exists():
        return None, f"missing_field_dump:{manifest_path}"
    mask_path = ROOT / str(sidecar.get("foreground_mask_npz", ""))
    if not mask_path.exists():
        return None, f"missing_mask:{_rel(mask_path)}"

    with np.load(field_path) as fields:
        if "post_core_pre_closure__C_field" not in fields:
            return None, f"missing_C_field:{_rel(field_path)}"
        c = fields["post_core_pre_closure__C_field"].astype(np.float64)
        steps = fields["post_core_pre_closure__C_field__steps"].astype(int).tolist()
    with np.load(mask_path) as masks:
        if "mask" not in masks:
            return None, f"missing_mask_key:{_rel(mask_path)}"
        mask_native = masks["mask"].astype(bool)

    if c.ndim != 3 or c.shape[0] < 2:
        return None, f"insufficient_C_samples:{_rel(field_path)}"

    target = _mean_bool_downsample(mask_native, c.shape[1:])
    core = _erode(target, 1)
    if not np.any(core):
        core = target
    near = _dilate(target, 3) & ~target
    far = ~_dilate(target, 10)

    first = c[0]
    final = c[-1]
    target_first_mean = _safe_mean(first, target)
    target_final_mean = _safe_mean(final, target)
    target_first_mass = _safe_sum(first, target)
    target_final_mass = _safe_sum(final, target)
    far_first_mean = _safe_mean(first, far)
    far_final_mean = _safe_mean(final, far)
    near_final_mean = _safe_mean(final, near)
    far_first_std = float(np.nanstd(first[far])) if np.any(far) else None
    far_final_std = float(np.nanstd(final[far])) if np.any(far) else None
    first_contrast = (
        target_first_mean - far_first_mean
        if target_first_mean is not None and far_first_mean is not None
        else None
    )
    final_contrast = (
        target_final_mean - far_final_mean
        if target_final_mean is not None and far_final_mean is not None
        else None
    )
    target_retention = (
        target_final_mean / target_first_mean
        if target_first_mean is not None and abs(target_first_mean) > 1e-12 and target_final_mean is not None
        else None
    )
    contrast_retention = (
        final_contrast / first_contrast
        if first_contrast is not None and abs(first_contrast) > 1e-12 and final_contrast is not None
        else None
    )
    background_retention = (
        far_final_mean / far_first_mean
        if far_first_mean is not None and abs(far_first_mean) > 1e-12 and far_final_mean is not None
        else None
    )
    background_uniformity_final = (
        far_final_std / far_final_mean
        if far_final_std is not None and far_final_mean is not None and abs(far_final_mean) > 1e-12
        else None
    )
    near_ratio = (
        near_final_mean / target_final_mean
        if target_final_mean is not None and abs(target_final_mean) > 1e-12 and near_final_mean is not None
        else None
    )
    target_centroid_first = _centroid(first, target)
    target_centroid_final = _centroid(final, target)
    pocket = _top_pocket(final, target)

    threshold = (far_final_mean or 0.0) + max(final_contrast or 0.0, 0.0) * 0.5
    whole_mass_final = float(np.nansum(final))
    region_mass_fraction = (
        target_final_mass / whole_mass_final
        if target_final_mass is not None and abs(whole_mass_final) > 1e-12
        else None
    )
    top10_ratio = None
    target_vals = final[target]
    if target_vals.size:
        target_mean = float(np.nanmean(target_vals))
        if np.isfinite(target_mean) and abs(target_mean) > 1e-12:
            top10_ratio = float(np.nanmean(_top_fraction(target_vals, 0.10)) / target_mean)

    d0_metrics = {
        "whole_field_C_mass_first": float(np.nansum(first)),
        "whole_field_C_mass_final": whole_mass_final,
        "whole_field_C_mean_final": float(np.nanmean(final)),
        "whole_field_C_max_final": float(np.nanmax(final)),
        "whole_field_C_entropy_final": _entropy(final),
        "whole_field_C_gini_or_concentration_final": _gini(final),
        "finite_C_fraction_final": float(np.isfinite(final).mean()),
        "sampled_steps": steps,
        "native_status": "downsampled_field_dump",
        "field_shape": list(final.shape),
    }
    d1_metrics = {
        "region_C_mass_first": target_first_mass,
        "region_C_mass_final": target_final_mass,
        "region_C_mass_fraction_final": region_mass_fraction,
        "region_C_mean_first": target_first_mean,
        "region_C_mean_final": target_final_mean,
        "region_C_max_final": _safe_max(final, target),
        "region_retention_ratio": target_retention,
        "region_depletion_ratio": (1.0 - target_retention) if target_retention is not None else None,
        "region_top_k_C_fraction": _top_k_fraction(target_vals, 0.10),
        "region_centroid_of_C_first": target_centroid_first,
        "region_centroid_of_C_final": target_centroid_final,
        "region_support_area_above_threshold": _support_area(final, threshold),
        "foreground_contrast_over_background_first": first_contrast,
        "foreground_contrast_over_background_final": final_contrast,
        "foreground_contrast_retention_ratio": contrast_retention,
        "background_C_mass_initial_declared": _safe_float(sidecar.get("background_C_mass")),
        "foreground_added_C_mass_declared": _safe_float(sidecar.get("foreground_added_C_mass")),
        "foreground_to_background_mass_ratio": _safe_float(sidecar.get("foreground_to_background_mass_ratio")),
        "foreground_to_local_background_ratio": _safe_float(sidecar.get("foreground_to_local_background_ratio")),
        "background_retention_ratio": background_retention,
        "background_uniformity_or_gradient_final": background_uniformity_final,
    }
    d2_metrics = {
        "target_centroid_shift": _distance(target_centroid_first, target_centroid_final),
        "support_migration_distance": _distance(target_centroid_final, pocket["top_k_pocket_centroid"]),
        "best_match_pocket_overlap": pocket["top_k_pocket_overlap_with_authored_mask"],
        "best_match_pocket_signature_distance": _distance(target_centroid_first, pocket["top_k_pocket_centroid"]),
        "near_ring_to_target_final_ratio": near_ratio,
        "core_mean_final": _safe_mean(final, core),
        "far_background_final_mean": far_final_mean,
        "support_threshold": threshold,
    }
    d3_metrics = {
        **pocket,
        "target_top10_over_mean_final": top10_ratio,
        "basin_bottom_candidate": bool(top10_ratio is not None and top10_ratio >= 2.5),
    }
    background_value = _safe_float(sidecar.get("background_value"))
    foreground_delta = _safe_float(sidecar.get("foreground_delta"))
    lane_metrics = {
        "foreground_contrast_over_background_final": final_contrast,
        "region_retention_ratio": target_retention,
        "near_ring_to_target_final_ratio": near_ratio,
        "target_top10_over_mean_final": top10_ratio,
    }
    lane_class = _classify_lane(lane_metrics)
    stability_class = _classify_stability(lane_class, background_value)
    envelope = _parse_envelope(run, manifest)
    seed = _parse_seed(run, sidecar)
    evidence_refs = [_rel(field_path), _rel(mask_path)]
    digest = hashlib.sha256(_rel(field_path).encode("utf-8")).hexdigest()[:12]
    report_id = f"p30_step5_{digest}"

    unavailable_ladder = {
        "D4": _ladder_status(
            "unavailable",
            [],
            ["null_comparability_not_run_in_step5"],
            ["target_null_support_regime_comparison"],
        ),
        "D5": _ladder_status(
            "unavailable",
            [],
            ["survivability_scorecard_not_run_in_step5"],
            ["D4_null_comparability", "lane_audit_visual_review"],
        ),
        "D6": _ladder_status(
            "unavailable",
            [],
            ["matched_envelope_comparison_not_run_in_step5"],
            ["matched_envelope_controls"],
        ),
        "D7": _ladder_status(
            "unavailable",
            [],
            ["design_rule_synthesis_not_run_in_step5"],
            ["D5_D6_scorecard"],
        ),
    }

    report = {
        "schema_id": "p30_coherence_ecology_report_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_30",
        "report_id": report_id,
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "artifact_inventory_ref": ARTIFACT_INVENTORY_REF,
        "taxonomy_ref": TAXONOMY_REF,
        "source_family": str(sidecar.get("landscape_ref", "cell_4_stable_withtransit")),
        "seed": seed,
        "envelope": envelope,
        "resolution": int(sidecar.get("nx", c.shape[-1])),
        "cadence": {
            "field_interval": int(manifest.get("runtime", {}).get("field_interval", 50)),
            "field_downsample": int(manifest.get("runtime", {}).get("field_downsample", 4)),
            "window_length": int(manifest.get("runtime", {}).get("steps", steps[-1])),
        },
        "operating_regime_inputs": {
            "per_cell_background": background_value,
            "foreground_delta": foreground_delta,
            "local_foreground_background_ratio": _safe_float(sidecar.get("foreground_to_local_background_ratio")),
            "total_background_mass": _safe_float(sidecar.get("background_C_mass")),
            "foreground_added_mass": _safe_float(sidecar.get("foreground_added_C_mass")),
            "mask_support_size": int(sidecar.get("primitive", {}).get("mask_cells", int(mask_native.sum()))),
            "runtime_envelope": envelope,
            "window_length": int(manifest.get("runtime", {}).get("steps", steps[-1])),
        },
        "lane_class": lane_class,
        "stability_search_class": stability_class,
        "support_regime_status": {
            "support_regime": _support_regime_from_lane(lane_class),
            "target_null_relation": "support_regime_unresolved",
            "reason_codes": ["step5_no_null_comparability"],
        },
        "diagnostic_ladder_status": {
            "D0": _ladder_status("emitted", evidence_refs, [], []),
            "D1": _ladder_status("emitted", evidence_refs, [], []),
            "D2": _ladder_status("emitted", evidence_refs, [], []),
            "D3": _ladder_status("emitted", evidence_refs, [], []),
            **unavailable_ladder,
        },
        "D0_whole_field_C_accounting": _section("emitted", d0_metrics, evidence_refs, []),
        "D1_regional_retention": _section("emitted", d1_metrics, evidence_refs, []),
        "D2_support_migration": _section("emitted", d2_metrics, evidence_refs, []),
        "D3_basin_bottom_concentration": _section("emitted", d3_metrics, evidence_refs, []),
        "D4_null_comparability": _section(
            "unavailable",
            {},
            [],
            ["null_comparability_not_run_in_step5"],
        ),
        "D5_landscape_survivability": _section(
            "unavailable",
            {},
            [],
            ["survivability_scorecard_not_run_in_step5"],
        ),
        "D6_envelope_sensitivity": _section(
            "unavailable",
            {},
            [],
            ["matched_envelope_comparison_not_run_in_step5"],
        ),
        "D7_design_rule_inputs": _section(
            "unavailable",
            {},
            [],
            ["design_rule_synthesis_not_run_in_step5"],
        ),
        "claim_ceiling": "diagnostic_coherence_ecology_only",
        "blocked_claims": sorted(BLOCKED_CLAIMS),
        "analysis_provenance": {
            "analyzer": "p30_analyze_step5_c_distribution.py",
            "analyzer_version": "1.0.0",
            "input_artifact_refs": [_rel(manifest_path), _rel(sidecar_path)],
            "field_dump_refs": [_rel(field_path)],
            "mask_refs": [_rel(mask_path)],
            "limitations": [
                "read_only_existing_artifact_analysis",
                "C_field_dump_is_downsampled_by_existing_readback_policy",
                "D4_D7_not_emitted",
                "no_learning_or_aftereffect_claim",
            ],
        },
        "report_status": "diagnostic_partial",
    }
    for d_key in D_KEYS:
        section_name = D_SECTION_BY_KEY[d_key]
        if d_key not in report["diagnostic_ladder_status"] or section_name not in report:
            raise AssertionError(f"internal error missing {d_key}")

    errors = validate_p30_coherence_ecology_report(report)
    if errors:
        return None, f"validation_failed:{_rel(field_path)}:{errors}"
    return report, None


def collect_reports() -> tuple[list[dict[str, Any]], list[str]]:
    reports: list[dict[str, Any]] = []
    skipped: list[str] = []
    seen_fields: set[str] = set()
    manifests = sorted(P30_ROOT.glob("step1*/**/p30_step1b_run_manifest.json"))
    for manifest_path in manifests:
        manifest = _load_json(manifest_path)
        for run in manifest.get("runs", []):
            report, reason = _build_report(manifest_path, manifest, run)
            if report is None:
                if reason:
                    skipped.append(reason)
                continue
            field_ref = report["analysis_provenance"]["field_dump_refs"][0]
            if field_ref in seen_fields:
                continue
            seen_fields.add(field_ref)
            reports.append(report)
    if not reports and not manifests and REPORT_DIR.exists():
        for report_path in sorted(REPORT_DIR.glob("*.json")):
            report = _load_json(report_path)
            field_refs = (report.get("analysis_provenance") or {}).get("field_dump_refs") or []
            field_ref = str(field_refs[0]) if field_refs else str(report_path)
            if field_ref in seen_fields:
                continue
            seen_fields.add(field_ref)
            reports.append(report)
    reports.sort(key=lambda item: item["report_id"])
    return reports, skipped


def _count_by(reports: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for report in reports:
        value = str(report.get(key))
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def _top_reports(reports: list[dict[str, Any]], metric_path: tuple[str, str], limit: int = 8) -> list[dict[str, Any]]:
    section, metric = metric_path
    rows: list[tuple[float, dict[str, Any]]] = []
    for report in reports:
        value = report.get(section, {}).get("metrics", {}).get(metric)
        if isinstance(value, (int, float)) and np.isfinite(float(value)):
            rows.append((float(value), report))
    rows.sort(key=lambda item: item[0], reverse=True)
    out: list[dict[str, Any]] = []
    for value, report in rows[:limit]:
        out.append(
            {
                "report_id": report["report_id"],
                "value": value,
                "lane_class": report["lane_class"],
                "stability_search_class": report["stability_search_class"],
                "background": report["operating_regime_inputs"]["per_cell_background"],
                "foreground_delta": report["operating_regime_inputs"]["foreground_delta"],
                "resolution": report["resolution"],
                "envelope": report["envelope"],
                "field_dump": report["analysis_provenance"]["field_dump_refs"][0],
            }
        )
    return out


def _write_markdown(summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 5 - Baseline C-Distribution Analyzer",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Scope",
        "",
        "```text",
        "read-only existing P30 field-dump analysis",
        "emits D0-D3 only",
        "D4-D7 remain unavailable",
        "no learning, aftereffect, survivability, or global landscape-quality claim",
        "```",
        "",
        "## Counts",
        "",
        f"- reports emitted: `{summary['report_count']}`",
        f"- skipped inputs: `{summary['skipped_count']}`",
        f"- lane classes: `{json.dumps(summary['lane_class_counts'], sort_keys=True)}`",
        f"- stability classes: `{json.dumps(summary['stability_search_class_counts'], sort_keys=True)}`",
        f"- support regimes: `{json.dumps(summary['support_regime_counts'], sort_keys=True)}`",
        "",
        "## Top Target Retention Rows",
        "",
        "| value | lane | stability | bg | fg | res | envelope |",
        "|---:|---|---|---:|---:|---:|---|",
    ]
    for row in summary["top_target_retention"]:
        lines.append(
            f"| {row['value']:.4f} | {row['lane_class']} | {row['stability_search_class']} | "
            f"{row['background']} | {row['foreground_delta']} | {row['resolution']} | {row['envelope']} |"
        )
    lines.extend(
        [
            "",
            "## Top Basin-Concentration Rows",
            "",
            "| value | lane | stability | bg | fg | res | envelope |",
            "|---:|---|---|---:|---:|---:|---|",
        ]
    )
    for row in summary["top_basin_concentration"]:
        lines.append(
            f"| {row['value']:.4f} | {row['lane_class']} | {row['stability_search_class']} | "
            f"{row['background']} | {row['foreground_delta']} | {row['resolution']} | {row['envelope']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 5 provides baseline C-distribution diagnostics only.",
            "D0-D3 emitted rows are not survivability claims.",
            "D4 null comparability, D5 survivability, D6 envelope sensitivity, and D7 design rules remain unavailable.",
            "```",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    reports, skipped = collect_reports()
    for report in reports:
        (REPORT_DIR / f"{report['report_id']}.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    summary = {
        "schema_name": "P30Step5BaselineCDistributionSummary",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "baseline_C_distribution_analyzer_emits_D0_D3_diagnostics_only",
        "schema_ref": SCHEMA_REF,
        "report_dir": _rel(REPORT_DIR),
        "report_count": len(reports),
        "skipped_count": len(skipped),
        "skipped_examples": skipped[:20],
        "lane_class_counts": _count_by(reports, "lane_class"),
        "stability_search_class_counts": _count_by(reports, "stability_search_class"),
        "support_regime_counts": _count_by(
            [{"support": r["support_regime_status"]["support_regime"]} for r in reports],
            "support",
        ),
        "top_target_retention": _top_reports(reports, ("D1_regional_retention", "region_retention_ratio")),
        "top_basin_concentration": _top_reports(
            reports,
            ("D3_basin_bottom_concentration", "target_top10_over_mean_final"),
        ),
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_survivability_claim": True,
            "no_global_landscape_quality_claim": True,
            "D4_D7_unavailable": True,
        },
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _write_markdown(summary)
    print(SUMMARY_MD)
    print(SUMMARY_JSON)
    print(SUMMARY_CONFIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
