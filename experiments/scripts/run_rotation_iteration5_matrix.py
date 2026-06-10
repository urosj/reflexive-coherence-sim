#!/usr/bin/env python3
"""Run Paper-16 Iteration-5 rotation matrix (v17, TierC wrapper)."""

from __future__ import annotations

import argparse
import json
import hashlib
from pathlib import Path
import shlex
import subprocess
import sys
from typing import Any

if __package__ in (None, ""):
    _SCRIPT_DIR = Path(__file__).resolve().parent
    if str(_SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(_SCRIPT_DIR))
    from rotation_v1_presets import (  # type: ignore
        CANONICAL_PRESETS,
        RotationMatrixCase,
        build_rotation_matrix_cases,
    )
else:
    from .rotation_v1_presets import (
        CANONICAL_PRESETS,
        RotationMatrixCase,
        build_rotation_matrix_cases,
    )


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--python-bin", default="venv/bin/python")
    ap.add_argument("--sim-script", default="simulations/active/simulation-v17-cuda.py")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=512)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--snapshot-interval", type=int, default=100)
    ap.add_argument("--storage-mode", default="memory")
    ap.add_argument("--field-interval", type=int, default=1)
    ap.add_argument("--field-downsample", type=int, default=2)
    ap.add_argument("--beta-star", type=float, default=1.0)
    ap.add_argument("--beta-delta", type=float, default=0.1)
    ap.add_argument("--ocr-mask-q", type=float, default=5.0)
    ap.add_argument(
        "--conditions",
        default=(
            "blob,"
            "cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,"
            "cell-1=outputs/landscapes/cell-1-nx512/init_field.npz"
        ),
        help="Comma-separated condition list: 'blob' or '<name>=<init_field.npz>'.",
    )
    ap.add_argument("--warmup-steps", default="100,200")
    ap.add_argument("--omegas", default="0.5")
    ap.add_argument("--sigmas", default="0.05,0.08")
    ap.add_argument("--memory-gammas", default="0.05,0.10")
    ap.add_argument("--include-r2b", action="store_true")
    ap.add_argument(
        "--common-sim-extra-args",
        default="--closure-mode soft --nonlocal-mode off --domain-mode fixed",
        help="Always appended before per-condition/per-case flags.",
    )
    ap.add_argument("--out-dir", default="outputs/v17-iter5-rotation-matrix")
    ap.add_argument("--skip-summarize", action="store_true")
    ap.add_argument("--rotation-mode-mismatch-allowed", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    return ap.parse_args()


def _hash_jsonish(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _sha256_file(path: str | None) -> str | None:
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        return None
    h = hashlib.sha256()
    with p.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _run(cmd: list[str], *, cwd: Path, log_path: Path) -> None:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSee: {log_path}")


def _parse_float_list(raw: str) -> list[float]:
    out = []
    for part in raw.split(","):
        s = part.strip()
        if not s:
            continue
        out.append(float(s))
    return out


def _parse_int_list(raw: str) -> list[int]:
    out = []
    for part in raw.split(","):
        s = part.strip()
        if not s:
            continue
        out.append(int(s))
    return out


def _parse_conditions(raw: str, root_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for part in raw.split(","):
        token = part.strip()
        if not token:
            continue
        if token == "blob":
            out.append({"name": "blob", "init_field": None})
            continue
        if "=" not in token:
            raise ValueError(
                f"Invalid condition token '{token}'. Use 'blob' or '<name>=<init_field.npz>'."
            )
        name, init_field = token.split("=", 1)
        cond_name = name.strip()
        init_path = (root_dir / init_field.strip()).resolve()
        if not init_path.exists():
            raise FileNotFoundError(f"Condition '{cond_name}' init-field missing: {init_path}")
        out.append({"name": cond_name, "init_field": str(init_path)})
    if not out:
        raise ValueError("No conditions parsed.")
    return out


def _condition_extra_args(condition: dict[str, Any]) -> str:
    init_field = condition.get("init_field")
    if not init_field:
        return "--init-mode blob"
    return (
        "--init-mode field "
        f"--init-field {shlex.quote(str(init_field))} "
        "--init-field-key C0 "
        "--init-flux-hints off"
    )


def _build_run_matrix(args: argparse.Namespace) -> list[RotationMatrixCase]:
    warmup_steps = _parse_int_list(args.warmup_steps)
    omegas = _parse_float_list(args.omegas)
    sigmas = _parse_float_list(args.sigmas)
    memory_gammas = _parse_float_list(args.memory_gammas)
    return build_rotation_matrix_cases(
        warmup_steps=warmup_steps,
        omegas=omegas,
        sigmas=sigmas,
        memory_gammas=memory_gammas,
        include_r2b=bool(args.include_r2b),
    )


def main() -> int:
    args = _parse_args()
    root_dir = Path(__file__).resolve().parents[2]
    python_path = Path(args.python_bin)
    if not python_path.is_absolute():
        python_path = root_dir / python_path
    python_bin = str(python_path)

    sim_path = Path(args.sim_script)
    if not sim_path.is_absolute():
        sim_path = root_dir / sim_path
    sim_script = str(sim_path)
    tierc_script = root_dir / "experiments" / "scripts" / "run_readback_tierC.py"
    summarize_script = root_dir / "experiments" / "scripts" / "summarize_rotation_iteration5.py"
    out_root = (root_dir / args.out_dir).resolve()
    logs_dir = out_root / "logs"
    runs_root = out_root / "runs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    runs_root.mkdir(parents=True, exist_ok=True)

    conditions = _parse_conditions(args.conditions, root_dir)
    cases = _build_run_matrix(args)
    condition_meta: dict[str, dict[str, Any]] = {}
    for condition in conditions:
        cond_name = str(condition["name"])
        init_field = condition.get("init_field")
        init_field_sha256 = _sha256_file(init_field if isinstance(init_field, str) else None)
        envelope_identity = {
            "sim_script": sim_script,
            "seed": int(args.seed),
            "nx": int(args.nx),
            "ny": int(args.ny),
            "dx": float(args.dx),
            "steps": int(args.steps),
            "snapshot_interval": int(args.snapshot_interval),
            "storage_mode": str(args.storage_mode),
            "field_interval": int(args.field_interval),
            "field_downsample": int(args.field_downsample),
            "beta_star": float(args.beta_star),
            "beta_delta": float(args.beta_delta),
            "ocr_mask_q": float(args.ocr_mask_q),
            "common_sim_extra_args": str(args.common_sim_extra_args),
            "cell_id": cond_name,
            "init_field": init_field,
            "init_field_sha256": init_field_sha256,
        }
        condition_meta[cond_name] = {
            "cell_id": cond_name,
            "init_field_sha256": init_field_sha256,
            "envelope_hash": _hash_jsonish(envelope_identity),
        }

    run_manifest: dict[str, Any] = {
        "paper": "16",
        "iteration": "5",
        "sim_script": sim_script,
        "seed": int(args.seed),
        "nx": int(args.nx),
        "ny": int(args.ny),
        "dx": float(args.dx),
        "steps": int(args.steps),
        "snapshot_interval": int(args.snapshot_interval),
        "storage_mode": str(args.storage_mode),
        "beta_star": float(args.beta_star),
        "beta_delta": float(args.beta_delta),
        "conditions": [
            {
                **condition,
                **condition_meta[str(condition["name"])],
            }
            for condition in conditions
        ],
        "canonical_presets_10A": CANONICAL_PRESETS,
        "cases": [],
    }
    run_ledger_rows: list[dict[str, Any]] = []

    for condition in conditions:
        cond_name = str(condition["name"])
        cond_extra = _condition_extra_args(condition)
        for case in cases:
            run_root = runs_root / cond_name / case.case_id
            sim_extra = " ".join(
                [
                    args.common_sim_extra_args.strip(),
                    cond_extra.strip(),
                    case.sim_extra_args.strip(),
                ]
            ).strip()
            cmd = [
                python_bin,
                str(tierc_script),
                "--sim-script",
                sim_script,
                "--python-bin",
                python_bin,
                "--seed",
                str(args.seed),
                "--nx",
                str(args.nx),
                "--ny",
                str(args.ny),
                "--dx",
                str(args.dx),
                "--snapshot-interval",
                str(args.snapshot_interval),
                "--storage-mode",
                args.storage_mode,
                "--steps",
                str(args.steps),
                "--beta-star",
                str(args.beta_star),
                "--beta-delta",
                str(args.beta_delta),
                "--ocr-mask-q",
                str(args.ocr_mask_q),
                "--field-interval",
                str(args.field_interval),
                "--field-downsample",
                str(args.field_downsample),
                "--out-dir",
                str(run_root),
                "--sim-extra-args",
                sim_extra,
            ]
            if args.rotation_mode_mismatch_allowed:
                cmd.append("--rotation-mode-mismatch-allowed")
            log_name = f"{cond_name}__{case.case_id}.log"
            if args.dry_run:
                (logs_dir / log_name).write_text(" ".join([shlex.quote(p) for p in cmd]) + "\n", encoding="utf-8")
            else:
                _run(cmd, cwd=root_dir, log_path=logs_dir / log_name)

            packet_dir = run_root / Path(sim_script).stem / f"seed-{args.seed}"
            scores_path = packet_dir / "scores.json"
            tierc_scores_path = packet_dir / "tierC_scores.json"
            scores_payload: dict[str, Any] = {}
            tierc_payload: dict[str, Any] = {}
            if scores_path.exists():
                try:
                    scores_payload = json.loads(scores_path.read_text(encoding="utf-8"))
                except Exception:
                    scores_payload = {}
            if tierc_scores_path.exists():
                try:
                    tierc_payload = json.loads(tierc_scores_path.read_text(encoding="utf-8"))
                except Exception:
                    tierc_payload = {}

            cond_meta = condition_meta[cond_name]
            rotation_config_hash = (
                scores_payload.get("rotation_config_hash")
                or tierc_payload.get("rotation_config_hash")
            )
            frg_envelope_clean = (
                scores_payload.get("frg_envelope_clean")
                if "frg_envelope_clean" in scores_payload
                else tierc_payload.get("frg_envelope_clean")
            )
            row_common = {
                "tier": "C",
                "cell_id": cond_meta["cell_id"],
                "envelope_hash": cond_meta["envelope_hash"],
                "rotation_config_hash": rotation_config_hash,
                "frg_envelope_clean": frg_envelope_clean,
                "non_implosion_pass": scores_payload.get("non_implosion_pass"),
                "implosion_detected": scores_payload.get("implosion_detected"),
                "forcing_like": scores_payload.get("forcing_like"),
                "rot_cfl_status_rb": scores_payload.get("rot_cfl_status_rb"),
                "validity_label": scores_payload.get("validity_label"),
                "decision_strict": scores_payload.get("decision_strict"),
            }
            run_manifest["cases"].append(
                {
                    "condition": cond_name,
                    "cell_id": cond_meta["cell_id"],
                    "envelope_hash": cond_meta["envelope_hash"],
                    "init_field": condition["init_field"],
                    "init_field_sha256": cond_meta["init_field_sha256"],
                    "case_id": case.case_id,
                    "group": case.group,
                    "preset_name": case.preset_name,
                    "tier": "C",
                    "sim_extra_args": sim_extra,
                    "run_root": str(run_root),
                    "packet_dir": str(packet_dir),
                    "scores_json": str(scores_path),
                    "tierc_scores_json": str(tierc_scores_path),
                    **row_common,
                }
            )
            run_ledger_rows.append(
                {
                    "run_id": f"{cond_name}__{case.case_id}",
                    "condition": cond_name,
                    "case_id": case.case_id,
                    "group": case.group,
                    "preset_name": case.preset_name,
                    "rotation_mode_expected": case.sim_extra_args.split()[1] if case.sim_extra_args.startswith("--rotation-mode ") else None,
                    "run_root": str(run_root),
                    "packet_dir": str(packet_dir),
                    "scores_json": str(scores_path),
                    "tierc_scores_json": str(tierc_scores_path),
                    **row_common,
                    "rotation_config_json_rb": ((scores_payload.get("rotation_sidecar_by_branch") or {}).get("rb")),
                }
            )
            print(f"[OK] {cond_name} :: {case.case_id}")

    manifest_path = out_root / "matrix_manifest.json"
    manifest_path.write_text(json.dumps(run_manifest, indent=2), encoding="utf-8")
    print(f"[OK] matrix_manifest: {manifest_path}")
    ledger_path = out_root / "iteration5_run_ledger.json"
    ledger_payload = {
        "paper": "16",
        "iteration": "5",
        "sim_script": sim_script,
        "rows": run_ledger_rows,
    }
    ledger_path.write_text(json.dumps(ledger_payload, indent=2), encoding="utf-8")
    print(f"[OK] iteration5_run_ledger: {ledger_path}")
    ledger_tsv_path = out_root / "iteration5_run_ledger.tsv"
    ledger_headers = [
        "run_id",
        "tier",
        "condition",
        "cell_id",
        "envelope_hash",
        "case_id",
        "group",
        "preset_name",
        "rotation_mode_expected",
        "rotation_config_hash",
        "frg_envelope_clean",
        "non_implosion_pass",
        "implosion_detected",
        "forcing_like",
        "rot_cfl_status_rb",
        "validity_label",
        "decision_strict",
        "rotation_config_json_rb",
        "packet_dir",
    ]
    lines = ["\t".join(ledger_headers)]
    for row in run_ledger_rows:
        vals: list[str] = []
        for key in ledger_headers:
            value = row.get(key)
            if isinstance(value, bool):
                vals.append("true" if value else "false")
            elif value is None:
                vals.append("")
            else:
                vals.append(str(value))
        lines.append("\t".join(vals))
    ledger_tsv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[OK] iteration5_run_ledger_tsv: {ledger_tsv_path}")

    if not args.skip_summarize:
        summary_cmd = [
            python_bin,
            str(summarize_script),
            "--manifest-json",
            str(manifest_path),
            "--out-dir",
            str(out_root / "summary"),
        ]
        if args.dry_run:
            (logs_dir / "summarize.log").write_text(
                " ".join([shlex.quote(p) for p in summary_cmd]) + "\n",
                encoding="utf-8",
            )
        else:
            _run(summary_cmd, cwd=root_dir, log_path=logs_dir / "summarize.log")
            print(f"[OK] summary dir: {out_root / 'summary'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
