#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"
HARNESS = ROOT / "experiments/scripts/p29_run_step7_replay_harness.py"
STEP8 = ROOT / "experiments/scripts/p29_analyze_step8_g0_g2.py"
STEP9 = ROOT / "experiments/scripts/p29_analyze_step9_g3_g4_region_gates.py"
STEP10 = ROOT / "experiments/scripts/p29_analyze_step10_g5_g6_persistence_retuning.py"
STEP11 = ROOT / "experiments/scripts/p29_build_step11_initial_panel_summary.py"

DEFAULT_OUT_ROOT = ROOT / "outputs/p29/step13-g3-g4-search-matrix-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p29_step13_g3_g4_search_matrix_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Paper 29 Step 13 G3/G4 aftereffect search matrix.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT)
    parser.add_argument("--summary-path", type=Path, default=DEFAULT_SUMMARY)
    parser.add_argument("--targets", nargs="+", default=["east_organelle_pressure_baffle", "east_organelle_moderate_membrane"])
    parser.add_argument("--pulse-fractions", type=float, nargs="+", default=[0.025, 0.05, 0.10])
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701, 2702, 2703])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--headless-steps", type=int, default=600)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--skip-completed", action="store_true", help="Reuse rows with an existing Step-11 summary instead of rerunning them.")
    parser.add_argument("--max-row-workers", type=int, default=1, help="Rows are GPU-heavy; keep 1 when using --stage-parallel.")
    parser.add_argument("--stage-parallel", action="store_true", default=True)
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


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _slug(value: str) -> str:
    return value.replace(".", "p").replace("-", "_").replace("/", "_")


def _run_cmd(cmd: list[str], *, log_path: Path, execute: bool) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "command": cmd,
        "log_path": _rel(log_path),
        "status": "dry_run" if not execute else "pending",
    }
    if not execute:
        return entry
    log_path.parent.mkdir(parents=True, exist_ok=True)
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry.update(
        {
            "returncode": proc.returncode,
            "wall_seconds": round(time.time() - start, 3),
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _row_id(target: str, pulse: float, seed: int) -> str:
    return f"{_slug(target)}__pulse{_slug(f'{pulse:.3f}')}__seed{seed}"


def _row_commands(
    *,
    row_dir: Path,
    target: str,
    pulse: float,
    seed: int,
    args: argparse.Namespace,
) -> dict[str, list[str]]:
    manifest = row_dir / "p29_step7_replay_harness_manifest_v1.json"
    step8_summary = row_dir / "step8-g0-g2/p29_step8_g0_g2_summary_v1.json"
    step9_summary = row_dir / "step9-g3-g4/p29_step9_g3_g4_summary_v1.json"
    step10_summary = row_dir / "step10-g5-g6/p29_step10_g5_g6_summary_v1.json"
    harness_cmd = [
        str(PYTHON),
        str(HARNESS),
        "--out-root",
        str(row_dir),
        "--seeds",
        str(seed),
        "--headless-steps",
        str(args.headless_steps),
        "--field-interval",
        str(args.field_interval),
        "--cuda-devices",
        *[str(device) for device in args.cuda_devices],
        "--target-region",
        target,
        "--pulse-fraction",
        str(pulse),
        "--include-no-exposure",
        "--include-sham",
        "--include-reset-replay",
        "--allow-overwrite",
    ]
    if args.stage_parallel:
        harness_cmd.append("--stage-parallel")
    if args.execute:
        harness_cmd.append("--execute")
    return {
        "harness": harness_cmd,
        "step8": [
            str(PYTHON),
            str(STEP8),
            "--manifest",
            str(manifest),
            "--out-dir",
            str(row_dir / "step8-g0-g2"),
            "--summary-path",
            str(step8_summary),
        ],
        "step9": [
            str(PYTHON),
            str(STEP9),
            "--manifest",
            str(manifest),
            "--out-dir",
            str(row_dir / "step9-g3-g4"),
            "--summary-path",
            str(step9_summary),
            "--target-regions",
            target,
        ],
        "step10": [
            str(PYTHON),
            str(STEP10),
            "--step8-summary",
            str(step8_summary),
            "--step9-summary",
            str(step9_summary),
            "--out-dir",
            str(row_dir / "step10-g5-g6"),
            "--summary-path",
            str(step10_summary),
        ],
        "step11": [
            "python3",
            str(STEP11),
            "--manifest",
            str(manifest),
            "--step8-summary",
            str(step8_summary),
            "--step9-summary",
            str(step9_summary),
            "--step10-summary",
            str(step10_summary),
            "--out-dir",
            str(row_dir),
            "--summary-path",
            str(row_dir / "p29_step11_initial_aftereffect_panel_summary_v1.json"),
        ],
    }


def _run_row(target: str, pulse: float, seed: int, args: argparse.Namespace) -> dict[str, Any]:
    row_id = _row_id(target, pulse, seed)
    row_dir = _repo_path(args.out_root) / row_id
    row_dir.mkdir(parents=True, exist_ok=True)
    summary_path = row_dir / "p29_step11_initial_aftereffect_panel_summary_v1.json"
    step9_path = row_dir / "step9-g3-g4/p29_step9_g3_g4_summary_v1.json"
    if args.skip_completed and summary_path.exists():
        row = _summarize_row(
            row_id=row_id,
            target=target,
            pulse=pulse,
            seed=seed,
            row_dir=row_dir,
            stages={"resume": {"status": "skipped_completed", "summary_path": _rel(summary_path)}},
        )
        return row
    commands = _row_commands(row_dir=row_dir, target=target, pulse=pulse, seed=seed, args=args)
    stages = {}
    for stage, cmd in commands.items():
        stages[stage] = _run_cmd(cmd, log_path=row_dir / "logs" / f"{stage}.log", execute=args.execute)
        if args.execute and stages[stage].get("status") == "fail":
            break
    return _summarize_row(row_id=row_id, target=target, pulse=pulse, seed=seed, row_dir=row_dir, stages=stages)


def _summarize_row(
    *,
    row_id: str,
    target: str,
    pulse: float,
    seed: int,
    row_dir: Path,
    stages: dict[str, Any],
) -> dict[str, Any]:
    summary_path = row_dir / "p29_step11_initial_aftereffect_panel_summary_v1.json"
    step9_path = row_dir / "step9-g3-g4/p29_step9_g3_g4_summary_v1.json"
    row_summary: dict[str, Any] = {}
    if summary_path.exists():
        step11 = _load_json(summary_path)
        row_summary["step11_verdict"] = step11.get("verdict", {}).get("status")
        row_summary["claim_ceiling"] = step11.get("claim_ceiling")
        row_summary["g_ladder_status"] = step11.get("g_ladder_status")
        row_summary["acceptance_passed"] = step11.get("acceptance_passed")
    if step9_path.exists():
        step9 = _load_json(step9_path)
        row_summary["G3_emitted_count"] = step9.get("aggregate", {}).get("G3_emitted_count")
        row_summary["G4_emitted_count"] = step9.get("aggregate", {}).get("G4_emitted_count")
        row_summary["G3_G4_rows"] = [
            {
                "target_region": row.get("target_region"),
                "G3_gate_status": (row.get("shifted_local_null") or {}).get("G3_gate_status"),
                "target_minus_shifted_C_response_delta": (row.get("shifted_local_null") or {}).get("target_minus_shifted_C_response_delta"),
                "G4_gate_status": row.get("G4_gate_status"),
                "target_minus_max_active_null_C_response_delta": row.get("target_minus_max_active_null_C_response_delta"),
            }
            for row in step9.get("rows", [])
        ]
    return {
        "row_id": row_id,
        "target_region": target,
        "pulse_fraction": pulse,
        "seed": seed,
        "row_dir": _rel(row_dir),
        "stages": stages,
        "summary": row_summary,
    }


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    rows = payload.get("rows", [])
    lines = [
        "# P29 Step 13 - G3/G4 Aftereffect Search Matrix",
        "",
        "## Verdict",
        "",
        f"`{payload['verdict']['status']}`",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## Matrix",
        "",
        f"- rows planned: `{payload['aggregate']['row_count']}`",
        f"- rows executed: `{payload['aggregate']['executed_row_count']}`",
        f"- G3 rows: `{payload['aggregate']['G3_emitted_row_count']}`",
        f"- G4 rows: `{payload['aggregate']['G4_emitted_row_count']}`",
        "",
    ]
    if rows:
        lines.append("## Rows")
        lines.append("")
        for row in rows:
            summary = row.get("summary", {})
            lines.append(
                f"- `{row['row_id']}`: target=`{row['target_region']}`, pulse=`{row['pulse_fraction']}`, "
                f"seed=`{row['seed']}`, G3=`{summary.get('G3_emitted_count')}`, G4=`{summary.get('G4_emitted_count')}`"
            )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    summary_path = _repo_path(args.summary_path)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)
    if args.execute and args.max_row_workers > 1 and args.stage_parallel:
        raise ValueError("--max-row-workers > 1 cannot be combined with --stage-parallel")

    matrix = [(target, float(pulse), int(seed)) for target in args.targets for pulse in args.pulse_fractions for seed in args.seeds]
    rows = []
    if args.max_row_workers > 1 and args.execute:
        with ThreadPoolExecutor(max_workers=args.max_row_workers) as executor:
            futures = [executor.submit(_run_row, target, pulse, seed, args) for target, pulse, seed in matrix]
            for future in as_completed(futures):
                rows.append(future.result())
    else:
        for target, pulse, seed in matrix:
            rows.append(_run_row(target, pulse, seed, args))
    rows.sort(key=lambda row: (row["target_region"], row["pulse_fraction"], row["seed"]))

    executed = [
        row
        for row in rows
        if any(stage.get("status") in {"pass", "skipped_completed"} for stage in row.get("stages", {}).values())
    ]
    g3_rows = [row for row in rows if (row.get("summary") or {}).get("G3_emitted_count", 0)]
    g4_rows = [row for row in rows if (row.get("summary") or {}).get("G4_emitted_count", 0)]
    if not args.execute:
        verdict = {
            "status": "step13_matrix_defined_not_executed",
            "interpretation": "The Step 13 G3/G4 search matrix is defined as a dry run. No evidence is emitted.",
        }
    elif g4_rows:
        verdict = {
            "status": "step13_g4_candidates_found",
            "interpretation": "At least one search row emitted G4 active-null-replicated aftereffect evidence. G5/G6 remain blocked until a later step explicitly extends the protocol.",
        }
    elif g3_rows:
        verdict = {
            "status": "step13_g3_only_candidates_found",
            "interpretation": "At least one search row emitted G3 region-specific evidence, but no row emitted G4 active-null replication.",
        }
    else:
        verdict = {
            "status": "step13_no_g3_g4_candidates_found",
            "interpretation": "The executed search rows did not emit G3 or G4 under the declared gates.",
        }
    payload = {
        "schema_name": "P29Step13G3G4SearchMatrixSummary",
        "schema_version": "1.0.0",
        "step": "29A_step13",
        "date": "2026-05-13",
        "verdict": verdict,
        "matrix_contract": {
            "scope": "G0-G4 only",
            "blocked": ["G5", "G6", "G7", "candidate_geometric_learning_without_G4"],
            "targets": args.targets,
            "pulse_fractions": args.pulse_fractions,
            "seeds": args.seeds,
            "envelope": "E1_p21e_dt_drop_adaptive_homeostat_i3",
            "primary_ranking": "G4 target-minus-max-eligible-active-null margin",
            "secondary_ranking": "G3 target-minus-shifted/local-null margin",
        },
        "aggregate": {
            "row_count": len(rows),
            "executed_row_count": len(executed),
            "G3_emitted_row_count": len(g3_rows),
            "G4_emitted_row_count": len(g4_rows),
        },
        "rows": rows,
        "artifact_hashes": {
            _rel(HARNESS): _sha256(HARNESS),
            _rel(STEP8): _sha256(STEP8),
            _rel(STEP9): _sha256(STEP9),
            _rel(STEP10): _sha256(STEP10),
            _rel(STEP11): _sha256(STEP11),
        },
    }
    _write_json(summary_path, payload)
    _write_json(out_root / "p29_step13_g3_g4_search_matrix_summary_v1.json", payload)
    _write_markdown(out_root / "p29_step13_g3_g4_search_matrix_summary.md", payload)
    print(f"[P29_STEP13] summary={_rel(summary_path)} status={verdict['status']} rows={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
