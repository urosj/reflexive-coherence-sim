#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step13_reservoir_shoulder_refinement import _dilate, _mean_bool_downsample  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv/bin/python"
P29_HARNESS = ROOT / "experiments/scripts/p29_run_step7_replay_harness.py"
OUT_ROOT = ROOT / "outputs/p30/step16-full-p29-replay-background-control-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step16_full_p29_replay_background_bridge_summary_v1.json"

P29_STEP20_MANIFEST = ROOT / (
    "outputs/p29/step20-evolved-pocket-support-v1/seed2703/"
    "pocket_curvature_fixedS3_top10/p29_step7_replay_harness_manifest_v1.json"
)
P29_POCKET_MASK = ROOT / (
    "outputs/p29/step20-evolved-pocket-support-v1/seed2703/step16-pocket-map/masks/"
    "curvature_strength_weighted_load__13E.1_fixed_absolute__east_organelle_pressure_baffle__S3__dynamic_top10.npz"
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 16 full P29 replay background-control bridge.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--source-manifest", type=Path, default=P29_STEP20_MANIFEST)
    parser.add_argument("--pocket-mask", type=Path, default=P29_POCKET_MASK)
    parser.add_argument("--background-floors", nargs="+", default=["raw", "0.10", "0.25", "0.45"])
    parser.add_argument("--seed", type=int, default=2703)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _load_c0(path: Path) -> np.ndarray:
    with np.load(_repo_path(path)) as z:
        return np.asarray(z["C0"], dtype=np.float32)


def _write_c0(path: Path, c0: np.ndarray) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, C0=c0.astype(np.float32, copy=False))
    return _sha256(path)


def _load_mask(path: Path, key: str = "mask") -> np.ndarray:
    with np.load(_repo_path(path)) as z:
        return np.asarray(z[key]).astype(bool)


def _parse_floor(token: str) -> float | None:
    if token == "raw":
        return None
    value = float(token)
    if not (0.0 <= value <= 1.0):
        raise ValueError(f"background floor must be in [0,1], got {token!r}")
    return value


def _source_params(source_manifest: dict[str, Any]) -> dict[str, Any]:
    inputs = source_manifest["inputs"]
    run = source_manifest["runs"][0]
    pulse_policy = run["pulse_policy"]
    return {
        "initial_field": inputs["initial_field"],
        "initial_state_role": inputs.get("initial_state_role", pulse_policy.get("initial_state_role", "S3")),
        "alias": inputs["alias"],
        "envelope": inputs["envelope"],
        "target_region": inputs["target_region"],
        "pulse_fraction": float(inputs["pulse_fraction"]),
        "fixed_pulse_mass": float(inputs["fixed_pulse_mass"]),
        "pulse_profile": pulse_policy["pulse_profile"],
        "perturb_mask_npz": inputs["perturb_mask_npz"],
        "perturb_mask_key": inputs["perturb_mask_key"],
    }


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    source_manifest = _load_json(_repo_path(args.source_manifest))
    params = _source_params(source_manifest)
    source_c0 = _load_c0(_repo_path(params["initial_field"]))
    floors = [_parse_floor(token) for token in args.background_floors]
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    out_root = _repo_path(args.out_root)
    for floor in floors:
        label = "raw" if floor is None else f"bg{floor:.2f}".replace(".", "p") + "_floor"
        row_id = f"16_{label}_full_p29_replay"
        c0 = source_c0.copy() if floor is None else np.maximum(source_c0, np.float32(floor)).astype(np.float32)
        init_path = out_root / row_id / "init" / "init_field.npz"
        sha = _write_c0(init_path, c0)
        sidecar = {
            "schema_name": "P30Step16FullP29ReplayBackgroundInitField",
            "schema_version": "1.0.0",
            "row_id": row_id,
            "background_floor": floor,
            "background_policy": "raw_source_state" if floor is None else "max_source_C0_with_declared_floor",
            "source_initial_field": params["initial_field"],
            "source_initial_field_sha256": _sha256(_repo_path(params["initial_field"])),
            "init_field_npz": _rel(init_path),
            "init_field_sha256": sha,
            "C0_min": float(c0.min()),
            "C0_max": float(c0.max()),
            "C0_mean": float(c0.mean()),
            "C0_sum": float(c0.sum()),
            "C0_source_mean": float(source_c0.mean()),
            "C0_source_sum": float(source_c0.sum()),
            "mass_added_by_floor": float(np.sum(c0 - source_c0)),
            "source_manifest": _rel(_repo_path(args.source_manifest)),
        }
        sidecar_path = init_path.with_suffix(".json")
        sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sidecar["sidecar_path"] = _rel(sidecar_path)
        row = {
            "row_id": row_id,
            "seed": int(args.seed),
            "background_floor": floor,
            "background_label": label,
            "init_field": _rel(init_path),
            "init_sidecar": sidecar["sidecar_path"],
            **params,
        }
        rows.append(row)
        sidecars[row_id] = sidecar
    return rows, sidecars


def _run_row(row: dict[str, Any], sidecar: dict[str, Any], args: argparse.Namespace, cuda_device: str) -> dict[str, Any]:
    row_dir = _repo_path(args.out_root) / row["row_id"]
    harness_out = row_dir / "p29_harness"
    cmd = [
        str(PYTHON),
        str(P29_HARNESS),
        "--out-root",
        str(harness_out),
        "--alias",
        row["alias"],
        "--envelope",
        row["envelope"],
        "--initial-field-override",
        str(ROOT / sidecar["init_field_npz"]),
        "--initial-state-role",
        str(row["initial_state_role"]),
        "--target-region",
        row["target_region"],
        "--perturb-mask-npz",
        str(ROOT / row["perturb_mask_npz"]),
        "--perturb-mask-key",
        row["perturb_mask_key"],
        "--pulse-profile",
        row["pulse_profile"],
        "--pulse-fraction",
        str(row["pulse_fraction"]),
        "--fixed-pulse-mass",
        str(row["fixed_pulse_mass"]),
        "--seeds",
        str(row["seed"]),
        "--headless-steps",
        str(args.steps),
        "--cuda-devices",
        cuda_device,
        "--max-workers",
        "1",
        "--field-interval",
        str(args.field_interval),
        "--field-downsample",
        str(args.field_downsample),
        "--allow-overwrite",
    ]
    if not args.dry_run:
        cmd.append("--execute")
    if row.get("external_pulse_profile_npz"):
        cmd.extend(
            [
                "--external-pulse-profile-npz",
                str(ROOT / str(row["external_pulse_profile_npz"])),
                "--external-pulse-profile-key",
                str(row.get("external_pulse_profile_key", "weight")),
            ]
        )
    entry = {
        **row,
        "cuda_device": cuda_device,
        "harness_out_root": _rel(harness_out),
        "harness_manifest": _rel(harness_out / "p29_step7_replay_harness_manifest_v1.json"),
        "command": cmd,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry
    log_path = row_dir / "p29_harness.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    start = time.time()
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", str(Path("/tmp") / "mpl-p30"))
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _mean_series(c: np.ndarray, mask: np.ndarray) -> np.ndarray:
    if not np.any(mask):
        return np.full(c.shape[0], np.nan, dtype=np.float64)
    return np.asarray([np.nanmean(frame[mask]) for frame in c], dtype=np.float64)


def _top_fraction_series(c: np.ndarray, mask: np.ndarray, fraction: float = 0.01) -> np.ndarray:
    out = []
    n = max(1, int(round(c.shape[1] * c.shape[2] * fraction)))
    flat_mask = mask.ravel().astype(bool)
    for frame in c:
        flat = frame.ravel()
        threshold = np.partition(flat, flat.size - n)[flat.size - n]
        top = flat >= threshold
        out.append(float(np.count_nonzero(top & flat_mask) / max(np.count_nonzero(top), 1)))
    return np.asarray(out, dtype=np.float64)


def _stage_metrics(field_dump: Path, native_mask: np.ndarray, native_near: np.ndarray) -> dict[str, Any]:
    with np.load(field_dump) as z:
        c = np.asarray(z["post_core_pre_closure__C_field"], dtype=np.float64)
        steps = [int(step) for step in np.asarray(z["post_core_pre_closure__C_field__steps"]).tolist()]
    mask = _mean_bool_downsample(native_mask, c.shape[1:])
    near = _mean_bool_downsample(native_near, c.shape[1:])
    mask_mean = _mean_series(c, mask)
    near_mean = _mean_series(c, near)
    top_fraction = _top_fraction_series(c, mask)
    near_ratio = near_mean / np.maximum(mask_mean, 1e-12)
    return {
        "sampled_steps": steps,
        "mask_mean_initial": float(mask_mean[0]),
        "mask_mean_final": float(mask_mean[-1]),
        "mask_mean_delta": float(mask_mean[-1] - mask_mean[0]),
        "mask_retention_ratio": float(mask_mean[-1] / max(mask_mean[0], 1e-12)),
        "near_to_mask_ratio_initial": float(near_ratio[0]),
        "near_to_mask_ratio_final": float(near_ratio[-1]),
        "near_to_mask_ratio_delta": float(near_ratio[-1] - near_ratio[0]),
        "top1pct_mask_fraction_initial": float(top_fraction[0]),
        "top1pct_mask_fraction_final": float(top_fraction[-1]),
        "top1pct_mask_fraction_delta": float(top_fraction[-1] - top_fraction[0]),
        "mask_mean_series": [float(v) for v in mask_mean],
        "near_to_mask_ratio_series": [float(v) for v in near_ratio],
        "top1pct_mask_fraction_series": [float(v) for v in top_fraction],
    }


def _classify_replay(stage_delta: dict[str, float]) -> str:
    top_delta = stage_delta["p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final"]
    near_delta = stage_delta["p_at_s1_minus_p_at_s0_near_to_mask_ratio_final"]
    mask_delta = stage_delta["p_at_s1_minus_p_at_s0_mask_mean_final"]
    if top_delta > 0.02 and near_delta <= 0.0:
        return "full_replay_pocket_contraction"
    if mask_delta > 0.02 and abs(top_delta) <= 0.005 and near_delta <= 0.0:
        return "full_replay_broad_mask_growth_without_contraction"
    if mask_delta > 0.005 and near_delta < -0.02:
        return "full_replay_redistributive_lane_rescue"
    if mask_delta < -0.00001 and (near_delta > 0.20 or top_delta < -0.02):
        return "full_replay_pocket_depletion_or_spill"
    if mask_delta < -0.005 and near_delta > 0.02:
        return "full_replay_background_or_auxiliary_takeover"
    return "full_replay_neutral_or_inert"


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    if row.get("status") != "pass":
        return {**row, "analysis_status": "unavailable"}
    harness_manifest_path = ROOT / row["harness_manifest"]
    if not harness_manifest_path.exists():
        return {**row, "analysis_status": "missing_harness_manifest"}
    harness_manifest = _load_json(harness_manifest_path)
    if not harness_manifest.get("runs"):
        return {**row, "analysis_status": "missing_harness_runs"}
    seed_run = harness_manifest["runs"][0]
    runs = seed_run["runs"]
    pocket = _load_mask(_repo_path(args.pocket_mask), "mask")
    near = _dilate(pocket, 2) & ~pocket
    stage_results: dict[str, Any] = {}
    for stage in ("P_at_S0", "P_at_S1"):
        stage_entry = runs.get(stage, {})
        field_dump = stage_entry.get("field_dump")
        if stage_entry.get("status") != "pass" or not field_dump:
            return {**row, "analysis_status": f"missing_{stage}_field_dump"}
        stage_results[stage] = _stage_metrics(ROOT / field_dump, pocket, near)
    deltas = {
        "p_at_s1_minus_p_at_s0_mask_mean_final": stage_results["P_at_S1"]["mask_mean_final"] - stage_results["P_at_S0"]["mask_mean_final"],
        "p_at_s1_minus_p_at_s0_mask_mean_delta": stage_results["P_at_S1"]["mask_mean_delta"] - stage_results["P_at_S0"]["mask_mean_delta"],
        "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": stage_results["P_at_S1"]["near_to_mask_ratio_final"] - stage_results["P_at_S0"]["near_to_mask_ratio_final"],
        "p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final": stage_results["P_at_S1"]["top1pct_mask_fraction_final"] - stage_results["P_at_S0"]["top1pct_mask_fraction_final"],
    }
    return {
        **row,
        "analysis_status": "emitted",
        "execution_authority": harness_manifest.get("execution_authority"),
        "state_replay_mode": harness_manifest.get("state_replay_mode"),
        "aftereffect_claims_emitted_by_harness": harness_manifest.get("aftereffect_claims_emitted"),
        "G_rung_evidence_emitted_by_harness": harness_manifest.get("G_rung_evidence_emitted"),
        "stage_metrics": stage_results,
        "replay_deltas": deltas,
        "full_replay_outcome_class": _classify_replay(deltas),
    }


def _write_manifest(out_root: Path, manifest: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step16_full_p29_replay_background_bridge_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    classes: dict[str, int] = {}
    for row in rows:
        klass = str(row.get("full_replay_outcome_class"))
        classes[klass] = classes.get(klass, 0) + 1
    return {
        "schema_name": "P30Step16FullP29ReplayBackgroundBridgeSummary",
        "schema_version": "1.0.0",
        "verdict": "full_p29_replay_background_control_bridge_emitted_non_promoting",
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "aggregate": {
            "row_count": len(rows),
            "full_replay_outcome_class_counts": dict(sorted(classes.items())),
        },
        "claim_boundary": {
            "mechanism_bridge_only": True,
            "uses_full_p29_replay_harness": True,
            "no_p29_learning_claim": True,
            "no_p30_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    summary_json = out_root / "p30_step16_full_p29_replay_background_bridge_summary.json"
    summary_md = out_root / "p30_step16_full_p29_replay_background_bridge_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 16 - Full P29-Replay Background-Control Bridge",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Rows",
        "",
        "| row | floor | class | P@S1-P@S0 mask_final | P@S1-P@S0 near_ratio_final | P@S1-P@S0 top1pct_final |",
        "|---|---:|---|---:|---:|---:|",
    ]
    for row in summary["rows"]:
        deltas = row.get("replay_deltas", {})
        floor = row.get("background_floor")
        floor_text = "raw" if floor is None else f"{float(floor):.2f}"
        lines.append(
            f"| {row['row_id']} | {floor_text} | {row.get('full_replay_outcome_class')} | "
            f"{_fmt(deltas.get('p_at_s1_minus_p_at_s0_mask_mean_final'))} | "
            f"{_fmt(deltas.get('p_at_s1_minus_p_at_s0_near_to_mask_ratio_final'))} | "
            f"{_fmt(deltas.get('p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final'))} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 16 uses the full P29 C-initialized replay harness, but remains a P30 mechanism bridge.",
            "It does not emit P29 G-rung evidence, candidate learning, or P30 landscape-readiness claims.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step16_full_p29_replay_background_bridge_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
        summary = _summary_from_rows(analyzed, manifest_path)
        _write_summary(out_root, summary)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step16FullP29ReplayBackgroundBridgeManifest",
        "schema_version": "1.0.0",
        "purpose": "Full P29 replay harness bridge under controlled initial background floors.",
        "source_manifest": _rel(_repo_path(args.source_manifest)),
        "pocket_mask": _rel(_repo_path(args.pocket_mask)),
        "claim_boundary": {
            "mechanism_bridge_only": True,
            "no_p29_learning_claim": True,
            "no_p30_landscape_readiness_claim": True,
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
    analyzed = [_analyze_row(row, args) for row in manifest["runs"]]
    summary = _summary_from_rows(analyzed, manifest_path)
    _write_summary(out_root, summary)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
