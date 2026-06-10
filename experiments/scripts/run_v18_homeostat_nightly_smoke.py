#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DEFAULT_MANIFEST = ROOT / "experiments/scripts/manifests/homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json"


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
            f"Command failed with exit={proc.returncode}: {' '.join(cmd)}\nSee log: {log_path}"
        )


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_case_ids(raw: str) -> list[str]:
    out: list[str] = []
    for item in raw.split(","):
        item = item.strip()
        if item:
            out.append(item)
    return out


def _format_float(value: float) -> str:
    return f"{float(value):.16g}"


def _assert_semantics_identity(scores: dict[str, Any], manifest: dict[str, Any], *, source_label: str) -> None:
    if not bool(scores.get("homeostat_envelope_clean", False)):
        raise RuntimeError(f"{source_label}: homeostat_envelope_clean=false")
    issues = scores.get("homeostat_envelope_issues")
    if isinstance(issues, list) and issues:
        raise RuntimeError(f"{source_label}: homeostat_envelope_issues not empty: {issues}")
    config_hash = scores.get("homeostat_config_hash")
    if not isinstance(config_hash, str) or not config_hash.strip():
        raise RuntimeError(f"{source_label}: missing homeostat_config_hash")

    sem_missing = scores.get("homeostat_semantics_missing_by_branch")
    if not isinstance(sem_missing, dict):
        raise RuntimeError(f"{source_label}: missing homeostat_semantics_missing_by_branch")
    for branch in ("baseline", "rb", "rb2"):
        missing = sem_missing.get(branch)
        if missing not in ([], None):
            raise RuntimeError(f"{source_label}: semantics missing keys for {branch}: {missing}")

    sem_by_branch = scores.get("homeostat_semantics_manifest_by_branch")
    if not isinstance(sem_by_branch, dict):
        raise RuntimeError(f"{source_label}: missing homeostat_semantics_manifest_by_branch")

    policy_ids = manifest.get("policy_ids", {})
    threshold_manifest = manifest.get("threshold_manifest", {})
    expected_sat_thresh = float(threshold_manifest.get("saturation_invalid_threshold", 0.1))
    expected_cap_thresh = float(threshold_manifest.get("domain_cap_hit_invalid_threshold", 0.1))
    expected_sat_eps = float(threshold_manifest.get("saturation_eps", 1e-12))
    expected_prec = str(policy_ids.get("homeostat_validity_precedence_policy_id"))
    expected_sat_step = str(policy_ids.get("homeostat_saturation_step_policy_id"))
    expected_low_bw = str(policy_ids.get("low_bandwidth_policy_id"))
    expected_a_active = str(policy_ids.get("A_active_policy_id"))

    baseline_sem = sem_by_branch.get("baseline")
    if not isinstance(baseline_sem, dict):
        raise RuntimeError(f"{source_label}: baseline semantics manifest missing")
    for branch in ("rb", "rb2"):
        if sem_by_branch.get(branch) != baseline_sem:
            raise RuntimeError(f"{source_label}: semantics manifest mismatch on branch {branch}")

    got_sat_thresh = float(baseline_sem.get("homeostat_saturation_invalid_threshold"))
    got_cap_thresh = float(baseline_sem.get("domain_cap_hit_invalid_threshold"))
    if abs(got_sat_thresh - expected_sat_thresh) > 1e-12:
        raise RuntimeError(
            f"{source_label}: saturation threshold mismatch {got_sat_thresh} != {expected_sat_thresh}"
        )
    if abs(got_cap_thresh - expected_cap_thresh) > 1e-12:
        raise RuntimeError(
            f"{source_label}: cap threshold mismatch {got_cap_thresh} != {expected_cap_thresh}"
        )
    if baseline_sem.get("homeostat_saturation_step_policy_id") != expected_sat_step:
        raise RuntimeError(f"{source_label}: saturation step policy mismatch")
    if baseline_sem.get("homeostat_validity_precedence_policy_id") != expected_prec:
        raise RuntimeError(f"{source_label}: validity precedence policy mismatch")
    if baseline_sem.get("low_bandwidth_policy_id") != expected_low_bw:
        raise RuntimeError(f"{source_label}: low_bandwidth policy mismatch")
    if baseline_sem.get("A_active_policy_id") != expected_a_active:
        raise RuntimeError(f"{source_label}: A_active policy mismatch")

    nested = baseline_sem.get("homeostat_threshold_manifest")
    if not isinstance(nested, dict):
        raise RuntimeError(f"{source_label}: missing nested homeostat_threshold_manifest")
    got_sat_eps = float(nested.get("saturation_eps"))
    got_nested_sat = float(nested.get("saturation_invalid_threshold"))
    got_nested_cap = float(nested.get("domain_cap_hit_invalid_threshold"))
    got_nested_prec = nested.get("validity_precedence_policy_id")
    if abs(got_sat_eps - expected_sat_eps) > 1e-12:
        raise RuntimeError(f"{source_label}: saturation_eps mismatch")
    if abs(got_nested_sat - expected_sat_thresh) > 1e-12:
        raise RuntimeError(f"{source_label}: nested saturation threshold mismatch")
    if abs(got_nested_cap - expected_cap_thresh) > 1e-12:
        raise RuntimeError(f"{source_label}: nested cap threshold mismatch")
    if got_nested_prec != expected_prec:
        raise RuntimeError(f"{source_label}: nested validity precedence mismatch")


def _select_cases(manifest: dict[str, Any], requested_case_ids: list[str] | None) -> list[dict[str, Any]]:
    candidates = manifest.get("candidate_set", [])
    if not isinstance(candidates, list) or not candidates:
        raise RuntimeError("Manifest has no candidate_set")
    by_id: dict[str, dict[str, Any]] = {}
    for row in candidates:
        if isinstance(row, dict) and isinstance(row.get("case_id"), str):
            by_id[row["case_id"]] = row
    default_subset = manifest.get("smoke_subset_default_case_ids", [])
    if requested_case_ids is None:
        case_ids = [c for c in default_subset if isinstance(c, str) and c in by_id]
    else:
        case_ids = requested_case_ids
    if not case_ids:
        raise RuntimeError("No case ids selected for smoke run")
    selected: list[dict[str, Any]] = []
    for cid in case_ids:
        if cid not in by_id:
            raise RuntimeError(f"Requested case_id not found in manifest: {cid}")
        selected.append(by_id[cid])
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Tiny TierB/TierC nightly smoke for v18 homeostat semantic/hash identity."
    )
    parser.add_argument("--manifest-json", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--cases", type=str, default="", help="Comma-separated case_ids from manifest")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "outputs" / "v18-homeostat-nightly-smoke")
    parser.add_argument("--python-bin", type=str, default=str(ROOT / "venv" / "bin" / "python"))
    parser.add_argument("--sim-script", type=str, default="simulations/active/simulation-v18-cuda.py")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--nx", type=int, default=32)
    parser.add_argument("--ny", type=int, default=32)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=8)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--storage-mode", type=str, default="memory", choices=["memory", "disk"])
    parser.add_argument("--field-interval", type=int, default=1)
    parser.add_argument("--field-downsample", type=int, default=2)
    parser.add_argument("--no-tierc", action="store_true")
    args = parser.parse_args()

    run_tierc = not args.no_tierc
    manifest = _load_json(args.manifest_json)
    requested_cases = _parse_case_ids(args.cases) if args.cases.strip() else None
    selected_cases = _select_cases(manifest, requested_cases)
    anchor = manifest.get("setpoint_anchor", {})
    anchor_value = float(anchor.get("A_active_init_source_value"))
    threshold_manifest = manifest.get("threshold_manifest", {})
    saturation_threshold = float(threshold_manifest.get("saturation_invalid_threshold", 0.1))

    ts = time.strftime("%Y%m%d-%H%M%S")
    out_root = args.out_dir.resolve() / ts
    out_root.mkdir(parents=True, exist_ok=True)

    print(f"[SMOKE] out_root={out_root}")
    print(f"[SMOKE] manifest={args.manifest_json.resolve()}")
    print(f"[SMOKE] policy_id={manifest.get('candidate_set_policy_id')}")
    print(f"[SMOKE] selected_cases={[c['case_id'] for c in selected_cases]}")
    print(f"[SMOKE] run_tierc={run_tierc}")

    results: list[dict[str, Any]] = []
    for cfg in selected_cases:
        case_id = str(cfg["case_id"])
        frac = float(cfg["setpoint_frac"])
        gain = float(cfg["gain"])
        cap = float(cfg["cap"])
        setpoint_value = frac * anchor_value
        case_root = out_root / case_id
        case_root.mkdir(parents=True, exist_ok=True)

        sim_extra_args = " ".join(
            [
                "--no-vispy",
                "--closure-mode off",
                "--nonlocal-mode off",
                "--domain-mode adaptive",
                "--domain-adapt-strength 0.30",
                "--domain-adapt-interval 10",
                "--homeostat-mode domain",
                "--homeostat-target A_active",
                "--homeostat-setpoint VALUE",
                f"--homeostat-gain {_format_float(gain)}",
                f"--homeostat-cap {_format_float(cap)}",
                "--homeostat-ema-gamma 0.02",
                "--homeostat-source-shape mask_high",
                "--homeostat-source-cap 0.0",
                "--homeostat-source-balance global",
            ]
        )
        env = dict(os.environ)
        env["RC_HOMEOSTAT_VALUE_A_ACTIVE"] = _format_float(setpoint_value)
        env["RC_HOMEOSTAT_SATURATION_INVALID_THRESH"] = _format_float(saturation_threshold)

        tierb_out = case_root / "tierB"
        cmd_tierb = [
            args.python_bin,
            str(ROOT / "experiments/scripts/run_readback_tierB.py"),
            "--sim-script",
            args.sim_script,
            "--python-bin",
            args.python_bin,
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
            args.storage_mode,
            "--beta-rb-baseline",
            "0.0",
            "--beta-rb",
            "1.0",
            "--frg-beta2",
            "2.0",
            "--active-q-pct",
            "5",
            "--rli-origin-q-pct",
            "5",
            "--field-interval",
            str(args.field_interval),
            "--field-downsample",
            str(args.field_downsample),
            "--out-dir",
            str(tierb_out),
            "--sim-extra-args",
            sim_extra_args,
        ]
        _run_cmd(
            cmd=cmd_tierb,
            cwd=ROOT,
            env=env,
            log_path=case_root / "tierB.log",
        )
        _run_cmd(
            cmd=[
                args.python_bin,
                str(ROOT / "experiments/scripts/verify_readback_audit_packet.py"),
                "--packets-root",
                str(tierb_out),
            ],
            cwd=ROOT,
            env=env,
            log_path=case_root / "tierB.verify.log",
        )
        tierb_scores = _load_json(
            tierb_out / Path(args.sim_script).stem / f"seed-{args.seed}" / "scores.json"
        )
        _assert_semantics_identity(tierb_scores, manifest, source_label=f"{case_id}/tierB")

        tierc_hash: str | None = None
        if run_tierc:
            tierc_out = case_root / "tierC"
            cmd_tierc = [
                args.python_bin,
                str(ROOT / "experiments/scripts/run_readback_tierC.py"),
                "--sim-script",
                args.sim_script,
                "--python-bin",
                args.python_bin,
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
                args.storage_mode,
                "--beta-star",
                "1.0",
                "--beta-delta",
                "0.1",
                "--ocr-mask-q",
                "5",
                "--field-interval",
                str(args.field_interval),
                "--field-downsample",
                str(args.field_downsample),
                "--out-dir",
                str(tierc_out),
                "--sim-extra-args",
                sim_extra_args,
            ]
            _run_cmd(
                cmd=cmd_tierc,
                cwd=ROOT,
                env=env,
                log_path=case_root / "tierC.log",
            )
            _run_cmd(
                cmd=[
                    args.python_bin,
                    str(ROOT / "experiments/scripts/verify_readback_audit_packet.py"),
                    "--packets-root",
                    str(tierc_out),
                ],
                cwd=ROOT,
                env=env,
                log_path=case_root / "tierC.verify.log",
            )
            tierc_scores = _load_json(
                tierc_out / Path(args.sim_script).stem / f"seed-{args.seed}" / "scores_B.json"
            )
            _assert_semantics_identity(tierc_scores, manifest, source_label=f"{case_id}/tierC")
            tierc_hash = str(tierc_scores.get("homeostat_config_hash"))

        row = {
            "case_id": case_id,
            "setpoint_frac": frac,
            "gain": gain,
            "cap": cap,
            "setpoint_value": setpoint_value,
            "tierB_homeostat_config_hash": tierb_scores.get("homeostat_config_hash"),
            "tierC_homeostat_config_hash": tierc_hash,
        }
        results.append(row)
        print(
            f"[SMOKE] case={case_id} ok "
            f"tierB_hash={row['tierB_homeostat_config_hash']} "
            f"tierC_hash={row['tierC_homeostat_config_hash']}",
            flush=True,
        )

    summary = {
        "candidate_set_policy_id": manifest.get("candidate_set_policy_id"),
        "manifest_json": str(args.manifest_json.resolve()),
        "selected_cases": [c["case_id"] for c in selected_cases],
        "run_tierc": run_tierc,
        "outputs_root": str(out_root),
        "results": results,
    }
    summary_path = out_root / "nightly_smoke_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    print(f"[SMOKE DONE] summary={summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
