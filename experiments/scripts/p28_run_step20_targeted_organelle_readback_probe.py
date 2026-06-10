from __future__ import annotations

import argparse
import concurrent.futures
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from p26h_run_stage_a_envelope_matrix import _packet_id, _run_command, _write_policy_wrappers  # noqa: E402
from p28_probe_step19_targeted_organelle_baffle_l1_bridge import (  # noqa: E402
    _by_key,
    _pair_real_null,
    _run_entry,
    _strict_counts,
    _verdict as _step19_verdict,
)


DEFAULT_PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
DEFAULT_FIELD_ROOT = ROOT / "outputs/p26/p26h-stage-a-fields-512"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step20-targeted-organelle-readback-probe-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step20_targeted_organelle_readback_probe_summary_v1.json"
DEFAULT_ALIASES = ["cell_4_stable_withtransit", "cell_3_stable_withtransit"]
DEFAULT_ENVELOPES = ["E0_p26g_fixed_baseline", "E1_p21e_dt_drop_adaptive_homeostat_i3"]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 20 targeted high-cadence organelle-baffle readback probe.")
    parser.add_argument("--plan", default=str(DEFAULT_PLAN))
    parser.add_argument("--field-root", default=str(DEFAULT_FIELD_ROOT))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--aliases", nargs="+", default=DEFAULT_ALIASES)
    parser.add_argument("--envelopes", nargs="+", default=DEFAULT_ENVELOPES)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--readback-interval", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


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


def _select_aliases(plan: dict[str, Any], alias_ids: list[str]) -> list[dict[str, Any]]:
    by_id = {str(alias["alias_id"]): alias for alias in plan["promoted_aliases_under_test"]}
    missing = [alias for alias in alias_ids if alias not in by_id]
    if missing:
        raise ValueError(f"unknown aliases: {missing}")
    return [by_id[alias] for alias in alias_ids]


def _select_envelopes(plan: dict[str, Any], envelope_ids: list[str]) -> list[dict[str, Any]]:
    by_id = {str(envelope["envelope_id"]): envelope for envelope in plan["envelopes"]}
    missing = [env for env in envelope_ids if env not in by_id]
    if missing:
        raise ValueError(f"unknown envelopes: {missing}")
    return [by_id[env] for env in envelope_ids]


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
        "seed": seed,
        "cuda_device": cuda_device,
        "init_field": init_field,
        "command": cmd,
        "readback_env": {
            "RC_READBACK_FIELD_DOWNSAMPLE": "1",
            "RC_FIELD_PERSIST_DOWNSAMPLE": "1",
            "RC_READBACK_FIELD_INTERVAL": str(readback_interval),
        },
        "status": "dry_run" if dry_run else "pending",
    }
    if dry_run:
        return entry

    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p28-step20"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": "1",
            "RC_FIELD_PERSIST_DOWNSAMPLE": "1",
            "RC_READBACK_FIELD_INTERVAL": str(readback_interval),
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


def _analysis_entries(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    entries = []
    for run in runs:
        if run.get("status") != "pass" or not run.get("field_dump"):
            continue
        entries.append(
            {
                "entry_id": f"step20::{run['run_id']}",
                "source": "step20_targeted_readback_probe",
                "group_id": "step20_targeted_organelle_probe",
                "run_id": run["run_id"],
                "lane_id": run["alias_id"],
                "seed": run["seed"],
                "grid_label": "512_high_cadence",
                "field_dump_ref": run["field_dump"],
                "landscape_ref": run["landscape_ref"],
            }
        )
    return entries


def _summarize_pairs(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    by_region_class = _by_key(pairs, "region_class")
    by_source_family = {cls: _by_key([p for p in pairs if p["region_class"] == cls], "source_family", min_n=1) for cls in by_region_class}
    by_envelope = {cls: _by_key([p for p in pairs if p["region_class"] == cls], "envelope", min_n=1) for cls in by_region_class}
    by_region_id = {cls: _by_key([p for p in pairs if p["region_class"] == cls], "region_id", min_n=1) for cls in by_region_class}
    strict_counts = {cls: _strict_counts([p for p in pairs if p["region_class"] == cls]) for cls in by_region_class}
    local_failures = Counter(str(pair.get("local_null_metadata", {}).get("status")) for pair in pairs)
    return {
        "by_region_class": by_region_class,
        "by_source_family": by_source_family,
        "by_envelope": by_envelope,
        "by_region_id": by_region_id,
        "strict_win_counts_by_class": strict_counts,
        "local_null_status_counts": dict(local_failures),
    }


def _step20_verdict(summary: dict[str, Any]) -> dict[str, str]:
    class_summary = summary["analysis"]["by_region_class"].get("organelle_baffle", {})
    real_pass = int(class_summary.get("real_pass_count", 0))
    null_pass = int(class_summary.get("local_null_pass_count", 0))
    wins = int(class_summary.get("real_beats_local_null_count", 0))
    strict_020 = int(
        summary["analysis"]["strict_win_counts_by_class"]
        .get("organelle_baffle", {})
        .get("real_pass_and_both_local_deltas_ge_0.20", 0)
    )
    align_mean = class_summary.get("alignment_delta", {}).get("mean")
    flux_mean = class_summary.get("flux_hessian_delta", {}).get("mean")
    if real_pass > null_pass and wins >= 4 and strict_020 >= 3 and align_mean is not None and align_mean >= 0.0 and flux_mean is not None and flux_mean > 0.15:
        status = "targeted_readback_supports_direction_only_l1_rerun_candidate"
        interpretation = (
            "The targeted high-cadence readback improves the organelle-baffle bridge enough to justify a larger targeted "
            "direction-only L1 rerun candidate, while still blocking L2 and semantic curvature claims."
        )
    elif real_pass > 0 and wins > 0:
        status = "targeted_readback_mixed_no_l1_promotion"
        interpretation = (
            "The targeted readback retains some organelle-baffle bridge wins but does not satisfy the tensor-Hessian/local-null "
            "promotion gate. True Hessian L1 remains unpromoted."
        )
    else:
        status = "targeted_readback_blocks_l1_recovery_path"
        interpretation = (
            "The targeted high-cadence readback does not retain enough organelle-baffle local-null wins. The true-L1 recovery "
            "path should be frozen or redesigned."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 20 is a targeted readback probe. It does not emit signed curvature, Hessian curvature classes, basin/ridge/saddle "
            "classes, leakage proof, transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 20 Targeted Organelle-Baffle Readback Probe",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- run_count: `{len(payload['runs'])}`",
        f"- pair_count: `{payload['analysis']['pair_count']}`",
        "",
        "## Region-Class Summary",
        "",
        "| class | n | real pass | local-null pass | wins | align delta | flux-Hessian delta |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cls, item in payload["analysis"]["by_region_class"].items():
        lines.append(
            "| {cls} | {n} | {real} | {null} | {wins} | {align:.4f} | {flux:.4f} |".format(
                cls=cls,
                n=item["n"],
                real=item["real_pass_count"],
                null=item["local_null_pass_count"],
                wins=item["real_beats_local_null_count"],
                align=item["alignment_delta"]["mean"] or 0.0,
                flux=item["flux_hessian_delta"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Strict Win Counts", ""])
    for cls, counts in payload["analysis"]["strict_win_counts_by_class"].items():
        lines.append(f"### {cls}")
        for key, value in counts.items():
            lines.append(f"- {key}: `{value}`")
        lines.append("")
    lines.extend(["## Interpretation", "", payload["verdict"]["interpretation"], "", payload["verdict"]["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    plan_path = Path(args.plan)
    field_root = Path(args.field_root)
    out_root = Path(args.out_root)
    summary_path = Path(args.summary)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    plan = _load_json(plan_path)
    plan["runtime_surface"] = dict(plan["runtime_surface"])
    plan["runtime_surface"]["steps"] = int(args.steps)
    plan["runtime_surface"]["storage_mode"] = "disk"
    aliases = _select_aliases(plan, args.aliases)
    envelopes = _select_envelopes(plan, args.envelopes)
    jobs = []
    for alias in aliases:
        init_field = field_root / str(alias["alias_id"]) / "init_field.npz"
        if not init_field.exists():
            raise FileNotFoundError(f"missing init field: {init_field}")
        for envelope in envelopes:
            jobs.append((alias, envelope, _rel(init_field)))

    packet_ids = [_packet_id(alias, envelope, args.seed) for alias, envelope, _init in jobs]
    policies = _write_policy_wrappers(out_root=out_root, packet_ids=packet_ids, stage_id="step20_targeted_organelle_probe")
    assigned = [(alias, envelope, init_field, args.cuda_devices[index % len(args.cuda_devices)]) for index, (alias, envelope, init_field) in enumerate(jobs)]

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
            for alias, envelope, init_field, device in assigned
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
                for alias, envelope, init_field, device in assigned
            ]
            runs = [future.result() for future in concurrent.futures.as_completed(futures)]
        runs = sorted(runs, key=lambda item: str(item["run_id"]))

    rows = []
    analysis_failures = []
    for entry in _analysis_entries(runs):
        try:
            rows.extend(_run_entry(entry))
        except Exception as exc:  # noqa: BLE001
            analysis_failures.append({"entry_id": entry["entry_id"], "error": str(exc)})
    pairs = _pair_real_null(rows)
    pair_summary = _summarize_pairs(pairs)
    analysis = {
        "row_count": len(rows),
        "pair_count": len(pairs),
        "analysis_failure_count": len(analysis_failures),
        "analysis_failures": analysis_failures,
        **pair_summary,
    }
    payload = {
        "schema_id": "p28_step20_targeted_organelle_readback_probe_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_20",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Run a small high-cadence 512 readback probe for Step-19's strongest organelle-baffle target.",
        "plan_ref": _rel(plan_path),
        "runtime_code_surface": plan["runtime_surface"]["runtime_code_surface"],
        "simulation_code_changes": "none",
        "readback_override": {
            "RC_READBACK_FIELD_DOWNSAMPLE": "1",
            "RC_FIELD_PERSIST_DOWNSAMPLE": "1",
            "RC_READBACK_FIELD_INTERVAL": str(args.readback_interval),
            "scope": "environment_only_for_step20_runs",
        },
        "aliases": args.aliases,
        "envelopes": args.envelopes,
        "seed": args.seed,
        "steps": args.steps,
        "runs": runs,
        "run_failure_count": sum(1 for run in runs if run.get("status") != "pass"),
        "analysis": analysis,
    }
    payload["verdict"] = _step20_verdict(payload)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step20_targeted_organelle_readback_probe_summary.md").write_text(_markdown(payload), encoding="utf-8")
    (out_root / "step20_manifest.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    ok = payload["run_failure_count"] == 0 and payload["analysis"]["analysis_failure_count"] == 0
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
