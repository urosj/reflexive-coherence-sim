#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _load_c0,
    _load_json,
    _load_mask,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _source_params,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import (  # noqa: E402
    DEFAULT_SOURCE_MANIFESTS,
    _dilate,
    _seed_from_manifest,
    _shift_no_overlap,
    _write_masks,
)
from p30_run_step22_carrier_compatible_stimulation_validation import (  # noqa: E402
    _analyze_step22_row,
    _profile_to_harness,
    _strict_preserved,
    _target_preserved,
)


OUT_ROOT = ROOT / "outputs/p30/step23-carrier-specificity-placement-null-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step23_carrier_specificity_placement_null_audit_v1.json"

PROFILE_SPECS = [
    "curvature_strength_weighted_load",
    "inverse_curvature_submask_uniform_load",
    "shuffled_curvature_submask_uniform_load",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 23 carrier-specificity placement/null audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--source-manifests", nargs="+", type=Path, default=DEFAULT_SOURCE_MANIFESTS)
    parser.add_argument("--placements", nargs="+", default=["east", "west", "north", "south"])
    parser.add_argument("--profiles", nargs="+", default=PROFILE_SPECS)
    parser.add_argument("--support-floor", type=float, default=0.25)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _safe_label(value: str) -> str:
    return value.replace(".", "p").replace("/", "_")


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    out_root = _repo_path(args.out_root)
    for source_manifest_path in args.source_manifests:
        source_manifest_ref = _repo_path(source_manifest_path)
        source_manifest = _load_json(source_manifest_ref)
        params = _source_params(source_manifest)
        seed = _seed_from_manifest(source_manifest)
        source_c0 = _load_c0(_repo_path(params["initial_field"]))
        source_pocket = _load_mask(_repo_path(params["perturb_mask_npz"]), params["perturb_mask_key"])
        if source_c0.shape != source_pocket.shape:
            raise ValueError(f"shape mismatch source={source_c0.shape} pocket={source_pocket.shape}")
        for placement in args.placements:
            support = _shift_no_overlap(source_pocket, placement)
            c0 = np.maximum(source_c0, support.astype(np.float32) * np.float32(args.support_floor)).astype(np.float32)
            for profile in args.profiles:
                harness_profile, perturb_mask, profile_control = _profile_to_harness(profile, c0, source_pocket, seed)
                row_id = f"23_seed{seed}_{placement}_{_safe_label(profile)}"
                init_path = out_root / row_id / "init" / "init_field.npz"
                masks_path = out_root / row_id / "init" / "masks.npz"
                init_sha = _write_c0(init_path, c0)
                masks_sha = _write_masks(
                    masks_path,
                    pocket_mask=source_pocket,
                    perturb_mask=perturb_mask,
                    support_mask=support,
                    support_near_mask=_dilate(support, 2) & ~support,
                )
                sidecar = {
                    "schema_name": "P30Step23CarrierSpecificityInitField",
                    "schema_version": "1.0.0",
                    "row_id": row_id,
                    "seed": seed,
                    "placement": placement,
                    "support_floor": float(args.support_floor),
                    "source_manifest": _rel(source_manifest_ref),
                    "source_initial_field": params["initial_field"],
                    "source_initial_field_sha256": _sha256(_repo_path(params["initial_field"])),
                    "profile_under_test": profile,
                    "harness_pulse_profile": harness_profile,
                    "profile_control": profile_control,
                    "init_field_npz": _rel(init_path),
                    "init_field_sha256": init_sha,
                    "masks_npz": _rel(masks_path),
                    "masks_sha256": masks_sha,
                    "pocket_cells": int(source_pocket.sum()),
                    "perturb_cells": int(perturb_mask.sum()),
                    "support_cells": int(support.sum()),
                    "support_pocket_overlap_cells": int(np.count_nonzero(support & source_pocket)),
                    "C0_min": float(c0.min()),
                    "C0_max": float(c0.max()),
                    "C0_mean": float(c0.mean()),
                    "C0_sum": float(c0.sum()),
                    "audit_scope": "carrier_specificity_placement_null_audit_not_p29_aftereffect_evidence",
                }
                sidecar_path = init_path.with_suffix(".json")
                sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                sidecar["sidecar_path"] = _rel(sidecar_path)
                row = {
                    "row_id": row_id,
                    "seed": seed,
                    "placement": placement,
                    "substrate": "shifted_pocket_pair_0p25",
                    "support_kind": "same_shape_shifted_pocket_pair",
                    "support_floor": float(args.support_floor),
                    "profile_under_test": profile,
                    "profile_control": profile_control,
                    "harness_pulse_profile": harness_profile,
                    "init_field": _rel(init_path),
                    "init_sidecar": sidecar["sidecar_path"],
                    **{
                        **params,
                        "pulse_profile": harness_profile,
                        "perturb_mask_npz": _rel(masks_path),
                        "perturb_mask_key": "perturb_mask",
                    },
                }
                rows.append(row)
                sidecars[row_id] = sidecar
    return rows, sidecars


def _target_delta(row: dict[str, Any]) -> float:
    return float(row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan))


def _profile_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    target_deltas = [_target_delta(row) for row in rows]
    support_deltas = [
        float(row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final", np.nan))
        for row in rows
    ]
    return {
        "row_count": len(rows),
        "target_preserved_count": sum(1 for row in rows if _target_preserved(row)),
        "strict_preserved_count": sum(1 for row in rows if _strict_preserved(row)),
        "mean_target_delta": float(np.nanmean(target_deltas)),
        "min_target_delta": float(np.nanmin(target_deltas)),
        "mean_support_delta": float(np.nanmean(support_deltas)),
        "rows": [row["row_id"] for row in rows],
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    by_profile: dict[str, Any] = {}
    by_placement: dict[str, Any] = {}
    by_seed: dict[str, Any] = {}
    for profile in sorted({str(row.get("profile_under_test")) for row in rows}):
        selected = [row for row in rows if row.get("profile_under_test") == profile]
        by_profile[profile] = _profile_summary(selected)
    for placement in sorted({str(row.get("placement")) for row in rows}):
        selected = [row for row in rows if row.get("placement") == placement]
        by_placement[placement] = {
            profile: _profile_summary([row for row in selected if row.get("profile_under_test") == profile])
            for profile in sorted({str(row.get("profile_under_test")) for row in selected})
        }
    for seed in sorted({int(row.get("seed")) for row in rows}):
        selected = [row for row in rows if int(row.get("seed")) == seed]
        by_seed[str(seed)] = {
            profile: _profile_summary([row for row in selected if row.get("profile_under_test") == profile])
            for profile in sorted({str(row.get("profile_under_test")) for row in selected})
        }
    curvature = by_profile.get("curvature_strength_weighted_load", {})
    inverse = by_profile.get("inverse_curvature_submask_uniform_load", {})
    shuffled = by_profile.get("shuffled_curvature_submask_uniform_load", {})
    curvature_count = int(curvature.get("target_preserved_count", 0))
    if (
        curvature_count == int(curvature.get("row_count", -1))
        and curvature_count > int(inverse.get("target_preserved_count", 0))
        and curvature_count > int(shuffled.get("target_preserved_count", 0))
        and float(curvature.get("min_target_delta", np.nan)) > 0.0
    ):
        verdict = "carrier_specificity_supported_across_tested_placements_non_promoting"
    elif (
        curvature_count > int(inverse.get("target_preserved_count", 0))
        and curvature_count > int(shuffled.get("target_preserved_count", 0))
    ):
        verdict = "carrier_specificity_partially_supported_placement_sensitive_non_promoting"
    elif curvature_count > 0:
        verdict = "carrier_specificity_mixed_null_competitive_non_promoting"
    else:
        verdict = "carrier_specificity_not_supported"
    return {
        "schema_name": "P30Step23CarrierSpecificityPlacementNullAudit",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "why_step23_exists": (
            "Step 22 supported carrier-compatible stimulation in an east-only profile ablation. "
            "Step 23 tests whether the curvature-weighted carrier signal survives across placements "
            "and against inverse/shuffled equal-area carrier controls."
        ),
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "by_profile": by_profile,
        "by_placement": by_placement,
        "by_seed": by_seed,
        "claim_boundary": {
            "carrier_specificity_audit_only": True,
            "not_full_active_null_audit": True,
            "equal_area_submask_controls_only": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write_manifest(out_root: Path, manifest: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step23_carrier_specificity_placement_null_audit_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step23_carrier_specificity_placement_null_audit_summary.json"
    summary_md = out_root / "p30_step23_carrier_specificity_placement_null_audit_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 23 - Carrier-Specificity Placement/Null Audit",
        "",
        "## Why This Step Exists",
        "",
        summary["why_step23_exists"],
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Summary",
        "",
        "| profile | rows | target preserved | strict preserved | mean target delta | min target delta | mean support delta |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {item['target_preserved_count']} | "
            f"{item['strict_preserved_count']} | {_fmt(item['mean_target_delta'])} | "
            f"{_fmt(item['min_target_delta'])} | {_fmt(item['mean_support_delta'])} |"
        )
    lines.extend(
        [
            "",
            "## Rows",
            "",
            "| row | seed | placement | profile | class | target delta | support delta |",
            "|---|---:|---|---|---|---:|---:|",
        ]
    )
    for row in summary["rows"]:
        target_delta = row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final")
        support_delta = row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final")
        lines.append(
            f"| {row['row_id']} | {row['seed']} | {row.get('placement')} | "
            f"{row.get('profile_under_test')} | {row.get('paired_placement_outcome_class')} | "
            f"{_fmt(target_delta)} | {_fmt(support_delta)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 23 is a carrier-specificity placement/null audit only.",
            "It uses equal-area inverse/shuffled submask controls, not a full active-null panel.",
            "It emits no P29 G-rung, candidate learning, or landscape-readiness claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step23_carrier_specificity_placement_null_audit_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_step22_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step23CarrierSpecificityPlacementNullAuditManifest",
        "schema_version": "1.0.0",
        "purpose": "Audit curvature-weighted carrier specificity across placements and equal-area null controls.",
        "claim_boundary": {
            "carrier_specificity_audit_only": True,
            "not_full_active_null_audit": True,
            "equal_area_submask_controls_only": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
        "runs": [],
    }
    _write_manifest(out_root, manifest)
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = [_run_row(row, sidecars[row["row_id"]], args, cuda) for row, cuda in assignments]
    else:
        iterator = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(_run_row, row, sidecars[row["row_id"]], args, cuda): row["row_id"]
                for row, cuda in assignments
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
                _write_manifest(out_root, manifest)
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    for result in iterator:
        results.append(result)
        print(f"[{result['status'].upper()}] {result['row_id']}")
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    _write_manifest(out_root, manifest)
    analyzed = [_analyze_step22_row(row, args) for row in manifest["runs"]]
    _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
