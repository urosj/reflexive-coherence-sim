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

from p30_run_step1b_background_coherence import _region_mask  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import (  # noqa: E402
    ROOT,
    _classify_replay,
    _load_json,
    _rel,
    _repo_path,
    _run_row,
    _sha256,
    _stage_metrics,
    _write_c0,
)
from p30_run_step19_shifted_pocket_pair_replication import _dilate, _write_masks  # noqa: E402
from p30_run_step22_carrier_compatible_stimulation_validation import _profile_to_harness  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step26-e4-carrier-compatible-stimulus-check-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step26_e4_carrier_compatible_stimulus_check_v1.json"
STEP25_SUMMARY = ROOT / "experiments/configs/p30_step25_e4_slow_adaptive_operating_map_v1.json"
DEFAULT_LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"
ENVELOPE = "E4_p21e_adaptive_homeostat_i50_counterexample"
ALIAS = "cell_4_stable_withtransit"
TARGET_REGION = "east_organelle_pressure_baffle"
PROFILE_SPECS = [
    "uniform_region_load",
    "curvature_strength_weighted_load",
    "inverse_curvature_submask_uniform_load",
    "shuffled_curvature_submask_uniform_load",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 26 E4 carrier-compatible stimulus check.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--step25-summary", type=Path, default=STEP25_SUMMARY)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--background", type=float, default=None)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--pulse-fraction", type=float, default=0.025)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701, 2702, 2703])
    parser.add_argument("--profiles", nargs="+", default=PROFILE_SPECS)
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


def _safe_float_label(value: float) -> str:
    return f"{value:.3f}".rstrip("0").rstrip(".").replace(".", "p")


def _load_step25_background(args: argparse.Namespace) -> float:
    if args.background is not None:
        return float(args.background)
    summary = _load_json(_repo_path(args.step25_summary))
    setting_id = str(summary.get("recommended_step26_setting") or "")
    item = summary.get("by_setting", {}).get(setting_id, {})
    background = item.get("background")
    if not isinstance(background, (int, float)):
        raise ValueError("Step 25 summary does not expose a numeric recommended background")
    return float(background)


def _make_c0(mask: np.ndarray, background: float, ratio: float) -> np.ndarray:
    foreground_delta = float(background * ratio)
    c0 = np.full(mask.shape, np.float32(background), dtype=np.float32)
    c0[mask] = np.float32(background + foreground_delta)
    return np.clip(c0, 0.0, 1.0).astype(np.float32, copy=False)


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    out_root = _repo_path(args.out_root)
    background = _load_step25_background(args)
    landscape_path = _repo_path(args.landscape)
    target_mask, primitive_meta = _region_mask(
        landscape_path=landscape_path,
        region_id=args.target_region,
        ny=512,
        nx=512,
    )
    c0_template = _make_c0(target_mask, background, args.ratio)
    full_mask_mass = float(np.sum(c0_template[target_mask]))
    fixed_pulse_mass = full_mask_mass * float(args.pulse_fraction)
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    for seed in args.seeds:
        for profile in args.profiles:
            harness_profile, perturb_mask, profile_control = _profile_to_harness(profile, c0_template, target_mask, seed)
            row_id = f"26_seed{seed}_e4_bg{_safe_float_label(background)}_{_safe_label(profile)}"
            init_path = out_root / row_id / "init" / "init_field.npz"
            masks_path = out_root / row_id / "init" / "masks.npz"
            init_sha = _write_c0(init_path, c0_template)
            masks_sha = _write_masks(
                masks_path,
                pocket_mask=target_mask,
                perturb_mask=perturb_mask,
                support_mask=target_mask,
                support_near_mask=_dilate(target_mask, 2) & ~target_mask,
            )
            sidecar = {
                "schema_name": "P30Step26E4CarrierCompatibleInitField",
                "schema_version": "1.0.0",
                "row_id": row_id,
                "seed": int(seed),
                "background": float(background),
                "ratio": float(args.ratio),
                "foreground_delta": float(background * args.ratio),
                "profile_under_test": profile,
                "harness_pulse_profile": harness_profile,
                "profile_control": profile_control,
                "target_region": args.target_region,
                "primitive": primitive_meta,
                "fixed_pulse_mass": float(fixed_pulse_mass),
                "pulse_fraction": float(args.pulse_fraction),
                "init_field_npz": _rel(init_path),
                "init_field_sha256": init_sha,
                "masks_npz": _rel(masks_path),
                "masks_sha256": masks_sha,
                "target_cells": int(target_mask.sum()),
                "perturb_cells": int(perturb_mask.sum()),
                "target_initial_mass": full_mask_mass,
                "C0_min": float(c0_template.min()),
                "C0_max": float(c0_template.max()),
                "C0_mean": float(c0_template.mean()),
                "C0_sum": float(c0_template.sum()),
                "audit_scope": "e4_design_regime_carrier_stimulus_check_not_p29_aftereffect_evidence",
            }
            sidecar_path = init_path.with_suffix(".json")
            sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            sidecar["sidecar_path"] = _rel(sidecar_path)
            row = {
                "row_id": row_id,
                "seed": int(seed),
                "alias": ALIAS,
                "envelope": ENVELOPE,
                "envelope_regime": "adaptive_slow_design",
                "initial_state_role": "E4_design_substrate",
                "target_region": args.target_region,
                "background": float(background),
                "ratio": float(args.ratio),
                "profile_under_test": profile,
                "profile_control": profile_control,
                "harness_pulse_profile": harness_profile,
                "pulse_profile": harness_profile,
                "pulse_fraction": float(args.pulse_fraction),
                "fixed_pulse_mass": float(fixed_pulse_mass),
                "perturb_mask_npz": _rel(masks_path),
                "perturb_mask_key": "perturb_mask",
                "init_field": _rel(init_path),
                "init_sidecar": sidecar["sidecar_path"],
            }
            rows.append(row)
            sidecars[row_id] = sidecar
    return rows, sidecars


def _target_preserved(row: dict[str, Any]) -> bool:
    return float(row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan)) > 0.0


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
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
        target = np.asarray(z["pocket_mask"]).astype(bool)
    near = _dilate(target, 2) & ~target
    runs = harness_manifest["runs"][0]["runs"]
    stage_results: dict[str, Any] = {}
    for stage in ("P_at_S0", "P_at_S1"):
        stage_entry = runs.get(stage, {})
        field_dump = stage_entry.get("field_dump")
        if stage_entry.get("status") != "pass" or not field_dump:
            return {**row, "analysis_status": f"missing_{stage}_field_dump"}
        stage_results[stage] = _stage_metrics(ROOT / field_dump, target, near)
    deltas = {
        "p_at_s1_minus_p_at_s0_mask_mean_final": stage_results["P_at_S1"]["mask_mean_final"] - stage_results["P_at_S0"]["mask_mean_final"],
        "p_at_s1_minus_p_at_s0_mask_mean_delta": stage_results["P_at_S1"]["mask_mean_delta"] - stage_results["P_at_S0"]["mask_mean_delta"],
        "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": stage_results["P_at_S1"]["near_to_mask_ratio_final"] - stage_results["P_at_S0"]["near_to_mask_ratio_final"],
        "p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final": stage_results["P_at_S1"]["top1pct_mask_fraction_final"] - stage_results["P_at_S0"]["top1pct_mask_fraction_final"],
    }
    target_delta = deltas["p_at_s1_minus_p_at_s0_mask_mean_final"]
    near_delta = deltas["p_at_s1_minus_p_at_s0_near_to_mask_ratio_final"]
    if target_delta > 0.0 and near_delta <= 0.0:
        outcome = "target_preserving_near_improved"
    elif target_delta > 0.0:
        outcome = "target_preserving_near_not_improved"
    else:
        outcome = "non_promoting"
    return {
        **row,
        "analysis_status": "emitted",
        "execution_authority": harness_manifest.get("execution_authority"),
        "state_replay_mode": harness_manifest.get("state_replay_mode"),
        "aftereffect_claims_emitted_by_harness": harness_manifest.get("aftereffect_claims_emitted"),
        "G_rung_evidence_emitted_by_harness": harness_manifest.get("G_rung_evidence_emitted"),
        "stage_metrics": stage_results,
        "replay_deltas": deltas,
        "outcome_class": outcome,
        "full_replay_outcome_class": _classify_replay(deltas),
    }


def _profile_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    target_deltas = [
        float(row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_mask_mean_final", np.nan))
        for row in rows
    ]
    near_deltas = [
        float(row.get("replay_deltas", {}).get("p_at_s1_minus_p_at_s0_near_to_mask_ratio_final", np.nan))
        for row in rows
    ]
    return {
        "row_count": len(rows),
        "target_preserved_count": sum(1 for row in rows if _target_preserved(row)),
        "near_improved_count": sum(1 for value in near_deltas if np.isfinite(value) and value <= 0.0),
        "mean_target_delta": float(np.nanmean(target_deltas)),
        "min_target_delta": float(np.nanmin(target_deltas)),
        "mean_near_delta": float(np.nanmean(near_deltas)),
        "rows": [row["row_id"] for row in rows],
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    by_profile = {
        profile: _profile_summary([row for row in rows if row.get("profile_under_test") == profile])
        for profile in sorted({str(row.get("profile_under_test")) for row in rows})
    }
    curvature = by_profile.get("curvature_strength_weighted_load", {})
    uniform = by_profile.get("uniform_region_load", {})
    inverse = by_profile.get("inverse_curvature_submask_uniform_load", {})
    shuffled = by_profile.get("shuffled_curvature_submask_uniform_load", {})
    cur_count = int(curvature.get("target_preserved_count", 0))
    if (
        cur_count == int(curvature.get("row_count", -1))
        and cur_count > int(uniform.get("target_preserved_count", 0))
        and cur_count > int(inverse.get("target_preserved_count", 0))
        and cur_count > int(shuffled.get("target_preserved_count", 0))
    ):
        verdict = "e4_carrier_compatible_stimulation_supported_non_promoting"
    elif cur_count > int(uniform.get("target_preserved_count", 0)):
        verdict = "e4_carrier_compatible_stimulation_partially_supported_non_promoting"
    elif cur_count > 0:
        verdict = "e4_carrier_compatible_stimulation_mixed_non_promoting"
    else:
        verdict = "e4_carrier_compatible_stimulation_not_supported"
    return {
        "schema_name": "P30Step26E4CarrierCompatibleStimulusCheck",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "by_profile": by_profile,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "design_regime_probe_only": True,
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
    (out_root / "p30_step26_e4_carrier_compatible_stimulus_check_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step26_e4_carrier_compatible_stimulus_check_summary.json"
    summary_md = out_root / "p30_step26_e4_carrier_compatible_stimulus_check_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 26 - E4 Carrier-Compatible Stimulus Check",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Profile Summary",
        "",
        "| profile | rows | target preserved | near improved | mean target delta | min target delta | mean near delta |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {item['target_preserved_count']} | "
            f"{item['near_improved_count']} | {_fmt(item['mean_target_delta'])} | "
            f"{_fmt(item['min_target_delta'])} | {_fmt(item['mean_near_delta'])} |"
        )
    lines.extend(
        [
            "",
            "## Rows",
            "",
            "| row | seed | profile | class | target delta | near delta |",
            "|---|---:|---|---|---:|---:|",
        ]
    )
    for row in summary["rows"]:
        deltas = row.get("replay_deltas", {})
        lines.append(
            f"| {row['row_id']} | {row['seed']} | {row.get('profile_under_test')} | "
            f"{row.get('outcome_class')} | {_fmt(deltas.get('p_at_s1_minus_p_at_s0_mask_mean_final'))} | "
            f"{_fmt(deltas.get('p_at_s1_minus_p_at_s0_near_to_mask_ratio_final'))} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 26 is an E4 design-regime carrier-stimulus probe only.",
            "It emits no P29 G-rung, candidate learning, or landscape-readiness claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step26_e4_carrier_compatible_stimulus_check_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step26E4CarrierCompatibleStimulusCheckManifest",
        "schema_version": "1.0.0",
        "purpose": "Test carrier-compatible profiles under E4 slow-adaptive design regime substrate.",
        "envelope": ENVELOPE,
        "envelope_regime": "adaptive_slow_design",
        "runs": [],
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "design_regime_probe_only": True,
            "not_full_active_null_audit": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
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
    if not args.dry_run:
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        _write_summary(out_root, _summary_from_rows(analyzed, manifest_path))
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
