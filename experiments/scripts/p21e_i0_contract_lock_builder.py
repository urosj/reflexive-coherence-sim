#!/usr/bin/env python3
"""Build P21E E-001/I0 lock contracts under immutable output roots.

Outputs:
- p21e_stagea_sweep_contract_v1.{json,md}
- p21e_stagea_triage_promotion_policy_v1.{json,md}
- p21e_deterministic_projection_contract_v1.{json,md}
- p21e_root_manifest_v1.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

LOCKED_ENVELOPE: dict[str, Any] = {
    "homeostat_mode": "domain",
    "homeostat_target": "A_active",
    "homeostat_setpoint": "VALUE",
    "homeostat_gain": 0.0005,
    "homeostat_cap": 0.02,
    "homeostat_ema_gamma": 0.02,
    "homeostat_source_balance": "global",
    "homeostat_source_shape": "mask_high",
    "closure_mode": "soft",
    "domain_mode": "adaptive",
    "nonlocal_mode": "on",
    "domain_adapt_interval": 3,
    "domain_adapt_strength": 0.30,
}

LOCKED_SPARK_BASELINE: dict[str, Any] = {
    "RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE": 0.05,
    "spark_softness": 0.08,
    "spark_threshold_base": 0.50,
    "spark_threshold_closure_slope": 0.35,
}

LOCKED_WINDOWS: dict[str, dict[str, list[int]]] = {
    "cell1": {"dip": [500, 600], "control": [300, 400], "shift": [600, 700]},
    "cell4": {"dip": [400, 500], "control": [250, 350], "shift": [500, 600]},
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    body = deepcopy(payload)
    body.pop("manifest_hash_sha256", None)
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _git_rev(repo_root: Path) -> str | None:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root, text=True)
        return out.strip()
    except Exception:
        return None


def _git_dirty(repo_root: Path) -> bool | None:
    try:
        out = subprocess.check_output(["git", "status", "--porcelain"], cwd=repo_root, text=True)
        return bool(out.strip())
    except Exception:
        return None


def _diff_locked(*, envelope: dict[str, Any], spark: dict[str, Any]) -> dict[str, dict[str, Any]]:
    envelope_diff: dict[str, Any] = {}
    for key, locked in LOCKED_ENVELOPE.items():
        value = envelope.get(key)
        if value != locked:
            envelope_diff[key] = {"locked": locked, "requested": value}
    spark_diff: dict[str, Any] = {}
    for key, locked in LOCKED_SPARK_BASELINE.items():
        value = spark.get(key)
        if value != locked:
            spark_diff[key] = {"locked": locked, "requested": value}
    return {"envelope": envelope_diff, "spark": spark_diff}


def _md_contract(payload: dict[str, Any]) -> str:
    lines = [
        "# P21E Stage-A Sweep Contract",
        "",
        f"- schema_id: `{payload.get('schema_id')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- output_root_pattern: `{payload.get('output_root_pattern')}`",
        "",
        "## Locked Envelope",
    ]
    for k, v in (payload.get("locked_envelope") or {}).items():
        lines.append(f"- {k}: `{v}`")
    lines.extend(["", "## Cells/Windows"]) 
    cells = payload.get("cells") or {}
    for cell_id in ("cell1", "cell4"):
        c = cells.get(cell_id) or {}
        lines.append(f"- {cell_id}: init_field=`{c.get('init_field')}` key=`{c.get('init_field_key')}`")
        for w, rng in (c.get("windows") or {}).items():
            lines.append(f"  - {w}: `{rng}`")
    lines.append("")
    return "\n".join(lines)


def _md_policy(payload: dict[str, Any]) -> str:
    lines = [
        "# P21E Stage-A Triage/Promotion Policy",
        "",
        f"- schema_id: `{payload.get('schema_id')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- stage: `{payload.get('stage')}`",
        "",
        "## Labels",
    ]
    for label in payload.get("labels") or []:
        lines.append(f"- {label}")
    lines.extend(["", "## Minimum Promotion Condition"])
    for k, v in (payload.get("minimum_promotion_condition") or {}).items():
        lines.append(f"- {k}: `{v}`")
    lines.append("")
    return "\n".join(lines)


def _md_projection(payload: dict[str, Any]) -> str:
    lines = [
        "# P21E Deterministic Projection Contract",
        "",
        f"- schema_id: `{payload.get('schema_id')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- projection_id: `{payload.get('projection_id')}`",
        f"- comparison_rule: `{payload.get('comparison_rule')}`",
        "",
        "## Volatile Keys",
    ]
    for k in payload.get("volatile_keys") or []:
        lines.append(f"- {k}")
    lines.extend(["", "## Required Pair Artifacts"])
    for entry in payload.get("required_pair_artifacts") or []:
        lines.append(f"- {entry}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Build E-001/I0 lock contracts.")
    ap.add_argument("--out-root", required=True, help="Immutable output root under outputs/p21e/...")
    ap.add_argument("--allow-contract-overrides", action="store_true", help="Permit non-locked contract values.")
    ap.add_argument("--homeostat-gain", type=float, default=LOCKED_ENVELOPE["homeostat_gain"])
    ap.add_argument("--homeostat-cap", type=float, default=LOCKED_ENVELOPE["homeostat_cap"])
    ap.add_argument("--homeostat-ema-gamma", type=float, default=LOCKED_ENVELOPE["homeostat_ema_gamma"])
    ap.add_argument("--domain-adapt-interval", type=int, default=LOCKED_ENVELOPE["domain_adapt_interval"])
    ap.add_argument("--domain-adapt-strength", type=float, default=LOCKED_ENVELOPE["domain_adapt_strength"])
    ap.add_argument("--force-scale", type=float, default=LOCKED_SPARK_BASELINE["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"])
    ap.add_argument("--spark-softness", type=float, default=LOCKED_SPARK_BASELINE["spark_softness"])
    ap.add_argument("--spark-threshold-base", type=float, default=LOCKED_SPARK_BASELINE["spark_threshold_base"])
    ap.add_argument(
        "--spark-threshold-closure-slope",
        type=float,
        default=LOCKED_SPARK_BASELINE["spark_threshold_closure_slope"],
    )
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {out_root}")

    envelope = dict(LOCKED_ENVELOPE)
    envelope.update(
        {
            "homeostat_gain": float(args.homeostat_gain),
            "homeostat_cap": float(args.homeostat_cap),
            "homeostat_ema_gamma": float(args.homeostat_ema_gamma),
            "domain_adapt_interval": int(args.domain_adapt_interval),
            "domain_adapt_strength": float(args.domain_adapt_strength),
        }
    )
    spark = {
        "RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE": float(args.force_scale),
        "spark_softness": float(args.spark_softness),
        "spark_threshold_base": float(args.spark_threshold_base),
        "spark_threshold_closure_slope": float(args.spark_threshold_closure_slope),
    }

    drift = _diff_locked(envelope=envelope, spark=spark)
    drift_detected = bool(drift["envelope"] or drift["spark"])
    if drift_detected and (not args.allow_contract_overrides):
        raise ValueError(
            "Contract drift detected against locked E-001 values; rerun with --allow-contract-overrides "
            "to make drift explicit.\n"
            + json.dumps(drift, indent=2, sort_keys=True)
        )

    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    sweep_payload = {
        "schema_id": "p21e_stagea_sweep_contract_v1",
        "policy_id": "p21e_stagea_sweep_contract_lock_v1",
        "experiment_id": "E-001",
        "iteration_context": ["I0", "I1"],
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
        "output_root_pattern": "outputs/p21e/Sxx-...-YYYY-MM-DD-rN",
        "authoritative_dt_source": {"hook_stream_stage": "post_core_pre_closure", "field": "dt"},
        "locked_envelope": envelope,
        "cells": {
            "cell1": {
                "init_field": "outputs/landscapes/cell-1-nx512/init_field.npz",
                "init_field_key": "C0",
                "windows": LOCKED_WINDOWS["cell1"],
            },
            "cell4": {
                "init_field": "outputs/landscapes/cell-4-nx512/init_field.npz",
                "init_field_key": "C0",
                "windows": LOCKED_WINDOWS["cell4"],
            },
        },
        "spark_knob_baseline": spark,
        "stagea_required_artifacts_per_run": [
            "hook_stream_jsonl",
            "dt_collapse_summary_dip",
            "dt_collapse_summary_control",
            "dt_collapse_summary_shift",
            "run_summary_with_spark_provenance",
            "v21_section5_levela_diagnostics_v1",
            "root_manifest",
        ],
        "execution_constraints": {
            "cuda_only_real_packets": True,
            "heavy_cpu_fallback_forbidden": True,
            "single_heavy_packet_default": True,
            "parallel_heavy_packets_require_isolated_roots": True,
        },
        "contract_drift": {
            "drift_detected": drift_detected,
            "allow_contract_overrides": bool(args.allow_contract_overrides),
            "drift_fields": drift,
        },
        "generated_at_utc": _now_utc(),
    }

    triage_payload = {
        "schema_id": "p21e_stagea_triage_promotion_policy_v1",
        "policy_id": "p21e_stagea_triage_promotion_policy_v1",
        "experiment_id": "E-001",
        "scope": {"lane": "explore_only", "non_promotion": True, "candidate_split_inducing_language_only": True},
        "stage": "A",
        "labels": [
            "dt-uninformative",
            "spark-sensitive only",
            "dt-informative only",
            "joint P20/P21 promising",
            "unstable / ambiguous",
        ],
        "minimum_promotion_condition": {
            "dip_window_informative": True,
            "control_window_negative": True,
            "shift_window_negative": True,
            "spark_sensitive_runtime_observable_delta_present": True,
            "fail_closed_semantic_and_config_checks_pass": True,
        },
        "fail_closed_rules": [
            "no_single_scalar_collapse",
            "no_ad_hoc_rank_only_promotion",
            "no_level_c_or_claim_lane_language",
        ],
        "note": "E-001 executes baseline re-anchor only; no Stage-A promotion is allowed in this experiment.",
        "generated_at_utc": _now_utc(),
    }

    projection_payload = {
        "schema_id": "p21e_deterministic_projection_contract_v1",
        "policy_id": "p21e_deterministic_projection_contract_v1",
        "experiment_id": "E-001",
        "projection_id": "v21_determinism_projection_v1",
        "comparison_rule": "semantic_no_diff_after_volatile_key_drop",
        "volatile_keys": [
            "generated_at_utc",
            "source_path",
            "source_path_hash_sha256",
            "summary_hash_sha256",
            "summary_path",
            "telemetry_jsonl",
            "homeostat_config_json",
            "run_log",
            "hook_stream",
            "a_path",
            "b_path",
        ],
        "required_pair_artifacts": [
            "dt_collapse_summary_v1 (cell1 dip/control/shift)",
            "dt_collapse_summary_v1 (cell4 dip/control/shift)",
            "v21_run_summary_with_spark_provenance_v1 (cell1/cell4)",
            "v21_section5_levela_diagnostics_v1 (cell1/cell4)",
            "dt_collapse_routeb_evaluability_report_v1",
        ],
        "verdict_rule": "all_pairs_semantic_no_volatile_diff_hard_check_pass must be true",
        "scope": {"lane": "explore_only", "non_promotion": True},
        "generated_at_utc": _now_utc(),
    }

    sweep_json = reports / "p21e_stagea_sweep_contract_v1.json"
    triage_json = reports / "p21e_stagea_triage_promotion_policy_v1.json"
    projection_json = reports / "p21e_deterministic_projection_contract_v1.json"
    sweep_md = reports / "p21e_stagea_sweep_contract_v1.md"
    triage_md = reports / "p21e_stagea_triage_promotion_policy_v1.md"
    projection_md = reports / "p21e_deterministic_projection_contract_v1.md"

    _write_json(sweep_json, sweep_payload)
    _write_json(triage_json, triage_payload)
    _write_json(projection_json, projection_payload)
    _write_text(sweep_md, _md_contract(sweep_payload))
    _write_text(triage_md, _md_policy(triage_payload))
    _write_text(projection_md, _md_projection(projection_payload))

    declared = [sweep_json, sweep_md, triage_json, triage_md, projection_json, projection_md]
    manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "generated_at_utc": _now_utc(),
        "experiment_id": "E-001",
        "iteration_context": ["I0"],
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            "experiments/papers/21E-PehnomenonolgyExperiments.md",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in declared},
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
        "repo_git_rev": _git_rev(repo_root),
        "repo_dirty": _git_dirty(repo_root),
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
    _write_json(out_root / "p21e_root_manifest_v1.json", manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "contract_drift_detected": drift_detected,
                "manifest": str(out_root / "p21e_root_manifest_v1.json"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
