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
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_CANDIDATE_MANIFEST = (
    ROOT
    / "experiments"
    / "scripts"
    / "manifests"
    / "homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json"
)
DEFAULT_CONDITIONS = (
    "cell-4=outputs/landscapes/cell-4-nx512/init_field.npz,"
    "cell-1=outputs/landscapes/cell-1-nx512/init_field.npz"
)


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
        out.append(
            {
                "cell_id": cell_id.strip(),
                "init_field": init_field,
            }
        )
    if not out:
        raise ValueError("No conditions parsed.")
    return out


def _parse_csv_items(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]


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


def _run_cmd(
    *,
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    log_path: Path,
) -> None:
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


def _format_float(value: float) -> str:
    return f"{float(value):.16g}"


def _build_case_list(
    *,
    manifest: dict[str, Any],
    cases_filter: list[str] | None,
    use_default_subset: bool,
) -> list[dict[str, Any]]:
    case_rows = manifest.get("candidate_set")
    if not isinstance(case_rows, list) or not case_rows:
        raise RuntimeError("candidate manifest has no candidate_set")
    by_id: dict[str, dict[str, Any]] = {}
    for row in case_rows:
        if not isinstance(row, dict):
            continue
        case_id = row.get("case_id")
        if isinstance(case_id, str) and case_id:
            by_id[case_id] = row
    selected_ids: list[str]
    if cases_filter is not None:
        selected_ids = cases_filter
    elif use_default_subset:
        subset = manifest.get("smoke_subset_default_case_ids")
        if not isinstance(subset, list) or not subset:
            raise RuntimeError("manifest missing smoke_subset_default_case_ids")
        selected_ids = [str(x) for x in subset]
    else:
        selected_ids = sorted(by_id.keys())
    selected: list[dict[str, Any]] = [
        {
            "case_id": "baseline-off",
            "mode": "off",
            "setpoint_frac": None,
            "gain": 0.0,
            "cap": 0.0,
        }
    ]
    for case_id in selected_ids:
        row = by_id.get(case_id)
        if row is None:
            raise RuntimeError(f"Unknown case_id '{case_id}' in --cases")
        selected.append(
            {
                "case_id": case_id,
                "mode": "domain",
                "setpoint_frac": float(row["setpoint_frac"]),
                "gain": float(row["gain"]),
                "cap": float(row["cap"]),
            }
        )
    return selected


def _build_sim_extra_args(
    *,
    init_field: Path,
    case: dict[str, Any],
) -> str:
    common = [
        "--no-vispy",
        "--closure-mode soft",
        "--nonlocal-mode on",
        "--operator-diagnostics",
        "--operator-diagnostics-interval 10",
        "--domain-mode adaptive",
        "--domain-adapt-strength 0.30",
        "--domain-adapt-interval 50",
        "--init-mode field",
        f"--init-field {shlex.quote(str(init_field))}",
        "--init-field-key C0",
        "--init-flux-hints off",
        "--metric-blend 0.0225",
        "--detk-reg-mode abs_clamp",
        "--detk-min 1e-6",
        "--k-iso-eps 1e-3",
        "--homeostat-target A_active",
        "--homeostat-source-shape mask_high",
        "--homeostat-source-cap 0.0",
        "--homeostat-source-balance global",
    ]
    if case["mode"] == "off":
        extra = [
            "--homeostat-mode off",
            "--homeostat-setpoint init",
            "--homeostat-gain 0.0",
            "--homeostat-cap 0.0",
            "--homeostat-ema-gamma 0.02",
        ]
    else:
        extra = [
            "--homeostat-mode domain",
            "--homeostat-setpoint VALUE",
            f"--homeostat-gain {_format_float(float(case['gain']))}",
            f"--homeostat-cap {_format_float(float(case['cap']))}",
            "--homeostat-ema-gamma 0.02",
        ]
    return " ".join(common + extra)


def _extract_row_from_scores(
    *,
    scores: dict[str, Any],
    rb_summary: dict[str, Any],
    run_id: str,
    case: dict[str, Any],
    condition: dict[str, Any],
    packet_dir: Path,
    tierc_scores_path: Path,
) -> dict[str, Any]:
    morph_rb = (scores.get("morphology_by_branch") or {}).get("rb") or {}
    morph_tail = morph_rb.get("metrics_tail") or {}
    morph_ratios = morph_rb.get("ratios") or {}
    frg_clean = bool(scores.get("frg_envelope_clean", False))
    homeo_clean = bool(scores.get("homeostat_envelope_clean", False))
    if frg_clean:
        attribution_status = "attributable"
    else:
        attribution_status = "non_attributable_envelope_dirty"
    domain_radius_ratio_med = rb_summary.get("domain_scale_ratio_median")
    domain_radius_ratio_max = rb_summary.get("domain_scale_ratio_max")
    domain_area_ratio_med = (
        (float(domain_radius_ratio_med) ** 2)
        if isinstance(domain_radius_ratio_med, (int, float))
        else None
    )
    domain_area_ratio_max = (
        (float(domain_radius_ratio_max) ** 2)
        if isinstance(domain_radius_ratio_max, (int, float))
        else None
    )
    return {
        "run_id": run_id,
        "tier": "C",
        "cell_id": condition["cell_id"],
        "envelope_hash": condition["envelope_hash"],
        "case_id": case["case_id"],
        "homeostat_mode": rb_summary.get("homeostat_mode"),
        "homeostat_config_hash": scores.get("homeostat_config_hash"),
        "rotation_mode": ((scores.get("rotation_mode_by_branch") or {}).get("rb")),
        "rotation_config_hash": scores.get("rotation_config_hash"),
        "frg_envelope_clean": frg_clean,
        "homeostat_envelope_clean": homeo_clean,
        "homeostat_validity": rb_summary.get("homeostat_validity"),
        "homeostat_invalid_reason": rb_summary.get("homeostat_invalid_reason"),
        "homeostat_saturation_fraction": rb_summary.get("homeostat_saturation_fraction"),
        "domain_cap_hit_fraction": rb_summary.get("domain_cap_hit_fraction"),
        "domain_scale_ratio_median": domain_radius_ratio_med,
        "domain_scale_ratio_max": domain_radius_ratio_max,
        "domain_radius_ratio_median": domain_radius_ratio_med,
        "domain_radius_ratio_max": domain_radius_ratio_max,
        "domain_area_ratio_median": domain_area_ratio_med,
        "domain_area_ratio_max": domain_area_ratio_max,
        "homeostat_outside_domain_l1_q90": rb_summary.get("homeostat_outside_domain_l1_q90"),
        "non_implosion_pass": scores.get("non_implosion_pass"),
        "R_tail_over_init": morph_ratios.get("R_tail_over_init"),
        "A_active_tail_over_init": morph_ratios.get("A_tail_over_init"),
        "p2r_tail_over_init": morph_ratios.get("p2r_tail_over_init"),
        "core_mass_frac_tail": morph_tail.get("core_mass_frac_median"),
        "ringness_tail": morph_tail.get("ringness_median"),
        "attribution_status": attribution_status,
        "homeostat_envelope_issues": scores.get("homeostat_envelope_issues") or [],
        "homeostat_envelope_warnings": scores.get("homeostat_envelope_warnings") or [],
        "packet_dir": str(packet_dir.resolve()),
        "scores_B_json": str(tierc_scores_path.resolve()),
    }


def _write_matrix_rows(rows: list[dict[str, Any]], out_root: Path) -> None:
    rows_path = out_root / "iteration4_matrix_rows.json"
    rows_path.write_text(json.dumps({"rows": rows}, indent=2, sort_keys=True), encoding="utf-8")

    headers = [
        "run_id",
        "tier",
        "cell_id",
        "envelope_hash",
        "case_id",
        "homeostat_mode",
        "homeostat_config_hash",
        "rotation_mode",
        "rotation_config_hash",
        "frg_envelope_clean",
        "homeostat_envelope_clean",
        "homeostat_validity",
        "homeostat_invalid_reason",
        "homeostat_saturation_fraction",
        "domain_cap_hit_fraction",
        "homeostat_outside_domain_l1_q90",
        "domain_radius_ratio_median",
        "domain_area_ratio_median",
        "non_implosion_pass",
        "R_tail_over_init",
        "A_active_tail_over_init",
        "p2r_tail_over_init",
        "core_mass_frac_tail",
        "ringness_tail",
        "attribution_status",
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
    (out_root / "iteration4_matrix_rows.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_comparison_note(rows: list[dict[str, Any]], out_root: Path) -> None:
    by_cell: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_cell.setdefault(str(row["cell_id"]), []).append(row)
    lines = [
        "# Iteration-4 v18 Homeostasis Matrix Comparison",
        "",
        f"- rows: `{len(rows)}`",
        "",
    ]
    for cell_id in sorted(by_cell.keys()):
        cell_rows = by_cell[cell_id]
        baseline = next((r for r in cell_rows if r["case_id"] == "baseline-off"), None)
        lines.append(f"## {cell_id}")
        if baseline is None:
            lines.append("- baseline row missing")
            lines.append("")
            continue
        lines.append(
            "- baseline: "
            f"`R_tail_over_init={baseline.get('R_tail_over_init')}`, "
            f"`p2r_tail_over_init={baseline.get('p2r_tail_over_init')}`, "
            f"`validity={baseline.get('homeostat_validity')}`"
        )
        candidates = [r for r in cell_rows if r["case_id"] != "baseline-off"]
        candidates.sort(
            key=lambda r: (
                bool(r.get("frg_envelope_clean")),
                bool(r.get("homeostat_envelope_clean")),
                bool(r.get("non_implosion_pass")),
            ),
            reverse=True,
        )
        for row in candidates[:5]:
            lines.append(
                "- "
                f"`{row['case_id']}` "
                f"validity=`{row.get('homeostat_validity')}` "
                f"frg_clean=`{row.get('frg_envelope_clean')}` "
                f"R=`{row.get('R_tail_over_init')}` "
                f"p2r=`{row.get('p2r_tail_over_init')}` "
                f"cap_hit=`{row.get('domain_cap_hit_fraction')}` "
                f"sat=`{row.get('homeostat_saturation_fraction')}`"
            )
        lines.append("")
    (out_root / "comparison_note.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper-17 Iteration-4 v18 homeostasis-only matrix runner.")
    ap.add_argument("--python-bin", default=str(ROOT / "venv" / "bin" / "python"))
    ap.add_argument("--sim-script", default="simulations/active/simulation-v18-cuda.py")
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
    ap.add_argument("--conditions", default=DEFAULT_CONDITIONS)
    ap.add_argument("--candidate-manifest", type=Path, default=DEFAULT_CANDIDATE_MANIFEST)
    ap.add_argument("--cases", default="", help="Comma-separated candidate case_ids from manifest")
    ap.add_argument("--use-default-subset", action="store_true")
    ap.add_argument("--cuda-devices", default="", help="Optional comma-separated CUDA device ids")
    ap.add_argument("--parallel-workers", type=int, default=1)
    ap.add_argument("--verify-each", action="store_true")
    ap.add_argument("--out-dir", default="outputs/v18-iter4-homeostat-matrix")
    args = ap.parse_args()

    python_path = Path(args.python_bin)
    if not python_path.is_absolute():
        python_path = ROOT / python_path
    # Keep virtualenv interpreter path stable (avoid resolving symlink to system python).
    python_bin = str(python_path)
    sim_script_path = Path(args.sim_script)
    sim_script = str((sim_script_path if sim_script_path.is_absolute() else (ROOT / sim_script_path)).resolve())
    tierc_script = ROOT / "experiments" / "scripts" / "run_readback_tierC.py"
    verify_script = ROOT / "experiments" / "scripts" / "verify_readback_audit_packet.py"

    manifest = _load_json(args.candidate_manifest.resolve())
    cases_filter = _parse_csv_items(args.cases) if args.cases.strip() else None
    cases = _build_case_list(
        manifest=manifest,
        cases_filter=cases_filter,
        use_default_subset=bool(args.use_default_subset),
    )
    conditions = _parse_conditions(args.conditions, ROOT)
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

    jobs: list[tuple[dict[str, Any], dict[str, Any], str | None]] = []
    for idx, cond in enumerate(conditions):
        for jdx, case in enumerate(cases):
            device = None
            if cuda_devices:
                device = cuda_devices[(idx * len(cases) + jdx) % len(cuda_devices)]
            jobs.append((cond, case, device))

    rows: list[dict[str, Any]] = []
    rows_lock = threading.Lock()
    threshold_manifest = manifest.get("threshold_manifest") or {}
    saturation_threshold = float(threshold_manifest.get("saturation_invalid_threshold", 0.1))
    domain_cap_hit_threshold = float(threshold_manifest.get("domain_cap_hit_invalid_threshold", 0.1))
    anchor = manifest.get("setpoint_anchor") or {}
    anchor_value = float(anchor.get("A_active_init_source_value", 0.0))
    if anchor_value <= 0.0:
        raise RuntimeError("Invalid setpoint anchor value in candidate manifest")

    def _worker(cond: dict[str, Any], case: dict[str, Any], cuda_device: str | None) -> None:
        case_id = str(case["case_id"])
        run_id = f"{cond['cell_id']}__{case_id}"
        run_root = runs_root / cond["cell_id"] / case_id
        sim_extra = _build_sim_extra_args(init_field=cond["init_field"], case=case)
        env = dict(os.environ)
        if cuda_device is not None:
            env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
        env["RC_HOMEOSTAT_SATURATION_INVALID_THRESH"] = _format_float(saturation_threshold)
        env["RC_HOMEOSTAT_DOMAIN_CAP_HIT_INVALID_THRESH"] = _format_float(domain_cap_hit_threshold)
        if case["mode"] == "domain":
            setpoint_value = float(case["setpoint_frac"]) * anchor_value
            env["RC_HOMEOSTAT_VALUE_A_ACTIVE"] = _format_float(setpoint_value)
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
        scores_path = packet_dir / "scores.json"
        tierc_scores_path = packet_dir / "scores_B.json"
        scores = _load_json(scores_path)
        artifacts = scores.get("artifacts") or {}
        rb_telemetry = artifacts.get("rb_telemetry")
        if not isinstance(rb_telemetry, str):
            raise RuntimeError(f"{run_id}: missing rb_telemetry in scores.json")
        rb_summary = _read_last_run_summary(Path(rb_telemetry))
        row = _extract_row_from_scores(
            scores=scores,
            rb_summary=rb_summary,
            run_id=run_id,
            case=case,
            condition=cond,
            packet_dir=packet_dir,
            tierc_scores_path=tierc_scores_path,
        )
        with rows_lock:
            rows.append(row)
        print(
            f"[OK] {run_id} frg_clean={row['frg_envelope_clean']} "
            f"validity={row['homeostat_validity']} hash={row['homeostat_config_hash']}",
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
    _write_matrix_rows(rows, out_root)
    _write_comparison_note(rows, out_root)
    manifest_out = {
        "paper": "17",
        "iteration": "4",
        "lane": "v18",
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
        "candidate_manifest": str(args.candidate_manifest.resolve()),
        "candidate_set_policy_id": manifest.get("candidate_set_policy_id"),
        "policy_ids": manifest.get("policy_ids"),
        "threshold_manifest": manifest.get("threshold_manifest"),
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
        "rows_json": str((out_root / "iteration4_matrix_rows.json").resolve()),
        "rows_tsv": str((out_root / "iteration4_matrix_rows.tsv").resolve()),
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
