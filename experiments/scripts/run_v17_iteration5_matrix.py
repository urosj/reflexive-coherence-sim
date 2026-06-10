#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import shlex
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PRESET_MANIFEST = (
    ROOT / "experiments" / "scripts" / "manifests" / "homeostat_cli_presets_v1_v2.json"
)

DEFAULT_CONDITIONS = (
    "cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,"
    "cell-1=outputs/landscapes/cell-1-nx512/init_field.npz"
)

CANONICAL_PRESETS_10A: dict[str, str] = {
    "v18_baseline_off": (
        "--homeostat-mode off "
        "--homeostat-target A_active "
        "--homeostat-setpoint init "
        "--homeostat-gain 0.0 "
        "--homeostat-cap 0.0 "
        "--homeostat-ema-gamma 0.02 "
        "--homeostat-source-shape mask_high "
        "--homeostat-source-cap 0.0 "
        "--homeostat-source-balance global"
    ),
    "v18_h1_conservative": (
        "--domain-mode adaptive "
        "--domain-adapt-strength 0.30 "
        "--domain-adapt-interval 1 "
        "--homeostat-mode domain "
        "--homeostat-target A_active "
        "--homeostat-setpoint EMA "
        "--homeostat-gain 0.002 "
        "--homeostat-cap 0.05 "
        "--homeostat-ema-gamma 0.02 "
        "--homeostat-source-shape mask_high "
        "--homeostat-source-cap 0.0 "
        "--homeostat-source-balance global"
    ),
    "v17_v2_combined_conservative": (
        "--rotation-mode seed_only "
        "--rot-seed-kind ring "
        "--rot-seed-center auto_com "
        "--rot-seed-strength 1.0 "
        "--rot-seed-radius 0.32 "
        "--rot-seed-width 0.03 "
        "--domain-mode adaptive "
        "--domain-adapt-strength 0.30 "
        "--domain-adapt-interval 1 "
        "--homeostat-mode domain "
        "--homeostat-target A_active "
        "--homeostat-setpoint VALUE "
        "--homeostat-gain 0.002 "
        "--homeostat-cap 0.05 "
        "--homeostat-ema-gamma 0.02 "
        "--homeostat-source-shape mask_high "
        "--homeostat-source-cap 0.0 "
        "--homeostat-source-balance global"
    ),
}


def _hash_jsonish(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _sha256_file(path: Path | None) -> str | None:
    if path is None or not path.exists():
        return None
    h = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _parse_csv_items(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]


def _parse_conditions(raw: str, root_dir: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for token in raw.split(","):
        token = token.strip()
        if not token:
            continue
        if "=" not in token:
            raise ValueError(
                f"Invalid condition token '{token}'. Use '<cell_id>=<init_field.npz>'."
            )
        cell_id, init_rel = token.split("=", 1)
        init_field = (root_dir / init_rel.strip()).resolve()
        if not init_field.exists():
            raise FileNotFoundError(f"Missing init field for {cell_id}: {init_field}")
        out.append({"cell_id": cell_id.strip(), "init_field": init_field})
    if not out:
        raise ValueError("No conditions parsed.")
    return out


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
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\nSee {log_path}"
        )


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_last_run_summary(telemetry_path: Path) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("stage") == "run_summary":
                summary = row
    return summary


def _format_float(value: float) -> str:
    return f"{float(value):.16g}"


def _matrix_cases() -> list[dict[str, str]]:
    return [
        {
            "case_id": "baseline-off",
            "group": "baseline",
            "preset_name": "baseline_off",
            "sim_extra_args": (
                "--rotation-mode off "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode fixed "
                "--homeostat-mode off "
                "--homeostat-target A_active "
                "--homeostat-setpoint init "
                "--homeostat-gain 0.0 "
                "--homeostat-cap 0.0 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
        {
            "case_id": "rotation-seed-only",
            "group": "rotation_only",
            "preset_name": "rotation_seed_only_v1",
            "sim_extra_args": (
                "--rotation-mode seed_only "
                "--rot-seed-kind ring "
                "--rot-seed-center auto_com "
                "--rot-seed-strength 1.0 "
                "--rot-seed-radius 0.32 "
                "--rot-seed-width 0.03 "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode fixed "
                "--homeostat-mode off "
                "--homeostat-target A_active "
                "--homeostat-setpoint init "
                "--homeostat-gain 0.0 "
                "--homeostat-cap 0.0 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
        {
            "case_id": "rotation-seed-stronger",
            "group": "rotation_only",
            "preset_name": "rotation_seed_stronger_v1",
            "sim_extra_args": (
                "--rotation-mode seed_only "
                "--rot-seed-kind ring "
                "--rot-seed-center auto_com "
                "--rot-seed-strength 1.25 "
                "--rot-seed-radius 0.32 "
                "--rot-seed-width 0.03 "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode fixed "
                "--homeostat-mode off "
                "--homeostat-target A_active "
                "--homeostat-setpoint init "
                "--homeostat-gain 0.0 "
                "--homeostat-cap 0.0 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
        {
            "case_id": "homeostat-domain-value-g0p002-cap0p05",
            "group": "homeostat_only",
            "preset_name": "homeostat_domain_value_v1",
            "sim_extra_args": (
                "--rotation-mode off "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode adaptive "
                "--domain-adapt-strength 0.30 "
                "--domain-adapt-interval 1 "
                "--homeostat-mode domain "
                "--homeostat-target A_active "
                "--homeostat-setpoint VALUE "
                "--homeostat-gain 0.002 "
                "--homeostat-cap 0.05 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
        {
            "case_id": "homeostat-domain-value-g0p001-cap0p03",
            "group": "homeostat_only",
            "preset_name": "homeostat_domain_value_small_v1",
            "sim_extra_args": (
                "--rotation-mode off "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode adaptive "
                "--domain-adapt-strength 0.30 "
                "--domain-adapt-interval 1 "
                "--homeostat-mode domain "
                "--homeostat-target A_active "
                "--homeostat-setpoint VALUE "
                "--homeostat-gain 0.001 "
                "--homeostat-cap 0.03 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
        {
            "case_id": "combined-seed-g0p002-cap0p05",
            "group": "combined",
            "preset_name": "combined_seed_h1_v1",
            "sim_extra_args": (
                "--rotation-mode seed_only "
                "--rot-seed-kind ring "
                "--rot-seed-center auto_com "
                "--rot-seed-strength 1.0 "
                "--rot-seed-radius 0.32 "
                "--rot-seed-width 0.03 "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode adaptive "
                "--domain-adapt-strength 0.30 "
                "--domain-adapt-interval 1 "
                "--homeostat-mode domain "
                "--homeostat-target A_active "
                "--homeostat-setpoint VALUE "
                "--homeostat-gain 0.002 "
                "--homeostat-cap 0.05 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
        {
            "case_id": "combined-seed-g0p001-cap0p03",
            "group": "combined",
            "preset_name": "combined_seed_h1_small_v1",
            "sim_extra_args": (
                "--rotation-mode seed_only "
                "--rot-seed-kind ring "
                "--rot-seed-center auto_com "
                "--rot-seed-strength 1.0 "
                "--rot-seed-radius 0.32 "
                "--rot-seed-width 0.03 "
                "--closure-mode soft "
                "--nonlocal-mode off "
                "--domain-mode adaptive "
                "--domain-adapt-strength 0.30 "
                "--domain-adapt-interval 1 "
                "--homeostat-mode domain "
                "--homeostat-target A_active "
                "--homeostat-setpoint VALUE "
                "--homeostat-gain 0.001 "
                "--homeostat-cap 0.03 "
                "--homeostat-ema-gamma 0.02 "
                "--homeostat-source-shape mask_high "
                "--homeostat-source-cap 0.0 "
                "--homeostat-source-balance global"
            ),
        },
    ]


def _load_cases_from_manifest(path: Path) -> list[dict[str, str]]:
    payload = _load_json(path)
    cases_raw = payload.get("cases")
    if not isinstance(cases_raw, list) or not cases_raw:
        raise ValueError(f"Invalid case manifest (missing non-empty 'cases'): {path}")
    cases: list[dict[str, str]] = []
    for idx, item in enumerate(cases_raw):
        if not isinstance(item, dict):
            raise ValueError(f"Invalid case manifest row at index {idx}: expected object")
        case_id = item.get("case_id")
        group = item.get("group")
        preset_name = item.get("preset_name")
        sim_extra_args = item.get("sim_extra_args")
        if not all(isinstance(v, str) and v.strip() for v in (case_id, group, preset_name, sim_extra_args)):
            raise ValueError(
                f"Invalid case manifest row at index {idx}: "
                "requires non-empty string fields case_id/group/preset_name/sim_extra_args"
            )
        cases.append(
            {
                "case_id": str(case_id).strip(),
                "group": str(group).strip(),
                "preset_name": str(preset_name).strip(),
                "sim_extra_args": str(sim_extra_args).strip(),
            }
        )
    case_ids = [c["case_id"] for c in cases]
    if len(case_ids) != len(set(case_ids)):
        raise ValueError(f"Case manifest has duplicate case_id values: {path}")
    return cases


def _build_condition_extra_args(init_field: Path) -> str:
    return (
        "--no-vispy "
        "--init-mode field "
        f"--init-field {shlex.quote(str(init_field))} "
        "--init-field-key C0 "
        "--init-flux-hints off "
        "--metric-blend 0.0225 "
        "--detk-reg-mode abs_clamp "
        "--detk-min 1e-6 "
        "--k-iso-eps 1e-3"
    )


def _extract_row(
    *,
    run_id: str,
    case: dict[str, str],
    condition: dict[str, Any],
    scores: dict[str, Any],
    run_summary: dict[str, Any],
    packet_dir: Path,
) -> dict[str, Any]:
    morph_rb = (scores.get("morphology_by_branch") or {}).get("rb") or {}
    morph_tail = morph_rb.get("metrics_tail") or {}
    morph_ratios = morph_rb.get("ratios") or {}
    return {
        "run_id": run_id,
        "tier": "C",
        "cell_id": condition["cell_id"],
        "envelope_hash": condition["envelope_hash"],
        "case_id": case["case_id"],
        "group": case["group"],
        "preset_name": case["preset_name"],
        "rotation_mode": (scores.get("rotation_mode_by_branch") or {}).get("rb"),
        "homeostat_mode": (scores.get("homeostat_mode_by_branch") or {}).get("rb"),
        "rotation_config_hash": scores.get("rotation_config_hash"),
        "homeostat_config_hash": scores.get("homeostat_config_hash"),
        "intervention_config_hash": run_summary.get("intervention_config_hash"),
        "frg_envelope_clean": bool(scores.get("frg_envelope_clean", False)),
        "homeostat_envelope_clean": bool(scores.get("homeostat_envelope_clean", False)),
        "homeostat_validity": run_summary.get("homeostat_validity"),
        "homeostat_invalid_reason": run_summary.get("homeostat_invalid_reason"),
        "homeostat_saturation_fraction": run_summary.get("homeostat_saturation_fraction"),
        "domain_cap_hit_fraction": run_summary.get("domain_cap_hit_fraction"),
        "domain_scale_ratio_median": run_summary.get("domain_scale_ratio_median"),
        "non_implosion_pass": scores.get("non_implosion_pass"),
        "implosion_detected": scores.get("implosion_detected"),
        "forcing_like": scores.get("forcing_like"),
        "rot_cfl_status_rb": scores.get("rot_cfl_status_rb"),
        "decision_strict": scores.get("decision_strict"),
        "R_tail_over_init": morph_ratios.get("R_tail_over_init"),
        "A_active_tail_over_init": morph_ratios.get("A_tail_over_init"),
        "p2r_tail_over_init": morph_ratios.get("p2r_tail_over_init"),
        "core_mass_frac_tail": morph_tail.get("core_mass_frac_median"),
        "ringness_tail": morph_tail.get("ringness_median"),
        "rotation_config_json_rb": (scores.get("rotation_sidecar_by_branch") or {}).get("rb"),
        "homeostat_config_json_rb": (scores.get("homeostat_sidecar_by_branch") or {}).get("rb"),
        "intervention_config_json_rb": run_summary.get("intervention_config_json"),
        "packet_dir": str(packet_dir.resolve()),
    }


def _write_rows(rows: list[dict[str, Any]], out_root: Path) -> None:
    (out_root / "iteration5_matrix_rows.json").write_text(
        json.dumps({"rows": rows}, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    headers = [
        "run_id",
        "tier",
        "cell_id",
        "envelope_hash",
        "case_id",
        "group",
        "preset_name",
        "rotation_mode",
        "homeostat_mode",
        "rotation_config_hash",
        "homeostat_config_hash",
        "intervention_config_hash",
        "frg_envelope_clean",
        "homeostat_envelope_clean",
        "homeostat_validity",
        "homeostat_invalid_reason",
        "homeostat_saturation_fraction",
        "domain_cap_hit_fraction",
        "domain_scale_ratio_median",
        "non_implosion_pass",
        "forcing_like",
        "rot_cfl_status_rb",
        "decision_strict",
        "rotation_config_json_rb",
        "homeostat_config_json_rb",
        "intervention_config_json_rb",
        "packet_dir",
    ]
    lines = ["\t".join(headers)]
    for row in rows:
        vals: list[str] = []
        for key in headers:
            value = row.get(key)
            if isinstance(value, bool):
                vals.append("true" if value else "false")
            elif value is None:
                vals.append("")
            elif isinstance(value, list):
                vals.append(json.dumps(value, sort_keys=True))
            else:
                vals.append(str(value))
        lines.append("\t".join(vals))
    (out_root / "iteration5_matrix_rows.tsv").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def _write_comparison_note(rows: list[dict[str, Any]], out_root: Path) -> None:
    by_cell: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_cell.setdefault(str(row["cell_id"]), []).append(row)
    lines = [
        "# Iteration-5 v17-v2 Rotation x Homeostasis Matrix Comparison",
        "",
        f"- rows: `{len(rows)}`",
        "",
    ]
    for cell_id in sorted(by_cell.keys()):
        cell_rows = by_cell[cell_id]
        lines.append(f"## {cell_id}")
        for group in ("baseline", "rotation_only", "homeostat_only", "combined"):
            group_rows = [r for r in cell_rows if r.get("group") == group]
            if not group_rows:
                continue
            lines.append(f"- {group}:")
            for row in group_rows:
                lines.append(
                    "  "
                    f"`{row['case_id']}` "
                    f"rot=`{row.get('rotation_mode')}` "
                    f"homeostat=`{row.get('homeostat_mode')}` "
                    f"validity=`{row.get('homeostat_validity')}` "
                    f"frg_clean=`{row.get('frg_envelope_clean')}` "
                    f"homeostat_clean=`{row.get('homeostat_envelope_clean')}` "
                    f"sat=`{row.get('homeostat_saturation_fraction')}` "
                    f"cap_hit=`{row.get('domain_cap_hit_fraction')}`"
                )
        lines.append("")
    (out_root / "comparison_note.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper-17 Iteration-5 v17-v2 matrix runner.")
    ap.add_argument("--python-bin", default=str(ROOT / "venv" / "bin" / "python"))
    ap.add_argument("--sim-script", default="simulations/active/simulation-v17-cuda.py")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--nx", type=int, default=512)
    ap.add_argument("--ny", type=int, default=512)
    ap.add_argument("--dx", type=float, default=0.1)
    ap.add_argument("--steps", type=int, default=120)
    ap.add_argument("--snapshot-interval", type=int, default=50)
    ap.add_argument("--storage-mode", choices=["memory", "disk"], default="memory")
    ap.add_argument("--beta-star", type=float, default=1.0)
    ap.add_argument("--beta-delta", type=float, default=0.1)
    ap.add_argument("--ocr-mask-q", type=float, default=5.0)
    ap.add_argument("--field-interval", type=int, default=1)
    ap.add_argument("--field-downsample", type=int, default=2)
    ap.add_argument("--homeostat-value-a-active", type=float, default=0.15)
    ap.add_argument(
        "--case-manifest",
        default="",
        help="Optional JSON manifest with custom case list under key 'cases'.",
    )
    ap.add_argument("--cases", default="", help="Optional comma-separated case ids")
    ap.add_argument("--conditions", default=DEFAULT_CONDITIONS)
    ap.add_argument("--cuda-devices", default="", help="Optional comma-separated CUDA device ids")
    ap.add_argument("--parallel-workers", type=int, default=1)
    ap.add_argument("--verify-each", action="store_true")
    ap.add_argument("--out-dir", default="outputs/v17-v2-iter5-rotation-homeostat-matrix")
    args = ap.parse_args()

    python_path = Path(args.python_bin)
    if not python_path.is_absolute():
        python_path = ROOT / python_path
    python_bin = str(python_path)
    sim_script_path = Path(args.sim_script)
    sim_script = str(
        (sim_script_path if sim_script_path.is_absolute() else (ROOT / sim_script_path)).resolve()
    )
    tierc_script = ROOT / "experiments" / "scripts" / "run_readback_tierC.py"
    verify_script = ROOT / "experiments" / "scripts" / "verify_readback_audit_packet.py"

    conditions = _parse_conditions(args.conditions, ROOT)
    if args.case_manifest.strip():
        case_manifest_path = Path(args.case_manifest)
        if not case_manifest_path.is_absolute():
            case_manifest_path = (ROOT / case_manifest_path).resolve()
        cases = _load_cases_from_manifest(case_manifest_path)
    else:
        case_manifest_path = None
        cases = _matrix_cases()
    if args.cases.strip():
        requested = {c.strip() for c in args.cases.split(",") if c.strip()}
        by_id = {case["case_id"]: case for case in cases}
        missing = sorted(requested - set(by_id.keys()))
        if missing:
            raise ValueError(f"Unknown case ids in --cases: {missing}")
        cases = [by_id[case_id] for case_id in sorted(requested)]
    for cond in conditions:
        envelope_identity = {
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
            "ocr_mask_q": float(args.ocr_mask_q),
            "field_interval": int(args.field_interval),
            "field_downsample": int(args.field_downsample),
            "cell_id": cond["cell_id"],
            "init_field": str(cond["init_field"]),
            "init_field_sha256": _sha256_file(cond["init_field"]),
        }
        cond["init_field_sha256"] = envelope_identity["init_field_sha256"]
        cond["envelope_hash"] = _hash_jsonish(envelope_identity)

    out_root = (ROOT / args.out_dir / time.strftime("%Y%m%d-%H%M%S")).resolve()
    logs_dir = out_root / "logs"
    runs_root = out_root / "runs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    runs_root.mkdir(parents=True, exist_ok=True)

    cuda_devices = _parse_csv_items(args.cuda_devices) if args.cuda_devices.strip() else []
    worker_count = max(1, int(args.parallel_workers))
    if cuda_devices:
        worker_count = min(worker_count, len(cuda_devices))
        cuda_devices = cuda_devices[:worker_count]
    else:
        worker_count = 1

    jobs: list[tuple[dict[str, Any], dict[str, str], str | None]] = []
    for idx, cond in enumerate(conditions):
        for jdx, case in enumerate(cases):
            device = None
            if cuda_devices:
                device = cuda_devices[(idx * len(cases) + jdx) % len(cuda_devices)]
            jobs.append((cond, case, device))

    rows: list[dict[str, Any]] = []
    rows_lock = threading.Lock()

    def _worker(cond: dict[str, Any], case: dict[str, str], cuda_device: str | None) -> None:
        case_id = str(case["case_id"])
        run_id = f"{cond['cell_id']}__{case_id}"
        run_root = runs_root / cond["cell_id"] / case_id
        sim_extra = " ".join(
            [
                _build_condition_extra_args(cond["init_field"]),
                case["sim_extra_args"],
            ]
        ).strip()
        env = dict(os.environ)
        if cuda_device is not None:
            env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
        env["RC_HOMEOSTAT_SATURATION_INVALID_THRESH"] = _format_float(0.1)
        env["RC_HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH"] = _format_float(0.1)
        env["RC_HOMEOSTAT_VALUE_A_ACTIVE"] = _format_float(args.homeostat_value_a_active)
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
            _format_float(args.dx),
            "--steps",
            str(args.steps),
            "--snapshot-interval",
            str(args.snapshot_interval),
            "--storage-mode",
            str(args.storage_mode),
            "--beta-star",
            _format_float(args.beta_star),
            "--beta-delta",
            _format_float(args.beta_delta),
            "--ocr-mask-q",
            _format_float(args.ocr_mask_q),
            "--field-interval",
            str(args.field_interval),
            "--field-downsample",
            str(args.field_downsample),
            "--out-dir",
            str(run_root),
            "--sim-extra-args",
            sim_extra,
        ]
        _run_cmd(
            cmd=cmd,
            cwd=ROOT,
            env=env,
            log_path=logs_dir / f"{run_id}.tierC.log",
        )
        if args.verify_each:
            _run_cmd(
                cmd=[
                    python_bin,
                    str(verify_script),
                    "--packets-root",
                    str(run_root),
                ],
                cwd=ROOT,
                env=env,
                log_path=logs_dir / f"{run_id}.verify.log",
            )

        packet_dir = run_root / Path(sim_script).stem / f"seed-{args.seed}"
        scores = _load_json(packet_dir / "scores.json")
        artifacts = scores.get("artifacts") or {}
        rb_telemetry = artifacts.get("rb_telemetry")
        if not isinstance(rb_telemetry, str):
            raise RuntimeError(f"{run_id}: missing rb_telemetry in scores.json")
        run_summary = _read_last_run_summary(Path(rb_telemetry))
        row = _extract_row(
            run_id=run_id,
            case=case,
            condition=cond,
            scores=scores,
            run_summary=run_summary,
            packet_dir=packet_dir,
        )
        with rows_lock:
            rows.append(row)
        print(
            f"[OK] {run_id} frg_clean={row['frg_envelope_clean']} "
            f"homeostat_clean={row['homeostat_envelope_clean']} "
            f"rot_hash={row['rotation_config_hash']} hs_hash={row['homeostat_config_hash']}",
            flush=True,
        )

    if worker_count <= 1:
        for cond, case, dev in jobs:
            _worker(cond, case, dev)
    else:
        with cf.ThreadPoolExecutor(max_workers=worker_count) as pool:
            futures = [pool.submit(_worker, cond, case, dev) for cond, case, dev in jobs]
            for fut in cf.as_completed(futures):
                fut.result()

    rows.sort(key=lambda r: (str(r["cell_id"]), str(r["case_id"])))
    _write_rows(rows, out_root)
    _write_comparison_note(rows, out_root)
    manifest_out = {
        "paper": "17",
        "iteration": "5",
        "lane": "v17-v2",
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
        "ocr_mask_q": float(args.ocr_mask_q),
        "field_interval": int(args.field_interval),
        "field_downsample": int(args.field_downsample),
        "homeostat_value_a_active": float(args.homeostat_value_a_active),
        "canonical_presets_10A": CANONICAL_PRESETS_10A,
        "case_manifest": str(case_manifest_path) if case_manifest_path is not None else None,
        "preset_manifest": str(PRESET_MANIFEST.resolve()) if PRESET_MANIFEST.exists() else None,
        "policy_ids": {
            "homeostat_validity_precedence_policy_id": "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
            "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
            "low_bandwidth_policy_id": "domain_remap_interval_gate_v1",
            "A_active_policy_id": "A0_postRK2_preRemap_thr0p5_nomorph",
        },
        "threshold_manifest": {
            "saturation_eps": 1e-12,
            "saturation_invalid_threshold": 0.1,
            "domain_cap_hit_invalid_threshold": 0.1,
        },
        "conditions": [
            {
                "cell_id": cond["cell_id"],
                "init_field": str(cond["init_field"]),
                "init_field_sha256": cond["init_field_sha256"],
                "envelope_hash": cond["envelope_hash"],
            }
            for cond in conditions
        ],
        "cases": cases,
        "rows_json": str((out_root / "iteration5_matrix_rows.json").resolve()),
        "rows_tsv": str((out_root / "iteration5_matrix_rows.tsv").resolve()),
        "comparison_note": str((out_root / "comparison_note.md").resolve()),
    }
    (out_root / "matrix_manifest.json").write_text(
        json.dumps(manifest_out, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    print(f"[DONE] matrix_root={out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
