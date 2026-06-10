#!/usr/bin/env python3
"""P30 Step 49ZI: classify scalar-pair detector predicates and support ROI candidates."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from statistics import median
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SOURCE_49ZC_ROOT = ROOT / "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1"
SOURCE_49ZC_ROWS = SOURCE_49ZC_ROOT / "p30_step49zc_dual_boundary_complementarity_classifier_classified_rows.jsonl"

SOURCE_49ZG_ROOT = ROOT / "outputs/p30/step49zg-scalar-pair-detector-support-classifier-v1"
SOURCE_49ZG_SUMMARY = SOURCE_49ZG_ROOT / "p30_step49zg_scalar_pair_detector_support_classifier_summary.json"

SOURCE_49ZH_ROOT = ROOT / "outputs/p30/step49zh-checkpoint-c0-constrained-detector-validation-v1"
SOURCE_49ZH_SUMMARY = SOURCE_49ZH_ROOT / "p30_step49zh_checkpoint_c0_constrained_detector_validation_summary.json"
SOURCE_49ZH_MANIFEST = SOURCE_49ZH_ROOT / "p30_step49zh_checkpoint_c0_constrained_detector_validation_manifest.json"
SOURCE_49ZH_AUDITS = SOURCE_49ZH_ROOT / "p30_step49zh_checkpoint_c0_constrained_detector_validation_row_audits.jsonl"
SOURCE_49ZH_LADDER = SOURCE_49ZH_ROOT / "p30_step49zh_checkpoint_c0_constrained_detector_validation_classification_ladder.json"

OUT_ROOT = ROOT / "outputs/p30/step49zi-detector-predicate-roi-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zi_detector_predicate_roi_classifier_summary_v1.json"


INTRO = """\
Step 49ZI follows from 49ZH and stays classification-only.

49ZG showed that the surface question was not enough:

  checkpoint-local scalar C pair proxy was source-specific in 49ZC;
  endpoint/live full-field scalar-pair detection was control-competitive.

49ZH then tested the simplest existing v23 surface constraint:

  source_surface = checkpoint_C0
  anchor_surface = checkpoint_C0

That did not pass the first gate. The detector still selected 2 / 2 source rows
and 2 / 2 premature controls. The reason is now sharper: the runtime detector
predicate is full-field high-C component-pair detection. On the controls, that
predicate finds a crowded scalar component ecology.

49ZI therefore classifies detector predicates and support-ROI candidates over
the existing 49ZH checkpoint_C0 fields. It asks:

  Which observed predicate separates source rows from premature controls?
  Is the separating predicate already expressible by v23 policy knobs?
  Which candidates require a new detector predicate or support ROI?

No CUDA is run and neither v22 nor v23 is modified.
"""


CLASSES = [
    {
        "class_id": "step49zi_detector_predicate_roi_classifier",
        "definition": "Classifies detector predicate and support ROI candidates after 49ZH.",
        "introduced_by": "P30 Step 49ZI",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zi_current_full_field_detector_control_competitive",
        "definition": "The current checkpoint_C0 full-field high-C pair detector remains control-competitive.",
        "introduced_by": "P30 Step 49ZI",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zi_min_component_pixels_gap_candidate",
        "definition": "An observed min-component-pixels gap retains source detections and rejects controls in offline replay.",
        "introduced_by": "P30 Step 49ZI",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zi_crowding_rejection_candidate_requires_policy_or_runtime_validation",
        "definition": "Crowding/eligible-count rejection separates rows offline but requires validation before becoming a detector rule.",
        "introduced_by": "P30 Step 49ZI",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zi_proxy_aligned_roi_candidate_not_implemented",
        "definition": "A source/packet/neck-local ROI aligned with the 49ZC proxy is a conceptual candidate, not yet a runtime rule.",
        "introduced_by": "P30 Step 49ZI",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zi_no_recurrent_polarity_generation_claim",
        "definition": "49ZI is a predicate classifier and does not promote recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZI",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZI detector predicate/support ROI classifier.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zg-summary", type=Path, default=SOURCE_49ZG_SUMMARY)
    parser.add_argument("--source-49zh-summary", type=Path, default=SOURCE_49ZH_SUMMARY)
    parser.add_argument("--source-49zh-manifest", type=Path, default=SOURCE_49ZH_MANIFEST)
    parser.add_argument("--source-49zh-audits", type=Path, default=SOURCE_49ZH_AUDITS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZH_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zi_detector_predicate_roi_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--threshold-quantile", type=float, default=0.985)
    parser.add_argument("--min-separation-px", type=float, default=4.0)
    parser.add_argument("--max-separation-px", type=float, default=180.0)
    parser.add_argument("--max-components-considered", type=int, default=16)
    parser.add_argument("--component-connectivity", choices=["4", "8"], default="8")
    parser.add_argument("--candidate-min-pixels", nargs="*", type=int, default=[12, 96, 192, 384, 512, 640, 768, 896, 1000, 1200])
    parser.add_argument("--candidate-max-components", nargs="*", type=int, default=[2, 3, 4, 5, 6, 8, 10, 16])
    parser.add_argument("--candidate-min-separations", nargs="*", type=float, default=[4.0, 120.0, 130.0, 135.0, 138.0, 140.0, 142.0, 145.0, 148.0, 150.0])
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


def _safe_median(values: list[float]) -> float | None:
    return float(median(values)) if values else None


def _role(row: dict[str, Any]) -> str:
    return "source" if str(row.get("h6_role") or "").startswith("source") else "control"


def _short(candidate_id: str) -> str:
    return candidate_id[-12:] if len(candidate_id) >= 12 else candidate_id


def _arg_value(cmd: list[str], flag: str) -> str:
    if flag not in cmd:
        return ""
    idx = cmd.index(flag)
    return str(cmd[idx + 1]) if idx + 1 < len(cmd) else ""


def _neighbors(connectivity: str) -> tuple[tuple[int, int], ...]:
    base = ((1, 0), (-1, 0), (0, 1), (0, -1))
    if connectivity == "4":
        return base
    return base + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def _component_records(
    arr: np.ndarray,
    *,
    threshold_quantile: float,
    connectivity: str,
) -> tuple[list[dict[str, Any]], float]:
    finite = np.isfinite(arr)
    values = arr[finite]
    if values.size == 0:
        return [], float("nan")
    threshold = float(np.quantile(values, float(threshold_quantile)))
    mask = finite & (arr >= threshold)
    height, width = mask.shape
    seen = np.zeros(mask.shape, dtype=bool)
    neighbors = _neighbors(connectivity)
    records: list[dict[str, Any]] = []
    for sx_raw, sy_raw in np.argwhere(mask):
        sx, sy = int(sx_raw), int(sy_raw)
        if seen[sx, sy] or not mask[sx, sy]:
            continue
        stack = [(sx, sy)]
        seen[sx, sy] = True
        pixels: list[tuple[int, int]] = []
        while stack:
            px, py = stack.pop()
            pixels.append((px, py))
            for dx_i, dy_i in neighbors:
                qx, qy = px + dx_i, py + dy_i
                if 0 <= qx < height and 0 <= qy < width and not seen[qx, qy] and mask[qx, qy]:
                    seen[qx, qy] = True
                    stack.append((qx, qy))

        coords = np.asarray(pixels, dtype=np.float64)
        comp_values = arr[coords[:, 0].astype(np.int64), coords[:, 1].astype(np.int64)]
        weights = np.maximum(comp_values - threshold, 0.0) + 1e-9
        weight_sum = float(np.sum(weights))
        cx = float(np.sum(coords[:, 0] * weights) / weight_sum)
        cy = float(np.sum(coords[:, 1] * weights) / weight_sum)
        contrast_mass = float(np.sum(np.maximum(comp_values - threshold, 0.0)))
        mass = float(np.sum(np.maximum(comp_values, 0.0)))
        records.append(
            {
                "component_id": int(len(records)),
                "pixel_count": int(len(pixels)),
                "centroid_x": cx,
                "centroid_y": cy,
                "contrast_mass": contrast_mass,
                "mass": mass,
                "peak": float(np.max(comp_values)),
            }
        )
    records.sort(
        key=lambda item: (
            float(item.get("contrast_mass") or 0.0),
            float(item.get("mass") or 0.0),
            int(item.get("pixel_count") or 0),
        ),
        reverse=True,
    )
    for rank, record in enumerate(records):
        record["component_rank"] = rank
    return records, threshold


def _detect_from_components(
    components: list[dict[str, Any]],
    *,
    min_component_pixels: int,
    max_components_considered: int,
    min_separation_px: float,
    max_separation_px: float,
) -> dict[str, Any]:
    eligible = [item for item in components if int(item["pixel_count"]) >= int(min_component_pixels)]
    eligible = eligible[: int(max_components_considered)]
    best_pair: dict[str, Any] | None = None
    best_score = -1.0
    for idx, a in enumerate(eligible):
        for b in eligible[idx + 1 :]:
            sep = float(math.hypot(float(a["centroid_x"]) - float(b["centroid_x"]), float(a["centroid_y"]) - float(b["centroid_y"])))
            if sep < float(min_separation_px) or sep > float(max_separation_px):
                continue
            mass_a = float(a.get("contrast_mass") or a.get("mass") or 0.0)
            mass_b = float(b.get("contrast_mass") or b.get("mass") or 0.0)
            balance = min(mass_a, mass_b) / (max(mass_a, mass_b) + 1e-9)
            score = (mass_a + mass_b) * (0.5 + 0.5 * balance)
            if score > best_score:
                best_score = score
                best_pair = {
                    "component_a_rank": int(a["component_rank"]),
                    "component_b_rank": int(b["component_rank"]),
                    "component_a_pixels": int(a["pixel_count"]),
                    "component_b_pixels": int(b["pixel_count"]),
                    "separation_px": sep,
                    "balance": float(balance),
                    "score": float(score),
                }
    return {
        "detected": best_pair is not None,
        "eligible_component_count": len(eligible),
        "selected_pair": best_pair,
    }


def _load_detector_rows(args: argparse.Namespace) -> list[dict[str, Any]]:
    manifest = _load_json(args.source_49zh_manifest)
    rows = []
    seen_candidates: set[str] = set()
    for run in manifest.get("runs", []):
        if str(run.get("mode")) != "scalar_pair_feedback":
            continue
        candidate_id = str(run["candidate_id"])
        if candidate_id in seen_candidates:
            continue
        seen_candidates.add(candidate_id)
        cmd = [str(item) for item in run.get("command") or []]
        init_field = _arg_value(cmd, "--init-field")
        init_key = _arg_value(cmd, "--init-field-key") or "C0"
        with np.load(_repo(init_field)) as npz:
            arr = np.asarray(npz[init_key], dtype=np.float64)
        components, threshold = _component_records(
            arr,
            threshold_quantile=float(args.threshold_quantile),
            connectivity=str(args.component_connectivity),
        )
        current = _detect_from_components(
            components,
            min_component_pixels=12,
            max_components_considered=int(args.max_components_considered),
            min_separation_px=float(args.min_separation_px),
            max_separation_px=float(args.max_separation_px),
        )
        pixel_counts = [int(item["pixel_count"]) for item in components]
        rows.append(
            {
                "candidate_id": candidate_id,
                "candidate_short_id": _short(candidate_id),
                "row_id": str(run.get("row_id") or ""),
                "h6_role": str(run.get("h6_role") or ""),
                "role": _role(run),
                "selection_role": str(run.get("selection_role") or ""),
                "seed": int(run.get("seed") or 0),
                "init_field": _rel(init_field),
                "init_field_key": init_key,
                "checkpoint_scalar_pair_proxy": bool(run.get("checkpoint_scalar_pair_proxy")),
                "source_pair_relation_observed": bool(run.get("source_pair_relation_observed")),
                "threshold_value": threshold,
                "component_count": len(components),
                "component_pixel_counts_top10": pixel_counts[:10],
                "component_pixel_count_max": max(pixel_counts) if pixel_counts else 0,
                "component_pixel_count_second": pixel_counts[1] if len(pixel_counts) > 1 else 0,
                "component_pixel_count_third": pixel_counts[2] if len(pixel_counts) > 2 else 0,
                "component_pixel_count_fourth": pixel_counts[3] if len(pixel_counts) > 3 else 0,
                "current_policy_detected": bool(current["detected"]),
                "current_policy_eligible_component_count": int(current["eligible_component_count"]),
                "current_policy_selected_pair": current["selected_pair"],
            }
        )
    return sorted(rows, key=lambda item: (item["role"], item["candidate_short_id"]))


def _candidate_counts(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    out = {}
    for role in ["source", "control"]:
        role_rows = [row for row in rows if row["role"] == role]
        positives = [row for row in role_rows if bool(row.get(key))]
        out[role] = {
            "row_count": len(role_rows),
            "positive_rows": len(positives),
            "positive_candidate_short_ids": [row["candidate_short_id"] for row in positives],
        }
    return out


def _surface_class(counts: dict[str, Any]) -> str:
    s_pos = int(counts["source"]["positive_rows"])
    s_total = int(counts["source"]["row_count"])
    c_pos = int(counts["control"]["positive_rows"])
    if s_total and s_pos == s_total and c_pos == 0:
        return "source_specific_candidate"
    if s_pos and c_pos:
        return "control_competitive"
    if not s_pos and c_pos:
        return "control_only"
    if not s_pos:
        return "lost_source"
    return "mixed"


def _evaluate_policy_variants(args: argparse.Namespace, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    # Reuse components from fields rather than telemetry. This classifies what
    # existing detector knobs would have done on the 49ZH checkpoint_C0 surface.
    component_cache: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        with np.load(_repo(row["init_field"])) as npz:
            arr = np.asarray(npz[row["init_field_key"]], dtype=np.float64)
        component_cache[row["candidate_id"]], _ = _component_records(
            arr,
            threshold_quantile=float(args.threshold_quantile),
            connectivity=str(args.component_connectivity),
        )

    variants: list[dict[str, Any]] = []

    def add_variant(name: str, *, min_pixels: int, max_components: int, min_sep: float, max_sep: float, expressible: str) -> None:
        evaluated = []
        for row in rows:
            detected = _detect_from_components(
                component_cache[row["candidate_id"]],
                min_component_pixels=min_pixels,
                max_components_considered=max_components,
                min_separation_px=min_sep,
                max_separation_px=max_sep,
            )
            evaluated.append(
                {
                    "candidate_id": row["candidate_id"],
                    "candidate_short_id": row["candidate_short_id"],
                    "role": row["role"],
                    "detected": bool(detected["detected"]),
                    "eligible_component_count": int(detected["eligible_component_count"]),
                    "selected_pair": detected["selected_pair"],
                }
            )
        counts = {}
        for role in ["source", "control"]:
            role_rows = [row for row in evaluated if row["role"] == role]
            positives = [row for row in role_rows if row["detected"]]
            counts[role] = {
                "row_count": len(role_rows),
                "positive_rows": len(positives),
                "positive_candidate_short_ids": [row["candidate_short_id"] for row in positives],
            }
        variants.append(
            {
                "variant_id": name,
                "policy": {
                    "threshold_quantile": float(args.threshold_quantile),
                    "min_component_pixels": int(min_pixels),
                    "max_components_considered": int(max_components),
                    "min_centroid_separation_px": float(min_sep),
                    "max_centroid_separation_px": float(max_sep),
                },
                "expressibility": expressible,
                "surface_class": _surface_class(counts),
                "counts": counts,
                "evaluated_rows": evaluated,
            }
        )

    add_variant(
        "current_checkpoint_c0_full_field_policy",
        min_pixels=12,
        max_components=int(args.max_components_considered),
        min_sep=float(args.min_separation_px),
        max_sep=float(args.max_separation_px),
        expressible="already_validated_by_49zh",
    )
    for min_pixels in sorted(set(int(x) for x in args.candidate_min_pixels)):
        add_variant(
            f"existing_knob_min_component_pixels_{min_pixels}",
            min_pixels=min_pixels,
            max_components=int(args.max_components_considered),
            min_sep=float(args.min_separation_px),
            max_sep=float(args.max_separation_px),
            expressible="existing_v23_policy_knob_no_code_change",
        )
    for max_components in sorted(set(int(x) for x in args.candidate_max_components)):
        add_variant(
            f"existing_knob_max_components_considered_{max_components}",
            min_pixels=12,
            max_components=max_components,
            min_sep=float(args.min_separation_px),
            max_sep=float(args.max_separation_px),
            expressible="existing_v23_policy_knob_no_code_change",
        )
    for min_sep in sorted(set(float(x) for x in args.candidate_min_separations)):
        add_variant(
            f"existing_knob_min_centroid_separation_{min_sep:g}",
            min_pixels=12,
            max_components=int(args.max_components_considered),
            min_sep=min_sep,
            max_sep=float(args.max_separation_px),
            expressible="existing_v23_policy_knob_no_code_change",
        )
    return variants


def _gap_analysis(rows: list[dict[str, Any]]) -> dict[str, Any]:
    source = [row for row in rows if row["role"] == "source"]
    control = [row for row in rows if row["role"] == "control"]
    out: dict[str, Any] = {}
    for key in [
        "component_count",
        "current_policy_eligible_component_count",
        "component_pixel_count_max",
        "component_pixel_count_second",
        "component_pixel_count_third",
        "component_pixel_count_fourth",
        "threshold_value",
    ]:
        s_vals = [float(row[key]) for row in source]
        c_vals = [float(row[key]) for row in control]
        source_max = max(s_vals) if s_vals else None
        source_min = min(s_vals) if s_vals else None
        control_max = max(c_vals) if c_vals else None
        control_min = min(c_vals) if c_vals else None
        out[key] = {
            "source_min": source_min,
            "source_median": _safe_median(s_vals),
            "source_max": source_max,
            "control_min": control_min,
            "control_median": _safe_median(c_vals),
            "control_max": control_max,
            "source_below_control_gap": bool(source_max is not None and control_min is not None and source_max < control_min),
            "source_above_control_gap": bool(source_min is not None and control_max is not None and source_min > control_max),
        }
    return out


def _build_ladder(source_ladder: Any) -> dict[str, Any]:
    if isinstance(source_ladder, list):
        out: dict[str, Any] = {"source_ladder_shape": "list", "source_classes": source_ladder}
        classes = list(source_ladder)
    elif isinstance(source_ladder, dict):
        out = dict(source_ladder)
        classes = list(out.get("classes") or out.get("classification_ladder") or [])
    else:
        out = {}
        classes = []
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZIDetectorPredicateROILadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zi_detector_predicate_roi_classifier"
    out["classes"] = classes
    out["step49zi_ladder"] = [
        "current_checkpoint_c0_full_field_detector_control_competitive",
        "observed_detector_metric_gap",
        "existing_policy_knob_candidate",
        "support_roi_or_predicate_runtime_validation",
        "post_gate_geometry_classification",
    ]
    return out


def _make_summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    source_49zg = _load_json(args.source_49zg_summary)
    source_49zh = _load_json(args.source_49zh_summary)
    source_49zc_rows = _load_jsonl(args.source_49zc_rows)
    rows = _load_detector_rows(args)
    variants = _evaluate_policy_variants(args, rows)
    gap = _gap_analysis(rows)

    current = next(item for item in variants if item["variant_id"] == "current_checkpoint_c0_full_field_policy")
    source_specific_variants = [item for item in variants if item["surface_class"] == "source_specific_candidate"]
    existing_knob_candidates = [
        item
        for item in source_specific_variants
        if item["expressibility"] == "existing_v23_policy_knob_no_code_change"
    ]
    min_pixel_candidates = [
        item
        for item in existing_knob_candidates
        if item["variant_id"].startswith("existing_knob_min_component_pixels_")
    ]
    selected_candidate = min(
        min_pixel_candidates,
        key=lambda item: int(item["policy"]["min_component_pixels"]),
    ) if min_pixel_candidates else (existing_knob_candidates[0] if existing_knob_candidates else None)

    source_proxy_rows = [
        row for row in source_49zc_rows if bool(row.get("source_pair_relation_observed")) and bool(row.get("checkpoint_scalar_pair_proxy"))
    ]
    control_proxy_rows = [
        row for row in source_49zc_rows if not bool(row.get("source_pair_relation_observed")) and bool(row.get("checkpoint_scalar_pair_proxy"))
    ]

    post = {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "current_detector_surface": {
            "class": current["surface_class"],
            "source_positive_rows": current["counts"]["source"]["positive_rows"],
            "control_positive_rows": current["counts"]["control"]["positive_rows"],
        },
        "checkpoint_proxy_reference": {
            "class": "checkpoint_scalar_pair_proxy_source_specific_reference",
            "source_positive_rows": len(source_proxy_rows),
            "control_positive_rows": len(control_proxy_rows),
        },
        "gap_candidates": gap,
        "existing_policy_knob_source_specific_candidate_count": len(existing_knob_candidates),
        "selected_next_validation_candidate": (
            {
                "variant_id": selected_candidate["variant_id"],
                "policy": selected_candidate["policy"],
                "expressibility": selected_candidate["expressibility"],
                "surface_class": selected_candidate["surface_class"],
            }
            if selected_candidate
            else None
        ),
        "candidate_class": (
            "existing_min_component_pixels_detector_gate_candidate"
            if selected_candidate and selected_candidate["variant_id"].startswith("existing_knob_min_component_pixels_")
            else "no_existing_policy_knob_candidate_identified"
        ),
        "recommended_next_step_class": (
            "small_v23_policy_only_validation_of_min_component_pixels_candidate"
            if selected_candidate
            else "detector_predicate_or_support_roi_runtime_change_required"
        ),
        "claim_boundary": {
            "classification_only": True,
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "simulator_v23_modified": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
    }

    selected_text = (
        f"The best existing no-code-change candidate is {selected_candidate['variant_id']}."
        if selected_candidate
        else "No existing policy-only candidate separates source and control rows."
    )
    interpretation = (
        "49ZI classifies the detector predicate rather than the detector surface. The current checkpoint_C0 full-field "
        f"predicate remains {current['surface_class']}. Offline replay over the 49ZH checkpoint_C0 fields finds "
        f"{len(existing_knob_candidates)} existing-policy source-specific candidate(s). {selected_text} "
        "This works in the classifier because the source rows have large coherent high-C components while the premature "
        "controls have many crowded smaller components. The candidate is not promoted: it is a small-N, post-49ZH "
        "predicate candidate that must be validated by a bounded v23 CUDA panel before geometry consequences are interpreted."
    )
    verdict = (
        "step49zi_detector_predicate_classifier_finds_min_component_pixels_policy_candidate_"
        "current_full_field_detector_control_competitive_non_promoting"
        if selected_candidate
        else "step49zi_detector_predicate_classifier_no_policy_candidate_non_promoting"
    )

    summary = {
        "schema_name": "P30Step49ZIDetectorPredicateROIClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZI",
        "status": "completed_classification_only_no_cuda",
        "phase_status": "completed_detector_predicate_roi_classification_non_promoting",
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "classification_only_offline_detector_replay",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "simulator_v23_modified": False,
            "source_steps": ["49ZC", "49ZG", "49ZH"],
        },
        "sources": {
            "source_49zc_rows": _rel(args.source_49zc_rows),
            "source_49zg_summary": _rel(args.source_49zg_summary),
            "source_49zh_summary": _rel(args.source_49zh_summary),
            "source_49zh_manifest": _rel(args.source_49zh_manifest),
            "source_49zh_audits": _rel(args.source_49zh_audits),
        },
        "source_verdicts": {
            "49zg": source_49zg.get("verdict"),
            "49zh": source_49zh.get("verdict"),
        },
        "detector_rows": rows,
        "candidate_variant_count": len(variants),
        "source_specific_variant_count": len(source_specific_variants),
        "existing_policy_knob_source_specific_candidate_count": len(existing_knob_candidates),
        "candidate_variants": variants,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_recommended_step": (
            "Run a small v23 policy-only validation of the selected min_component_pixels checkpoint_C0 candidate. "
            "The first gate remains source_detected_control_rejected_before_pair_multiplication. "
            "If that gate passes, only then classify the post-split geometry."
            if selected_candidate
            else "Design a new detector predicate/support ROI before another CUDA panel."
        ),
        "claim_boundary": post["claim_boundary"],
    }
    ladder = _build_ladder(_load_json(args.source_ladder) if _repo(args.source_ladder).exists() else {})
    return summary, rows, variants, ladder


def _report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    selected = post.get("selected_next_validation_candidate")
    lines = [
        "# P30 Step 49ZI - Detector Predicate / Support ROI Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Selected Candidate",
        "",
        "```json",
        json.dumps(selected, indent=2, sort_keys=True),
        "```",
        "",
        "## Candidate Variants",
        "",
        "| Variant | Class | Source | Control | Expressibility |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for variant in summary["candidate_variants"]:
        counts = variant["counts"]
        lines.append(
            "| "
            + variant["variant_id"]
            + " | "
            + variant["surface_class"]
            + " | "
            + f"{counts['source']['positive_rows']}/{counts['source']['row_count']}"
            + " | "
            + f"{counts['control']['positive_rows']}/{counts['control']['row_count']}"
            + " | "
            + variant["expressibility"]
            + " |"
        )
    lines.extend(["", "## Next", "", summary["next_recommended_step"], ""])
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, rows, variants, ladder = _make_summary(args)

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    rows_path = out_root / f"{args.artifact_stem}_detector_rows.jsonl"
    variants_path = out_root / f"{args.artifact_stem}_candidate_variants.json"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"

    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_text(report_path, _report(summary))
    _write_jsonl(rows_path, rows)
    _write_json(variants_path, variants)
    _write_json(ladder_path, ladder)

    selected = summary["post_result_classification"].get("selected_next_validation_candidate")
    print(
        json.dumps(
            {
                "status": summary["status"],
                "verdict": summary["verdict"],
                "selected_candidate": selected["variant_id"] if selected else None,
                "existing_policy_candidates": summary["existing_policy_knob_source_specific_candidate_count"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
