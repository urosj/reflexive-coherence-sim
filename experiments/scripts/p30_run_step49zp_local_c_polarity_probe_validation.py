#!/usr/bin/env python3
"""P30 Step 49ZP / 30H H9: validate local C/polarity probe coupling."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    BASE_SCALAR_POLICY,
    EXPECTED_V22_SHA256,
    SIM_V22,
    SIM_V23,
    _aggregate,
    _classify_runs,
    _load_json,
    _rel,
    _rewrite_command_for_v23,
    _run_rows,
    _sanitize,
    _set_arg_value,
    _sha256,
    _write_json,
    _write_jsonl,
    _write_text,
)
from p30_run_step49zf_v23_lineage_aware_scalar_pair_search import (  # noqa: E402
    SOURCE_49Y_FEEDBACK_MANIFEST,
    SOURCE_49Y_NO_FEEDBACK_MANIFEST,
    SOURCE_49Y_SELECTION,
    SOURCE_49Y_SUMMARY,
    SOURCE_49ZC_ROWS,
    SOURCE_49ZD_SUMMARY,
    _selected_rows,
)
from p30_run_step49zj_min_component_pixels_validation import SOURCE_49ZI_SUMMARY  # noqa: E402
from p30_run_step49zo_mechanism_axis_refinement import (  # noqa: E402
    SOURCE_49ZN_LADDER,
    SOURCE_49ZN_MANIFEST,
    SOURCE_49ZN_SUMMARY,
    _no_feedback_baseline_runs,
    _scalar_baseline_runs,
)


OUT_ROOT = ROOT / "outputs/p30/step49zp-local-c-polarity-probe-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zp_local_c_polarity_probe_validation_summary_v1.json"

PROBE_MODE = "local_c_polarity_probe_v1"
PROBE_AUTHORITY = "p30_probe_only_intervention"
PROOF_ADMISSIBILITY = "non_admissible_for_native_rc_claims"
RESULT_AUTHORITY = "substrate_expressivity_probe_only"
INTERVENTION_MODE = "bounded_signed_local_C_delta_v1"
DETECTOR_MODE = "split_primary_local_polarity_v1"


INTRO = """\
Step 49ZP is also 30H H9: the first CUDA validation of the H8 local
C/polarity probe machinery.

It continues the 49ZN/49ZO lineage rather than starting a separate
implementation-only audit:

  49ZN observed:
    source-specific split-local two-center J coefficient feedback produced a
    bounded single-bipolar difference, not local two-center multiplication.

  49ZO observed:
    spacing/sigma, signed differential J coefficients, and split-primary
    orientation still preserved the bounded single-bipolar family.

The next question is therefore not another J coefficient-map tweak. 49ZP asks
what the simulator expresses when the intervention is explicitly moved to a
bounded local C/polarity probe.

This is probe-only. The policy must say so, the telemetry must say so, and the
classification must say so. A positive result would mean only:

  the substrate can express the observed geometry under a declared local
  C/polarity probe intervention.

It would not establish native recurrent polarity generation, identity,
reproduction, abundance, basin objecthood, learning, collapse, or agency.
"""


CLASSES = [
    {
        "class_id": "step49zp_h9_local_c_polarity_probe_validation",
        "definition": "First CUDA validation of v23 local_c_polarity_probe_v1 under the H8 probe-only contract.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_probe_authority_validated",
        "definition": "Probe rows emit p30_probe_only_intervention authority and native_rc_evidence=false.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_probe_detected_and_applied",
        "definition": "local_c_polarity_probe_v1 detected split-primary local support and applied bounded local C delta after execute_split.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_probe_fail_closed",
        "definition": "local_c_polarity_probe_v1 failed closed before applying a local C delta.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_probe_only_local_pair_candidate",
        "definition": "Probe-only local C/polarity coupling produced a local-pair delta candidate.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_probe_only_bounded_single_bipolar_difference",
        "definition": "Probe-only local C/polarity coupling produced bounded single-bipolar difference rather than local-pair multiplication.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_probe_control_competitive_response",
        "definition": "Probe response is also present in premature/control rows, so the result is substrate-expressivity only, not source-specific native evidence.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zp_no_native_rc_claim",
        "definition": "49ZP/H9 is non-admissible for native RC claims until later naturalization and withdrawal/no-probe validation.",
        "introduced_by": "P30 Step 49ZP / 30H H9",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZP / 30H H9 local C/polarity probe validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-selection", type=Path, default=SOURCE_49Y_SELECTION)
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-49zi-summary", type=Path, default=SOURCE_49ZI_SUMMARY)
    parser.add_argument("--source-49zn-summary", type=Path, default=SOURCE_49ZN_SUMMARY)
    parser.add_argument("--source-49zn-manifest", type=Path, default=SOURCE_49ZN_MANIFEST)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZN_LADDER)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zp_local_c_polarity_probe_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--endpoint-scalar-threshold-quantile", type=float, default=0.985)
    parser.add_argument("--endpoint-min-component-pixels", type=int, default=12)
    parser.add_argument("--endpoint-min-separation-px", type=float, default=4.0)
    parser.add_argument("--endpoint-max-separation-px", type=float, default=180.0)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    parser.add_argument("--max-delta-c", type=float, default=0.01)
    parser.add_argument("--support-radius-px", type=float, default=10.0)
    parser.add_argument("--sigma-px", type=float, default=3.0)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_local_probe_policy(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
    args: argparse.Namespace,
) -> dict[str, Any]:
    policy = _load_json(base_policy_path)
    policy_id = "p23_appendix_c_split_feedback_local_c_polarity_probe_policy_p30_step49zp_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zp_h9_local_c_polarity_probe_validation"
    policy.setdefault("scope", {})["purpose"] = "P30 Step 49ZP / 30H H9 probe-only local C/polarity validation."
    policy.setdefault("scope", {})["split_feedback_mode"] = PROBE_MODE
    policy.setdefault("scope", {})["probe_only"] = True
    policy.setdefault("scope", {})["native_rc_evidence"] = False

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = "Validate H8 local C/polarity probe as substrate-expressivity-only machinery."

    schema = policy.setdefault("policy_schema_validation", {})
    required = list(schema.get("required_contract_keys") or [])
    for key in ["probe_authority_contract", "local_c_polarity_probe_contract"]:
        if key not in required:
            required.append(key)
    schema["required_contract_keys"] = required

    contract = policy.setdefault("policy_contract", {})
    execution = contract.setdefault("execution_tranche", {})
    execution["stable_trusted_anchors_only"] = False
    execution["allowed_packet_ids"] = packet_ids
    packet_shape = contract.setdefault("baseline_packet_shape_contract", {})
    packet_shape["seed"] = "per_row"
    packet_shape["headless_steps"] = "per_regime"

    mode_contract = contract.setdefault("feedback_mode_contract", {})
    mode_contract["selected_mode"] = PROBE_MODE
    mode_contract["allowed_modes"] = [PROBE_MODE]

    coeff_contract = contract.setdefault("feedback_coefficient_map_contract", {})
    coeff_contract["mode"] = PROBE_MODE
    coeff_contract["coupling_beta"] = 0.15

    scalar_contract = contract.setdefault("scalar_pair_feedback_contract", {})
    scalar_contract["enabled"] = False

    contract["probe_authority_contract"] = {
        "authority": PROBE_AUTHORITY,
        "proof_admissibility": PROOF_ADMISSIBILITY,
        "native_rc_evidence": False,
        "result_authority": RESULT_AUTHORITY,
        "intended_use": "substrate_expressivity_probe",
        "naturalization_required_before_native_claim": True,
    }
    contract["local_c_polarity_probe_contract"] = {
        "enabled": True,
        "source_surface": "checkpoint_C0",
        "target_surface": "local_C",
        "detector_mode": DETECTOR_MODE,
        "intervention_mode": INTERVENTION_MODE,
        "max_delta_C": float(args.max_delta_c),
        "support_radius_px": float(args.support_radius_px),
        "sigma_px": float(args.sigma_px),
        "activation_step": "split_commit_plus_1",
        "no_retroactive_modification": True,
        "fail_closed_if_detector_missing": True,
    }

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "feedback_policy_id": policy_id,
        "feedback_policy_path": _rel(path),
        "feedback_policy_sha256": _sha256(path),
        "feedback_mode": PROBE_MODE,
        "probe_authority": PROBE_AUTHORITY,
        "proof_admissibility": PROOF_ADMISSIBILITY,
        "native_rc_evidence": False,
        "result_authority": RESULT_AUTHORITY,
        "source_surface": "checkpoint_C0",
        "target_surface": "local_C",
        "detector_mode": DETECTOR_MODE,
        "intervention_mode": INTERVENTION_MODE,
        "max_delta_C": float(args.max_delta_c),
        "support_radius_px": float(args.support_radius_px),
        "sigma_px": float(args.sigma_px),
    }


def _local_probe_rows(
    *,
    selected_rows: list[dict[str, Any]],
    probe_policy: dict[str, Any],
    out_root: Path,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for selected in selected_rows:
        role = _sanitize(str(selected["h6_role"]))
        hash_prefix = str(selected["feedback_source_run"]["selected_prepare_hash"])[:8]
        source_tag = _sanitize(str(selected["feedback_source_run"]["row_id"]))[:64]
        source_run = selected["feedback_source_run"]
        row_id = f"49zp_local_c_polarity_probe_{role}_{source_tag}_{hash_prefix}"
        run_dir = out_root / "local_c_polarity_probe" / row_id
        cmd = _rewrite_command_for_v23([str(item) for item in source_run["command"]], run_dir)
        _set_arg_value(cmd, "--appendix-c-split-feedback-policy-id", probe_policy["feedback_policy_id"])
        _set_arg_value(cmd, "--appendix-c-split-feedback-policy-path", probe_policy["feedback_policy_path"])
        rows.append(
            {
                "row_id": row_id,
                "mode": "local_c_polarity_probe",
                "feedback_enabled": True,
                "feedback_mode_expected": PROBE_MODE,
                "candidate_id": selected["candidate_id"],
                "source_prepare_row_id": selected["candidate_id"],
                "source_49y_row_id": source_run["row_id"],
                "h6_role": selected["h6_role"],
                "selection_role": selected["selection_role"],
                "row_role": selected["selection_role"],
                "load_id": selected["load_id"],
                "seed": int(selected["seed"]),
                "packet_id": str(source_run.get("packet_id") or ""),
                "selected_prepare_hash": str(source_run.get("selected_prepare_hash") or ""),
                "selected_prepare_step": int(source_run.get("selected_prepare_step") or 0),
                "checkpoint_scalar_pair_proxy": bool(selected["checkpoint_scalar_pair_proxy"]),
                "checkpoint_scalar_component_count": int(selected["checkpoint_scalar_component_count"]),
                "checkpoint_scalar_component_spread_px": float(selected["checkpoint_scalar_component_spread_px"]),
                "source_pair_relation_observed": bool(selected["source_pair_relation_observed"]),
                "source_candidate_class": selected["source_candidate_class"],
                "source_observed_post_split_class": selected["source_observed_post_split_class"],
                "source_pair_like_observed": bool(selected["source_pair_like_observed"]),
                "source_low_delta_observed": bool(selected["source_low_delta_observed"]),
                "early_c_restart_class": selected["early_c_restart_class"],
                "selector_class": selected["selector_class"],
                "selector_score": float(selected["selector_score"]),
                "source_49zc_split_feedback_class": selected["split_feedback_observed_post_split_class"],
                "source_49zc_split_feedback_transform_class": selected["split_feedback_transform_class"],
                "probe_authority_expected": PROBE_AUTHORITY,
                "probe_proof_admissibility_expected": PROOF_ADMISSIBILITY,
                "probe_native_rc_evidence_expected": False,
                "probe_result_authority_expected": RESULT_AUTHORITY,
                "run_dir": _rel(run_dir),
                "telemetry_dir": _rel(run_dir / "telemetry"),
                "checkpoint_dir": _rel(run_dir / "native_c_checkpoints"),
                "command": cmd,
                "status": "pending",
            }
        )
    return rows


def _local_probe_telemetry(path_raw: str | None) -> dict[str, Any]:
    if not path_raw:
        return {"available": False, "path": "", "reason": "missing_hook_path"}
    path = _repo(path_raw)
    if not path.exists():
        return {"available": False, "path": _rel(path), "reason": "missing_hook_file"}

    metadata: dict[str, Any] = {}
    execute_steps: list[int] = []
    active_steps: list[int] = []
    detected_steps: list[int] = []
    applied_steps: list[int] = []
    fail_closed_steps: list[int] = []
    activation_steps: list[int] = []
    modes = Counter()
    authorities = Counter()
    proofs = Counter()
    result_authorities = Counter()
    native_flags = Counter()
    reasons = Counter()
    fail_reasons = Counter()
    support_digests = Counter()
    delta_l1_values: list[float] = []
    delta_abs_max_values: list[float] = []
    center_separations: list[float] = []
    signed_lobe_deltas: list[float] = []
    support_pixels: list[int] = []

    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if record.get("record_type") == "hook_stream_metadata":
            metadata = record
            continue
        if record.get("stage") != "post_core_pre_closure":
            continue
        step = int(record.get("step") or 0)
        if str(record.get("appendix_c_split_status") or "") == "split_executed":
            execute_steps.append(step)
        mode = record.get("appendix_c_split_feedback_mode")
        if mode:
            modes[str(mode)] += 1
        if bool(record.get("appendix_c_split_feedback_active")):
            active_steps.append(step)
        activation = record.get("appendix_c_split_feedback_activation_step")
        if activation not in (None, "", 0):
            activation_steps.append(int(activation))
        if bool(record.get("appendix_c_local_c_polarity_probe_detected")):
            detected_steps.append(step)
        if bool(record.get("appendix_c_local_c_polarity_probe_applied")):
            applied_steps.append(step)
        if bool(record.get("appendix_c_local_c_polarity_probe_fail_closed")):
            fail_closed_steps.append(step)
        for key, counter in [
            ("appendix_c_local_c_polarity_probe_authority", authorities),
            ("appendix_c_local_c_polarity_probe_proof_admissibility", proofs),
            ("appendix_c_local_c_polarity_probe_result_authority", result_authorities),
            ("appendix_c_local_c_polarity_probe_reason", reasons),
            ("appendix_c_local_c_polarity_probe_fail_closed_reason", fail_reasons),
            ("appendix_c_local_c_polarity_probe_support_digest", support_digests),
        ]:
            value = record.get(key)
            if value not in (None, ""):
                counter[str(value)] += 1
        if "appendix_c_local_c_polarity_probe_native_rc_evidence" in record:
            native_flags[str(bool(record.get("appendix_c_local_c_polarity_probe_native_rc_evidence")))] += 1
        for key, target in [
            ("appendix_c_local_c_polarity_probe_delta_l1", delta_l1_values),
            ("appendix_c_local_c_polarity_probe_delta_abs_max", delta_abs_max_values),
            ("appendix_c_local_c_polarity_probe_center_separation_px", center_separations),
            ("appendix_c_local_c_polarity_probe_signed_lobe_delta", signed_lobe_deltas),
        ]:
            value = record.get(key)
            if isinstance(value, (int, float)):
                target.append(float(value))
        support_px = record.get("appendix_c_local_c_polarity_probe_support_pixel_count")
        if isinstance(support_px, int):
            support_pixels.append(int(support_px))

    nonempty_support = [key for key in support_digests if key]
    return {
        "available": True,
        "path": _rel(path),
        "metadata_feedback_mode": str(metadata.get("appendix_c_split_feedback_mode") or ""),
        "execute_steps": sorted(set(execute_steps)),
        "feedback_active_steps": sorted(set(active_steps)),
        "activation_steps": sorted(set(activation_steps)),
        "detected_steps": sorted(set(detected_steps)),
        "applied_steps": sorted(set(applied_steps)),
        "fail_closed_steps": sorted(set(fail_closed_steps)),
        "feedback_modes_seen": dict(sorted(modes.items())),
        "authority_counts": dict(sorted(authorities.items())),
        "proof_admissibility_counts": dict(sorted(proofs.items())),
        "result_authority_counts": dict(sorted(result_authorities.items())),
        "native_rc_evidence_counts": dict(sorted(native_flags.items())),
        "reason_counts": dict(sorted(reasons.items())),
        "fail_closed_reason_counts": dict(sorted(fail_reasons.items())),
        "support_digest_counts": dict(sorted(support_digests.items())),
        "support_digest_nonempty": bool(nonempty_support),
        "delta_l1_max": max(delta_l1_values) if delta_l1_values else 0.0,
        "delta_abs_max": max(delta_abs_max_values) if delta_abs_max_values else 0.0,
        "center_separation_px_max": max(center_separations) if center_separations else None,
        "signed_lobe_delta_abs_max": max((abs(x) for x in signed_lobe_deltas), default=0.0),
        "support_pixel_count_max": max(support_pixels) if support_pixels else 0,
    }


def _probe_runtime_class(telemetry: dict[str, Any]) -> str:
    if telemetry.get("fail_closed_steps"):
        return "step49zp_probe_fail_closed"
    if telemetry.get("detected_steps") and telemetry.get("applied_steps"):
        return "step49zp_probe_detected_and_applied"
    if telemetry.get("detected_steps"):
        return "step49zp_probe_detected_without_application"
    return "step49zp_probe_not_observed"


def _attach_probe_telemetry(
    *,
    runs: list[dict[str, Any]],
    row_audits: list[dict[str, Any]],
    classified: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    run_by_id = {str(row["row_id"]): row for row in runs}
    telemetry_by_id = {
        row_id: _local_probe_telemetry(row.get("hook_stream"))
        for row_id, row in run_by_id.items()
        if str(row.get("mode")) == "local_c_polarity_probe"
    }
    for audit in row_audits:
        telemetry = telemetry_by_id.get(str(audit["row_id"]))
        if telemetry is None:
            continue
        audit["local_c_polarity_probe_telemetry"] = telemetry
        audit["runtime_class"] = _probe_runtime_class(telemetry)
    for row in classified:
        telemetry = telemetry_by_id.get(str(row["row_id"]))
        if telemetry is None:
            continue
        row["runtime_class"] = _probe_runtime_class(telemetry)
        row["feedback_mode_expected"] = PROBE_MODE
        row["local_c_polarity_probe_detected_steps"] = telemetry.get("detected_steps") or []
        row["local_c_polarity_probe_applied_steps"] = telemetry.get("applied_steps") or []
        row["local_c_polarity_probe_fail_closed_steps"] = telemetry.get("fail_closed_steps") or []
        row["local_c_polarity_probe_support_digest_nonempty"] = bool(telemetry.get("support_digest_nonempty"))
        row["local_c_polarity_probe_delta_l1_max"] = float(telemetry.get("delta_l1_max") or 0.0)
        row["local_c_polarity_probe_delta_abs_max"] = float(telemetry.get("delta_abs_max") or 0.0)
        row["probe_authority_ok"] = PROBE_AUTHORITY in set(telemetry.get("authority_counts") or {})
        row["probe_proof_admissibility_ok"] = PROOF_ADMISSIBILITY in set(
            telemetry.get("proof_admissibility_counts") or {}
        )
        row["probe_result_authority_ok"] = RESULT_AUTHORITY in set(
            telemetry.get("result_authority_counts") or {}
        )
        row["probe_native_rc_evidence_false"] = "False" in set(
            telemetry.get("native_rc_evidence_counts") or {}
        )
        classes = [
            str(item)
            for item in row.get("assigned_row_classes") or []
            if not str(item).startswith("step49ze_")
        ]
        classes.extend(
            [
                "step49zp_h9_local_c_polarity_probe_validation",
                _probe_runtime_class(telemetry),
                "step49zp_no_native_rc_claim",
            ]
        )
        if row["probe_authority_ok"] and row["probe_native_rc_evidence_false"]:
            classes.append("step49zp_probe_authority_validated")
        if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate":
            classes.append("step49zp_probe_only_local_pair_candidate")
        elif bool(row.get("field_delta_present")):
            classes.append("step49zp_probe_only_bounded_single_bipolar_difference")
        row["assigned_row_classes"] = sorted(set(classes))
    return row_audits, classified


def _post_result_classification(
    *,
    classified: list[dict[str, Any]],
    local_runs: list[dict[str, Any]],
    no_feedback_runs: list[dict[str, Any]],
    scalar_baseline_runs: list[dict[str, Any]],
    args: argparse.Namespace,
) -> dict[str, Any]:
    probe_rows = [row for row in classified if str(row.get("mode")) == "local_c_polarity_probe"]
    source = [row for row in probe_rows if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
    controls = [row for row in probe_rows if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"]
    source_applied = sum(1 for row in source if row.get("local_c_polarity_probe_applied_steps"))
    control_applied = sum(1 for row in controls if row.get("local_c_polarity_probe_applied_steps"))
    source_field_delta = sum(1 for row in source if bool(row.get("field_delta_present")))
    control_field_delta = sum(1 for row in controls if bool(row.get("field_delta_present")))
    source_local_pair = sum(
        1 for row in source if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
    )
    source_bipolar = sum(
        1
        for row in source
        if str(row.get("delta_geometry_class")) == "resolved_single_bipolar_transform_without_pair_multiplication"
    )
    source_polarity_scar = sum(1 for row in source if str(row.get("delta_geometry_class")) == "polarity_bearing_scar")
    authority_ok = bool(probe_rows) and all(bool(row.get("probe_authority_ok")) for row in probe_rows)
    proof_ok = bool(probe_rows) and all(bool(row.get("probe_proof_admissibility_ok")) for row in probe_rows)
    native_false = bool(probe_rows) and all(bool(row.get("probe_native_rc_evidence_false")) for row in probe_rows)
    applied_rows = [row for row in probe_rows if row.get("local_c_polarity_probe_applied_steps")]
    digest_ok = bool(applied_rows) and all(
        bool(row.get("local_c_polarity_probe_support_digest_nonempty")) for row in applied_rows
    )
    delta_bound_ok = bool(probe_rows) and all(
        float(row.get("local_c_polarity_probe_delta_abs_max") or 0.0) <= float(args.max_delta_c) + 1e-9
        for row in probe_rows
    )
    applied_after_execute = True
    for row in probe_rows:
        execute_steps = [int(x) for x in row.get("execute_steps") or []]
        applied_steps = [int(x) for x in row.get("local_c_polarity_probe_applied_steps") or []]
        if execute_steps and applied_steps and min(applied_steps) <= min(execute_steps):
            applied_after_execute = False

    if source_local_pair:
        observed_class = "probe_only_local_pair_like_transform_candidate"
        verdict = "step49zp_probe_only_local_pair_candidate_observed_non_promoting"
    elif source_bipolar:
        observed_class = "probe_only_bounded_single_bipolar_difference"
        verdict = "step49zp_probe_only_bounded_single_bipolar_difference_non_promoting"
    elif source_polarity_scar:
        observed_class = "probe_only_polarity_bearing_scar"
        verdict = "step49zp_probe_only_polarity_scar_non_promoting"
    elif source_field_delta:
        observed_class = "probe_only_bounded_difference_without_resolved_polarity"
        verdict = "step49zp_probe_only_bounded_difference_non_promoting"
    else:
        observed_class = "probe_only_no_measurable_field_consequence"
        verdict = "step49zp_probe_no_measurable_consequence_non_promoting"

    control_competitive = bool(control_applied or control_field_delta)
    if control_competitive:
        observed_class = f"{observed_class}_control_competitive"

    return {
        "verdict": verdict,
        "observed_geometry_class": observed_class,
        "probe_runtime_validation_passed": bool(
            authority_ok and proof_ok and native_false and digest_ok and delta_bound_ok and applied_after_execute
        ),
        "authority_ok": authority_ok,
        "proof_admissibility_ok": proof_ok,
        "native_rc_evidence_false": native_false,
        "support_digest_ok": digest_ok,
        "delta_bound_ok": delta_bound_ok,
        "applied_after_execute": applied_after_execute,
        "source_probe_rows": len(source),
        "control_probe_rows": len(controls),
        "source_probe_applied_rows": source_applied,
        "control_probe_applied_rows": control_applied,
        "source_field_delta_rows": source_field_delta,
        "control_field_delta_rows": control_field_delta,
        "source_local_pair_delta_rows": source_local_pair,
        "source_bipolar_rows": source_bipolar,
        "source_polarity_scar_rows": source_polarity_scar,
        "control_competitive_probe_response": control_competitive,
        "source_delta_geometry_class_counts": dict(
            sorted(Counter(str(row.get("delta_geometry_class")) for row in source).items())
        ),
        "control_delta_geometry_class_counts": dict(
            sorted(Counter(str(row.get("delta_geometry_class")) for row in controls).items())
        ),
        "local_probe_run_count": len(local_runs),
        "reused_no_feedback_run_count": len(no_feedback_runs),
        "reused_j_coefficient_comparator_count": len(scalar_baseline_runs),
        "claim_boundary_class": "step49zp_probe_only_non_admissible_for_native_rc_claims",
    }


def _build_ladder(source_ladder_path: Path) -> dict[str, Any]:
    path = _repo(source_ladder_path)
    payload = _load_json(path) if path.exists() else {}
    if isinstance(payload, dict):
        out = dict(payload)
        classes = list(out.get("classes") or [])
    else:
        out = {}
        classes = []
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZPLocalCPolarityProbeValidationLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zp_h9_local_c_polarity_probe_validation"
    out["classes"] = classes
    out["step49zp_ladder"] = [
        "49zn_split_local_j_coefficient_bounded_bipolar_difference",
        "49zo_comparative_j_coefficient_axes_preserve_bounded_bipolar_difference",
        "h8_probe_only_local_c_polarity_coupling",
        "h9_policy_gated_probe_runtime_validation",
        "post_probe_geometry_classification",
        "mechanism_readback_or_probe_withdrawal_next",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZP / 30H H9 - Local C/Polarity Probe Validation",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Result",
        "",
        f"- Runs: {summary['run_pass_count']} / {summary['run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Observed geometry class: `{post['observed_geometry_class']}`",
        f"- Probe runtime validation: `{post['probe_runtime_validation_passed']}`",
        f"- Source applied rows: {post['source_probe_applied_rows']} / {post['source_probe_rows']}",
        f"- Control applied rows: {post['control_probe_applied_rows']} / {post['control_probe_rows']}",
        f"- Source local-pair rows: {post['source_local_pair_delta_rows']} / {post['source_probe_rows']}",
        f"- Source bipolar rows: {post['source_bipolar_rows']} / {post['source_probe_rows']}",
        "",
        "## Claim Boundary",
        "",
        "Probe output is substrate-expressivity evidence only and is non-admissible for native RC claims.",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_recommended_step"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    selected, feedback_manifest_source, _no_feedback_manifest_source = _selected_rows(args)
    source_49y_summary = _load_json(args.source_49y_summary)
    source_49zd_summary = _load_json(args.source_49zd_summary)
    source_49zi_summary = _load_json(args.source_49zi_summary)
    source_49zn_summary = _load_json(args.source_49zn_summary)
    source_49zn_manifest = _load_json(args.source_49zn_manifest)
    no_feedback_runs = _no_feedback_baseline_runs(source_49zn_manifest)
    scalar_baseline_runs = _scalar_baseline_runs(source_49zn_manifest)

    probe_policy = _write_local_probe_policy(
        out_root=out_root,
        base_policy_path=_repo(args.base_scalar_policy),
        source_feedback_manifest=feedback_manifest_source,
        selected_rows=selected,
        args=args,
    )
    planned_rows = _local_probe_rows(selected_rows=selected, probe_policy=probe_policy, out_root=out_root)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZPLocalCPolarityProbeValidationManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_49zn_summary": _rel(args.source_49zn_summary),
                "source_49zn_manifest": _rel(args.source_49zn_manifest),
                "source_49y_selection": _rel(args.source_49y_selection),
                "source_49zd_summary": _rel(args.source_49zd_summary),
                "source_49zi_summary": _rel(args.source_49zi_summary),
            },
            "probe_policy": probe_policy,
            "reused_no_feedback_rows": no_feedback_runs,
            "reused_j_coefficient_comparator_rows": scalar_baseline_runs,
            "planned_rows": planned_rows,
            "runs": [],
        }
        _write_json(manifest_path, manifest)
        runs = _run_rows(planned_rows, args, manifest_path)
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    classification_runs = list(no_feedback_runs) + list(runs)
    row_audits, classified = _classify_runs(classification_runs, args) if not args.dry_run else ([], [])
    row_audits, classified = _attach_probe_telemetry(
        runs=classification_runs,
        row_audits=row_audits,
        classified=classified,
    )
    aggregate = _aggregate(classified)
    post = _post_result_classification(
        classified=classified,
        local_runs=runs,
        no_feedback_runs=no_feedback_runs,
        scalar_baseline_runs=scalar_baseline_runs,
        args=args,
    )

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "h8_probe_mode_available_in_v23": PROBE_MODE in SIM_V23.read_text(encoding="utf-8"),
        "source_49zd_boundary_loaded": bool(source_49zd_summary.get("verdict")),
        "source_49zi_candidate_loaded": bool(source_49zi_summary.get("verdict")),
        "source_49zn_summary_loaded": bool(source_49zn_summary.get("verdict")),
        "selected_four_49y_rows": len(selected) == 4,
        "reused_four_no_feedback_rows": len(no_feedback_runs) == 4,
        "reused_four_j_coefficient_comparator_rows": len(scalar_baseline_runs) == 4,
        "planned_four_local_probe_rows": len(planned_rows) == 4,
        "probe_policy_written": _repo(probe_policy["feedback_policy_path"]).exists(),
        "all_local_probe_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "probe_runtime_validation_passed": bool(post.get("probe_runtime_validation_passed")) or bool(args.dry_run),
        "classified_rows_emitted": bool(classified) or bool(args.dry_run),
        "v23_commands_used": all(
            any(str(part).endswith("simulation-v23-cuda.py") for part in row.get("command", []))
            for row in planned_rows
        ),
        "probe_claim_boundary_non_native": (
            probe_policy["probe_authority"] == PROBE_AUTHORITY
            and probe_policy["proof_admissibility"] == PROOF_ADMISSIBILITY
            and not bool(probe_policy["native_rc_evidence"])
        ),
    }
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    verdict = post["verdict"] if not args.dry_run else "step49zp_dry_run_not_classified"

    if post["source_local_pair_delta_rows"]:
        next_step = (
            "Classify the probe-only local-pair candidate mechanistically, then test weakened/withdrawn probe variants. "
            "Do not promote until no-probe naturalization reproduces the class."
        )
    elif post["source_bipolar_rows"]:
        next_step = (
            "Treat direct local C/polarity coupling as still resolving into the bounded single-bipolar family. "
            "Next classify whether this family is a stable post-split scar/attractor before changing the probe."
        )
    else:
        next_step = (
            "Use the H9 telemetry to decide whether the missing object is detector phase, probe amplitude/support, "
            "or a different pre-split state surface; keep the next step probe-only or classification-only."
        )
    interpretation = (
        "49ZP/H9 validates the H8 local C/polarity probe as policy-gated probe machinery and classifies the "
        f"observed geometry as {post['observed_geometry_class']}. "
        "This is not native RC evidence. The useful result is the comparison between the previous J-coefficient "
        "family and the direct local C/polarity probe under the same selected split lineage."
    )

    summary = {
        "schema_name": "P30Step49ZPLocalCPolarityProbeValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZP",
        "h_phase": "H9",
        "phase_status": (
            "completed_probe_only_local_c_polarity_validation_non_promoting"
            if all(checks.values()) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_probe_only_local_c_polarity_validation")
        ),
        "promotion_status": "non_promoting_probe_only_substrate_expressivity",
        "verdict": verdict,
        "intro": INTRO,
        "source_49zn_verdict": source_49zn_summary.get("verdict"),
        "source_49zn_observed_geometry_class": (
            source_49zn_summary.get("post_result_classification") or {}
        ).get("observed_geometry_class"),
        "source_artifacts": {
            "source_49zn_summary": _rel(args.source_49zn_summary),
            "source_49zn_manifest": _rel(args.source_49zn_manifest),
            "source_49y_summary": _rel(args.source_49y_summary),
            "source_49zd_summary": _rel(args.source_49zd_summary),
            "source_49zi_summary": _rel(args.source_49zi_summary),
        },
        "files": {
            "sim_v22": _rel(SIM_V22),
            "sim_v23": _rel(SIM_V23),
            "base_policy": _rel(args.base_scalar_policy),
            "manifest": _rel(manifest_path),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
        },
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "run_pass_count": run_pass_count,
        "run_total_count": len(runs),
        "probe_policy": probe_policy,
        "post_result_classification": post,
        "aggregate_by_role_mode": aggregate,
        "classified_rows": classified,
        "interpretation": interpretation,
        "next_recommended_step": next_step,
        "claim_boundary": {
            "probe_only": True,
            "intervention_authority": PROBE_AUTHORITY,
            "proof_admissibility": PROOF_ADMISSIBILITY,
            "native_rc_evidence": False,
            "result_authority": RESULT_AUTHORITY,
            "substrate_expressivity_probe_only": True,
            "naturalization_required_before_native_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    audit_path = out_root / f"{args.artifact_stem}_row_audits.jsonl"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, _build_ladder(args.source_ladder))
    _write_jsonl(audit_path, row_audits)
    _write_jsonl(classified_path, classified)
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "runs": f"{run_pass_count}/{len(runs)}",
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "observed_geometry_class": post["observed_geometry_class"],
                "probe_runtime_validation_passed": post["probe_runtime_validation_passed"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if (args.dry_run or (run_pass_count == len(runs) and check_pass_count == len(checks))) else 1


if __name__ == "__main__":
    raise SystemExit(main())
