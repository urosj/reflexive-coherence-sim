#!/usr/bin/env python3
"""P30 Step 49ZC: dual boundary complementarity classifier."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SOURCE_49ZA_ROOT = ROOT / "outputs/p30/step49za-pair-relation-loss-boundary-classifier-v1"
SOURCE_49ZA_ROWS = SOURCE_49ZA_ROOT / "p30_step49za_pair_relation_loss_boundary_classifier_classified_rows.jsonl"
SOURCE_49Z_ROOT = ROOT / "outputs/p30/step49z-scar-class-split-classifier-v1"
SOURCE_49Z_ROWS = SOURCE_49Z_ROOT / "p30_step49z_scar_class_split_classifier_classified_rows.jsonl"
SOURCE_49ZB_ROOT = ROOT / "outputs/p30/step49zb-checkpoint-no-feedback-pair-audit-v1"
SOURCE_49ZB_SUMMARY = SOURCE_49ZB_ROOT / "p30_step49zb_checkpoint_no_feedback_pair_audit_summary.json"
SOURCE_49ZB_ROWS = SOURCE_49ZB_ROOT / "p30_step49zb_checkpoint_no_feedback_pair_audit_classified_rows.jsonl"
SOURCE_LADDER = SOURCE_49ZB_ROOT / "p30_step49zb_classification_ladder_v46.json"

OUT_ROOT = ROOT / "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zc_dual_boundary_complementarity_classifier_summary_v1.json"


INTRO = """\
Step 49ZC follows from 49ZB and keeps both open questions in the same analysis.

49ZB produced two complementary observations:

  C-restart/readback side:
    source-pair rows have a source-specific scalar C pair proxy in the exported
    checkpoint, but the immediate staged C-restart readback presents early
    polarity without a pair-readable relation.

  split-feedback side:
    source-pair rows and controls both show broad no-feedback endpoint vector
    pair proxies, but split-feedback readback maps the source-pair branch to a
    resolved single-bipolar scar and controls to unresolved scars.

These are not alternatives. The point is not to choose whether the boundary is
"C restart" or "split feedback". The observations describe two different
operator surfaces in the staged chain. Step 49ZC classifies them together:

  what happens when checkpoint-local scalar pair structure is read back as a
  staged C restart object?

  what happens when endpoint pair proxies are passed through split-feedback
  coupling/readback?

This is still observation-first classification. It uses existing artifacts only,
runs no CUDA, and does not change simulation-v22-cuda.py.
"""


CLASSES = [
    {
        "class_id": "step49zc_dual_boundary_complementarity_classifier",
        "definition": "Classifies C-restart/readback and split-feedback boundaries together after 49ZB.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZC",
    },
    {
        "class_id": "step49zc_checkpoint_scalar_pair_proxy_to_early_polarity_without_pair_readback",
        "definition": "Source rows retain scalar C pair proxy in checkpoint but C-restart readback lacks pair-readable relation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZC",
    },
    {
        "class_id": "step49zc_no_feedback_pair_proxy_to_split_feedback_single_bipolar_scar",
        "definition": "Source rows show no-feedback endpoint pair proxy but split-feedback readback resolves non-pair single-bipolar scar.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZC",
    },
    {
        "class_id": "step49zc_vector_pair_proxy_control_competitive_not_identity_carrier",
        "definition": "Vector pair proxies appear in controls and therefore cannot identify source-pair lineage by themselves.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZC",
    },
    {
        "class_id": "step49zc_dual_boundary_reinterpretation_not_pair_preservation",
        "definition": "The staged chain contains pair-like proxies but reinterprets them across readback and feedback boundaries instead of preserving pair relation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZC",
    },
    {
        "class_id": "step49zc_no_recurrent_polarity_generation_claim",
        "definition": "49ZC is a boundary classifier and does not promote recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZC",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZC dual boundary complementarity classifier.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49za-rows", type=Path, default=SOURCE_49ZA_ROWS)
    parser.add_argument("--source-49z-rows", type=Path, default=SOURCE_49Z_ROWS)
    parser.add_argument("--source-49zb-summary", type=Path, default=SOURCE_49ZB_SUMMARY)
    parser.add_argument("--source-49zb-rows", type=Path, default=SOURCE_49ZB_ROWS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zc_dual_boundary_complementarity_classifier")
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


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if out == out else default


def _safe_median(values: list[float]) -> float | None:
    return float(median(values)) if values else None


def _nested_get(payload: dict[str, Any], path: list[str], default: Any = None) -> Any:
    cur: Any = payload
    for key in path:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur


def _transform_class_for_row(row: dict[str, Any]) -> tuple[str, str, str]:
    source_pair = bool(row["source_pair_relation_observed"])
    checkpoint_scalar = bool(row["checkpoint_scalar_pair_proxy"])
    c_restart_pair = bool(row["c_restart_pair_relation_readable_proxy"])
    c_restart_early = bool(row["c_restart_readable_early_polarity"])
    endpoint_pair = bool(row["no_feedback_endpoint_pair_proxy"])
    split_pair = bool(row["split_feedback_pair_relation_observed"])
    split_single = bool(row["split_feedback_single_bipolar_observed"])
    split_class = str(row.get("split_feedback_observed_post_split_class") or "")

    if source_pair and checkpoint_scalar and not c_restart_pair and c_restart_early:
        readback_class = "source_checkpoint_scalar_pair_proxy_to_early_polarity_without_pair_readback"
    elif source_pair and checkpoint_scalar and c_restart_pair:
        readback_class = "source_checkpoint_scalar_pair_proxy_pair_readable_after_c_restart"
    elif source_pair and not checkpoint_scalar and c_restart_early:
        readback_class = "source_no_scalar_pair_proxy_but_early_polarity_after_c_restart"
    elif (not source_pair) and (not checkpoint_scalar) and c_restart_early:
        readback_class = "control_early_polarity_without_checkpoint_scalar_pair_proxy"
    else:
        readback_class = "mixed_or_unresolved_c_restart_readback_boundary"

    if source_pair and endpoint_pair and (not split_pair) and split_single:
        feedback_class = "source_no_feedback_pair_proxy_to_resolved_single_bipolar_scar"
    elif source_pair and endpoint_pair and split_pair:
        feedback_class = "source_no_feedback_pair_proxy_to_pair_readable_split_feedback"
    elif (not source_pair) and endpoint_pair and (not split_pair) and split_class == "unresolved_polarity_scar":
        feedback_class = "control_endpoint_vector_pair_proxy_to_unresolved_scar"
    elif (not source_pair) and (not endpoint_pair) and split_class == "unresolved_polarity_scar":
        feedback_class = "control_no_endpoint_pair_proxy_to_unresolved_scar"
    else:
        feedback_class = "mixed_or_unresolved_split_feedback_boundary"

    if (
        readback_class == "source_checkpoint_scalar_pair_proxy_to_early_polarity_without_pair_readback"
        and feedback_class == "source_no_feedback_pair_proxy_to_resolved_single_bipolar_scar"
    ):
        combined_class = "source_dual_boundary_pair_proxy_reinterpreted_not_preserved"
    elif (
        readback_class == "control_early_polarity_without_checkpoint_scalar_pair_proxy"
        and feedback_class == "control_endpoint_vector_pair_proxy_to_unresolved_scar"
    ):
        combined_class = "control_dual_boundary_vector_proxy_non_specific_unresolved"
    else:
        combined_class = "mixed_dual_boundary_transform"

    return readback_class, feedback_class, combined_class


def _classify_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    za_by_id = {str(row["candidate_id"]): row for row in _load_jsonl(args.source_49za_rows)}
    z_by_id = {str(row["candidate_id"]): row for row in _load_jsonl(args.source_49z_rows)}
    zb_rows = _load_jsonl(args.source_49zb_rows)

    out_rows: list[dict[str, Any]] = []
    for zb in zb_rows:
        candidate_id = str(zb["candidate_id"])
        za = za_by_id.get(candidate_id, {})
        z = z_by_id.get(candidate_id, {})
        c_stage = _nested_get(za, ["stages", "candidate_time_c_restart_49x"], {})
        split_stage = _nested_get(za, ["stages", "split_feedback_readback_49y_49z"], {})
        checkpoint_scalar = zb.get("checkpoint_local_c_scalar") or {}
        checkpoint_grad = zb.get("checkpoint_local_grad_c") or {}
        endpoint_j = zb.get("no_feedback_endpoint_raw_j") or {}
        endpoint_c = zb.get("no_feedback_endpoint_c_scalar") or {}
        z_pair_metrics = z.get("pair_metrics") or {}

        row = {
            "candidate_id": candidate_id,
            "selection_role": zb.get("selection_role"),
            "load_id": zb.get("load_id"),
            "seed": zb.get("seed"),
            "source_feedback_row_id": zb.get("source_feedback_row_id"),
            "source_pair_relation_observed": bool(zb.get("source_pair_relation_observed")),
            "source_pair_metrics": zb.get("source_pair_metrics"),
            "checkpoint_scalar_pair_proxy": bool(checkpoint_scalar.get("pair_proxy")),
            "checkpoint_scalar_component_count": int(checkpoint_scalar.get("component_count") or 0),
            "checkpoint_scalar_component_spread_px": _finite(checkpoint_scalar.get("component_spread_px")),
            "checkpoint_grad_pair_proxy": bool(checkpoint_grad.get("local_pair_multiplicity")),
            "checkpoint_grad_pair_count_max": int(checkpoint_grad.get("local_pair_count_max") or 0),
            "c_restart_readable_early_polarity": bool(c_stage.get("readable_early_polarity")),
            "c_restart_pair_relation_readable_proxy": bool(za.get("c_restart_pair_relation_readable_proxy")),
            "c_restart_early_class": za.get("early_c_restart_class") or c_stage.get("early_c_restart_class"),
            "c_restart_principal_lobe_separation_px": _finite(c_stage.get("principal_lobe_separation_px")),
            "c_restart_divergence_lobe_separation_px": _finite(c_stage.get("divergence_lobe_separation_px")),
            "c_restart_selector_score": _finite(c_stage.get("selector_score")),
            "no_feedback_endpoint_pair_proxy": bool(zb.get("no_feedback_endpoint_pair_proxy_observed")),
            "no_feedback_endpoint_raw_j_pair_proxy": bool(endpoint_j.get("local_pair_multiplicity")),
            "no_feedback_endpoint_j_pair_count_max": int(endpoint_j.get("local_pair_count_max") or 0),
            "no_feedback_endpoint_j_pair_center_spread_px": _finite(endpoint_j.get("local_pair_center_spread_max")),
            "no_feedback_endpoint_c_pair_proxy": bool(endpoint_c.get("pair_proxy")),
            "no_feedback_endpoint_c_component_count": int(endpoint_c.get("component_count") or 0),
            "no_feedback_endpoint_c_component_spread_px": _finite(endpoint_c.get("component_spread_px")),
            "split_feedback_pair_relation_observed": bool(zb.get("split_feedback_pair_relation_observed")),
            "split_feedback_single_bipolar_observed": bool(zb.get("split_feedback_single_bipolar_observed")),
            "split_feedback_observed_post_split_class": z.get("observed_post_split_class")
            or split_stage.get("observed_class"),
            "split_feedback_scar_transform_class": z.get("scar_transform_class")
            or split_stage.get("scar_transform_class"),
            "split_feedback_component_count_max": int(z_pair_metrics.get("component_count_max") or 0),
            "split_feedback_local_pair_count_max": int(z_pair_metrics.get("local_pair_count_max") or 0),
            "split_feedback_peak_delta_magnitude_max": _finite(z_pair_metrics.get("peak_delta_magnitude_max")),
        }
        readback_class, feedback_class, combined_class = _transform_class_for_row(row)
        row["c_restart_readback_transform_class"] = readback_class
        row["split_feedback_transform_class"] = feedback_class
        row["dual_boundary_transform_class"] = combined_class
        out_rows.append(row)

    source_rows = [row for row in out_rows if bool(row["source_pair_relation_observed"])]
    control_rows = [row for row in out_rows if not bool(row["source_pair_relation_observed"])]

    aggregate = {
        "row_count": len(out_rows),
        "source_pair_rows": len(source_rows),
        "control_rows": len(control_rows),
        "dual_boundary_transform_class_counts": dict(
            sorted(Counter(str(row["dual_boundary_transform_class"]) for row in out_rows).items())
        ),
        "source_dual_boundary_transform_class_counts": dict(
            sorted(Counter(str(row["dual_boundary_transform_class"]) for row in source_rows).items())
        ),
        "control_dual_boundary_transform_class_counts": dict(
            sorted(Counter(str(row["dual_boundary_transform_class"]) for row in control_rows).items())
        ),
        "c_restart_readback_transform_class_counts": dict(
            sorted(Counter(str(row["c_restart_readback_transform_class"]) for row in out_rows).items())
        ),
        "split_feedback_transform_class_counts": dict(
            sorted(Counter(str(row["split_feedback_transform_class"]) for row in out_rows).items())
        ),
        "source_checkpoint_scalar_pair_proxy_rows": sum(
            1 for row in source_rows if bool(row["checkpoint_scalar_pair_proxy"])
        ),
        "control_checkpoint_scalar_pair_proxy_rows": sum(
            1 for row in control_rows if bool(row["checkpoint_scalar_pair_proxy"])
        ),
        "source_checkpoint_grad_pair_proxy_rows": sum(
            1 for row in source_rows if bool(row["checkpoint_grad_pair_proxy"])
        ),
        "control_checkpoint_grad_pair_proxy_rows": sum(
            1 for row in control_rows if bool(row["checkpoint_grad_pair_proxy"])
        ),
        "source_c_restart_early_polarity_rows": sum(
            1 for row in source_rows if bool(row["c_restart_readable_early_polarity"])
        ),
        "source_c_restart_pair_readable_rows": sum(
            1 for row in source_rows if bool(row["c_restart_pair_relation_readable_proxy"])
        ),
        "control_c_restart_early_polarity_rows": sum(
            1 for row in control_rows if bool(row["c_restart_readable_early_polarity"])
        ),
        "source_no_feedback_endpoint_pair_proxy_rows": sum(
            1 for row in source_rows if bool(row["no_feedback_endpoint_pair_proxy"])
        ),
        "control_no_feedback_endpoint_pair_proxy_rows": sum(
            1 for row in control_rows if bool(row["no_feedback_endpoint_pair_proxy"])
        ),
        "source_no_feedback_endpoint_raw_j_pair_proxy_rows": sum(
            1 for row in source_rows if bool(row["no_feedback_endpoint_raw_j_pair_proxy"])
        ),
        "control_no_feedback_endpoint_raw_j_pair_proxy_rows": sum(
            1 for row in control_rows if bool(row["no_feedback_endpoint_raw_j_pair_proxy"])
        ),
        "source_no_feedback_endpoint_c_pair_proxy_rows": sum(
            1 for row in source_rows if bool(row["no_feedback_endpoint_c_pair_proxy"])
        ),
        "control_no_feedback_endpoint_c_pair_proxy_rows": sum(
            1 for row in control_rows if bool(row["no_feedback_endpoint_c_pair_proxy"])
        ),
        "source_split_feedback_pair_relation_rows": sum(
            1 for row in source_rows if bool(row["split_feedback_pair_relation_observed"])
        ),
        "source_split_feedback_single_bipolar_rows": sum(
            1 for row in source_rows if bool(row["split_feedback_single_bipolar_observed"])
        ),
        "control_split_feedback_single_bipolar_rows": sum(
            1 for row in control_rows if bool(row["split_feedback_single_bipolar_observed"])
        ),
        "source_checkpoint_scalar_component_spread_median_px": _safe_median(
            [float(row["checkpoint_scalar_component_spread_px"]) for row in source_rows]
        ),
        "source_c_restart_principal_lobe_separation_median_px": _safe_median(
            [float(row["c_restart_principal_lobe_separation_px"]) for row in source_rows]
        ),
        "source_no_feedback_j_pair_center_spread_median_px": _safe_median(
            [float(row["no_feedback_endpoint_j_pair_center_spread_px"]) for row in source_rows]
        ),
        "source_split_feedback_component_count_median": _safe_median(
            [float(row["split_feedback_component_count_max"]) for row in source_rows]
        ),
        "source_split_feedback_peak_delta_median": _safe_median(
            [float(row["split_feedback_peak_delta_magnitude_max"]) for row in source_rows]
        ),
    }
    return out_rows, aggregate


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    source_rows = int(aggregate.get("source_pair_rows") or 0)
    control_rows = int(aggregate.get("control_rows") or 0)
    source_scalar = int(aggregate.get("source_checkpoint_scalar_pair_proxy_rows") or 0)
    control_scalar = int(aggregate.get("control_checkpoint_scalar_pair_proxy_rows") or 0)
    source_c_early = int(aggregate.get("source_c_restart_early_polarity_rows") or 0)
    source_c_pair = int(aggregate.get("source_c_restart_pair_readable_rows") or 0)
    source_endpoint = int(aggregate.get("source_no_feedback_endpoint_pair_proxy_rows") or 0)
    control_endpoint = int(aggregate.get("control_no_feedback_endpoint_pair_proxy_rows") or 0)
    source_split_pair = int(aggregate.get("source_split_feedback_pair_relation_rows") or 0)
    source_split_single = int(aggregate.get("source_split_feedback_single_bipolar_rows") or 0)
    control_split_single = int(aggregate.get("control_split_feedback_single_bipolar_rows") or 0)
    control_grad = int(aggregate.get("control_checkpoint_grad_pair_proxy_rows") or 0)
    control_raw_j = int(aggregate.get("control_no_feedback_endpoint_raw_j_pair_proxy_rows") or 0)

    readback_class = (
        "checkpoint_scalar_pair_proxy_reinterpreted_at_c_restart_readback"
        if source_rows
        and source_scalar == source_rows
        and control_scalar == 0
        and source_c_early == source_rows
        and source_c_pair == 0
        else "c_restart_readback_boundary_mixed"
    )
    feedback_class = (
        "no_feedback_pair_proxy_reinterpreted_by_split_feedback_as_single_bipolar_scar"
        if source_rows
        and source_endpoint == source_rows
        and source_split_pair == 0
        and source_split_single == source_rows
        else "split_feedback_boundary_mixed"
    )
    specificity_class = (
        "scalar_checkpoint_and_scar_resolution_source_specific_vector_proxies_control_competitive"
        if source_rows
        and control_rows
        and source_scalar == source_rows
        and control_scalar == 0
        and source_split_single == source_rows
        and control_split_single == 0
        and (control_grad or control_raw_j or control_endpoint)
        else "dual_boundary_specificity_mixed"
    )
    combined_class = (
        "complementary_dual_boundary_reinterpretation_observed"
        if readback_class == "checkpoint_scalar_pair_proxy_reinterpreted_at_c_restart_readback"
        and feedback_class == "no_feedback_pair_proxy_reinterpreted_by_split_feedback_as_single_bipolar_scar"
        else "dual_boundary_observation_mixed"
    )
    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "c_restart_readback_boundary": {
            "class": readback_class,
            "source_pair_rows": source_rows,
            "source_checkpoint_scalar_pair_proxy_rows": source_scalar,
            "control_checkpoint_scalar_pair_proxy_rows": control_scalar,
            "source_c_restart_early_polarity_rows": source_c_early,
            "source_c_restart_pair_readable_rows": source_c_pair,
        },
        "split_feedback_boundary": {
            "class": feedback_class,
            "source_pair_rows": source_rows,
            "source_no_feedback_endpoint_pair_proxy_rows": source_endpoint,
            "control_no_feedback_endpoint_pair_proxy_rows": control_endpoint,
            "source_split_feedback_pair_relation_rows": source_split_pair,
            "source_split_feedback_single_bipolar_rows": source_split_single,
            "control_split_feedback_single_bipolar_rows": control_split_single,
        },
        "proxy_specificity": {
            "class": specificity_class,
            "checkpoint_grad_control_rows": control_grad,
            "endpoint_raw_j_control_rows": control_raw_j,
            "endpoint_pair_proxy_control_rows": control_endpoint,
        },
        "combined_boundary": {
            "class": combined_class,
            "readback_and_feedback_are_complementary": True,
        },
        "claim_boundary": {
            "class": "dual_boundary_reinterpretation_not_recurrent_polarity_generation",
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
    out["schema_name"] = "P30Step49ZCDualBoundaryComplementarityLadderV47"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zc_dual_boundary_complementarity_classifier"
    out["classes"] = classes
    out["step49zc_ladder"] = [
        "source_pair_relation_observed",
        "checkpoint_scalar_pair_proxy",
        "c_restart_readback_early_polarity_without_pair_relation",
        "no_feedback_endpoint_pair_proxy",
        "split_feedback_single_bipolar_scar",
        "dual_boundary_reinterpretation_not_pair_preservation",
        "future_operator_coupling_redesign",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    rows, aggregate = _classify_rows(args)
    source_49zb = _load_json(args.source_49zb_summary)
    post = _post_result_classification(aggregate)
    combined = post["combined_boundary"]["class"]
    readback = post["c_restart_readback_boundary"]["class"]
    feedback = post["split_feedback_boundary"]["class"]
    specificity = post["proxy_specificity"]["class"]
    verdict = f"step49zc_{combined}_{readback}_and_{feedback}_{specificity}_non_promoting"
    source_rows = int(aggregate["source_pair_rows"])
    interpretation = (
        "49ZC keeps the two 49ZB questions together and classifies a complementary dual-boundary transform. "
        f"{source_rows} source rows carried the 49R pair relation. "
        f"{aggregate['source_checkpoint_scalar_pair_proxy_rows']} / {source_rows} had source-specific scalar C pair proxies "
        f"in the exported checkpoint, while {aggregate['source_c_restart_pair_readable_rows']} / {source_rows} were pair-readable "
        "after immediate C-restart readback; both were read instead as early-polarity rows. "
        "That means checkpoint storage is not empty of pair-like scalar structure, but staged readback does not preserve the "
        "operational pair relation. "
        f"{aggregate['source_no_feedback_endpoint_pair_proxy_rows']} / {source_rows} source rows also had no-feedback endpoint "
        "pair proxies, but broad vector proxies are control-competitive. "
        f"Under split-feedback readback, {aggregate['source_split_feedback_pair_relation_rows']} / {source_rows} recovered "
        f"pair-like geometry and {aggregate['source_split_feedback_single_bipolar_rows']} / {source_rows} resolved as "
        "single-bipolar scars. "
        "The two observations are complementary: C-restart/readback reinterprets checkpoint scalar pair structure as early "
        "polarity without pair relation, and split-feedback coupling/readback reinterprets endpoint pair proxies as scar "
        "resolution rather than pair preservation or multiplication."
    )
    summary = {
        "schema_name": "P30Step49ZCDualBoundaryComplementarityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_dual_boundary_complementarity",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_steps": ["49ZA", "49Z", "49ZB"],
        },
        "sources": {
            "source_49za_rows": _rel(args.source_49za_rows),
            "source_49z_rows": _rel(args.source_49z_rows),
            "source_49zb_summary": _rel(args.source_49zb_summary),
            "source_49zb_rows": _rel(args.source_49zb_rows),
        },
        "source_49zb_verdict": source_49zb.get("verdict"),
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "combined_boundary_class": combined,
            "c_restart_readback_class": readback,
            "split_feedback_class": feedback,
            "proxy_specificity_class": specificity,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; classification-only dual-boundary audit. The observed pair-like proxies are not "
                "operational pair preservation, identity, abundance, native recurrent execution, or recurrent polarity "
                "generation. No CUDA and no v22 modification."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "checkpoint_c_proxy_not_delta_j_identity": True,
            "vector_proxies_control_competitive": True,
            "no_native_recurrent_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "Keep readback and feedback coupled in the next design instrument. If the goal is pair preservation, audit or "
            "redesign the C-restart readback channel that turns scalar C pair structure into early polarity. If the goal is "
            "meaningful split consequence, audit or redesign split-feedback coupling so it acts on the scalar pair object "
            "rather than broad vector proxies. Do not choose one boundary as the whole answer; treat them as paired operator "
            "surfaces."
        ),
    }
    return summary, _build_ladder(_load_json(args.source_ladder)), rows


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49ZC - Dual Boundary Complementarity Classifier",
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
    manifest["latest_p30_extension_step"] = "49ZC"
    manifest["latest_p30_extension_result"] = {
        "step": "49ZC",
        "name": "Dual Boundary Complementarity Classifier",
        "runner": "experiments/scripts/p30_run_step49zc_dual_boundary_complementarity_classifier.py",
        "output_root": "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1/",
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
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49zc"
    manifest["next_recommended_experiment_shape"] = (
        "paired C-restart readback and split-feedback coupling instrument"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder, classified_rows = _make_summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49zc_classification_ladder_v47.json", ladder)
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
