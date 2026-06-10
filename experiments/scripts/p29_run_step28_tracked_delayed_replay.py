#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"

if str(ROOT / "experiments/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments/scripts"))

from p29_analyze_step9_g3_g4_region_gates import (  # noqa: E402
    C_KEY,
    _area_comparability,
    _control_candidates,
    _load_series,
    _load_json,
    _masks,
    _overlap_fraction,
    _region_rows,
    _repo_path,
    _shifted_local_null,
)
from p29_build_step24_fingerprint_continuation_masks import (  # noqa: E402
    _geometry_affinity,
    _load_npz_array,
    _top_k,
    _weighted_fingerprint,
)
from p29_run_step7_replay_harness import CHECKPOINT_AUTHORITY, _rel, _sha256  # noqa: E402


OUT_ROOT = ROOT / "outputs/p29/step28-tracked-best-match-delayed-replay-v1"
CONTROL_POLICY = ROOT / "experiments/configs/p29_step5_control_policy_v1.json"
S0_STATE = ROOT / "outputs/p26/p26h-stage-a-fields-512/cell_4_stable_withtransit/init_field.npz"
LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"
TARGET_REGION = "east_organelle_pressure_baffle"
AREA = 113
FIXED_PULSE_MASS = 38.64005737304688

DELAYED_STATES = {
    2701: ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1/seed2701/delay600_recovery/native_c_checkpoints/v22-v22-seed-2701-nx-512-ny-512-steps-600/p29c-native-C-v22-v22-seed-2701-nx-512-ny-512-steps-600-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2701-step600-S1-eeb66041.npz",
    2702: ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1/seed2702/delay600_recovery/native_c_checkpoints/v22-v22-seed-2702-nx-512-ny-512-steps-600/p29c-native-C-v22-v22-seed-2702-nx-512-ny-512-steps-600-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2702-step600-S1-eeb66041.npz",
    2703: ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1/seed2703/delay600_recovery/native_c_checkpoints/v22-v22-seed-2703-nx-512-ny-512-steps-600/p29c-native-C-v22-v22-seed-2703-nx-512-ny-512-steps-600-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2703-step600-S1-eeb66041.npz",
}

IMMEDIATE_SUMMARIES = {
    2701: ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/pressure_fingerprint_geometry_times_laterC/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
    2702: ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/pressure_fingerprint_geometry_times_laterC/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
    2703: ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/pressure_fingerprint_geometry_times_laterC/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P29 Step 28 tracked best-match delayed replay.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701, 2702, 2703])
    parser.add_argument("--selectors", nargs="+", default=["geometry_times_C_best", "high_C_best"])
    parser.add_argument("--replay-steps", type=int, default=600)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--fixed-pulse-mass", type=float, default=FIXED_PULSE_MASS)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _load_c(path: Path) -> np.ndarray:
    return _load_npz_array(path, "C0").astype(np.float64)


def _candidate_region_ids(control_policy: dict[str, Any]) -> list[str]:
    out = []
    for candidate in _control_candidates(control_policy, TARGET_REGION):
        rid = str(candidate["region_id"])
        if rid not in out:
            out.append(rid)
    return out


def _scaled_c(c: np.ndarray, region: np.ndarray) -> np.ndarray:
    nonnegative = np.clip(c, 0.0, None)
    max_region = float(np.max(nonnegative[region])) if np.any(region) else 0.0
    if max_region <= 0.0:
        return nonnegative
    return nonnegative / max_region


def _tracked_mask(selector: str, c: np.ndarray, region: np.ndarray, affinity: np.ndarray) -> np.ndarray:
    if selector == "geometry_only_best":
        return _top_k(affinity, region, AREA)
    if selector == "geometry_times_C_best":
        return _top_k(affinity * _scaled_c(c, region), region, AREA)
    if selector == "high_C_best":
        return _top_k(np.clip(c, 0.0, None), region, AREA)
    raise ValueError(f"unsupported selector {selector!r}")


def _mask_meta(mask: np.ndarray, c: np.ndarray, region: np.ndarray, affinity: np.ndarray) -> dict[str, Any]:
    mass = float(np.sum(c[mask]))
    region_mass = float(np.sum(c[region]))
    return {
        "area": int(np.sum(mask)),
        "region_area": int(np.sum(region)),
        "mass": mass,
        "region_mass": region_mass,
        "mass_fraction_of_region": float(mass / max(region_mass, 1e-12)),
        "mean_C": float(np.mean(c[mask])) if np.any(mask) else 0.0,
        "fingerprint_affinity_mean": float(np.mean(affinity[mask])) if np.any(mask) else 0.0,
    }


def _save_mask(path: Path, mask: np.ndarray, metadata: dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, mask=mask.astype(np.uint8))
    path.with_suffix(".json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return _rel(path)


def _build_masks(seed: int, selector: str, out_root: Path, control_policy: dict[str, Any]) -> dict[str, Any]:
    c0 = _load_c(S0_STATE)
    delayed = _load_c(DELAYED_STATES[seed])
    region_ids = {TARGET_REGION, *_candidate_region_ids(control_policy)}
    masks = _masks(LANDSCAPE, ny=c0.shape[0], nx=c0.shape[1], region_ids=region_ids)
    target_region = masks[TARGET_REGION]
    fp = _weighted_fingerprint(c0, target_region, regularization=1e-5)
    affinity = _geometry_affinity(c0.shape, fp)

    mask_dir = out_root / f"seed{seed}" / selector / "masks"
    tracked: dict[str, dict[str, Any]] = {}
    for region_id in [TARGET_REGION, *_candidate_region_ids(control_policy)]:
        if region_id not in masks or int(np.sum(masks[region_id])) < AREA:
            continue
        mask = _tracked_mask(selector, delayed, masks[region_id], affinity)
        meta = {
            "seed": seed,
            "selector": selector,
            "region_id": region_id,
            "source_state": "S3_delay600",
            "source_npz": _rel(DELAYED_STATES[seed]),
            "area": AREA,
            "metrics": _mask_meta(mask, delayed, masks[region_id], affinity),
        }
        npz_path = mask_dir / f"{region_id}__{selector}__seed{seed}.npz"
        tracked[region_id] = {
            "mask_npz": _save_mask(npz_path, mask, meta),
            "mask_json": _rel(npz_path.with_suffix(".json")),
            "metadata": meta,
        }
    if TARGET_REGION not in tracked:
        raise RuntimeError(f"failed to build target tracked mask for seed {seed} selector {selector}")
    return tracked


def _run_replay(seed: int, selector: str, tracked_masks: dict[str, Any], *, out_root: Path, cuda_device: str, args: argparse.Namespace) -> dict[str, Any]:
    row_root = out_root / f"seed{seed}" / selector / "tracked_delay600_replay"
    cmd = [
        str(PYTHON),
        str(ROOT / "experiments/scripts/p29_run_step7_replay_harness.py"),
        "--out-root",
        str(row_root),
        "--alias",
        "cell_4_stable_withtransit",
        "--initial-field-override",
        str(DELAYED_STATES[seed]),
        "--initial-state-role",
        "S3_delay600_tracked_best_match",
        "--target-region",
        TARGET_REGION,
        "--perturb-mask-npz",
        str(_repo_path(tracked_masks[TARGET_REGION]["mask_npz"])),
        "--perturb-mask-key",
        "mask",
        "--pulse-profile",
        "curvature_strength_weighted_load",
        "--fixed-pulse-mass",
        str(args.fixed_pulse_mass),
        "--seeds",
        str(seed),
        "--headless-steps",
        str(args.replay_steps),
        "--field-interval",
        str(args.field_interval),
        "--field-downsample",
        str(args.field_downsample),
        "--cuda-devices",
        str(cuda_device),
    ]
    if args.execute:
        cmd.append("--execute")
    row = {
        "seed": seed,
        "selector": selector,
        "row_root": _rel(row_root),
        "cuda_device": cuda_device,
        "command": cmd,
        "status": "pending" if args.execute else "dry_run",
    }
    if not args.execute:
        return row
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    row.update(
        {
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
            "status": "pass" if proc.returncode == 0 else "fail",
            "manifest": _rel(row_root / "p29_step7_replay_harness_manifest_v1.json"),
        }
    )
    return row


def _field_paths(row_root: Path) -> tuple[Path, Path]:
    manifest = _load_json(row_root / "p29_step7_replay_harness_manifest_v1.json")
    run = manifest["runs"][0]
    return _repo_path(run["runs"]["P_at_S0"]["field_dump"]), _repo_path(run["runs"]["P_at_S1"]["field_dump"])


def _downsample_mask_any(mask: np.ndarray, target_shape: tuple[int, int]) -> np.ndarray:
    if mask.shape == target_shape:
        return mask.astype(bool)
    if mask.shape[0] % target_shape[0] != 0 or mask.shape[1] % target_shape[1] != 0:
        raise ValueError(f"cannot downsample mask shape {mask.shape} to field shape {target_shape}")
    fy = mask.shape[0] // target_shape[0]
    fx = mask.shape[1] // target_shape[1]
    return mask.reshape(target_shape[0], fy, target_shape[1], fx).any(axis=(1, 3))


def _extract_immediate(seed: int) -> float | None:
    path = IMMEDIATE_SUMMARIES.get(seed)
    if path is None or not path.exists():
        return None
    payload = _load_json(path)
    for row in payload.get("rows", []):
        if row.get("target_region") == TARGET_REGION:
            value = row.get("target_minus_max_active_null_C_response_delta")
            return None if value is None else float(value)
    return None


def _analyze_row(seed: int, selector: str, tracked_masks: dict[str, Any], row_root: Path, control_policy: dict[str, Any]) -> dict[str, Any]:
    field_a, field_b = _field_paths(row_root)
    c_values, _steps = _load_series(field_a, C_KEY)
    if c_values.ndim != 3:
        raise ValueError(f"{field_a} {C_KEY} must be rank 3")
    field_shape = (int(c_values.shape[1]), int(c_values.shape[2]))
    masks: dict[str, np.ndarray] = {}
    for region_id, item in tracked_masks.items():
        native_mask = _load_npz_array(_repo_path(item["mask_npz"]), "mask").astype(bool)
        masks[region_id] = _downsample_mask_any(native_mask, field_shape)
    rows = _region_rows(field_a=field_a, field_b=field_b, masks=masks)
    target_mask = masks[TARGET_REGION]
    target = rows[TARGET_REGION]

    shifted_mask, shifted_meta = _shifted_local_null(target_mask)
    shifted_row = None
    if np.any(shifted_mask):
        shifted_row = _region_rows(field_a=field_a, field_b=field_b, masks={"__shifted_local_null__": shifted_mask})[
            "__shifted_local_null__"
        ]
    shifted_delta = None if shifted_row is None else float(target["C_response_delta"] - shifted_row["C_response_delta"])

    active_results = []
    for candidate in _control_candidates(control_policy, TARGET_REGION):
        rid = str(candidate["region_id"])
        if rid not in masks or rid not in rows:
            active_results.append({
                "active_null_region_id": rid,
                "eligibility_status": "unavailable_missing_tracked_mask_or_row",
                "failed_gate_id": candidate.get("failed_gate_id"),
            })
            continue
        active = rows[rid]
        area_ratio = active["mask_area"] / max(float(target["mask_area"]), 1.0)
        flux_ratio = active["flux_weight"] / max(float(target["flux_weight"]), 1e-12)
        overlap = _overlap_fraction(masks[rid], target_mask)
        comparability = _area_comparability(area_ratio)
        eligible = (
            overlap <= 0.01
            and comparability != "failed"
            and bool(candidate.get("failed_geometry_or_target_gate_required"))
            and flux_ratio >= 0.10
        )
        target_minus_null = float(target["C_response_delta"] - active["C_response_delta"])
        active_results.append({
            "active_null_region_id": rid,
            "priority": candidate.get("priority"),
            "eligibility_status": "eligible" if eligible else "ineligible",
            "activity_pass": bool(flux_ratio >= 0.10),
            "flux_weight_ratio": flux_ratio,
            "target_overlap_fraction": overlap,
            "area_ratio": area_ratio,
            "area_comparability": comparability,
            "failed_geometry_or_target_gate": bool(candidate.get("failed_geometry_or_target_gate_required")),
            "failed_gate_id": candidate.get("failed_gate_id"),
            "target_C_response_delta": target["C_response_delta"],
            "active_null_C_response_delta": active["C_response_delta"],
            "target_minus_active_null_C_response_delta": target_minus_null,
            "candidate_margin_pass_005": bool(target_minus_null >= 0.05 and eligible),
            "strong_margin_pass_015": bool(target_minus_null >= 0.15 and eligible),
        })
    eligible_active = [item for item in active_results if item.get("eligibility_status") == "eligible"]
    max_active = max((item["active_null_C_response_delta"] for item in eligible_active), default=None)
    margin = None if max_active is None else float(target["C_response_delta"] - max_active)
    g3_status = (
        "unavailable_missing_shifted_null"
        if shifted_delta is None
        else "emitted"
        if shifted_delta >= 0.05
        else "failed_margin"
    )
    g4_status = (
        "unavailable_no_eligible_active_null"
        if max_active is None
        else "emitted"
        if margin is not None and margin >= 0.05 and g3_status == "emitted"
        else "active_null_margin_pass_G3_failed"
        if margin is not None and margin >= 0.05
        else "failed_margin"
    )
    return {
        "seed": seed,
        "selector": selector,
        "target_region": TARGET_REGION,
        "target_metrics": target,
        "tracked_masks": tracked_masks,
        "shifted_local_null": {
            "metadata": shifted_meta,
            "metrics": shifted_row,
            "target_minus_shifted_C_response_delta": shifted_delta,
            "G3_gate_status": g3_status,
        },
        "active_nulls": active_results,
        "target_minus_max_active_null_C_response_delta": margin,
        "G4_gate_status": g4_status,
        "immediate_geometry_times_C_margin": _extract_immediate(seed),
        "delayed_tracked_minus_immediate_geometry_times_C_margin": None
        if _extract_immediate(seed) is None or margin is None
        else margin - float(_extract_immediate(seed)),
    }


def _write_summary(out_root: Path, manifest: dict[str, Any]) -> None:
    rows = manifest.get("analysis_rows", [])
    emitted = [row for row in rows if row.get("G4_gate_status") == "emitted"]
    active_margin_pass = [
        row
        for row in rows
        if row.get("G4_gate_status") in {"emitted", "active_null_margin_pass_G3_failed"}
    ]
    margins = [float(row["target_minus_max_active_null_C_response_delta"]) for row in rows if row.get("target_minus_max_active_null_C_response_delta") is not None]
    by_selector = {}
    for selector in sorted({str(row["selector"]) for row in rows}):
        subset = [row for row in rows if row["selector"] == selector]
        selector_margins = [
            float(row["target_minus_max_active_null_C_response_delta"])
            for row in subset
            if row.get("target_minus_max_active_null_C_response_delta") is not None
        ]
        by_selector[selector] = {
            "row_count": len(subset),
            "G4_emitted_count": sum(1 for row in subset if row.get("G4_gate_status") == "emitted"),
            "active_null_margin_pass_count": sum(
                1
                for row in subset
                if row.get("G4_gate_status") in {"emitted", "active_null_margin_pass_G3_failed"}
            ),
            "tracked_margin_min": min(selector_margins, default=None),
            "tracked_margin_mean": sum(selector_margins) / len(selector_margins) if selector_margins else None,
        }
    verdict = (
        "tracked_delayed_G4_survives_all_rows_non_promoting"
        if rows and len(emitted) == len(rows)
        else "tracked_delayed_active_null_signal_with_shifted_null_conflict_non_promoting"
        if active_margin_pass
        else "tracked_delayed_G4_mixed_or_failed_non_promoting"
        if emitted
        else "tracked_delayed_G4_not_recovered"
    )
    summary = {
        "schema_name": "P29Step28TrackedBestMatchDelayedReplaySummary",
        "schema_version": "1.0.0",
        "step": "29A_step28",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "aggregate": {
            "row_count": len(rows),
            "G4_emitted_count": len(emitted),
            "active_null_margin_pass_count": len(active_margin_pass),
            "tracked_margin_min": min(margins, default=None),
            "tracked_margin_mean": sum(margins) / len(margins) if margins else None,
            "by_selector": by_selector,
        },
        "manifest_ref": _rel(out_root / "p29_step28_tracked_delayed_replay_manifest_v1.json"),
        "rows": rows,
        "claim_boundary": {
            "same_object_persistence_claim_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "G5_persistence_claim_emitted": False,
            "G6_functional_retuning_claim_emitted": False,
            "replay_authority": CHECKPOINT_AUTHORITY,
            "interpretation": "Tracked delayed G4 tests recoverability of compatible structures after delay, not same-object persistence.",
        },
    }
    summary_path = out_root / "p29_step28_tracked_delayed_replay_summary_v1.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md = [
        "# P29 Step 28 - Tracked Best-Match Delayed Replay",
        "",
        "Verdict:",
        "",
        "```text",
        verdict,
        "```",
        "",
        "Aggregate:",
        "",
        "```text",
        f"rows: {summary['aggregate']['row_count']}",
        f"G4 emitted: {summary['aggregate']['G4_emitted_count']}",
        f"active-null margin pass: {summary['aggregate']['active_null_margin_pass_count']}",
        f"tracked margin min: {summary['aggregate']['tracked_margin_min']}",
        f"tracked margin mean: {summary['aggregate']['tracked_margin_mean']}",
        "```",
        "",
        "Selector split:",
        "",
    ]
    for selector, stats in by_selector.items():
        md.extend(
            [
                "```text",
                f"{selector}:",
                f"  rows {stats['row_count']}",
                f"  G4 emitted {stats['G4_emitted_count']}",
                f"  active-null margin pass {stats['active_null_margin_pass_count']}",
                f"  tracked margin min {stats['tracked_margin_min']}",
                f"  tracked margin mean {stats['tracked_margin_mean']}",
                "```",
                "",
            ]
        )
    md.extend(["Rows:", ""])
    for row in rows:
        md.extend(
            [
                "```text",
                f"seed {row['seed']} / {row['selector']}:",
                f"  G3 {row['shifted_local_null']['G3_gate_status']}",
                f"  G4 {row['G4_gate_status']}",
                f"  target C response {row['target_metrics']['C_response_delta']}",
                f"  tracked target-minus-max-active-null {row['target_minus_max_active_null_C_response_delta']}",
                f"  delayed-minus-immediate geometry_times_C margin {row['delayed_tracked_minus_immediate_geometry_times_C_margin']}",
                "```",
                "",
            ]
        )
    md.extend(
        [
            "Boundary:",
            "",
            "```text",
            "This is a tracked delayed replay probe. It recovers an active-null margin signal for compatible delayed structures, but shifted/local-null conflict blocks full G3/G4 promotion. It does not emit same-object persistence, G5/G6, cognitive learning, semantic memory, or mechanism closure.",
            "```",
            "",
        ]
    )
    (out_root / "p29_step28_tracked_delayed_replay_summary_v1.md").write_text("\n".join(md), encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite and not args.analyze_only:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)
    control_policy = _load_json(CONTROL_POLICY)
    manifest_path = out_root / "p29_step28_tracked_delayed_replay_manifest_v1.json"

    if args.analyze_only:
        if not manifest_path.exists():
            raise FileNotFoundError(f"cannot analyze-only without manifest: {manifest_path}")
        manifest = _load_json(manifest_path)
        replays = manifest.get("replays", [])
        if any(item.get("status") != "pass" for item in replays):
            raise RuntimeError("cannot analyze-only: at least one replay did not pass")
        analysis_rows = []
        for replay in sorted(replays, key=lambda item: (int(item["seed"]), str(item["selector"]))):
            analysis_rows.append(
                _analyze_row(
                    int(replay["seed"]),
                    str(replay["selector"]),
                    manifest["tracked_masks"][f"{replay['seed']}::{replay['selector']}"],
                    _repo_path(replay["row_root"]),
                    control_policy,
                )
            )
        manifest["analysis_rows"] = analysis_rows
        manifest["status"] = "executed"
        _write_summary(out_root, manifest)
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[P29_STEP28] manifest={_rel(manifest_path)} status=analyzed")
        return 0

    manifest: dict[str, Any] = {
        "schema_name": "P29Step28TrackedBestMatchDelayedReplayManifest",
        "schema_version": "1.0.0",
        "step": "29A_step28",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "executed" if args.execute else "dry_run",
        "replay_authority": CHECKPOINT_AUTHORITY,
        "seeds": args.seeds,
        "selectors": args.selectors,
        "delayed_source_states": {str(seed): _rel(DELAYED_STATES[seed]) for seed in args.seeds},
        "freeze": {
            "simulation_v22_sha256": _sha256(ROOT / "simulations/active/simulation-v22-cuda.py"),
            "control_policy_sha256": _sha256(CONTROL_POLICY),
            "script_sha256": _sha256(Path(__file__)),
        },
        "tracked_masks": {},
        "replays": [],
        "analysis_rows": [],
    }
    for seed in args.seeds:
        if seed not in DELAYED_STATES:
            raise ValueError(f"no delayed state configured for seed {seed}")
        for selector in args.selectors:
            manifest["tracked_masks"][f"{seed}::{selector}"] = _build_masks(seed, selector, out_root, control_policy)
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    replay_jobs = []
    for seed in args.seeds:
        for selector in args.selectors:
            replay_jobs.append((seed, selector, manifest["tracked_masks"][f"{seed}::{selector}"]))

    replays = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(
                _run_replay,
                seed,
                selector,
                tracked_masks,
                out_root=out_root,
                cuda_device=args.cuda_devices[index % len(args.cuda_devices)],
                args=args,
            ): (seed, selector)
            for index, (seed, selector, tracked_masks) in enumerate(replay_jobs)
        }
        for future in as_completed(futures):
            replays.append(future.result())
            manifest["replays"] = sorted(replays, key=lambda item: (int(item["seed"]), str(item["selector"])))
            manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if args.execute and any(item.get("status") != "pass" for item in replays):
        manifest["status"] = "fail_replay"
        manifest["replays"] = sorted(replays, key=lambda item: (int(item["seed"]), str(item["selector"])))
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[P29_STEP28] manifest={_rel(manifest_path)} status=fail_replay")
        return 1

    if args.execute:
        analysis_rows = []
        for replay in sorted(replays, key=lambda item: (int(item["seed"]), str(item["selector"]))):
            analysis_rows.append(
                _analyze_row(
                    int(replay["seed"]),
                    str(replay["selector"]),
                    manifest["tracked_masks"][f"{replay['seed']}::{replay['selector']}"],
                    _repo_path(replay["row_root"]),
                    control_policy,
                )
            )
        manifest["analysis_rows"] = analysis_rows
        _write_summary(out_root, manifest)
    manifest["status"] = "executed" if args.execute else "dry_run"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[P29_STEP28] manifest={_rel(manifest_path)} status={manifest['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
