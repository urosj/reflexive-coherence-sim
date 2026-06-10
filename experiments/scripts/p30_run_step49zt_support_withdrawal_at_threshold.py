#!/usr/bin/env python3
"""P30 Step 49ZT: support withdrawal at the 49ZS threshold amplitude."""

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
from p30_run_step49zo_mechanism_axis_refinement import (  # noqa: E402
    SOURCE_49ZN_MANIFEST,
    SOURCE_49ZN_SUMMARY,
    _no_feedback_baseline_runs,
)
from p30_run_step49zp_local_c_polarity_probe_validation import (  # noqa: E402
    DETECTOR_MODE,
    INTERVENTION_MODE,
    PROBE_AUTHORITY,
    PROBE_MODE,
    PROOF_ADMISSIBILITY,
    RESULT_AUTHORITY,
    _attach_probe_telemetry,
)


SOURCE_49ZQ_SUMMARY = ROOT / "outputs/p30/step49zq-probe-mechanism-readback-classifier-v1/p30_step49zq_probe_mechanism_readback_classifier_summary.json"
SOURCE_49ZR_SUMMARY = ROOT / "outputs/p30/step49zr-probe-withdrawal-ladder-v1/p30_step49zr_probe_withdrawal_ladder_summary.json"
SOURCE_49ZS_SUMMARY = ROOT / "outputs/p30/step49zs-amplitude-threshold-ablation-v1/p30_step49zs_amplitude_threshold_ablation_summary.json"
SOURCE_49ZS_LADDER = ROOT / "outputs/p30/step49zs-amplitude-threshold-ablation-v1/p30_step49zs_amplitude_threshold_ablation_classification_ladder.json"

OUT_ROOT = ROOT / "outputs/p30/step49zt-support-withdrawal-at-threshold-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zt_support_withdrawal_at_threshold_summary_v1.json"

THRESHOLD_DELTA_C = 0.004


INTRO = """\
Step 49ZT tests spatial support withdrawal after the 49ZS amplitude-threshold
ablation.

49ZS localized the full source-panel survival amplitude to:

  max_delta_C = 0.0040

That value matters because it is the least-authorized amplitude where both
selected source rows still express the local-pair-like class. Testing support
withdrawal at a stronger amplitude could let amplitude dominate the spatial
support question. Testing it below the full-survival threshold would be
ambiguous because the class is already source-fragile or collapsed.

49ZT therefore keeps:

  max_delta_C = 0.0040
  same source/control panel
  same detector mode
  same probe-only authority

and withdraws only the local support scale by reducing support_radius_px and
sigma_px together.

This is still probe-only. A positive result would not establish native RC
recurrent polarity generation. It would only identify whether the class depends
on broad artificial spatial support or survives a smaller support footprint.
"""


VARIANTS = [
    {
        "variant_id": "support_r8_sigma2p4",
        "max_delta_C": THRESHOLD_DELTA_C,
        "support_radius_px": 8.0,
        "sigma_px": 2.4,
        "support_rank": 1,
    },
    {
        "variant_id": "support_r6_sigma1p8",
        "max_delta_C": THRESHOLD_DELTA_C,
        "support_radius_px": 6.0,
        "sigma_px": 1.8,
        "support_rank": 2,
    },
    {
        "variant_id": "support_r4_sigma1p2",
        "max_delta_C": THRESHOLD_DELTA_C,
        "support_radius_px": 4.0,
        "sigma_px": 1.2,
        "support_rank": 3,
    },
    {
        "variant_id": "support_r3_sigma0p9",
        "max_delta_C": THRESHOLD_DELTA_C,
        "support_radius_px": 3.0,
        "sigma_px": 0.9,
        "support_rank": 4,
    },
]


CLASSES = [
    {
        "class_id": "step49zt_support_withdrawal_at_threshold",
        "definition": "Tests spatial support withdrawal at the 49ZS weakest full-survival amplitude.",
        "introduced_by": "P30 Step 49ZT",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_withdrawal_survives",
        "definition": "Source local-pair-like response survives at reduced support while controls remain no-pair.",
        "introduced_by": "P30 Step 49ZT",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_withdrawal_threshold",
        "definition": "Source local-pair-like response survives above but not below a measured support scale.",
        "introduced_by": "P30 Step 49ZT",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_withdrawal_partial_source",
        "definition": "Only one selected source row survives a support-withdrawal variant.",
        "introduced_by": "P30 Step 49ZT",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_withdrawal_probe_only",
        "definition": "49ZT remains probe-only and non-admissible for native RC claims.",
        "introduced_by": "P30 Step 49ZT",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZT local C/polarity support withdrawal at threshold amplitude.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-selection", type=Path, default=SOURCE_49Y_SELECTION)
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-49zn-summary", type=Path, default=SOURCE_49ZN_SUMMARY)
    parser.add_argument("--source-49zn-manifest", type=Path, default=SOURCE_49ZN_MANIFEST)
    parser.add_argument("--source-49zq-summary", type=Path, default=SOURCE_49ZQ_SUMMARY)
    parser.add_argument("--source-49zr-summary", type=Path, default=SOURCE_49ZR_SUMMARY)
    parser.add_argument("--source-49zs-summary", type=Path, default=SOURCE_49ZS_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZS_LADDER)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zt_support_withdrawal_at_threshold")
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
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _support_policy(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
    variant: dict[str, Any],
) -> dict[str, Any]:
    policy = _load_json(base_policy_path)
    variant_id = str(variant["variant_id"])
    policy_id = f"p23_appendix_c_split_feedback_local_c_polarity_probe_policy_p30_step49zt_{variant_id}_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zt_support_withdrawal_at_threshold"
    policy.setdefault("scope", {})["purpose"] = "P30 Step 49ZT probe-only local C/polarity support withdrawal."
    policy.setdefault("scope", {})["split_feedback_mode"] = PROBE_MODE
    policy.setdefault("scope", {})["probe_only"] = True
    policy.setdefault("scope", {})["native_rc_evidence"] = False
    policy.setdefault("scope", {})["support_variant_id"] = variant_id
    policy.setdefault("scope", {})["threshold_max_delta_C"] = float(THRESHOLD_DELTA_C)

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = "49ZT withdraws local support at the 49ZS weakest full-survival amplitude."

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
        "max_delta_C": float(variant["max_delta_C"]),
        "support_radius_px": float(variant["support_radius_px"]),
        "sigma_px": float(variant["sigma_px"]),
        "activation_step": "split_commit_plus_1",
        "no_retroactive_modification": True,
        "fail_closed_if_detector_missing": True,
    }

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "variant_id": variant_id,
        "support_rank": int(variant["support_rank"]),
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
        "max_delta_C": float(variant["max_delta_C"]),
        "support_radius_px": float(variant["support_radius_px"]),
        "sigma_px": float(variant["sigma_px"]),
    }


def _support_rows(
    *,
    selected_rows: list[dict[str, Any]],
    policy: dict[str, Any],
    out_root: Path,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    variant_id = str(policy["variant_id"])
    for selected in selected_rows:
        role = _sanitize(str(selected["h6_role"]))
        hash_prefix = str(selected["feedback_source_run"]["selected_prepare_hash"])[:8]
        source_tag = _sanitize(str(selected["feedback_source_run"]["row_id"]))[:64]
        source_run = selected["feedback_source_run"]
        row_id = f"49zt_{variant_id}_{role}_{source_tag}_{hash_prefix}"
        run_dir = out_root / "local_c_polarity_probe" / variant_id / row_id
        cmd = _rewrite_command_for_v23([str(item) for item in source_run["command"]], run_dir)
        _set_arg_value(cmd, "--appendix-c-split-feedback-policy-id", policy["feedback_policy_id"])
        _set_arg_value(cmd, "--appendix-c-split-feedback-policy-path", policy["feedback_policy_path"])
        rows.append(
            {
                "row_id": row_id,
                "mode": "local_c_polarity_probe",
                "variant_id": variant_id,
                "support_rank": int(policy["support_rank"]),
                "max_delta_C": float(policy["max_delta_C"]),
                "support_radius_px": float(policy["support_radius_px"]),
                "sigma_px": float(policy["sigma_px"]),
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


def _attach_variant_metadata(
    *,
    rows: list[dict[str, Any]],
    row_audits: list[dict[str, Any]],
    classified: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    by_id = {str(row["row_id"]): row for row in rows}
    for collection in (row_audits, classified):
        for item in collection:
            source = by_id.get(str(item.get("row_id")))
            if not source:
                continue
            for key in [
                "variant_id",
                "support_rank",
                "max_delta_C",
                "support_radius_px",
                "sigma_px",
                "checkpoint_scalar_pair_proxy",
            ]:
                item[key] = source.get(key)
            classes = list(item.get("assigned_row_classes") or [])
            classes.extend(["step49zt_support_withdrawal_at_threshold", "support_withdrawal_probe_only"])
            if str(item.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate":
                classes.append("support_withdrawal_survives")
            elif bool(item.get("field_delta_present")):
                classes.append("support_withdrawal_field_delta_without_pair")
            item["assigned_row_classes"] = sorted(set(classes))
    return row_audits, classified


def _support_classification(classified: list[dict[str, Any]]) -> dict[str, Any]:
    probe_rows = [row for row in classified if str(row.get("mode")) == "local_c_polarity_probe"]
    variants: dict[str, dict[str, Any]] = {}
    for variant_id in sorted({str(row.get("variant_id")) for row in probe_rows}):
        rows = [row for row in probe_rows if str(row.get("variant_id")) == variant_id]
        source = [row for row in rows if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
        controls = [row for row in rows if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"]
        source_local_pair = [
            row for row in source if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
        ]
        control_local_pair = [
            row for row in controls if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
        ]
        source_bipolar = [
            row
            for row in source
            if str(row.get("delta_geometry_class")) == "resolved_single_bipolar_transform_without_pair_multiplication"
        ]
        control_bipolar = [
            row
            for row in controls
            if str(row.get("delta_geometry_class")) == "resolved_single_bipolar_transform_without_pair_multiplication"
        ]
        source_applied = [row for row in source if row.get("local_c_polarity_probe_applied_steps")]
        control_applied = [row for row in controls if row.get("local_c_polarity_probe_applied_steps")]
        support_radius = min((float(row.get("support_radius_px") or 0.0) for row in rows), default=0.0)
        sigma = min((float(row.get("sigma_px") or 0.0) for row in rows), default=0.0)
        rank = min((int(row.get("support_rank") or 9999) for row in rows), default=9999)
        if len(source_local_pair) == len(source) and not control_local_pair:
            variant_class = "support_withdrawal_survives_source_pair_control_no_pair"
        elif source_local_pair:
            variant_class = "support_withdrawal_partial_source_pair"
        elif source_bipolar:
            variant_class = "support_withdrawal_collapses_to_source_single_bipolar"
        else:
            variant_class = "support_withdrawal_no_source_pair_response"
        variants[variant_id] = {
            "variant_id": variant_id,
            "support_rank": rank,
            "max_delta_C": THRESHOLD_DELTA_C,
            "support_radius_px": support_radius,
            "sigma_px": sigma,
            "row_count": len(rows),
            "source_rows": len(source),
            "control_rows": len(controls),
            "source_probe_applied_rows": len(source_applied),
            "control_probe_applied_rows": len(control_applied),
            "source_local_pair_rows": len(source_local_pair),
            "control_local_pair_rows": len(control_local_pair),
            "source_bipolar_rows": len(source_bipolar),
            "control_bipolar_rows": len(control_bipolar),
            "source_field_delta_rows": sum(1 for row in source if bool(row.get("field_delta_present"))),
            "control_field_delta_rows": sum(1 for row in controls if bool(row.get("field_delta_present"))),
            "delta_geometry_class_counts": dict(
                sorted(Counter(str(row.get("delta_geometry_class")) for row in rows).items())
            ),
            "variant_class": variant_class,
        }

    surviving = [
        item
        for item in variants.values()
        if item["source_local_pair_rows"] == item["source_rows"]
        and item["source_rows"] > 0
        and item["control_local_pair_rows"] == 0
    ]
    partial = [
        item
        for item in variants.values()
        if 0 < item["source_local_pair_rows"] < item["source_rows"]
        and item["control_local_pair_rows"] == 0
    ]
    weakest = min(surviving, key=lambda item: float(item["support_radius_px"]), default=None)
    if surviving and len(surviving) == len(variants):
        overall_class = "source_pair_class_survives_all_tested_support_withdrawal"
        verdict = "step49zt_source_pair_class_survives_support_withdrawal_non_promoting"
    elif surviving:
        overall_class = "source_pair_class_has_support_threshold"
        verdict = "step49zt_source_pair_class_support_threshold_observed_non_promoting"
    elif partial:
        overall_class = "source_pair_class_partial_under_support_withdrawal"
        verdict = "step49zt_source_pair_class_partial_support_survival_non_promoting"
    else:
        overall_class = "source_pair_class_collapses_under_support_withdrawal"
        verdict = "step49zt_support_withdrawal_collapses_class_non_promoting"

    return {
        "verdict": verdict,
        "overall_class": overall_class,
        "variant_count": len(variants),
        "surviving_variant_count": len(surviving),
        "partial_variant_count": len(partial),
        "weakest_surviving_variant": weakest,
        "variants": dict(sorted(variants.items(), key=lambda item: item[1]["support_rank"])),
    }


def _build_ladder(source_ladder_path: Path, overall_class: str) -> dict[str, Any]:
    path = _repo(source_ladder_path)
    payload = _load_json(path) if path.exists() else {}
    out = dict(payload) if isinstance(payload, dict) else {}
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZTSupportWithdrawalAtThresholdLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zt_support_withdrawal_classified"
    out["classes"] = classes
    out["step49zt_overall_class"] = overall_class
    out["policy_ladder_position"] = [
        "49zp_probe_only_local_pair_candidate",
        "49zq_mechanism_readback",
        "49zr_amplitude_withdrawal",
        "49zs_amplitude_threshold_ablation",
        "49zt_support_withdrawal",
        "future_trace_probe_or_no_probe_naturalization",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    weakest = post.get("weakest_surviving_variant") or {}
    lines = [
        "# P30 Step 49ZT - Support Withdrawal at Threshold",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Overall Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Result",
        "",
        f"- Runs: {summary['run_pass_count']} / {summary['run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Full-survival variants: {post['surviving_variant_count']} / {post['variant_count']}",
        f"- Partial-survival variants: {post['partial_variant_count']} / {post['variant_count']}",
        f"- Weakest surviving variant: `{weakest.get('variant_id', 'none')}`",
        f"- Weakest surviving support_radius_px: `{weakest.get('support_radius_px', 'none')}`",
        "",
        "## Variant Classes",
        "",
    ]
    for variant in post["variants"].values():
        lines.append(
            f"- `{variant['variant_id']}`: {variant['variant_class']} "
            f"(source pair {variant['source_local_pair_rows']}/{variant['source_rows']}, "
            f"control pair {variant['control_local_pair_rows']}/{variant['control_rows']})"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            summary["interpretation"],
            "",
            "## Next",
            "",
            summary["next_recommended_step"],
            "",
            "## Boundary",
            "",
            "49ZT remains probe-only and promotes no native RC claim.",
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    selected, feedback_manifest_source, _no_feedback_manifest_source = _selected_rows(args)
    source_49zn_summary = _load_json(args.source_49zn_summary)
    source_49zq_summary = _load_json(args.source_49zq_summary)
    source_49zr_summary = _load_json(args.source_49zr_summary)
    source_49zs_summary = _load_json(args.source_49zs_summary)
    source_49zn_manifest = _load_json(args.source_49zn_manifest)
    no_feedback_runs = _no_feedback_baseline_runs(source_49zn_manifest)

    policies = [
        _support_policy(
            out_root=out_root,
            base_policy_path=_repo(args.base_scalar_policy),
            source_feedback_manifest=feedback_manifest_source,
            selected_rows=selected,
            variant=variant,
        )
        for variant in VARIANTS
    ]
    planned_rows: list[dict[str, Any]] = []
    for policy in policies:
        planned_rows.extend(_support_rows(selected_rows=selected, policy=policy, out_root=out_root))

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZTSupportWithdrawalAtThresholdManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_49zn_summary": _rel(args.source_49zn_summary),
                "source_49zq_summary": _rel(args.source_49zq_summary),
                "source_49zr_summary": _rel(args.source_49zr_summary),
                "source_49zs_summary": _rel(args.source_49zs_summary),
            },
            "policies": policies,
            "reused_no_feedback_rows": no_feedback_runs,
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
    row_audits, classified = _attach_variant_metadata(rows=planned_rows, row_audits=row_audits, classified=classified)
    aggregate = _aggregate(classified)
    post = _support_classification(classified)

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "source_49zn_summary_loaded": bool(source_49zn_summary.get("verdict")),
        "source_49zq_mechanism_class_loaded": (
            (source_49zq_summary.get("mechanism_readback") or {}).get("mechanism_class")
            == "probe_exposes_checkpoint_pair_susceptibility_with_control_scar_response"
        ),
        "source_49zr_threshold_class_loaded": (
            (source_49zr_summary.get("post_result_classification") or {}).get("overall_class")
            == "source_pair_class_has_probe_amplitude_threshold"
        ),
        "source_49zs_threshold_class_loaded": (
            (source_49zs_summary.get("post_result_classification") or {}).get("overall_class")
            == "source_pair_class_has_probe_amplitude_threshold"
        ),
        "source_49zs_weakest_full_survival_is_004": (
            abs(
                float(
                    (
                        (source_49zs_summary.get("post_result_classification") or {}).get(
                            "weakest_surviving_variant"
                        )
                        or {}
                    ).get("max_delta_C")
                    or 0.0
                )
                - THRESHOLD_DELTA_C
            )
            < 1e-12
        ),
        "selected_four_rows": len(selected) == 4,
        "planned_sixteen_support_rows": len(planned_rows) == 16,
        "variant_policies_written": all(_repo(policy["feedback_policy_path"]).exists() for policy in policies),
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "classified_rows_emitted": bool(classified) or bool(args.dry_run),
        "all_variants_classified": post["variant_count"] == len(VARIANTS) or bool(args.dry_run),
        "probe_claim_boundary_non_native": all(
            policy["probe_authority"] == PROBE_AUTHORITY
            and policy["proof_admissibility"] == PROOF_ADMISSIBILITY
            and not bool(policy["native_rc_evidence"])
            for policy in policies
        ),
    }
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    verdict = post["verdict"] if not args.dry_run else "step49zt_dry_run_not_classified"

    if post["overall_class"] == "source_pair_class_survives_all_tested_support_withdrawal":
        next_step = (
            "Proceed to trace-probe or detector-only testing at the weakest support. Do not promote native claims yet."
        )
    elif post["overall_class"] == "source_pair_class_has_support_threshold":
        next_step = (
            "Use the weakest full-survival support as the next pivot; bracket support further or test a trace-probe at that support."
        )
    elif post["overall_class"] == "source_pair_class_partial_under_support_withdrawal":
        next_step = (
            "Classify source asymmetry before naturalization; support withdrawal is source-fragile rather than panel-stable."
        )
    else:
        next_step = (
            "Treat full 10px support as required for the current source-panel class; do not attempt no-probe naturalization yet."
        )
    interpretation = (
        "49ZT keeps max_delta_C fixed at the 49ZS weakest full-survival amplitude and withdraws only "
        f"support scale. The observed support-withdrawal class is {post['overall_class']}. "
        "This remains probe-only evidence; its value is whether the local-pair-like source class depends "
        "on broad artificial spatial support."
    )

    summary = {
        "schema_name": "P30Step49ZTSupportWithdrawalAtThresholdSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZT",
        "phase_status": (
            "completed_support_withdrawal_at_threshold_non_promoting"
            if run_pass_count == len(runs) and check_pass_count == len(checks) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_support_withdrawal_at_threshold")
        ),
        "promotion_status": "non_promoting_probe_only_support_withdrawal",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {
            "source_49zn_summary": _rel(args.source_49zn_summary),
            "source_49zq_summary": _rel(args.source_49zq_summary),
            "source_49zr_summary": _rel(args.source_49zr_summary),
            "source_49zs_summary": _rel(args.source_49zs_summary),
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
        "policies": policies,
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
    _write_json(ladder_path, _build_ladder(args.source_ladder, post["overall_class"]))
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
                "overall_class": post["overall_class"],
                "weakest_surviving_variant": (post.get("weakest_surviving_variant") or {}).get("variant_id"),
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if (args.dry_run or (run_pass_count == len(runs) and check_pass_count == len(checks))) else 1


if __name__ == "__main__":
    raise SystemExit(main())
