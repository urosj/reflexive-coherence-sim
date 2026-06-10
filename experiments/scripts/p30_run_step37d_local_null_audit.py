#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import _shift_no_overlap, _write_masks  # noqa: E402
from p30_run_step26_e4_carrier_compatible_stimulus_check import (  # noqa: E402
    ALIAS,
    ENVELOPE,
    STEP25_SUMMARY,
    TARGET_REGION,
    _load_step25_background,
    _make_c0,
    _safe_float_label,
    _safe_label,
)
from p30_run_step37a_peak_body_geometry_pilot import (  # noqa: E402
    GEOMETRY_VARIANTS,
    STEP36_CONTRACT,
    ACTIVE_NULL_REGIONS,
    _analyze_row,
    _annotate_row,
    _fmt,
    _load_json,
    _target_mask,
    _write_variant_landscape,
)
from p30_run_step37a_peak_body_geometry_pilot import DEFAULT_LANDSCAPE  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step37d-local-null-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step37d_local_null_audit_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 37D local-null audit for the Step-37C micro-edit candidate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step37d_local_null_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--step25-summary", type=Path, default=STEP25_SUMMARY)
    parser.add_argument("--step36-contract", type=Path, default=STEP36_CONTRACT)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--geometry", default="baffle_radius_minus_05pct")
    parser.add_argument("--profile", default="authored_mask_load")
    parser.add_argument("--placements", nargs="+", default=["east", "west", "north", "south"])
    parser.add_argument("--background", type=float, default=None)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--pulse-fraction", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--min-peak-lineage", type=float, default=0.55)
    parser.add_argument("--min-body-lineage", type=float, default=0.60)
    parser.add_argument("--local-null-margin", type=float, default=0.05)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _row_id(*, seed: int, background: float, geometry: str, profile: str, control: str, placement: str | None) -> str:
    placement_part = "target" if placement is None else f"local_null_{placement}"
    return (
        f"37d_seed{seed}_e4_bg{_safe_float_label(background)}_"
        f"{_safe_label(geometry)}_{_safe_label(profile)}_{_safe_label(placement_part)}"
    )


def _make_row(
    *,
    args: argparse.Namespace,
    out_root: Path,
    landscape: Path,
    geometry_variant: dict[str, Any],
    target_mask: np.ndarray,
    perturb_mask: np.ndarray,
    c0_template: np.ndarray,
    control_kind: str,
    placement: str | None,
    fixed_pulse_mass: float,
) -> tuple[dict[str, Any], dict[str, Any]]:
    row_id = _row_id(
        seed=int(args.seed),
        background=float(args.background),
        geometry=str(args.geometry),
        profile=str(args.profile),
        control=control_kind,
        placement=placement,
    )
    init_path = out_root / row_id / "init" / "init_field.npz"
    masks_path = out_root / row_id / "init" / "masks.npz"
    init_sha = _write_c0(init_path, c0_template)
    masks_sha = _write_masks(
        masks_path,
        pocket_mask=target_mask,
        perturb_mask=perturb_mask,
        support_mask=target_mask,
        support_near_mask=np.zeros_like(target_mask, dtype=bool),
        peak_mask=target_mask,
        body_mask=target_mask,
        active_null_body_mask=np.zeros_like(target_mask, dtype=bool),
    )
    sidecar = {
        "schema_name": "P30Step37DLocalNullAuditInitField",
        "schema_version": "1.0.0",
        "row_id": row_id,
        "seed": int(args.seed),
        "geometry_id": str(args.geometry),
        "geometry_variant": geometry_variant,
        "variant_landscape": _rel(landscape),
        "variant_landscape_sha256": _sha256(landscape),
        "background": float(args.background),
        "ratio": float(args.ratio),
        "foreground_delta": float(args.background * args.ratio),
        "profile_under_test": str(args.profile),
        "control_kind": control_kind,
        "local_null_placement": placement,
        "local_null_definition": (
            "Same-shape target mask shifted in a cardinal direction, non-overlap enforced by removing "
            "target overlap, evaluated against the original target peak/body relation."
        ),
        "target_region": args.target_region,
        "fixed_pulse_mass": float(fixed_pulse_mass),
        "pulse_fraction_under_test": float(args.pulse_fraction),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "masks_npz": _rel(masks_path),
        "masks_sha256": masks_sha,
        "target_cells": int(target_mask.sum()),
        "perturb_cells": int(perturb_mask.sum()),
        "target_perturb_overlap_cells": int(np.count_nonzero(target_mask & perturb_mask)),
        "target_initial_mass": float(np.sum(c0_template[target_mask])),
        "perturb_initial_mass": float(np.sum(c0_template[perturb_mask])),
        "C0_min": float(c0_template.min()),
        "C0_max": float(c0_template.max()),
        "C0_mean": float(c0_template.mean()),
        "C0_sum": float(c0_template.sum()),
        "audit_scope": "p30_local_null_audit_not_p29_aftereffect_evidence",
    }
    sidecar_path = init_path.with_suffix(".json")
    sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sidecar["sidecar_path"] = _rel(sidecar_path)
    row = {
        "row_id": row_id,
        "seed": int(args.seed),
        "alias": ALIAS,
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "geometry_id": str(args.geometry),
        "variant_landscape": _rel(landscape),
        "initial_state_role": "E4_design_substrate_step37d_local_null_audit",
        "target_region": args.target_region,
        "background": float(args.background),
        "ratio": float(args.ratio),
        "profile_under_test": str(args.profile),
        "control_kind": control_kind,
        "local_null_placement": placement,
        "profile_control": "target_authored_load" if control_kind == "target" else "same_shape_shifted_local_null_load",
        "harness_pulse_profile": "uniform_region_load",
        "pulse_profile": "uniform_region_load",
        "pulse_fraction": float(args.pulse_fraction),
        "pulse_fraction_under_test": float(args.pulse_fraction),
        "fixed_pulse_mass": float(fixed_pulse_mass),
        "perturb_mask_npz": _rel(masks_path),
        "perturb_mask_key": "perturb_mask",
        "external_pulse_profile_npz": None,
        "external_pulse_profile_key": None,
        "init_field": _rel(init_path),
        "init_sidecar": sidecar["sidecar_path"],
    }
    return row, sidecar


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    args.background = _load_step25_background(args) if args.background is None else float(args.background)
    if args.geometry not in GEOMETRY_VARIANTS:
        raise ValueError(f"unsupported geometry {args.geometry!r}")
    landscape, geometry_variant = _write_variant_landscape(_repo_path(args.landscape), out_root, str(args.geometry))
    target_mask, primitive_meta = _target_mask(landscape, args.target_region)
    c0_template = _make_c0(target_mask, float(args.background), float(args.ratio))
    fixed_pulse_mass = float(np.sum(c0_template[target_mask])) * float(args.pulse_fraction)
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    target_row, target_sidecar = _make_row(
        args=args,
        out_root=out_root,
        landscape=landscape,
        geometry_variant=geometry_variant,
        target_mask=target_mask,
        perturb_mask=target_mask,
        c0_template=c0_template,
        control_kind="target",
        placement=None,
        fixed_pulse_mass=fixed_pulse_mass,
    )
    rows.append(target_row)
    sidecars[target_row["row_id"]] = target_sidecar
    for placement in args.placements:
        shifted = _shift_no_overlap(target_mask, placement)
        if not np.any(shifted):
            raise ValueError(f"empty shifted mask for placement {placement!r}")
        row, sidecar = _make_row(
            args=args,
            out_root=out_root,
            landscape=landscape,
            geometry_variant=geometry_variant,
            target_mask=target_mask,
            perturb_mask=shifted,
            c0_template=c0_template,
            control_kind="local_null",
            placement=placement,
            fixed_pulse_mass=fixed_pulse_mass,
        )
        rows.append(row)
        sidecars[row["row_id"]] = sidecar
    meta = {
        "variant_landscape": _rel(landscape),
        "geometry_variant": geometry_variant,
        "primitive": primitive_meta,
        "target_cells": int(target_mask.sum()),
        "target_initial_mass": float(np.sum(c0_template[target_mask])),
        "fixed_pulse_mass": fixed_pulse_mass,
    }
    return rows, sidecars, meta


def _write_manifest(out_root: Path, manifest: dict[str, Any], artifact_stem: str) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / f"{artifact_stem}_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _run_rows(
    *,
    rows: list[dict[str, Any]],
    sidecars: dict[str, dict[str, Any]],
    args: argparse.Namespace,
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, sidecars[row["row_id"]], args, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {
            executor.submit(_run_row, row, sidecars[row["row_id"]], args, cuda): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_manifest(_repo_path(args.out_root), manifest, str(args.artifact_stem))
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _finite(value: Any) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return float("nan")
    return out if np.isfinite(out) else float("nan")


def _row_digest(row: dict[str, Any]) -> dict[str, Any]:
    audit = row.get("step37a_audit", {})
    return {
        "row_id": row.get("row_id"),
        "control_kind": row.get("control_kind"),
        "local_null_placement": row.get("local_null_placement"),
        "status": row.get("status"),
        "analysis_status": row.get("analysis_status"),
        "step37d_gate_pass": row.get("step37d_gate_pass"),
        "combined_peak_body_lineage_score": _finite(row.get("combined_peak_body_lineage_score")),
        "peak_lineage_score": _finite(row.get("peak_lineage", {}).get("lineage_score")),
        "body_lineage_score": _finite(row.get("body_lineage", {}).get("lineage_score")),
        "endpoint_body_transition_class": audit.get("endpoint_body_transition_class"),
        "pass_reasons": row.get("step37a_pass_reasons", []),
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    target_rows = [row for row in rows if row.get("control_kind") == "target"]
    if len(target_rows) != 1:
        raise ValueError(f"expected exactly one target row, got {len(target_rows)}")
    target = target_rows[0]
    local_rows = [row for row in rows if row.get("control_kind") == "local_null"]
    target_score = _finite(target.get("combined_peak_body_lineage_score"))
    local_scores = [_finite(row.get("combined_peak_body_lineage_score")) for row in local_rows]
    finite_local_scores = [value for value in local_scores if np.isfinite(value)]
    max_local_score = max(finite_local_scores) if finite_local_scores else float("nan")
    margin = target_score - max_local_score if np.isfinite(target_score) and np.isfinite(max_local_score) else float("nan")
    local_null_gate_pass = bool(np.isfinite(margin) and margin >= float(args.local_null_margin))
    target_gate_pass = bool(target.get("step37a_pass"))
    if target_gate_pass and local_null_gate_pass:
        verdict = "local_null_audit_passes_candidate_specific_non_promoting"
    elif target_gate_pass and np.isfinite(margin) and margin > 0.0:
        verdict = "local_null_audit_mixed_candidate_reduced_non_promoting"
    else:
        verdict = "local_null_audit_fails_null_competitive_non_promoting"
    by_control = {
        control: {
            "row_count": len(selected),
            "gate_pass_count": sum(1 for row in selected if row.get("step37d_gate_pass")),
            "endpoint_counts": dict(Counter(row.get("step37a_audit", {}).get("endpoint_body_transition_class") for row in selected)),
            "mean_combined_score": float(np.nanmean([_finite(row.get("combined_peak_body_lineage_score")) for row in selected]))
            if selected
            else float("nan"),
            "rows": [_row_digest(row) for row in selected],
        }
        for control, selected in {
            "target": target_rows,
            "local_null": local_rows,
        }.items()
    }
    return {
        "schema_name": "P30Step37DLocalNullAudit",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "step36_contract": _rel(_repo_path(args.step36_contract)),
        "declared_scope": {
            "paper": "P30",
            "method": "local_null_audit_for_property_driven_geometry_search",
            "candidate_source": "Step37C baffle_radius_minus_05pct authored_mask_load",
            "regime": "E4 adaptive slow design substrate",
            "background": float(args.background),
            "foreground_background_ratio": float(args.ratio),
            "seed": int(args.seed),
            "geometry_id": str(args.geometry),
            "profile": str(args.profile),
            "property": "peak_body_carrier_preservation_under_bounded_perturbation",
        },
        "target_specificity_gate": {
            "target_step37_gate_pass": target_gate_pass,
            "target_score": target_score,
            "max_local_null_score": max_local_score,
            "target_minus_max_local_null": margin,
            "local_null_margin_threshold": float(args.local_null_margin),
            "local_null_margin_pass": local_null_gate_pass,
        },
        "by_control": by_control,
        "rows": rows,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_seed_local_null_audit": True,
            "not_active_null_audit": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
        "next_gate": {
            "step37B_multi_seed_allowed_if_local_null_passes": bool(target_gate_pass and local_null_gate_pass),
            "if_failed_return_to_geometry_or_control_design": not bool(target_gate_pass and local_null_gate_pass),
        },
    }


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary_config = _repo_path(args.summary_config)
    summary_config.parent.mkdir(parents=True, exist_ok=True)
    summary_config.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    gate = summary["target_specificity_gate"]
    lines = [
        "# P30 Step 37D - Local-Null Audit",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Target-Specificity Gate",
        "",
        "| target pass | target score | max local-null score | target-local margin | margin pass |",
        "|---:|---:|---:|---:|---:|",
        (
            f"| {int(bool(gate['target_step37_gate_pass']))} | {_fmt(gate['target_score'])} | "
            f"{_fmt(gate['max_local_null_score'])} | {_fmt(gate['target_minus_max_local_null'])} | "
            f"{int(bool(gate['local_null_margin_pass']))} |"
        ),
        "",
        "## Rows",
        "",
        "| row | control | placement | pass | combined | peak | body | endpoint |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for row in summary["rows"]:
        digest = _row_digest(row)
        lines.append(
            f"| {digest['row_id']} | {digest['control_kind']} | {digest['local_null_placement']} | "
            f"{int(bool(digest['step37d_gate_pass']))} | {_fmt(digest['combined_peak_body_lineage_score'])} | "
            f"{_fmt(digest['peak_lineage_score'])} | {_fmt(digest['body_lineage_score'])} | "
            f"{digest['endpoint_body_transition_class']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 37D is a same-seed shifted/local-null audit for the Step-37C candidate.",
            "It is not an active-null panel, not a P29 aftereffect test, and not a learning claim.",
            "The target must beat the strongest eligible local null by the declared margin before Step 37B multi-seed stability is justified.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _annotate_for_37d(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    annotated = _annotate_row(_analyze_row(row, args), args)
    return {**annotated, "step37d_gate_pass": bool(annotated.get("step37a_pass"))}


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.analyze_only:
        args.background = _load_step25_background(args) if args.background is None else float(args.background)
        manifest = _load_json(manifest_path)
        analyzed = [_annotate_for_37d(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args), args)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    if len(args.cuda_devices) == 0:
        raise ValueError("--cuda-devices must not be empty")
    rows, sidecars, setup_meta = _make_rows(args)
    contract = _load_json(_repo_path(args.step36_contract))
    manifest: dict[str, Any] = {
        "schema_name": "P30Step37DLocalNullAuditManifest",
        "schema_version": "1.0.0",
        "purpose": "Run a same-seed shifted/local-null audit for the Step-37C micro-edit candidate.",
        "step36_contract": _rel(_repo_path(args.step36_contract)),
        "step36_contract_id": contract.get("contract_id"),
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "seed": int(args.seed),
        "geometry_id": str(args.geometry),
        "profile": str(args.profile),
        "placements": list(args.placements),
        "setup": setup_meta,
        "phase_status": "pending",
        "runs": [],
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_seed_local_null_audit": True,
            "not_active_null_audit": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "C_initialized_replay_only": True,
        },
    }
    _write_manifest(out_root, manifest, str(args.artifact_stem))
    start = time.time()
    results = _run_rows(rows=rows, sidecars=sidecars, args=args, manifest=manifest)
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_manifest(out_root, manifest, str(args.artifact_stem))
    if args.dry_run:
        return 0
    analyzed = [_annotate_for_37d(row, args) for row in manifest["runs"]]
    _write_summary(out_root, _summary_from_rows(analyzed, manifest_path, args), args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
