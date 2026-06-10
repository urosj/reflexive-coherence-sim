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

from p29_run_step7_replay_harness import _box_blur_3x3, _curvature_strength  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _classify_replay,
    _load_c0,
    _load_json,
    _load_mask,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _source_params,
    _stage_metrics,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import (  # noqa: E402
    DEFAULT_SOURCE_MANIFESTS,
    _dilate,
    _seed_from_manifest,
    _shift_no_overlap,
    _write_masks,
)


OUT_ROOT = ROOT / "outputs/p30/step22-carrier-compatible-stimulation-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step22_carrier_compatible_stimulation_validation_v1.json"


PROFILE_SPECS = [
    "uniform_region_load",
    "curvature_strength_weighted_load",
    "inverse_curvature_submask_uniform_load",
    "shuffled_curvature_submask_uniform_load",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 22 carrier-compatible stimulation validation panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--source-manifests", nargs="+", type=Path, default=DEFAULT_SOURCE_MANIFESTS)
    parser.add_argument("--placement", default="east")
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


def _rank_submask(source_c0: np.ndarray, pocket: np.ndarray, *, mode: str, seed: int) -> np.ndarray:
    strength = _box_blur_3x3(_curvature_strength(source_c0), iterations=2)
    coords = np.flatnonzero(pocket.ravel())
    if coords.size == 0:
        raise ValueError("cannot rank empty pocket")
    count = max(1, int(round(coords.size * 0.75)))
    values = strength.ravel()[coords]
    if mode == "inverse":
        ordered = coords[np.argsort(values, kind="mergesort")[:count]]
    elif mode == "shuffled":
        rng = np.random.default_rng(seed)
        shuffled_values = values.copy()
        rng.shuffle(shuffled_values)
        ordered = coords[np.argsort(shuffled_values, kind="mergesort")[-count:]]
    else:
        raise ValueError(f"unsupported submask mode {mode!r}")
    mask = np.zeros_like(pocket, dtype=bool).ravel()
    mask[ordered] = True
    return mask.reshape(pocket.shape)


def _profile_to_harness(profile: str, source_c0: np.ndarray, pocket: np.ndarray, seed: int) -> tuple[str, np.ndarray, str]:
    if profile in ("uniform_region_load", "curvature_strength_weighted_load"):
        return profile, pocket, "native_harness_profile"
    if profile == "inverse_curvature_submask_uniform_load":
        return "uniform_region_load", _rank_submask(source_c0, pocket, mode="inverse", seed=seed), "inverse_curvature_equal_area_submask"
    if profile == "shuffled_curvature_submask_uniform_load":
        return "uniform_region_load", _rank_submask(source_c0, pocket, mode="shuffled", seed=seed), "shuffled_curvature_equal_area_submask"
    raise ValueError(f"unsupported Step 22 profile {profile!r}")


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
        support = _shift_no_overlap(source_pocket, args.placement)
        c0 = np.maximum(source_c0, support.astype(np.float32) * np.float32(args.support_floor)).astype(np.float32)
        for profile in args.profiles:
            harness_profile, perturb_mask, profile_control = _profile_to_harness(profile, c0, source_pocket, seed)
            row_id = f"22_seed{seed}_{args.placement}_{_safe_label(profile)}"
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
                "schema_name": "P30Step22CarrierCompatibleInitField",
                "schema_version": "1.0.0",
                "row_id": row_id,
                "seed": seed,
                "placement": args.placement,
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
                "audit_scope": "carrier_compatible_stimulus_validation_not_p29_aftereffect_evidence",
            }
            sidecar_path = init_path.with_suffix(".json")
            sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            sidecar["sidecar_path"] = _rel(sidecar_path)
            row = {
                "row_id": row_id,
                "seed": seed,
                "placement": args.placement,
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


def _target_preserved(row: dict[str, Any]) -> bool:
    return float(row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan)) > 0.0


def _strict_preserved(row: dict[str, Any]) -> bool:
    deltas = row.get("replay_deltas", {})
    support = row.get("support_replay_deltas", {})
    target_delta = float(deltas.get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan))
    support_delta = float(support.get("p_at_s1_minus_p_at_s0_support_mean_final", np.nan))
    near_delta = float(deltas.get("p_at_s1_minus_p_at_s0_near_to_mask_ratio_final", np.nan))
    return target_delta > 0.0 and support_delta <= target_delta and near_delta <= 0.0


def _analyze_step22_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if row.get("status") != "pass":
        return {**row, "analysis_status": "unavailable"}
    harness_manifest_path = ROOT / row["harness_manifest"]
    if not harness_manifest_path.exists():
        return {**row, "analysis_status": "missing_harness_manifest"}
    harness_manifest = _load_json(harness_manifest_path)
    if not harness_manifest.get("runs"):
        return {**row, "analysis_status": "missing_harness_runs"}
    sidecar = _load_json(ROOT / row["init_sidecar"])
    with np.load(ROOT / sidecar["masks_npz"]) as z:
        pocket = np.asarray(z["pocket_mask"]).astype(bool)
        support = np.asarray(z["support_mask"]).astype(bool)
        support_near = np.asarray(z["support_near_mask"]).astype(bool)
    pocket_near = _dilate(pocket, 2) & ~pocket
    seed_run = harness_manifest["runs"][0]
    runs = seed_run["runs"]
    stage_results: dict[str, Any] = {}
    support_metrics: dict[str, Any] = {}
    for stage in ("P_at_S0", "P_at_S1"):
        stage_entry = runs.get(stage, {})
        field_dump = stage_entry.get("field_dump")
        if stage_entry.get("status") != "pass" or not field_dump:
            return {**row, "analysis_status": f"missing_{stage}_field_dump"}
        stage_results[stage] = _stage_metrics(ROOT / field_dump, pocket, pocket_near)
        support_metrics[stage] = _stage_metrics(ROOT / field_dump, support, support_near)
    deltas = {
        "p_at_s1_minus_p_at_s0_mask_mean_final": stage_results["P_at_S1"]["mask_mean_final"] - stage_results["P_at_S0"]["mask_mean_final"],
        "p_at_s1_minus_p_at_s0_mask_mean_delta": stage_results["P_at_S1"]["mask_mean_delta"] - stage_results["P_at_S0"]["mask_mean_delta"],
        "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": stage_results["P_at_S1"]["near_to_mask_ratio_final"] - stage_results["P_at_S0"]["near_to_mask_ratio_final"],
        "p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final": stage_results["P_at_S1"]["top1pct_mask_fraction_final"] - stage_results["P_at_S0"]["top1pct_mask_fraction_final"],
    }
    support_deltas = {
        "p_at_s1_minus_p_at_s0_support_mean_final": support_metrics["P_at_S1"]["mask_mean_final"] - support_metrics["P_at_S0"]["mask_mean_final"],
        "p_at_s1_minus_p_at_s0_support_near_ratio_final": support_metrics["P_at_S1"]["near_to_mask_ratio_final"] - support_metrics["P_at_S0"]["near_to_mask_ratio_final"],
        "p_at_s1_minus_p_at_s0_support_top1pct_fraction_final": support_metrics["P_at_S1"]["top1pct_mask_fraction_final"] - support_metrics["P_at_S0"]["top1pct_mask_fraction_final"],
    }
    pocket_delta = deltas["p_at_s1_minus_p_at_s0_mask_mean_final"]
    support_delta = support_deltas["p_at_s1_minus_p_at_s0_support_mean_final"]
    near_delta = deltas["p_at_s1_minus_p_at_s0_near_to_mask_ratio_final"]
    if pocket_delta > 0.0 and support_delta <= pocket_delta and near_delta <= 0.0:
        outcome = "replicated_target_preserving_candidate"
    elif pocket_delta > 0.0 and support_delta <= pocket_delta:
        outcome = "weak_target_preserving_candidate_near_not_improved"
    elif support_delta > max(pocket_delta, 0.0):
        outcome = "paired_support_takeover_or_competition"
    else:
        outcome = "paired_support_non_promoting"
    return {
        **row,
        "analysis_status": "emitted",
        "execution_authority": harness_manifest.get("execution_authority"),
        "state_replay_mode": harness_manifest.get("state_replay_mode"),
        "aftereffect_claims_emitted_by_harness": harness_manifest.get("aftereffect_claims_emitted"),
        "G_rung_evidence_emitted_by_harness": harness_manifest.get("G_rung_evidence_emitted"),
        "stage_metrics": stage_results,
        "replay_deltas": deltas,
        "support_stage_metrics": support_metrics,
        "support_replay_deltas": support_deltas,
        "paired_placement_outcome_class": outcome,
        "full_replay_outcome_class": _classify_replay(deltas),
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    by_profile: dict[str, dict[str, Any]] = {}
    for profile in sorted({str(row.get("profile_under_test")) for row in rows}):
        selected = [row for row in rows if row.get("profile_under_test") == profile]
        target_deltas = [
            float(row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan))
            for row in selected
        ]
        support_deltas = [
            float(row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final", np.nan))
            for row in selected
        ]
        by_profile[profile] = {
            "row_count": len(selected),
            "target_preserved_count": sum(1 for row in selected if _target_preserved(row)),
            "strict_preserved_count": sum(1 for row in selected if _strict_preserved(row)),
            "mean_target_delta": float(np.nanmean(target_deltas)),
            "mean_support_delta": float(np.nanmean(support_deltas)),
            "rows": [row["row_id"] for row in selected],
        }
    curvature = by_profile.get("curvature_strength_weighted_load", {})
    uniform = by_profile.get("uniform_region_load", {})
    inverse = by_profile.get("inverse_curvature_submask_uniform_load", {})
    shuffled = by_profile.get("shuffled_curvature_submask_uniform_load", {})
    if (
        curvature.get("target_preserved_count", 0) > uniform.get("target_preserved_count", 0)
        and curvature.get("target_preserved_count", 0) > inverse.get("target_preserved_count", 0)
        and curvature.get("target_preserved_count", 0) > shuffled.get("target_preserved_count", 0)
    ):
        verdict = "carrier_compatible_stimulation_supported_non_promoting"
    elif curvature.get("target_preserved_count", 0) > uniform.get("target_preserved_count", 0):
        verdict = "carrier_compatible_stimulation_partially_supported_non_promoting"
    else:
        verdict = "carrier_compatible_stimulation_not_supported"
    return {
        "schema_name": "P30Step22CarrierCompatibleStimulationValidation",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "why_step22_exists": (
            "Step 21 identified carrier-compatible stimulation as the current best "
            "explanation. Step 22 tests it directly with fixed support/mass and "
            "profile ablations before any active-null promotion attempt."
        ),
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "by_profile": by_profile,
        "claim_boundary": {
            "hypothesis_validation_only": True,
            "east_placement_only": True,
            "not_full_active_null_audit": True,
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
    (out_root / "p30_step22_carrier_compatible_stimulation_validation_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step22_carrier_compatible_stimulation_validation_summary.json"
    summary_md = out_root / "p30_step22_carrier_compatible_stimulation_validation_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 22 - Carrier-Compatible Stimulation Validation",
        "",
        "## Why This Step Exists",
        "",
        summary["why_step22_exists"],
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Summary",
        "",
        "| profile | rows | target preserved | strict preserved | mean target delta | mean support delta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {item['target_preserved_count']} | "
            f"{item['strict_preserved_count']} | {_fmt(item['mean_target_delta'])} | "
            f"{_fmt(item['mean_support_delta'])} |"
        )
    lines.extend(
        [
            "",
            "## Rows",
            "",
            "| row | seed | profile | class | target delta | support delta |",
            "|---|---:|---|---|---:|---:|",
        ]
    )
    for row in summary["rows"]:
        target_delta = row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final")
        support_delta = row.get("support_replay_deltas", {}).get("p_at_s1_minus_p_at_s0_support_mean_final")
        lines.append(
            f"| {row['row_id']} | {row['seed']} | {row.get('profile_under_test')} | "
            f"{row.get('paired_placement_outcome_class')} | {_fmt(target_delta)} | {_fmt(support_delta)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 22 is east-placement profile-ablation evidence only.",
            "It emits no P29 G-rung, candidate learning, or landscape-readiness claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step22_carrier_compatible_stimulation_validation_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_step22_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step22CarrierCompatibleStimulationValidationManifest",
        "schema_version": "1.0.0",
        "purpose": "Validate carrier-compatible stimulation with fixed support/mass profile ablations.",
        "claim_boundary": {
            "hypothesis_validation_only": True,
            "east_placement_only": True,
            "not_full_active_null_audit": True,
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
