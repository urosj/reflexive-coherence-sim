from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
import statistics
import subprocess
import sys
import time
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from p26h_run_stage_a_envelope_matrix import (  # noqa: E402
    _packet_id,
    _run_command,
    _write_policy_wrappers,
)
from p28_compute_flux_curvature_experience import _step_aligned_arrays  # noqa: E402
from p28_probe_step11_hessian_stability import _compare_methods, _method_data  # noqa: E402


DEFAULT_PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
DEFAULT_STAGE_A_MANIFEST = ROOT / "outputs/p26/p26h-stage-a-envelope-matrix-v2/campaign_manifest.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step12-512-readback-resolution-probe-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_FIELD_ROOT = ROOT / "outputs/p26/p26h-stage-a-fields-512"
DEFAULT_ENVELOPES = [
    "E0_p26g_fixed_baseline",
    "E1_p21e_dt_drop_adaptive_homeostat_i3",
    "E2_adaptive_i3_homeostat_off",
    "E4_p21e_adaptive_homeostat_i50_counterexample",
]


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P28 Step 12 512-readback envelope probe and compare against 128-readback P26H artifacts."
    )
    parser.add_argument("--plan", default=str(DEFAULT_PLAN))
    parser.add_argument("--stage-a-manifest", default=str(DEFAULT_STAGE_A_MANIFEST))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--field-root", default=str(DEFAULT_FIELD_ROOT))
    parser.add_argument("--alias-id", default="cell_1_stable")
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--envelopes", nargs="*", default=DEFAULT_ENVELOPES)
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--readback-interval", type=int, default=10)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def _select_alias(plan: dict[str, Any], alias_id: str) -> dict[str, Any]:
    for alias in plan["promoted_aliases_under_test"]:
        if str(alias["alias_id"]) == alias_id:
            return alias
    raise ValueError(f"unknown alias id: {alias_id}")


def _select_envelopes(plan: dict[str, Any], envelope_ids: list[str]) -> list[dict[str, Any]]:
    by_id = {str(envelope["envelope_id"]): envelope for envelope in plan["envelopes"]}
    missing = [item for item in envelope_ids if item not in by_id]
    if missing:
        raise ValueError(f"unknown envelope ids: {missing}")
    return [by_id[item] for item in envelope_ids]


def _baseline_runs(stage_a_manifest: dict[str, Any], *, alias_id: str, seed: int) -> dict[str, dict[str, Any]]:
    rows = {}
    for run in stage_a_manifest.get("runs", []):
        if str(run.get("alias_id")) != alias_id or int(run.get("seed", -1)) != seed:
            continue
        field_dump = run.get("field_dump")
        if run.get("status") == "pass" and isinstance(field_dump, str):
            rows[str(run["envelope_id"])] = run
    return rows


def _run_one(
    *,
    plan: dict[str, Any],
    alias: dict[str, Any],
    envelope: dict[str, Any],
    init_field: str,
    out_root: Path,
    seed: int,
    cuda_device: str,
    policies: dict[str, str],
    readback_interval: int,
    dry_run: bool,
) -> dict[str, Any]:
    run_id = f"{alias['alias_id']}__{envelope['envelope_id']}__seed{seed}"
    run_dir = out_root / run_id
    telemetry_dir = run_dir / "telemetry"
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    cmd = _run_command(
        plan=plan,
        alias=alias,
        envelope=envelope,
        init_field=init_field,
        run_dir=run_dir,
        seed=seed,
        policies=policies,
    )
    entry: dict[str, Any] = {
        "run_id": run_id,
        "alias_id": alias["alias_id"],
        "landscape_ref": alias["landscape_ref"],
        "envelope_id": envelope["envelope_id"],
        "envelope_role": envelope.get("role"),
        "seed": seed,
        "cuda_device": cuda_device,
        "init_field": init_field,
        "command": cmd,
        "readback_env": {
            "RC_READBACK_FIELD_DOWNSAMPLE": "1",
            "RC_READBACK_FIELD_INTERVAL": str(readback_interval),
            "RC_FIELD_PERSIST_DOWNSAMPLE": "1",
        },
        "status": "dry_run" if dry_run else "pending",
    }
    if dry_run:
        return entry

    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p28-step12"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": "1",
            "RC_READBACK_FIELD_INTERVAL": str(readback_interval),
            "RC_FIELD_PERSIST_DOWNSAMPLE": "1",
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_TELEMETRY_BASE_DIR": str(telemetry_dir.relative_to(ROOT)),
            "CUDA_VISIBLE_DEVICES": cuda_device,
        }
    )
    log_path = run_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry["returncode"] = proc.returncode
    entry["wall_seconds"] = round(time.time() - start, 3)
    entry["log_path"] = _rel(log_path)
    entry["hook_stream"] = _latest(telemetry_dir, "*.jsonl")
    entry["field_dump"] = _latest(telemetry_dir, "*.fields.npz")
    entry["status"] = "pass" if proc.returncode == 0 else "fail"
    return entry


def _window_arrays(
    field_dump_ref: str,
    *,
    max_step: int,
    exact_steps: list[int] | None = None,
) -> dict[str, Any]:
    with np.load(ROOT / field_dump_ref) as npz:
        jx, jy, gx, gy, c, steps = _step_aligned_arrays(npz)
    if exact_steps is not None:
        wanted = set(exact_steps)
        indexes = [idx for idx, step in enumerate(steps) if step in wanted]
    else:
        indexes = [idx for idx, step in enumerate(steps) if step <= max_step]
    if not indexes:
        raise ValueError(f"no sampled steps available for {field_dump_ref}")
    return {
        "field_dump_ref": field_dump_ref,
        "steps": [int(steps[idx]) for idx in indexes],
        "jx": jx[indexes],
        "jy": jy[indexes],
        "gx": gx[indexes],
        "gy": gy[indexes],
        "c": c[indexes],
    }


def _l0_metrics(arrays: dict[str, Any]) -> dict[str, Any]:
    jx = arrays["jx"]
    jy = arrays["jy"]
    gx = arrays["gx"]
    gy = arrays["gy"]
    jmag = np.sqrt(jx * jx + jy * jy)
    gmag = np.sqrt(gx * gx + gy * gy)
    raw = (jx * gx + jy * gy) / (jmag * gmag + 1e-12)
    compatible = -raw
    weights = jmag * gmag
    total = float(np.sum(weights))
    if total <= 0.0:
        alignment = 0.0
        tension = 0.0
    else:
        alignment = float(np.sum(compatible * weights) / total)
        tension = float(np.sum(np.where(compatible < 0.0, weights, 0.0)) / total)
    per_step_weight = np.sum(weights, axis=(1, 2))
    per_step_alignment = np.divide(
        np.sum(compatible * weights, axis=(1, 2)),
        per_step_weight,
        out=np.zeros_like(per_step_weight, dtype=np.float64),
        where=per_step_weight > 0.0,
    )
    per_step_tension = np.divide(
        np.sum(np.where(compatible < 0.0, weights, 0.0), axis=(1, 2)),
        per_step_weight,
        out=np.zeros_like(per_step_weight, dtype=np.float64),
        where=per_step_weight > 0.0,
    )
    valid = per_step_weight > 0.0
    hits = valid & (per_step_alignment >= 0.5) & (per_step_tension <= 0.1)
    persistence = float(np.sum(hits) / np.sum(valid)) if np.any(valid) else 0.0
    return {
        "sampled_step_count": len(arrays["steps"]),
        "sampled_steps": arrays["steps"],
        "alignment_mean": alignment,
        "tension_fraction": tension,
        "persistence_fraction": persistence,
    }


def _hessian_metrics(arrays: dict[str, Any]) -> dict[str, Any]:
    c = arrays["c"]
    jx = arrays["jx"]
    jy = arrays["jy"]
    weight = np.sqrt(jx * jx + jy * jy)
    raw = _method_data(c, "central_raw", 1e-9)
    # Recompute threshold from raw eigenvalues using the method used in Step 11.
    # _method_data needs the threshold before classing, so derive it from a
    # temporary raw Hessian by reusing a very small threshold only for direction.
    del raw
    from p28_compute_flux_curvature_experience import _eig2, _hessian_components  # local import to keep script focused

    raw_xx, raw_xy, raw_yy = _hessian_components(c)
    raw_hi, raw_lo, _vx, _vy = _eig2(raw_xx, raw_xy, raw_yy)
    threshold = float(np.nanpercentile(np.maximum(np.abs(raw_hi), np.abs(raw_lo)), 35.0))
    threshold = max(threshold, 1e-9)
    methods = {
        method: _method_data(c, method, threshold)
        for method in ("central_raw", "smooth3_central", "smooth5_central")
    }
    pairs = {
        "central_raw_vs_smooth3_central": _compare_methods(methods["central_raw"], methods["smooth3_central"], weight),
        "central_raw_vs_smooth5_central": _compare_methods(methods["central_raw"], methods["smooth5_central"], weight),
        "smooth3_central_vs_smooth5_central": _compare_methods(methods["smooth3_central"], methods["smooth5_central"], weight),
    }
    conservative = "pass" if all(item["status"] == "pass" for item in pairs.values()) else "fail"
    smoothed = pairs["smooth3_central_vs_smooth5_central"]["status"]
    return {
        "threshold": threshold,
        "pair_results": pairs,
        "conservative_all_pair_status": conservative,
        "smoothed_pair_status": smoothed,
    }


def _analysis_row(
    *,
    envelope_id: str,
    resolution_mode: str,
    field_dump_ref: str,
    arrays: dict[str, Any],
) -> dict[str, Any]:
    return {
        "envelope_id": envelope_id,
        "resolution_mode": resolution_mode,
        "field_dump_ref": field_dump_ref,
        "grid_shape": [int(arrays["c"].shape[1]), int(arrays["c"].shape[2])],
        "l0": _l0_metrics(arrays),
        "hessian_stability": _hessian_metrics(arrays),
    }


def _stats(xs: list[float]) -> dict[str, Any]:
    values = [float(x) for x in xs if math.isfinite(float(x))]
    if not values:
        return {"n": 0, "mean": None, "min": None, "max": None}
    return {"n": len(values), "mean": statistics.fmean(values), "min": min(values), "max": max(values)}


def _summarize_analysis(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_mode: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_mode.setdefault(row["resolution_mode"], []).append(row)
    mode_summary = {}
    for mode, items in sorted(by_mode.items()):
        mode_summary[mode] = {
            "n": len(items),
            "conservative_hessian_pass_count": sum(
                1 for item in items if item["hessian_stability"]["conservative_all_pair_status"] == "pass"
            ),
            "smoothed_pair_pass_count": sum(
                1 for item in items if item["hessian_stability"]["smoothed_pair_status"] == "pass"
            ),
            "alignment_mean": _stats([item["l0"]["alignment_mean"] for item in items]),
            "tension_fraction": _stats([item["l0"]["tension_fraction"] for item in items]),
            "persistence_fraction": _stats([item["l0"]["persistence_fraction"] for item in items]),
        }
    return mode_summary


def _verdict(mode_summary: dict[str, Any]) -> dict[str, Any]:
    matched_512 = mode_summary.get("512_matched_steps", {})
    dense_512 = mode_summary.get("512_dense_120", {})
    matched_128 = mode_summary.get("128_matched_window", {})
    if matched_512.get("conservative_hessian_pass_count", 0) or dense_512.get("conservative_hessian_pass_count", 0):
        status = "higher_resolution_readback_supports_L1_L2_feasibility_probe"
        interpretation = (
            "At least one 512-readback condition passed the conservative Hessian gate. "
            "This supports a higher-resolution telemetry campaign before revising Hessian math."
        )
    elif matched_512.get("smoothed_pair_pass_count", 0) or dense_512.get("smoothed_pair_pass_count", 0):
        status = "higher_resolution_readback_partially_improves_smoothed_hessian_feasibility"
        interpretation = (
            "512 readback improves at least one smoothed Hessian pair but does not pass the conservative gate. "
            "This supports either a revised Hessian policy or a larger high-resolution probe, not L1/L2 promotion."
        )
    else:
        status = "higher_resolution_readback_does_not_resolve_hessian_stability"
        interpretation = (
            "The bounded 512-readback probe does not pass the Hessian stability gate. "
            "L1/L2 remain blocked pending method revision, additional smoothing policy, or different telemetry design."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "baseline_128_conservative_pass_count": matched_128.get("conservative_hessian_pass_count", 0),
        "matched_512_conservative_pass_count": matched_512.get("conservative_hessian_pass_count", 0),
        "dense_512_conservative_pass_count": dense_512.get("conservative_hessian_pass_count", 0),
        "claim_boundary": "Step 12 is a readback-resolution feasibility probe and does not promote L1/L2 curvature claims.",
    }


def _markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 12 512 Readback Resolution Probe",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- alias_id: `{summary['alias_id']}`",
        f"- seed: `{summary['seed']}`",
        f"- verdict: `{summary['verdict']['status']}`",
        "",
        "## Run Boundary",
        "",
        "- Simulation code was not edited.",
        "- `RC_READBACK_FIELD_DOWNSAMPLE=1` was set only through the run environment.",
        "- `RC_FIELD_PERSIST_DOWNSAMPLE=1` was set only through the run environment.",
        "- Source geometry, solver, detector gates, and envelope CLI semantics were preserved.",
        "",
        "## Mode Summary",
        "",
        "| mode | n | conservative pass | smoothed pass | alignment mean | tension mean | persistence mean |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for mode, item in summary["mode_summary"].items():
        lines.append(
            "| {mode} | {n} | {cons} | {smooth} | {align:.4f} | {tension:.4f} | {persist:.4f} |".format(
                mode=mode,
                n=item["n"],
                cons=item["conservative_hessian_pass_count"],
                smooth=item["smoothed_pair_pass_count"],
                align=item["alignment_mean"]["mean"] or 0.0,
                tension=item["tension_fraction"]["mean"] or 0.0,
                persist=item["persistence_fraction"]["mean"] or 0.0,
            )
        )
    lines.extend(
        [
            "",
            "## Envelope Rows",
            "",
            "| envelope | mode | grid | steps | conservative | smoothed | raw/s3 class | raw/s3 eig | s3/s5 class | s3/s5 eig |",
            "|---|---|---:|---:|---|---|---:|---:|---:|---:|",
        ]
    )
    for row in summary["analysis_rows"]:
        pairs = row["hessian_stability"]["pair_results"]
        raw_s3 = pairs["central_raw_vs_smooth3_central"]
        s3_s5 = pairs["smooth3_central_vs_smooth5_central"]
        lines.append(
            "| {env} | {mode} | {grid} | {steps} | {cons} | {smooth} | {raw_class:.4f} | {raw_eig:.4f} | {s_class:.4f} | {s_eig:.4f} |".format(
                env=row["envelope_id"],
                mode=row["resolution_mode"],
                grid=f"{row['grid_shape'][1]}x{row['grid_shape'][0]}",
                steps=row["l0"]["sampled_step_count"],
                cons=row["hessian_stability"]["conservative_all_pair_status"],
                smooth=row["hessian_stability"]["smoothed_pair_status"],
                raw_class=raw_s3["class_agreement_weighted"],
                raw_eig=raw_s3["dominant_eigenvector_alignment_weighted"],
                s_class=s3_s5["class_agreement_weighted"],
                s_eig=s3_s5["dominant_eigenvector_alignment_weighted"],
            )
        )
    lines.extend(["", "## Interpretation", "", summary["verdict"]["interpretation"], "", summary["verdict"]["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    plan_path = Path(args.plan)
    stage_manifest_path = Path(args.stage_a_manifest)
    out_root = Path(args.out_root)
    summary_path = Path(args.summary)
    field_root = Path(args.field_root)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    plan = _load_json(plan_path)
    stage_manifest = _load_json(stage_manifest_path)
    plan["runtime_surface"] = dict(plan["runtime_surface"])
    plan["runtime_surface"]["steps"] = int(args.steps)
    plan["runtime_surface"]["storage_mode"] = "disk"

    alias = _select_alias(plan, args.alias_id)
    envelopes = _select_envelopes(plan, args.envelopes)
    init_field_path = field_root / args.alias_id / "init_field.npz"
    if not init_field_path.exists():
        raise FileNotFoundError(f"init field not found: {init_field_path}")
    init_field = _rel(init_field_path)

    packet_ids = [_packet_id(alias, envelope, args.seed) for envelope in envelopes]
    policies = _write_policy_wrappers(out_root=out_root, packet_ids=packet_ids, stage_id="step12_512_probe")
    assigned = [
        (envelope, args.cuda_devices[index % len(args.cuda_devices)])
        for index, envelope in enumerate(envelopes)
    ]

    if args.dry_run or args.max_workers == 1:
        runs = [
            _run_one(
                plan=plan,
                alias=alias,
                envelope=envelope,
                init_field=init_field,
                out_root=out_root,
                seed=args.seed,
                cuda_device=device,
                policies=policies,
                readback_interval=args.readback_interval,
                dry_run=args.dry_run,
            )
            for envelope, device in assigned
        ]
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.max_workers) as pool:
            futures = [
                pool.submit(
                    _run_one,
                    plan=plan,
                    alias=alias,
                    envelope=envelope,
                    init_field=init_field,
                    out_root=out_root,
                    seed=args.seed,
                    cuda_device=device,
                    policies=policies,
                    readback_interval=args.readback_interval,
                    dry_run=False,
                )
                for envelope, device in assigned
            ]
            runs = [future.result() for future in concurrent.futures.as_completed(futures)]
        runs = sorted(runs, key=lambda item: str(item["envelope_id"]))

    baseline_by_envelope = _baseline_runs(stage_manifest, alias_id=args.alias_id, seed=args.seed)
    analysis_rows = []
    failures = []
    new_by_envelope = {str(run["envelope_id"]): run for run in runs if run.get("status") == "pass" and run.get("field_dump")}
    for envelope in envelopes:
        envelope_id = str(envelope["envelope_id"])
        try:
            baseline = baseline_by_envelope[envelope_id]
            new = new_by_envelope[envelope_id]
            baseline_field = str(baseline["field_dump"])
            new_field = str(new["field_dump"])
            baseline_arrays = _window_arrays(baseline_field, max_step=args.steps)
            matched_steps = baseline_arrays["steps"]
            dense_512 = _window_arrays(new_field, max_step=args.steps)
            matched_512 = _window_arrays(new_field, max_step=args.steps, exact_steps=matched_steps)
            analysis_rows.append(
                _analysis_row(
                    envelope_id=envelope_id,
                    resolution_mode="128_matched_window",
                    field_dump_ref=baseline_field,
                    arrays=baseline_arrays,
                )
            )
            analysis_rows.append(
                _analysis_row(
                    envelope_id=envelope_id,
                    resolution_mode="512_matched_steps",
                    field_dump_ref=new_field,
                    arrays=matched_512,
                )
            )
            analysis_rows.append(
                _analysis_row(
                    envelope_id=envelope_id,
                    resolution_mode="512_dense_120",
                    field_dump_ref=new_field,
                    arrays=dense_512,
                )
            )
        except Exception as exc:  # noqa: BLE001
            failures.append({"envelope_id": envelope_id, "error": str(exc)})

    mode_summary = _summarize_analysis(analysis_rows)
    summary = {
        "schema_id": "p28_step12_512_readback_resolution_probe_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_12",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test whether 512x512 readback changes P28 L1/L2 Hessian stability compared with existing 128x128 readback.",
        "plan_ref": _rel(plan_path),
        "stage_a_manifest_ref": _rel(stage_manifest_path),
        "runtime_code_surface": plan["runtime_surface"]["runtime_code_surface"],
        "simulation_code_changes": "none",
        "readback_override": {
            "RC_READBACK_FIELD_DOWNSAMPLE": "1",
            "RC_READBACK_FIELD_INTERVAL": str(args.readback_interval),
            "RC_FIELD_PERSIST_DOWNSAMPLE": "1",
            "scope": "environment_only_for_step12_runs",
        },
        "alias_id": args.alias_id,
        "seed": args.seed,
        "steps": args.steps,
        "envelopes": args.envelopes,
        "runs": runs,
        "failure_count": len(failures),
        "failures": failures,
        "analysis_rows": analysis_rows,
        "mode_summary": mode_summary,
        "verdict": _verdict(mode_summary),
    }
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step12_512_readback_resolution_probe_summary.md").write_text(
        _markdown(summary), encoding="utf-8"
    )
    (out_root / "step12_manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    args = _parse_args()
    summary = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": summary["verdict"]["status"]}, indent=2))
    return 0 if summary["failure_count"] == 0 and all(run.get("status") in {"pass", "dry_run"} for run in summary["runs"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
