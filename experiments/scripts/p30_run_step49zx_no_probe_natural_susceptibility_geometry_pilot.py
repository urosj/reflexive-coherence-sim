#!/usr/bin/env python3
"""P30 Step 49ZX: no-probe natural susceptibility geometry pilot."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import json
import shutil
import sys
from types import SimpleNamespace
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import (  # noqa: E402
    BASE_ACTION_POLICY,
    BASE_INSTRUMENTATION_POLICY,
    BASE_SPLIT_POLICY,
)
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _repo_path,
    _write_json,
    _write_npz,
)
from p30_run_step47_east_b_decontamination_rung import (  # noqa: E402
    ORIGINAL_EAST_MASK,
    _load_step43_source,
    _make_loaded_c0,
)
from p30_run_step48d_paired_anchor_execute_eligibility_probe import (  # noqa: E402
    _aggregate_execution,
    _parse_execute_row,
    _run_rows as _run_no_feedback_execute_rows,
)
from p30_run_step49r_reproduction_selector_availability_expansion import (  # noqa: E402
    LOAD_SPECS,
    _load_variants,
    _prepare_surface,
    _row_from_candidate,
    _run_prepare_rows,
    _select_panel,
)
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    SIM_V22,
    SIM_V23,
    _endpoint_scalar_pair_proxy,
    _sha256,
    _write_jsonl,
    _write_text,
)


SOURCE_49ZW_SUMMARY = (
    ROOT
    / "outputs/p30/step49zw-natural-geometry-regime-design-without-probe-support-v1/"
    / "p30_step49zw_natural_geometry_regime_design_without_probe_support_summary.json"
)
SOURCE_49ZW_LADDER = (
    ROOT
    / "outputs/p30/step49zw-natural-geometry-regime-design-without-probe-support-v1/"
    / "p30_step49zw_natural_geometry_regime_design_without_probe_support_classification_ladder.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1"
SUMMARY_CONFIG = (
    ROOT
    / "experiments/configs/"
    / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_summary_v1.json"
)


INTRO = """\
Step 49ZX is the first CUDA pilot after the 49ZV/49ZW branch change.

The rule is no explicit probe support:

  no local_c_polarity_probe_v1
  no post-split explicit C delta
  no split feedback
  no probe-only telemetry as naturalization evidence

49ZX therefore tests whether ordinary authored pre-split geometry and PDE
evolution can naturally cultivate the precondition that 49ZP-ZU exposed by
probe:

  checkpoint/source susceptibility
  mature non-resolved-neck two-pole/neck geometry
  no-probe execute_split eligibility
  no-probe post-split geometric consequence, if any

The step is observation-first. It does not predict that the no-probe branch
will reach pair-like expression. It classifies where the observed result lands
on the 49ZW no-probe ladder.
"""


CLASSES = [
    {
        "class_id": "step49zx_no_probe_natural_susceptibility_geometry_pilot",
        "definition": "Runs a no-explicit-probe natural geometry pilot after 49ZW.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_probe_precondition_absent",
        "definition": "No no-probe prepare surface expresses the target susceptibility precondition.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_probe_precondition_present",
        "definition": "No-probe prepare surface expresses mature selector or scalar-pair proxy preconditions.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_probe_precondition_present_event_telemetry_without_post_split_difference",
        "definition": "No-probe prepare/execute reaches split telemetry but produces no measurable post-split field difference.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_probe_field_delta_unavailable_instrumentation_boundary",
        "definition": "No-probe execute reaches split telemetry, but field-delta comparison is unavailable and no geometry consequence can be classified.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_probe_post_split_difference_without_pair_expression",
        "definition": "No-probe execute produces a measurable field difference but not pair-like expression.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_probe_pair_like_expression_candidate",
        "definition": "No-probe execute produces measurable post-split difference with scalar pair-like expression.",
        "introduced_by": "P30 Step 49ZX",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZX no-probe natural susceptibility geometry pilot.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-49zw-summary", type=Path, default=SOURCE_49ZW_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZW_LADDER)
    parser.add_argument("--artifact-stem", default="p30_step49zx_no_probe_natural_susceptibility_geometry_pilot")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741, 2742])
    parser.add_argument("--load-ids", nargs="+", default=[item[0] for item in LOAD_SPECS])
    parser.add_argument("--selector-count", type=int, default=4)
    parser.add_argument("--scar-control-count", type=int, default=1)
    parser.add_argument("--premature-control-count", type=int, default=2)
    parser.add_argument("--max-selected-per-source", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=10)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--selector-roi-radius", type=int, default=20)
    parser.add_argument("--selector-sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--selector-balance-threshold", type=float, default=0.20)
    parser.add_argument("--selector-resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--selector-axis-alignment-threshold", type=float, default=0.35)
    parser.add_argument("--selector-min-component-pixels", type=int, default=3)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--endpoint-scalar-threshold-quantile", type=float, default=0.985)
    parser.add_argument("--endpoint-min-component-pixels", type=int, default=12)
    parser.add_argument("--endpoint-min-separation-px", type=float, default=4.0)
    parser.add_argument("--endpoint-max-separation-px", type=float, default=180.0)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step49zx::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step49zx_v1"
    action["namespace"] = "p30_no_probe_natural_susceptibility"
    action["scope"]["purpose"] = "P30 Step 49ZX no-probe natural susceptibility action wrapper."
    action["lineage"]["wrapper_reason"] = (
        "Allow 49ZX no-probe natural geometry packet ids without changing Appendix-C semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step49zx_v1"
    instrumentation["namespace"] = "p30_no_probe_natural_susceptibility"
    instrumentation["scope"]["purpose"] = "P30 Step 49ZX no-probe natural susceptibility instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        "Allow 49ZX no-probe natural geometry packet ids without changing Appendix-C semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packets if "northcap50" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step49zx_v1"
    split["namespace"] = "p30_no_probe_natural_susceptibility"
    split["scope"]["purpose"] = "P30 Step 49ZX no-probe natural susceptibility split wrapper."
    split["lineage"]["wrapper_reason"] = (
        "Allow 49ZX no-probe natural geometry packet ids without changing split semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step49zx_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step49zx_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step49zx_v1.json",
    }
    payloads = {
        "action_policy_path": action,
        "instrumentation_policy_path": instrumentation,
        "split_policy_path": split,
    }
    for key, path in paths.items():
        path.write_text(json.dumps(payloads[key], indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _write_prepare_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _load_variants(base_masks)
    keep = {str(item) for item in args.load_ids}
    variants = {load_id: spec for load_id, spec in variants.items() if load_id in keep}
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))

    all_masks = dict(base_masks)
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
    mask_sha = _write_npz(
        source_dir / "source_masks.npz",
        **{key: value.astype(np.uint8) for key, value in all_masks.items()},
    )

    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        c0 = _make_loaded_c0(base_c0, mask, fixed_pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step49ZXNoProbePrepareInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": "49ZX_no_probe_natural_susceptibility_prepare",
            "loaded_mask_key": spec["loaded_mask_key"],
            "shape_strategy": spec["shape_strategy"],
            "shape_meta": spec["shape_meta"],
            "description": "No-probe natural geometry pilot using authored pre-split northcap geometry.",
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step49zx_no_probe_prepare_geometry_only",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row = {
                "row_id": f"49zx_prepare_{load_id}_seed{int(seed)}",
                "row_family": "49ZX_no_probe_natural_susceptibility_prepare",
                "row_role": spec["row_role"],
                "variant_id": "step49zx_no_probe_natural_prepare",
                "load_id": load_id,
                "control_kind": spec["row_role"],
                "target_site": None,
                "loaded_mask_key": spec["loaded_mask_key"],
                "regime_id": contract["base_regime"]["regime_id"],
                "seed": int(seed),
                "background": float(contract["base_regime"]["background"]),
                "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
                "envelope_mode": "adaptive_slow_design",
                "envelope_id": contract["base_regime"]["envelope_id"],
                "init_field": _rel(init_path),
                "init_field_sha256": init_sha,
                "init_sidecar": _rel(sidecar_path),
                "source_masks_npz": _rel(source_dir / "source_masks.npz"),
                "source_masks_sha256": mask_sha,
                "pulse_fraction": float(setup43["pulse_fraction"]),
                "fixed_pulse_mass": fixed_pulse_mass,
                "mass_policy": "fixed_mass",
                "contract_id": contract["contract_id"],
            }
            row["packet_id"] = _packet_id(row)
            rows.append(row)

    setup = {
        "schema_name": "P30Step49ZXNoProbeNaturalPrepareSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variant_count": len(variants),
        "row_count": len(rows),
        "variants": setup_variants,
        "probe_support_disallowed": True,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _selected_execute_rows(
    *,
    selected: list[dict[str, Any]],
    prepare_runs: list[dict[str, Any]],
    out_root: Path,
) -> list[dict[str, Any]]:
    source_rows = {str(row["row_id"]): row for row in prepare_runs}
    rows: list[dict[str, Any]] = []
    for candidate in selected:
        row = _row_from_candidate(candidate, source_rows, feedback=False)
        role = "".join(ch if ch.isalnum() else "_" for ch in str(candidate["selection_role"])).strip("_")
        load = "".join(ch if ch.isalnum() else "_" for ch in str(candidate["load_id"])).strip("_")
        row["row_id"] = (
            f"49zx_no_probe_execute_{load}_seed{int(candidate['seed'])}_"
            f"step{int(candidate['prepare_step'])}_{role}_{str(candidate['prepare_hash'])[:8]}"
        )
        row["row_family"] = "49ZX_no_probe_natural_susceptibility_execute"
        row["selected_prepare_strategy"] = "49zx_natural_geometry_no_probe_execute"
        row["run_dir"] = _rel(out_root / "no_probe_execute" / row["row_id"])
        return_row = dict(row)
        return_row["selection_role"] = str(candidate["selection_role"])
        return_row["prepare_pool_role"] = str(candidate.get("prepare_pool_role") or "")
        return_row["observed_pre_split_axis"] = str(candidate.get("observed_pre_split_axis") or "")
        return_row["selector_class"] = str(candidate.get("selector_class") or "")
        return_row["selector_score"] = float(candidate.get("selector_score") or 0.0)
        rows.append(return_row)
    return rows


def _latest_c_field(field_dump: str | None) -> np.ndarray | None:
    if not field_dump:
        return None
    path = _repo(field_dump)
    if not path.exists():
        return None
    with np.load(path) as npz:
        key = "post_core_pre_closure__C_field"
        step_key = f"{key}__steps"
        if key not in npz.files or step_key not in npz.files:
            return None
        steps = [int(item) for item in np.asarray(npz[step_key], dtype=np.int64)]
        idx = {step: index for index, step in enumerate(steps)}[max(steps)]
        return np.asarray(npz[key][idx], dtype=np.float64)


def _field_delta(prepare_field: str | None, execute_field: str | None) -> dict[str, Any]:
    prepare = _latest_c_field(prepare_field)
    execute = _latest_c_field(execute_field)
    if prepare is None or execute is None or prepare.shape != execute.shape:
        return {"available": False}
    delta = execute - prepare
    return {
        "available": True,
        "max_abs_delta_C": float(np.max(np.abs(delta))),
        "l1_delta_C": float(np.sum(np.abs(delta))),
        "rms_delta_C": float(np.sqrt(np.mean(delta * delta))),
    }


def _endpoint_pair_rows(rows: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    out = []
    for row in rows:
        endpoint = _endpoint_scalar_pair_proxy(row.get("field_dump"), args)
        item = {
            "row_id": row["row_id"],
            "load_id": row.get("load_id"),
            "seed": int(row.get("seed") or 0),
            "endpoint_scalar_pair_proxy": bool(endpoint.get("pair_proxy")),
            "endpoint_component_count": int(endpoint.get("component_count") or 0),
            "endpoint_eligible_pair_count": int(endpoint.get("eligible_pair_count") or 0),
            "endpoint_selected_pair": endpoint.get("selected_pair"),
        }
        out.append(item)
    return out


def _post_result_classification(
    *,
    prepare_surface: dict[str, Any],
    prepare_endpoint_rows: list[dict[str, Any]],
    execute_rows: list[dict[str, Any]],
    execute_endpoint_rows: list[dict[str, Any]],
    execute_audits: list[dict[str, Any]],
    execute_deltas: list[dict[str, Any]],
    args: argparse.Namespace,
) -> dict[str, Any]:
    selector_pool = (prepare_surface.get("role_summary") or {}).get("non_resolved_neck_selector_pool") or {}
    precondition_selector_rows = int(selector_pool.get("row_count") or 0)
    precondition_endpoint_rows = sum(1 for row in prepare_endpoint_rows if bool(row["endpoint_scalar_pair_proxy"]))
    execute_reached_rows = sum(1 for row in execute_audits if int(row.get("executed_split_count") or 0) > 0)
    field_delta_available_rows = sum(
        1 for row in execute_deltas if bool(row.get("field_delta", {}).get("available"))
    )
    field_delta_rows = sum(
        1
        for row in execute_deltas
        if bool(row.get("field_delta", {}).get("available"))
        and float(row["field_delta"].get("max_abs_delta_C") or 0.0) > float(args.field_delta_tolerance)
    )
    execute_endpoint_pair_rows = sum(1 for row in execute_endpoint_rows if bool(row["endpoint_scalar_pair_proxy"]))
    if precondition_selector_rows == 0 and precondition_endpoint_rows == 0:
        rung = "N0"
        overall_class = "no_probe_precondition_absent"
        verdict = "step49zx_no_probe_precondition_absent_non_promoting"
    elif execute_reached_rows == 0:
        rung = "N1"
        overall_class = "no_probe_precondition_present_without_execute"
        verdict = "step49zx_no_probe_precondition_present_execute_not_reached_non_promoting"
    elif field_delta_available_rows < len(execute_deltas):
        rung = "N1"
        overall_class = "no_probe_field_delta_unavailable_instrumentation_boundary"
        verdict = "step49zx_no_probe_field_delta_unavailable_non_promoting"
    elif field_delta_rows == 0:
        rung = "N1"
        overall_class = "no_probe_precondition_present_event_telemetry_without_post_split_difference"
        verdict = "step49zx_no_probe_precondition_without_post_split_difference_non_promoting"
    elif execute_endpoint_pair_rows == 0:
        rung = "N2"
        overall_class = "no_probe_post_split_difference_without_pair_expression"
        verdict = "step49zx_no_probe_difference_without_pair_expression_non_promoting"
    else:
        rung = "N3"
        overall_class = "no_probe_pair_like_expression_candidate"
        verdict = "step49zx_no_probe_pair_like_expression_candidate_non_promoting"
    return {
        "verdict": verdict,
        "overall_class": overall_class,
        "highest_no_probe_rung": rung,
        "prepare_candidate_count": int(prepare_surface.get("candidate_count") or 0),
        "precondition_selector_rows": precondition_selector_rows,
        "precondition_selector_sources": int(selector_pool.get("source_count") or 0),
        "precondition_selector_loads": int(selector_pool.get("load_count") or 0),
        "prepare_endpoint_pair_rows": precondition_endpoint_rows,
        "prepare_endpoint_row_count": len(prepare_endpoint_rows),
        "selected_execute_rows": len(execute_rows),
        "execute_reached_rows": execute_reached_rows,
        "no_probe_field_delta_available_rows": field_delta_available_rows,
        "no_probe_field_delta_rows": field_delta_rows,
        "execute_endpoint_pair_rows": execute_endpoint_pair_rows,
        "execute_endpoint_row_count": len(execute_endpoint_rows),
        "claim_boundary_class": "no_probe_pilot_not_native_recurrent_polarity_generation",
    }


def _build_ladder(source_ladder: Path, post: dict[str, Any]) -> dict[str, Any]:
    payload = _load_json(_repo(source_ladder)) if _repo(source_ladder).exists() else {}
    out = dict(payload) if isinstance(payload, dict) else {}
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZXNoProbeNaturalSusceptibilityLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zx_no_probe_natural_susceptibility_classified"
    out["classes"] = classes
    out["step49zx_overall_class"] = post["overall_class"]
    out["step49zx_highest_no_probe_rung"] = post["highest_no_probe_rung"]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZX - No-Probe Natural Susceptibility Geometry Pilot",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Overall Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Highest No-Probe Rung",
        "",
        f"`{post['highest_no_probe_rung']}`",
        "",
        "## Result",
        "",
        f"- Prepare rows: {summary['prepare_run_pass_count']} / {summary['prepare_run_total_count']}",
        f"- Execute rows: {summary['execute_run_pass_count']} / {summary['execute_run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Prepare selector precondition rows: {post['precondition_selector_rows']}",
        f"- Prepare endpoint scalar-pair rows: {post['prepare_endpoint_pair_rows']} / {post['prepare_endpoint_row_count']}",
        f"- Execute reached rows: {post['execute_reached_rows']} / {post['selected_execute_rows']}",
        f"- No-probe field-delta available rows: {post['no_probe_field_delta_available_rows']} / {post['selected_execute_rows']}",
        f"- No-probe field-delta rows: {post['no_probe_field_delta_rows']} / {post['selected_execute_rows']}",
        f"- Execute endpoint scalar-pair rows: {post['execute_endpoint_pair_rows']} / {post['execute_endpoint_row_count']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Boundary",
        "",
        "49ZX uses no explicit probe support and promotes no native RC claim.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(_repo(args.contract))
    plan = _load_json(_repo(args.plan))
    source_49zw = _load_json(args.source_49zw_summary)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        prepare_runs = manifest["prepare_runs"]
        execute_runs = manifest["execute_runs"]
        selected = manifest["selected_candidates"]
        prepare_surface = manifest["prepare_surface"]
    else:
        prepare_rows, prepare_setup = _write_prepare_rows(args, contract)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in prepare_rows])
        manifest = {
            "schema_name": "P30Step49ZXNoProbeNaturalSusceptibilityManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_49zw_summary": _rel(args.source_49zw_summary),
            "policies": policies,
            "prepare_setup": prepare_setup,
            "planned_prepare_rows": prepare_rows,
            "prepare_runs": [],
            "selected_candidates": [],
            "planned_execute_rows": [],
            "execute_runs": [],
            "claim_boundary": {
                "no_local_c_polarity_probe": True,
                "no_split_feedback": True,
                "no_post_split_explicit_C_delta": True,
            },
        }
        _write_json(manifest_path, manifest)
        prepare_runs = _run_prepare_rows(prepare_rows, args, contract, plan, policies, manifest)
        manifest["prepare_runs"] = sorted(prepare_runs, key=lambda item: item["row_id"])
        prepare_manifest = dict(manifest)
        prepare_manifest["runs"] = manifest["prepare_runs"]
        catalog, prepare_surface = _prepare_surface(prepare_manifest, args)
        selected = _select_panel(catalog, args)
        execute_rows = _selected_execute_rows(selected=selected, prepare_runs=prepare_runs, out_root=out_root)
        execute_args = SimpleNamespace(**vars(args))
        execute_args.out_root = out_root / "no_probe_execute"
        execute_args.artifact_stem = "p30_step49zx_no_probe_execute"
        execute_manifest = {
            "schema_name": "P30Step49ZXNoProbeExecuteManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "execute_runs_pending",
            "intro": "No-feedback execute rows for Step 49ZX.",
            "policies": policies,
            "planned_rows": execute_rows,
            "runs": [],
        }
        (execute_args.out_root).mkdir(parents=True, exist_ok=True)
        _write_json(execute_args.out_root / f"{execute_args.artifact_stem}_manifest.json", execute_manifest)
        execute_runs = _run_no_feedback_execute_rows(execute_rows, execute_args, contract, plan, policies, execute_manifest)
        execute_manifest["runs"] = sorted(execute_runs, key=lambda item: item["row_id"])
        execute_manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        _write_json(execute_args.out_root / f"{execute_args.artifact_stem}_manifest.json", execute_manifest)
        manifest.update(
            {
                "phase_status": "dry_run_complete" if args.dry_run else "runs_complete",
                "prepare_runs": sorted(prepare_runs, key=lambda item: item["row_id"]),
                "prepare_surface": prepare_surface,
                "prepare_catalog": catalog,
                "selected_candidates": selected,
                "planned_execute_rows": execute_rows,
                "execute_runs": sorted(execute_runs, key=lambda item: item["row_id"]),
            }
        )
        _write_json(manifest_path, manifest)

    if args.dry_run:
        print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(prepare_runs), "execute_rows": len(execute_runs)}, indent=2))
        return 0

    prepare_endpoint_rows = _endpoint_pair_rows(prepare_runs, args)
    execute_endpoint_rows = _endpoint_pair_rows(execute_runs, args)
    execute_audits = [_parse_execute_row(row) for row in execute_runs if str(row.get("status")) == "pass"]
    prepare_by_id = {str(row["row_id"]): row for row in prepare_runs}
    planned_execute_by_id = {
        str(row["row_id"]): row for row in manifest.get("planned_execute_rows", [])
    }
    execute_deltas = []
    for row in execute_runs:
        planned_row = planned_execute_by_id.get(str(row["row_id"]), {})
        source_run_row_id = row.get("source_run_row_id") or planned_row.get("source_run_row_id")
        source = prepare_by_id.get(str(source_run_row_id))
        delta = _field_delta(source.get("field_dump") if source else None, row.get("field_dump"))
        execute_deltas.append(
            {
                "row_id": row["row_id"],
                "source_run_row_id": source_run_row_id,
                "field_delta": delta,
            }
        )
    post = _post_result_classification(
        prepare_surface=prepare_surface,
        prepare_endpoint_rows=prepare_endpoint_rows,
        execute_rows=execute_runs,
        execute_endpoint_rows=execute_endpoint_rows,
        execute_audits=execute_audits,
        execute_deltas=execute_deltas,
        args=args,
    )
    prepare_pass = sum(1 for row in prepare_runs if str(row.get("status")) == "pass")
    execute_pass = sum(1 for row in execute_runs if str(row.get("status")) == "pass")
    commands = [item for row in prepare_runs + execute_runs for item in row.get("command", [])]
    command_text = " ".join(str(item) for item in commands)
    checks = {
        "source_49zw_loaded": bool(source_49zw.get("verdict")),
        "source_49zw_started_natural_branch": (
            (source_49zw.get("design_contract") or {}).get("branch_decision")
            == "start_natural_geometry_regime_design_branch"
        ),
        "prepare_runs_passed": prepare_pass == len(prepare_runs) and len(prepare_runs) > 0,
        "execute_runs_passed_or_not_selected": execute_pass == len(execute_runs),
        "field_delta_available_for_execute_rows": (
            len(execute_runs) == 0
            or all(bool(row.get("field_delta", {}).get("available")) for row in execute_deltas)
        ),
        "selected_execute_panel_available_if_precondition_present": not (
            (
                int(post.get("precondition_selector_rows") or 0) > 0
                or int(post.get("prepare_endpoint_pair_rows") or 0) > 0
            )
            and len(execute_runs) == 0
        ),
        "no_split_feedback_enabled": "--appendix-c-split-feedback-enabled" not in command_text,
        "no_local_c_polarity_probe": "local_c_polarity_probe" not in command_text,
        "post_result_classified": bool(post.get("overall_class")),
        "v22_unchanged": _sha256(SIM_V22) == "eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1",
        "v23_unchanged": _sha256(SIM_V23) == "24e1b8a73b83006ce92650aee8940349f2665d09545b00e31e4faf3bc5a77b8f",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    verdict = str(post["verdict"])
    interpretation = (
        f"49ZX observed {post['precondition_selector_rows']} mature no-probe selector-precondition rows "
        f"and {post['prepare_endpoint_pair_rows']} prepare endpoint scalar-pair proxy rows before any explicit probe support. "
        f"No-feedback execute reached {post['execute_reached_rows']} / {post['selected_execute_rows']} selected rows. "
        f"Field-delta comparison was available for {post['no_probe_field_delta_available_rows']} / {post['selected_execute_rows']} rows. "
        f"Measured no-probe post-split field-delta rows: {post['no_probe_field_delta_rows']} / {post['selected_execute_rows']}. "
        "This classifies the natural geometry branch at the observed no-probe rung only; it does not promote native recurrent polarity generation."
    )
    summary = {
        "schema_name": "P30Step49ZXNoProbeNaturalSusceptibilityGeometryPilotSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZX",
        "phase_status": (
            "completed_no_probe_natural_susceptibility_geometry_pilot"
            if check_pass == len(checks)
            else "incomplete_no_probe_natural_susceptibility_geometry_pilot"
        ),
        "promotion_status": "non_promoting_no_probe_pilot",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {"source_49zw_summary": _rel(args.source_49zw_summary)},
        "sha256": {"sim_v22": _sha256(SIM_V22), "sim_v23": _sha256(SIM_V23)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "prepare_run_pass_count": prepare_pass,
        "prepare_run_total_count": len(prepare_runs),
        "execute_run_pass_count": execute_pass,
        "execute_run_total_count": len(execute_runs),
        "prepare_surface": prepare_surface,
        "selected_candidates": selected,
        "execute_audits": execute_audits,
        "prepare_endpoint_rows": prepare_endpoint_rows,
        "execute_endpoint_rows": execute_endpoint_rows,
        "execute_field_deltas": execute_deltas,
        "execution_aggregate": _aggregate_execution(execute_audits),
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "no_explicit_probe_support": True,
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_post_split_explicit_C_delta": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_jsonl(out_root / f"{args.artifact_stem}_selected_candidates.jsonl", selected)
    _write_jsonl(out_root / f"{args.artifact_stem}_execute_field_deltas.jsonl", execute_deltas)
    _write_json(ladder_path, _build_ladder(args.source_ladder, post))
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "prepare_runs": f"{prepare_pass}/{len(prepare_runs)}",
                "execute_runs": f"{execute_pass}/{len(execute_runs)}",
                "verdict": verdict,
                "overall_class": post["overall_class"],
                "highest_no_probe_rung": post["highest_no_probe_rung"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
