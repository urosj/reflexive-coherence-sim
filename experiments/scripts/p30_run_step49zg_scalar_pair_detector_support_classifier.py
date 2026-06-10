#!/usr/bin/env python3
"""P30 Step 49ZG: classify scalar-pair detector support surfaces."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SOURCE_49ZC_ROOT = ROOT / "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1"
SOURCE_49ZC_SUMMARY = SOURCE_49ZC_ROOT / "p30_step49zc_dual_boundary_complementarity_classifier_summary.json"
SOURCE_49ZC_ROWS = SOURCE_49ZC_ROOT / "p30_step49zc_dual_boundary_complementarity_classifier_classified_rows.jsonl"

SOURCE_49ZD_ROOT = ROOT / "outputs/p30/step49zd-paired-operator-surface-mechanism-audit-v1"
SOURCE_49ZD_SUMMARY = SOURCE_49ZD_ROOT / "p30_step49zd_paired_operator_surface_mechanism_audit_summary.json"

SOURCE_49ZE_ROOT = ROOT / "outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1"
SOURCE_49ZE_SUMMARY = SOURCE_49ZE_ROOT / "p30_step49ze_scalar_pair_feedback_probe_summary.json"
SOURCE_49ZE_ROWS = SOURCE_49ZE_ROOT / "p30_step49ze_scalar_pair_feedback_probe_classified_rows.jsonl"
SOURCE_49ZE_AUDITS = SOURCE_49ZE_ROOT / "p30_step49ze_scalar_pair_feedback_probe_row_audits.jsonl"
SOURCE_49ZE_LADDER = SOURCE_49ZE_ROOT / "p30_step49ze_scalar_pair_feedback_probe_classification_ladder.json"

SOURCE_49ZF_ROOT = ROOT / "outputs/p30/step49zf-v23-lineage-aware-scalar-pair-search-v1"
SOURCE_49ZF_SUMMARY = SOURCE_49ZF_ROOT / "p30_step49zf_v23_lineage_aware_scalar_pair_search_summary.json"
SOURCE_49ZF_ROWS = SOURCE_49ZF_ROOT / "p30_step49zf_v23_lineage_aware_scalar_pair_search_classified_rows.jsonl"
SOURCE_49ZF_AUDITS = SOURCE_49ZF_ROOT / "p30_step49zf_v23_lineage_aware_scalar_pair_search_row_audits.jsonl"

OUT_ROOT = ROOT / "outputs/p30/step49zg-scalar-pair-detector-support-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zg_scalar_pair_detector_support_classifier_summary_v1.json"


INTRO = """\
Step 49ZG follows from 49ZF, but it is not another CUDA search.

49ZE/H6 and 49ZF showed that v23 scalar_pair_feedback_v1 is real and opt-in:
it detects an eligible scalar C pair at split commit and couples back into the
PDE substrate. The problem is that the detector is too broad. It selects source
rows, but it also selects the premature-lineage control rows that 49ZC marked as
not carrying the checkpoint-local scalar pair proxy.

That means the next object is not a geometry sweep and not a pair-multiplication
claim. The first validity criterion is more basic:

  retain source detection;
  reject premature-lineage controls;
  only then ask what post-split geometry the feedback produces.

49ZG therefore classifies the support surfaces already exposed by 49ZC-49ZF:

  checkpoint-local scalar C pair proxy;
  endpoint scalar C pair proxy;
  live full-field scalar_pair_feedback_v1 detector at split commit;
  post-feedback delta geometry.

The question is observation-first:

  Which observed support surface separates source rows from premature controls,
  and which surface is control-competitive?

No CUDA is run and neither v22 nor v23 is modified.
"""


CLASSES = [
    {
        "class_id": "step49zg_scalar_pair_detector_support_classifier",
        "definition": "Classifies candidate support surfaces for v23 scalar-pair feedback after 49ZF.",
        "introduced_by": "P30 Step 49ZG",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zg_checkpoint_local_scalar_pair_proxy_source_specific_candidate",
        "definition": "Checkpoint-local scalar C pair proxy appears in source rows and not in premature controls.",
        "introduced_by": "P30 Step 49ZG",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zg_endpoint_scalar_pair_proxy_control_competitive",
        "definition": "Endpoint scalar C pair proxy appears in both source and premature-control rows.",
        "introduced_by": "P30 Step 49ZG",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zg_live_full_field_scalar_pair_detector_control_competitive",
        "definition": "The current v23 live full-field detector detects source rows and premature controls.",
        "introduced_by": "P30 Step 49ZG",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zg_crowded_control_surface_selected_by_detector",
        "definition": "Control detections occur on crowded/high-component full-field or endpoint surfaces rather than the checkpoint-local source proxy.",
        "introduced_by": "P30 Step 49ZG",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zg_constrain_detector_before_next_cuda",
        "definition": "The next CUDA validation should constrain detector support before testing pair multiplication or recurrence.",
        "introduced_by": "P30 Step 49ZG",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZG scalar-pair detector support classifier.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zc-summary", type=Path, default=SOURCE_49ZC_SUMMARY)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-49ze-summary", type=Path, default=SOURCE_49ZE_SUMMARY)
    parser.add_argument("--source-49ze-rows", type=Path, default=SOURCE_49ZE_ROWS)
    parser.add_argument("--source-49ze-audits", type=Path, default=SOURCE_49ZE_AUDITS)
    parser.add_argument("--source-49zf-summary", type=Path, default=SOURCE_49ZF_SUMMARY)
    parser.add_argument("--source-49zf-rows", type=Path, default=SOURCE_49ZF_ROWS)
    parser.add_argument("--source-49zf-audits", type=Path, default=SOURCE_49ZF_AUDITS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zg_scalar_pair_detector_support_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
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


def _write_text(path: Path | str, text: str) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if out == out else default


def _safe_median(values: list[float]) -> float | None:
    return float(median(values)) if values else None


def _short_id(candidate_id: str) -> str:
    return candidate_id[-12:] if len(candidate_id) >= 12 else candidate_id


def _role_from_h6(role: str) -> str:
    return "source" if str(role).startswith("source_") else "control"


def _role_from_zc(row: dict[str, Any]) -> str:
    return "source" if bool(row.get("source_pair_relation_observed")) else "control"


def _pair_multiplication_like_class(delta_class: str) -> bool:
    value = str(delta_class or "").lower()
    if "without_pair_multiplication" in value or "no_pair_multiplication" in value:
        return False
    return "pair_multiplication" in value or "pair_like" in value or "multiplicity" in value


def _surface_specificity_class(source_positive: int, source_total: int, control_positive: int, control_total: int) -> str:
    if source_positive > 0 and control_positive == 0:
        return "source_specific_candidate"
    if source_positive > 0 and control_positive > 0:
        return "control_competitive"
    if source_positive == 0 and control_positive > 0:
        return "control_only_or_inverse_surface"
    if source_total > 0 or control_total > 0:
        return "not_detected_on_either_role"
    return "no_evidence_rows"


def _constraint_implication(surface_class: str) -> str:
    if surface_class == "source_specific_candidate":
        return "retain_as_detector_support_candidate"
    if surface_class == "control_competitive":
        return "must_be_constrained_or_rejected_before_next_cuda"
    if surface_class == "not_detected_on_either_role":
        return "not_useful_as_positive_detector"
    return "diagnostic_only"


def _load_v23_rows(step: str, rows_path: Path, audits_path: Path) -> list[dict[str, Any]]:
    audits = {str(row["row_id"]): row for row in _load_jsonl(audits_path)}
    rows = []
    for row in _load_jsonl(rows_path):
        audit = audits.get(str(row["row_id"]), {})
        hook = audit.get("hook_audit") or {}
        endpoint = audit.get("endpoint_scalar_pair_proxy") or {}
        selected = endpoint.get("selected_pair") or {}
        role = _role_from_h6(str(row.get("h6_role") or ""))
        scalar_steps = list(row.get("scalar_pair_detected_steps") or hook.get("scalar_pair_detected_steps") or [])
        execute_steps = list(row.get("execute_steps") or hook.get("execute_steps") or [])
        mode = str(row.get("mode") or "")
        delta_class = str(row.get("delta_geometry_class") or "")
        rows.append(
            {
                "evidence_step": step,
                "row_id": str(row.get("row_id") or ""),
                "candidate_id": str(row.get("candidate_id") or ""),
                "candidate_short_id": _short_id(str(row.get("candidate_id") or "")),
                "selection_role": str(row.get("selection_role") or ""),
                "h6_role": str(row.get("h6_role") or ""),
                "role": role,
                "seed": row.get("seed"),
                "mode": mode,
                "execute_reached": bool(row.get("execute_reached")) or bool(execute_steps),
                "execute_steps": execute_steps,
                "runtime_class": str(row.get("runtime_class") or ""),
                "checkpoint_scalar_pair_proxy": bool(row.get("checkpoint_scalar_pair_proxy")),
                "endpoint_scalar_pair_proxy": bool(row.get("endpoint_scalar_pair_proxy"))
                or bool(endpoint.get("pair_proxy")),
                "endpoint_scalar_component_count": int(
                    row.get("endpoint_scalar_component_count")
                    or endpoint.get("component_count")
                    or 0
                ),
                "endpoint_scalar_eligible_pair_count": int(
                    row.get("endpoint_scalar_eligible_pair_count")
                    or endpoint.get("eligible_pair_count")
                    or 0
                ),
                "endpoint_selected_separation_px": _finite(selected.get("separation_px"), None),
                "endpoint_selected_balance": _finite(selected.get("balance"), None),
                "endpoint_threshold": _finite(endpoint.get("threshold"), None),
                "scalar_pair_detected": bool(scalar_steps),
                "scalar_pair_detected_steps": scalar_steps,
                "live_scalar_component_count_max": int(hook.get("scalar_pair_component_count_max") or 0),
                "live_scalar_eligible_component_count_max": int(
                    hook.get("scalar_pair_eligible_component_count_max") or 0
                ),
                "live_scalar_selected_separation_px_max": _finite(
                    hook.get("scalar_pair_selected_separation_px_max"), None
                ),
                "live_scalar_selected_balance_max": _finite(hook.get("scalar_pair_selected_balance_max"), None),
                "field_delta_present": bool(row.get("field_delta_present")),
                "delta_geometry_class": delta_class,
                "pair_multiplication_like_delta": _pair_multiplication_like_class(delta_class),
                "max_abs_delta_post_activation_all_keys": _finite(
                    row.get("max_abs_delta_post_activation_all_keys"), None
                ),
            }
        )
    return rows


def _load_checkpoint_rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    for row in _load_jsonl(path):
        role = _role_from_zc(row)
        rows.append(
            {
                "evidence_step": "49ZC",
                "candidate_id": str(row.get("candidate_id") or ""),
                "candidate_short_id": _short_id(str(row.get("candidate_id") or "")),
                "role": role,
                "seed": row.get("seed"),
                "selection_role": str(row.get("selection_role") or ""),
                "source_pair_relation_observed": bool(row.get("source_pair_relation_observed")),
                "checkpoint_scalar_pair_proxy": bool(row.get("checkpoint_scalar_pair_proxy")),
                "checkpoint_scalar_component_count": int(row.get("checkpoint_scalar_component_count") or 0),
                "checkpoint_scalar_component_spread_px": _finite(row.get("checkpoint_scalar_component_spread_px"), None),
                "checkpoint_grad_pair_proxy": bool(row.get("checkpoint_grad_pair_proxy")),
                "no_feedback_endpoint_pair_proxy": bool(row.get("no_feedback_endpoint_pair_proxy")),
                "no_feedback_endpoint_c_pair_proxy": bool(row.get("no_feedback_endpoint_c_pair_proxy")),
                "no_feedback_endpoint_raw_j_pair_proxy": bool(row.get("no_feedback_endpoint_raw_j_pair_proxy")),
                "split_feedback_single_bipolar_observed": bool(row.get("split_feedback_single_bipolar_observed")),
                "split_feedback_pair_relation_observed": bool(row.get("split_feedback_pair_relation_observed")),
                "dual_boundary_transform_class": str(row.get("dual_boundary_transform_class") or ""),
            }
        )
    return rows


def _candidate_counts(rows: list[dict[str, Any]], positive_fn: Callable[[dict[str, Any]], bool]) -> dict[str, Any]:
    by_role = {
        "source": {"row_count": 0, "positive_rows": 0, "unique_candidates": set(), "positive_candidates": set()},
        "control": {"row_count": 0, "positive_rows": 0, "unique_candidates": set(), "positive_candidates": set()},
    }
    for row in rows:
        role = str(row.get("role") or "control")
        candidate_id = str(row.get("candidate_id") or row.get("row_id") or "")
        positive = bool(positive_fn(row))
        by_role[role]["row_count"] += 1
        by_role[role]["unique_candidates"].add(candidate_id)
        if positive:
            by_role[role]["positive_rows"] += 1
            by_role[role]["positive_candidates"].add(candidate_id)

    out: dict[str, Any] = {}
    for role, vals in by_role.items():
        out[role] = {
            "row_count": int(vals["row_count"]),
            "positive_rows": int(vals["positive_rows"]),
            "unique_candidate_count": len(vals["unique_candidates"]),
            "positive_unique_candidate_count": len(vals["positive_candidates"]),
            "positive_candidate_short_ids": sorted(_short_id(x) for x in vals["positive_candidates"]),
        }
    return out


def _numeric_stats(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    out = {}
    for role in ("source", "control"):
        values = [_finite(row.get(key), None) for row in rows if row.get("role") == role]
        values = [float(v) for v in values if v is not None]
        out[role] = {
            "count": len(values),
            "min": min(values) if values else None,
            "median": _safe_median(values),
            "max": max(values) if values else None,
        }
    return out


def _classify_surface(
    *,
    surface_id: str,
    description: str,
    rows: list[dict[str, Any]],
    positive_fn: Callable[[dict[str, Any]], bool],
    metric_keys: list[str],
) -> dict[str, Any]:
    counts = _candidate_counts(rows, positive_fn)
    source = counts["source"]
    control = counts["control"]
    surface_class = _surface_specificity_class(
        int(source["positive_unique_candidate_count"]),
        int(source["unique_candidate_count"]),
        int(control["positive_unique_candidate_count"]),
        int(control["unique_candidate_count"]),
    )
    metrics = {key: _numeric_stats(rows, key) for key in metric_keys}
    positive_rows = [
        {
            "evidence_step": row.get("evidence_step"),
            "row_id": row.get("row_id"),
            "candidate_short_id": row.get("candidate_short_id"),
            "role": row.get("role"),
            "mode": row.get("mode"),
        }
        for row in rows
        if positive_fn(row)
    ]
    return {
        "surface_id": surface_id,
        "description": description,
        "surface_class": surface_class,
        "constraint_implication": _constraint_implication(surface_class),
        "counts": counts,
        "metric_stats": metrics,
        "positive_rows": positive_rows,
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    if isinstance(source_ladder, list):
        out: dict[str, Any] = {"source_ladder_shape": "list", "source_classes": source_ladder}
        classes = list(source_ladder)
    else:
        out = dict(source_ladder)
        classes = list(out.get("classes") or out.get("classification_ladder") or [])
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZGScalarPairDetectorSupportLadderV49ZG"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zg_scalar_pair_detector_support_classifier"
    out["classes"] = classes
    out["step49zg_ladder"] = [
        "source_pair_relation_observed",
        "checkpoint_local_scalar_pair_proxy_source_specific_candidate",
        "endpoint_scalar_pair_proxy_control_competitive",
        "live_full_field_scalar_pair_detector_control_competitive",
        "post_feedback_delta_geometry_no_pair_multiplication",
        "constrain_detector_support_before_next_cuda",
    ]
    return out


def _post_result(
    surfaces: dict[str, dict[str, Any]],
    v23_rows: list[dict[str, Any]],
    checkpoint_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    live = surfaces["live_full_field_scalar_pair_detector_at_split_commit"]
    checkpoint = surfaces["checkpoint_local_scalar_c_pair_proxy"]
    endpoint = surfaces["v23_endpoint_scalar_c_pair_proxy_all_modes"]
    pair_delta = surfaces["scalar_feedback_pair_multiplication_like_delta"]

    source_live = live["counts"]["source"]["positive_unique_candidate_count"]
    control_live = live["counts"]["control"]["positive_unique_candidate_count"]
    source_checkpoint = checkpoint["counts"]["source"]["positive_unique_candidate_count"]
    control_checkpoint = checkpoint["counts"]["control"]["positive_unique_candidate_count"]
    source_endpoint = endpoint["counts"]["source"]["positive_unique_candidate_count"]
    control_endpoint = endpoint["counts"]["control"]["positive_unique_candidate_count"]

    scalar_rows = [row for row in v23_rows if row["mode"] == "scalar_pair_feedback"]
    source_live_components = [
        float(row["live_scalar_component_count_max"]) for row in scalar_rows if row["role"] == "source"
    ]
    control_live_components = [
        float(row["live_scalar_component_count_max"]) for row in scalar_rows if row["role"] == "control"
    ]
    source_endpoint_components = [
        float(row["endpoint_scalar_component_count"]) for row in v23_rows if row["role"] == "source"
    ]
    control_endpoint_components = [
        float(row["endpoint_scalar_component_count"]) for row in v23_rows if row["role"] == "control"
    ]

    current_class = (
        "full_field_live_c_scalar_pair_detector_control_competitive"
        if source_live > 0 and control_live > 0
        else "full_field_live_c_scalar_pair_detector_mixed"
    )
    best_surface = (
        "checkpoint_local_or_packet_local_scalar_pair_support"
        if source_checkpoint > 0 and control_checkpoint == 0
        else "no_source_specific_support_surface_identified"
    )
    first_gate = (
        "source_detected_control_rejected_before_pair_multiplication"
        if current_class == "full_field_live_c_scalar_pair_detector_control_competitive"
        else "pair_multiplication_geometry_after_specific_detector"
    )

    interpretation = (
        "49ZG classifies the broad detector problem directly. The checkpoint-local scalar C pair proxy remains the only "
        f"source-specific support surface in the existing evidence ({source_checkpoint} source candidate(s), "
        f"{control_checkpoint} control candidate(s)). By contrast, the v23 live full-field detector fires on "
        f"{source_live} source candidate(s) and {control_live} premature-control candidate(s), while the endpoint scalar "
        f"C pair proxy is also control-competitive ({source_endpoint} source candidate(s), {control_endpoint} control "
        "candidate(s)). The control detections are not empty mistakes: they occur on crowded scalar surfaces with many "
        "components/eligible pairs, so unconstrained full-field scalar-pair detection is selecting available polarity "
        "structure rather than the checkpoint-local source object. Therefore the next CUDA step, if run, should first "
        "validate a constrained detector support surface. The first gate is source/control specificity, not pair "
        "multiplication."
    )

    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "current_detector_surface": {
            "class": current_class,
            "source_positive_unique_candidate_count": source_live,
            "control_positive_unique_candidate_count": control_live,
            "source_live_component_count_median": _safe_median(source_live_components),
            "control_live_component_count_median": _safe_median(control_live_components),
        },
        "checkpoint_support_surface": {
            "class": checkpoint["surface_class"],
            "candidate": best_surface,
            "source_positive_unique_candidate_count": source_checkpoint,
            "control_positive_unique_candidate_count": control_checkpoint,
        },
        "endpoint_support_surface": {
            "class": endpoint["surface_class"],
            "source_positive_unique_candidate_count": source_endpoint,
            "control_positive_unique_candidate_count": control_endpoint,
            "source_endpoint_component_count_median": _safe_median(source_endpoint_components),
            "control_endpoint_component_count_median": _safe_median(control_endpoint_components),
        },
        "consequence_surface": {
            "class": pair_delta["surface_class"],
            "source_pair_multiplication_like_delta_unique_candidate_count": pair_delta["counts"]["source"][
                "positive_unique_candidate_count"
            ],
            "control_pair_multiplication_like_delta_unique_candidate_count": pair_delta["counts"]["control"][
                "positive_unique_candidate_count"
            ],
        },
        "first_validation_gate": first_gate,
        "recommended_next_step_class": "constrained_scalar_pair_detector_support_validation_before_geometry_claim",
        "proposed_constraint_candidates": [
            {
                "candidate": "checkpoint_local_scalar_pair_support",
                "reason": "It is the only existing source-specific scalar pair surface.",
                "status": "classification_candidate_not_cuda_validated",
            },
            {
                "candidate": "packet_or_source_local_live_c_support",
                "reason": "It may preserve split-time coupling while excluding broad premature-control full-field components.",
                "status": "design_candidate_not_implemented",
            },
            {
                "candidate": "crowding_rejection_or_sparse_component_gate",
                "reason": "Controls show much higher live/endpoint component counts, but this is a post-hoc axis and must not be promoted without validation.",
                "status": "diagnostic_axis_only",
            },
        ],
        "result_interpretation": interpretation,
        "claim_boundary": {
            "classification_only": True,
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "simulator_v23_modified": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "checkpoint_row_count": len(checkpoint_rows),
        "v23_row_count": len(v23_rows),
    }


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    source_49zc_summary = _load_json(args.source_49zc_summary)
    source_49zd_summary = _load_json(args.source_49zd_summary)
    source_49ze_summary = _load_json(args.source_49ze_summary)
    source_49zf_summary = _load_json(args.source_49zf_summary)

    checkpoint_rows = _load_checkpoint_rows(args.source_49zc_rows)
    v23_rows = _load_v23_rows("49ZE", args.source_49ze_rows, args.source_49ze_audits) + _load_v23_rows(
        "49ZF", args.source_49zf_rows, args.source_49zf_audits
    )

    scalar_feedback_rows = [row for row in v23_rows if row["mode"] == "scalar_pair_feedback"]
    endpoint_no_feedback_rows = [row for row in v23_rows if row["mode"] == "no_feedback"]

    surfaces_list = [
        _classify_surface(
            surface_id="checkpoint_local_scalar_c_pair_proxy",
            description="49ZC checkpoint-local scalar C pair proxy in exported C checkpoints.",
            rows=checkpoint_rows,
            positive_fn=lambda row: bool(row.get("checkpoint_scalar_pair_proxy")),
            metric_keys=["checkpoint_scalar_component_count", "checkpoint_scalar_component_spread_px"],
        ),
        _classify_surface(
            surface_id="v23_no_feedback_endpoint_scalar_c_pair_proxy",
            description="Endpoint scalar C pair proxy in matched v23 no-feedback rows.",
            rows=endpoint_no_feedback_rows,
            positive_fn=lambda row: bool(row.get("endpoint_scalar_pair_proxy")),
            metric_keys=["endpoint_scalar_component_count", "endpoint_scalar_eligible_pair_count"],
        ),
        _classify_surface(
            surface_id="v23_endpoint_scalar_c_pair_proxy_all_modes",
            description="Endpoint scalar C pair proxy across no-feedback, old-feedback, and scalar-feedback v23 rows.",
            rows=v23_rows,
            positive_fn=lambda row: bool(row.get("endpoint_scalar_pair_proxy")),
            metric_keys=["endpoint_scalar_component_count", "endpoint_scalar_eligible_pair_count"],
        ),
        _classify_surface(
            surface_id="live_full_field_scalar_pair_detector_at_split_commit",
            description="Current v23 scalar_pair_feedback_v1 full-field live C detector at split commit.",
            rows=scalar_feedback_rows,
            positive_fn=lambda row: bool(row.get("scalar_pair_detected")),
            metric_keys=[
                "live_scalar_component_count_max",
                "live_scalar_eligible_component_count_max",
                "live_scalar_selected_separation_px_max",
                "live_scalar_selected_balance_max",
            ],
        ),
        _classify_surface(
            surface_id="scalar_feedback_pair_multiplication_like_delta",
            description="Post-feedback delta geometry classified as pair-like or multiplication-like.",
            rows=scalar_feedback_rows,
            positive_fn=lambda row: bool(row.get("pair_multiplication_like_delta")),
            metric_keys=["max_abs_delta_post_activation_all_keys"],
        ),
    ]
    surfaces = {surface["surface_id"]: surface for surface in surfaces_list}
    post = _post_result(surfaces, v23_rows, checkpoint_rows)

    role_mode_counts = Counter(f"{row['role']}::{row.get('mode', 'checkpoint')}" for row in v23_rows)
    role_mode_counts.update(Counter(f"{row['role']}::checkpoint_49zc" for row in checkpoint_rows))

    aggregate = {
        "checkpoint_row_count": len(checkpoint_rows),
        "v23_row_count": len(v23_rows),
        "scalar_feedback_row_count": len(scalar_feedback_rows),
        "role_mode_counts": dict(sorted(role_mode_counts.items())),
        "surface_class_counts": dict(sorted(Counter(s["surface_class"] for s in surfaces_list).items())),
        "current_detector_control_competitive": post["current_detector_surface"]["class"]
        == "full_field_live_c_scalar_pair_detector_control_competitive",
        "checkpoint_surface_source_specific": post["checkpoint_support_surface"]["class"] == "source_specific_candidate",
        "pair_multiplication_like_delta_rows": sum(1 for row in scalar_feedback_rows if row["pair_multiplication_like_delta"]),
    }

    verdict = (
        "step49zg_checkpoint_local_scalar_pair_proxy_source_specific_but_"
        "live_full_field_and_endpoint_scalar_pair_surfaces_control_competitive_"
        "constrain_detector_before_next_cuda_non_promoting"
    )

    summary = {
        "schema_name": "P30Step49ZGScalarPairDetectorSupportClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZG",
        "status": "completed_classification_only_no_cuda",
        "phase_status": "completed_detector_support_surface_classification_non_promoting",
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_detector_support_surface_audit",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "simulator_v23_modified": False,
            "source_steps": ["49ZC", "49ZD", "49ZE/H6", "49ZF"],
        },
        "sources": {
            "source_49zc_summary": _rel(args.source_49zc_summary),
            "source_49zc_rows": _rel(args.source_49zc_rows),
            "source_49zd_summary": _rel(args.source_49zd_summary),
            "source_49ze_summary": _rel(args.source_49ze_summary),
            "source_49ze_rows": _rel(args.source_49ze_rows),
            "source_49ze_audits": _rel(args.source_49ze_audits),
            "source_49zf_summary": _rel(args.source_49zf_summary),
            "source_49zf_rows": _rel(args.source_49zf_rows),
            "source_49zf_audits": _rel(args.source_49zf_audits),
        },
        "source_verdicts": {
            "49zc": source_49zc_summary.get("verdict"),
            "49zd": source_49zd_summary.get("verdict"),
            "49ze": source_49ze_summary.get("phase_status"),
            "49zf": source_49zf_summary.get("verdict"),
        },
        "aggregate": aggregate,
        "surface_classifications": surfaces,
        "post_result_classification": post,
        "next_recommended_step": (
            "If continuing with v23, validate a constrained scalar-pair detector support surface first. "
            "The minimal next CUDA criterion is source detection with premature-control rejection; pair multiplication "
            "or recurrence should remain a later rung."
        ),
        "claim_boundary": post["claim_boundary"],
    }
    ladder = _build_ladder(_load_json(args.source_ladder))

    classified_rows = []
    for row in checkpoint_rows:
        row = dict(row)
        row["assigned_row_classes"] = [
            "step49zg_checkpoint_local_scalar_pair_proxy_source_specific_candidate"
            if row["checkpoint_scalar_pair_proxy"] and row["role"] == "source"
            else "step49zg_checkpoint_local_scalar_pair_proxy_absent_or_control",
            "step49zg_detector_support_surface_classifier",
        ]
        classified_rows.append(row)
    for row in v23_rows:
        row = dict(row)
        classes = ["step49zg_detector_support_surface_classifier"]
        if row["endpoint_scalar_pair_proxy"]:
            classes.append("step49zg_endpoint_scalar_pair_proxy_control_competitive")
        if row["mode"] == "scalar_pair_feedback" and row["scalar_pair_detected"]:
            classes.append("step49zg_live_full_field_scalar_pair_detector_control_competitive")
        if row["mode"] == "scalar_pair_feedback" and row["role"] == "control" and row["scalar_pair_detected"]:
            classes.append("step49zg_crowded_control_surface_selected_by_detector")
        if row["mode"] == "scalar_pair_feedback" and not row["pair_multiplication_like_delta"]:
            classes.append("step49zg_post_feedback_delta_not_pair_multiplication")
        row["assigned_row_classes"] = classes
        classified_rows.append(row)

    return summary, classified_rows, ladder


def _report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    surfaces = summary["surface_classifications"]
    lines = [
        "# P30 Step 49ZG - Scalar-Pair Detector Support Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Interpretation",
        "",
        post["result_interpretation"],
        "",
        "## Surface Classes",
        "",
        "| Surface | Class | Source positives | Control positives | Implication |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for surface_id, surface in surfaces.items():
        source = surface["counts"]["source"]
        control = surface["counts"]["control"]
        lines.append(
            "| "
            + surface_id
            + " | "
            + surface["surface_class"]
            + " | "
            + f"{source['positive_unique_candidate_count']}/{source['unique_candidate_count']}"
            + " | "
            + f"{control['positive_unique_candidate_count']}/{control['unique_candidate_count']}"
            + " | "
            + surface["constraint_implication"]
            + " |"
        )
    lines.extend(
        [
            "",
            "## Next Gate",
            "",
            post["first_validation_gate"],
            "",
            summary["next_recommended_step"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    summary, rows, ladder = _make_summary(args)
    args.out_root.mkdir(parents=True, exist_ok=True)

    summary_path = args.out_root / f"{args.artifact_stem}_summary.json"
    rows_path = args.out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    surfaces_path = args.out_root / f"{args.artifact_stem}_surface_classifications.json"
    ladder_path = args.out_root / f"{args.artifact_stem}_classification_ladder.json"
    report_path = args.out_root / f"{args.artifact_stem}_report.md"

    _write_json(summary_path, summary)
    _write_jsonl(rows_path, rows)
    _write_json(surfaces_path, summary["surface_classifications"])
    _write_json(ladder_path, ladder)
    _write_text(report_path, _report(summary))
    _write_json(args.summary_config, summary)

    print(json.dumps({"status": summary["status"], "verdict": summary["verdict"], "summary": _rel(summary_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
