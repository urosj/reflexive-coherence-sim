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


def _is_true(value: Any) -> bool:
    return bool(value)


def _as_float(value: Any, default: float = float("nan")) -> float:
    try:
        out = float(value)
    except Exception:
        return default
    return out


def _is_finite(value: float) -> bool:
    return math.isfinite(value)


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper-17 Phase-2 Step-1 robust seed check runner.")
    ap.add_argument(
        "--manifest",
        default="experiments/scripts/manifests/phase2_manifest_v1.json",
        help="Phase-2 manifest JSON path.",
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
    ap.add_argument("--out-dir", default="outputs/v17-v2-iter5-phase2-step1")
    ap.add_argument("--parallel-workers", type=int, default=4)
    ap.add_argument("--cuda-devices", default="0,1,2,3")
    args = ap.parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.is_absolute():
        manifest_path = (ROOT / manifest_path).resolve()
    manifest = _load_json(manifest_path)

    fixed_runtime = manifest.get("fixed_runtime")
    strict_req = manifest.get("strict_clean_requirements")
    promotion = manifest.get("promotion_rule")
    if not isinstance(fixed_runtime, dict):
        raise TypeError("manifest.fixed_runtime must be an object")
    if not isinstance(strict_req, dict):
        raise TypeError("manifest.strict_clean_requirements must be an object")
    if not isinstance(promotion, dict):
        raise TypeError("manifest.promotion_rule must be an object")

    conditions = manifest.get("conditions")
    seeds = manifest.get("seeds_step1")
    horizons = manifest.get("horizons")
    case_manifest_rel = manifest.get("winner_case_manifest")
    winner_case_id = manifest.get("winner_case_id")
    if not isinstance(conditions, list) or not conditions:
        raise ValueError("manifest.conditions must be a non-empty list")
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("manifest.seeds_step1 must be a non-empty list")
    if not isinstance(horizons, dict):
        raise ValueError("manifest.horizons must be an object")
    if not isinstance(case_manifest_rel, str) or not case_manifest_rel:
        raise ValueError("manifest.winner_case_manifest must be a non-empty string")
    if not isinstance(winner_case_id, str) or not winner_case_id:
        raise ValueError("manifest.winner_case_id must be a non-empty string")

    robust_steps = int(horizons.get("step1_robust", 600))
    conditions_arg = _build_conditions_arg(conditions)
    case_manifest = Path(case_manifest_rel)
    if not case_manifest.is_absolute():
        case_manifest = (ROOT / case_manifest).resolve()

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
    matrix_roots: dict[int, str] = {}
    compare_roots: dict[int, str] = {}

    env = dict(os.environ)
    for seed_raw in seeds:
        seed = int(seed_raw)
        matrix_out_parent = run_root / f"matrix-seed-{seed}"
        compare_out_parent = run_root / f"compare-seed-{seed}"

        matrix_cmd = [
            str(python_bin),
            str(matrix_runner),
            "--out-dir",
            str(matrix_out_parent),
            "--conditions",
            conditions_arg,
            "--steps",
            str(robust_steps),
            "--snapshot-interval",
            str(int(fixed_runtime.get("snapshot_interval", 50))),
            "--field-interval",
            str(int(fixed_runtime.get("field_interval", 1))),
            "--field-downsample",
            str(int(fixed_runtime.get("field_downsample", 2))),
            "--parallel-workers",
            str(int(args.parallel_workers)),
            "--cuda-devices",
            str(args.cuda_devices),
            "--verify-each",
            "--seed",
            str(seed),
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
        _run_cmd(
            cmd=matrix_cmd,
            cwd=ROOT,
            env=env,
            log_path=logs_root / f"seed-{seed}.matrix.log",
        )
        matrix_root = _latest_subdir(matrix_out_parent)
        matrix_roots[seed] = str(matrix_root)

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
            log_path=logs_root / f"seed-{seed}.compare.log",
        )
        compare_root = _latest_subdir(compare_out_parent)
        compare_roots[seed] = str(compare_root)

    records: list[dict[str, Any]] = []
    by_cell: dict[str, list[dict[str, Any]]] = {}
    sat_limit = float(strict_req.get("max_homeostat_saturation_fraction", 0.1))
    cap_limit = float(strict_req.get("max_domain_cap_hit_fraction", 0.0))
    required_validity = str(strict_req.get("homeostat_validity", "valid"))
    req_frg_clean = bool(strict_req.get("frg_envelope_clean", True))
    req_hs_clean = bool(strict_req.get("homeostat_envelope_clean", True))
    delta_score_min = float(promotion.get("delta_score_org_min", 0.0))
    delta_readback_gt = float(promotion.get("delta_readback_score_gt", 0.05))

    for seed_raw in seeds:
        seed = int(seed_raw)
        matrix_rows_payload = _load_json(Path(matrix_roots[seed]) / "iteration5_matrix_rows.json")
        compare_rows_payload = _load_json(Path(compare_roots[seed]) / "iteration5_p13_p14_rows.json")
        matrix_rows = matrix_rows_payload.get("rows")
        compare_rows = compare_rows_payload.get("rows")
        if not isinstance(matrix_rows, list):
            raise TypeError(f"Invalid matrix rows payload for seed {seed}")
        if not isinstance(compare_rows, list):
            raise TypeError(f"Invalid compare rows payload for seed {seed}")

        matrix_by_run = {str(r.get("run_id")): r for r in matrix_rows if isinstance(r, dict)}
        compare_by_cell_case: dict[tuple[str, str], dict[str, Any]] = {}
        for row in compare_rows:
            if not isinstance(row, dict):
                continue
            key = (str(row.get("cell_id")), str(row.get("case_id")))
            compare_by_cell_case[key] = row

        for cond in conditions:
            cell_id = str(cond["cell_id"])
            base = compare_by_cell_case.get((cell_id, "baseline-off"))
            win = compare_by_cell_case.get((cell_id, winner_case_id))
            if base is None or win is None:
                raise RuntimeError(f"seed={seed} cell={cell_id}: missing baseline/winner row in compare output")
            base_run_id = str(base.get("run_id"))
            win_run_id = str(win.get("run_id"))
            win_matrix = matrix_by_run.get(win_run_id)
            if not isinstance(win_matrix, dict):
                raise RuntimeError(f"seed={seed} run={win_run_id}: missing winner row in matrix output")

            base_score_org = _as_float(base.get("score_org"))
            base_readback = _as_float(base.get("readback_score"))
            win_score_org = _as_float(win.get("score_org"))
            win_readback = _as_float(win.get("readback_score"))
            if not all(_is_finite(v) for v in (base_score_org, base_readback, win_score_org, win_readback)):
                raise RuntimeError(f"seed={seed} cell={cell_id}: non-finite score/readback values")

            delta_score_org = win_score_org - base_score_org
            delta_readback = win_readback - base_readback

            frg_clean = _is_true(win_matrix.get("frg_envelope_clean"))
            hs_clean = _is_true(win_matrix.get("homeostat_envelope_clean"))
            hs_validity = str(win_matrix.get("homeostat_validity"))
            sat = _as_float(win_matrix.get("homeostat_saturation_fraction"), default=float("inf"))
            cap_hit = _as_float(win_matrix.get("domain_cap_hit_fraction"), default=float("inf"))
            strict_pass = (
                (frg_clean == req_frg_clean)
                and (hs_clean == req_hs_clean)
                and (hs_validity == required_validity)
                and (sat <= sat_limit)
                and (cap_hit <= cap_limit)
            )
            rule_a_pass = (delta_score_org >= delta_score_min) and (delta_readback > delta_readback_gt)
            overall_pass = strict_pass and rule_a_pass

            rec = {
                "seed": seed,
                "cell_id": cell_id,
                "baseline_case_id": "baseline-off",
                "winner_case_id": winner_case_id,
                "baseline_run_id": base_run_id,
                "winner_run_id": win_run_id,
                "score_org_baseline": base_score_org,
                "score_org_winner": win_score_org,
                "delta_score_org": delta_score_org,
                "readback_score_baseline": base_readback,
                "readback_score_winner": win_readback,
                "delta_readback_score": delta_readback,
                "frg_envelope_clean": frg_clean,
                "homeostat_envelope_clean": hs_clean,
                "homeostat_validity": hs_validity,
                "homeostat_saturation_fraction": sat,
                "domain_cap_hit_fraction": cap_hit,
                "strict_pass": strict_pass,
                "ruleA_pass": rule_a_pass,
                "overall_pass": overall_pass,
                "matrix_root": matrix_roots[seed],
                "compare_root": compare_roots[seed],
            }
            records.append(rec)
            by_cell.setdefault(cell_id, []).append(rec)

    records.sort(key=lambda r: (str(r["cell_id"]), int(r["seed"])))
    per_cell_summary: dict[str, dict[str, Any]] = {}
    for cell_id, cell_rows in sorted(by_cell.items()):
        pass_count = sum(1 for r in cell_rows if r["overall_pass"])
        strict_count = sum(1 for r in cell_rows if r["strict_pass"])
        rule_count = sum(1 for r in cell_rows if r["ruleA_pass"])
        per_cell_summary[cell_id] = {
            "n": len(cell_rows),
            "strict_pass_n": strict_count,
            "ruleA_pass_n": rule_count,
            "overall_pass_n": pass_count,
            "all_overall_pass": pass_count == len(cell_rows),
            "delta_score_org_min": min(r["delta_score_org"] for r in cell_rows),
            "delta_score_org_max": max(r["delta_score_org"] for r in cell_rows),
            "delta_readback_score_min": min(r["delta_readback_score"] for r in cell_rows),
            "delta_readback_score_max": max(r["delta_readback_score"] for r in cell_rows),
        }

    overall_pass = all(r["overall_pass"] for r in records) if records else False
    summary = {
        "n_records": len(records),
        "overall_pass": overall_pass,
        "per_cell": per_cell_summary,
    }

    out_payload = {
        "manifest_id": str(manifest.get("manifest_id", "")),
        "manifest_path": str(manifest_path),
        "promotion_rule_id": str(promotion.get("policy_id", "")),
        "step": "phase2_step1_robust_seed_check",
        "steps_horizon": robust_steps,
        "seeds": [int(s) for s in seeds],
        "winner_case_id": winner_case_id,
        "strict_clean_requirements": strict_req,
        "promotion_rule": promotion,
        "matrix_roots_by_seed": matrix_roots,
        "compare_roots_by_seed": compare_roots,
        "summary": summary,
        "records": records,
    }
    (run_root / "phase2_step1_report.json").write_text(
        json.dumps(out_payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(f"[DONE] phase2_step1_root={run_root}")
    print(f"[DONE] phase2_step1_report={run_root / 'phase2_step1_report.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
