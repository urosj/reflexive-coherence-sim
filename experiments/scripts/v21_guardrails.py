#!/usr/bin/env python3
"""Paper-21 pre-coding guardrail helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, MutableMapping, Sequence

import v20_guardrails as v20_guardrails

V21_REQUIRED_STAGE_SURFACES: tuple[str, ...] = (
    "post_core_pre_closure",
    "post_g_postblend",
    "post_K_raw",
    "run_summary",
)

V21_REQUIRED_RUN_SUMMARY_TYPES: dict[str, str] = {
    "rb_term_metric_update_norm_tail200_mean": "float",
    "rb_term_metric_update_norm_early200_mean": "float",
    "rb_injection_norm_tail200_mean": "float",
    "sim_device": "str",
    "guard_schema_version": "str",
    "metric_reg_mode": "str",
    "K_reg_mode": "str",
    "spark_threshold_policy_id": "str",
    "spark_threshold_policy_hash": "str",
    "spark_threshold_policy_hash_canonicalization": "str",
    "spark_threshold_formula": "str",
    "spark_threshold_base": "float",
    "spark_threshold_closure_slope": "float",
}

V21_REQUIRED_SEMANTIC_PROVENANCE: dict[str, tuple[str, ...]] = {
    "spark_semantics": ("proxy_instability",),
    "split_semantics": ("none", "level_b_effective"),
}

DEFAULT_V19_CLAIM_SURFACE_GLOBS: tuple[str, ...] = (
    "experiments/scripts/p19_guardrails.py",
    "experiments/scripts/run_p18_campaign.py",
    "experiments/scripts/run_p18_crosspaper_checks.py",
    "experiments/scripts/run_p18_nightly_smoke.py",
    "experiments/scripts/manifests/p18_policy_ids_v1.json",
    "experiments/scripts/manifests/p18_thresholds_v1.json",
    "experiments/scripts/manifests/p18_crosspaper_policy_v1.json",
    "experiments/scripts/manifests/p18_nightly_policy_v1.json",
    "experiments/policies/calibration/v19/golden/*.json",
    "experiments/policies/lineage/v19/*.json",
)

FORMAL_SPARK_BLOCKLIST: tuple[str, ...] = (
    "formal spark",
    "spark event",
    "basin-birth",
    "basin birth",
    "attractor-count",
    "attractor count",
)


def _collect_text_fragments(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Mapping):
        out: list[str] = []
        for item in value.values():
            out.extend(_collect_text_fragments(item))
        return out
    if isinstance(value, (list, tuple)):
        out: list[str] = []
        for item in value:
            out.extend(_collect_text_fragments(item))
        return out
    return []


def _is_expected_type(value: Any, expected: str) -> bool:
    if expected == "str":
        return isinstance(value, str)
    if expected == "float":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    raise ValueError(f"Unsupported expected type token: {expected}")


def parse_last_stage_rows_from_jsonl(path: Path) -> dict[str, dict[str, Any]]:
    last: dict[str, dict[str, Any]] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if not isinstance(row, MutableMapping):
                continue
            stage = str(row.get("stage") or "").strip()
            if stage:
                last[stage] = dict(row)
    return last


def assert_required_stage_surfaces(last_stage_rows: Mapping[str, Any]) -> None:
    missing = [stage for stage in V21_REQUIRED_STAGE_SURFACES if stage not in last_stage_rows]
    if missing:
        raise ValueError(f"Missing required stage surfaces: {missing}")


def assert_required_run_summary_keys_types(run_summary: Mapping[str, Any]) -> None:
    missing = [k for k in V21_REQUIRED_RUN_SUMMARY_TYPES if k not in run_summary]
    if missing:
        raise ValueError(f"Missing required run_summary keys: {missing}")
    bad_types = [
        k
        for k, expected in V21_REQUIRED_RUN_SUMMARY_TYPES.items()
        if not _is_expected_type(run_summary.get(k), expected)
    ]
    if bad_types:
        raise ValueError(
            "Required run_summary key type drift detected: "
            + ", ".join(
                f"{k} expected={V21_REQUIRED_RUN_SUMMARY_TYPES[k]} got={type(run_summary.get(k)).__name__}"
                for k in bad_types
            )
        )


def assert_v21_identity_tuple(payload: Mapping[str, Any]) -> None:
    sim_family = str(payload.get("sim_family") or "").strip()
    sim_script = str(payload.get("sim_script") or "").strip()
    sim_script_name = str(payload.get("sim_script_name") or "").strip()
    if sim_family != "v21":
        raise ValueError(f"sim_family must be 'v21', observed={sim_family!r}")
    if not sim_script.endswith("simulation-v21-cuda.py"):
        raise ValueError(f"sim_script must point to simulation-v21-cuda.py, observed={sim_script!r}")
    if sim_script_name != "simulation-v21-cuda.py":
        raise ValueError(f"sim_script_name must be simulation-v21-cuda.py, observed={sim_script_name!r}")


def assert_v21_semantic_provenance(payload: Mapping[str, Any]) -> None:
    for key, allowed in V21_REQUIRED_SEMANTIC_PROVENANCE.items():
        value = str(payload.get(key) or "").strip()
        if value not in allowed:
            raise ValueError(f"{key} must be one of {list(allowed)}, observed={value!r}")


def assert_spark_semantics_lock(*, payload: Mapping[str, Any], report_text: str) -> None:
    assert_v21_semantic_provenance(payload)
    lowered = str(report_text or "").lower()
    for token in FORMAL_SPARK_BLOCKLIST:
        if token in lowered:
            raise ValueError(f"Formal/event spark language blocked without certification: {token!r}")


def assert_summary_payload_semantics_lock(summary_payload: Mapping[str, Any]) -> None:
    text_blob = "\n".join(_collect_text_fragments(summary_payload)).lower()
    for token in FORMAL_SPARK_BLOCKLIST:
        if token in text_blob:
            raise ValueError(f"Summary/report semantic lock failed due to formal/event language: {token!r}")


def assert_split_claim_boundary(*, report_text: str, certification_artifacts_present: bool) -> None:
    lowered = str(report_text or "").lower()
    mentions_split_claim = any(token in lowered for token in FORMAL_SPARK_BLOCKLIST)
    if mentions_split_claim and not certification_artifacts_present:
        raise ValueError("Split-claim boundary violation: certification artifacts are required.")


def assert_hidden_forcing_provenance_in_source(sim_source_text: str) -> None:
    source = str(sim_source_text or "")
    required_tokens = (
        "SPARK_PROXY_DIRECT_FORCE_SCALE",
        "SPARK_PROXY_DIRECT_FORCE_MODE",
        "dV -= SPARK_PROXY_DIRECT_FORCE_SCALE * spark_mask",
        '"spark_proxy_direct_force_scale": float(SPARK_PROXY_DIRECT_FORCE_SCALE)',
        '"spark_proxy_direct_force_mode": SPARK_PROXY_DIRECT_FORCE_MODE',
    )
    missing = [token for token in required_tokens if token not in source]
    if missing:
        raise ValueError(f"Hidden forcing guard failed; missing explicit forcing provenance tokens: {missing}")


def assert_direct_force_ablation_numeric_witness(
    *,
    run_summary: Mapping[str, Any],
    zero_scale_tolerance: float = 1e-12,
) -> None:
    required = (
        "spark_proxy_direct_force_scale",
        "spark_proxy_direct_force_l1_mean",
        "spark_proxy_direct_force_l1_p95",
        "spark_proxy_direct_force_abs_max_mean",
        "spark_proxy_direct_force_abs_max_p95",
        "spark_proxy_direct_force_step_witness_stage",
    )
    missing = [key for key in required if key not in run_summary]
    if missing:
        raise ValueError(f"Direct-force numeric witness missing required run_summary keys: {missing}")

    stage = str(run_summary.get("spark_proxy_direct_force_step_witness_stage") or "").strip()
    if stage != "post_core_pre_closure":
        raise ValueError(
            "Direct-force numeric witness stage drift detected: "
            f"expected='post_core_pre_closure' observed={stage!r}"
        )

    scale = float(run_summary.get("spark_proxy_direct_force_scale"))
    l1_mean = float(run_summary.get("spark_proxy_direct_force_l1_mean"))
    l1_p95 = float(run_summary.get("spark_proxy_direct_force_l1_p95"))
    abs_max_mean = float(run_summary.get("spark_proxy_direct_force_abs_max_mean"))
    abs_max_p95 = float(run_summary.get("spark_proxy_direct_force_abs_max_p95"))

    if l1_mean < 0.0 or l1_p95 < 0.0 or abs_max_mean < 0.0 or abs_max_p95 < 0.0:
        raise ValueError("Direct-force numeric witness must be non-negative on all aggregate surfaces.")

    tolerance = float(zero_scale_tolerance)
    if abs(scale) <= tolerance:
        max_abs = max(abs(l1_mean), abs(l1_p95), abs(abs_max_mean), abs(abs_max_p95))
        if max_abs > tolerance:
            raise ValueError(
                "Direct-force ablation witness failed: scale resolved to zero but runtime witness is non-zero "
                f"(max_abs={max_abs:.6e}, tolerance={tolerance:.6e})."
            )


def assert_v21_sim_source_identity_boundary(sim_source_text: str) -> None:
    source = str(sim_source_text or "")
    required_tokens = (
        'SIM_FAMILY = "v21"',
        'SIM_VERSION = "v21"',
        'PARENT_SIM_FAMILY = "v19"',
        'PARENT_SIM_PATH = Path(__file__).with_name("simulation-v19-cuda.py")',
        'SPARK_SEMANTICS = "proxy_instability"',
        'SPLIT_SEMANTICS = "none"',
        '"spark_semantics": SPARK_SEMANTICS',
        '"split_semantics": SPLIT_SEMANTICS',
    )
    missing = [token for token in required_tokens if token not in source]
    if missing:
        raise ValueError(f"v21 identity boundary smoke failed; missing tokens: {missing}")


def assert_direct_runner_path_guard(script_path: Path) -> None:
    text = script_path.read_text(encoding="utf-8")
    if "--sim-script" not in text:
        raise ValueError("Direct runner path guard failed: --sim-script argument is missing.")
    if 'sim_script = ROOT / "simulations" / "active" / "simulation-v19-cuda.py"' in text:
        raise ValueError("Direct runner path guard failed: hardcoded v19 simulator path remains.")
    if "_resolve_sim_script(" not in text:
        raise ValueError("Direct runner path guard failed: sim-script resolution helper is missing.")
    if "spec.sim_script" not in text:
        raise ValueError("Direct runner path guard failed: runtime command does not use resolved sim-script.")


def build_v19_claim_surface_snapshot(
    *,
    repo_root: Path,
    relative_globs: Sequence[str] = DEFAULT_V19_CLAIM_SURFACE_GLOBS,
) -> dict[str, str]:
    return v20_guardrails.build_claim_surface_snapshot(repo_root=repo_root, relative_globs=relative_globs)


def assert_v19_claim_surface_unchanged(before: Mapping[str, str], after: Mapping[str, str]) -> None:
    v20_guardrails.assert_claim_surface_unchanged(before, after)


def build_contract_projection(last_stage_rows: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    assert_required_stage_surfaces(last_stage_rows)
    run_summary = last_stage_rows.get("run_summary")
    if not isinstance(run_summary, Mapping):
        raise ValueError("run_summary stage must be an object")
    assert_required_run_summary_keys_types(run_summary)
    return {
        "required_stages": list(V21_REQUIRED_STAGE_SURFACES),
        "run_summary_types": {
            key: V21_REQUIRED_RUN_SUMMARY_TYPES[key] for key in sorted(V21_REQUIRED_RUN_SUMMARY_TYPES.keys())
        },
    }


def assert_schema_drift_compatible(*, projection: Mapping[str, Any]) -> None:
    stages = projection.get("required_stages")
    if stages != list(V21_REQUIRED_STAGE_SURFACES):
        raise ValueError(f"Schema drift on required stages: observed={stages!r}")
    observed_types = projection.get("run_summary_types")
    if observed_types != {k: V21_REQUIRED_RUN_SUMMARY_TYPES[k] for k in sorted(V21_REQUIRED_RUN_SUMMARY_TYPES.keys())}:
        raise ValueError(f"Schema drift on required run_summary key types: observed={observed_types!r}")


def run_small_compatibility_smoke_suite(
    *,
    last_stage_rows: Mapping[str, Mapping[str, Any]],
    report_text: str,
) -> dict[str, Any]:
    assert_required_stage_surfaces(last_stage_rows)
    run_summary = last_stage_rows.get("run_summary") or {}
    if not isinstance(run_summary, Mapping):
        raise ValueError("run_summary stage must be a mapping")
    assert_required_run_summary_keys_types(run_summary)
    assert_v21_identity_tuple(run_summary)
    assert_spark_semantics_lock(payload=run_summary, report_text=report_text)
    projection = build_contract_projection(last_stage_rows)
    assert_schema_drift_compatible(projection=projection)
    return {
        "status": "ok",
        "required_stages": list(V21_REQUIRED_STAGE_SURFACES),
        "required_run_summary_keys": sorted(V21_REQUIRED_RUN_SUMMARY_TYPES.keys()),
    }


def assert_performance_baseline(
    *,
    measured_seconds: float,
    baseline_seconds: float,
    max_regression_ratio: float,
) -> None:
    measured = float(measured_seconds)
    baseline = float(baseline_seconds)
    ratio = float(max_regression_ratio)
    if baseline <= 0.0:
        raise ValueError("baseline_seconds must be > 0")
    if ratio < 1.0:
        raise ValueError("max_regression_ratio must be >= 1.0")
    if measured > baseline * ratio:
        raise ValueError(
            "Performance baseline smoke failed: "
            f"measured={measured:.6f}s baseline={baseline:.6f}s max_ratio={ratio:.4f}"
        )
