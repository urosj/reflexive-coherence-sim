#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected JSON object at {path}")
    return payload


def _build_conditions_arg(conditions: list[dict[str, Any]]) -> str:
    chunks: list[str] = []
    for cond in conditions:
        cell_id = str(cond["cell_id"])
        init_field = Path(str(cond["init_field"]))
        if not init_field.is_absolute():
            init_field = (ROOT / init_field).resolve()
        chunks.append(f"{cell_id}={init_field}")
    return ",".join(chunks)


def _run_cmd(*, cmd: list[str], cwd: Path, env: dict[str, str], log_path: Path) -> None:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSee {log_path}")


def _latest_subdir(path: Path) -> Path:
    children = [p for p in path.iterdir() if p.is_dir()]
    if not children:
        raise FileNotFoundError(f"No subdirectories under {path}")
    children.sort(key=lambda p: p.stat().st_mtime)
    return children[-1]


def _as_float(value: Any, default: float = float("nan")) -> float:
    try:
        out = float(value)
    except Exception:
        return default
    return out


def _is_true(value: Any) -> bool:
    return bool(value)


def _is_finite(value: float) -> bool:
    return math.isfinite(value)


def _strict_pass(matrix_row: dict[str, Any], strict_req: dict[str, Any]) -> bool:
    sat = _as_float(matrix_row.get("homeostat_saturation_fraction"), default=float("inf"))
    cap_hit = _as_float(matrix_row.get("domain_cap_hit_fraction"), default=float("inf"))
    return (
        (_is_true(matrix_row.get("frg_envelope_clean")) == bool(strict_req["frg_envelope_clean"]))
        and (_is_true(matrix_row.get("homeostat_envelope_clean")) == bool(strict_req["homeostat_envelope_clean"]))
        and (str(matrix_row.get("homeostat_validity")) == str(strict_req["homeostat_validity"]))
        and (sat <= float(strict_req["max_homeostat_saturation_fraction"]))
        and (cap_hit <= float(strict_req["max_domain_cap_hit_fraction"]))
    )


def _run_matrix_compare(
    *,
    run_root: Path,
    tag: str,
    seed: int,
    steps: int,
    conditions_arg: str,
    case_manifest: Path,
    cases: list[str] | None,
    fixed_runtime: dict[str, Any],
    python_bin: Path,
    matrix_runner: Path,
    compare_runner: Path,
    parallel_workers: int,
    cuda_devices: str,
    logs_root: Path,
) -> dict[str, Any]:
    matrix_out_parent = run_root / f"{tag}-matrix-seed-{seed}"
    compare_out_parent = run_root / f"{tag}-compare-seed-{seed}"
    env = dict(os.environ)

    matrix_cmd = [
        str(python_bin),
        str(matrix_runner),
        "--out-dir",
        str(matrix_out_parent),
        "--conditions",
        conditions_arg,
        "--steps",
        str(int(steps)),
        "--snapshot-interval",
        str(int(fixed_runtime.get("snapshot_interval", 50))),
        "--field-interval",
        str(int(fixed_runtime.get("field_interval", 1))),
        "--field-downsample",
        str(int(fixed_runtime.get("field_downsample", 2))),
        "--parallel-workers",
        str(int(parallel_workers)),
        "--cuda-devices",
        str(cuda_devices),
        "--verify-each",
        "--seed",
        str(int(seed)),
        "--nx",
        str(int(fixed_runtime.get("nx", 512))),
        "--ny",
        str(int(fixed_runtime.get("ny", 512))),
        "--dx",
        str(float(fixed_runtime.get("dx", 0.1))),
        "--storage-mode",
        str(fixed_runtime.get("storage_mode", "memory")),
        "--beta-star",
        str(float(fixed_runtime.get("beta_star", 1.0))),
        "--beta-delta",
        str(float(fixed_runtime.get("beta_delta", 0.1))),
        "--ocr-mask-q",
        str(float(fixed_runtime.get("ocr_mask_q", 5.0))),
        "--homeostat-value-a-active",
        str(float(fixed_runtime.get("homeostat_value_a_active", 0.15))),
        "--case-manifest",
        str(case_manifest),
    ]
    if cases:
        matrix_cmd.extend(["--cases", ",".join(cases)])
    _run_cmd(
        cmd=matrix_cmd,
        cwd=ROOT,
        env=env,
        log_path=logs_root / f"{tag}.seed-{seed}.matrix.log",
    )
    matrix_root = _latest_subdir(matrix_out_parent)

    compare_cmd = [
        str(python_bin),
        str(compare_runner),
        "--matrix-root",
        str(matrix_root),
        "--out-dir",
        str(compare_out_parent),
    ]
    _run_cmd(
        cmd=compare_cmd,
        cwd=ROOT,
        env=env,
        log_path=logs_root / f"{tag}.seed-{seed}.compare.log",
    )
    compare_root = _latest_subdir(compare_out_parent)
    matrix_rows = _load_json(matrix_root / "iteration5_matrix_rows.json").get("rows")
    compare_rows = _load_json(compare_root / "iteration5_p13_p14_rows.json").get("rows")
    if not isinstance(matrix_rows, list):
        raise TypeError(f"Invalid matrix rows payload in {matrix_root}")
    if not isinstance(compare_rows, list):
        raise TypeError(f"Invalid compare rows payload in {compare_root}")
    return {
        "matrix_root": str(matrix_root),
        "compare_root": str(compare_root),
        "matrix_rows": matrix_rows,
        "compare_rows": compare_rows,
    }


def _compare_maps(compare_rows: list[dict[str, Any]]) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[str, dict[str, Any]]]:
    by_cell_case: dict[tuple[str, str], dict[str, Any]] = {}
    baselines: dict[str, dict[str, Any]] = {}
    for row in compare_rows:
        if not isinstance(row, dict):
            continue
        cell_id = str(row.get("cell_id"))
        case_id = str(row.get("case_id"))
        by_cell_case[(cell_id, case_id)] = row
        if case_id == "baseline-off":
            baselines[cell_id] = row
    return by_cell_case, baselines


def _matrix_by_run(matrix_rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in matrix_rows:
        if isinstance(row, dict):
            out[str(row.get("run_id"))] = row
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper-17 Phase-2 neighborhood search runner.")
    ap.add_argument(
        "--manifest",
        default="experiments/scripts/manifests/phase2_neighborhood_manifest_v1.json",
        help="Neighborhood manifest JSON path.",
    )
    ap.add_argument("--python-bin", default=str(ROOT / "venv" / "bin" / "python"))
    ap.add_argument(
        "--matrix-runner",
        default="experiments/scripts/run_v17_iteration5_matrix.py",
    )
    ap.add_argument(
        "--compare-runner",
        default="experiments/scripts/run_v17_iteration5_p13_p14_compare.py",
    )
    ap.add_argument("--out-dir", default="outputs/v17-v2-iter5-phase2-neighborhood")
    ap.add_argument("--parallel-workers", type=int, default=4)
    ap.add_argument("--cuda-devices", default="0,1,2,3")
    args = ap.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = (ROOT / manifest_path).resolve()
    manifest = _load_json(manifest_path)

    case_manifest_path = Path(str(manifest.get("candidate_case_manifest", "")))
    if not case_manifest_path.is_absolute():
        case_manifest_path = (ROOT / case_manifest_path).resolve()
    case_manifest = _load_json(case_manifest_path)
    case_entries = case_manifest.get("cases")
    if not isinstance(case_entries, list):
        raise TypeError("candidate_case_manifest.cases must be a list")
    case_ids = [str(c["case_id"]) for c in case_entries if isinstance(c, dict)]
    if "baseline-off" not in case_ids:
        raise ValueError("candidate_case_manifest must include baseline-off case")
    candidate_case_ids = [c for c in case_ids if c != "baseline-off"]

    fixed_runtime = manifest.get("fixed_runtime")
    strict_req = manifest.get("strict_clean_requirements")
    stage1 = manifest.get("stage1")
    stage2 = manifest.get("stage2")
    checkpoint = manifest.get("checkpoint_diagnostic")
    conditions = manifest.get("conditions")
    if not isinstance(fixed_runtime, dict):
        raise TypeError("manifest.fixed_runtime must be an object")
    if not isinstance(strict_req, dict):
        raise TypeError("manifest.strict_clean_requirements must be an object")
    if not isinstance(stage1, dict):
        raise TypeError("manifest.stage1 must be an object")
    if not isinstance(stage2, dict):
        raise TypeError("manifest.stage2 must be an object")
    if not isinstance(checkpoint, dict):
        raise TypeError("manifest.checkpoint_diagnostic must be an object")
    if not isinstance(conditions, list) or not conditions:
        raise ValueError("manifest.conditions must be a non-empty list")

    conditions_arg = _build_conditions_arg(conditions)
    cell_ids = [str(c["cell_id"]) for c in conditions]

    python_bin = Path(args.python_bin)
    if not python_bin.is_absolute():
        python_bin = (ROOT / python_bin).resolve()
    matrix_runner = Path(args.matrix_runner)
    if not matrix_runner.is_absolute():
        matrix_runner = (ROOT / matrix_runner).resolve()
    compare_runner = Path(args.compare_runner)
    if not compare_runner.is_absolute():
        compare_runner = (ROOT / compare_runner).resolve()

    run_root = (ROOT / args.out_dir / time.strftime("%Y%m%d-%H%M%S")).resolve()
    logs_root = run_root / "logs"
    logs_root.mkdir(parents=True, exist_ok=True)

    # Stage-1: cheap neighborhood filter (steps=120, seed=1)
    stage1_sel = stage1.get("selection_rule")
    if not isinstance(stage1_sel, dict):
        raise TypeError("manifest.stage1.selection_rule must be an object")
    stage1_steps = int(stage1.get("steps", 120))
    stage1_seed = int(stage1.get("seed", 1))
    max_promoted = int(stage1.get("max_promoted_cases", 2))
    stage1_delta_score_min = float(stage1_sel.get("delta_score_org_min", -0.05))
    stage1_delta_readback_gt = float(stage1_sel.get("delta_readback_score_gt", 0.05))

    print(f"[RUN] stage1 steps={stage1_steps} seed={stage1_seed} cases={len(case_ids)}", flush=True)
    stage1_out = _run_matrix_compare(
        run_root=run_root,
        tag="stage1",
        seed=stage1_seed,
        steps=stage1_steps,
        conditions_arg=conditions_arg,
        case_manifest=case_manifest_path,
        cases=case_ids,
        fixed_runtime=fixed_runtime,
        python_bin=python_bin,
        matrix_runner=matrix_runner,
        compare_runner=compare_runner,
        parallel_workers=args.parallel_workers,
        cuda_devices=args.cuda_devices,
        logs_root=logs_root,
    )
    stage1_matrix_by_run = _matrix_by_run(stage1_out["matrix_rows"])
    stage1_compare_by_cell_case, stage1_baselines = _compare_maps(stage1_out["compare_rows"])

    stage1_case_evals: list[dict[str, Any]] = []
    for case_id in candidate_case_ids:
        cell_records: list[dict[str, Any]] = []
        for cell_id in cell_ids:
            base = stage1_baselines.get(cell_id)
            cand = stage1_compare_by_cell_case.get((cell_id, case_id))
            if base is None or cand is None:
                raise RuntimeError(f"stage1 missing baseline/candidate row for cell={cell_id} case={case_id}")
            cand_run = stage1_matrix_by_run.get(str(cand.get("run_id")))
            if not isinstance(cand_run, dict):
                raise RuntimeError(f"stage1 missing matrix row for run={cand.get('run_id')}")
            base_score = _as_float(base.get("score_org"))
            base_readback = _as_float(base.get("readback_score"))
            cand_score = _as_float(cand.get("score_org"))
            cand_readback = _as_float(cand.get("readback_score"))
            if not all(_is_finite(v) for v in (base_score, base_readback, cand_score, cand_readback)):
                raise RuntimeError(f"stage1 non-finite values for cell={cell_id} case={case_id}")
            delta_score = cand_score - base_score
            delta_readback = cand_readback - base_readback
            strict_pass = _strict_pass(cand_run, strict_req)
            select_cell_pass = strict_pass and (delta_score >= stage1_delta_score_min) and (delta_readback > stage1_delta_readback_gt)
            cell_records.append(
                {
                    "cell_id": cell_id,
                    "delta_score_org": delta_score,
                    "delta_readback_score": delta_readback,
                    "strict_pass": strict_pass,
                    "select_cell_pass": select_cell_pass,
                }
            )
        min_delta_score = min(r["delta_score_org"] for r in cell_records)
        avg_delta_score = sum(r["delta_score_org"] for r in cell_records) / float(len(cell_records))
        min_delta_readback = min(r["delta_readback_score"] for r in cell_records)
        all_strict = all(r["strict_pass"] for r in cell_records)
        select_all_cells = all(r["select_cell_pass"] for r in cell_records)
        stage1_case_evals.append(
            {
                "case_id": case_id,
                "cell_records": cell_records,
                "all_strict_pass": all_strict,
                "select_all_cells_pass": select_all_cells,
                "min_delta_score_org": min_delta_score,
                "avg_delta_score_org": avg_delta_score,
                "min_delta_readback_score": min_delta_readback,
            }
        )

    stage1_case_evals.sort(
        key=lambda r: (
            1 if r["select_all_cells_pass"] else 0,
            r["min_delta_score_org"],
            r["avg_delta_score_org"],
            r["min_delta_readback_score"],
        ),
        reverse=True,
    )

    promoted = [r["case_id"] for r in stage1_case_evals if r["select_all_cells_pass"]][:max_promoted]
    promotion_mode = "ruleB_all_cells"
    if not promoted:
        fallback_pool = [
            r
            for r in stage1_case_evals
            if r["all_strict_pass"] and (r["min_delta_readback_score"] > stage1_delta_readback_gt)
        ]
        promoted = [r["case_id"] for r in fallback_pool[:max_promoted]]
        promotion_mode = str(stage1.get("fallback_policy_id", "fallback"))
    if not promoted:
        fallback_pool2 = [r for r in stage1_case_evals if r["all_strict_pass"]]
        promoted = [r["case_id"] for r in fallback_pool2[:1]]
        promotion_mode = f"{str(stage1.get('fallback_policy_id', 'fallback'))}_strict_only"

    print(f"[INFO] promoted_cases={promoted} mode={promotion_mode}", flush=True)

    # Stage-2: robust horizon/seed verification for promoted cases
    stage2_steps = int(stage2.get("steps", 600))
    stage2_seeds_raw = stage2.get("seeds")
    if not isinstance(stage2_seeds_raw, list) or not stage2_seeds_raw:
        raise ValueError("manifest.stage2.seeds must be a non-empty list")
    stage2_seeds = [int(s) for s in stage2_seeds_raw]
    stage2_ruleA = stage2.get("ruleA")
    stage2_ruleB = stage2.get("ruleB")
    if not isinstance(stage2_ruleA, dict) or not isinstance(stage2_ruleB, dict):
        raise TypeError("manifest.stage2.ruleA and manifest.stage2.ruleB must be objects")
    rA_score_min = float(stage2_ruleA.get("delta_score_org_min", 0.0))
    rA_readback_gt = float(stage2_ruleA.get("delta_readback_score_gt", 0.05))
    rB_score_min = float(stage2_ruleB.get("delta_score_org_min", -0.05))
    rB_readback_gt = float(stage2_ruleB.get("delta_readback_score_gt", 0.05))

    stage2_roots: dict[int, dict[str, str]] = {}
    stage2_records: list[dict[str, Any]] = []
    stage2_cases = ["baseline-off"] + promoted
    for seed in stage2_seeds:
        print(f"[RUN] stage2 steps={stage2_steps} seed={seed} promoted={promoted}", flush=True)
        out = _run_matrix_compare(
            run_root=run_root,
            tag="stage2",
            seed=seed,
            steps=stage2_steps,
            conditions_arg=conditions_arg,
            case_manifest=case_manifest_path,
            cases=stage2_cases,
            fixed_runtime=fixed_runtime,
            python_bin=python_bin,
            matrix_runner=matrix_runner,
            compare_runner=compare_runner,
            parallel_workers=args.parallel_workers,
            cuda_devices=args.cuda_devices,
            logs_root=logs_root,
        )
        stage2_roots[seed] = {
            "matrix_root": out["matrix_root"],
            "compare_root": out["compare_root"],
        }
        matrix_by_run = _matrix_by_run(out["matrix_rows"])
        by_cell_case, baselines = _compare_maps(out["compare_rows"])
        for case_id in promoted:
            for cell_id in cell_ids:
                base = baselines.get(cell_id)
                cand = by_cell_case.get((cell_id, case_id))
                if base is None or cand is None:
                    raise RuntimeError(f"stage2 missing baseline/candidate for seed={seed} cell={cell_id} case={case_id}")
                cand_matrix = matrix_by_run.get(str(cand.get("run_id")))
                if not isinstance(cand_matrix, dict):
                    raise RuntimeError(f"stage2 missing matrix row for run={cand.get('run_id')}")
                base_score = _as_float(base.get("score_org"))
                base_readback = _as_float(base.get("readback_score"))
                cand_score = _as_float(cand.get("score_org"))
                cand_readback = _as_float(cand.get("readback_score"))
                if not all(_is_finite(v) for v in (base_score, base_readback, cand_score, cand_readback)):
                    raise RuntimeError(f"stage2 non-finite values seed={seed} cell={cell_id} case={case_id}")
                delta_score = cand_score - base_score
                delta_readback = cand_readback - base_readback
                strict_pass = _strict_pass(cand_matrix, strict_req)
                ruleA = (delta_score >= rA_score_min) and (delta_readback > rA_readback_gt)
                ruleB = (delta_score >= rB_score_min) and (delta_readback > rB_readback_gt)
                stage2_records.append(
                    {
                        "seed": seed,
                        "cell_id": cell_id,
                        "case_id": case_id,
                        "delta_score_org": delta_score,
                        "delta_readback_score": delta_readback,
                        "strict_pass": strict_pass,
                        "ruleA_pass": ruleA,
                        "ruleB_pass": ruleB,
                        "overall_ruleA_pass": strict_pass and ruleA,
                        "overall_ruleB_pass": strict_pass and ruleB,
                    }
                )

    stage2_summary: dict[str, Any] = {}
    for case_id in promoted:
        case_rows = [r for r in stage2_records if r["case_id"] == case_id]
        by_cell: dict[str, dict[str, Any]] = {}
        for cell_id in cell_ids:
            rows = [r for r in case_rows if r["cell_id"] == cell_id]
            by_cell[cell_id] = {
                "n": len(rows),
                "strict_pass_n": sum(1 for r in rows if r["strict_pass"]),
                "ruleA_pass_n": sum(1 for r in rows if r["ruleA_pass"]),
                "ruleB_pass_n": sum(1 for r in rows if r["ruleB_pass"]),
                "overall_ruleA_pass_n": sum(1 for r in rows if r["overall_ruleA_pass"]),
                "overall_ruleB_pass_n": sum(1 for r in rows if r["overall_ruleB_pass"]),
                "delta_score_org_min": min(r["delta_score_org"] for r in rows) if rows else None,
                "delta_score_org_max": max(r["delta_score_org"] for r in rows) if rows else None,
                "delta_readback_score_min": min(r["delta_readback_score"] for r in rows) if rows else None,
                "delta_readback_score_max": max(r["delta_readback_score"] for r in rows) if rows else None,
            }
        stage2_summary[case_id] = {
            "by_cell": by_cell,
            "all_cells_all_seeds_ruleA": all(
                r["overall_ruleA_pass"] for r in case_rows
            )
            if case_rows
            else False,
            "all_cells_all_seeds_ruleB": all(
                r["overall_ruleB_pass"] for r in case_rows
            )
            if case_rows
            else False,
        }

    # Checkpoint diagnostic: score_org/readback curve over steps for top promoted case(s)
    checkpoint_records: list[dict[str, Any]] = []
    checkpoint_roots: dict[int, dict[str, str]] = {}
    diag_enabled = bool(checkpoint.get("enabled", False))
    if diag_enabled and promoted:
        diag_seed = int(checkpoint.get("seed", 1))
        diag_steps_raw = checkpoint.get("steps")
        if not isinstance(diag_steps_raw, list) or not diag_steps_raw:
            raise ValueError("checkpoint_diagnostic.steps must be a non-empty list when enabled")
        diag_steps = [int(s) for s in diag_steps_raw]
        diag_cases = promoted[: int(checkpoint.get("max_cases", 1))]
        diag_case_list = ["baseline-off"] + diag_cases
        for step in diag_steps:
            print(f"[RUN] checkpoint steps={step} seed={diag_seed} cases={diag_cases}", flush=True)
            out = _run_matrix_compare(
                run_root=run_root,
                tag=f"checkpoint-step{step}",
                seed=diag_seed,
                steps=step,
                conditions_arg=conditions_arg,
                case_manifest=case_manifest_path,
                cases=diag_case_list,
                fixed_runtime=fixed_runtime,
                python_bin=python_bin,
                matrix_runner=matrix_runner,
                compare_runner=compare_runner,
                parallel_workers=args.parallel_workers,
                cuda_devices=args.cuda_devices,
                logs_root=logs_root,
            )
            checkpoint_roots[step] = {
                "matrix_root": out["matrix_root"],
                "compare_root": out["compare_root"],
            }
            matrix_by_run = _matrix_by_run(out["matrix_rows"])
            by_cell_case, baselines = _compare_maps(out["compare_rows"])
            for case_id in diag_cases:
                for cell_id in cell_ids:
                    base = baselines.get(cell_id)
                    cand = by_cell_case.get((cell_id, case_id))
                    if base is None or cand is None:
                        raise RuntimeError(f"checkpoint missing baseline/candidate for step={step} cell={cell_id} case={case_id}")
                    cand_matrix = matrix_by_run.get(str(cand.get("run_id")))
                    if not isinstance(cand_matrix, dict):
                        raise RuntimeError(f"checkpoint missing matrix row for run={cand.get('run_id')}")
                    base_score = _as_float(base.get("score_org"))
                    base_readback = _as_float(base.get("readback_score"))
                    cand_score = _as_float(cand.get("score_org"))
                    cand_readback = _as_float(cand.get("readback_score"))
                    if not all(_is_finite(v) for v in (base_score, base_readback, cand_score, cand_readback)):
                        raise RuntimeError(f"checkpoint non-finite values step={step} cell={cell_id} case={case_id}")
                    checkpoint_records.append(
                        {
                            "step": step,
                            "seed": diag_seed,
                            "cell_id": cell_id,
                            "case_id": case_id,
                            "delta_score_org": cand_score - base_score,
                            "delta_readback_score": cand_readback - base_readback,
                            "strict_pass": _strict_pass(cand_matrix, strict_req),
                        }
                    )

    report = {
        "manifest_id": str(manifest.get("manifest_id", "")),
        "manifest_path": str(manifest_path),
        "candidate_case_manifest": str(case_manifest_path),
        "strict_clean_requirements": strict_req,
        "stage1": {
            "steps": stage1_steps,
            "seed": stage1_seed,
            "matrix_root": stage1_out["matrix_root"],
            "compare_root": stage1_out["compare_root"],
            "selection_rule": stage1_sel,
            "max_promoted_cases": max_promoted,
            "promotion_mode": promotion_mode,
            "promoted_case_ids": promoted,
            "case_evaluations": stage1_case_evals,
        },
        "stage2": {
            "steps": stage2_steps,
            "seeds": stage2_seeds,
            "ruleA": stage2_ruleA,
            "ruleB": stage2_ruleB,
            "stage_roots_by_seed": stage2_roots,
            "records": stage2_records,
            "summary_by_case": stage2_summary,
        },
        "checkpoint_diagnostic": {
            "enabled": diag_enabled,
            "config": checkpoint,
            "stage_roots_by_step": checkpoint_roots,
            "records": checkpoint_records,
        },
    }
    (run_root / "phase2_neighborhood_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(f"[DONE] phase2_neighborhood_root={run_root}")
    print(f"[DONE] phase2_neighborhood_report={run_root / 'phase2_neighborhood_report.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
