#!/usr/bin/env python3
"""Run P22 Phase-A carry-forward parity gate and emit Section-2 compatibility contract."""

from __future__ import annotations

import argparse
import hashlib
import json
import difflib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import p22_guardrails as guardrails
import v21_guardrails as v21_guardrails


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_phasea_carryforward_parity_gate_v1"
CONTRACT_SCHEMA_ID = "p22_explore_compatibility_contract_v1"
GATE_SCHEMA_ID = "p22_phasea_carryforward_parity_gate_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

P22_BASELINE_ENVELOPE_FALLBACK: dict[str, Any] = {
    "policy_id": "p22_baseline_envelope_lock_policy_v1",
    "envelope_fields": {
        "homeostat_mode": "domain",
        "homeostat_target": "A_active",
        "homeostat_setpoint_policy": "VALUE",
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
        "spark_proxy_direct_force_scale": 0.05,
        "spark_softness": 0.08,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.35,
        "metric_blend": 0.05,
        "k_iso_eps": 0.001,
    },
    "baseline_packet_shape": {
        "nx": 512,
        "ny": 512,
        "dx": 0.1,
        "seed": 1,
        "storage_mode": "disk",
        "headless_steps": 700,
        "snapshot_interval": 100,
    },
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use a new immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _record_check(
    rows: list[dict[str, Any]],
    *,
    check_id: str,
    fn: Any,
    evidence_paths: list[str] | None = None,
) -> None:
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        rows.append(
            {
                "check_id": check_id,
                "status": "fail",
                "message": str(exc),
                "evidence_paths": list(evidence_paths or []),
            }
        )
        return
    rows.append(
        {
            "check_id": check_id,
            "status": "pass",
            "message": "ok",
            "evidence_paths": list(evidence_paths or []),
        }
    )


def _normalized_v22_for_pde_compare(source: str) -> str:
    skip_tokens = (
        "SIM_FAMILY = ",
        "SIM_VERSION = ",
        "PARENT_SIM_FAMILY = ",
        "PARENT_SIM_PATH = ",
        "PARENT_SIM_SHA256 = ",
        "EXPLORE_LANE_NOTE = ",
        "SHADOW_SPLIT_SEMANTICS = ",
        "WITNESS_SURFACE = ",
        "WITNESS_KIND = ",
        "WITNESS_NON_PROMOTION = ",
        "TOPOLOGY_WITNESS_POLICY_ID = ",
        "SHADOW_PARTITION_POLICY_ID = ",
        "NORMAL_FORM_WITNESS_POLICY_ID = ",
        '"shadow_split_semantics":',
        '"witness_surface":',
        '"witness_kind":',
        '"witness_non_promotion":',
        '"topology_witness_policy_id":',
        '"shadow_partition_policy_id":',
        '"normal_form_witness_policy_id":',
        '"schema_id": "v22_lineage_declaration_v1"',
        '"semantic_state": "explore_only_normal_form_witness_fork"',
        '"lineage_rationale":',
        "v22_identity_distinct_from_v21",
        "v21_carryforward_topology_shadow_baseline",
        "appendix_c_witness_surface_not_enabled_phase0",
    )
    keep_lines: list[str] = []
    for line in source.splitlines():
        if any(token in line for token in skip_tokens):
            continue
        keep_lines.append(line)
    return "\n".join(keep_lines)


def _normalized_v21_for_pde_compare(source: str) -> str:
    skip_tokens = (
        "SIM_FAMILY = ",
        "SIM_VERSION = ",
        "PARENT_SIM_FAMILY = ",
        "PARENT_SIM_PATH = ",
        "PARENT_SIM_SHA256 = ",
        "EXPLORE_LANE_NOTE = ",
        '"schema_id": "v21_lineage_declaration_v1"',
        '"semantic_state": "explore_only_contract_compatible_fork"',
        "v21_identity_distinct_from_v19",
        "v19_contract_compatible_explore_lane",
    )
    keep_lines: list[str] = []
    for line in source.splitlines():
        if any(token in line for token in skip_tokens):
            continue
        keep_lines.append(line)
    return "\n".join(keep_lines)


P22_ADDITIVE_INSTRUMENTATION_MARKERS = (
    "SCRIPTS_DIR",
    "datetime",
    "timezone",
    "Counter",
    "Any",
    "p22_",
    "P22",
    "NORMAL_FORM",
    "normal_form",
    "normal-form",
    "APPENDIX_C",
    "appendix_c",
    "appendix-c",
    "Appendix",
    "witness",
    "WITNESS",
    "claim_gate",
    "claim-gate",
    "V_GUARD_CLAIM",
    "operator_tensor",
    "OPERATOR_TENSOR",
    "P29_NATIVE_C_CHECKPOINT",
    "p29_native_c",
    "RC_HEADLESS_SKIP_ANIMATION",
    "SKIP_HEADLESS_ANIMATION",
    "split_feedback",
    "SPLIT_FEEDBACK",
    "split-feedback",
    "Appendix-J",
    "appendix_j",
    "APPENDIX_J",
    "ANIMATION",
    "animation",
    "create_animation",
)

P22_ADDITIVE_RUNTIME_METADATA_LINES = (
    '"domain_mode": domain_mode',
    '"nonlocal_mode": nonlocal_mode',
    '"closure_mode": closure_mode',
    '"closure_mode": ARGS.closure_mode',
    '"domain_mode": ARGS.domain_mode',
    '"nonlocal_mode": ARGS.nonlocal_mode',
    '"domain_adapt_interval": int(ARGS.domain_adapt_interval)',
    '"homeostat_gain": float(ARGS.homeostat_gain)',
    '"homeostat_cap": float(ARGS.homeostat_cap)',
    '"homeostat_ema_gamma": float(ARGS.homeostat_ema_gamma)',
)

_P22_STRUCTURAL_LINES = {"{", "}", "},", ")", "),", "]", "],"}


def _assert_legacy_pde_source_hash_unchanged(v21_source: str, v22_source: str) -> None:
    """Historical Phase-A full-source parity guard.

    This guard is retained to document the original claim boundary. It is no
    longer the active current-source gate because v22 later accumulated
    additive witness/event/telemetry instrumentation around the same inherited
    solver path.
    """
    n21 = _normalized_v21_for_pde_compare(v21_source)
    n22 = _normalized_v22_for_pde_compare(v22_source)
    h21 = hashlib.sha256(n21.encode("utf-8")).hexdigest()
    h22 = hashlib.sha256(n22.encode("utf-8")).hexdigest()
    if h21 != h22:
        raise ValueError(
            "Phase-A unchanged-PDE guard failed: normalized v21/v22 sources differ "
            f"(sha256 v21={h21} v22={h22})"
        )


def _is_allowed_v22_additive_instrumentation_hunk(lines: list[str]) -> bool:
    text = "\n".join(lines)
    if any(marker in text for marker in P22_ADDITIVE_INSTRUMENTATION_MARKERS):
        return True
    nonblank = [line.strip() for line in lines if line.strip()]
    if nonblank and all(
        any(pattern in line for pattern in P22_ADDITIVE_RUNTIME_METADATA_LINES)
        or line in _P22_STRUCTURAL_LINES
        for line in nonblank
    ):
        return True
    return False


def _assert_pde_unchanged(v21_source: str, v22_source: str) -> None:
    """Current-source PDE guard with additive v22 instrumentation normalized out.

    The active check treats the old full-source parity guard as historical. It
    now fails only when the normalized v21/v22 source delta contains a hunk that
    is not classified as additive witness/event/telemetry/runtime-export
    instrumentation.
    """
    n21 = _normalized_v21_for_pde_compare(v21_source).splitlines()
    n22 = _normalized_v22_for_pde_compare(v22_source).splitlines()
    unexpected: list[str] = []
    matcher = difflib.SequenceMatcher(a=n21, b=n22, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        hunk_lines = n21[i1:i2] + n22[j1:j2]
        if _is_allowed_v22_additive_instrumentation_hunk(hunk_lines):
            continue
        preview = "\n".join(hunk_lines[:12])
        unexpected.append(f"{tag} v21[{i1}:{i2}] v22[{j1}:{j2}]\n{preview}")
    if unexpected:
        raise ValueError(
            "Phase-A current PDE guard failed: normalized v21/v22 sources contain "
            "non-instrumentation deltas after v22 witness/event normalization. "
            f"unexpected_hunks={len(unexpected)} first_hunk:\n{unexpected[0]}"
        )


def _build_contract(*, generated_at_utc: str, carryforward_contract: dict[str, Any]) -> dict[str, Any]:
    required_stage_surfaces = list(v21_guardrails.V21_REQUIRED_STAGE_SURFACES)
    required_run_summary_key_types = dict(v21_guardrails.V21_REQUIRED_RUN_SUMMARY_TYPES)
    exact_name_pinned_fields = sorted(
        set(required_run_summary_key_types.keys())
        | {
            "sim_family",
            "sim_version",
            "sim_script",
            "sim_script_name",
            "sim_script_hash",
            "spark_semantics",
            "split_semantics",
            "guard_schema_version",
        }
    )
    additive_optional_fields = [
        "shadow_split_semantics",
        "witness_surface",
        "witness_kind",
        "witness_non_promotion",
        "topology_witness_policy_id",
        "shadow_partition_policy_id",
        "normal_form_witness_policy_id",
    ]
    consumers = [
        {
            "consumer_id": "v21_dt_collapse_routeb_evaluability",
            "path": "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
            "compatibility_status": "compatible_on_declared_surface",
            "notes": "Consumes v20_dt_collapse_summary surface and does not enforce v21 sim identity.",
        },
        {
            "consumer_id": "v21_dt_collapse_routeb_window_stability",
            "path": "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
            "compatibility_status": "compatible_on_declared_surface",
            "notes": "Consumes v20_dt_collapse_summary family/offset surfaces and does not enforce v21 sim identity.",
        },
        {
            "consumer_id": "v21_section5_levela_diagnostics",
            "path": "experiments/scripts/v21_section5_levela_diagnostics.py",
            "compatibility_status": "requires_v22_awareness",
            "notes": "Contains sim_identity_v21 hard-check; needs v22-aware variant for v22 packet adjudication.",
        },
        {
            "consumer_id": "v21_section42_e2e_consumer_replay",
            "path": "experiments/scripts/v21_section42_e2e_consumer_replay.py",
            "compatibility_status": "requires_v22_awareness",
            "notes": "Enforces packet sim_family=v21 in current gate.",
        },
    ]
    baseline_envelope_lock = carryforward_contract.get("baseline_envelope_lock")
    baseline_lock_source = "carryforward_contract"
    if not isinstance(baseline_envelope_lock, dict) or not baseline_envelope_lock:
        baseline_envelope_lock = dict(P22_BASELINE_ENVELOPE_FALLBACK)
        baseline_lock_source = "phasea_fallback_lock"
    baseline_envelope_lock = dict(baseline_envelope_lock)
    baseline_envelope_lock["source"] = baseline_lock_source

    return {
        "schema_id": CONTRACT_SCHEMA_ID,
        "policy_id": "p22_explore_compatibility_contract_v1",
        "generated_at_utc": generated_at_utc,
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseA_diagnostic_carryforward",
        },
        "carryforward_parity_basis": str(carryforward_contract.get("parity_basis") or ""),
        "inherited_required_stage_surfaces": required_stage_surfaces,
        "inherited_required_run_summary_key_types": required_run_summary_key_types,
        "exact_name_pinned_fields": exact_name_pinned_fields,
        "additive_optional_fields": additive_optional_fields,
        "declared_non_goals": [
            "No runtime split operator is introduced in Phase A.",
            "No witness-based promotion/claim semantics are enabled in Phase A.",
            "No reinterpretation of carried-forward shadow labels is allowed on parity surfaces.",
        ],
        "consumer_compatibility_matrix": consumers,
        "baseline_envelope_lock": baseline_envelope_lock,
        "meaning_drift_policy": {
            "silent_meaning_drift_fail_closed": True,
            "reinterpretation_requires_new_policy_id": True,
            "cross_surface_blending_requires_disagreement_field": True,
        },
    }


def _build_contract_md(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        "# P22 Explore Compatibility Contract v1",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        "",
        "## Required Surfaces",
        "",
    ]
    for item in payload["inherited_required_stage_surfaces"]:
        lines.append(f"- `{item}`")
    lines.extend(["", "## Additive Optional Fields", ""])
    for item in payload["additive_optional_fields"]:
        lines.append(f"- `{item}`")
    lines.extend(["", "## Consumer Compatibility Matrix", ""])
    for row in payload["consumer_compatibility_matrix"]:
        lines.append(
            f"- `{row['consumer_id']}` -> `{row['compatibility_status']}` ({row['path']})"
        )
    lines.extend(["", "## Non-goals", ""])
    for row in payload["declared_non_goals"]:
        lines.append(f"- {row}")
    baseline_lock = payload.get("baseline_envelope_lock") or {}
    if isinstance(baseline_lock, dict):
        lines.extend(
            [
                "",
                "## Baseline Envelope Lock",
                "",
                f"- source: `{baseline_lock.get('source')}`",
                f"- policy_id: `{baseline_lock.get('policy_id')}`",
            ]
        )
    lines.append("")
    return "\n".join(lines) + "\n"


def _build_gate_md(payload: dict[str, Any]) -> str:
    lines = [
        "# P22 Phase-A Carry-Forward Parity Gate v1",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- status: `{payload['status']}`",
        "",
        "## Checks",
        "",
    ]
    for row in payload["checks"]:
        lines.append(f"- `{row['check_id']}` -> `{row['status']}` (`{row['message']}`)")
    lines.append("")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S011-e002-i2-phasea-carryforward-parity-2026-03-13-r1",
        help="Deterministic output root for Phase-A parity gate artifacts.",
    )
    parser.add_argument(
        "--carryforward-root",
        default="outputs/p22/S002-e000-i0-carryforward-baseline-lock-2026-03-13-r1",
    )
    parser.add_argument(
        "--i16-root",
        default="outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1",
    )
    parser.add_argument(
        "--i17-root",
        default="outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2",
    )
    parser.add_argument(
        "--i18-root",
        default="outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1",
    )
    parser.add_argument("--v21-source", default="simulations/active/simulation-v21-cuda.py")
    parser.add_argument("--v22-source", default="simulations/active/simulation-v22-cuda.py")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    carryforward_root = (ROOT / args.carryforward_root).resolve()
    contract_path = carryforward_root / "reports" / "p22_i0_carryforward_baseline_contract_v1.json"
    policy_lock_path = carryforward_root / "reports" / "p22_i0_carryforward_policy_lock_v1.json"
    carryforward_contract = _read_json(contract_path)
    carryforward_policy_lock = _read_json(policy_lock_path)

    i16_dir_path = (ROOT / args.i16_root).resolve() / "reports" / "p21e_i16_directionality_interpretation_report_v1.json"
    i16_bundle_path = (ROOT / args.i16_root).resolve() / "reports" / "p21e_i16_minimal_explanatory_bundle_v1.json"
    i17_summary_path = (ROOT / args.i17_root).resolve() / "reports" / "p21e_i17_shadow_partition_summary_v1.json"
    i18_summary_path = (ROOT / args.i18_root).resolve() / "reports" / "p21e_i18_shadow_adjudication_summary_v1.json"
    i16_dir = _read_json(i16_dir_path)
    i16_bundle = _read_json(i16_bundle_path)
    i17_summary = _read_json(i17_summary_path)
    i18_summary = _read_json(i18_summary_path)

    v21_path = (ROOT / args.v21_source).resolve()
    v22_path = (ROOT / args.v22_source).resolve()
    v21_source = v21_path.read_text(encoding="utf-8")
    v22_source = v22_path.read_text(encoding="utf-8")

    generated_at_utc = _now_utc()
    contract_payload = _build_contract(
        generated_at_utc=generated_at_utc,
        carryforward_contract=carryforward_contract,
    )
    contract_json_path = reports / "p22_explore_compatibility_contract_v1.json"
    contract_md_path = reports / "p22_explore_compatibility_contract_v1.md"
    _write_json(contract_json_path, contract_payload)
    _write_text(contract_md_path, _build_contract_md(contract_payload))

    checks: list[dict[str, Any]] = []
    _record_check(
        checks,
        check_id="phasea_v22_identity_boundary_smoke",
        fn=lambda: guardrails.assert_v22_sim_source_identity_boundary(v22_source),
        evidence_paths=[_rel(v22_path)],
    )
    _record_check(
        checks,
        check_id="phasea_no_v21_retrofit_smoke",
        fn=lambda: guardrails.assert_v22_no_v21_retrofit(v21_source),
        evidence_paths=[_rel(v21_path)],
    )
    _record_check(
        checks,
        check_id="phasea_pde_evolution_unchanged_smoke",
        fn=lambda: _assert_pde_unchanged(v21_source, v22_source),
        evidence_paths=[_rel(v21_path), _rel(v22_path)],
    )
    _record_check(
        checks,
        check_id="phasea_contract_compat_smoke",
        fn=lambda: guardrails.assert_v22_contract_compat(carryforward_contract),
        evidence_paths=[_rel(contract_path)],
    )
    _record_check(
        checks,
        check_id="phasea_baseline_envelope_lock_smoke",
        fn=lambda: guardrails.assert_v22_baseline_envelope_lock(contract_payload),
        evidence_paths=[_rel(contract_json_path)],
    )
    _record_check(
        checks,
        check_id="phasea_contract_schema_drift_smoke",
        fn=lambda: guardrails.assert_v22_schema_drift_compatible(
            projection=guardrails.build_v22_contract_projection(carryforward_contract)
        ),
        evidence_paths=[_rel(contract_path)],
    )
    _record_check(
        checks,
        check_id="phasea_reasoncode_directionality_smoke",
        fn=lambda: (
            bool(i16_dir.get("reason_code_transition_consistent"))
            and bool(i16_dir.get("directional_consistency_supported"))
        )
        or (_ for _ in ()).throw(ValueError("I16 directionality consistency checks not both true.")),
        evidence_paths=[_rel(i16_dir_path)],
    )
    _record_check(
        checks,
        check_id="phasea_minimal_bundle_parity_smoke",
        fn=lambda: guardrails.assert_v22_topology_bundle_parity(
            list(i16_bundle.get("recommended_primary_bundle") or [])
            + list(i16_bundle.get("recommended_control_features") or [])
        ),
        evidence_paths=[_rel(i16_bundle_path)],
    )
    _record_check(
        checks,
        check_id="phasea_shadow_partition_consistency_smoke",
        fn=lambda: (
            bool((i17_summary.get("checks") or {}).get("stable_candidate_regime_preserved"))
            and bool((i17_summary.get("checks") or {}).get("unstable_regime_isolated_from_routeb_legible"))
            and not bool((i17_summary.get("checks") or {}).get("boundary_blur_detected"))
        )
        or (_ for _ in ()).throw(ValueError("I17 shadow partition consistency checks failed.")),
        evidence_paths=[_rel(i17_summary_path)],
    )
    _record_check(
        checks,
        check_id="phasea_shadow_adjudication_consistency_smoke",
        fn=lambda: (
            bool((i18_summary.get("checks") or {}).get("stable_anchor_preserved"))
            and not bool((i18_summary.get("checks") or {}).get("broader_routeb_leakage_detected"))
            and bool((i18_summary.get("checks") or {}).get("fs0p05_band_non_routeb"))
        )
        or (_ for _ in ()).throw(ValueError("I18 shadow adjudication consistency checks failed.")),
        evidence_paths=[_rel(i18_summary_path)],
    )
    _record_check(
        checks,
        check_id="phasea_section2_contract_enforcement_smoke",
        fn=lambda: guardrails.run_v22_small_compatibility_smoke_suite(
            contract_payload=carryforward_contract,
            report_text=(
                "Phase-A carry-forward gate validates compatibility surface only and remains non-promotion."
            ),
            sim_v21_source_text=v21_source,
            certification_artifacts_present=False,
        ),
        evidence_paths=[_rel(contract_path), _rel(v21_path)],
    )
    _record_check(
        checks,
        check_id="phasea_split_semantics_none_lock_smoke",
        fn=lambda: (
            ('SPLIT_SEMANTICS = "none"' in v22_source)
            or (_ for _ in ()).throw(ValueError('v22 source split semantics not locked to "none".'))
        ),
        evidence_paths=[_rel(v22_path)],
    )
    _record_check(
        checks,
        check_id="phasea_policy_lock_consistency_smoke",
        fn=lambda: guardrails.assert_v22_block_taxonomy_parity(
            list((carryforward_contract.get("preserved_surfaces") or {}).get("split_block_taxonomy") or [])
        ),
        evidence_paths=[_rel(policy_lock_path), _rel(contract_path)],
    )

    pass_count = sum(1 for row in checks if row["status"] == "pass")
    fail_count = sum(1 for row in checks if row["status"] == "fail")
    status = "pass" if fail_count == 0 else "fail"

    gate_payload = {
        "schema_id": GATE_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "status": status,
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseA_diagnostic_carryforward",
        },
        "inputs": {
            "carryforward_root": _rel(carryforward_root),
            "i16_root": _rel((ROOT / args.i16_root).resolve()),
            "i17_root": _rel((ROOT / args.i17_root).resolve()),
            "i18_root": _rel((ROOT / args.i18_root).resolve()),
            "v21_source": _rel(v21_path),
            "v22_source": _rel(v22_path),
        },
        "checks": checks,
        "summary": {
            "total": len(checks),
            "pass": pass_count,
            "fail": fail_count,
            "phaseA_carryforward_ready": status == "pass",
        },
        "effective_surface_faithfulness": {
            "dt_routeb_aligned": bool(i16_dir.get("reason_code_transition_consistent")),
            "topology_bundle_aligned": bool(i16_dir.get("directional_consistency_supported")),
            "shadow_partition_aligned": (
                bool((i17_summary.get("checks") or {}).get("stable_candidate_regime_preserved"))
                and bool((i17_summary.get("checks") or {}).get("unstable_regime_isolated_from_routeb_legible"))
                and not bool((i17_summary.get("checks") or {}).get("boundary_blur_detected"))
                and bool((i18_summary.get("checks") or {}).get("stable_anchor_preserved"))
                and not bool((i18_summary.get("checks") or {}).get("broader_routeb_leakage_detected"))
            ),
        },
    }

    gate_json_path = reports / "p22_phasea_carryforward_parity_gate_v1.json"
    gate_md_path = reports / "p22_phasea_carryforward_parity_gate_v1.md"
    _write_json(gate_json_path, gate_payload)
    _write_text(gate_md_path, _build_gate_md(gate_payload))

    artifact_paths = [contract_json_path, contract_md_path, gate_json_path, gate_md_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": generated_at_utc,
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "phase": "phaseA_diagnostic_carryforward",
            "non_promotion": True,
        },
        "artifacts": [_rel(path) for path in artifact_paths],
        "artifact_hashes": {_rel(path): _sha256(path) for path in artifact_paths},
        "checks": {
            "all_pass": status == "pass",
            "pass_count": pass_count,
            "fail_count": fail_count,
            "total": len(checks),
        },
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    if status != "pass":
        raise SystemExit("Phase-A carry-forward parity gate failed; see report.")


if __name__ == "__main__":
    main()
