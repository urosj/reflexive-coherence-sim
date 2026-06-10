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

from p29_analyze_step9_g3_g4_region_gates import C_KEY, _control_candidates, _load_series  # noqa: E402
from p29_build_step24_fingerprint_continuation_masks import _load_npz_array, _top_k  # noqa: E402
from p29_build_step30_structured_aftereffect_target_search import (  # noqa: E402
    CONTROL_POLICY,
    DELAYED_STATES,
    NATIVE_AREA,
    OUT_ROOT as STEP30_OUT_ROOT,
    STEP28_MANIFEST,
    TARGET_REGION,
    _active_margin,
    _candidate_scores,
    _downsample_mean,
    _native_candidate_mask,
    _region_delta_from_arrays,
    _row_field_paths,
    _save_candidate,
)
from p29_run_step28_tracked_delayed_replay import (  # noqa: E402
    CHECKPOINT_AUTHORITY,
    FIXED_PULSE_MASS,
    _downsample_mask_any,
)
from p29_run_step7_replay_harness import _rel, _sha256  # noqa: E402


OUT_ROOT = ROOT / "outputs/p29/step31-structured-candidate-rerun-v1"
STEP30_SUMMARY = STEP30_OUT_ROOT / "p29_step30_structured_aftereffect_target_search_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P29 Step 31 structured candidate rerun.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701, 2702, 2703])
    parser.add_argument("--replay-selector", default="geometry_times_C_best")
    parser.add_argument("--candidate-selector", default="response_times_affinity")
    parser.add_argument("--replay-steps", type=int, default=600)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--fixed-pulse-mass", type=float, default=FIXED_PULSE_MASS)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads((Path(path) if Path(path).is_absolute() else ROOT / Path(path)).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _shift_no_wrap(mask: np.ndarray, *, dy: int, dx: int) -> np.ndarray:
    out = np.zeros_like(mask, dtype=bool)
    src_y0 = max(0, -dy)
    src_y1 = min(mask.shape[0], mask.shape[0] - dy)
    src_x0 = max(0, -dx)
    src_x1 = min(mask.shape[1], mask.shape[1] - dx)
    dst_y0 = src_y0 + dy
    dst_y1 = src_y1 + dy
    dst_x0 = src_x0 + dx
    dst_x1 = src_x1 + dx
    if src_y1 > src_y0 and src_x1 > src_x0:
        out[dst_y0:dst_y1, dst_x0:dst_x1] = mask[src_y0:src_y1, src_x0:src_x1]
    return out


def _shifted_candidates(mask: np.ndarray) -> list[tuple[np.ndarray, dict[str, Any]]]:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return []
    height = max(int(ys.max() - ys.min() + 1), 1)
    width = max(int(xs.max() - xs.min() + 1), 1)
    shifts = [
        (0, width),
        (0, -width),
        (height, 0),
        (-height, 0),
        (0, 2 * width),
        (0, -2 * width),
        (2 * height, 0),
        (-2 * height, 0),
        (height, width),
        (height, -width),
        (-height, width),
        (-height, -width),
        (2 * height, 2 * width),
        (2 * height, -2 * width),
        (-2 * height, 2 * width),
        (-2 * height, -2 * width),
    ]
    out = []
    target_area = float(np.sum(mask))
    for dy, dx in shifts:
        shifted = _shift_no_wrap(mask, dy=dy, dx=dx)
        area = float(np.sum(shifted))
        if area <= 0.0:
            continue
        overlap = float(np.sum(shifted & mask)) / max(area, 1.0)
        area_ratio = area / max(target_area, 1.0)
        if overlap <= 0.01 and area_ratio >= 0.5:
            out.append((shifted, {"dy": dy, "dx": dx, "area_ratio": area_ratio, "target_overlap_fraction": overlap}))
    return out


def _best_shifted_margin(c_a: np.ndarray, c_b: np.ndarray, target_delta: float, target_mask: np.ndarray) -> dict[str, Any]:
    candidates = []
    for shifted, meta in _shifted_candidates(target_mask):
        candidates.append((_region_delta_from_arrays(c_a, c_b, shifted), meta))
    if not candidates:
        return {"max_shifted_C_response_delta": None, "target_minus_max_shifted_C_response_delta": None, "candidate_count": 0}
    candidates.sort(key=lambda item: item[0], reverse=True)
    return {
        "max_shifted_C_response_delta": float(candidates[0][0]),
        "target_minus_max_shifted_C_response_delta": float(target_delta - candidates[0][0]),
        "max_shift_metadata": candidates[0][1],
        "candidate_count": len(candidates),
    }


def _step30_row(seed: int, replay_selector: str, candidate_selector: str) -> dict[str, Any]:
    summary = _load_json(STEP30_SUMMARY)
    for row in summary["rows"]:
        if (
            int(row["seed"]) == seed
            and str(row["replay_selector"]) == replay_selector
            and str(row["candidate_selector"]) == candidate_selector
        ):
            return row
    raise KeyError(f"missing Step 30 row seed={seed} replay={replay_selector} candidate={candidate_selector}")


def _step28_replay_row(seed: int, replay_selector: str) -> dict[str, Any]:
    manifest = _load_json(STEP28_MANIFEST)
    for replay in manifest.get("replays", []):
        if int(replay["seed"]) == seed and str(replay["selector"]) == replay_selector:
            return replay
    raise KeyError(f"missing Step 28 replay row seed={seed} selector={replay_selector}")


def _predeclared_masks(seed: int, replay_selector: str, candidate_selector: str, out_root: Path) -> dict[str, Any]:
    step30 = _step30_row(seed, replay_selector, candidate_selector)
    target_npz = _repo_path(step30["candidate_mask_refs"]["mask_npz"])
    step28_replay = _step28_replay_row(seed, replay_selector)
    field_a, field_b = _row_field_paths(_repo_path(step28_replay["row_root"]))
    c_a, _steps = _load_series(field_a, C_KEY)
    c_b, _steps_b = _load_series(field_b, C_KEY)
    response = np.mean(np.abs(c_b - c_a), axis=0) / (np.mean(np.abs(c_a), axis=0) + 1e-12)

    # Recreate the exact Step-30 score family used to predeclare active-null masks.
    delayed_native = _load_npz_array(DELAYED_STATES[seed], "C0").astype(np.float64)
    target_native = _load_npz_array(target_npz, "mask").astype(bool)
    delayed_c_ds = _downsample_mean(delayed_native, response.shape)
    # The Step-30 row persisted the target candidate; active masks are generated from
    # the same candidate score family restricted to each active-null region.
    from p29_build_step30_structured_aftereffect_target_search import (  # local import avoids extra public surface
        LANDSCAPE,
        S0_STATE,
        _masks,
        _weighted_fingerprint,
        _geometry_affinity,
        _scaled_c,
    )

    c0 = _load_npz_array(S0_STATE, "C0").astype(np.float64)
    control_policy = _load_json(CONTROL_POLICY)
    region_ids = {TARGET_REGION}
    for candidate in _control_candidates(control_policy, TARGET_REGION):
        region_ids.add(str(candidate["region_id"]))
    native_regions = _masks(LANDSCAPE, ny=c0.shape[0], nx=c0.shape[1], region_ids=region_ids)
    target_region_native = native_regions[TARGET_REGION]
    fingerprint = _weighted_fingerprint(c0, target_region_native, regularization=1e-5)
    affinity_native = _geometry_affinity(c0.shape, fingerprint)
    affinity_ds = _downsample_mean(affinity_native, response.shape)
    target_region_ds = _downsample_mask_any(target_region_native, response.shape)
    scores = _candidate_scores(response, delayed_c_ds, affinity_ds, target_region_ds)
    score = scores[candidate_selector]
    native_score = affinity_native * _scaled_c(delayed_native, target_region_native)

    active_refs = {}
    mask_dir = out_root / f"seed{seed}" / "predeclared_masks"
    for candidate in _control_candidates(control_policy, TARGET_REGION):
        rid = str(candidate["region_id"])
        if rid not in native_regions:
            continue
        region_ds = _downsample_mask_any(native_regions[rid], response.shape)
        if int(np.sum(region_ds)) < int(np.sum(_downsample_mask_any(target_native, response.shape))):
            continue
        active_ds = _top_k(score, region_ds, int(np.sum(_downsample_mask_any(target_native, response.shape))))
        active_native = _native_candidate_mask(active_ds, native_score)
        active_refs[rid] = _save_candidate(
            mask_dir / f"{rid}__{candidate_selector}.npz",
            active_ds,
            active_native,
            {
                "seed": seed,
                "region_id": rid,
                "candidate_selector": candidate_selector,
                "source": "step31_predeclared_active_null_mask_from_step30_score",
            },
        )
    return {
        "target": {"mask_npz": _rel(target_npz), "mask_json": _rel(target_npz.with_suffix(".json"))},
        "active_nulls": active_refs,
        "step30_row": step30,
    }


def _run_replay(seed: int, replay_selector: str, candidate_selector: str, masks: dict[str, Any], *, out_root: Path, cuda_device: str, args: argparse.Namespace) -> dict[str, Any]:
    row_root = out_root / f"seed{seed}" / f"{replay_selector}__{candidate_selector}_rerun"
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
        "S3_delay600_structured_candidate",
        "--target-region",
        TARGET_REGION,
        "--perturb-mask-npz",
        str(_repo_path(masks["target"]["mask_npz"])),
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
        "replay_selector": replay_selector,
        "candidate_selector": candidate_selector,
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


def _analyze(seed: int, replay: dict[str, Any], masks: dict[str, Any]) -> dict[str, Any]:
    field_a, field_b = _field_paths(_repo_path(replay["row_root"]))
    c_a, _steps = _load_series(field_a, C_KEY)
    c_b, _steps_b = _load_series(field_b, C_KEY)
    field_shape = (int(c_a.shape[1]), int(c_a.shape[2]))
    target_native = _load_npz_array(_repo_path(masks["target"]["mask_npz"]), "mask").astype(bool)
    target_mask = _downsample_mask_any(target_native, field_shape)
    target_delta = _region_delta_from_arrays(c_a, c_b, target_mask)
    shifted = _best_shifted_margin(c_a, c_b, target_delta, target_mask)
    active_rows = []
    for rid, ref in masks["active_nulls"].items():
        active_native = _load_npz_array(_repo_path(ref["mask_npz"]), "mask").astype(bool)
        active_mask = _downsample_mask_any(active_native, field_shape)
        active_delta = _region_delta_from_arrays(c_a, c_b, active_mask)
        active_rows.append({
            "active_null_region_id": rid,
            "C_response_delta": active_delta,
            "target_minus_active_null_C_response_delta": float(target_delta - active_delta),
            "eligibility_status": "eligible",
        })
    max_active = max((row["C_response_delta"] for row in active_rows), default=None)
    active_margin = None if max_active is None else float(target_delta - max_active)
    g3 = shifted["target_minus_max_shifted_C_response_delta"]
    g3_status = "emitted" if g3 is not None and g3 >= 0.05 else "failed_margin"
    g4_status = (
        "emitted"
        if active_margin is not None and active_margin >= 0.05 and g3_status == "emitted"
        else "active_null_margin_pass_G3_failed"
        if active_margin is not None and active_margin >= 0.05
        else "failed_margin"
    )
    return {
        "seed": seed,
        "replay_selector": replay["replay_selector"],
        "candidate_selector": replay["candidate_selector"],
        "target_C_response_delta": target_delta,
        "shifted_local_null": shifted,
        "target_minus_max_shifted_C_response_delta": g3,
        "active_nulls": active_rows,
        "target_minus_max_active_null_C_response_delta": active_margin,
        "G3_gate_status": g3_status,
        "G4_gate_status": g4_status,
        "step30_discovery": {
            "target_C_response_delta": masks["step30_row"]["target_C_response_delta"],
            "target_minus_max_shifted_C_response_delta": masks["step30_row"][
                "target_minus_max_shifted_C_response_delta"
            ],
            "target_minus_max_active_null_C_response_delta": masks["step30_row"][
                "target_minus_max_active_null_C_response_delta"
            ],
        },
    }


def _write_summary(out_root: Path, manifest: dict[str, Any]) -> None:
    rows = manifest.get("analysis_rows", [])
    g3 = [row for row in rows if row.get("G3_gate_status") == "emitted"]
    g4 = [row for row in rows if row.get("G4_gate_status") == "emitted"]
    active_pass = [
        row
        for row in rows
        if row.get("target_minus_max_active_null_C_response_delta") is not None
        and float(row["target_minus_max_active_null_C_response_delta"]) >= 0.05
    ]
    verdict = (
        "structured_candidate_rerun_G3_G4_emits_non_promoting"
        if rows and len(g4) == len(rows)
        else "structured_candidate_rerun_active_positive_local_null_blocked"
        if active_pass
        else "structured_candidate_rerun_mixed_or_failed_non_promoting"
        if g4 or g3
        else "structured_candidate_rerun_failed_to_reproduce"
    )
    summary = {
        "schema_name": "P29Step31StructuredCandidateRerunSummary",
        "schema_version": "1.0.0",
        "step": "29A_step31",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "aggregate": {
            "row_count": len(rows),
            "G3_emitted_count": len(g3),
            "G4_emitted_count": len(g4),
            "active_null_margin_pass_count": len(active_pass),
            "target_minus_shifted_min": min((row["target_minus_max_shifted_C_response_delta"] for row in rows), default=None),
            "target_minus_active_min": min((row["target_minus_max_active_null_C_response_delta"] for row in rows), default=None),
        },
        "rows": rows,
        "manifest_ref": _rel(out_root / "p29_step31_structured_candidate_rerun_manifest_v1.json"),
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "G5_G6_claim_emitted": False,
            "same_object_persistence_claim_emitted": False,
            "replay_authority": CHECKPOINT_AUTHORITY,
        },
    }
    json_path = out_root / "p29_step31_structured_candidate_rerun_summary_v1.json"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md = [
        "# P29 Step 31 - Structured Candidate Rerun",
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
        f"rows: {len(rows)}",
        f"G3 emitted: {len(g3)}",
        f"G4 emitted: {len(g4)}",
        f"active-null margin pass: {len(active_pass)}",
        f"target-minus-shifted min: {summary['aggregate']['target_minus_shifted_min']}",
        f"target-minus-active min: {summary['aggregate']['target_minus_active_min']}",
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in rows:
        md.extend([
            "```text",
            f"seed {row['seed']} / {row['candidate_selector']}:",
            f"  G3 {row['G3_gate_status']}",
            f"  G4 {row['G4_gate_status']}",
            f"  target C response {row['target_C_response_delta']}",
            f"  target-minus-shifted {row['target_minus_max_shifted_C_response_delta']}",
            f"  target-minus-active {row['target_minus_max_active_null_C_response_delta']}",
            "```",
            "",
        ])
    md.extend([
        "Boundary:",
        "",
        "```text",
        "This rerun tests Step-30 candidates prospectively as perturbation masks. It may emit G3/G4 rerun evidence, but it does not emit G5/G6, stable memory, or cognitive learning.",
        "```",
        "",
    ])
    (out_root / "p29_step31_structured_candidate_rerun_summary_v1.md").write_text("\n".join(md), encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite and not args.analyze_only:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)
    manifest_path = out_root / "p29_step31_structured_candidate_rerun_manifest_v1.json"

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analysis = []
        for replay in manifest["replays"]:
            analysis.append(_analyze(int(replay["seed"]), replay, manifest["predeclared_masks"][str(replay["seed"])]))
        manifest["analysis_rows"] = analysis
        manifest["status"] = "executed"
        _write_summary(out_root, manifest)
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[P29_STEP31] manifest={_rel(manifest_path)} status=analyzed")
        return 0

    predeclared = {
        str(seed): _predeclared_masks(seed, args.replay_selector, args.candidate_selector, out_root)
        for seed in args.seeds
    }
    manifest: dict[str, Any] = {
        "schema_name": "P29Step31StructuredCandidateRerunManifest",
        "schema_version": "1.0.0",
        "step": "29A_step31",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "executed" if args.execute else "dry_run",
        "replay_authority": CHECKPOINT_AUTHORITY,
        "replay_selector": args.replay_selector,
        "candidate_selector": args.candidate_selector,
        "seeds": args.seeds,
        "predeclared_masks": predeclared,
        "freeze": {
            "simulation_v22_sha256": _sha256(ROOT / "simulations/active/simulation-v22-cuda.py"),
            "step30_summary_sha256": _sha256(STEP30_SUMMARY),
        },
        "replays": [],
        "analysis_rows": [],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    replay_rows = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(
                _run_replay,
                seed,
                args.replay_selector,
                args.candidate_selector,
                predeclared[str(seed)],
                out_root=out_root,
                cuda_device=args.cuda_devices[index % len(args.cuda_devices)],
                args=args,
            ): seed
            for index, seed in enumerate(args.seeds)
        }
        for future in as_completed(futures):
            replay_rows.append(future.result())
            manifest["replays"] = sorted(replay_rows, key=lambda item: int(item["seed"]))
            manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.execute and any(row.get("status") != "pass" for row in replay_rows):
        manifest["status"] = "fail_replay"
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[P29_STEP31] manifest={_rel(manifest_path)} status=fail_replay")
        return 1
    if args.execute:
        analysis = []
        for replay in sorted(replay_rows, key=lambda item: int(item["seed"])):
            analysis.append(_analyze(int(replay["seed"]), replay, predeclared[str(replay["seed"])]))
        manifest["analysis_rows"] = analysis
        _write_summary(out_root, manifest)
    manifest["status"] = "executed" if args.execute else "dry_run"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[P29_STEP31] manifest={_rel(manifest_path)} status={manifest['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
