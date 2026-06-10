#!/usr/bin/env python3
"""P30 Step 47C: body-coupled same-area geometry correction."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _ellipse_mask,
    _fmt,
    _grid,
    _repo_path,
    _write_json,
    _write_npz,
)
from p30_run_step47_east_b_decontamination_rung import (  # noqa: E402
    EAST_REFERENCE_ID,
    ORIGINAL_EAST_MASK,
    STEP46_SUMMARY,
    WEST_REFERENCE_ID,
    _analyze_rows,
    _load_step43_source,
    _load_summary,
    _make_loaded_c0,
    _run_rows,
    _source_exposure_metrics,
)


OUT_ROOT = ROOT / "outputs/p30/step47c-body-coupling-geometry-correction-v1"
STEP47_LADDER = (
    ROOT
    / "outputs/p30/step47-east-b-decontamination-rung-v1/"
    / "p30_step47_classification_ladder_v5.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47c_body_coupling_geometry_correction_summary_v1.json"

STEP47C_CLASSES = [
    {
        "class_id": "body_coupled_same_area_support_member",
        "definition": (
            "same_area_support_keeps_low_active_exposure_while_restoring_higher_proposal_body_and_peak_overlap"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47C",
    },
    {
        "class_id": "body_coupling_restores_body_lineage_candidate",
        "definition": (
            "body_coupled_same_area_support_improves_body_lineage_relative_to_original_east_B"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47C",
    },
    {
        "class_id": "body_coupled_gate_score_only_response",
        "definition": (
            "body_coupled_same_area_support_preserves_gate_or_score_but_body_lineage_still_does_not_improve"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47C",
    },
    {
        "class_id": "body_coupled_strong_gated_candidate",
        "definition": (
            "body_coupled_same_area_support_reaches_strong_loaded_expression_and_no_pulse_gate_preservation_in_at_least_two_seeds"
        ),
        "promotion_allowed": "bounded_candidate_only",
        "introduced_by": "P30 Step 47C",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47C body-coupled same-area correction.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47c_body_coupling_geometry_correction")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701, 2702, 2703])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--min-loaded-overlap", type=float, default=0.10)
    parser.add_argument("--min-loaded-score", type=float, default=0.60)
    parser.add_argument("--required-seed-pass-count", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ellipse_like(shape: tuple[int, int], center: tuple[float, float], sx: float, sy: float, radius: float) -> np.ndarray:
    x, y = _grid(shape[0], shape[1])
    return _ellipse_mask(x, y, center=center, sigma_x=sx, sigma_y=sy, radius=radius)


def _build_masks(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    return {
        "47C_body_coupled_high_proposal": {
            "loaded_mask_key": "local_null_east_B_47c_body_coupled_high_proposal_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.3300), 0.045, 0.060, 1.915),
            "description": "Same-area low-active mask with high proposal_B body and peak overlap.",
        },
        "47C_body_coupled_low_active": {
            "loaded_mask_key": "local_null_east_B_47c_body_coupled_low_active_mask",
            "mask": _ellipse_like(shape, (0.6325, 0.3250), 0.045, 0.060, 1.915),
            "description": "Same-area body-coupled mask minimizing active-null overlap.",
        },
        "47C_body_coupled_moderate_shared": {
            "loaded_mask_key": "local_null_east_B_47c_body_coupled_moderate_shared_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.3275), 0.045, 0.060, 1.915),
            "description": "Same-area body-coupled mask with slightly lower shared-body exposure.",
        },
        "47C_body_coupled_wide_body": {
            "loaded_mask_key": "local_null_east_B_47c_body_coupled_wide_body_mask",
            "mask": _ellipse_like(shape, (0.6400, 0.3300), 0.050, 0.060, 1.817),
            "description": "Same-area wider support retaining proposal body overlap.",
        },
    }


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "body_coupling_source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _build_masks(base_masks)
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    all_masks = dict(base_masks)
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
    mask_sha = _write_npz(
        source_dir / "source_masks.npz",
        **{key: value.astype(np.uint8) for key, value in all_masks.items()},
    )

    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        c0 = _make_loaded_c0(base_c0, mask, fixed_pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step47CBodyCouplingInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_family": "47C_body_coupled_same_area",
            "loaded_mask_key": spec["loaded_mask_key"],
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step47c_body_coupling_geometry_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"47c_{load_id}_seed{int(seed)}",
                    "row_family": "47C_body_coupled_same_area",
                    "row_role": "east_B_body_coupling_geometry_correction",
                    "variant_id": "combined_boundary_candidate",
                    "load_id": load_id,
                    "control_kind": "east_B_body_coupling",
                    "target_site": None,
                    "loaded_mask_key": spec["loaded_mask_key"],
                    "regime_id": contract["base_regime"]["regime_id"],
                    "seed": int(seed),
                    "background": float(contract["base_regime"]["background"]),
                    "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
                    "envelope_mode": "adaptive_slow_design",
                    "envelope_id": contract["base_regime"]["envelope_id"],
                    "init_field": _rel(init_path),
                    "init_field_sha256": init_sha,
                    "init_sidecar": _rel(sidecar_path),
                    "source_masks_npz": _rel(source_dir / "source_masks.npz"),
                    "source_masks_sha256": mask_sha,
                    "pulse_fraction": float(setup43["pulse_fraction"]),
                    "fixed_pulse_mass": fixed_pulse_mass,
                    "mass_policy": "fixed_mass",
                    "contract_id": contract["contract_id"],
                }
            )

    setup = {
        "schema_name": "P30Step47CBodyCouplingSetup",
        "schema_version": "1.0.0",
        "source_step47_summary": "outputs/p30/step47-east-b-decontamination-rung-v1/p30_step47_east_b_decontamination_rung_summary.json",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "original_east_B_cells": original_area,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "seeds": [int(seed) for seed in args.seeds],
        "variants": setup_variants,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _classify(load_id: str, rows: dict[str, Any], refs: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, Any]:
    east_body = float(refs["east_B"]["body_lineage_summary"]["mean"])
    west_body = float(refs["west_A"]["body_lineage_summary"]["mean"])
    body_mean = float(rows["body_lineage_summary"]["mean"] or 0.0)
    gate_count = int(rows["gate_pass_count"])
    strong_count = int(rows["strong_score_count"])
    body_delta = body_mean - east_body
    assigned = ["body_coupled_same_area_support_member"]
    if body_delta > 0.0:
        assigned.append("body_coupling_restores_body_lineage_candidate")
    else:
        assigned.append("body_coupled_gate_score_only_response")
    if (
        body_mean >= float(contract["no_pulse_gate"]["min_body_lineage"])
        and gate_count >= int(args.required_seed_pass_count)
        and strong_count >= int(args.required_seed_pass_count)
    ):
        assigned.append("body_coupled_strong_gated_candidate")
    return {
        "load_id": load_id,
        "assigned_classes": assigned,
        "body_delta_from_original_east_B": body_delta,
        "body_gap_fraction_toward_west_A": body_delta / max(west_body - east_body, 1.0e-9),
        "gate_pass_count": gate_count,
        "strong_score_count": strong_count,
    }


def _summary_from_manifest(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, Any]:
    analyzed = _analyze_rows(manifest["runs"], args, contract)
    step46 = _load_json(STEP46_SUMMARY)
    refs = {
        "west_A": step46["row_expression_metrics"][WEST_REFERENCE_ID],
        "east_B": step46["row_expression_metrics"][EAST_REFERENCE_ID],
    }
    source = _source_exposure_metrics(manifest["setup"])
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_metrics = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    classes = {
        load_id: _classify(load_id, row_metrics[load_id], refs, args, contract)
        for load_id in sorted(row_metrics)
    }
    strong = [
        load_id
        for load_id, item in classes.items()
        if "body_coupled_strong_gated_candidate" in item["assigned_classes"]
    ]
    body_restored = [
        load_id
        for load_id, item in classes.items()
        if "body_coupling_restores_body_lineage_candidate" in item["assigned_classes"]
    ]
    if strong:
        verdict = "step47c_body_coupling_finds_strong_gated_candidate_non_promoting"
    elif body_restored:
        verdict = "step47c_body_coupling_improves_body_lineage_non_promoting"
    else:
        verdict = "step47c_body_coupling_remains_gate_score_only_non_promoting"
    return {
        "schema_name": "P30Step47CBodyCouplingGeometryCorrectionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-23",
        "status": "completed_cuda_body_coupling_geometry_correction",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "basis": {
            "step47_verdict": "step47_decontamination_yields_gate_or_score_only_without_body_recoupling_non_promoting",
            "start_classes": [
                "gate_only_decontamination_response",
                "same_area_peak_score_persists_body_decoupled",
                "body_lineage_degrades_under_decontamination",
            ],
        },
        "method": {
            "mode": "observe_classify_correct_loop",
            "correction": "same_area_low_active_body_coupled_geometry",
            "cuda_dispatched": not bool(args.dry_run),
        },
        "references": refs,
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "transition_classification": classes,
        "promotion_candidates": {
            "body_coupled_strong_gated_candidates": strong,
            "body_lineage_restored_candidates": body_restored,
        },
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47c_correction_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_appendix_c_execution": True,
        },
        "next_recommended_step": "classify_step47c_result_before_any_further_correction",
    }


def _build_ladder_v6() -> dict[str, Any]:
    ladder = _load_json(STEP47_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47C_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47CClassificationLadderV6"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47c_extension"
    out["classes"] = classes
    out["step47c_extension_rule"] = "classes_capture_body_coupled_same_area_correction_without_promotion"
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step47c_classification_ladder_v6.json", _build_ladder_v6())
    lines = [
        "# P30 Step 47C - Body-Coupling Geometry Correction",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Rows",
        "",
        "| load | score mean | peak mean | body mean | gate pass | strong score | classes |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for load_id, item in summary["row_expression_metrics"].items():
        classes = ", ".join(summary["transition_classification"][load_id]["assigned_classes"])
        lines.append(
            f"| {load_id} | {_fmt(item['score_summary']['mean'])} | "
            f"{_fmt(item['peak_lineage_summary']['mean'])} | {_fmt(item['body_lineage_summary']['mean'])} | "
            f"{item['gate_pass_count']} / {item['row_count']} | {item['strong_score_count']} / {item['row_count']} | {classes} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 47C is a P30 geometry-correction diagnostic only.",
            "It does not promote identity, abundance, commitment, learning, collapse, or Appendix-C claims.",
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
    rows, setup = _write_rows(args, contract)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step47CBodyCouplingGeometryCorrectionManifest",
        "schema_version": "1.0.0",
        "purpose": "Run body-coupled same-area correction after Step 47 gate/score-only result.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "claim_boundary": {
            "step47c_correction_only": True,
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
