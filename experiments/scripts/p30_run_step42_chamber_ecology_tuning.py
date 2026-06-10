#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import json
import math
from pathlib import Path
import shutil
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel, _sha256  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _analyze_row,
    _component_items,
    _components,
    _corridor,
    _ellipse_mask,
    _fmt,
    _gaussian,
    _grid,
    _json_sanitize,
    _make_c0,
    _mean,
    _repo_path,
    _run_row,
    _segment_distance,
    _top_mask,
    _write_json,
    _write_npz,
)


OUT_ROOT = ROOT / "outputs/p30/step42-chamber-ecology-tuning-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step42_chamber_ecology_tuning_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 42 chamber ecology tuning.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step42_chamber_ecology_tuning")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--max-variants", type=int, default=4)
    parser.add_argument("--control-variants", type=int, default=2)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _variants() -> list[dict[str, Any]]:
    return [
        {
            "variant_id": "v1_replay_control",
            "description": "Exact Step 41 source geometry.",
            "control": True,
        },
        {
            "variant_id": "shared_body_weakened",
            "description": "Weaken and tighten the broad shared body.",
            "shared_weight_scale": 0.55,
            "shared_sigma_scale": 0.80,
        },
        {
            "variant_id": "corridors_weakened",
            "description": "Reduce all weak corridor weights by about half.",
            "corridor_weight_scale": 0.45,
        },
        {
            "variant_id": "reserve_E_weakened",
            "description": "Weaken central reserve E and tighten its body.",
            "reserve_e_weight_scale": 0.45,
            "reserve_e_body_scale": 0.70,
        },
        {
            "variant_id": "local_bodies_tightened",
            "description": "Tighten proposal-site local bodies.",
            "local_body_scale": 0.82,
        },
        {
            "variant_id": "site_separation_expanded",
            "description": "Move A/B/C/D outward from the central reserve.",
            "site_separation_scale": 1.18,
        },
        {
            "variant_id": "combined_boundary_candidate",
            "description": "Weaken shared body, corridors, and E while mildly separating sites.",
            "shared_weight_scale": 0.50,
            "shared_sigma_scale": 0.78,
            "corridor_weight_scale": 0.40,
            "reserve_e_weight_scale": 0.45,
            "reserve_e_body_scale": 0.70,
            "local_body_scale": 0.90,
            "site_separation_scale": 1.12,
        },
    ]


def _variant_contract(contract: dict[str, Any], variant: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(contract)
    chamber = out["chamber"]
    components = chamber["components"]
    shared = components["shared_body"]
    shared_scale = float(variant.get("shared_sigma_scale", 1.0))
    shared["sigma_x"] = float(shared["sigma_x"]) * shared_scale
    shared["sigma_y"] = float(shared["sigma_y"]) * shared_scale
    anchor = np.asarray(shared["center"], dtype=np.float64)
    separation = float(variant.get("site_separation_scale", 1.0))
    local_scale = float(variant.get("local_body_scale", 1.0))
    e_body_scale = float(variant.get("reserve_e_body_scale", 1.0))
    e_weight_scale = float(variant.get("reserve_e_weight_scale", 1.0))
    for site in components["proposal_sites"]:
        site_id = str(site["site_id"])
        center = np.asarray(site["center"], dtype=np.float64)
        if site_id != "E" and separation != 1.0:
            center = anchor + separation * (center - anchor)
            center = np.clip(center, 0.16, 0.84)
            site["center"] = [float(center[0]), float(center[1])]
        if site_id == "E":
            site["body_sigma_x"] = float(site["body_sigma_x"]) * e_body_scale
            site["body_sigma_y"] = float(site["body_sigma_y"]) * e_body_scale
            site["relative_peak_weight"] = float(site["relative_peak_weight"]) * e_weight_scale
        else:
            site["body_sigma_x"] = float(site["body_sigma_x"]) * local_scale
            site["body_sigma_y"] = float(site["body_sigma_y"]) * local_scale
    return out


def _source_delta_masks_and_contribs(
    contract: dict[str, Any], variant: dict[str, Any]
) -> tuple[np.ndarray, dict[str, np.ndarray], dict[str, np.ndarray], dict[str, Any]]:
    chamber = contract["chamber"]
    ny = int(chamber["grid"]["ny"])
    nx = int(chamber["grid"]["nx"])
    x, y = _grid(ny, nx)
    components = chamber["components"]
    shared = components["shared_body"]
    contribs: dict[str, np.ndarray] = {}
    shared_weight = 0.36 * float(variant.get("shared_weight_scale", 1.0))
    contribs["shared_body"] = _gaussian(
        x,
        y,
        center=tuple(shared["center"]),
        sigma_x=float(shared["sigma_x"]),
        sigma_y=float(shared["sigma_y"]),
        weight=shared_weight,
    )
    masks: dict[str, np.ndarray] = {
        "shared_body_mask": _ellipse_mask(
            x,
            y,
            center=tuple(shared["center"]),
            sigma_x=float(shared["sigma_x"]),
            sigma_y=float(shared["sigma_y"]),
            radius=1.15,
        )
    }
    site_centers: dict[str, tuple[float, float]] = {}
    site_meta: list[dict[str, Any]] = []
    for site in components["proposal_sites"]:
        site_id = str(site["site_id"])
        center = tuple(float(v) for v in site["center"])
        site_centers[site_id] = center
        peak_sigma = float(site["peak_sigma"])
        body_sigma_x = float(site["body_sigma_x"])
        body_sigma_y = float(site["body_sigma_y"])
        weight = float(site["relative_peak_weight"])
        contribs[f"proposal_{site_id}_body"] = _gaussian(
            x, y, center=center, sigma_x=body_sigma_x, sigma_y=body_sigma_y, weight=0.38 * weight
        )
        contribs[f"proposal_{site_id}_peak"] = _gaussian(
            x, y, center=center, sigma_x=peak_sigma, sigma_y=peak_sigma, weight=1.00 * weight
        )
        masks[f"proposal_{site_id}_peak_mask"] = _ellipse_mask(
            x, y, center=center, sigma_x=peak_sigma, sigma_y=peak_sigma, radius=2.2
        )
        masks[f"proposal_{site_id}_body_mask"] = _ellipse_mask(
            x, y, center=center, sigma_x=body_sigma_x, sigma_y=body_sigma_y, radius=2.0
        )
        site_meta.append({**site, "peak_mask_key": f"proposal_{site_id}_peak_mask", "body_mask_key": f"proposal_{site_id}_body_mask"})
    corridor_scale = float(variant.get("corridor_weight_scale", 1.0))
    corridor_meta: list[dict[str, Any]] = []
    for corridor in components["corridors"]:
        corridor_id = str(corridor["corridor_id"])
        left, right = corridor_id.split("_", 1)
        a = site_centers[left]
        b = site_centers[right]
        weight = float(corridor["relative_weight"]) * corridor_scale
        contribs[f"corridor_{corridor_id}"] = _corridor(x, y, a=a, b=b, sigma=0.020, weight=weight)
        mask_key = f"corridor_{corridor_id}_mask"
        masks[mask_key] = _segment_distance(x, y, a, b) <= 0.030
        corridor_meta.append({**corridor, "effective_weight": weight, "mask_key": mask_key})
    for label, center in {
        "active_null_ne": (0.79, 0.43),
        "active_null_sw": (0.25, 0.58),
        "local_null_east_B": (0.74, 0.42),
        "local_null_west_A": (0.26, 0.42),
    }.items():
        masks[f"{label}_mask"] = _ellipse_mask(x, y, center=center, sigma_x=0.055, sigma_y=0.045, radius=2.0)
    raw = np.zeros((ny, nx), dtype=np.float64)
    for arr in contribs.values():
        raw += arr
    meta = {
        "variant_id": variant["variant_id"],
        "variant": variant,
        "site_meta": site_meta,
        "corridor_meta": corridor_meta,
        "mask_keys": sorted(masks),
        "raw_delta_sum": float(np.sum(raw)),
        "raw_delta_max": float(np.max(raw)),
    }
    return raw, masks, contribs, meta


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.sum(a | b))
    return float(np.sum(a & b) / union) if union else 0.0


def _over_i(a: np.ndarray, b: np.ndarray) -> float:
    denom = int(np.sum(a))
    return float(np.sum(a & b) / denom) if denom else 0.0


def _source_geometry_metrics(
    c0: np.ndarray,
    raw_delta: np.ndarray,
    masks: dict[str, np.ndarray],
    contribs: dict[str, np.ndarray],
    args: argparse.Namespace,
) -> dict[str, Any]:
    body_comps = _components(_top_mask(c0, float(args.top_body_fraction)), int(args.min_component_area))
    peak_comps = _components(_top_mask(c0, float(args.top_peak_fraction)), int(args.min_component_area))
    source_masks = {k: np.asarray(v, dtype=bool) for k, v in masks.items()}
    body_items = _component_items(c0, body_comps, source_masks, "source_body")
    peak_items = _component_items(c0, peak_comps, source_masks, "source_peak")
    structured_body_mass = float(sum(item["mass"] for item in body_items))
    max_body_share = (
        max((float(item["mass"]) for item in body_items), default=0.0) / structured_body_mass
        if structured_body_mass > 0.0
        else float("nan")
    )
    proposal_body_keys = sorted(k for k in masks if k.startswith("proposal_") and k.endswith("_body_mask"))
    proposal_peak_keys = sorted(k for k in masks if k.startswith("proposal_") and k.endswith("_peak_mask"))
    pairwise_body_jaccard: dict[str, dict[str, float]] = {}
    for left in proposal_body_keys:
        pairwise_body_jaccard[left] = {}
        for right in proposal_body_keys:
            pairwise_body_jaccard[left][right] = _jaccard(masks[left], masks[right])
    shared = masks["shared_body_mask"]
    body_overlap_shared = {key: _over_i(masks[key], shared) for key in proposal_body_keys}
    e_body = masks.get("proposal_E_body_mask")
    peak_overlap_e_body = {
        key: (_over_i(masks[key], e_body) if e_body is not None else 0.0)
        for key in proposal_peak_keys
        if key != "proposal_E_peak_mask"
    }
    proposal_body_c_means = {key: float(np.nanmean(c0[masks[key]])) for key in proposal_body_keys}
    proposal_peak_c_means = {key: float(np.nanmean(c0[masks[key]])) for key in proposal_peak_keys}
    null_c_means = {
        key: float(np.nanmean(c0[masks[key]]))
        for key in sorted(masks)
        if key.startswith("active_null") or key.startswith("local_null")
    }
    max_null_mean = max(null_c_means.values(), default=0.0)
    min_proposal_body_mean = min(proposal_body_c_means.values(), default=float("nan"))
    max_proposal_peak_mean = max(proposal_peak_c_means.values(), default=float("nan"))
    raw_mass = float(np.sum(raw_delta))
    component_mass_shares = {
        "shared_body": float(np.sum(contribs.get("shared_body", 0.0)) / raw_mass) if raw_mass > 0.0 else float("nan"),
        "all_corridors": float(
            sum(float(np.sum(arr)) for key, arr in contribs.items() if key.startswith("corridor_")) / raw_mass
        )
        if raw_mass > 0.0
        else float("nan"),
        "central_reserve_E": float(
            (
                float(np.sum(contribs.get("proposal_E_body", 0.0)))
                + float(np.sum(contribs.get("proposal_E_peak", 0.0)))
            )
            / raw_mass
        )
        if raw_mass > 0.0
        else float("nan"),
    }
    body_records = [{key: value for key, value in item.items() if key != "mask"} for item in body_items]
    peak_records = [{key: value for key, value in item.items() if key != "mask"} for item in peak_items]
    return {
        "initial_top_body_component_count": len(body_items),
        "initial_top_peak_component_count": len(peak_items),
        "initial_max_source_body_mass_share": max_body_share,
        "initial_body_components": body_records,
        "initial_peak_components": peak_records,
        "pairwise_proposal_body_jaccard": pairwise_body_jaccard,
        "proposal_body_overlap_with_shared_body": body_overlap_shared,
        "proposal_peak_overlap_with_central_reserve_E_body": peak_overlap_e_body,
        "proposal_body_C_mean": proposal_body_c_means,
        "proposal_peak_C_mean": proposal_peak_c_means,
        "null_C_mean": null_c_means,
        "max_null_C_mean": max_null_mean,
        "min_proposal_body_C_mean": min_proposal_body_mean,
        "max_proposal_peak_C_mean": max_proposal_peak_mean,
        "max_null_to_min_proposal_body_C_mean_ratio": (
            float(max_null_mean / min_proposal_body_mean)
            if np.isfinite(min_proposal_body_mean) and min_proposal_body_mean > 0.0
            else float("nan")
        ),
        "component_mass_shares": component_mass_shares,
    }


def _source_selection_status(metrics: dict[str, Any], variant: dict[str, Any]) -> tuple[bool, list[str], float]:
    reasons: list[str] = []
    peak_count = int(metrics["initial_top_peak_component_count"])
    body_count = int(metrics["initial_top_body_component_count"])
    max_body_share = float(metrics["initial_max_source_body_mass_share"])
    null_ratio = float(metrics["max_null_to_min_proposal_body_C_mean_ratio"])
    component_shares = metrics["component_mass_shares"]
    ecology_share = (
        float(component_shares.get("shared_body") or 0.0)
        + float(component_shares.get("all_corridors") or 0.0)
        + float(component_shares.get("central_reserve_E") or 0.0)
    )
    if variant.get("control"):
        reasons.append("replay_control_not_selected_for_step42b")
    if peak_count < 3:
        reasons.append("initial_peak_count_below_3")
    if body_count <= 1 and max_body_share > 0.80:
        reasons.append("initial_body_collapse")
    if np.isfinite(null_ratio) and null_ratio > 1.0:
        reasons.append("null_exposure_exceeds_min_proposal_body")
    if ecology_share < 0.10:
        reasons.append("shared_ecology_removed_isolated_peak_risk")
    score = 0.0
    score += min(peak_count, 5) / 5.0 * 1.5
    score += min(body_count, 5) / 5.0 * 1.5
    score += max(0.0, 1.0 - max_body_share) * 2.0 if np.isfinite(max_body_share) else 0.0
    score += max(0.0, 1.0 - min(null_ratio, 2.0)) * 0.5 if np.isfinite(null_ratio) else 0.0
    score += max(0.0, 1.0 - abs(ecology_share - 0.32)) * 0.5
    selected_eligible = not reasons and not variant.get("control")
    return selected_eligible, reasons, float(score)


def _write_variant_fields(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[dict[str, Any], dict[str, dict[str, dict[str, Any]]]]:
    out_root = _repo_path(args.out_root)
    field_dir = out_root / "chamber_variant_fields"
    field_dir.mkdir(parents=True, exist_ok=True)
    base = contract["base_regime"]
    controls = contract["regime_controls"]
    audit_records: list[dict[str, Any]] = []
    field_specs: dict[str, dict[str, dict[str, Any]]] = {}
    for variant in _variants():
        variant_id = variant["variant_id"]
        v_contract = _variant_contract(contract, variant)
        raw_delta, masks, contribs, source_meta = _source_delta_masks_and_contribs(v_contract, variant)
        mask_path = field_dir / f"{variant_id}_source_masks.npz"
        mask_sha = _write_npz(mask_path, **{key: value.astype(np.uint8) for key, value in masks.items()})
        role_specs = {
            "base": {
                "regime_id": base["regime_id"],
                "background": float(base["background"]),
                "ratio": float(base["foreground_background_ratio"]),
                "envelope_mode": "adaptive_slow_design",
                "envelope_id": base["envelope_id"],
                "seeds": [int(seed) for seed in (args.seeds or base["seeds"])],
            },
            "scarcity": {
                "regime_id": "scarcity_control_bg025_ratio010",
                "background": float(controls["scarcity_control"]["background"]),
                "ratio": float(controls["scarcity_control"]["foreground_background_ratio"]),
                "envelope_mode": "adaptive_slow_design",
                "envelope_id": base["envelope_id"],
                "seeds": [int((args.seeds or base["seeds"])[0])],
            },
            "takeover": {
                "regime_id": "takeover_control_bg065_ratio010",
                "background": float(controls["takeover_control"]["background"]),
                "ratio": float(controls["takeover_control"]["foreground_background_ratio"]),
                "envelope_mode": "adaptive_slow_design",
                "envelope_id": base["envelope_id"],
                "seeds": [int((args.seeds or base["seeds"])[0])],
            },
            "fixed_envelope": {
                "regime_id": "fixed_envelope_control_bg045_ratio010",
                "background": float(base["background"]),
                "ratio": float(base["foreground_background_ratio"]),
                "envelope_mode": "fixed_envelope_control",
                "envelope_id": "fixed_envelope_control",
                "seeds": [int((args.seeds or base["seeds"])[0])],
            },
        }
        field_specs[variant_id] = {}
        base_c0: np.ndarray | None = None
        for role, spec in role_specs.items():
            c0, foreground_delta_mass = _make_c0(raw_delta, spec["background"], spec["ratio"])
            if role == "base":
                base_c0 = c0
            init_path = field_dir / f"{variant_id}_{role}_init_field.npz"
            init_sha = _write_npz(init_path, C0=c0)
            sidecar = {
                "schema_name": "P30Step42ChamberVariantSourceField",
                "schema_version": "1.0.0",
                "variant_id": variant_id,
                "variant": variant,
                "role": role,
                "regime_id": spec["regime_id"],
                "chamber_id": contract["chamber"]["chamber_id"],
                "background": float(spec["background"]),
                "foreground_background_ratio": float(spec["ratio"]),
                "foreground_delta_mass": float(foreground_delta_mass),
                "init_field_npz": _rel(init_path),
                "init_field_sha256": init_sha,
                "source_masks_npz": _rel(mask_path),
                "source_masks_sha256": mask_sha,
                "C0_min": float(np.min(c0)),
                "C0_max": float(np.max(c0)),
                "C0_mean": float(np.mean(c0)),
                "C0_sum": float(np.sum(c0)),
                "source_meta": source_meta,
                "claim_boundary": "source_field_only_no_identity_or_abundance_claim",
            }
            sidecar_path = init_path.with_suffix(".json")
            _write_json(sidecar_path, sidecar)
            field_specs[variant_id][role] = {
                **spec,
                "init_field": _rel(init_path),
                "init_field_sha256": init_sha,
                "init_sidecar": _rel(sidecar_path),
                "source_masks_npz": _rel(mask_path),
                "source_masks_sha256": mask_sha,
                "source_meta": source_meta,
            }
        assert base_c0 is not None
        metrics = _source_geometry_metrics(base_c0, raw_delta, masks, contribs, args)
        eligible, reject_reasons, score = _source_selection_status(metrics, variant)
        audit_records.append(
            {
                "variant_id": variant_id,
                "description": variant.get("description"),
                "control": bool(variant.get("control", False)),
                "variant": variant,
                "source_metrics": metrics,
                "source_selection_eligible": eligible,
                "source_reject_reasons": reject_reasons,
                "source_selection_score": score,
                "field_specs": field_specs[variant_id],
            }
        )
    selected = sorted(
        (item for item in audit_records if item["source_selection_eligible"]),
        key=lambda item: float(item["source_selection_score"]),
        reverse=True,
    )[: max(0, int(args.max_variants))]
    control_variants = selected[: max(0, int(args.control_variants))]
    audit = {
        "schema_name": "P30Step42SourceGeometryAudit",
        "schema_version": "1.0.0",
        "purpose": "Source-only geometry audit and bounded variant selection before no-pulse CUDA rows.",
        "contract": _rel(_repo_path(args.contract)),
        "step42_proposal": "experiments/papers/30I-Step42ChamberEcologyTuningProposal.md",
        "records": audit_records,
        "selected_variant_ids": [item["variant_id"] for item in selected],
        "control_variant_ids": [item["variant_id"] for item in control_variants],
        "selection_rule": {
            "max_variants": int(args.max_variants),
            "control_variants": int(args.control_variants),
            "selected_by": "source_selection_eligible_then_source_selection_score_desc",
            "claim_boundary": "source_only_no_promotion",
        },
    }
    _write_source_audit(out_root, audit)
    return audit, field_specs


def _write_source_audit(out_root: Path, audit: dict[str, Any]) -> None:
    json_path = out_root / "p30_step42_source_geometry_audit.json"
    md_path = out_root / "p30_step42_source_geometry_audit.md"
    _write_json(json_path, audit)
    lines = [
        "# P30 Step 42A - Source Geometry Audit",
        "",
        "## Selected Variants",
        "",
        "```text",
        "\n".join(audit["selected_variant_ids"]) if audit["selected_variant_ids"] else "none",
        "```",
        "",
        "## Source Metrics",
        "",
        "| variant | eligible | score | body comps | peak comps | max body share | null/body ratio | shared | corridors | E | reasons |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for record in audit["records"]:
        m = record["source_metrics"]
        shares = m["component_mass_shares"]
        lines.append(
            f"| {record['variant_id']} | {int(bool(record['source_selection_eligible']))} | "
            f"{_fmt(record['source_selection_score'])} | "
            f"{m['initial_top_body_component_count']} | {m['initial_top_peak_component_count']} | "
            f"{_fmt(m['initial_max_source_body_mass_share'])} | "
            f"{_fmt(m['max_null_to_min_proposal_body_C_mean_ratio'])} | "
            f"{_fmt(shares.get('shared_body'))} | {_fmt(shares.get('all_corridors'))} | "
            f"{_fmt(shares.get('central_reserve_E'))} | "
            f"{', '.join(record['source_reject_reasons']) or 'none'} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 42A is source-only. It does not promote identity, abundance, commitment, or learning claims.",
            "Selected variants are only eligible for no-pulse carrier-lineage testing.",
            "```",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _make_rows(
    contract: dict[str, Any],
    audit: dict[str, Any],
    field_specs: dict[str, dict[str, dict[str, Any]]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    selected = list(audit["selected_variant_ids"])
    controls = set(audit["control_variant_ids"])
    for variant_id in selected:
        for seed in field_specs[variant_id]["base"]["seeds"]:
            spec = field_specs[variant_id]["base"]
            rows.append(_row(contract, variant_id, "base", spec, int(seed)))
        if variant_id in controls:
            for role in ("fixed_envelope", "scarcity", "takeover"):
                spec = field_specs[variant_id][role]
                rows.append(_row(contract, variant_id, role, spec, int(spec["seeds"][0])))
    return rows


def _row(contract: dict[str, Any], variant_id: str, role: str, spec: dict[str, Any], seed: int) -> dict[str, Any]:
    row_id = f"42_{variant_id}_{role}_seed{seed}"
    return {
        "row_id": row_id,
        "row_family": role,
        "row_role": role,
        "variant_id": variant_id,
        "regime_id": spec["regime_id"],
        "seed": int(seed),
        "background": float(spec["background"]),
        "ratio": float(spec["ratio"]),
        "envelope_mode": spec["envelope_mode"],
        "envelope_id": spec["envelope_id"],
        "init_field": spec["init_field"],
        "init_field_sha256": spec["init_field_sha256"],
        "init_sidecar": spec["init_sidecar"],
        "source_masks_npz": spec["source_masks_npz"],
        "source_masks_sha256": spec["source_masks_sha256"],
        "pulse_fraction": 0.0,
        "contract_id": contract["contract_id"],
    }


def _run_rows(rows: list[dict[str, Any]], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], manifest: dict[str, Any]) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, args, contract, plan, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {executor.submit(_run_row, row, args, contract, plan, cuda): row["row_id"] for row, cuda in assignments}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(_repo_path(args.out_root) / f"{args.artifact_stem}_manifest.json", manifest)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _failure_label(row: dict[str, Any]) -> str:
    gate = row.get("no_pulse_row_gate", {})
    if not gate:
        return "analysis_unavailable"
    if not gate.get("active_null_eligible", False):
        return "null_exposed"
    if int(gate.get("active_carrier_count") or 0) < 3:
        return "under_active"
    if float(gate.get("max_single_body_structured_mass_share") or 0.0) > 0.70:
        return "over_merged"
    if gate.get("row_pass"):
        return "stable_enough_no_pulse_candidate"
    peak_stable_count = sum(1 for item in row.get("carrier_summaries", []) if item.get("peak_stable"))
    body_stable_count = sum(1 for item in row.get("carrier_summaries", []) if item.get("body_stable"))
    if peak_stable_count >= 2 and body_stable_count < 2:
        return "peak_only_stable"
    return "over_fragmented"


def _summary_from_manifest(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, Any]:
    analyzed: list[dict[str, Any]] = []
    for row in manifest["runs"]:
        item = _analyze_row(row, args, contract)
        item["failure_label"] = _failure_label(item)
        analyzed.append(item)
    by_variant: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        by_variant.setdefault(str(row.get("variant_id")), []).append(row)
    variant_summaries: dict[str, dict[str, Any]] = {}
    required = int(contract["no_pulse_gate"]["required_seed_pass_count"])
    for variant_id, rows in by_variant.items():
        base_rows = [row for row in rows if row.get("row_role") == "base"]
        control_rows = [row for row in rows if row.get("row_role") != "base"]
        base_pass_count = sum(1 for row in base_rows if row.get("no_pulse_row_gate", {}).get("row_pass"))
        failure_counts = Counter(str(row.get("failure_label")) for row in rows)
        base_failure_counts = Counter(str(row.get("failure_label")) for row in base_rows)
        control_failure_counts = Counter(str(row.get("failure_label")) for row in control_rows)
        variant_summaries[variant_id] = {
            "base_row_count": len(base_rows),
            "base_pass_count": base_pass_count,
            "required_base_pass_count": required,
            "variant_gate_pass": bool(base_pass_count >= required),
            "control_row_count": len(control_rows),
            "mean_base_active_carrier_count": _mean([row.get("no_pulse_row_gate", {}).get("active_carrier_count") for row in base_rows]),
            "mean_base_stable_carrier_count": _mean([row.get("no_pulse_row_gate", {}).get("stable_carrier_count") for row in base_rows]),
            "mean_base_max_body_share": _mean([row.get("no_pulse_row_gate", {}).get("max_single_body_structured_mass_share") for row in base_rows]),
            "failure_counts": dict(sorted(failure_counts.items())),
            "base_failure_counts": dict(sorted(base_failure_counts.items())),
            "control_failure_counts": dict(sorted(control_failure_counts.items())),
        }
    passing = sorted(variant_id for variant_id, item in variant_summaries.items() if item["variant_gate_pass"])
    if not passing:
        verdict = "step42_chamber_ecology_tuning_no_variant_pass_non_promoting"
    elif len(passing) == 1:
        verdict = "step42_chamber_ecology_tuning_one_no_pulse_candidate_non_promoting"
    else:
        verdict = "step42_chamber_ecology_tuning_support_regime_family_candidate_non_promoting"
    return {
        "schema_name": "P30Step42ChamberEcologyTuningSummary",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "source_geometry_audit": manifest.get("source_geometry_audit"),
        "contract": _rel(_repo_path(args.contract)),
        "step42_proposal": "experiments/papers/30I-Step42ChamberEcologyTuningProposal.md",
        "selected_variant_ids": manifest.get("selected_variant_ids", []),
        "control_variant_ids": manifest.get("control_variant_ids", []),
        "no_pulse_gate": contract["no_pulse_gate"],
        "gate": {
            "passing_variant_ids": passing,
            "passing_variant_count": len(passing),
            "variant_summaries": variant_summaries,
        },
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step42_no_pulse_ecology_tuning_only": True,
            "no_perturbation_rows": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_delayed_aftereffect_claim": True,
            "no_p29_learning_claim": True,
            "no_appendix_c_execution": True,
        },
    }


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    taxonomy_json = out_root / "p30_step42_carrier_failure_taxonomy.json"
    events_jsonl = out_root / "p30_step42_carrier_lineage_events.jsonl"
    _write_json(summary_json, summary)
    _write_json(_repo_path(args.summary_config), summary)
    taxonomy = {
        "schema_name": "P30Step42CarrierFailureTaxonomy",
        "schema_version": "1.0.0",
        "verdict": summary["verdict"],
        "variant_summaries": summary["gate"]["variant_summaries"],
        "allowed_failure_labels": [
            "under_active",
            "over_merged",
            "over_fragmented",
            "peak_only_stable",
            "null_exposed",
            "stable_enough_no_pulse_candidate",
            "analysis_unavailable",
        ],
    }
    _write_json(taxonomy_json, taxonomy)
    event_lines: list[str] = []
    for row in summary["rows"]:
        for event in row.get("carrier_events", []):
            event_lines.append(
                json.dumps(
                    _json_sanitize({**event, "variant_id": row.get("variant_id"), "row_role": row.get("row_role"), "failure_label": row.get("failure_label")}),
                    sort_keys=True,
                    allow_nan=False,
                )
            )
    events_jsonl.write_text(("\n".join(event_lines) + "\n") if event_lines else "", encoding="utf-8")
    lines = [
        "# P30 Step 42 - Chamber Ecology Tuning",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Selected Variants",
        "",
        "```text",
        "\n".join(summary["selected_variant_ids"]) if summary["selected_variant_ids"] else "none",
        "```",
        "",
        "## Variant Gate",
        "",
        "| variant | base pass | base rows | mean active | mean stable | mean max body share | base failures | control failures |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for variant_id, item in summary["gate"]["variant_summaries"].items():
        base_failures = ", ".join(f"{key}:{value}" for key, value in item["base_failure_counts"].items()) or "none"
        control_failures = ", ".join(f"{key}:{value}" for key, value in item["control_failure_counts"].items()) or "none"
        lines.append(
            f"| {variant_id} | {item['base_pass_count']} | {item['base_row_count']} | "
            f"{_fmt(item['mean_base_active_carrier_count'])} | {_fmt(item['mean_base_stable_carrier_count'])} | "
            f"{_fmt(item['mean_base_max_body_share'])} | {base_failures} | {control_failures} |"
        )
    lines.extend(
        [
            "",
            "## Rows",
            "",
            "| row | variant | role | status | carriers | stable | max body share | pass | failure |",
            "|---|---|---|---|---:|---:|---:|---:|---|",
        ]
    )
    for row in summary["rows"]:
        gate = row.get("no_pulse_row_gate", {})
        lines.append(
            f"| {row['row_id']} | {row.get('variant_id')} | {row.get('row_role')} | {row.get('status')} | "
            f"{gate.get('active_carrier_count', 'null')} | {gate.get('stable_carrier_count', 'null')} | "
            f"{_fmt(gate.get('max_single_body_structured_mass_share'))} | "
            f"{int(bool(gate.get('row_pass')))} | {row.get('failure_label')} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 42 is no-pulse chamber-ecology tuning only.",
            "It does not promote identity, abundance, commitment, delayed aftereffect, learning, or Appendix-C claims.",
            "Perturbation rows remain blocked unless a variant passes the no-pulse carrier-lineage gate.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    contract = _load_json(_repo_path(args.contract))
    plan = _load_json(_repo_path(args.plan))
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
        return 0
    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    audit, field_specs = _write_variant_fields(args, contract)
    if args.source_only:
        return 0
    rows = _make_rows(contract, audit, field_specs)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step42ChamberEcologyTuningManifest",
        "schema_version": "1.0.0",
        "purpose": "Run P30 Step 42A-C source geometry audit, bounded no-pulse variant rows, and failure taxonomy.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "step42_proposal": "experiments/papers/30I-Step42ChamberEcologyTuningProposal.md",
        "source_geometry_audit": _rel(out_root / "p30_step42_source_geometry_audit.json"),
        "selected_variant_ids": audit["selected_variant_ids"],
        "control_variant_ids": audit["control_variant_ids"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "claim_boundary": {
            "step42_no_pulse_ecology_tuning_only": True,
            "no_perturbation_rows": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_appendix_c_execution": True,
        },
        "runs": [],
    }
    _write_json(manifest_path, manifest)
    start = time.time()
    results = _run_rows(rows, args, contract, plan, manifest)
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(manifest_path, manifest)
    if not args.dry_run:
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
