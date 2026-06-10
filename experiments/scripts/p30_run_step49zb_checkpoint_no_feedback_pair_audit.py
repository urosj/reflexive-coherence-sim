#!/usr/bin/env python3
"""P30 Step 49ZB: checkpoint-local and no-feedback endpoint pair audit."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49a_polarity_transform_audit import (  # noqa: E402
    JX_KEY,
    JY_KEY,
    _divergence,
    _principal_axis,
    _roi_slices,
    _unit,
)
from p30_run_step49c_polarity_multiplication_classifier import (  # noqa: E402
    _surface_component_analysis,
)


SOURCE_49R_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
SOURCE_49R_POLARITY = SOURCE_49R_ROOT / "resolvable_polarity_probe/p30_step49r_resolvable_polarity_probe_summary.json"
SOURCE_49R_PAIRS = SOURCE_49R_ROOT / "component_pair_classifier/p30_step49r_component_pair_classifier_summary.json"
SOURCE_49V_ROOT = ROOT / "outputs/p30/step49v-candidate-time-c-staging-audit-v1"
SOURCE_49V_G2_MANIFEST = (
    SOURCE_49V_ROOT
    / "generation2_candidate_time_prepare"
    / "p30_step49v_generation2_candidate_time_prepare_manifest.json"
)
SOURCE_49X_ROOT = ROOT / "outputs/p30/step49x-early-polarity-c-restart-classifier-v1"
SOURCE_49X_ROWS = SOURCE_49X_ROOT / "p30_step49x_early_polarity_c_restart_classifier_classified_rows.jsonl"
SOURCE_49Y_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SOURCE_49Y_NO_FEEDBACK_MANIFEST = SOURCE_49Y_ROOT / "no_feedback_execute/p30_step49y_no_feedback_execute_manifest.json"
SOURCE_49ZA_ROOT = ROOT / "outputs/p30/step49za-pair-relation-loss-boundary-classifier-v1"
SOURCE_49ZA_ROWS = SOURCE_49ZA_ROOT / "p30_step49za_pair_relation_loss_boundary_classifier_classified_rows.jsonl"
SOURCE_LADDER = SOURCE_49ZA_ROOT / "p30_step49za_classification_ladder_v45.json"

OUT_ROOT = ROOT / "outputs/p30/step49zb-checkpoint-no-feedback-pair-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zb_checkpoint_no_feedback_pair_audit_summary_v1.json"


INTRO = """\
Step 49ZB follows from 49ZA.

49ZA located the earliest observed pair-relation loss at the staged C
restart/readback boundary, but explicitly left a stronger mechanistic boundary
open:

  does the exported candidate-time C checkpoint already lack the pair relation,
  or does the pair relation disappear only when that C field is restarted and
  read back as a generation-2 row?

49ZB audits two stronger surfaces with existing artifacts only:

  checkpoint-local C:
    the exported candidate-time C0 field used to initialize generation 2.

  no-feedback endpoint:
    the matched generation-2 execute run without split-feedback coupling.

The source pair relation is still defined by the existing 49R local-pair
component classifier. For checkpoint C, 49ZB cannot use signed delta-J
directly because the exported checkpoint contains scalar C0 only. It therefore
reports bounded proxies: scalar high-C component multiplicity and grad(C0)
local-pair structure. For no-feedback endpoint, it applies the same signed
component-pair logic to endpoint raw J and also reports endpoint C component
multiplicity.

This is classification-only. It does not run CUDA and does not change
simulation-v22-cuda.py.
"""


CLASSES = [
    {
        "class_id": "step49zb_checkpoint_no_feedback_pair_audit",
        "definition": "Audits exported C checkpoints and no-feedback endpoints for pair-relation proxies after 49ZA.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
    {
        "class_id": "step49zb_checkpoint_scalar_pair_proxy_present",
        "definition": "Exported C0 checkpoint has at least two separated high-C components in the source split ROI.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
    {
        "class_id": "step49zb_checkpoint_gradient_pair_proxy_present",
        "definition": "grad(C0) in the exported checkpoint has local signed-component pair multiplicity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
    {
        "class_id": "step49zb_no_feedback_endpoint_j_pair_proxy_present",
        "definition": "No-feedback endpoint raw J has local signed-component pair multiplicity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
    {
        "class_id": "step49zb_no_feedback_endpoint_c_pair_proxy_present",
        "definition": "No-feedback endpoint C has at least two separated high-C components in the source split ROI.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
    {
        "class_id": "step49zb_checkpoint_proxy_boundary_not_source_delta_j_identity",
        "definition": "Checkpoint-local C proxies are not identical to the source delta-J pair relation and cannot alone promote recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
    {
        "class_id": "step49zb_no_recurrent_polarity_generation_claim",
        "definition": "49ZB audits pair proxies only and does not promote recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZB",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZB checkpoint/no-feedback pair audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49r-polarity", type=Path, default=SOURCE_49R_POLARITY)
    parser.add_argument("--source-49r-pairs", type=Path, default=SOURCE_49R_PAIRS)
    parser.add_argument("--source-49v-g2-manifest", type=Path, default=SOURCE_49V_G2_MANIFEST)
    parser.add_argument("--source-49x-rows", type=Path, default=SOURCE_49X_ROWS)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49za-rows", type=Path, default=SOURCE_49ZA_ROWS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zb_checkpoint_no_feedback_pair_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    parser.add_argument("--scalar-threshold-frac", type=float, default=0.65)
    parser.add_argument("--min-scalar-component-spread", type=float, default=4.0)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> Any:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path | str, rows: list[dict[str, Any]]) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if out == out else default


def _safe_median(values: list[float]) -> float | None:
    return float(median(values)) if values else None


def _distance(a: list[float], b: list[float]) -> float:
    return float(np.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])))


def _top_scalar_components(
    scalar: np.ndarray,
    *,
    args: argparse.Namespace,
    midpoint: list[float],
) -> dict[str, Any]:
    arr = np.asarray(scalar, dtype=np.float64)
    y_slice, x_slice = _roi_slices(midpoint, tuple(int(x) for x in arr.shape), int(args.roi_radius))
    local = np.asarray(arr[y_slice, x_slice], dtype=np.float64)
    offset_x = int(x_slice.start or 0)
    offset_y = int(y_slice.start or 0)
    local_min = float(np.nanmin(local))
    local_max = float(np.nanmax(local))
    threshold = local_min + float(args.scalar_threshold_frac) * (local_max - local_min)
    mask = local >= threshold
    weights = np.where(mask, local - threshold, 0.0)
    # Reuse 49C's connected-component helper indirectly through the signed
    # surface analyzer by making positive-only component records available in
    # a stable schema. This avoids duplicating the flood-fill implementation.
    analysis = _surface_component_analysis(
        np.where(mask, weights, 0.0),
        args=args,
        offset_x=offset_x,
        offset_y=offset_y,
    )
    comps = analysis["top_positive_components"]
    spread = 0.0
    if len(comps) >= 2:
        spread = max(_distance(a["centroid_xy"], b["centroid_xy"]) for i, a in enumerate(comps) for b in comps[i + 1 :])
    proxy = len(comps) >= 2 and spread >= float(args.min_scalar_component_spread)
    return {
        "roi_midpoint": midpoint,
        "threshold": threshold,
        "local_min": local_min,
        "local_max": local_max,
        "component_count": int(len(comps)),
        "component_spread_px": spread,
        "pair_proxy": bool(proxy),
        "top_components": comps[:8],
    }


def _vector_pair_analysis(
    jx: np.ndarray,
    jy: np.ndarray,
    *,
    args: argparse.Namespace,
    midpoint: list[float],
    split_axis_xy: list[float],
) -> dict[str, Any]:
    jx_arr = np.asarray(jx, dtype=np.float64)
    jy_arr = np.asarray(jy, dtype=np.float64)
    y_slice, x_slice = _roi_slices(midpoint, tuple(int(x) for x in jx_arr.shape), int(args.roi_radius))
    local_jx = jx_arr[y_slice, x_slice]
    local_jy = jy_arr[y_slice, x_slice]
    offset_x = int(x_slice.start or 0)
    offset_y = int(y_slice.start or 0)
    split_axis = _unit(np.asarray(split_axis_xy, dtype=np.float64))
    principal = _principal_axis(local_jx, local_jy, split_axis)
    surfaces = {
        "principal_projection": local_jx * principal[0] + local_jy * principal[1],
        "split_axis_projection": local_jx * split_axis[0] + local_jy * split_axis[1],
        "divergence_source_sink": _divergence(local_jx, local_jy),
    }
    surface_results = {
        name: _surface_component_analysis(surface, args=args, offset_x=offset_x, offset_y=offset_y)
        for name, surface in surfaces.items()
    }
    multiplicity_surfaces = [
        name for name, analysis in surface_results.items() if bool(analysis["local_pair_multiplicity"])
    ]
    return {
        "local_pair_multiplicity": bool(multiplicity_surfaces),
        "multiplicity_surfaces": multiplicity_surfaces,
        "local_pair_count_max": max(int(item["local_pair_count"]) for item in surface_results.values()),
        "local_pair_center_spread_max": max(_finite(item["local_pair_center_spread_px"]) for item in surface_results.values()),
        "local_pair_paired_l1_fraction_max": max(
            _finite(item["local_pair_paired_l1_fraction"]) for item in surface_results.values()
        ),
        "component_count_max": max(
            int(item["positive_component_count"]) + int(item["negative_component_count"])
            for item in surface_results.values()
        ),
        "surfaces": surface_results,
    }


def _load_checkpoint_c(path: Path | str) -> np.ndarray:
    with np.load(_repo(path)) as npz:
        if "C0" in npz.files:
            return np.asarray(npz["C0"], dtype=np.float64)
        if "post_core_pre_closure__C_field" in npz.files:
            return np.asarray(npz["post_core_pre_closure__C_field"][-1], dtype=np.float64)
        raise KeyError(f"No C field found in {path}")


def _load_endpoint_fields(path: Path | str) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    with np.load(_repo(path)) as npz:
        j_steps = [int(value) for value in np.asarray(npz[f"{JX_KEY}__steps"], dtype=np.int64)]
        final_step = max(j_steps)
        # Duplicate step stamps occur in some v22 dumps; use the last one.
        j_index = {step: idx for idx, step in enumerate(j_steps)}[final_step]
        c_steps = [int(value) for value in np.asarray(npz["post_core_pre_closure__C_field__steps"], dtype=np.int64)]
        c_index = {step: idx for idx, step in enumerate(c_steps)}[max(c_steps)]
        return (
            np.asarray(npz[JX_KEY][j_index], dtype=np.float64),
            np.asarray(npz[JY_KEY][j_index], dtype=np.float64),
            np.asarray(npz["post_core_pre_closure__C_field"][c_index], dtype=np.float64),
            int(final_step),
        )


def _build_maps(args: argparse.Namespace) -> dict[str, Any]:
    r_polarity = {
        str(row["row_id"]): row for row in _load_json(args.source_49r_polarity).get("row_classifications", [])
    }
    r_pairs = {
        str(row["row_id"]): row for row in _load_json(args.source_49r_pairs).get("row_classifications", [])
    }
    x_rows = {str(row["candidate_id"]): row for row in _load_jsonl(args.source_49x_rows)}
    v_runs = {str(row["row_id"]): row for row in (_load_json(args.source_49v_g2_manifest).get("runs") or [])}
    nf_runs = {
        str(row["source_prepare_row_id"]): row
        for row in (_load_json(args.source_49y_no_feedback_manifest).get("runs") or [])
    }
    za_rows = _load_jsonl(args.source_49za_rows)
    return {
        "r_polarity": r_polarity,
        "r_pairs": r_pairs,
        "x_rows": x_rows,
        "v_runs": v_runs,
        "nf_runs": nf_runs,
        "za_rows": za_rows,
    }


def _classify_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    maps = _build_maps(args)
    rows: list[dict[str, Any]] = []
    for za in maps["za_rows"]:
        candidate_id = str(za["candidate_id"])
        x_row = maps["x_rows"].get(candidate_id, {})
        v_row = maps["v_runs"].get(str(x_row.get("source_run_row_id")), {})
        source_feedback_id = str(v_row.get("source_feedback_row_id") or "")
        source_polarity = maps["r_polarity"].get(source_feedback_id, {})
        source_pair = maps["r_pairs"].get(source_feedback_id, {})
        nf_run = maps["nf_runs"].get(candidate_id, {})
        split_meta = source_polarity.get("split_metadata") or {}
        midpoint = [float(v) for v in split_meta.get("split_midpoint_field") or [256.0, 256.0]]
        split_axis = [float(v) for v in split_meta.get("split_axis_xy") or [1.0, 0.0]]

        checkpoint_c = _load_checkpoint_c(v_row.get("source_candidate_checkpoint_npz"))
        checkpoint_scalar = _top_scalar_components(checkpoint_c, args=args, midpoint=midpoint)
        grad_y, grad_x = np.gradient(checkpoint_c)
        checkpoint_grad = _vector_pair_analysis(
            grad_x,
            grad_y,
            args=args,
            midpoint=midpoint,
            split_axis_xy=split_axis,
        )

        endpoint_jx, endpoint_jy, endpoint_c, endpoint_step = _load_endpoint_fields(nf_run.get("field_dump"))
        endpoint_j = _vector_pair_analysis(
            endpoint_jx,
            endpoint_jy,
            args=args,
            midpoint=midpoint,
            split_axis_xy=split_axis,
        )
        endpoint_scalar = _top_scalar_components(endpoint_c, args=args, midpoint=midpoint)

        source_pair_metrics = source_pair.get("metrics") or {}
        source_pair_observed = bool(source_pair_metrics.get("local_pair_multiplicity"))
        checkpoint_pair_proxy = bool(checkpoint_scalar["pair_proxy"] or checkpoint_grad["local_pair_multiplicity"])
        endpoint_pair_proxy = bool(endpoint_scalar["pair_proxy"] or endpoint_j["local_pair_multiplicity"])
        if source_pair_observed and checkpoint_pair_proxy:
            boundary_class = "checkpoint_local_pair_proxy_present_source_pair_not_fully_lost_at_checkpoint"
        elif source_pair_observed and endpoint_pair_proxy:
            boundary_class = "checkpoint_pair_proxy_absent_but_no_feedback_endpoint_pair_proxy_present"
        elif source_pair_observed:
            boundary_class = "pair_relation_not_found_in_checkpoint_or_no_feedback_endpoint_proxies"
        else:
            boundary_class = "control_no_source_pair_relation"

        rows.append(
            {
                "candidate_id": candidate_id,
                "selection_role": za.get("selection_role"),
                "load_id": za.get("load_id"),
                "seed": za.get("seed"),
                "source_feedback_row_id": source_feedback_id,
                "source_pair_relation_observed": source_pair_observed,
                "source_pair_metrics": {
                    "local_pair_count_max": source_pair_metrics.get("local_pair_count_max"),
                    "local_pair_center_spread_max": source_pair_metrics.get("local_pair_center_spread_max"),
                    "local_pair_paired_l1_fraction_max": source_pair_metrics.get("local_pair_paired_l1_fraction_max"),
                    "multiplicity_surfaces": source_pair_metrics.get("multiplicity_surfaces"),
                },
                "checkpoint_c_path": _rel(v_row.get("source_candidate_checkpoint_npz")),
                "checkpoint_local_c_scalar": checkpoint_scalar,
                "checkpoint_local_grad_c": {
                    key: value for key, value in checkpoint_grad.items() if key != "surfaces"
                },
                "checkpoint_pair_proxy_observed": checkpoint_pair_proxy,
                "no_feedback_field_dump": _rel(nf_run.get("field_dump")),
                "no_feedback_endpoint_step": endpoint_step,
                "no_feedback_endpoint_raw_j": {
                    key: value for key, value in endpoint_j.items() if key != "surfaces"
                },
                "no_feedback_endpoint_c_scalar": endpoint_scalar,
                "no_feedback_endpoint_pair_proxy_observed": endpoint_pair_proxy,
                "split_feedback_pair_relation_observed": bool(za.get("split_feedback_pair_relation_observed")),
                "split_feedback_single_bipolar_observed": bool(za.get("split_feedback_single_bipolar_observed")),
                "boundary_class": boundary_class,
            }
        )

    source_rows = [row for row in rows if bool(row["source_pair_relation_observed"])]
    control_rows = [row for row in rows if not bool(row["source_pair_relation_observed"])]
    aggregate = {
        "row_count": len(rows),
        "source_pair_rows": len(source_rows),
        "control_rows": len(control_rows),
        "boundary_class_counts": dict(sorted(Counter(str(row["boundary_class"]) for row in rows).items())),
        "source_pair_boundary_class_counts": dict(
            sorted(Counter(str(row["boundary_class"]) for row in source_rows).items())
        ),
        "checkpoint_pair_proxy_rows": sum(1 for row in rows if bool(row["checkpoint_pair_proxy_observed"])),
        "checkpoint_pair_proxy_source_rows": sum(
            1 for row in source_rows if bool(row["checkpoint_pair_proxy_observed"])
        ),
        "checkpoint_pair_proxy_control_rows": sum(
            1 for row in control_rows if bool(row["checkpoint_pair_proxy_observed"])
        ),
        "checkpoint_scalar_pair_proxy_source_rows": sum(
            1 for row in source_rows if bool(row["checkpoint_local_c_scalar"]["pair_proxy"])
        ),
        "checkpoint_scalar_pair_proxy_control_rows": sum(
            1 for row in control_rows if bool(row["checkpoint_local_c_scalar"]["pair_proxy"])
        ),
        "checkpoint_grad_pair_proxy_source_rows": sum(
            1 for row in source_rows if bool(row["checkpoint_local_grad_c"]["local_pair_multiplicity"])
        ),
        "checkpoint_grad_pair_proxy_control_rows": sum(
            1 for row in control_rows if bool(row["checkpoint_local_grad_c"]["local_pair_multiplicity"])
        ),
        "no_feedback_endpoint_pair_proxy_rows": sum(
            1 for row in rows if bool(row["no_feedback_endpoint_pair_proxy_observed"])
        ),
        "no_feedback_endpoint_pair_proxy_source_rows": sum(
            1 for row in source_rows if bool(row["no_feedback_endpoint_pair_proxy_observed"])
        ),
        "no_feedback_endpoint_pair_proxy_control_rows": sum(
            1 for row in control_rows if bool(row["no_feedback_endpoint_pair_proxy_observed"])
        ),
        "no_feedback_endpoint_j_pair_proxy_source_rows": sum(
            1 for row in source_rows if bool(row["no_feedback_endpoint_raw_j"]["local_pair_multiplicity"])
        ),
        "no_feedback_endpoint_j_pair_proxy_control_rows": sum(
            1 for row in control_rows if bool(row["no_feedback_endpoint_raw_j"]["local_pair_multiplicity"])
        ),
        "no_feedback_endpoint_c_pair_proxy_source_rows": sum(
            1 for row in source_rows if bool(row["no_feedback_endpoint_c_scalar"]["pair_proxy"])
        ),
        "no_feedback_endpoint_c_pair_proxy_control_rows": sum(
            1 for row in control_rows if bool(row["no_feedback_endpoint_c_scalar"]["pair_proxy"])
        ),
        "split_feedback_pair_relation_source_rows": sum(
            1 for row in source_rows if bool(row["split_feedback_pair_relation_observed"])
        ),
        "split_feedback_single_bipolar_source_rows": sum(
            1 for row in source_rows if bool(row["split_feedback_single_bipolar_observed"])
        ),
        "checkpoint_scalar_component_count_source_median": _safe_median(
            [float(row["checkpoint_local_c_scalar"]["component_count"]) for row in source_rows]
        ),
        "no_feedback_endpoint_scalar_component_count_source_median": _safe_median(
            [float(row["no_feedback_endpoint_c_scalar"]["component_count"]) for row in source_rows]
        ),
    }
    return rows, aggregate


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    source_rows = int(aggregate.get("source_pair_rows") or 0)
    control_rows = int(aggregate.get("control_rows") or 0)
    checkpoint_source = int(aggregate.get("checkpoint_pair_proxy_source_rows") or 0)
    checkpoint_control = int(aggregate.get("checkpoint_pair_proxy_control_rows") or 0)
    checkpoint_scalar_source = int(aggregate.get("checkpoint_scalar_pair_proxy_source_rows") or 0)
    checkpoint_scalar_control = int(aggregate.get("checkpoint_scalar_pair_proxy_control_rows") or 0)
    checkpoint_grad_control = int(aggregate.get("checkpoint_grad_pair_proxy_control_rows") or 0)
    endpoint_source = int(aggregate.get("no_feedback_endpoint_pair_proxy_source_rows") or 0)
    endpoint_control = int(aggregate.get("no_feedback_endpoint_pair_proxy_control_rows") or 0)
    endpoint_j_control = int(aggregate.get("no_feedback_endpoint_j_pair_proxy_control_rows") or 0)
    endpoint_c_source = int(aggregate.get("no_feedback_endpoint_c_pair_proxy_source_rows") or 0)
    endpoint_c_control = int(aggregate.get("no_feedback_endpoint_c_pair_proxy_control_rows") or 0)
    split_source = int(aggregate.get("split_feedback_pair_relation_source_rows") or 0)
    if source_rows and checkpoint_source == source_rows:
        boundary_class = "checkpoint_local_pair_proxy_present_boundary_shifted_after_checkpoint"
    elif source_rows and endpoint_source == source_rows:
        boundary_class = "no_feedback_endpoint_pair_proxy_present_boundary_shifted_to_feedback_or_readback"
    elif source_rows and checkpoint_source == 0 and endpoint_source == 0:
        boundary_class = "pair_relation_not_found_in_checkpoint_or_no_feedback_endpoint_proxies"
    else:
        boundary_class = "pair_proxy_boundary_mixed"
    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "checkpoint_local_boundary": {
            "class": (
                "checkpoint_local_pair_proxy_present"
                if checkpoint_source
                else "checkpoint_local_pair_proxy_not_observed"
            ),
            "source_pair_rows": source_rows,
            "checkpoint_pair_proxy_source_rows": checkpoint_source,
            "control_rows": control_rows,
            "checkpoint_pair_proxy_control_rows": checkpoint_control,
            "scalar_proxy_source_rows": checkpoint_scalar_source,
            "scalar_proxy_control_rows": checkpoint_scalar_control,
            "gradient_proxy_source_rows": int(aggregate.get("checkpoint_grad_pair_proxy_source_rows") or 0),
            "gradient_proxy_control_rows": checkpoint_grad_control,
        },
        "no_feedback_endpoint_boundary": {
            "class": (
                "no_feedback_endpoint_pair_proxy_present"
                if endpoint_source
                else "no_feedback_endpoint_pair_proxy_not_observed"
            ),
            "source_pair_rows": source_rows,
            "endpoint_pair_proxy_source_rows": endpoint_source,
            "control_rows": control_rows,
            "endpoint_pair_proxy_control_rows": endpoint_control,
            "raw_j_proxy_source_rows": int(aggregate.get("no_feedback_endpoint_j_pair_proxy_source_rows") or 0),
            "raw_j_proxy_control_rows": endpoint_j_control,
            "scalar_c_proxy_source_rows": endpoint_c_source,
            "scalar_c_proxy_control_rows": endpoint_c_control,
        },
        "split_feedback_boundary": {
            "class": (
                "split_feedback_pair_relation_recovered"
                if split_source
                else "split_feedback_pair_relation_not_recovered"
            ),
            "source_pair_rows": source_rows,
            "split_feedback_pair_relation_source_rows": split_source,
        },
        "stronger_boundary": {
            "class": boundary_class,
        },
        "proxy_specificity": {
            "class": (
                "checkpoint_scalar_proxy_source_specific_but_vector_proxies_control_competitive"
                if source_rows
                and checkpoint_scalar_source == source_rows
                and checkpoint_scalar_control == 0
                and (checkpoint_grad_control or endpoint_j_control)
                else "pair_proxy_specificity_mixed"
            ),
            "checkpoint_scalar_source_rows": checkpoint_scalar_source,
            "checkpoint_scalar_control_rows": checkpoint_scalar_control,
            "checkpoint_gradient_control_rows": checkpoint_grad_control,
            "endpoint_raw_j_control_rows": endpoint_j_control,
        },
        "claim_boundary": {
            "class": "checkpoint_and_endpoint_proxies_not_source_delta_j_identity",
            "native_recurrent_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZBCheckpointNoFeedbackPairAuditLadderV46"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zb_checkpoint_no_feedback_pair_audit"
    out["classes"] = classes
    out["step49zb_ladder"] = [
        "source_pair_relation_observed",
        "checkpoint_local_c_pair_proxy",
        "no_feedback_endpoint_pair_proxy",
        "split_feedback_readback",
        "stronger_pair_loss_boundary",
        "recurrent_polarity_generating_regime_future",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    rows, aggregate = _classify_rows(args)
    post = _post_result_classification(aggregate)
    boundary = post["stronger_boundary"]["class"]
    specificity = post["proxy_specificity"]["class"]
    verdict = f"step49zb_{boundary}_{specificity}_non_promoting"
    source_rows = int(aggregate["source_pair_rows"])
    checkpoint_source = int(aggregate["checkpoint_pair_proxy_source_rows"])
    endpoint_source = int(aggregate["no_feedback_endpoint_pair_proxy_source_rows"])
    split_source = int(aggregate["split_feedback_pair_relation_source_rows"])
    interpretation = (
        "49ZB strengthens the 49ZA boundary with checkpoint-local and no-feedback endpoint proxies. "
        f"{source_rows} source rows carried the 49R local-pair relation. "
        f"{checkpoint_source} / {source_rows} source-pair rows expressed a checkpoint-local pair proxy in exported C0 "
        "(counting scalar high-C multiplicity or grad(C0) local-pair structure). "
        f"The scalar checkpoint proxy is more specific: {aggregate['checkpoint_scalar_pair_proxy_source_rows']} / {source_rows} "
        f"source-pair rows and {aggregate['checkpoint_scalar_pair_proxy_control_rows']} / {aggregate['control_rows']} controls. "
        f"The gradient checkpoint proxy is broader: {aggregate['checkpoint_grad_pair_proxy_control_rows']} / {aggregate['control_rows']} controls also express it. "
        f"{endpoint_source} / {source_rows} source-pair rows expressed a no-feedback endpoint pair proxy "
        "(counting endpoint raw-J local-pair structure or endpoint C multiplicity). "
        f"The endpoint raw-J proxy is also broad: {aggregate['no_feedback_endpoint_j_pair_proxy_control_rows']} / {aggregate['control_rows']} controls express it. "
        f"{split_source} / {source_rows} source-pair rows recovered pair-like geometry under split-feedback readback. "
        f"The stronger boundary class is {boundary}. "
        "The source-specific part of the evidence is checkpoint scalar C multiplicity, not the broad vector proxies. "
        "Because checkpoint C proxies are not identical to the source delta-J pair relation, this remains a mechanistic "
        "boundary audit rather than recurrence or identity evidence."
    )
    summary = {
        "schema_name": "P30Step49ZBCheckpointNoFeedbackPairAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_checkpoint_no_feedback_pair_audit",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_steps": ["49R", "49V", "49Y", "49ZA"],
            "roi_radius": int(args.roi_radius),
            "sign_threshold_frac": float(args.sign_threshold_frac),
            "min_component_pixels": int(args.min_component_pixels),
            "scalar_threshold_frac": float(args.scalar_threshold_frac),
        },
        "sources": {
            "source_49r_polarity": _rel(args.source_49r_polarity),
            "source_49r_pairs": _rel(args.source_49r_pairs),
            "source_49v_g2_manifest": _rel(args.source_49v_g2_manifest),
            "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
            "source_49za_rows": _rel(args.source_49za_rows),
        },
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "stronger_boundary_class": boundary,
            "checkpoint_pair_proxy_source_rows": checkpoint_source,
            "no_feedback_endpoint_pair_proxy_source_rows": endpoint_source,
            "split_feedback_pair_relation_source_rows": split_source,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only checkpoint/no-feedback pair audit. Checkpoint C proxies "
                "are not the same object as source delta-J pair relation. No CUDA, no v22 modification, no native "
                "recurrent execution, no recurrent polarity generation, no identity, abundance, basin, learning, "
                "collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "checkpoint_c_proxy_not_delta_j_identity": True,
            "no_native_recurrent_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "If checkpoint/no-feedback proxies are absent, redesign candidate-time staging to preserve or regenerate pair structure "
            "before execute. If checkpoint proxies are present but readback loses them, audit the C-restart readback operator. "
            "If no-feedback endpoint proxies are present but feedback loses them, audit split-feedback coupling geometry."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), rows


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49ZB - Checkpoint/No-Feedback Pair Audit",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Aggregate",
        "",
        "```json",
        json.dumps(summary["aggregate"], indent=2, sort_keys=True),
        "```",
        "",
        "## Post-Result Classification",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        "```text",
        summary["classification"]["result_interpretation"],
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        summary["claim_boundary"]["summary"],
        "```",
        "",
        "## Next",
        "",
        "```text",
        summary["next_recommended_step"],
        "```",
    ]
    return "\n".join(lines) + "\n"


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49ZB"
    manifest["latest_p30_extension_result"] = {
        "step": "49ZB",
        "name": "Checkpoint/No-Feedback Pair Audit",
        "runner": "experiments/scripts/p30_run_step49zb_checkpoint_no_feedback_pair_audit.py",
        "output_root": "outputs/p30/step49zb-checkpoint-no-feedback-pair-audit-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "classification_only": True,
        },
        "classification": summary["post_result_classification"],
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49zb"
    manifest["next_recommended_experiment_shape"] = "pair-preserving candidate-time staging redesign or C-restart readback audit"
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49zb_classification_ladder_v46.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", classified_rows)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")
    _update_manifest(summary)
    print(
        json.dumps(
            {
                "verdict": summary["verdict"],
                "post_result_classification": summary["post_result_classification"],
                "out_root": _rel(out_root),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
